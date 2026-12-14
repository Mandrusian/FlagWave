# FlagWave

3D ASCII waving flags in the terminal, on Android, and in the browser. It comes with 424 offline flags (195 countries + 229 historical, regional, military, political, and symbolic designs) and local image imports. Defaults to Red Eureka.

- [Web app](https://mandrusian.github.io/FlagWave/)
- [Android APK builds](https://github.com/Mandrusian/FlagWave/actions/workflows/android.yml)
- [Artwork sources & licenses](ARCHIVE-SOURCES.md)
- [MIT license](LICENSE)

## Install (macOS & Linux terminal)

```bash
curl -fsSL https://raw.githubusercontent.com/Mandrusian/FlagWave/main/install.sh | bash
flagwave
```

From a local checkout, run `bash install.sh`.

- Installs to `${XDG_DATA_HOME:-$HOME/.local/share}/flagwave` and links `~/.local/bin/flagwave`. It doesn't touch your shell rc files.
- On macOS, uses Python 3.10+ (or Homebrew Python) inside a private venv.
- On Linux, uses system packages (`dnf`, `apt-get`, `pacman`, `zypper`, `apk`, `xbps-install`) or falls back to a local venv.
- Reinstalling keeps saved imports.

## Usage

```bash
flagwave                             # Red Eureka (default)
flagwave au                          # Country code or name
flagwave "United Kingdom"
flagwave ussr                        # Archive ID or alias
flagwave --no-ui                     # Flag only, fills the entire terminal
flagwave --no-ui --orbit au          # Full-terminal orbiting flag
flagwave --archive                   # Open archive picker
flagwave --random
flagwave --image ~/Pictures/flag.png
flagwave --vertical --image ~/Pictures/banner.jpg
flagwave --orbit --orbit-speed 4
flagwave --mono
flagwave --color 256 --fps 15
flagwave --low-power
flagwave --list                      # List 195 countries
flagwave --list-archive              # List archive entries
```

### No-UI mode (`--no-ui` / `u`)

`--no-ui` hides all chrome (header, sidebar, status bar, footer) and renders only the flag across the full terminal dimensions. Resizing the terminal updates the grid live, so larger terminals render at higher resolution. Press `u` on the stage to toggle no-UI mode at any time.

### Controls

| Key | Action |
| --- | --- |
| `f` or `/` | Search countries |
| `a` | Search archive |
| `d` | Show archive flag details and credits |
| `i` | Browse folders and import an image |
| `b` | Saved imported images |
| `s` | Settings |
| `t` | Fastfetch export / setup / live preview |
| `u` | Toggle no-UI full-terminal mode |
| `Tab` | Toggle stage sidebar |
| `?` | Keyboard guide |
| `←` `→` or `h` `l` | Rotate camera |
| `↑` `↓` or `k` `j` | Tilt camera |
| `o` | Toggle auto-orbit |
| `[` / `]` | Slower / faster orbit (0.1–60 deg/s) |
| `\` | Reverse orbit direction |
| `+` / `-` | Adjust wind |
| `Space` | Pause / resume |
| `n` / `p` | Next / previous country |
| `v` | Rotate artwork vertically |
| `c` | Cycle truecolor / 256 / mono |
| `r` | Reset camera and wind |
| `q` / `Ctrl-C` | Quit |

In pickers: type to filter, `Tab` switches tabs, `PgUp`/`PgDn` scrolls by 12, `Esc` returns. In the archive, `Ctrl-F`/`Ctrl-R` cycles categories and `Ctrl-O` shows credits. In the file browser, `Left` goes up a folder, `Ctrl-G` jumps to a path, and `Ctrl-D` toggles hidden files.

Imported images (PNG, JPEG, WebP, BMP, GIF first frame, TIFF) are resized to max 640px and saved under `${XDG_DATA_HOME:-$HOME/.local/share}/flagwave/imports`. `--image` previews a file without saving it.

## Fastfetch

Press `t` on the stage to:

- Preview the animated flag next to one-time `fastfetch` output.
- Export a static ANSI logo file.
- Set the current frame as your `fastfetch` logo (`file-raw`) in `${XDG_CONFIG_HOME:-$HOME/.config}/fastfetch/config.jsonc` while preserving comments and other fields.
- Restore the original config backup from `${XDG_DATA_HOME:-$HOME/.local/share}/flagwave/fastfetch`.

Symlinked configs and configs edited outside FlagWave are not overwritten.

## Web and Android

- Web: [mandrusian.github.io/FlagWave](https://mandrusian.github.io/FlagWave/). WebGL 2 with a Canvas fallback, the same shaders as the Android app, local IndexedDB imports, an optional dark-colour lift and a 2×3 sextant ASCII mode. See [web/README.md](web/README.md).
- Android: Kotlin / Material 3 + C++ cloth + OpenGL ES 3.0 (Android 8+). Debug APKs are built via GitHub Actions, or locally on Linux x86_64 / macOS with `bash tools/setup-android.sh && bash tools/build-apk.sh`. See [android/README.md](android/README.md).

## Development

```bash
python3 -m unittest discover -s tests -v
python3 tools/build-web.py && node web/tests.mjs
```

## Uninstall

This removes the launcher, the app files and your saved terminal imports:

```bash
rm -f "$HOME/.local/bin/flagwave"
rm -rf "${XDG_DATA_HOME:-$HOME/.local/share}/flagwave"
```
