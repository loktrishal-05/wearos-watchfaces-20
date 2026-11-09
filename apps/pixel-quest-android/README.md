# Pixel Quest

Standalone touch-only Wear OS runner, written in plain Java/Canvas with Android SDK tools. No Gradle or Android libraries are required.

Tap to start, tap to jump, hold for extra height and tap again in the air for a double jump. Avoid slimes, spikes, bats and pits. Collect ten coins to level up. Three hearts, a one-second damage shield and a saved best score. Tap after game over to restart.

Follow [build setup](../../documentation/BUILD.md), including `ANDROID_SDK_ROOT`, `JAVA_HOME`, build tools 36.0.0 (or `ANDROID_BUILD_TOOLS`), platform 34, Python/Pillow and a local ignored signing key at the repository root. The checked-in password remains `YOUR_KEYSTORE_PASSWORD`; configure signing locally before building.

From the repository root:

```bash
bash apps/pixel-quest-android/build.sh
adb install -r build/apks/PixelQuest_Game.apk
adb shell am start -n com.nightglass.pixelquestgame/.GameActivity
```

Work files and the signed APK are written under `build/pixel-quest/`, then the APK is copied to `build/apks/`. `PIXELQUEST_SKIP_EXPORT=1` disables that copy. No build step downloads dependencies. The build runs `RulesCheck` and verifies the APK signature.

The 90 x 90 framebuffer renders at exactly 5x on a display of at least 450 pixels, centered with nearest-neighbor sampling. Smaller watches scale to fit. Choreographer advances the game in fixed 1/60-second steps and stops on Activity pause. Speed tops out at 34 logical pixels/second; obstacle spacing scales with speed. Background palettes cycle on each level. Sound is intentionally omitted.

`tests/com/nightglass/pixelquestgame/RulesCheck.java` checks minimum-height jump clearance over pits and recovery time for levels 1–100. The emulator driver writes screenshots to `build/shots/`. Physical-watch haptics and battery use require hardware testing.
