# Wear OS watch faces (personal project)

20 Wear OS watch faces (WFF v2) + a playable game, with Figma / Adobe design exports and watch mockups.
**AI-assisted personal designs (code and layouts by Claude and Codex) - not hand-made contest entries.**

| Folder | What |
|---|---|
| `13_FINAL_20_FACES/` | 20 signed face APKs + `PixelQuest_Game.apk`, live emulator videos, `index.html` showcase, Figma SVGs, Adobe PSDs |
| `14_SEND_READY/` | `FIGMA_10/` (layered SVG + mockup) and `ADOBE_10/` (layered PSD + mockup), overview sheets, how-to-open notes |
| `09_WearOS_Watchface/src13-15` | Python generators for every face (numpy/PIL; kit in `src14/kit.py`, photo + 3D toolkit in `src15`) |
| `09_WearOS_Watchface/game_a03` | Source of the Pixel Quest Android game (plain SDK, no Gradle) |
| `06_Compliance_Records/AI_Use_Log.md` | Which tool did what |

Not in the repo (too big / private): the signing keystore, downloaded panoramas and 3D models (see `09_WearOS_Watchface/assets_web/LICENSES.txt` for sources: Poly Haven CC0, Wikimedia CC BY-SA), build outputs, the two large zips (rebuild with `src15/make_package.py`).
Build needs Windows + Python (numpy, Pillow, opencv, psd-tools), Android SDK build-tools, and a keystore of your own.
