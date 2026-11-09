#!/bin/bash
cd "/c/Users/Lohith k/Desktop/Titan , Fastrack warch/09_WearOS_Watchface/src14"
for f in r01_rainwindow r03_snowfallnight r04_frostedpane r06_cosmos r07_embernight r08_fireflies r11_goldenshore r12_koipond a02_synthwave a03_pixelquest; do python $f.py 2>&1 | tail -1; done
cd ../src15; for f in r02_monsoonhills r05_deepblue r09_auroralpeak r10_thundersky a01_avatar3d; do python $f.py 2>&1 | tail -1; done
echo REBUILD_DONE
