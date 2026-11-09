"""R05 Deep Blue v5 - exactly what was asked: a REAL cinematic underwater photo (giant manta ray gliding over a reef, Wikimedia Commons CC BY-SA 4.0, Arturo de Frias Marques)
and a MINIMAL UI: just a clean time and a small date line. The photo gets a slow floating camera, nothing else covers it (a few drifting particles only)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(__file__))
from photo3d import *; from kit import *
NF = 24; rg = np.random.default_rng(66)
SRC = cv2.cvtColor(cv2.imread(os.path.join(ASSETS, "uw_manta.jpg")), cv2.COLOR_BGR2RGB)          # 3000 x 1987


def extended(img):
    """square canvas: the wide photo sits in the middle, deep-water above and the dark reef continued below (edge colours blurred + feathered)"""
    h, w = img.shape[:2]; side = int(w * 1.0); top = int((side - h) * .34); bot = side - h - top
    big = cv2.copyMakeBorder(img, top, bot, 0, 0, cv2.BORDER_REPLICATE); big = big.astype("float32")
    blur_ = cv2.GaussianBlur(big, (0, 0), 70); yy = np.arange(side)[:, None, None].astype("float32")
    wt = np.clip((top - yy + 40) / 50, 0, 1) + np.clip((yy - (top + h) + 40) / 50, 0, 1); wt = np.clip(wt, 0, 1)
    out = big * (1 - wt) + blur_ * wt
    dark = np.clip((yy - (top + h * .72)) / (side - top - h * .72), 0, 1) ** 1.3; out = out * (1 - .55 * dark)             # reef fades to dark: calm space for the time
    return np.clip(out, 0, 255).astype("uint8")


SQ = extended(SRC); SIDE = SQ.shape[0]


def bgframe(i):
    t = 2 * math.pi * i / NF; z = 1.0 + .035 * (.5 - .5 * math.cos(t)); size = SIDE / z; cx = SIDE / 2 + 36 * math.sin(t); cy = SIDE / 2 + 22 * math.cos(t)
    x0 = int(np.clip(cx - size / 2, 0, SIDE - size)); y0 = int(np.clip(cy - size / 2, 0, SIDE - size)); crop = SQ[y0:int(y0 + size), x0:int(x0 + size)]
    a = cv2.resize(crop, (S, S), interpolation=cv2.INTER_AREA).astype("float32") / 255; a = a ** 1.05; lum = a.mean(2, keepdims=True); a = np.clip(lum + (a - lum) * 1.12, 0, 1); a = np.clip((a - .5) * 1.08 + .5, 0, 1)
    return finish((a * 255).astype("uint8"), vig=.55, grain=.010, seed=i)


f = Face(5, "DeepBlue"); frames = [bgframe(i) for i in range(NF)]; base = frames[0]
for i, im in enumerate(frames): f.save(f"bg{i:02d}", im.convert("RGB"), lossy=True, q=88)
f.loop("bg", NF, 8); f.export("Real underwater photo - giant manta ray (slow floating camera)", base)
# a few drifting particles only (marine snow), very subtle
SN = [(rg.uniform(0, 450), rg.uniform(0, 450), rg.uniform(.7, 1.8), rg.uniform(.3, .8)) for _ in range(60)]; snf = []
for k in range(16):
    L = canvas(); d = ImageDraw.Draw(L); u = k / 16
    for (x, y, r, a) in SN:
        xx = (x - 24 * u * r * .5) % 450; yy = (y + 30 * u * r * .5) % 450; d.ellipse([xx - r, yy - r, xx + r, yy + r], fill=(215, 240, 255, int(100 * a)))
    snf.append(blur(L, .7))
for k, im in enumerate(snf): f.save(f"sn{k:02d}", im, lossy=True, q=80)
f.xml('<Group name="snow"><Variant mode="AMBIENT" target="alpha" value="0" />'); f.loop("sn", 16, 6); f.xml('</Group>'); f.export("Marine snow (subtle)", snf[3])
# ---- time: clean thin white numerals with a soft shadow (nothing behind them)
cw, ch = 54, 96


def render(c):
    im = canvas(cw, ch)
    if c == ":":
        d = ImageDraw.Draw(im)
        for yy in (.36, .66): d.ellipse([cw / 2 - 4, ch * yy - 4, cw / 2 + 4, ch * yy + 4], fill=(240, 250, 255, 235))
        return glow(im, 2, 1)
    sh = canvas(cw, ch); ImageDraw.Draw(sh).text((cw / 2 + 1, ch / 2 + 3), c, font=font("bahnschrift.ttf", 92), fill=(0, 20, 40, 150), anchor="mm"); im.alpha_composite(blur(sh, 3))
    ImageDraw.Draw(im).text((cw / 2, ch / 2), c, font=font("bahnschrift.ttf", 92), fill=(240, 250, 255, 245), anchor="mm"); return im


w, h = cell_sets(f.dr, "t", render, cw, ch); pos = [(80, 262), (138, 262), (254, 262), (312, 262)]; colon = (198, 262)
f.xml(time_at("t", w, h, pos, colon=colon, amb=200)); tl = sim_time(f.dr, "t", w, h, pos, colon); f.export("Time - clean white numerals", tl)
# ---- date: one small line, no plate
f.xml('    <PartText x="125" y="364" width="200" height="22"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="15" color="#ffe6f6ff" weight="NORMAL"><Template>%s  %s  %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /><Parameter expression="[MONTH_S]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="170" /></PartText>\n')
dl = text_img("SAT  07  NOV", "bahnschrift.ttf", 15, (230, 246, 255), canvas_size=(200, 22)); dd = canvas(); dd.alpha_composite(dl, (125, 364)); f.export("Date line", dd)
N.icon("bell", f"{f.dr}/ic_b.png", (210, 236, 250), 30); f.img("ic_b", 210, 396, 30, 30, launch="CALENDAR")
f.tap_fx(5); prev = base.copy(); [prev.alpha_composite(l) for l in (snf[3], tl, dd)]; print(f.finish(prev))
