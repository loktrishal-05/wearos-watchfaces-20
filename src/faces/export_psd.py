"""Export layered PSDs: python src/faces/export_psd.py ID1 ID2 ..."""
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import BlendMode, ColorMode

ROOT = Path(__file__).resolve().parents[2]
REFERENCE = "Reference preview (flattened, hidden)"


def export(face_id):
    assert Path(face_id).name == face_id, "ID must be a folder name"
    folder = ROOT / "build/export" / face_id
    if not folder.is_dir():
        print(f"{face_id}: skipped (missing folder)")
        return
    meta = json.loads((folder / "layers.json").read_text(encoding="utf-8"))
    assert meta["id"] == face_id and meta["size"] == [450, 450]
    psd = PSDImage.new("RGBA", (450, 450), depth=8)
    expected = Image.new("RGBA", psd.size)
    for entry in meta["layers"]:
        with Image.open(folder / entry["file"]) as source:
            pixels = source.convert("RGBA")
        assert pixels.size == (entry["w"], entry["h"])
        layer = PixelLayer.frompil(pixels, psd, name=entry["name"],
                                   left=entry["x"], top=entry["y"])
        layer.blend_mode = BlendMode.NORMAL
        layer.opacity = 255
        expected.alpha_composite(pixels, (entry["x"], entry["y"]))
    with Image.open(folder / "preview.png") as source:
        preview = source.convert("RGBA")
    assert preview.size == psd.size
    PixelLayer.frompil(preview, psd, name=REFERENCE).visible = False
    output = ROOT / "build/adobe" / f"{face_id}.psd"
    output.parent.mkdir(parents=True, exist_ok=True)
    psd.save(output)

    reopened = PSDImage.open(output)
    names = [entry["name"] for entry in meta["layers"]] + [REFERENCE]
    assert len(reopened) == len(names)
    assert [layer.name for layer in reopened] == names
    assert reopened.size == (450, 450) and reopened.depth == 8
    assert reopened.color_mode == ColorMode.RGB
    assert not reopened[-1].visible
    for layer, entry in zip(reopened, meta["layers"]):
        assert isinstance(layer, PixelLayer) and layer.visible
        assert (layer.left, layer.top, layer.width, layer.height) == (
            entry["x"], entry["y"], entry["w"], entry["h"])
        assert layer.blend_mode == BlendMode.NORMAL and layer.opacity == 255
    actual = reopened.composite(force=True, ignore_preview=True, color=0).convert("RGBA")
    actual, expected = (np.array(im, dtype=np.int16) for im in (actual, expected))
    # RGB is undefined at zero alpha; compare those pixels as transparent black.
    for pixels in (actual, expected):
        pixels[pixels[:, :, 3] == 0, :3] = 0
    difference = np.abs(actual - expected).max()
    print(f"{output.relative_to(ROOT)}: {len(reopened)} layers; max abs difference={difference}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage: python export_psd.py ID1 ID2 ...")
    for face_id in sys.argv[1:]:
        export(face_id)
