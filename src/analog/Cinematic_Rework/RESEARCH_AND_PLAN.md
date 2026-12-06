# Cinematic analogue rework

Umbra and Last Light are the accepted reference points. This rework covers the other eighteen faces. Each gets a new camera composition, a material treatment and a separately designed hour, minute and seconds display. The original files stay in their original collection.

## Research translated into decisions

- A credible night scene gives each highlight a source. The ASC’s lighting and atmosphere references show how practical lights and haze reveal depth. Cold Signal therefore gets one red signal, soft distance haze and cross-lit foreground snow. The scenes use this principle with different optics and subjects. [ASC remote-location lighting](https://theasc.com/article/shot-craft-remote-location-lighting/) · [ASC atmosphere reference](https://cdn.theasc.com/Atmos-Report_ASC-FINAL-021821.pdf)
- Lens focus and shutter speed affect what feels near and what feels fast. Snow in front of the focal plane can be soft and large, while flakes near focus retain structure. Cold Signal uses a projected field of particles at several depths, with exposure streaks and a red tint near the lamp. [Blender camera and depth of field](https://docs.blender.org/manual/en/latest/render/cameras.html) · [Nikon motion photography](https://www.nikonusa.com/learn-and-explore/c/tips-and-techniques/capturing-or-freezing-motion-in-photos)
- Glass transmits the scene while reflecting more at shallow angles. The crystal treatment will concentrate specular light at the edge, model milder reflections in the centre and use softer highlights where the surface is misted. Foreground particles, recessed dial edge and crystal reflections belong on separate layers. [Blender Principled BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html)
- Contrasting facets help hands read against varied ground. Wider or more sculptural hour forms, longer minute tips and separate seconds mechanisms will distinguish the dials geometrically. Some faces use a central seconds hand, some use a travelling perimeter element, and others use a small seconds dial. [Grand Seiko design principles](https://www.grand-seiko.com/us-en/worldofgrandseiko/design/grandseikostyle) · [Android watch-face guidance](https://developer.android.com/design/ui/wear/guides/m2-5/surfaces/watch-faces)

## Execution sequence

1. Make a new scene per dial with enough dark space for a specific planned hand position.
2. Build Cold Signal first as the snow and depth proof. Inspect its full-size dial, case mockup and face at 140 px.
3. Apply the layering method across the other seventeen using their own optical effects and hand profiles. Keep the accepted two as references.
4. Export static 466 × 466 previews, always-on alternatives and the editable SVG sources. Verify the pointer geometry, rendered contrast samples, lit-pixel measurements and the Figma gallery placement. Keep the static work labelled as an AI-assisted study.
