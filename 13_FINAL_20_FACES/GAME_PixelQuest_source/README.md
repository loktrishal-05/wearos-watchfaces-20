# Pixel Quest

Standalone touch-only Wear OS runner. Plain Android SDK, Java and Canvas; no Gradle or Android libraries.

Tap to start, tap to jump, hold for extra height, and tap again in the air for a double jump. Avoid slimes, spikes, bats and pits. Collect ten coins to level up. Three hearts, a one-second damage shield, and a saved best score. Tap after game over to restart.

`build.sh` runs in Git Bash and uses the Android Studio JBR, SDK platform 34 and build tools 35.0.0 under `%LOCALAPPDATA%/Android/Sdk`. Python with Pillow generates the icon. The existing personal keystore in the parent folder signs the APK. The build runs `RulesCheck` and verifies the signature, writes `PixelQuest_Game.apk`, then copies it into `../APKs_v2/`.

For an environment restricted to this directory, `PIXELQUEST_SKIP_EXPORT=1 python build.py` performs the same build without the external copy. No build step downloads dependencies.

Install and launch:

```sh
MSYS_NO_PATHCONV=1 adb -s emulator-5554 install -r PixelQuest_Game.apk
MSYS_NO_PATHCONV=1 adb -s emulator-5554 shell am start -n com.nightglass.pixelquestgame/.GameActivity
```

The 90×90 framebuffer renders at exactly 5× on a 450px or larger display, centred with nearest-neighbour sampling. Smaller watches scale to fit. Choreographer advances the game in fixed 1/60-second steps and stops on Activity pause. Speed tops out at 34 logical pixels/second to preserve reaction time; obstacle spacing scales with speed. Background palettes cycle on each level. Sound is intentionally omitted.

`tests/com/nightglass/pixelquestgame/RulesCheck.java` checks minimum-height jump clearance over pits and obstacle recovery time for levels 1–100. Emulator screenshots are kept under `shots/` after manual touch QA. Physical-watch haptics and battery use require hardware testing.
