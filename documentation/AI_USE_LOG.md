# AI use record

This historical record covers exploration and personal designs. Path labels have been normalized to the current layout; references to earlier external reports are historical and those reports are not part of this repository.

# AI USE LOG (required by T&C clause 6.3; keep for at least 12 months after results)

Keep this honest and complete. Add a row every time any AI tool touches anything related to the entry.

| Date | Tool | What it was used for | Output kept? | Entered the entry? | Notes |
|---|---|---|---|---|---|
| 7 Nov 2026 | Claude (Anthropic) | Research: challenge rules, platform guidelines, studies, user problems, competitor landscape | Yes (reports in `02_Supporting_Reports`, `01_FINAL_REPORT`) | No (planning documents only) | Ideation and preparation |
| 7 Nov 2026 | Claude | Planning, requirements, risk analysis, roadmap, evaluator Q&A, templates | Yes | No | |
| 7 Nov 2026 | Claude | Concept ideation: "Calm Dial" thesis; "Night Glass" art-direction brief | Yes (`04_Concept_Development`) | No (ideas only; final design to be drawn by you) | Concept exploration, T&C 6.1(c) |
| 7 Nov 2026 | Claude | Drafted a support email in Gmail; later deleted at your request | Deleted | No | |
| 7 Nov 2026 | Claude | Read the public event page, T&C and Participant Handbook through your browser | n/a | No | The Design Kit was NOT read by the assistant |
| 7 Nov 2026 | Claude | Pinterest browsing for inspiration (no downloads) | No | No | |
| 7 Nov 2026 | Claude (with ffmpeg and Python image tools, run locally) | Analysed 4 reference videos and 7 reference images: frame sampling, lit-pixel and luminance measurements, palette sampling | Notes only (`04_Concept_Development/Reference_Videos_Analysis_and_Choices.md`) | No | Reference analysis; videos were not copied into the project |
| 7 Nov 2026 | Claude (Figma connector) | Created an **empty** Figma file with 3 pages and 10 named empty sections (structure only; no shapes, text, colours or styles) | File at figma.com/design/0b3fMNASKQaH1DhEe6iMZp | Structure only | All artwork to be drawn by you |
| 7 Nov 2026 | Claude | Wrote the Figma hand-build guide and concept refinement (Lamplight idea, state mapping, colourway directions) | Yes (`04_Concept_Development`) | No (ideas and technique only) | Concept exploration, T&C 6.1(c) |
| 7 Nov 2026 | OpenAI Codex CLI image generation (ChatGPT login), run by Claude at your request | Generated ONE private mood-reference image (rain droplets on a dark window, one warm lamp) from a text prompt with no Titan materials, brands or people | Yes, `04_Concept_Development/mood_ai_private/AI_REFERENCE_ONLY_mood_rain_glass_01.png` | **No.** Reference only; never imported, traced or submitted | Ideation (T&C 6.1(c)). Disclose in the submission if asked about tools used |
| 7 Nov 2026 | Claude | Wrote local measurement tools (`07_Tools/wfdc_check.py`: lit-pixel %, contrast, colour-blind simulation, glance-test scoring) | Yes | No (tools only) | Runs locally; no data uploaded |
| 7 Nov 2026 | Claude (Figma connector) | Placed two plain starting shapes in section 03: an 800x800 frame with a flat dark placeholder fill and a 260x300 oval with a flat grey placeholder fill. No gradients, effects, highlights or any droplet styling | In the Figma file | Starting primitives only; the droplet's look is created by you | Disclose that the assistant created the blank frame and oval |
| 7 Nov 2026 | Claude (Figma connector) | **Designed and built a complete AI-made watch face ('Night Glass') in a SEPARATE Figma file** (figma.com/design/OJ2TyNa3hFKzS1gauhIFxX): droplets, lamp glow, hands, battery arc, states, recolours. Done at the user's request for personal watch use | Yes (`08_AI_Personal_Version`) | **NO.** Not for the Titan contest; must not be copied, traced or rebuilt into the entry | Entirely AI-made. Disclose truthfully if ever asked |
| 7 Nov 2026 | Claude (local Python, Android SDK build tools) | Converted the AI-made Night Glass design into a working Wear OS Watch Face Format package: rendered image layers, wrote the face XML, built and signed an APK | Yes (`src`) | **NO.** Personal use only; not for the Titan contest | Entirely AI-made; not tested on a device yet |
| 7 Nov 2026 | Claude (Android SDK tools) | Installed the Android emulator and the Wear OS 5 system image (about 4 GB in the locally configured Android SDK), created a virtual watch, installed and tested the AI-made face on it | Screenshots in `src/emulator_screenshots` | NO. Personal test only | Authorised by the user |
| 7 Nov 2026 | Claude (local Python, Android SDK tools) | Built 20 AI-made Wear OS watch face designs with live rain across the display; installed on the emulator; tested four live | Yes (`src/APKs`, `src20`) | **NO.** Personal use only; not for the Titan contest | Entirely AI-made |
| 7 Nov 2026 | OpenAI Codex CLI image generation (12 scene images) plus Claude (local Python, Android SDK tools) | Generated 12 sharp background scenes and built 12 realistic Wear OS watch faces with refracting droplets and live themed motion; tested on the emulator | Yes (`10_WATCHFACES_READY`, `src/scenes_ai`, `src12`) | **NO.** Personal use only; not for the Titan contest | Entirely AI-made |
| | | | | | |

