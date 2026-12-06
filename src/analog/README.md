# After the Weather / Scene Glass source

The [browser demo](../../docs/analog/) uses the twenty final layered SVGs in
`docs/analog/faces/`, with always-on artwork and small gallery thumbnails.
The browser changes the hand positions; the downloads retain their original artwork.

This folder preserves the render scripts, design data and scene-art inputs.
On Windows, with NumPy, Pillow, Playwright and Chrome or Edge, run these stages
from the repository root in order:

```powershell
python src/analog/Analogue_Collection/build_collection.py
python src/analog/Cinematic_Rework/build_rework.py
python src/analog/Crystal_Edition/build_crystal.py
python src/analog/Cold_Signal_Frostline/build_frostline.py
python src/analog/Scene_Glass_Collection/build_scene_glass.py
```

The last stage renders its own `exports/faces/` tree. The site serves the
approved SVGs checked into the repo and does not rebuild them at deployment.
The imagery was made with ImageGen and the design and rendering used AI assistance.
