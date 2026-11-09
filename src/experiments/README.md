# Experiments and alternatives

These scripts are retained as evidence of design iteration and AI-assisted work. They are excluded from the release build; running them can overwrite the corresponding face under ignored `build/`.

- `r05_deepblue_codex_v3_REJECTED.py`: rejected NOAA reef alternative; the release uses a manta image.
- `r09_auroralpeak_v3_REJECTED.py`: rejected aurora treatment; the earlier approved look is retained.
- `a01_avatar3d.py`: earlier photo/procedural avatar. The current glTF renderer still extracts its background/compositing helpers, so keep this file and its helper function boundaries intact.
- `a01_avatar_vrm.py`: alternative VRoid model renderer, requiring a separately obtained model.
- `t_a01v4.py`, `t_a01v5.py`: avatar contact-sheet drivers; require renderer dependencies and model files.
- `r10_test.py`: alternative storm iteration.
- `build_legacy_showcase.py`: historical simple showcase/video builder, superseded by the active site builders; kept for reproducibility and writes only to `build/legacy-showcase/`.
- `showcase_reference.png`: historical showcase reference image whose redundancy could not be established.

The current avatar entry point is `src/realistic/a01_avatar_glb.py`. Experiments retain their original visual behavior; their path adjustments only follow the repository layout.
