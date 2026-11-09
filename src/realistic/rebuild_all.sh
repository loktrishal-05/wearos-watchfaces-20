#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
for face in r01_rainwindow r03_snowfallnight r04_frostedpane r06_cosmos r07_embernight r08_fireflies r09_auroralpeak r11_goldenshore r12_koipond a02_synthwave a03_pixelquest; do
  python "src/faces/$face.py"
done
for face in r02_monsoonhills r05_deepblue r10_thundersky a01_avatar_glb; do
  python "src/realistic/$face.py"
done
python src/faces/room_scene.py
python src/engine/nfaces.py aurora nova orbit
python src/engine/mochi.py
python src/engine/galaxy.py
python src/faces/export_n.py
