# Third-party notices

The MIT license at the repository root covers original project code. It does not relicense third-party assets, dependencies or system fonts. This inventory consolidates the source asset license record supplied with the project; external terms were not fetched during this offline restructure.

## Photography and panoramas

| Material | Source and attribution | Terms |
|---|---|---|
| `misty_pines`, `red_hill_cloudy`, `qwantani_night`, `kloofendal_misty_morning` panoramas | Poly Haven; download the 4k HDR versions from the asset pages listed in [asset setup](assets/README.md) | CC0 1.0 public-domain dedication |
| `uw_manta.jpg`, “Giant Manta AdF.jpg” | Wikimedia Commons, Arturo de Frias Marques | CC BY-SA 4.0; preserve attribution, link the license and indicate modifications |
| `uw_reef_sanc0534.jpg`, “Sanc0534 - Flickr - NOAA Photo Library” | NOAA Photo Library via Wikimedia Commons | Public domain, United States government work |
| `uw_turtle_gbr.jpg`, “Green turtle swimming out for a breath at the GBR.jpg” | Wikimedia Commons, Ppmh21 | CC BY-SA 4.0; used in earlier experiments |
| R01 Rain Window background | AI-generated image retained at the owner's request | Disclosed as AI-generated, not a third-party photograph |
| N06 Galaxy Warp background | Owner's own image, supplied privately | Not supplied as a downloadable source image; no separate asset license is granted here |

R05 crops, grades, vignettes and animates the manta photograph. Experimental reef/turtle variants may crop, grade and composite their source photos. Retain the applicable ShareAlike terms when distributing adaptations. Earlier “personal-use” labels describe project intent; they do not replace the source licenses.

- [Manta source](https://commons.wikimedia.org/wiki/File:Giant_Manta_AdF.jpg)
- [NOAA source](https://commons.wikimedia.org/wiki/File:Sanc0534_-_Flickr_-_NOAA_Photo_Library.jpg)
- [Turtle source](https://commons.wikimedia.org/wiki/File:Green_turtle_swimming_out_for_a_breath_at_the_GBR.jpg)
- [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)
- [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

## Models and browser renderer

- Mixamo “Michelle” glTF is obtained through the three.js examples. The examples are MIT-licensed; the character remains subject to Mixamo asset terms. The examples' MIT license does not establish a CC0 license for the model. A01 uses this character, with custom lighting, poses and compositing.
- VRoid Studio sample models used by alternative avatar scripts were recorded as CC0 samples in the project. Obtain the designated CC0 samples and retain their accompanying license/readme; do not assume every VRoid model is CC0.
- three.js (MIT) and `@pixiv/three-vrm` (MIT) are installed separately in the renderer directory. Their installed license files and bundled decoder notices apply.

## Software dependencies

| Dependency | License recorded for the project |
|---|---|
| Pillow | HPND/PIL license |
| NumPy | BSD 3-Clause |
| OpenCV | Apache 2.0 for current releases; bundled third-party notices also apply |
| psd-tools | MIT |
| Playwright | Apache 2.0; separately installed browsers have their own terms |
| three.js | MIT |
| three-vrm | MIT |
| SciPy (historical photo-avatar experiment) | BSD 3-Clause |
| MediaPipe (historical photo-avatar experiment) | Apache 2.0 |

Android SDK tools, the JDK and FFmpeg are external build prerequisites, not relicensed project code. Review installed-version license files before redistributing tools or source assets.

## Fonts

All bundled sprite fonts use the **SIL Open Font License 1.1**, which permits commercial use and redistribution subject to its terms. Source: [github.com/google/fonts](https://github.com/google/fonts). Full copyright and license texts accompany the fonts in [assets/fonts](assets/fonts/FONTS_LICENSES.md).

| Family | License text |
|---|---|
| Barlow | [SIL OFL 1.1](assets/fonts/OFL-barlow.txt) |
| Barlow Condensed | [SIL OFL 1.1](assets/fonts/OFL-barlowcondensed.txt) |
| Lato | [SIL OFL 1.1](assets/fonts/OFL-lato.txt) |
| Libre Baskerville | [SIL OFL 1.1](assets/fonts/OFL-librebaskerville.txt) |
| Share Tech Mono | [SIL OFL 1.1](assets/fonts/OFL-sharetechmono.txt) |
| Kalam | [SIL OFL 1.1](assets/fonts/OFL-kalam.txt) |
| Varela Round | [SIL OFL 1.1](assets/fonts/OFL-varelaround.txt) |

Windows fonts are no longer used. `assets/fonts_compat/` holds byte-identical copies of these OFL fonts under legacy filenames expected by the generators; the filenames do not name the actual families. Fonts are rasterized into sprites; the legacy R05 embedded mono font is Share Tech Mono. Hand-drawn bitmap digits remain original code patterns. Native WFF `SYNC_TO_DEVICE` and `MONOSPACE` text uses fonts supplied by Wear OS.
