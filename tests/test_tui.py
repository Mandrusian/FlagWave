import argparse
import os
from pathlib import Path
import pty
import select
import struct
import subprocess
import sys
import tempfile
import termios
import time
import unittest
from unittest.mock import patch

import numpy as np
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import flagwave as core
import tui


def options():
    return argparse.Namespace(image=None,wind=1.,mono=False,color='truecolor',vertical=False,blocks=False,fps=20,frames=0)


class ApplicationTests(unittest.TestCase):
    def test_catalog_and_assets(self):
        self.assertEqual(len(core.COUNTRIES),195)
        for code in core.COUNTRIES:
            image=core.load_image(core.ROOT/'flags'/f'{code}.png')
            self.assertEqual(image.shape[2],4)

    def test_surface_pinned_and_animated(self):
        u=np.array([0.,1.]); v=np.array([.3,.3])
        a=core.surface(u,v,0,1); b=core.surface(u,v,1,1)
        self.assertTrue(all(x[0]==y[0] for x,y in zip(a,b)))
        self.assertTrue(any(x[1]!=y[1] for x,y in zip(a,b)))
        r=core.Renderer(core.load_image(core.ROOT/'flags/au.png'))
        self.assertNotEqual(r.frame(70,20,0),r.frame(70,20,1))

    def test_live_search_and_selection(self):
        app=tui.App(options(),'au'); app.input('f')
        for key in 'china': app.input(key)
        self.assertEqual(len(app.items()),1)
        app.input('ENTER')
        self.assertEqual(app.code,'cn'); self.assertEqual(app.mode,'stage')

    def test_import_saved_and_reusable(self):
        with tempfile.TemporaryDirectory() as root,patch.dict(os.environ,{'XDG_DATA_HOME':root}):
            path=Path(root)/'custom red.png'; Image.new('RGBA',(160,100),'red').save(path)
            app=tui.App(options(),'au'); app.open('browser'); app.folder=Path(root)
            app.query='custom red'; app.input('ENTER')
            self.assertEqual(app.mode,'stage'); self.assertTrue(app.path.is_file())
            self.assertNotEqual(app.path,path)
            path.unlink()
            app.reload(); app.open('collection')
            self.assertEqual(len(app.items()),1)
            app.input('ENTER'); self.assertEqual(app.mode,'stage')

    def test_bad_import_preserves_active_flag(self):
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'broken.png';path.write_text('not a PNG')
            app=tui.App(options(),'au'); renderer=app.renderer
            app.open('browser');app.folder=Path(root);app.query='broken'
            app.input('ENTER')
            self.assertTrue(app.error);self.assertIs(app.renderer,renderer)

    def test_path_import_and_cancel(self):
        with tempfile.TemporaryDirectory() as root,patch.dict(os.environ,{'XDG_DATA_HOME':root}):
            path=Path(root)/'hello.png';Image.new('RGB',(50,80),'blue').save(path)
            app=tui.App(options(),'au');app.open('browser');app.input('\x07')
            self.assertIsNotNone(app.goto);app.input('ESC');self.assertIsNone(app.goto)
            app.input('\x07');app.goto=str(Path(root)/'missing.png');app.input('ENTER')
            self.assertTrue(app.error)
            app.goto=str(path);app.input('ENTER')
            self.assertEqual(app.mode,'stage');self.assertTrue(app.path.is_file());self.assertEqual(app.error,'')

    def test_image_label_and_stage_wind_rounding(self):
        import io
        self.assertEqual(tui.image_label(Path('my-custom-flag.png')),'my-custom-flag')
        self.assertEqual(tui.image_label(Path('my-custom-flag-0123456789abcdef.png')),'my-custom-flag')
        with tempfile.TemporaryDirectory() as root:
            path=Path(root)/'my-flag.png'; Image.new('RGBA',(40,25),'green').save(path)
            opts=options(); opts.image=path
            app=tui.App(opts,'au')
            buf=io.StringIO()
            with patch('shutil.get_terminal_size',return_value=os.terminal_size((100,30))), patch('sys.stdout',buf):
                app.draw()
            self.assertIn('my-flag',buf.getvalue())
            for _ in range(3): app.input('+')
            self.assertEqual(app.wind,1.3)
            for _ in range(13): app.input('-')
            self.assertEqual(app.wind,0.0)

    def test_batched_keys(self):
        master,slave=pty.openpty()
        try:
            import tty
            tty.setcbreak(slave)
            os.write(master,b'china\x1b[A\r')
            self.assertTrue(select.select([slave],[],[],1)[0])
            keys=tui.Keys(slave)
            self.assertEqual([keys.read() for _ in range(7)],list('china')+['UP','ENTER'])
        finally: os.close(master);os.close(slave)

    def test_settings_and_small_empty_lists(self):
        app=tui.App(options(),'au'); app.open('settings')
        app.input('RIGHT');self.assertAlmostEqual(app.wind,1.1)
        app.setting=3; app.input('ENTER');self.assertTrue(app.args.vertical)
        app.open('countries');app.query='nonexistentzzz'; app.input('DOWN');app.input('ENTER')
        self.assertEqual(app.mode,'countries'); self.assertEqual(app.selected,0)

    def test_archive_sources_and_images(self):
        self.assertGreaterEqual(len(core.ARCHIVE),60)
        self.assertEqual(len(core.ARCHIVE),len(core.ARCHIVE_BY_ID))
        for entry in core.ARCHIVE:
            image=core.load_image(core.ROOT/entry['asset'])
            self.assertEqual(image.shape[2],4)
            self.assertTrue(entry['source'].startswith('https://'))
            if entry['license'].startswith('CC BY'): self.assertTrue(entry['credit'])
            self.assertTrue(entry['license'])
        for flag in ['ussr','ussr-1936','nazi-germany','pnf','buf','black-flag','mutualism']:
            self.assertIn(flag,core.ARCHIVE_BY_ID)

    def test_archive_search_selection_and_details(self):
        app=tui.App(options(),'au'); app.input('a')
        app.query='soviet wwii'; app.input('ENTER')
        self.assertEqual(app.archive_id,'ussr-1936')
        self.assertEqual(app.mode,'stage')
        app.input('d'); self.assertEqual(app.mode,'details')
        self.assertEqual(app.info_record['id'],'ussr-1936')
        app.input('ESC'); app.input('v');app.input('n')
        self.assertIsNone(app.archive_id)

    def test_archive_categories_and_cli(self):
        app=tui.App(options(),'au'); app.open('archive'); app.group='Fascist'
        self.assertTrue(all('Fascist' in core.ARCHIVE_BY_ID[item[2].split(':')[1]]['tags'] for item in app.items()))
        app.input('\x06'); self.assertNotEqual(app.group,'Fascist')
        self.assertEqual(core.resolve_archive('soviet union'),'ussr')
        self.assertEqual(core.resolve_archive('germany-ww2'),'nazi-germany')
        result=subprocess.run([sys.executable,str(core.ROOT/'flagwave.py'),'--list-archive'],capture_output=True,text=True,check=True)
        self.assertEqual(len(result.stdout.splitlines()),len(core.ARCHIVE))

    def test_tiny_font_canvas_is_bounded(self):
        import io
        app=tui.App(options(),'au')
        with patch('shutil.get_terminal_size',return_value=os.terminal_size((1000,300))), patch('sys.stdout',new_callable=io.StringIO), patch.object(app.renderer,'frame',return_value='') as frame:
            app.draw()
            self.assertLessEqual(frame.call_args.args[0],140)
            self.assertLessEqual(frame.call_args.args[1],50)
        self.assertEqual(core.resolve_archive('rek'),'red-eureka')

    def test_no_ui_adapts_to_terminal_size_and_toggles(self):
        import io
        opts=options(); opts.no_ui=True
        app=tui.App(opts,'au')
        sizes=[(24,10),(100,30),(300,90)]
        for cols,rows in sizes:
            buf=io.StringIO()
            with patch('shutil.get_terminal_size',return_value=os.terminal_size((cols,rows))), patch('sys.stdout',buf), patch.object(app.renderer,'frame',return_value='X'* (cols-1)) as frame:
                app.draw()
            self.assertEqual(frame.call_args.args[:2],(cols-1,rows))
            out=buf.getvalue()
            self.assertIn('\x1b[2J',out)
            self.assertNotIn('F L A G W A V E',out)
            self.assertNotIn('enlarge terminal',out)
            self.assertNotIn('q: quit',out)
        # Toggle back to UI with 'u' and back to no-UI with 'u'.
        app.input('u'); self.assertFalse(app.no_ui)
        buf=io.StringIO()
        with patch('shutil.get_terminal_size',return_value=os.terminal_size((100,30))), patch('sys.stdout',buf):
            app.draw()
        self.assertIn('F L A G W A V E',buf.getvalue())
        app.input('u'); self.assertTrue(app.no_ui)
        # Large terminal actually renders valid higher-res frame without error.
        frame=app.renderer.frame(260,80,0.0)
        lines=frame.split('\r\n')
        self.assertEqual(len(lines),80)

    def test_no_ui_cli_pty(self):
        master,slave=pty.openpty()
        import fcntl
        fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',24,80,0,0))
        proc=subprocess.Popen([sys.executable,str(core.ROOT/'flagwave.py'),'--no-ui','--frames','2','au'],stdin=slave,stdout=slave,stderr=slave)
        output=bytearray()
        try:
            end=time.monotonic()+5
            while proc.poll() is None and time.monotonic()<end:
                if select.select([master],[],[],.05)[0]: output.extend(os.read(master,65536))
            while select.select([master],[],[],.05)[0]: output.extend(os.read(master,65536))
            proc.wait(timeout=5)
            self.assertEqual(proc.returncode,0)
            self.assertNotIn(b'F L A G W A V E',output)
            self.assertNotIn(b'q: quit',output)
            self.assertNotIn(b'Traceback',output)
        finally:
            if proc.poll() is None: proc.terminate(); proc.wait(timeout=5)
            os.close(master); os.close(slave)

    def test_auto_orbit_time_pause_and_toggle(self):
        import math
        app=tui.App(options(),'au'); start=app.yaw
        app.advance(.5); self.assertEqual(app.yaw,start)
        app.input('o'); app.advance(10)
        self.assertAlmostEqual(app.yaw,start+math.pi/3)
        app.input(' '); frozen=app.yaw; clock=app.clock
        app.advance(5); self.assertEqual(app.yaw,frozen);self.assertEqual(app.clock,clock)
        app.input(' '); app.open('countries');app.advance(5);self.assertEqual(app.yaw,frozen)
        app.input('ESC'); app.orbit_speed=-6;app.advance(10)
        self.assertAlmostEqual(app.yaw,start)
        app.input('s');app.setting=5;app.input('ENTER');self.assertFalse(app.orbit)

    def test_auto_orbit_frame_rate_independent(self):
        a=tui.App(options(),'au'); b=tui.App(options(),'au')
        a.orbit=b.orbit=True
        a.advance(1)
        for _ in range(20): b.advance(.05)
        self.assertAlmostEqual(a.yaw,b.yaw)

    def test_live_orbit_speed_controls(self):
        app=tui.App(options(),'au'); app.input(']');self.assertEqual(app.orbit_speed,6.5)
        app.input('[');self.assertEqual(app.orbit_speed,6.)
        app.input('\\');self.assertEqual(app.orbit_speed,-6.)
        app.input(']');self.assertEqual(app.orbit_speed,-6.5)
        app.open('settings');app.setting=6;app.input('LEFT');self.assertEqual(app.orbit_speed,-6.)
        app.setting=7;app.input('ENTER');self.assertEqual(app.orbit_speed,6.)
        for _ in range(150): app.adjust_orbit_speed(-1)
        self.assertEqual(app.orbit_speed,.1)
        for _ in range(150): app.adjust_orbit_speed(1)
        self.assertEqual(app.orbit_speed,60.)

    def test_political_party_catalogue(self):
        for id in ['cpc','cpusa','cpaus','cpv','wpk','cpim','cpi','pki','lebanese-cp','ldp-japan','chp']:
            entry=core.ARCHIVE_BY_ID[id]
            self.assertIn('Political parties',entry['tags'])
            self.assertTrue(entry['license'])
            self.assertTrue(entry['source_file'])
        self.assertEqual(core.resolve_archive('ccp'),'cpc')
        self.assertEqual(core.resolve_archive('cpa'),'cpaus')
        app=tui.App(options(),'au');app.open('archive');app.group='Political parties'
        app.query='cpusa';app.input('ENTER')
        self.assertEqual(app.archive_id,'cpusa')

    def test_terminal_restoration(self):
        master,slave=pty.openpty(); old=termios.tcgetattr(slave)
        import fcntl
        fcntl.ioctl(slave,termios.TIOCSWINSZ,struct.pack('HHHH',30,100,0,0))
        temp=tempfile.TemporaryDirectory()
        env=dict(os.environ,XDG_DATA_HOME=temp.name)
        proc=subprocess.Popen([sys.executable,str(core.ROOT/'flagwave.py'),'--fps','15'],stdin=slave,stdout=slave,stderr=slave,env=env)
        output=bytearray()
        def drain(seconds):
            end=time.monotonic()+seconds
            while time.monotonic()<end:
                if select.select([master],[],[],.02)[0]: output.extend(os.read(master,65536))
        try:
            drain(.5)
            os.write(master,b'fchina\r');drain(.5)
            os.write(master,b'i');drain(.15)
            os.write(master,b'\x07');drain(.15)
            os.write(master,str(core.ROOT/'flags/jp.png').encode()+b'\r');drain(.3)
            os.write(master,b'b');drain(.25)
            os.write(master,b'\x1b');drain(.2)
            os.write(master,b'q');drain(.3)
            proc.wait(timeout=5)
            self.assertEqual(proc.returncode,0)
            current=termios.tcgetattr(slave)
            if sys.platform == 'darwin':
                # PENDIN is a kernel-managed "retype pending input" state bit.
                # macOS may set it after PTY activity; it is not a terminal
                # setting changed by FlagWave or restored via tcsetattr.
                pending=getattr(termios,'PENDIN',0x20000000)
                current[3] &= ~pending
                old[3] &= ~pending
            self.assertEqual(current,old)
            self.assertIn(b'China',output)
            self.assertIn(b'MY IMAGES',output)
            self.assertEqual(len(list((Path(temp.name)/'flagwave/imports').glob('*.png'))),1)
            self.assertNotIn(b'Traceback',output)
        finally:
            if proc.poll() is None: proc.terminate();proc.wait(timeout=5)
            os.close(master);os.close(slave);temp.cleanup()


if __name__=='__main__': unittest.main()
