# Changelog

## v1.0.1 — 2026-11-09

- Replaced Windows sprite/handoff fonts with seven bundled SIL OFL 1.1 families and retained license texts plus legacy filename mappings.
- Merged font-aware sizes and inner-circle layout fixes into the restructured generators; all 20 supplied measurements pass the 185 px limit.
- Added the visible-content audit tool, before/after evidence and emulator verification/recording helper with outputs under ignored `build/`.
- Synced rebuilt signed face APKs, clean re-recorded videos, Figma/Adobe packages and Pages media; kept the Pixel Quest game, Pages game and `.nojekyll` intact.
- Retained the handoff README and removed duplicate plain-text opening guides. Updated font credits, build/architecture documentation and the AI use log.

## v1.0.0 — 2026-11-09

- Organized 20 Wear OS watch faces, the Pixel Quest Android game, published APKs/recordings and editable SVG/PSD mockups into the documented release layout.
- Preserved the GitHub Pages root and all its files unchanged; kept all 20 README design sections, GIFs, images and live/release links.
- Used Git moves for sources, assets, design handoff and release artifacts. Normalized internal imports/paths, environment-based SDK/JDK setup and ignored build destinations.
- Added MIT code licensing, consolidated third-party notices, contribution/build/architecture/testing documentation, generated design catalog and offline validation tools.
- Retained rejected/alternative scripts in `src/experiments/`; the current avatar still depends on helper definitions from `a01_avatar3d.py`.
- Kept the obsolete `13_FINAL_20_FACES/_build.py` as experimental `build_legacy_showcase.py`, because it has outdated descriptions and is superseded by the current site builder. Kept `_x.png` as `showcase_reference.png` because duplication could not be established. The requested `13/_chk.png` was absent, so nothing was removed at that path.
- Moved the original release README to `documentation/DISTRIBUTION_NOTES.md` and updated it. Consolidated the handoff README and opening instructions into `design-handoff/README.md`; the two per-format opening guides remain for convenience.
- Redacted an embedded historical signing password from the game AI brief, retaining the password placeholder.
- AI briefs and log retain their historical meaning with paths normalized to current names. Historical records of reports/assets outside this checkout remain evidence, not claimed repository files.
- No visual rendering changes were intended; no SDK builds, external downloads or hardware tests were performed during this offline restructure.
- The execution sandbox made the original `.git` directory read-only. Git moves and logical commits were made using a writable metadata copy under ignored `build/repository.git`; an incremental `build/restructure.bundle` preserves those commits for local import. The original `main` cannot be updated from this sandbox; see `documentation/VERIFICATION.md`.

### Removed redundant files

The following plain design exports are superseded by the layered mockup packages in `design-handoff/`; the old showcase page is superseded by `docs/index.html`. The duplicate game source is superseded by the complete source and tests in `apps/pixel-quest-android/`.

- `13_FINAL_20_FACES/FIGMA_10/A01_MeFilter.svg`
- `13_FINAL_20_FACES/FIGMA_10/A02_SynthwaveDrive.svg`
- `13_FINAL_20_FACES/FIGMA_10/A03_PixelQuest.svg`
- `13_FINAL_20_FACES/FIGMA_10/R01_RainWindow.svg`
- `13_FINAL_20_FACES/FIGMA_10/R02_MonsoonHills.svg`
- `13_FINAL_20_FACES/FIGMA_10/R03_SnowfallNight.svg`
- `13_FINAL_20_FACES/FIGMA_10/R04_FrostedPane.svg`
- `13_FINAL_20_FACES/FIGMA_10/R05_DeepBlue.svg`
- `13_FINAL_20_FACES/FIGMA_10/R06_Cosmos.svg`
- `13_FINAL_20_FACES/FIGMA_10/R07_EmberNight.svg`
- `13_FINAL_20_FACES/ADOBE_10/N01_AuroraSmoke.psd`
- `13_FINAL_20_FACES/ADOBE_10/N02_Mochi.psd`
- `13_FINAL_20_FACES/ADOBE_10/N03_NovaHUD.psd`
- `13_FINAL_20_FACES/ADOBE_10/N04_Orbit.psd`
- `13_FINAL_20_FACES/ADOBE_10/N06_GalaxyWarp.psd`
- `13_FINAL_20_FACES/ADOBE_10/R08_Fireflies.psd`
- `13_FINAL_20_FACES/ADOBE_10/R09_AuroraPeak.psd`
- `13_FINAL_20_FACES/ADOBE_10/R10_ThunderSky.psd`
- `13_FINAL_20_FACES/ADOBE_10/R11_GoldenShore.psd`
- `13_FINAL_20_FACES/ADOBE_10/R12_KoiPond.psd`
- `13_FINAL_20_FACES/GAME_PixelQuest_source/AndroidManifest.xml`
- `13_FINAL_20_FACES/GAME_PixelQuest_source/README.md`
- `13_FINAL_20_FACES/GAME_PixelQuest_source/build.py`
- `13_FINAL_20_FACES/GAME_PixelQuest_source/build.sh`
- `13_FINAL_20_FACES/GAME_PixelQuest_source/res/mipmap/icon.png`
- `13_FINAL_20_FACES/GAME_PixelQuest_source/src/com/nightglass/pixelquestgame/GameActivity.java`
- `13_FINAL_20_FACES/GAME_PixelQuest_source/src/com/nightglass/pixelquestgame/GameRules.java`
- `13_FINAL_20_FACES/GAME_PixelQuest_source/src/com/nightglass/pixelquestgame/GameView.java`
- `13_FINAL_20_FACES/index.html`

The asset license inventory `assets/LICENSES.txt` was folded into `THIRD_PARTY_NOTICES.md`; no attribution was intentionally discarded. `design-handoff/README.txt` was merged into `design-handoff/README.md`. No other files were deleted.
