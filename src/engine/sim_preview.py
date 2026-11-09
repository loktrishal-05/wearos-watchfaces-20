"""Offline preview clips (mp4) for Mochi and Liquid Hour, composed from each face's own sprites and timing rules.
Not an emulator capture. Usage: python sim_preview.py out_dir"""
import sys, os, math, subprocess, shutil
from PIL import Image
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "build", "previews"); os.makedirs(OUT, exist_ok=True)
FPS = 20
def over(im, sp, pos): im.paste(sp.convert('RGB'), pos, sp.split()[3])

def digits(dr, tag, cx, cy, hhmm, gap=0, blink_on=True):
    ims = [Image.open(f"{dr}/{tag}{d}.png").convert("RGBA") for d in hhmm]; w, h = ims[0].size; cw = w * .45; total = 4 * w + cw + 3 * gap; x0 = cx - total / 2
    xs = [x0, x0 + w + gap, x0 + 2 * w + gap * 2 + cw, x0 + 3 * w + gap * 3 + cw]; lay = []
    for i, im in enumerate(ims): lay.append((im, (round(xs[i]), round(cy - h / 2))))
    if blink_on: lay.append((Image.open(f"{dr}/{tag}c.png").convert("RGBA"), (round(x0 + 2 * w + gap + (cw - w) / 2), round(cy - h / 2))))
    return lay

def encode(frames_dir, name):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{frames_dir}/%04d.png", "-c:v", "libx264", "-crf", "22", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OUT, name)], check=True)

def mochi():
    dr = f"{ROOT}/build/work/mochi/res/drawable-nodpi"; bg = Image.open(f"{dr}/bg.png").convert("RGBA"); idle = [Image.open(f"{dr}/idle{i:02d}.webp").convert("RGBA") for i in range(12)]
    clips = {k: [Image.open(f"{dr}/r{k}{i:02d}.webp").convert("RGBA") for i in range(12)] for k in "abcd"}; fd = os.path.join(ROOT, "build", "tmp_mochi"); shutil.rmtree(fd, ignore_errors=True); os.makedirs(fd)
    taps = [(2.0, "a"), (4.5, "b"), (7.0, "c"), (9.5, "d")]; N = int(12.5 * FPS)
    for f in range(N):
        t = f / FPS; im = bg.copy(); play = None
        for (tt, k) in taps:
            if tt <= t < tt + 1.2: play = clips[k][min(11, int((t - tt) * 10))]
        im.alpha_composite(play if play else idle[int(t * 6) % 12], (75, 150))
        for d, pos in digits(dr, "t", 225, 92, "1947", blink_on=(t * 1000) % 1000 < 600): im.alpha_composite(d, pos)
        im.convert("RGB").save(f"{fd}/{f:04d}.png")
    encode(fd, "N02_Mochi_render.mp4"); shutil.rmtree(fd)

def liquid():
    dr = f"{ROOT}/build/work/liquid/res/drawable-nodpi"; bg = Image.open(f"{dr}/bg.png").convert("RGBA"); fd = os.path.join(ROOT, "build", "tmp_liq"); shutil.rmtree(fd, ignore_errors=True); os.makedirs(fd)
    bu = [Image.open(f"{dr}/bu{i:02d}.png").convert("RGBA") for i in range(12)]; L = {k: Image.open(f"{dr}/liq{k}.png").convert("RGBA") for k in "CD"}; N = 12 * FPS
    for f in range(N):
        t = f / FPS; minute, sec = 20 + t / 60 * 0, t; im = bg.convert("RGB"); lvl = 450 - 450 * ((minute * 60 + sec) / 3600)
        for k, p, s, sg in (("C", 17, .6, 1), ("D", 11, .9, -1)):
            x = -450 * ((t / p) % 1) if sg > 0 else -450 * (1 - (t / p) % 1); y = lvl - 24 + 4 * math.sin(t * s)
            over(im, L[k], (round(x), round(y)))
        for tt in (3.0, 8.0):
            if tt <= t < tt + 0.9: over(im, bu[min(11, int((t - tt) * 13))], (0, 0))
        for d, pos in digits(dr, "t", 225, 160, "1920", blink_on=(t * 1000) % 1000 < 600): over(im, d, pos)
        im.save(f"{fd}/{f:04d}.png")
    encode(fd, "N05_Liquid_render.mp4"); shutil.rmtree(fd)

if __name__ == "__main__": mochi(); liquid()
