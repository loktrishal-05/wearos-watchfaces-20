# Architecture

The collection is generated offline as Watch Face Format XML plus raster sprites, frame sequences and exports. Runtime faces are declarative resources rather than Python applications. The standalone Pixel Quest game uses Android Java/Canvas.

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

## Module map

| Module | Responsibility |
|---|---|
| `src/engine/wfpack.py` | Resource manifest, SDK compilation/linking, alignment and signing |
| `src/engine/fx.py`, `nfaces.py`, `toon.py` | Shared image/XML primitives and original N-series framework |
| `src/engine/galaxy.py`, `mochi.py`, `nfaces.py` | N-series implementations; original package IDs are retained |
| `src/faces/kit.py` | `Face` lifecycle, sprites, XML expressions, touch layers and layer metadata |
| `src/faces/r*.py`, `a*.py` | Procedural R/A faces and earlier versions |
| `src/faces/export_n.py`, `export_svg.py`, `export_psd.py` | Layer export for handoff |
| `src/realistic/photo3d.py` | Panorama projection, grading and lit UI rendering |
| `src/realistic/r02_monsoonhills.py`, `r05_deepblue.py`, `r10_thundersky.py` | Published photo-based variants |
| `src/realistic/a01_avatar_glb.py`, `vrm_render/` | Offline browser rendering of the avatar |
| `src/realistic/mockup.py`, `make_package.py` | Watch mockups and Figma/Adobe packages |
| `src/realistic/faces_data.py` | Shared design descriptions for README, catalog and demo |
| `src/realistic/build_readme.py`, `build_site.py`, `build_site_assets.py` | Documentation and static demo generation |
| `src/experiments/` | Retained rejected variants and historical drivers |
| `apps/pixel-quest-android/` | Java/Canvas game, SDK build and rule/emulator checks |

## Generation and release

Generators resolve the repository from their script location. Shared build outputs go to `build/apks/`, `build/work/` and `build/export/`; legacy effects use separate `build/work-legacy/`. Panorama/model inputs live under ignored `assets/` paths. SDK and JDK locations come from environment variables.

`Face.finish()` exports a preview and layer metadata, writes WFF XML, then delegates to the packaging engine. The engine creates a resource-only manifest, compiles and links with aapt2, aligns with zipalign and signs with the local ignored key. XML expressions select time/date sprites and health indicators; frame loops provide smooth animation. Exporters consume the generated layers; the handoff builder combines them with mockups and release recordings.

The release builder chooses approved variants explicitly; it does not run every file. The current glTF avatar reads helper definitions from the retained experimental photo renderer. Do not delete that dependency without replacing its helper functions. Several historical scripts execute generation at import time: syntax checks are safe, but indiscriminate import checks are not.

Verification includes compilation, helper imports, generated-image review, emulator installation and real touch recording. Published snapshots in `dist/` and `design-handoff/` are updated deliberately after review. `docs/` is the GitHub Pages root. The site builders are explicit publishing tools: they overwrite it when deliberately run. They were not run during this restructure.

## Layout history

`09_WearOS_Watchface/src13`, `src14`, and `src15` became `src/engine`, `src/faces`, and `src/realistic`. `game_a03` became `apps/pixel-quest-android`; `assets_web` became `assets`. `13_FINAL_20_FACES` release artifacts became `dist`, and `14_SEND_READY` became `design-handoff`. Historical `APKs_v2`, `export14`, `work13` and `rec_v2` outputs now live under `build/`. The compliance log moved from `06_Compliance_Records` to `documentation`.
