# Restructure verification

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
