"""N02 Mochi: original kitten that idles and reacts to taps (WFF v2). Personal project."""
import os, shutil, math
from PIL import Image, ImageEnhance
import toon, fx, wfpack as P
ROOT = P.ROOT; wd = os.path.join(ROOT, "build/work", "mochi"); shutil.rmtree(wd, ignore_errors=True)
res = os.path.join(wd, "res"); dr = res + "/drawable-nodpi"; os.makedirs(res + "/raw"); os.makedirs(dr)
bg = Image.open(os.path.join(ROOT, "build/scenes_code", "room.png")).convert("RGB").resize((450, 450), Image.LANCZOS)
bg = ImageEnhance.Brightness(bg).enhance(.85); bg.save(dr + "/bg.png")
X0, Y0, S = 75, 150, 300
def opaque(img): b = bg.crop((X0, Y0, X0 + S, Y0 + S)).convert("RGBA"); b.alpha_composite(img); return b.convert("RGB")
for i in range(12):
    ph = i / 12 * 2 * math.pi
    toon.kitten(dict(sy=1 + .015 * math.sin(ph), tail=8 * math.sin(ph), blink=1.0 if i == 8 else (.5 if i in (7, 9) else 0), tilt=1.5 * math.sin(ph), look=(1.5 * math.sin(ph), 0))).save(f"{dr}/idle{i:02d}.webp", quality=90, method=4)
T = [i / 11 for i in range(12)]
clips = {
 "a": [dict(eyes="happy", mouth="open", sy=1 - .1 * math.sin(math.pi * t), sx=1 + .08 * math.sin(math.pi * t), blush=.9, hearts=[(70, 120 - 70 * t, 22, int(255 * (1 - t) ** .5)), (235, 100 - 50 * t, 16, int(255 * (1 - t) ** .5))]) for t in T],
 "b": [dict(eyes="happy", mouth="open", tilt=6 * math.sin(t * 6), bubble=("Mew!", 214, 62 - 4 * math.sin(t * 9), 88, 46, "left"), lift=14 * math.sin(math.pi * min(1, t * 2))) for t in T],
 "c": [dict(eyes="wide" if t < .6 else "open", mouth="o", lift=46 * math.sin(math.pi * t), ear_l=-8, ear_r=8, sweat=t > .3, sy=1 + .06 * math.sin(math.pi * t)) for t in T],
 "d": [dict(eyes="sparkle", mouth="cat", tilt=-7 * math.sin(t * 5), paw_r=t, sparkles=[(70 + 150 * ((k * .37 + t) % 1), 60 + 40 * math.sin(k + t * 6), 6 + 4 * (k % 2)) for k in range(4)]) for t in T],
}
for k, poses in clips.items():
    for i, p in enumerate(poses): opaque(toon.kitten(p)).save(f"{dr}/r{k}{i:02d}.webp", quality=88, method=4)
bg.save(dr + "/preview.png")
dw, dh = fx.digit_set(dr, "t", "segoeuib.ttf", 62, (255, 246, 232), glow=3, glow_col=(255, 170, 90))
seq = lambda pre, n, fps, tn: f'<SequenceImages frameRate="{fps}" thumbnail="{tn}">' + "".join(f'<Image resource="{pre}{i:02d}" />' for i in range(n)) + '</SequenceImages>'
react = "".join(seq("r" + k, 12, 10, "r" + k + "00") for k in "abcd")
body = (f'    <PartImage x="0" y="0" width="450" height="450"><Image resource="bg" /></PartImage>\n'
        f'    <PartAnimatedImage x="{X0}" y="{Y0}" width="{S}" height="{S}" name="idle"><AnimationController play="ON_VISIBLE" repeat="TRUE" />{seq("idle", 12, 6, "idle00")}</PartAnimatedImage>\n'
        f'    <PartAnimatedImage x="{X0}" y="{Y0}" width="{S}" height="{S}" name="react"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" /><AnimatedImages change="TAP">{react}</AnimatedImages></PartAnimatedImage>\n'
        + fx.time_parts("t", dw, dh, 225, 112, gap=0))
open(res + "/raw/watchface.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="utf-8"?>\n<WatchFace width="450" height="450">\n  <Metadata key="PREVIEW_TIME" value="10:08:32" />\n  <Scene backgroundColor="#ff000000">\n{body}  </Scene>\n</WatchFace>\n')
print(P.package(wd, "com.nightglass.n02", "N02 Mochi Kitten", os.path.join(ROOT, "build/apks", "N02_Mochi.apk"), 2, 34))
