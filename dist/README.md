# Published artifacts

`apks/` contains 20 Wear OS watch faces and `PixelQuest_Game.apk`; filenames are preserved for existing downloads. `videos/` contains live emulator recordings with taps. `contact_sheet_live.png` shows the recorded designs together. These are release artifacts; local builds write to ignored `build/`.

```bash
adb devices
adb install -r dist/apks/R12_KoiPond.apk
adb install -r dist/apks/A03_PixelQuest.apk
adb install -r dist/apks/PixelQuest_Game.apk
```

Select a face by long-pressing the current watch face and opening the picker. Install both Pixel Quest packages for its PLAY button. For wireless pairing and face identifiers see [touch testing](../documentation/TESTING_TOUCH.md). The [live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) runs in a browser; downloadable archives are on the [latest release](https://github.com/loktrishal-05/wearos-watchfaces-20/releases/latest).
