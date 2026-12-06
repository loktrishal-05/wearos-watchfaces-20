# Cold Signal / Frostline

[Front-view comparison, with 140 px samples](Frostline_Comparison.png) · [Watch mockup](Frostline_On_Watch.jpg) · [Editable SVG](Frostline_Editable.svg) · [Figma study](https://www.figma.com/design/yghW9mRsYROoKYoX6s3n9b?node-id=1-2)

## What the previous pass did

The Crystal Edition researched Snell refraction, Fresnel reflection and dual-curved sapphire. It applied a two-surface ray tracer across the collection and made tilted renders to show edge thickness. Its front-view model displaced the image by up to 5.38 px, and set a restrained softbox reflection over it. Three scene plates were also corrected. That work tested the optics, but the biggest visible front-view change was the reflected strip. [Previous research and artifact audit](../Crystal_Edition/RESEARCH_AND_AUDIT.md)

## Research and plan for Frostline

- Box-shaped sapphire gave the dial a thick curved shoulder with a straight-on silhouette and a visible edge. The design keeps that bend near the perimeter, so the centre remains usable at wrist size. [Grand Seiko box-shaped sapphire reference](https://www.grand-seiko.com/uk-en/collections/elegance/e3) · [Edmund Optics prism geometry](https://www.edmundoptics.com/knowledge-center/application-notes/optics/introduction-to-optical-prisms/)
- Surface frost is a deposition of small crystals. Frostline places that texture along the lower-left glass edge. The red railway signal stays on the far plane. Small meltwater beads at the lower right bend details from the same scene. [National Weather Service frost reference](https://www.weather.gov/source/zhu/ZHU_Training_Page/fog_stuff/Dew_Frost/Dew_Frost.htm) · [Nikon water-drop photography](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/tiny-bubbles-photographing-water-droplets)
- The hand stack needs its own depth cue. The existing vectors keep their shape and 10:13:37 position, each casting a separate shadow offset toward the upper left. The comparison uses the same corrected source scene and time.

## Built

Frostline has four separate new layers named for the crystal shoulder, raised-hand shadows, refracted meltwater and surface frost. The shoulder uses a stronger, designed edge remap with a separate reflected sample of the scene. The water beads use curved normals and refraction; their small highlights are separate from the broad previous softbox stripe. The frost raster is an OpenAI ImageGen asset with true alpha, colour-graded for the scene. Its exact prompt and original are included.

The active PNG is 466 × 466. The foreground layers and hand vectors were verified in the SVG, and the result was inspected at export and thumbnail sizes. Figma confirmed the SVG import. Its Starter-plan limit capped post-import screenshot inspection. Frostline is a focused, static AI-assisted Cold Signal study.

To rebuild in the original workspace, run `python 08_AI_Personal_Version/Cold_Signal_Frostline/build_frostline.py`.
