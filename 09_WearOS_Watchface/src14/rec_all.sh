#!/bin/bash
# live-record every v2 face on the emulator (set face by id, 2 taps in the centre)
export MSYS_NO_PATHCONV=1; E="adb -s emulator-5554"; cd "/c/Users/Lohith k/Desktop/Titan , Fastrack warch/09_WearOS_Watchface"; mkdir -p rec_v2
for f in APKs_v2/*.apk; do $E wait-for-device; $E install -r "$f" >/dev/null 2>&1; done
$E install -r APKs_new/N02_Mochi.apk >/dev/null 2>&1
for f in APKs_v2/*.apk; do b=$(basename $f .apk); [ -s rec_v2/$b.mp4 ] && continue; $E wait-for-device; n=$(echo $b | cut -c1-3 | tr 'A-Z' 'a-z'); pk=com.nightglass.${n}v2
  $E shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId $pk >/dev/null 2>&1; sleep 3
  ( sleep 2.5; $E shell input tap 225 235; sleep 3.2; $E shell input tap 225 235 ) & $E shell screenrecord --time-limit 9 /sdcard/v.mp4; wait
  $E pull /sdcard/v.mp4 rec_v2/$b.mp4 >/dev/null 2>&1; $E shell rm /sdcard/v.mp4; echo done $b
done
$E shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId com.nightglass.n02 >/dev/null 2>&1; sleep 3
( sleep 2.5; $E shell input tap 225 260; sleep 3.2; $E shell input tap 225 260 ) & $E shell screenrecord --time-limit 9 /sdcard/v.mp4; wait; $E pull /sdcard/v.mp4 rec_v2/N02_Mochi.mp4 >/dev/null 2>&1; $E shell rm /sdcard/v.mp4; echo ALLDONE
