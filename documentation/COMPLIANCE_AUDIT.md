# Compliance audit — v1.0.1

The supplied 9 November 2026 compliance pass rebuilt, signed, launched and recorded all 20 faces. Its before/after data reports **20/20 PASS** at radius 185 px around (225, 225) on a 450 × 450 canvas. The largest final radius is **184.288 px** (A02 Synthwave Drive). The standalone Pixel Quest game is unchanged.

Evidence: [before JSON](compliance/compliance_before.json), [after JSON](compliance/compliance_after.json), [text report](compliance/compliance_audit.txt), [ported audit tool](../tools/audit_inner_circle.py). These are retained source-workspace measurements, not a claim that every generator was rebuilt again during the repository sync.

## Rules and verification scope

- **Time present:** the resource audit requires a live hour transform in every face.
- **Data inside radius 185:** all time/date/data sprites, gauges and launch icons include every digit/state, nonzero alpha (including glows), visible pixel corners and full rotation/progress envelopes. Unknown resources fail; only the explicit per-face decoration/effect/hit-target allowlist is excluded.
- **Native text:** emulator Roboto/Roboto Mono metrics cover English dates, 0–999999 daily steps, 0–100 battery, and top/bottom ink alignment. Other locales, larger step counts or different device metrics require a new audit.
- **Free-for-commercial-use fonts:** sprite/handoff fonts and the legacy embedded mono font use the seven bundled SIL OFL 1.1 families. Full notices and Google Fonts sources are in [font licenses](../assets/fonts/FONTS_LICENSES.md). Compatibility filenames contain the OFL replacements. Native WFF families remain device fonts.
- **No logos:** the supplied compliance pass reports no logos in the face artwork. This is a visual review rule, not a logo detector in the radius tool; backgrounds and model art are outside its data-radius measurements.

The source pass also verified emulator installation, launch, crash logs and clean recordings. Raw emulator screenshots/logs remain in the source workspace; the published recordings are in `dist/videos/`. This pass does not establish contest eligibility: the existing AI-use and third-party-asset disclosures still apply.

During the offline repository sync, the ported audit independently reproduced all 20 after measurements exactly from the existing source resources. Source resources were read only; device-font copies, newly computed text masks and recheck output stayed under ignored `build/compliance/`. This checks the ported audit against the approved resources without rebuilding the generators or launching the emulator again.

## Maximum visible data radius (px)

| Face | Before | After | Result |
|---|---:|---:|---|
| A01_MeFilter | 229.379 | 181.915 | PASS |
| A02_SynthwaveDrive | 229.072 | 184.288 | PASS |
| A03_PixelQuest | 227.528 | 182.464 | PASS |
| R01_RainWindow | 233.431 | 183.098 | PASS |
| R02_MonsoonHills | 204.022 | 178.025 | PASS |
| R03_SnowfallNight | 207.964 | 177.406 | PASS |
| R04_FrostedPane | 184.177 | 184.177 | PASS |
| R05_DeepBlue | 201.062 | 183.068 | PASS |
| R06_Cosmos | 199.389 | 182.360 | PASS |
| R07_EmberNight | 178.519 | 178.519 | PASS |
| R08_Fireflies | 190.924 | 181.747 | PASS |
| R09_AuroraPeak | 196.698 | 172.169 | PASS |
| R10_ThunderSky | 196.977 | 182.529 | PASS |
| R11_GoldenShore | 191.366 | 179.725 | PASS |
| R12_KoiPond | 201.249 | 179.524 | PASS |
| N01_AuroraSmoke | 226.020 | 179.627 | PASS |
| N02_Mochi | 197.274 | 182.727 | PASS |
| N03_NovaHUD | 225.858 | 180.499 | PASS |
| N04_Orbit | 226.073 | 181.177 | PASS |
| N06_GalaxyWarp | 229.654 | 181.069 | PASS |

Reproduce with `python tools/audit_inner_circle.py` after rebuilding and supplying the emulator fonts. Reports/cache remain under `build/compliance/`; see [build instructions](BUILD.md#inner-circle-audit-and-emulator-recordings).
