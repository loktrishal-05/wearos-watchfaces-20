"""Layer export for the older N-series faces (built before the kit): static sprites of each face in draw order -> build/export/<id>/layers.json (+ png)."""
import os, json, shutil, sys
import xml.etree.ElementTree as ET
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); OUT = os.path.join(ROOT, "build/export")
FACES = {"N01_AuroraSmoke": "aurora", "N02_Mochi": "mochi", "N03_NovaHUD": "nova", "N04_Orbit": "orbit", "N06_GalaxyWarp": "galaxy"}
def find(dr, name):
    for ext in (".png", ".webp"):
        p = os.path.join(dr, name + ext)
        if os.path.exists(p): return p
for fid, tag in FACES.items():
    wd = os.path.join(ROOT, "build/work", tag); dr = wd + "/res/drawable-nodpi"; root = ET.parse(wd + "/res/raw/watchface.xml").getroot()
    d = os.path.join(OUT, fid); shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/layers"); meta = []
    def add(name, path, x, y, w, h):
        im = Image.open(path).convert("RGBA"); im = im.resize((int(w), int(h)), Image.LANCZOS) if im.size != (int(w), int(h)) else im
        x, y = int(float(x)), int(float(y))
        if x < 0 or y < 0 or x + im.width > 450 or y + im.height > 450:   # keep layers inside the 450 canvas (PSD tools dislike off-canvas pixels)
            c = Image.new("RGBA", (450, 450), (0, 0, 0, 0)); c.alpha_composite(im, (max(x, 0) - x if False else 0, 0)) if False else c.paste(im, (x, y)); im = c; x = y = 0
        fn = f"{len(meta):02d}_{name}.png"; im.save(f"{d}/layers/{fn}"); meta.append({"name": name, "file": "layers/" + fn, "x": x, "y": y, "w": im.width, "h": im.height})
    for el in root.iter():
        if el.tag == "PartImage" and el.get("alpha") != "0":
            im_ = el.find("Image"); p = find(dr, im_.get("resource")) if im_ is not None else None
            if p and "time" not in (el.get("name") or ""): add(im_.get("resource"), p, el.get("x"), el.get("y"), el.get("width"), el.get("height"))
        elif el.tag == "PartAnimatedImage":
            si = el.find("SequenceImages"); th = si.get("thumbnail") if si is not None else None; p = find(dr, th) if th else None
            if p and el.get("name") not in ("react", "tap_fx") and not (el.get("name") or "").startswith("tap_"): add(th + " (frame 1)", p, el.get("x"), el.get("y"), el.get("width"), el.get("height"))
    capture = os.path.join(ROOT, "build/emulator-checks", fid + ".png")
    prev = Image.open(capture if os.path.exists(capture) else dr + "/preview.png").convert("RGB").resize((450, 450), Image.LANCZOS); prev.save(d + "/preview.png")
    json.dump({"id": fid, "size": [450, 450], "layers": meta, "note": "AI-assisted layout, personal use only, NOT for Titan submission. Time/date text are live system text in the watch (not in this file)."}, open(d + "/layers.json", "w"), indent=1); print(fid, len(meta), "layers")
