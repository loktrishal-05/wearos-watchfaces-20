"""Generate the repository README from the design catalog; does not write the site."""
import os, sys
from pathlib import Path
sys.path.insert(0, os.path.dirname(__file__))
from faces_data import FACES
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
USER = "loktrishal-05"; MAIN = "wearos-watchfaces-20"
RAW = "docs"; PAGES = f"https://{USER}.github.io/{MAIN}/"; REL = f"https://github.com/{USER}/{MAIN}/releases/latest"


def nice(f): return f["id"].split("_", 1)[0] + " - " + f["name"]


L = []
A = L.append
A(f"""<div align="center">

# 40 Watch Face Designs

**Designed with code, real photography and 3D lighting - with touch reactions, a playable game, and Figma + Adobe design files.**

![Wear OS](https://img.shields.io/badge/Wear%20OS-4%20%2F%205-4285F4?logo=wearos&logoColor=white) ![WFF](https://img.shields.io/badge/Watch%20Face%20Format-v2-34A853) ![faces](https://img.shields.io/badge/faces-40-ff7ad9) ![game](https://img.shields.io/badge/game-Pixel%20Quest-yellow) ![AI](https://img.shields.io/badge/AI--assisted-Claude%20%2B%20Codex-7cf0ff)

### [20 Analogue Faces — Live Demo]({PAGES}analog/)
### [20 Digital Wear OS Faces — Touch Demo]({PAGES})
### [Play Pixel Quest in the browser]({PAGES}game/) &nbsp;|&nbsp; [Download APKs / Figma / Adobe files]({REL})

<img src="{RAW}/gifs/A01_MeFilter.gif" width="190"> <img src="{RAW}/gifs/R10_ThunderSky.gif" width="190"> <img src="{RAW}/gifs/R12_KoiPond.gif" width="190"> <img src="{RAW}/gifs/A03_PixelQuest.gif" width="190">

</div>

---

## Links

| What | Link |
|---|---|
| Repository | https://github.com/{USER}/{MAIN} |
| Wear OS demo (20 faces, touch test) | {PAGES} |
| After the Weather / Scene Glass (20 analogue studies) | {PAGES}analog/ |
| Playable game (Pixel Quest) | {PAGES}game/ |
| Download page (APKs, Figma and Adobe zips) | {REL} |

---

## Contents

1. [What this is](#what-this-is)
2. [Features](#features)
3. [Quick start](#quick-start)
4. [Analogue gallery](#20-analogue-designs--after-the-weather) · [Digital gallery](#20-digital-wear-os-designs)
5. [Every design explained](#every-design-explained)
6. [How the faces are designed and built](#how-the-faces-are-designed-and-built)
7. [Test the touch features](#test-the-touch-features)
8. [Design files (Figma and Adobe)](#design-files-figma-and-adobe)
9. [Hosting](#hosting)
10. [Build from source](#build-from-source)
11. [Project structure](#project-structure)
12. [Documentation](#documentation)
13. [Known limits](#known-limits)
14. [License](#license)
15. [AI disclosure](#ai-disclosure)

## What this is
Twenty watch faces for round Wear OS watches (450 x 450), each with its **own way of showing time, date and health info** - not one layout with different wallpapers.

The companion analogue collection includes twenty layered 466 × 466 designs. The [analogue gallery](docs/analog/) runs their hands on local time and includes the original always-on views. See [analogue sources](src/analog/README.md) for the artwork and generator chain.

## Features

- **Real 3D and real photography** - a glossy 3D avatar rendered with three.js, a live-lightning storm over a real panorama, a misty monsoon forest, a manta ray in deep water.
- **Touch** - 18 of 20 faces react to touch (R01 and R10 have none by design): reactions, speed lines, a kitten, a shattering galaxy, ripples.
- **A real game** - tap the PLAY button on *Pixel Quest* and it opens a standalone Android game (jump, double jump, coins, hearts, levels).
- **Living animation** - koi that swim laps with body waves, rain, mist, fireflies, aurora, a moving synthwave grid.
- **Design hand-off** - every face is exported as layered **SVG for Figma** and **PSD for Photoshop**, placed in a watch mockup (10 + 10).

## Quick start

```bash
python -m http.server -d docs 8000
adb install -r dist/apks/R12_KoiPond.apk
adb install -r dist/apks/PixelQuest_Game.apk
```

Open http://localhost:8000/ for the demo. Select the installed face in the watch face picker.
Install both Pixel Quest APKs to use the face's PLAY button. See [build instructions](documentation/BUILD.md) to regenerate artifacts.

## 20 Analogue Designs — After the Weather

[Open the live analogue demo]({PAGES}analog/) to see the hands run on local time. Each thumbnail links to its editable SVG. [View all analogue files](docs/analog/faces/) · [Render scripts and inputs](src/analog/).

<table>""")
analogue_faces = sorted(Path(ROOT, RAW, "analog", "faces").glob("*/active.svg"))
for offset in range(0, len(analogue_faces), 4):
    A("<tr>")
    for artwork in analogue_faces[offset:offset + 4]:
        folder = artwork.parent.relative_to(ROOT).as_posix()
        name = artwork.parent.name.split("-", 1)[1].replace("-", " ").title()
        A(f'<td><a href="{folder}/active.svg"><img src="{folder}/preview.webp" width="128" alt="" /><br>{name}</a></td>')
    A("</tr>")
