"""Tap effects for R01-R12 (12 frames each, transparent 450x450), one idea per theme. Personal project."""
import math, os, sys, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import wfpack as P
S = 450; NF = 14; rng0 = lambda s: np.random.default_rng(s)
def sm(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def new(): return Image.new("RGBA", (S, S), (0, 0, 0, 0))
def glow(im, r=4, k=1):
    g = im.filter(ImageFilter.GaussianBlur(r))
    for _ in range(k): g.alpha_composite(g)
    g.alpha_composite(im); return g
def T(): return [(i + 1) / NF for i in range(NF)]

def fog(t):  # R01 finger-wipe on a misted window
    yy, xx = np.mgrid[0:S, 0:S].astype("float32"); d = np.hypot(xx - 225, yy - 225); r = 25 + 215 * sm(t * 1.25)
    a = np.clip((d - r) / 26, 0, 1) * .62 * sm(t / .2) * (1 - sm((t - .55) / .45)) + np.clip(1 - np.abs(d - r) / 5, 0, 1) * .35 * (1 - t)
    return Image.fromarray(np.dstack([np.full((S, S), 205), np.full((S, S), 220), np.full((S, S), 232), a * 255]).astype("uint8"), "RGBA")
def gust(t):  # R02 rain gust sheet
    im = new(); d = ImageDraw.Draw(im); r = rng0(2)
    for i in range(46):
        x0, y0, L, v = r.uniform(-120, 520), r.uniform(-120, 200), r.uniform(50, 110), r.uniform(.8, 1.3); p = t * v * 520
        x, y = x0 + p * .34, y0 + p * .94; a = int(200 * math.sin(math.pi * min(1, t * 1.05)) ** .7)
        d.line([(x, y), (x - L * .34, y - L * .94)], fill=(215, 240, 225, a), width=2)
    return glow(im, 2, 0)
def flurry(t):  # R03 snow flurry
    im = new(); d = ImageDraw.Draw(im); r = rng0(3)
    for i in range(80):
        ang = r.uniform(0, 6.28); sp = r.uniform(60, 210); sz = r.uniform(1.6, 4.6); x = 225 + math.cos(ang) * sp * t * 1.1 + 12 * math.sin(t * 9 + i); y = 225 + math.sin(ang) * sp * t * 1.1 + 180 * t * t * r.uniform(.5, 1.4)
        a = int(255 * (1 - sm((t - .5) / .5))); d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=(255, 255, 255, a))
    return glow(im, 2, 0)
def frost(t):  # R04 ice crystals grow from the centre then melt
    im = new(); d = ImageDraw.Draw(im); g = sm(t / .55); a = int(255 * (1 - sm((t - .62) / .38)))
    def branch(x, y, ang, L, depth):
        x2, y2 = x + math.cos(ang) * L * g, y + math.sin(ang) * L * g; d.line([(x, y), (x2, y2)], fill=(225, 244, 255, a), width=max(1, 4 - depth))
        if depth < 3 and g > .25:
            for s in (-1, 1): branch(x + math.cos(ang) * L * .55 * g, y + math.sin(ang) * L * .55 * g, ang + s * .95, L * .42, depth + 1)
    for k in range(6): branch(225, 225, k * math.pi / 3, 190, 0)
    return glow(im, 3, 1)
def sonar(t):  # R05 sonar ping + bubbles
    im = new(); d = ImageDraw.Draw(im)
    for j in range(3):
        u = t - j * .18
        if u > 0: r = 20 + 210 * u; d.ellipse([225 - r, 225 - r, 225 + r, 225 + r], outline=(120, 240, 255, int(220 * (1 - u) ** 1.3)), width=4)
    r2 = rng0(5)
    for i in range(16): x = r2.uniform(60, 390); y = 420 - (r2.uniform(120, 380)) * t; s = r2.uniform(3, 9); d.ellipse([x - s, y - s, x + s, y + s], outline=(210, 250, 255, int(210 * (1 - t))), width=2)
    return glow(im, 3, 0)
