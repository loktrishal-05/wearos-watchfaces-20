"""Overlay each R-face's tap effect (its real frames) on that face's real emulator recording at the tap moments. Output: mp4 per face.
Usage: python composite_touch.py out_dir"""
import os, sys, subprocess, shutil, glob
from PIL import Image, ImageFilter, ImageDraw, ImageFilter
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "previews"); os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(ROOT, "dist", "videos"); FPS = 24; TAPS = (2.0, 5.5); NAMES = {}
for f in glob.glob(SRC + "/R*.mp4"): NAMES[int(os.path.basename(f)[1:3])] = os.path.basename(f)[:-4]

def marker(u):  # soft finger-touch glow at the tap point
    im = Image.new("RGBA", (454, 454), (0, 0, 0, 0)); d = ImageDraw.Draw(im); r = 20 + 10 * u; d.ellipse([227 - r, 227 - r, 227 + r, 227 + r], fill=(255, 255, 255, int(90 * (1 - u))))
    return im.filter(ImageFilter.GaussianBlur(5))

for i, name in sorted(NAMES.items()):
    fx = [Image.open(f"{ROOT}/build/work-legacy/r{i:02d}/res/drawable-nodpi/tp{k:02d}.webp").convert("RGBA").resize((454, 454), Image.LANCZOS) for k in range(16)]
    tmp = os.path.join(ROOT, "build", f"tmp_c{i:02d}"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp + "/in"); os.makedirs(tmp + "/out")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{SRC}/{name}.mp4", "-vf", f"fps={FPS}", f"{tmp}/in/%04d.png"], check=True)
    frames = sorted(glob.glob(tmp + "/in/*.png"))
    for n, p in enumerate(frames):
        t = n / FPS; im = Image.open(p).convert("RGBA")
        for tt in TAPS:
            if 0 <= t - tt < .25: im.alpha_composite(marker((t - tt) / .25))
            k = int((t - tt) * 16)
            if 0 <= k < 16 and t >= tt: im.alpha_composite(fx[k])
        im.convert("RGB").save(f"{tmp}/out/{n + 1:04d}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/out/%04d.png", "-c:v", "libx264", "-crf", "23", "-pix_fmt", "yuv420p", "-movflags", "+faststart", f"{OUT}/{name}_touch.mp4"], check=True)
    shutil.rmtree(tmp); print("done", name, flush=True)