A("""</table>

## 20 Digital Wear OS Designs
<table>""")
cells = [f"<td align='center'><img src='{RAW}/gifs/{f['id']}.gif' width='170'><br><b>{nice(f)}</b><br><sub>{f['tagline']}</sub></td>" for f in FACES]
for i in range(0, 20, 4): A("<tr>" + "".join(cells[i:i + 4]) + "</tr>")
A("</table>\n\n## Every design explained\nEach entry: what the face shows, how touch behaves, and how it was made.\n")
for f in FACES:
    A(f"""### {nice(f)}
<table><tr><td width="330"><img src="{RAW}/images/{f['id']}.jpg" width="320"><br><img src="{RAW}/gifs/{f['id']}.gif" width="150"></td><td valign="top">

*{f['tagline']}*

| | |
|---|---|
| **Time** | {f['time']} |
| **Date** | {f['date']} |
| **Info** | {f['info']} |
| **Touch** | {f['touch']} |
| **Tech** | {f['tech']} |
{('| **Credit** | ' + f['credit'] + ' |') if f['credit'] else ''}

**How it was designed:** {f['how']}

[Try it in the live demo]({PAGES}) &nbsp;|&nbsp; [Download APK](dist/apks/{f['id']}.apk)

</td></tr></table>
""")
A(f"""## How the faces are designed and built

```mermaid
flowchart LR
  A[Python generators<br/>numpy, Pillow, OpenCV] --> B[Sprites + frame loops<br/>webp / png]
  P[CC0 / public-domain photos<br/>3D models, three.js renders] --> B
  B --> C[Watch Face Format XML<br/>expressions for time, steps, battery]
  C --> D[aapt2 + zipalign + apksigner<br/>signed APK]
  D --> E[Wear OS emulator<br/>live check + recorded taps]
  B --> F[Layer export]
  F --> G[SVG for Figma]
  F --> H[PSD for Photoshop]
  E --> I[Live demo site]
```

**1. Draw.** Every sprite is generated by code (`src/faces/kit.py` is the shared toolkit: gradients, noise, glow, digit sets, arcs). Where realism matters, real CC0 / public-domain photos are used: equirectangular panoramas are projected through a virtual camera (`src/realistic/photo3d.py`), tone-mapped (ACES) and graded. UI elements (glass digits, brass arcs, steel hands, 3D hearts) are *lit* with a small normal-map model: a bevelled height field from a distance transform, Blinn-Phong highlights and a fake environment reflection (`photo3d.shade3d`).

**2. Make it live.** The Watch Face Format has no scripting; everything dynamic is an *expression*. Digits are 10-sprite sets whose alpha is `([HOUR_0_23] == d) ? 255 : 0`; hands rotate with `angle` expressions; gauges are native arcs or `scaleX` of `[BATTERY_PERCENT]/100`; word clocks pick sprites with `round([MINUTE]/5)`; sun and moon ride an arc with `([HOUR_0_23]*60+[MINUTE])`. Animation that must look smooth is a **frame sequence** (`PartAnimatedImage`), because expressions refresh only about once per second on the emulator.

**3. Touch.** A tap layer (`AnimationController play="TAP"`) plays reaction frames. Lesson learned: a full-screen tap layer swallows taps of buttons beneath it, so tappable icons get an almost invisible hit-target on top (see `Face._finish`). App launching uses `<Launch target="package/package.Activity"/>`.

**4. Package and verify.** XML + resources -> `aapt2 link` -> `zipalign` -> `apksigner`. Each face is installed on a Wear OS emulator, set as the active face with `DEBUG_SURFACE set-watchface`, and recorded while a script taps the screen - those recordings are the videos and GIFs here.

**5. Realistic scenes (3D).** *Me-Filter* renders a glTF character offline in headless Chrome (three.js, IBL lighting, bone poses); *Thunder Sky* generates branching lightning with midpoint displacement; *Koi Pond* pre-renders 12 body-wave poses and flies them along meandering orbits (240 frames).

**6. Hand-off.** `src/realistic/make_package.py` exports each face's layers to layered SVG (Figma) and PSD (Photoshop) and composes them into a procedurally drawn watch mockup.

**Tools.** Claude (design + code) and Codex (OpenAI) wrote the code; Codex wrote the Pixel Quest app, the base of Thunder Sky and the browser port of the game. Logged in `documentation/AI_USE_LOG.md`.

## Test the touch features
**A. In the browser (nothing to install):** open the [live demo]({PAGES}) (or run `python -m http.server -d docs 8000` locally), pick a design, click the watch screen. You see the real recorded reaction for that touch (faces with several reactions cycle through them). Arrow keys switch designs. The [Pixel Quest page]({PAGES}game/) is playable - mouse, touch or Space.

**B. On a Wear OS emulator or your own watch:**
```bash
# emulator: Android Studio > Device Manager > Wear OS (API 34+) round device
adb install -r dist/apks/R12_KoiPond.apk
adb install -r dist/apks/PixelQuest_Game.apk         # needed for A03's PLAY button
adb shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId com.nightglass.r12v2   # emulator only
# real watch: enable Developer options > Wireless debugging, then
adb connect <ip>:<port>      # then adb install as above, and long-press the current face to pick the new one
```
Face ids are `com.nightglass.<aNN|rNN>v2` (e.g. `a01v2`, `r10v2`); the N-series are `com.nightglass.n01` ... `n06`.

**C. What to try:** A01 tap 3 times (3 reactions) - A02 tap (turbo) - A03 tap the world (LEVEL UP) and the green button (game) - N06 tap (shatter + warp) and tilt the watch - N02 tap the kitten - R10 just wait ~10 s for lightning.

## Design files (Figma and Adobe)
`design-handoff/` holds two sets:

| Set | Faces | Files per face |
|---|---|---|
| `figma` | A01-A03, R01-R07 | `*_WITH_MOCKUP.svg`, `*_DESIGN_ONLY.svg`, mockup PNG, flat PNG; plus `ALL_10_BOARD.svg` |
| `adobe` | R08-R12, N01-N04, N06 | `*_WITH_MOCKUP.psd`, `*_DESIGN_ONLY.svg`, mockup PNG, flat PNG |

The Wear OS recordings are shared in [`dist/videos/`](dist/videos/).

Faces N01-N06 draw time/date as live system text, so their PSD has the sprite layers (hidden) plus one visible emulator-capture layer.

## Hosting
The demo is the static folder `docs/` served by GitHub Pages (Settings > Pages > Deploy from branch > `main` / `/docs`). No build step; it also works on Netlify / Vercel or locally with `python -m http.server -d docs 8000`. Downloads (APKs, Figma set, Adobe set) are attached to the [latest release]({REL}).

## Build from source

See [BUILD.md](documentation/BUILD.md) for Python packages, Android SDK/JDK configuration, asset setup and signing.

```bash
python src/faces/r12_koipond.py
bash src/realistic/rebuild_all.sh
python src/realistic/make_package.py
bash apps/pixel-quest-android/build.sh
```

Generated APKs, layers and design packages are written under ignored `build/`.

## Project structure

```text
docs/                          GitHub Pages root and playable browser game
  analog/                      Twenty editable analogue dials and live browser demo
documentation/                 Architecture, catalog, build, touch testing, AI log
  ai-briefs/                   Historical AI prompts
src/                           Python generation and export tools
  analog/                      Scene Glass render scripts and art inputs
  engine/                      Packaging, shared effects, N-series generators
  faces/                       Shared kit, R/A-series generators, exporters
  realistic/                   Photo/3D generators, mockups, package/site builders
  experiments/                 Rejected and alternative implementations
apps/                          Standalone applications
  pixel-quest-android/         Java/Canvas Wear OS game and rule checks
dist/                          Published artifacts and live contact sheet
  apks/                        Twenty faces and the Pixel Quest game
  videos/                      Live emulator recordings
design-handoff/                Editable designs with watch mockups
  figma/                       Ten layered SVG designs and overview sheets
  adobe/                       Ten layered PSD designs and overview sheet
assets/                        Download instructions and ignored source assets
tools/                         Repository maintenance and link checks
```

## Documentation

- [Architecture](documentation/ARCHITECTURE.md)
- [Design catalog](documentation/DESIGN_CATALOG.md)
- [Build and setup](documentation/BUILD.md)
- [Compliance audit](documentation/COMPLIANCE_AUDIT.md)
- [Touch testing](documentation/TESTING_TOUCH.md)
- [Verification](documentation/VERIFICATION.md)
- [Distribution notes](documentation/DISTRIBUTION_NOTES.md)
- [AI use log](documentation/AI_USE_LOG.md)
- [AI prompt evidence](documentation/ai-briefs/README.md)
- [Contributing](CONTRIBUTING.md)
- [Release notes](CHANGELOG.md)
- [Design handoff](design-handoff/README.md)
- [Distribution and installation](dist/README.md)

## Known limits
- Tested on the **Wear OS emulator only** - not yet on a physical watch (battery use and real-device frame rate are unverified).
- The emulator refreshes expressions about once a second, so every smooth effect is a pre-rendered frame loop; a real watch may refresh faster.
- Photo-based faces use CC0 / CC BY-SA photos (credits below); R01 keeps an AI-generated background image.
- The Figma cloud copy from an earlier session is outdated - use the SVGs in this repo.

## License

Original code is licensed under the [MIT License](LICENSE), copyright 2026 loktrishal-05.
Photos, panoramas, models, fonts and dependencies retain their own terms; see [third-party notices](THIRD_PARTY_NOTICES.md).

**Font credits:** Barlow, Barlow Condensed, Lato, Libre Baskerville, Share Tech Mono, Kalam and Varela Round, from Google Fonts. All sprite fonts are SIL OFL 1.1; [bundled font licenses and compatibility mapping](assets/fonts/FONTS_LICENSES.md). Native WFF text uses device fonts.

## AI disclosure

Claude and OpenAI Codex assisted with code, layouts, documentation and testing. R01's background is AI-generated; N06 uses the owner's own image.
These are AI-assisted personal designs and must not be submitted to the Titan Watch Face Design Challenge as hand-made entries.
The [AI use log](documentation/AI_USE_LOG.md) and [prompt briefs](documentation/ai-briefs/README.md) preserve the development record.

""")
open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8").write("\n".join(L).rstrip() + "\n")
print("README updated")
