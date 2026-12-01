# FlagWave Web

Browser port of FlagWave using the same 424-flag catalogue and GLSL shaders as the Android app.

- WebGL 2 renderer with a software Canvas fallback.
- Auto / Android / Desktop layout modes (switches at 840px).
- Search, category filters, favourites, and source details.
- Local image imports (PNG, JPEG, WebP, GIF, BMP, AVIF) stored in IndexedDB, resized to 1024px. Nothing is uploaded.
- Controls for wind, orbit speed/direction, ASCII / solid `#` / 2×3 sextant / textured modes, dark-colour lift, monochrome, vertical artwork, FPS/quality, and battery saver.
- Keyboard shortcuts: `Space` pause, `O` orbit, `[`/`]` speed, `\` reverse, `R` reset.

## Build and run locally

From the repository root:

```bash
python3 tools/build-web.py
node web/tests.mjs
python3 -m http.server 8080 --directory web/dist
```

Then open `http://localhost:8080`. Requires Python 3 to package assets/shaders and Node for tests; no npm packages are used.
