# Night Glass / Lamplight

This is an AI-assisted analogue design study. The active and always-on frames are 466 × 466 px, round and static, shown at 10:08. The active dial uses a dark window with one amber light behind the lower-right glass. A warm hour hand and a longer cool minute hand sit against the clear centre. The fine outer rim follows the glass, while the minute scale and twelve hour markers sit inside it. The always-on design keeps the hand shapes and hour markers on black. [Editable Figma study](https://www.figma.com/design/ZXH3SgYOyeeibhgpMqKb0q?node-id=1-2)

## Research and art direction

- Several rain treatments were considered. Even coverage competes with the hands, and full-screen amber reads as a warm filter. The selected composition concentrates sharp drops and one warm pool on the right, with cooler pinpoints in the upper left. Pinterest’s public rain and glass guides informed the contrast between sharp refractive detail and blurred surroundings. Direct Pin search and the linked individual Pin were inaccessible. No Pinterest image was downloaded or used as an input. [Pinterest rain guide](https://guide.pinterest.com/design/theme-rain/) · [Pinterest glass and bokeh guide](https://guide.pinterest.com/design/swanky-bubbles/)
- Tom Bol’s macro photography guide describes controlling reflection and depth through focus and a light placed behind the water. The design uses a similar separation of planes with a background lamp, sharp surface drops and a quiet plane for time. [Nikon macro water photography](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/macro-water-drop-photography)
- Sector dials informed the general use of a distinct minute register and hour markers. The cut-facet hand shapes, palette, weather layer and spacing were created for this study. The 12, 3, 6 and 9 markers are stronger than the other hour batons so the dial can be oriented at small sizes. [Longines sector-dial reference](https://www.longines.com/en-us/p/watch-heritage-classic-l2-828-4-53-2) · [Android watch-face guidance](https://developer.android.com/design/ui/wear/guides/m2-5/surfaces/watch-faces)

## Files and checks

- `Lamplight_Presentation.png` shows both Figma states at the same size.
- `Lamplight_Active_466.png` and `Lamplight_Always_On_466.png` are direct Figma exports on black. Both were checked for dimensions, round composition and a single static frame.
- `Lamplight_140px.png` is a wrist-scale proxy. The main hands and cardinal markers remain visible at this size.
- `Lamplight_On_Watch.jpg` uses the existing project’s generic watch case mockup.
- `rain_glass_imagegen.png` is the original glass raster from OpenAI’s built-in image generation. The exact prompt is in `imagegen_prompt.txt`. The image and each dial part occupy separate Figma layers.
- The local `wfdc_check.py` measured **3.33%** lit pixels in the always-on export at RGB channel threshold 24. This is a static image measurement using the local tool and its inscribed-circle mask.

## Contest status

The background, rain treatment and time display in this prototype are AI-generated or AI-authored. The public event page requires the final work to be created by the participant. The saved participant terms also limit AI-generated primary visual identity and require disclosure. To carry this direction into a participant-authored design, use your own wet-window photograph or hand-drawn droplets, choose the crop and light placement yourself, and redraw the dial and hands in Figma. Keep that design history and disclose this concept study. The signed-in kit’s precise safe zones and upload rules still need verification. [Hack2skill event and FAQ](https://hack2skill.com/event/watchfacedesignchallenge2026/) · [Saved participant terms](../../03_Official_References/Titan_WFDC2026_Participant_TnC.txt)
