# Repository verification

## v1.0.1 compliance sync — 2026-11-09

The compliance pass was synced offline into the existing `main` checkout. The historical metadata-copy workaround below describes v1.0.0; it is not needed for this sync. No network operations were used, and the source workspace was not modified.

| Check | Result |
|---|---|
| `python tools/check_links.py` | PASS: 231 local/documentation targets, zero broken links |
| `python -m compileall -q src apps tools` | PASS |
| `python tools/check_source.py` | PASS: 60 Python files parsed, 24 safe module imports; font copies, font loading, output paths and audit self-checks pass |
| Active machine paths | PASS: no user-specific paths or Windows-font loading; one explicitly historical removed-dependency note in BUILD |
| Publishable file size and tracked exclusions | PASS: largest file 15,338,534 bytes; no files over 95 MB, tracked signing keys, HDR/GLB/VRM files or node_modules |
| README APK inventory and archive integrity | PASS: all 21 listed APKs exist; all ZIP CRC checks pass; Pixel Quest game bytes unchanged |
| Pages references | PASS: 101 local targets including generated media paths, frame images and the game; GitHub links retain `loktrishal-05/wearos-watchfaces-20` |
| Source/protected-file hashes | PASS: 300 source hashes unchanged; Pages game, `.nojekyll` and the existing handoff README preserved |
| Artifact/font mirrors | PASS: matching file sets and SHA-256 hashes, excluding duplicate opening notes/archives and protected README files |
| Font inclusion | PASS: 42 font/license/mapping files, none ignored; about 10.1 MiB including compatibility copies |
| Radius audit reproduction | PASS: all 20 supplied after measurements reproduced exactly from existing source resources with the ported tool; maximum 184.288 px |

New measurements used read-only source resources and device-font copies/cache under ignored `build/compliance/`. The supplied reports are retained in [compliance evidence](COMPLIANCE_AUDIT.md). Generators keep the restructured asset paths, environment-based SDK/JDK configuration, signing placeholders and `build/` outputs. Changes are committed locally on `main`; the human handles pushing.

Not rerun during this sync: full generator rendering/Android builds, signing, emulator install/recording, physical-watch tests, visual logo review or live website checks. Supplied rebuilt artifacts and emulator results were used. The font/radius rules do not remove the existing AI-use or asset-license limitations. External links were not fetched. Bash syntax checking remains subject to the sandbox restriction described in the historical record.

## Historical v1.0.0 restructure verification

Starting commit: `6a4ab3222f7296f4ae0933bbcdc91194e6f2ffcf` (main).

## Offline results

| Check | Result |
|---|---|
| Original Git status clean and commits attached to original main | FAIL: sandbox permits reading `.git`, but rejects creating `.git/index.lock` |
| Logical commits in writable metadata copy | PASS: `build/repository.git`, branch main; export in `build/restructure.bundle` |
| Files larger than 95 MB | PASS: none in the release tree; largest is 15,338,678 bytes |
| Tracked keystores, JKS, HDR, GLB, VRM, node_modules | PASS: none |
| Obsolete directory names outside history notes | PASS: no matches |
| Markdown links and HTML image/link attributes in Markdown | PASS: 195 targets checked, zero broken local links |
| GitHub Pages tree | PASS: `git diff --stat <starting-commit> HEAD -- docs` is empty in the prepared commits |
| Required licenses, contribution notes, changelog and documentation | PASS |
| `python -m compileall -q src apps tools` | PASS |
| AST parse check | PASS: all 58 Python files |
| Safe module imports | PASS: 22 modules |
| Published face/game count | PASS: 20 face APKs plus PixelQuest_Game.apk |

The path scan used `rg -n` across non-ignored text files for the obsolete directory names listed in the architecture history, excluding only `CHANGELOG.md` and `documentation/ARCHITECTURE.md`. Result: **no matches** (exit code 1). This includes site files; `docs/` was neither regenerated nor edited.

Imported successfully: `wfpack`, `fx`, `toon`, `nfaces`, `touch_fx`, `touch_fx2`, `kit`, `photo3d`, `mockup`, `faces_data`, `export_psd`, `export_svg`, `room_scene`, `galaxy`, `grab`, `grab2`, `make_package`, `r10_thundersky`, `r10_test`, `gen_scenes13`, `build_catalog`, `check_links`. Assertions check repository/output roots, canvas size, face count, catalog reproducibility and link-parser behavior. Remaining executable generators, builders and experiments were parsed rather than imported because they can render, sign, launch browsers or overwrite files at import time. Importing the scene/SVG helpers only creates ignored output directories; no assets are generated.

## Attach the prepared commits to the original main

All moves were performed with `git mv` using a writable copy of Git metadata inside the repository. The original index, refs and objects could not be written. The incremental bundle includes the logical commits after the starting commit, and requires that starting history to be present.

From this repository in an ordinary terminal, after reviewing the files and confirming original main is still at the starting commit:

```bash
git fetch build/restructure.bundle main
git reset --mixed FETCH_HEAD
git status --short
```

The fetch is local and needs no network. The mixed reset attaches the prepared history to the current branch and updates the index; it leaves working files in place. Keep any intervening user changes and review their status before committing or pushing. The prepared metadata copy itself has a clean working tree when checked with `git --git-dir=build/repository.git --work-tree=. status --short`.

## Not verified

No network operations, downloads, dependency installation, full Android builds, signing, new image rendering, emulator interactions, physical-watch testing or live website checks were performed. Bash syntax checking was attempted but Git Bash could not start in the sandbox (CreateFileMapping, Win32 error 5); shell scripts remain unverified by Bash. External license/download links were documented from supplied records and were not fetched. Missing private source backgrounds prevent a complete public-source rebuild of R01/N06; published APKs and previews remain available. Current visual assets were retained byte-for-byte through moves; render equivalence after a future full rebuild remains to be checked with the original fonts and inputs.
