#!/bin/bash
# Records each face live on the emulator, one installed at a time (so its picker slot is always the same).
export MSYS_NO_PATHCONV=1
BASE="$(cd "$(dirname "$0")/../.." && pwd)"
E="adb -s emulator-5554"; OUT="${1:-$BASE/build/recordings}"; mkdir -p "$OUT"
ALLPK="r01 r02 r03 r04 r05 r06 r07 r08 r09 r10 r11 r12 n01 n02 n03 n04 n05 probe"
clean() { for p in $ALLPK; do $E uninstall com.nightglass.$p >/dev/null 2>&1; done; sleep 2; }
back() { for i in 1 2 3 4 5; do $E shell input keyevent 4; sleep .6; done; }
iscar() { $E exec-out screencap -p > "$OUT/_c.png"; python -c "
from PIL import Image
im=Image.open(r'$OUT/_c.png').convert('RGB'); r,g,b=im.getpixel((227,408)); print(1 if b>200 and r<200 and g>150 else 0)"; }
openlist() { for t in 1 2 3 4; do $E shell input swipe 227 120 227 120 1400; sleep 2.5; [ "$(iscar)" = 1 ] && break; $E shell input keyevent 3; sleep 2; done; for i in $(seq 1 30); do $E shell input swipe 400 227 60 227 150; sleep .3; done; sleep 1; $E shell input tap 227 205; sleep 3; }
rec() { ( sleep 3.5; $E shell input tap 225 260; sleep 3.5; $E shell input tap 225 260 ) & $E shell screenrecord --time-limit 11 /sdcard/n.mp4; wait; $E pull /sdcard/n.mp4 "$OUT/$1.mp4" >/dev/null 2>&1; $E shell rm /sdcard/n.mp4; }
one() { # id apk kind
  clean; back; $E shell input keyevent 3; $E install "$2" >/dev/null 2>&1; sleep 3; back; openlist
  if [ "$3" = R ]; then for i in 1 2 3 4 5 6 7; do $E shell input swipe 227 400 227 60 350; sleep .7; done; $E shell input swipe 227 400 227 250 300; sleep 1; $E shell input tap 120 330
  else for i in 1 2 3 4 5 6; do $E shell input swipe 227 400 227 60 350; sleep .7; done; $E shell input tap 120 230; fi
  sleep 3; $E exec-out screencap -p > "$OUT/$1_pick.png"; $E shell input tap 227 200; sleep 4; rec "$1"; echo "done $1"
}
for f in "$BASE"/build/apks-touch/R*_touch.apk; do n=$(basename "$f" | cut -c1-3); one "$n" "$f" R; done
for f in "$BASE"/build/apks/N02_*.apk "$BASE"/build/apks/N05_*.apk; do n=$(basename "$f" | cut -c1-3); one "$n" "$f" N; done
echo ALLDONE
