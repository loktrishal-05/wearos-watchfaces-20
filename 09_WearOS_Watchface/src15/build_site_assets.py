"""Media for the website + README: per-face idle / tap clips (mp4), animated GIF, mockup JPG, and the interactive watch frame (bg+strap, case+glass overlay)."""
import os, sys, subprocess, shutil
sys.path.insert(0, os.path.dirname(__file__))
from PIL import Image
import mockup as M
from faces_data import FACES
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); SITE = os.path.join(ROOT, "_site_repo"); VID = os.path.join(ROOT, "13_FINAL_20_FACES", "videos")
SEND = os.path.join(ROOT, "14_SEND_READY")
for d in ("videos", "gifs", "images", "frame"): os.makedirs(os.path.join(SITE, d), exist_ok=True)


def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)


p = M.parts(); bg = p["bg"].copy(); bg.alpha_composite(p["strap"]); hole = Image.new("RGBA", bg.size, (0, 0, 0, 255)); hole.putalpha(p["mask"]); bg.alpha_composite(hole)
bg.convert("RGB").save(os.path.join(SITE, "frame", "bg.jpg"), quality=86)
over = p["case"].copy(); over.alpha_composite(p["glass"]); over.save(os.path.join(SITE, "frame", "over.png"), optimize=True)
for f in FACES:
    fid = f["id"]; src = os.path.join(VID, fid + ".mp4")
    mock = None
    for base in ("FIGMA_10", "ADOBE_10"):
        for d in os.listdir(os.path.join(SEND, base)):
            if d.endswith(fid):
                mock = os.path.join(SEND, base, d, fid + "_mockup.png")
    Image.open(mock).convert("RGB").resize((900, 900), Image.LANCZOS).save(os.path.join(SITE, "images", fid + ".jpg"), quality=86)
    enc = ["-an", "-c:v", "libx264", "-crf", "27", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-vf", "scale=454:454"]
    if fid == "R10_ThunderSky": ff("-ss", "2", "-t", "10", "-i", src, *enc, os.path.join(SITE, "videos", fid + "_idle.mp4"))
    else:
        ff("-ss", "0.4", "-t", "2.0", "-i", src, *enc, os.path.join(SITE, "videos", fid + "_idle.mp4"))
        ff("-ss", "2.45", "-t", "3.1", "-i", src, *enc, os.path.join(SITE, "videos", fid + "_tap1.mp4"))
        ff("-ss", "5.65", "-t", "3.2", "-i", src, *enc, os.path.join(SITE, "videos", fid + "_tap2.mp4"))
    # README gif: 6 s starting just before the first tap so the touch reaction is visible
    pal = os.path.join(SITE, "_pal.png"); start = "2.0" if fid != "R10_ThunderSky" else "4"
    ff("-ss", start, "-t", "5", "-i", src, "-vf", "fps=10,scale=300:300:flags=lanczos,palettegen=max_colors=96", pal)
    ff("-ss", start, "-t", "5", "-i", src, "-i", pal, "-lavfi", "fps=10,scale=300:300:flags=lanczos[x];[x][1:v]paletteuse=dither=bayer:bayer_scale=4", os.path.join(SITE, "gifs", fid + ".gif"))
    print(fid, "ok", round(os.path.getsize(os.path.join(SITE, "gifs", fid + ".gif")) / 1e6, 2), "MB gif")
if os.path.exists(os.path.join(SITE, "_pal.png")): os.remove(os.path.join(SITE, "_pal.png"))
