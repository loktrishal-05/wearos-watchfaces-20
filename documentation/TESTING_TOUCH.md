# Touch testing

## Browser demo

Run `python -m http.server -d docs 8000`, then open http://localhost:8000/. The [hosted demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) uses recorded idle/tap clips. Select a face and click its screen; repeated taps cycle reactions. Arrow keys switch faces. The [browser game](https://loktrishal-05.github.io/wearos-watchfaces-20/game/) supports mouse, touch and Space. Recorded clips do not simulate live sensor data or prove current APK behavior.

## Wear OS emulator

Create a round Wear OS API 34+ emulator in Android Studio, start it, then run:

```bash
adb devices
adb install -r dist/apks/R12_KoiPond.apk
adb install -r dist/apks/A03_PixelQuest.apk
adb install -r dist/apks/PixelQuest_Game.apk
adb shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId com.nightglass.r12v2
```

A/R face package identifiers are `com.nightglass.<id>v2`, where `<id>` is lowercase `a01`–`a03` or `r01`–`r12`. N-series packages retain `com.nightglass.n01`, `n02`, `n03`, `n04`, and `n06` without `v2`. The game is `com.nightglass.pixelquestgame`. Use the watch picker if the emulator debug broadcast is unavailable.

## Physical watch over wireless ADB

Enable developer options and Wireless debugging on the watch. On the same local network, use the pairing address/port shown by the watch, then its separate debugging address/port:

```bash
adb pair <watch-ip>:<pairing-port>
adb connect <watch-ip>:<debug-port>
adb devices
adb -s <watch-ip>:<debug-port> install -r dist/apks/R12_KoiPond.apk
```

Enter the displayed pairing code locally. Long-press the current face to select the new one. Check idle/tap animation, time/date, ambient mode, steps/battery, app shortcuts, rotation/tilt where used, frame rate and battery use. Historical verification used the emulator; real-watch performance and power use remain unverified.

## Per-design touch checklist

| Face | What to try |
|---|---|

| A01_MeFilter | Each tap plays the next reaction: blown kiss with 3D hearts -> WOW cheer with stars -> heart-eyes behind the shades with confetti. |
| A02_SynthwaveDrive | Tap = TURBO: 14 frames of speed lines radiating from the horizon plus a pink flash. |
| A03_PixelQuest | Tap the world = LEVEL UP animation. Tap the green PLAY button = opens the real touch game (tap to jump, tap again for a double jump, 3 hearts, level up every 10 coins, best score saved). |
| R01_RainWindow | No touch effect (removed on request). |
| R02_MonsoonHills | Soft water-ripple touch effect. |
| R03_SnowfallNight | Soft ripple touch effect. |
| R04_FrostedPane | Soft ripple touch effect. |
| R05_DeepBlue | Soft ripple touch effect. |
| R06_Cosmos | Soft ripple touch effect. |
| R07_EmberNight | Soft ripple touch effect. |
| R08_Fireflies | Soft ripple touch effect. |
| R09_AuroraPeak | Soft ripple touch effect. |
| R10_ThunderSky | No touch effect (by design). |
| R11_GoldenShore | Soft ripple touch effect. |
| R12_KoiPond | Soft ripple touch effect. |
| N01_AuroraSmoke | Touch spawns a smoke burst through the waves. |
| N02_Mochi | Tap and the kitten reacts (several reactions). |
| N03_NovaHUD | Tap shows a 'listening' pulse. |
| N04_Orbit | Tap = a star burst. |
| N06_GalaxyWarp | Tap shatters the galaxy and launches a warp flight, then the galaxy reforms; tilting the watch shifts the layers (Gyro parallax). |

For R01 and R10 confirm no tap effect; wait for ambient animation and R10 lightning. For A03 test world taps and PLAY independently, then jump/double-jump, collect coins, lose hearts and restart the game. See the game rule checks and emulator driver under `apps/pixel-quest-android/tests/`. The emulator driver saves screenshots in `build/shots/` and requires a running emulator.
