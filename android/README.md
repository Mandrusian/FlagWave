# FlagWave Android

Native Kotlin / Material 3 app with a C++ cloth simulation and OpenGL ES 3.0 renderer (Android 8+, ARM64 / ARMv7 / x86_64).

## Download a build

Run or open the **Android APK** workflow in GitHub Actions and download the `FlagWave-Android-debug` artifact, then install `app-debug.apk`.

## Build locally

Requires JDK 17 and Python 3 on Linux x86_64, macOS, or Windows (`gradlew.bat`). On Fedora Asahi (ARM64 Linux), use GitHub Actions since Google's Linux SDK/NDK tools are x86_64-only.

From the repository root:

```bash
bash tools/setup-android.sh
bash tools/build-apk.sh
adb install -r android/app/build/outputs/apk/debug/app-debug.apk
```

Set `ANDROID_HOME` if your SDK is already installed elsewhere.

## Features

- 424 bundled flags with search, category filters, favourites, and credits.
- C++ procedural cloth with drag rotation, pinch zoom, auto-orbit, wind, and pause.
- GPU ASCII (shaded, solid `#`, or 2×3 sextants), textured view, dark-colour lift, monochrome, and vertical artwork.
- Local photo picker imports stored on-device; no network permission required.
- Auto / Android / Desktop layout modes, fullscreen, and battery saver.

## Tests

```bash
bash tools/test-cloth.sh
```
