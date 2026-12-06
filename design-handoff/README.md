# Design handoff

20 SMARTWATCH FACES - personal project (Wear OS), 10 in Figma format + 10 in Adobe format, each shown on a watch mockup.

figma  : layered SVG (open/drag into Figma) + mockup PNG + flat PNG + live video per face + ALL_10_BOARD.svg + ALL_10_OVERVIEW.png
adobe  : layered PSD (open in Photoshop) + mockup PNG + flat PNG + live video per face + ALL_10_OVERVIEW.png

Notes
- These are AI-assisted personal watch-face designs (Claude + Codex wrote the code). They are NOT hand-made contest entries and must not be submitted to the Titan Watch Face Design Challenge.
- Photo credits: R02/R10 Poly Haven panoramas (CC0); R05 manta photo by Arturo de Frias Marques (CC BY-SA 4.0, Wikimedia Commons); R01 background is an AI-made image; N06 uses the owner's galaxy image; A01 avatar = free Mixamo 'Michelle' glTF from the three.js examples.
- The faces run on Wear OS 4/5 watches (APKs are in the separate dist folder). Mockup watch drawn by code.

## Figma

HOW TO OPEN IN FIGMA
1. In Figma press Ctrl+O / File > Import... or just drag a *_WITH_MOCKUP.svg file (or ALL_10_BOARD.svg for all ten at once) onto the canvas.
2. Every layer arrives as its own named group: Studio background, Strap, 'Watch face (layers)' (all design layers inside, named 00..NN), Watch case, Glass reflection.
3. *_DESIGN_ONLY.svg = the same face without the watch (450x450, circle-clipped).
4. *_mockup.png = ready picture for chats/slides, *_flat_450.png = the bare face. Recordings are in [dist/videos](../dist/videos/).

## Adobe Photoshop

HOW TO OPEN IN PHOTOSHOP / ADOBE
1. Double-click a *_WITH_MOCKUP.psd (1200x1200, RGB 8-bit). Layers (bottom to top): Studio background, Strap, Screen (black), the design layers, Watch case/bezel/crown, Glass reflection. The five N faces (Aurora Smoke, Mochi, Nova HUD, Orbit, Galaxy Warp) draw their time/date as live system text, so their PSD holds the sprite layers (hidden) plus one visible 'FULL FACE' capture layer from the emulator.
2. Edit or hide the design layers to change the face; hide the case/strap layers for a bare face. Layers are pixel layers (text is already rasterised; the real faces use live system text).
3. *_DESIGN_ONLY.svg = the layered bare dial for SVG import. *_mockup.png = ready picture for chats/slides, *_flat_450.png = the bare face. Recordings are in [dist/videos](../dist/videos/).

New packages are generated under `build/design-handoff/`; the committed handoff files are published snapshots. See [build instructions](../documentation/BUILD.md).
