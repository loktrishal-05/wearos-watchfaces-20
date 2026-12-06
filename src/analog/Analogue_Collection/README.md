# After the Weather

Twenty static analogue watch-face studies, led by the existing **Last Light**. The nineteen new faces each use a separately generated scene, an analogue time display, and their own combination of hand profile, marker geometry and palette. All dials are shown at 10:08 on a 466 × 466 canvas, so the visual hierarchy can be compared directly.

## Design research

- **Light gives each image a subject.** Pinterest's public rain and glass guides pointed toward a single localized light, sharp droplets, and a softer background. Nikon's water photography references informed the difference between receding foam, crisp droplet detail and longer reflections. This led to distinct still cues in Tide Line, Night Ferry and Fern Glass. These references were consulted as pages and guidance. Every new scene was generated from a text prompt. [Pinterest rain](https://guide.pinterest.com/design/theme-rain/) · [Pinterest glass and bokeh](https://guide.pinterest.com/design/swanky-bubbles/) · [Nikon long-exposure water](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/how-to-use-long-exposures-to-create-compelling-photos-of-moving-water) · [Nikon macro water](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/macro-water-drop-photography)
- **The material and scene inform the dial.** A sector-dial reference informed the separation of hour and minute readings. The actual marker silhouettes were developed for this collection. The frost, slick basalt and rail scenes called for different shapes. Wear OS guidance prioritizes visible time and keeping essential information clear of the bezel. The core hands and marks fit within the dial's inner working geometry. [Longines sector dial](https://www.longines.com/en-us/p/watch-heritage-classic-l2-828-4-53-2) · [Android watch-face design](https://developer.android.com/design/ui/wear/guides/m2-5/surfaces/watch-faces)
- **The sky stays plausible.** Aurora Fold uses vertically ribbed green curtains, Umbra uses a small corona, and Orbital Limb uses one bright atmospheric edge. NOAA and NASA references guided those subjects. The artwork is fictional and AI-generated. [NOAA aurora](https://www.swpc.noaa.gov/phenomena/aurora) · [NASA eclipse guide](https://science.nasa.gov/feature/solar-eclipse-guide/) · [NASA Earth limb image](https://science.nasa.gov/earth/earth-observatory/looking-up-and-down-during-the-eclipse-152683/)

## New faces

| No. | Face | Subject family | Dial treatment |
| --- | --- | --- | --- |
| 02 | Tide Line | Water | A fine curved scale echoes the receding tide. |
| 03 | Lantern Reef | Water | The minutes use slim caustic-like strokes beside longer hour marks. |
| 04 | Koi After Rain | Water | The hands taper like fins and the four cardinal marks anchor the turn. |
| 05 | Salt Mirror | Terrain | Square-ended indices take their geometry from cracked salt. |
| 06 | Cold Signal | Weather | Split hour markers borrow their rhythm from the railway ties. |
| 07 | Aurora Fold | Sky | A radial fan of tapered ticks picks up the shape of aurora ribs. |
| 08 | Thunder Seam | Weather | Heavy cardinal batons stay distinguishable against the storm. |
| 09 | Ember Watch | Weather | Refined warm batons pick out hours without competing with sparks. |
| 10 | Copper Orchard | Terrain | Leaf-shaped hands are paired with modest polished hour studs. |
| 11 | Canyon Aperture | Terrain | The strong hand facets echo the cut sandstone planes. |
| 12 | Lighthouse Watch | Weather | A pointed minute hand and a fine minute track echo the beam without duplicating it. |
| 13 | Night Ferry | Water | The small hour divisions are spaced like deck lights. |
| 14 | Fern Glass | Living | The slim leaves and seed-like indices share a natural taper. |
| 15 | Basalt Coast | Terrain | Chamfered hands and indices pick up the angular basalt forms. |
| 16 | Understory | Living | The luminous minute hand is the clearest diagonal on a shaded dial. |
| 17 | Ice Bloom | Living | Small faceted markers sit alongside angular frost, with brighter quarter hours. |
| 18 | Umbra | Sky | A split hand spine and thin tick arc echo the corona. |
| 19 | Orbital Limb | Sky | The central hand spine and curved scale complement the atmosphere’s thin edge. |
| 20 | Moth Hour | Living | An engraved hour hand leaves a dark centre slit reminiscent of wing veins. |

## Review and source files

- [Full contact sheet](exports/After_The_Weather_Collection.png) and [140 px contact sheet](exports/After_The_Weather_140px.png).
- Each directory under `exports/faces` has a dial PNG, an always-on PNG, a mockup and the editable active SVG. The nineteen new dials also have editable always-on SVGs.
- [Figma gallery](https://www.figma.com/design/O8a2QEhs2jaVWbF5gXjOzs?node-id=1-2) groups the twenty active dials in one board. Figma's uploader confirmed placement. The Starter plan reached its connector limit for post-upload screenshots. The exact uploaded [gallery SVG](exports/After_The_Weather_Figma_Gallery.svg) was rendered locally and remains available for import. Each dial separates its embedded image, rim, scale, hands and pivot. Individual SVGs can be imported separately for focused work.
- [Concept drafts](CONCEPT_NOTES.md) explain the scene and reading choices for all twenty faces.
- [Original generated scenes](scenes/) and [exact prompts](designs.json) record the ImageGen inputs and the design choices. The Last Light image and prompt remain in its existing study folder.
- [Verification report](exports/verification.json) records the inscribed-circle lit pixels and six hand-versus-background spot samples for each new dial. The sample measures the rendered 10:08 position. The 140 px review checks the composition at a common thumbnail size.

To rebuild, run `python src/analog/Analogue_Collection/build_collection.py` from the repository root. It uses Pillow, NumPy, Playwright and the watch mockup tooling, plus the saved Last Light baseline.

## Contest use

OpenAI ImageGen authored the new scenes, and Codex built the dial compositions and vector geometry. The current public challenge guidance requires final work created by the participant, and the saved terms restrict AI-generated primary visual identity. These are AI-assisted portfolio studies with explicit provenance. The signed-in design kit, exact safe zones and acceptance of these designs as entries remain unverified. [Hack2skill event rules](https://hack2skill.com/event/watchfacedesignchallenge2026/)