def stars(t):  # R06 three shooting stars + stardust
    im = new(); d = ImageDraw.Draw(im)
    for j, (x0, y0) in enumerate(((-30, 60), (60, -20), (-60, 200))):
        u = t * 1.25 - j * .14
        if 0 < u < 1:
            x, y = x0 + 560 * u, y0 + 360 * u
            for k in range(26): f = k / 26; d.ellipse([x - 150 * f * .84 - 2, y - 150 * f * .54 - 2, x - 150 * f * .84 + 2, y - 150 * f * .54 + 2], fill=(220, 235, 255, int(255 * (1 - f) * (1 - u * .6))))
            d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(255, 255, 255, 255))
    r = rng0(6)
    for i in range(40): x, y = r.uniform(30, 420), r.uniform(30, 330); a = int(255 * math.sin(math.pi * ((t * 1.4 + r.uniform(0, 1)) % 1)) ** 2); d.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=(255, 245, 210, a))
    return glow(im, 3, 0)
def embers(t):  # R07 ember burst with gravity
    im = new(); d = ImageDraw.Draw(im); r = rng0(7)
    for i in range(90):
        ang = r.uniform(-2.5, -.65); sp = r.uniform(120, 330); sz = r.uniform(1.8, 4.5); x = 225 + math.cos(ang) * sp * t; y = 330 + math.sin(ang) * sp * t + 260 * t * t
        c = (255, int(r.uniform(120, 210)), 50); a = int(255 * (1 - sm((t - .35) / .65)))
        d.line([(x, y), (x - math.cos(ang) * 9, y - math.sin(ang) * 9 - 7 * t)], fill=c + (a // 2,), width=2); d.ellipse([x - sz, y - sz, x + sz, y + sz], fill=c + (a,))
    return glow(im, 4, 1)
def swarm(t):  # R08 fireflies rush in, then scatter with a flash
    im = new(); d = ImageDraw.Draw(im); r = rng0(8)
    for i in range(30):
        sx, sy = r.uniform(40, 410), r.uniform(80, 400); ang = r.uniform(0, 6.28); p = sm(t / .5) if t < .5 else 1; x, y = sx + (225 - sx) * p, sy + (240 - sy) * p
        if t >= .5: u = (t - .5) / .5; x += math.cos(ang) * 190 * u; y += math.sin(ang) * 190 * u
        a = int(255 * (1 - sm((t - .75) / .25))); s = 5 + 3 * math.sin(i + t * 12) ** 2; d.ellipse([x - s, y - s, x + s, y + s], fill=(215, 255, 90, a))
    if .42 < t < .62: d.ellipse([225 - 60, 240 - 60, 225 + 60, 240 + 60], fill=(235, 255, 150, int(150 * (1 - abs(t - .52) / .1))))
    return glow(im, 5, 1)
def aurora(t):  # R09 curtain wave sweeps across the sky
    yy, xx = np.mgrid[0:S, 0:S].astype("float32"); c = -80 + 610 * t; band = np.exp(-((xx - c) / 90) ** 2); ray = .55 + .45 * np.sin(xx / 7 + t * 9) * np.sin(xx / 23)
    h = np.clip(1 - yy / (150 + 90 * np.sin(xx / 60 + t * 6)), 0, 1) ** 1.2; a = band * ray * h * 1.3; k = np.clip((xx - c) / 180 + .5, 0, 1)[..., None]
    col = np.array([60, 255, 170]) * (1 - k) + np.array([255, 70, 200]) * k
    return Image.fromarray(np.dstack([col, np.clip(a, 0, 1) * 255 * (1 - t ** 3)]).astype("uint8"), "RGBA")
def bolt(t):  # R10 lightning
    im = new(); d = ImageDraw.Draw(im); r = rng0(10)
    if t < .18: d.rectangle([0, 0, S, S], fill=(215, 230, 255, int(170 * (1 - t / .18))))
    a = int(255 * (1 - sm((t - .12) / .6))) if t > .06 else int(255 * t / .06)
    def path(x, y, tx, w, depth):
        pts = [(x, y)]
        while y < tx[1]:
            y += r.uniform(14, 30); x += r.uniform(-24, 24) + (tx[0] - x) * .06; pts.append((x, y))
            if depth < 2 and r.random() < .16: path(x, y, (x + r.uniform(-90, 90), y + r.uniform(60, 130)), w - 1, depth + 1)
        d.line(pts, fill=(235, 242, 255, a), width=max(1, w))
    path(205 + r.uniform(-30, 30), 0, (225, 350), 5, 0)
    return glow(im, 5, 1)
def shore(t):  # R11 wave wash with foam and sparkles
    im = new(); d = ImageDraw.Draw(im); lvl = 450 - 300 * math.sin(math.pi * t) ** .8; a = int(255 * (1 - sm((t - .7) / .3)))
    pts = [(x, lvl + 14 * math.sin(x / 31 + t * 7) + 7 * math.sin(x / 13 - t * 9)) for x in range(0, S + 10, 10)]
    d.polygon(pts + [(S, S), (0, S)], fill=(255, 235, 200, int(a * .10))); d.line(pts, fill=(255, 250, 240, a), width=6)
    r = rng0(11)
    for i in range(30):
        x = r.uniform(0, S); y = lvl + r.uniform(-8, 40); s = r.uniform(1.5, 3.8); d.ellipse([x - s, y - s, x + s, y + s], fill=(255, 255, 235, int(a * r.uniform(.4, 1))))
    return glow(im, 3, 0)
def ripples(t):  # R12 koi pond rings
    im = new(); d = ImageDraw.Draw(im)
    for j in range(4):
        u = t - j * .13
        if u > 0: rx = 15 + 190 * u; ry = rx * .56; d.ellipse([225 - rx, 250 - ry, 225 + rx, 250 + ry], outline=(235, 250, 255, int(230 * (1 - u) ** 1.2)), width=3)
    return glow(im, 2, 0)

FX = {1: ("fog", fog), 2: ("gust", gust), 3: ("flurry", flurry), 4: ("frost", frost), 5: ("sonar", sonar), 6: ("stars", stars), 7: ("embers", embers), 8: ("swarm", swarm), 9: ("aurora", aurora), 10: ("bolt", bolt), 11: ("shore", shore), 12: ("ripples", ripples)}
NAMES = {1: "RainWindow", 2: "MonsoonHills", 3: "SnowfallNight", 4: "FrostedPane", 5: "DeepBlue", 6: "Cosmos", 7: "EmberNight", 8: "Fireflies", 9: "AuroraPeak", 10: "ThunderSky", 11: "GoldenShore", 12: "KoiPond"}

def build(i):
    wd = os.path.join(P.ROOT, "build/work-legacy", f"r{i:02d}"); res = wd + "/res"; dr = res + "/drawable-nodpi"; nm, fn = FX[i]
    for k, t in enumerate(T()): fn(t).save(f"{dr}/tp{k:02d}.webp", quality=88, method=4, lossless=False)
    xml = open(res + "/raw/watchface.xml", encoding="utf-8").read()
    if "tap_fx" not in xml:
        seq = '<SequenceImages frameRate="14" thumbnail="tp00">' + "".join(f'<Image resource="tp{k:02d}" />' for k in range(NF)) + '</SequenceImages>'
        node = f'    <PartAnimatedImage x="0" y="0" width="450" height="450" name="tap_fx"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" />{seq}</PartAnimatedImage>\n'
        j = xml.index("    <PartText"); xml = xml[:j] + node + xml[j:]; open(res + "/raw/watchface.xml", "w", encoding="utf-8").write(xml)
    out = os.path.join(P.ROOT, "build/apks-touch", f"R{i:02d}_{NAMES[i]}_touch.apk")
    return P.package(wd, f"com.nightglass.r{i:02d}", f"R{i:02d} {NAMES[i].replace('Window',' Window')}", out, 2, 34)

if __name__ == "__main__":
    if sys.argv[1:2] == ["sheet"]:
        W = Image.new("RGB", (12 * 150, 3 * 150), (30, 30, 40))
        for i in range(1, 13):
            for r_, k in enumerate((3, 7, 11)): im = Image.new("RGBA", (S, S), (20, 22, 30, 255)); im.alpha_composite(FX[i][1]((k + 1) / NF)); W.paste(im.convert("RGB").resize((150, 150)), ((i - 1) * 150, r_ * 150))
        W.save(sys.argv[2])
    else:
        for i in [int(a) for a in sys.argv[1:]] or range(1, 13): print(build(i), flush=True)
