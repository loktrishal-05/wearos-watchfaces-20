"""Refined tap effects for R01-R12: soft, classic, restrained (16 transparent frames each). Personal project.
Usage: python touch_fx2.py sheet out.png | python touch_fx2.py [ids]   (builds touch APKs)"""
import math, os, sys, re
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import wfpack as P
S = 450; NF = 16; FPS_FX = 16
def sm(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def eo(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 3
def env(t, a=.12, b=.4): return sm(t / a) * (1 - sm((t - b) / (1 - b)))
def new(): return Image.new("RGBA", (S, S), (0, 0, 0, 0))
_cache = {}
def dot(r, col):
    k = (round(r, 1), col)
    if k not in _cache:
        n = int(r * 4) | 1; yy, xx = np.mgrid[0:n, 0:n].astype("float32"); d = np.hypot(xx - n // 2, yy - n // 2) / r
        a = np.exp(-d ** 2 * 1.6) ; _cache[k] = Image.fromarray(np.dstack([np.full((n, n), col[0]), np.full((n, n), col[1]), np.full((n, n), col[2]), a * 255]).astype("uint8"), "RGBA")
    return _cache[k]
def put(im, x, y, r, col, a=1.0):
    sp = dot(r, tuple(col)); n = sp.size[0]; ox, oy = int(x - n // 2), int(y - n // 2)
    if a < 1: sp = sp.copy(); sp.putalpha(sp.split()[3].point(lambda v: int(v * a)))
    x0, y0, x1, y1 = max(0, ox), max(0, oy), min(S, ox + n), min(S, oy + n)
    if x0 >= x1 or y0 >= y1: return
    im.alpha_composite(sp.crop((x0 - ox, y0 - oy, x1 - ox, y1 - oy)), (x0, y0))
def soft(im, r=1.0): return im.filter(ImageFilter.GaussianBlur(r))
def bloom(im, t, col, a=.30):  # the finger-touch light, common to all faces
    put(im, 225, 225, 22 + 55 * eo(t), col, a * (1 - sm(t / .55)))

def f_fog(t):
    yy, xx = np.mgrid[0:S, 0:S].astype("float32"); d = np.hypot(xx - 225, yy - 225); r = 25 + 190 * eo(t * 1.1)
    a = np.clip((d - r) / 60, 0, 1) * .36 * sm(t / .15) * (1 - sm((t - .5) / .5)) + np.exp(-((d - r) / 6) ** 2) * .10 * (1 - t)
    im = Image.fromarray(np.dstack([np.full((S, S), 208), np.full((S, S), 222), np.full((S, S), 236), a * 255]).astype("uint8"), "RGBA"); return im
def f_gust(t):
    im = new(); d = ImageDraw.Draw(im); r = np.random.default_rng(2)
    for i in range(18):
        x0, y0, L = r.uniform(-60, 460), r.uniform(-80, 220), r.uniform(60, 120); p = eo(t) * r.uniform(330, 470); x, y = x0 + p * .30, y0 + p * .95
        d.line([(x, y), (x - L * .30, y - L * .95)], fill=(220, 240, 228, int(120 * env(t, .15, .5))), width=2)
    im = soft(im, .9); mist = new(); put(mist, -120 + 700 * eo(t), 200, 130, (190, 225, 205), .20 * env(t, .2, .55)); im.alpha_composite(mist); return im
def f_flurry(t):
    im = new(); r = np.random.default_rng(3)
    for i in range(46):
        ang = r.uniform(0, 6.28); sp = r.uniform(40, 170); sz = r.uniform(2.2, 4.4); e = eo(t)
        put(im, 225 + math.cos(ang) * sp * e + 8 * math.sin(t * 7 + i), 240 + math.sin(ang) * sp * e * .7 + 70 * t * t * r.uniform(.4, 1.2), sz, (255, 255, 255), .95 * env(t, .12, .45))
    return im
def f_frost(t):
    im = new(); put(im, 225, 225, 60 + 140 * eo(t), (190, 224, 255), .30 * env(t, .18, .45))
    d = ImageDraw.Draw(im); g = eo(t / .7); a = int(120 * (1 - sm((t - .5) / .5)))
    def br(x, y, ang, L, dp):
        x2, y2 = x + math.cos(ang) * L * g, y + math.sin(ang) * L * g; d.line([(x, y), (x2, y2)], fill=(230, 245, 255, a), width=1)
        if dp < 2:
            for s in (-1, 1): br(x + math.cos(ang) * L * .5 * g, y + math.sin(ang) * L * .5 * g, ang + s * .9, L * .38, dp + 1)
    for k in range(6): br(225, 225, k * math.pi / 3 + .26, 150, 0)
    im = soft(im, .6); r = np.random.default_rng(4)
    for i in range(14):
        ang = r.uniform(0, 6.28); rad = r.uniform(30, 190) * eo(t * 1.2); put(im, 225 + math.cos(ang) * rad, 225 + math.sin(ang) * rad, 2.2, (255, 255, 255), math.sin(math.pi * ((t * 1.6 + r.uniform(0, 1)) % 1)) ** 2 * .9 * env(t, .1, .6))
    return im
def f_sonar(t):
    im = new(); d = ImageDraw.Draw(im)
    for j in range(2):
        u = t - j * .22
        if u > 0: rr = 18 + 205 * eo(u); d.ellipse([225 - rr, 225 - rr, 225 + rr, 225 + rr], outline=(150, 238, 255, int(150 * (1 - u) ** 1.4)), width=2)
    im = soft(im, 1.2); r = np.random.default_rng(5); d = ImageDraw.Draw(im)
    for i in range(7):
        x = 225 + r.uniform(-90, 90); y = 330 - r.uniform(80, 200) * eo(t); s = r.uniform(3, 6); d.ellipse([x - s, y - s, x + s, y + s], outline=(215, 250, 255, int(150 * env(t, .15, .5))), width=1)
    return im
def f_star(t):
    im = new(); d = ImageDraw.Draw(im); u = eo(t * 1.05); x, y = 40 + 360 * u, 60 + 190 * u; L = 150; a = env(t, .1, .5)
    for k in range(40):
        f = k / 40; px, py = x - L * f * .88, y - L * f * .47; put(im, px, py, 3 * (1 - f * .6), (225, 236, 255), a * (1 - f) ** 1.4 * .9)
    put(im, x, y, 7.5, (255, 255, 255), a); put(im, x, y, 14, (200, 220, 255), a * .35); return im
def f_embers(t):
    im = new(); r = np.random.default_rng(7); put(im, 225, 335, 80, (255, 140, 40), .32 * env(t, .15, .5))
    for i in range(40):
        x0 = 225 + r.uniform(-45, 45); L = r.uniform(110, 270); dr = r.uniform(-50, 50); e = eo(t); fl = .75 + .25 * math.sin(t * 20 + i)
        c = (255, int(r.uniform(130, 200)), 60); put(im, x0 + dr * e + 6 * math.sin(t * 6 + i), 335 - L * e, r.uniform(2.6, 4.2), c, .95 * env(t, .1, .5) * fl)
    return im
def f_fly(t):
    im = new(); r = np.random.default_rng(8)
    for i in range(10):
        x, y = r.uniform(70, 380), r.uniform(150, 360); pul = .55 + .45 * math.sin(t * 9 + i * 1.7)
        xx, yy = x + 14 * math.sin(t * 4 + i) , y - 40 * eo(t); put(im, xx, yy, 16, (205, 255, 90), .45 * pul * env(t, .15, .5)); put(im, xx, yy, 6.5, (240, 255, 170), .95 * pul * env(t, .15, .5))
    return im
def f_aurora(t):
    yy, xx = np.mgrid[0:S, 0:S].astype("float32"); c = -60 + 570 * eo(t); band = np.exp(-((xx - c) / 120) ** 2); ray = .6 + .4 * np.sin(xx / 9 + t * 5) * np.sin(xx / 29)
    h = np.clip(1 - yy / (170 + 70 * np.sin(xx / 70 + t * 4)), 0, 1) ** 1.4; a = band * ray * h * .55 * (1 - t ** 2.5); k = np.clip((xx - c) / 220 + .5, 0, 1)[..., None]
    col = np.array([70, 255, 175]) * (1 - k) + np.array([255, 90, 205]) * k
    im = Image.fromarray(np.dstack([col, np.clip(a, 0, 1) * 255]).astype("uint8"), "RGBA"); return soft(im, 2.5)
def f_bolt(t):
    im = new(); r = np.random.default_rng(10); fl = (sm(t / .05) * (1 - sm((t - .05) / .15))) + .5 * (sm((t - .3) / .03) * (1 - sm((t - .33) / .1)))
    d = ImageDraw.Draw(im); d.rectangle([0, 0, S, S], fill=(205, 222, 255, int(80 * fl)))
    b = new(); bd = ImageDraw.Draw(b); x, y = 215, 0; pts = [(x, y)]
    while y < 330: y += r.uniform(16, 30); x += r.uniform(-20, 20) + (230 - x) * .05; pts.append((x, y))
    a = int(255 * (sm(t / .04) * (1 - sm((t - .12) / .4)) + .5 * fl)); a = min(255, a)
    bd.line(pts, fill=(240, 246, 255, a), width=3); g = soft(b, 5); g.alpha_composite(g); im.alpha_composite(g); im.alpha_composite(soft(b, .6)); return im
def f_glint(t):
    im = new(); r = np.random.default_rng(11)
    for i in range(46):
        x = r.uniform(30, 420); y = r.uniform(250, 410); ph = r.uniform(0, 1); w = math.sin(math.pi * ((t * 1.3 + ph) % 1)) ** 3
        if math.hypot(x - 225, y - 225) < 205: put(im, x, y, r.uniform(2, 4.2), (255, 244, 215), .95 * w * env(t, .1, .7));
    d = ImageDraw.Draw(im); lvl = 430 - 60 * math.sin(math.pi * t); pts = [(x, lvl + 6 * math.sin(x / 33 + t * 6)) for x in range(0, S + 10, 10)]
    d.line(pts, fill=(255, 248, 235, int(95 * env(t, .15, .5))), width=3); return soft(im, .8)
def f_ripple(t):
    im = new(); d = ImageDraw.Draw(im)
    for j in range(3):
        u = t - j * .16
        if u > 0: rx = 12 + 175 * eo(u); ry = rx * .56; d.ellipse([225 - rx, 250 - ry, 225 + rx, 250 + ry], outline=(235, 250, 255, int(150 * (1 - u) ** 1.3)), width=2)
    return soft(im, 1.0)

FX = {1: (f_fog, (220, 235, 250)), 2: (f_gust, (200, 235, 210)), 3: (f_flurry, (255, 255, 255)), 4: (f_frost, (200, 230, 255)), 5: (f_sonar, (140, 235, 255)), 6: (f_star, (210, 225, 255)), 7: (f_embers, (255, 160, 70)), 8: (f_fly, (210, 255, 110)), 9: (f_aurora, (120, 255, 200)), 10: (f_bolt, (200, 220, 255)), 11: (f_glint, (255, 235, 190)), 12: (f_ripple, (225, 245, 255))}
NAMES = {1: "RainWindow", 2: "MonsoonHills", 3: "SnowfallNight", 4: "FrostedPane", 5: "DeepBlue", 6: "Cosmos", 7: "EmberNight", 8: "Fireflies", 9: "AuroraPeak", 10: "ThunderSky", 11: "GoldenShore", 12: "KoiPond"}
def frame(i, t): fn, col = FX[i]; im = new(); bloom(im, t, col); im.alpha_composite(fn(t)); return im
def T(): return [(k + 1) / NF for k in range(NF)]

def build(i):
    wd = os.path.join(P.ROOT, "build/work-legacy", f"r{i:02d}"); res = wd + "/res"; dr = res + "/drawable-nodpi"
    for f in os.listdir(dr):
        if f.startswith("tp") and f.endswith(".webp"): os.remove(os.path.join(dr, f))
    for k, t in enumerate(T()): frame(i, t).save(f"{dr}/tp{k:02d}.webp", quality=90, method=4)
    xml = open(res + "/raw/watchface.xml", encoding="utf-8").read(); xml = re.sub(r'    <PartAnimatedImage[^\n]*name="tap_fx">.*?</PartAnimatedImage>\n', "", xml, flags=re.S)
    seq = f'<SequenceImages frameRate="{FPS_FX}" thumbnail="tp00">' + "".join(f'<Image resource="tp{k:02d}" />' for k in range(NF)) + '</SequenceImages>'
    node = f'    <PartAnimatedImage x="0" y="0" width="450" height="450" name="tap_fx"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" />{seq}</PartAnimatedImage>\n'
    j = xml.index("    <PartText"); xml = xml[:j] + node + xml[j:]; open(res + "/raw/watchface.xml", "w", encoding="utf-8").write(xml)
    out = os.path.join(P.ROOT, "build/apks-touch", f"R{i:02d}_{NAMES[i]}_touch.apk")
    return P.package(wd, f"com.nightglass.r{i:02d}", f"R{i:02d} {NAMES[i].replace('Window', ' Window')}", out, 2, 34)

if __name__ == "__main__":
    if sys.argv[1:2] == ["sheet"]:
        scenes = {i: Image.open(os.path.join(P.ROOT, "build/previews_realistic", f)).convert("RGBA") for i in range(1, 13) for f in os.listdir(os.path.join(P.ROOT, "build/previews_realistic")) if f.startswith(f"R{i:02d}_")}
        W = Image.new("RGB", (12 * 150, 3 * 150))
        for i in range(1, 13):
            for r_, k in enumerate((3, 6, 10)): im = scenes[i].resize((S, S)).copy(); im.alpha_composite(frame(i, (k + 1) / NF)); W.paste(im.convert("RGB").resize((150, 150)), ((i - 1) * 150, r_ * 150))
        W.save(sys.argv[2])
    else:
        for i in [int(a) for a in sys.argv[1:]] or range(1, 13): print(build(i), flush=True)
