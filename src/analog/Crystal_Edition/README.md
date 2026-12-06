# After the Weather — Crystal Edition

This edition applies a new double-curved crystal treatment to eighteen cinematic dials. Last Light and Umbra remain as reference faces in the gallery. The display times, editable pointers and always-on states carry over from the cinematic edition. The scenes for Lantern Reef, Cold Signal and Ice Bloom were corrected after inspection.

## Open first

- [Cold Signal crystal study](exports/Cold_Signal_Crystal_Study.png) shows the previous dial, the new front view, and the 28° view with a visible edge.
- [Refraction check](exports/Crystal_Refraction_Check.png) shows the same test grid through both optical settings.
- [All twenty faces](exports/Crystal_Edition_Collection.png) includes the two retained references.
- [Scene corrections](exports/Scene_Corrections.png) compares the three targeted edits.
- [Research and audit](RESEARCH_AND_AUDIT.md) records the references and limitations. [Exact ImageGen edit prompts](EDIT_PROMPTS.json) accompany the three preserved corrected sources.

## Source files

Each folder under `exports/faces` includes a 466 × 466 layered active SVG, its rendered PNG, the always-on source and PNG, a watch mockup, and a 28° ray-traced view. The three editable Figma board SVGs are under `exports`. [Crystal.obj](exports/Crystal.obj) and `Crystal.mtl` hold the watertight 3D surface mesh and its material. The glass geometry uses millimetres. [Optical checks](exports/verification.json) include thickness, Fresnel values and measured sampling displacement.

Figma confirmed placement of [Board 1](https://www.figma.com/design/tdrGuYYsA9jMvocFdMdHnN?node-id=1-1103), [Board 2](https://www.figma.com/design/tdrGuYYsA9jMvocFdMdHnN?node-id=1-360) and [Board 3](https://www.figma.com/design/tdrGuYYsA9jMvocFdMdHnN?node-id=1-2). Its Starter-plan limit capped remote screenshot checks. The exact uploaded SVGs and face renders were verified locally. The lowest median contrast across the two hands in the six sampled positions per dial was 9.3:1.

To rebuild inside the original workspace, run `python 08_AI_Personal_Version/Crystal_Edition/build_crystal.py`. The script uses the cinematic SVG originals, the retained references, the corrected ImageGen files, and the workspace's existing Python rendering packages. For Cold Signal only, append `--face 06`.

The face artwork is a disclosed AI-assisted study. The optics tool simulates a piece of glass and its visual effect. These files are static artwork and 3D reference geometry. The measured distortion is for the simulated geometry.
