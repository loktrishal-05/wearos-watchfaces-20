# Source assets

Large downloads and private source images are excluded from Git. Published previews and packages remain in the repository.

Download each Poly Haven panorama as **4k `.hdr`**, keeping the exact filename under `assets/hdri/`:

| Asset | File | Source |
|---|---|---|
| misty_pines | `misty_pines_4k.hdr` | [Poly Haven](https://polyhaven.com/a/misty_pines) |
| red_hill_cloudy | `red_hill_cloudy_4k.hdr` | [Poly Haven](https://polyhaven.com/a/red_hill_cloudy) |
| qwantani_night | `qwantani_night_4k.hdr` | [Poly Haven](https://polyhaven.com/a/qwantani_night) |
| kloofendal_misty_morning | `kloofendal_misty_morning_4k.hdr` | [Poly Haven](https://polyhaven.com/a/kloofendal_misty_morning) |

The photo toolkit reads these from `assets/hdri/`. Place the credited Wikimedia images at `assets/uw_manta.jpg`, `assets/uw_reef_sanc0534.jpg` and, for older experiments, `assets/uw_turtle_gbr.jpg`.

For A01 obtain the Mixamo Michelle model used by the [three.js examples](https://github.com/mrdoob/three.js/tree/dev/examples/models/gltf) and preserve its model resources under `assets/glb/`, with entry point `Michelle.glb`. For the alternative VRM renderer obtain the designated CC0 [VRoid Studio samples](https://vroid.com/en/studio) and retain their license files under `assets/vrm/`.

R01 additionally needs the owner's retained AI background at `assets/scenes_ai/R01_old_bg_scene.png`; N06 needs the owner's image at `assets/galaxy.jpg`. These private inputs are not included. No personal photograph is needed for the current A01 renderer.

All HDR/model downloads, source photos and private image directories above are git-ignored. See [third-party notices](../THIRD_PARTY_NOTICES.md) for attribution and licensing. Asset downloads were not performed or verified during the offline restructure.
