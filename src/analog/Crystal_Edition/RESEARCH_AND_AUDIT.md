# Crystal edition research and scene audit

## What informed the model

- Snell refraction changes ray direction at each interface. Fresnel reflectance varies with the viewing angle. The ray tracer computes both, then traces one internal reflection back out through the front cap. [Physically Based Rendering, specular reflection and transmission](https://www.pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission)
- Dual-curved sapphire with an inner anti-reflective coating exists in watch construction. Edmund lists a refractive index of 1.77 for its sapphire window. The study uses 1.77 as a single-index approximation and independently chooses its 38 mm diameter, curvature and thickness. Studio strip-light position and coating strength are artistic settings. [Grand Seiko sapphire specification](https://www.grand-seiko.com/in-en/collections/sbgh299g) · [Edmund sapphire window](https://www.edmundoptics.com/p/381mm-diameter-uncoated-sapphire-window/6056/)
- For the optical test, the same grid is projected through the same shape first with index 1.00 and then with 1.77. A separate angled render shows the front cap and cylindrical edge over the housing. The model is a visualization and includes approximate lighting, coating and material properties. [Blender glass shader documentation](https://docs.blender.org/manual/en/5.0/render/shader_nodes/shader/glass.html)

## Scene audit

The eighteen scene plates were inspected together and the three most visible plausibility issues were corrected in place through ImageGen edits of the existing scenes. The other fifteen scenes reuse their original plates. These are fictional design illustrations. A visual check can identify specific errors and distracting artifacts, while leaving finer physical and anatomical detail uncertain.

| Face | Visual finding and correction |
| --- | --- |
| Lantern Reef | The previous close frontal animal had an exaggerated cavity and confusing folds. The revised animal banks into a three-quarter view, with a closed terminal mouth, two pectoral fins, two rolled cephalic lobes and a visible slender tail. [NOAA manta reference](https://www.fisheries.noaa.gov/species/giant-manta-ray) |
| Cold Signal | The lever and signal read as fused together. The revised light stands on an independent hooded post and footing beside the track. The red reflection on the rails remains. [Network Rail signals explained](https://www.networkrail.co.uk/stories/signals-explained/) |
| Ice Bloom | Tall translucent forms looked like glass sails. The revised scene has short branching crystals anchored along the surface of a shallow ice fracture, with bubbles beneath. [National Weather Service frost reference](https://www.weather.gov/source/zhu/ZHU_Training_Page/fog_stuff/Dew_Frost/Dew_Frost.htm) |

Moth Hour and Orbital Limb were checked against primary descriptions of luna moth features and Earth's thin atmospheric limb. No additional image edit was selected for these faces. [U.S. Fish and Wildlife Service](https://www.fws.gov/species/luna-moth-actias-luna) · [NASA Earth limb](https://science.nasa.gov/earth/earth-observatory/viewing-earths-limb-3338/)

## How to read the files

Scene, distant particles, metal well, close particles and reflected light remain separable layers. The minute scale and all time indicators remain vectors with a small alignment scale for the front view. In the angled proof renders, light bends through both caps over a rasterized dial. The watertight OBJ contains the exact two caps and cut edge in millimetres. The SVG previews show the optical treatment baked into the transmitted images. A live procedural refraction effect would require a renderer rather than standard SVG or Figma fills.
