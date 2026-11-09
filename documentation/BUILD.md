# Build from source

## Prerequisites

The supplied packaging commands target Windows (`.exe` / `.bat`) and Git Bash. Use Python 3.10+, Android SDK platform 34, build tools 36.0.0, a JDK compatible with the SDK tools, Windows system fonts, and FFmpeg on PATH for videos/mockups. Linux packaging requires adapting the SDK executable suffixes; it is not currently verified. Configure `ANDROID_SDK_ROOT` and `JAVA_HOME` for your local installations; `ANDROID_BUILD_TOOLS` can select another installed build-tools version. The watch-face engine also accepts `ANDROID_HOME` as a fallback. Do not commit machine-specific paths.

```bash
python -m venv build/venv
source build/venv/Scripts/activate
python -m pip install pillow numpy opencv-python psd-tools playwright
```

For avatar generation, install Node.js/npm and Chrome, then install the versions locked in `src/realistic/vrm_render/package-lock.json` with `npm ci --prefix src/realistic/vrm_render`. The driver launches the installed Chrome channel. Dependencies/downloads are external setup steps and were not fetched during repository maintenance.

Follow [asset setup](../assets/README.md). Only the selected face's assets are required. Missing private R01/N06 inputs mean a complete source rebuild is not possible from the public checkout alone; the published APKs and previews remain usable.

The historical photo-avatar experiment additionally imports MediaPipe and SciPy. These are not required by the current glTF avatar, which extracts only helper definitions from the retained file.

## Signing key

Create the local key at the repository root. Keep `YOUR_KEYSTORE_PASSWORD` as the documented placeholder; supply your actual password only in an uncommitted local workflow. The checked-in packaging scripts retain that placeholder and must be locally configured before signing.

```bash
keytool -genkeypair -keystore night_glass_personal.keystore -alias nightglass -keyalg RSA -keysize 2048 -validity 10000
```

Never commit the key, passwords or `.idsig` files. Android updates require the same signing key; a newly generated key cannot update an existing differently signed installation without uninstalling it (which can remove saved app data).

## Build one face

From the repository root:

```bash
python src/faces/r12_koipond.py
```

Outputs: `build/apks/R12_KoiPond.apk`, resources in `build/work/`, and preview/layer metadata in `build/export/R12_KoiPond/`. Realistic variants use their matching entry points under `src/realistic/`; A01 uses `a01_avatar_glb.py`. Earlier variants remain available but should not overwrite approved release artifacts.

## Build all 20 faces

```bash
bash src/realistic/rebuild_all.sh
```

This runs the approved R/A generators, draws Mochi's room, builds N01-N04 and N06, then exports the N-series layers. It requires the external inputs above and stops on failure. The retained N05 prototype is excluded by the explicit N-series selection. Review outputs before copying selected files into `dist/apks/`.

## Design handoff and documentation

```bash
python src/realistic/make_package.py
python tools/build_catalog.py
python src/realistic/build_readme.py
```

The handoff builder consumes `build/export/<id>/layers.json` and recordings from `dist/videos/`, writing to `build/design-handoff/figma/` and `build/design-handoff/adobe/`, with archives and overview sheets. Keep the committed handoff snapshots until replacements have been visually reviewed. Individual exports are available through `src/faces/export_svg.py` and `export_psd.py` with face IDs as arguments. `src/realistic/build_site_assets.py` and `build_site.py` deliberately overwrite site media and `docs/index.html`; run only when publishing a reviewed site update. Pages uses `main` and `/docs`.

## Android game

```bash
bash apps/pixel-quest-android/build.sh
adb install -r build/apks/PixelQuest_Game.apk
```

The plain SDK build compiles Java, runs `RulesCheck`, builds resources and DEX, aligns, signs and verifies the APK. Work files go to `build/pixel-quest/`; the APK is copied to `build/apks/` unless `PIXELQUEST_SKIP_EXPORT=1`. No Gradle project is required.

## Checks and gotchas

```bash
python -m compileall -q src apps tools
python tools/check_links.py
python tools/check_source.py
```

- Animation frame names must use zero padding (`%02d`) consistently in resources and XML.
- A full-screen tap animation layer consumes taps below it; place icon/PLAY hit targets above it.
- WFF expressions refresh about once per second on the emulator. Use pre-rendered frame sequences for smooth motion.
- A WFF `<Group>` needs an explicit size.
- Windows fonts determine rasterized text. Substituting a font changes the design.
- Generator scripts often execute on import. Import only known helper modules, and do not run site builders merely to check syntax.

See [touch testing](TESTING_TOUCH.md) for emulator and hardware checks. Full SDK builds, signing, avatar renders and physical-watch behavior require local setup and were not verified during the offline restructure.
