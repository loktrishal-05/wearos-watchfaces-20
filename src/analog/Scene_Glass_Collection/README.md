# After the Weather / Scene Glass

Start with [the 20-face collection](exports/Scene_Glass_Collection.png). Compare the previous and current face straight on at 140 px on [sheet 1](exports/Before_After_1_140px.png) and [sheet 2](exports/Before_After_2_140px.png). Larger side-by-side comparisons with watch mockups are available for [Tide Line](exports/02_Detail_Comparison.png), [Lantern Reef](exports/03_Detail_Comparison.png), [Night Ferry](exports/13_Detail_Comparison.png) and [Ice Bloom](exports/17_Detail_Comparison.png).

Each named folder inside `exports/faces` contains a 466 × 466 active PNG, a layered active SVG, an always-on PNG and a watch mockup. Seventeen faces received new glass treatments. Cold Signal uses the Frostline study. Last Light and Umbra are retained references. The 18 revised faces also include the existing editable always-on SVG.

The analogue hands, seconds and dial indices are editable SVG vectors. The backgrounds and individual foreground glass effects are embedded raster layers. These are static AI-assisted design studies. See [research and design decisions](RESEARCH_AND_PLAN.md) and [local export measurements](exports/verification.json).

The reviewed Thunder Seam and Basalt Coast now use short, irregular rain droplets and a darker coastal bevel. These before-and-after sheets compare the corrected designs directly with the first Scene Glass version. [Thunder Seam](exports/08_Detail_Comparison.png) · [Basalt Coast](exports/15_Detail_Comparison.png)

Figma confirmed the import of the three initial SVG boards and a separate board with the two corrected faces. The Starter plan blocked remote screenshot verification. Open [the corrected Thunder Seam and Basalt Coast board](https://www.figma.com/design/iEWnLTsrEFZiCyR7lWvUk2?node-id=2-2), [original board 1](https://www.figma.com/design/iEWnLTsrEFZiCyR7lWvUk2?node-id=1-1182), [original board 2](https://www.figma.com/design/iEWnLTsrEFZiCyR7lWvUk2?node-id=1-382) or [original board 3](https://www.figma.com/design/iEWnLTsrEFZiCyR7lWvUk2?node-id=1-2).

Rebuild with `python 08_AI_Personal_Version/Scene_Glass_Collection/build_scene_glass.py` from the workspace root. The script uses the existing workspace's Python render tools and previous local art exports.