**Rules of thumb:** AI may help with ideation, textures, scenery and non-primary decoration (T&C 6.1). It may not create layouts, compositions, illustrations, typography systems, icons or UI, and the entry's primary visual identity must be human-made (6.2). Never feed Titan Materials into AI tools that retain or train on inputs (6.2(f)).

## 7 Nov 2026 - N-series (personal watch only, not contest)
- Codex image generation: 2 generic backgrounds (cozy room, rooftop sunrise): scenes_ai/scene_13.png, scene_14.png (scene_13 used by N02 Mochi). No Titan material.
- Claude wrote the code that draws the original kitten Mochi and the faces N01-N05 (engine/). Not for the Titan contest.
- 7 Nov 2026: tap-effect frames for R01-R12 drawn by code (engine/touch_fx.py); showcase videos composed locally (engine/composite_touch.py). No new AI image generation. Personal use only.

- 7 Nov 2026: N06 Galaxy Warp built from the user's own image (Downloads/galaxy.jpg); shatter/warp frames and star dust drawn by code (engine/galaxy.py). No new AI image generation. Personal watch only, not the Titan contest.

## 9 Nov 2026 - v2 rebuild (personal watch only, NOT for the Titan contest)
- All Codex/AI-generated images were removed from the faces (old R-series photo scenes, scene_13/14) and moved to `_ARCHIVE_AI_made_old_R_series/`. R01-R12 were rebuilt as v2 with every pixel drawn by code (faces/).
- Code for R02-R12 (faces/r02..r12_*.py) and the PSD exporter (faces/export_psd.py) was written by OpenAI Codex CLI from Claude's brief (BRIEF.md); Claude wrote kit.py, R01, A01 Me-Filter, A02 Synthwave, A03 Pixel Quest, room_scene.py, export_n.py and reviewed/fixed Codex output. No image-generation tool was used.
- N06 uses the user's own image (Downloads/galaxy.jpg).
- Layouts, typography and icons of these faces were produced with AI assistance, so they must NOT be submitted to the Titan challenge (T&C bar AI-generated layouts/typography/UI). Figma frames: https://www.figma.com/design/FO5kIIrkznop5EeNWaLFG6 ; Adobe PSDs in src/build/adobe/.

## 9 Nov (later) - changes on user request
- R01 Rain Window: earlier AI-made rainy-window background restored (personal watch only; this face can never be a Titan entry). N05 Liquid Hour removed from the set (archived). R12 Koi Pond: 4 small koi swim around the pond (code-drawn). Set is now 20 faces: 10 Figma (SVG) + 10 Adobe (PSD).

## 9 Nov (night) - realism pass, on user request (personal watch only)
- Codex (OpenAI) wrote: the Pixel Quest Android game app (apps/pixel-quest-android), R10 Thunder Sky face and R05 Deep Blue face code (realistic). Claude wrote photo3d toolkit, R02, R09, R12 koi animation, A01 3D face-mesh avatar, reviewed/fixed Codex output (lightning scheduling, tap layers).
- Web assets: Poly Haven CC0 HDRIs (misty_pines, qwantani_night, red_hill_cloudy), NOAA public-domain reef photo. A01 uses the user's own webcam photo locally (never uploaded).
- Still not eligible for the Titan entry (AI-assisted layouts/images).

## 9 Nov 2026 - Repository maintenance

OpenAI Codex reorganized source and published artifacts, updated paths and wrote documentation and offline validation tools. No design visuals or GitHub Pages files were changed. External downloads, Android builds and physical-watch verification were not performed.

## 9 Nov 2026 - Contest-rule compliance pass: fonts replaced by OFL fonts, inner-circle audit

- Codex updated generator layouts for the bundled SIL OFL 1.1 fonts and moved or shrank live time/data/icons/gauges into the 185 px inner circle. Native WFF device font families were retained.
- All 20 faces were rebuilt, signed, passed the visible-content radius audit and launched/recorded on the Wear OS emulator; measurements, emulator captures and verification results are retained in `documentation/compliance/compliance_audit.txt` and source-workspace `emulator_checks/` (not included here).
- No image generation was used; existing backgrounds, model and code-drawn art were retained. Font sources and full OFL notices are documented in `assets/fonts/FONTS_LICENSES.md`.

These checks do not change the earlier disclosure that AI-assisted layouts/typography are not eligible as hand-made contest entries.

## 9 Nov 2026 - Offline compliance sync into the restructured repository

OpenAI Codex ported the supplied font/layout fixes, audit and recording tools while preserving the current path handling; synced rebuilt artifacts and Pages media; and updated credits, build notes and compliance evidence. The ported audit reproduced all 20 supplied after measurements from read-only source resources. Offline link, syntax, helper/font, artifact-hash and repository checks passed. No network, fresh rendering/build/signing, emulator recording or physical-watch tests were performed during this sync.
