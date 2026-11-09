# Contributing

Use Python 3.10+ and follow [build setup](documentation/BUILD.md) to install Pillow, NumPy, OpenCV, psd-tools and Playwright, configure the Android SDK/JDK and create a local ignored signing key. Download only the assets needed for the face you are changing.

Run a generator from the repository root, for example `python src/faces/r12_koipond.py`. Its generated APK and layers go to `build/apks/` and `build/export/`. Preview the result and follow [touch testing](documentation/TESTING_TOUCH.md) before proposing visual changes.

Keep the surrounding Python style, deterministic random seeds, existing visual dimensions and accessible touch targets. Reuse `kit.py` and shared rendering helpers. Keep build products, signing material, personal images and large downloads out of commits. Preserve third-party attribution and update the AI use log when appropriate.

Before a pull request run `python -m compileall -q src apps tools` and `python tools/check_links.py`. Describe the change and checks, attach previews for visual changes, and identify any unverified hardware behavior. Report issues with face ID, OS/device or emulator version, reproduction steps, expected behavior and relevant logs; omit credentials and private images.
