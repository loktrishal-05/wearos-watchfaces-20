"""A01 Me-Filter: YOUR real photo as a stylish 'camera-filter' avatar (flower crown, sparkles, neon ring, caption-bar time, sticker date).
The photo never leaves this PC: it is cropped/graded here and baked into the APK on this PC only.
Usage:  python a01_avatar.py "C:/path/to/your_photo.jpg"      (no argument = a drawn placeholder head so the layout can be checked)
Idle: bokeh drifts, ring spins, sparkles twinkle, a hand waves and a 'Hi!' bubble pops every ~12 s. Tap cycles 3 reactions: hearts / confetti / WOW burst."""
import sys, os, math; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
from PIL import ImageEnhance
rg = np.random.default_rng(7); PHOTO = sys.argv[1] if len(sys.argv) > 1 else None
R = 138; CX, CY = 225, 190          # photo circle radius / centre

def placeholder():
    im = Image.new("RGB", (600, 600), (60, 40, 90)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 600, 600], fill=(86, 60, 120))
    d.ellipse([110, 420, 490, 760], fill=(40, 90, 140)); d.rectangle([265, 360, 335, 450], fill=(224, 172, 140)); d.ellipse([190, 130, 410, 400], fill=(236, 186, 152))
    d.pieslice([180, 100, 420, 330], 180, 360, fill=(46, 30, 30)); d.ellipse([245, 255, 270, 280], fill=(40, 30, 30)); d.ellipse([330, 255, 355, 280], fill=(40, 30, 30)); d.arc([255, 300, 345, 360], 20, 160, fill=(150, 60, 60), width=6)
    return im, (300, 270, 220)       # image, face centre, face width

def load_photo():
    if not PHOTO: return placeholder()
    import cv2
    im = Image.open(PHOTO).convert("RGB"); a = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2GRAY); cc = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    fs = cc.detectMultiScale(a, 1.1, 5, minSize=(max(40, im.width // 10),) * 2)
    if len(fs): x, y, w, h = max(fs, key=lambda f: f[2] * f[3]); return im, (x + w / 2, y + h / 2, w)
    print("no face found - centering the photo"); return im, (im.width / 2, im.height * .45, im.width * .45)

def portrait():
    im, (fx, fy, fw) = load_photo(); span = fw / (R * 2 * .56)       # face should fill ~56% of the circle width
    box = (fx - R * span, fy - R * span * 1.12, fx + R * span, fy + R * span * .88); crop = im.crop(tuple(int(v) for v in box)).resize((R * 2, R * 2), Image.LANCZOS)
    crop = ImageEnhance.Color(crop).enhance(1.28); crop = ImageEnhance.Contrast(crop).enhance(1.07); crop = ImageEnhance.Brightness(crop).enhance(1.05)
    crop = Image.blend(crop, crop.filter(ImageFilter.GaussianBlur(3)), .22)                    # soft 'beauty' glow
    p = crop.convert("RGBA"); blush = canvas(R * 2, R * 2); d = ImageDraw.Draw(blush)
    for sx in (-1, 1): d.ellipse([R + sx * R * .50 - 30, R * 1.12 - 18, R + sx * R * .50 + 30, R * 1.12 + 18], fill=(255, 110, 150, 85))
    p.alpha_composite(blur(blush, 12)); tint = grad(R * 2, R * 2, [(0, (255, 90, 190, 46)), (1, (60, 220, 255, 46))], vertical=False); p.alpha_composite(tint)
    L = canvas(); m = circle_mask(R * 2, R, 2.5); L.paste(p, (CX - R, CY - R), m); return L, (R, R * 1.0 - R * .05, R * .56 * 2)   # face centre inside the circle ~ (R, R)

def flower(d, x, y, r, col):
    for k in range(6):
        a = k * math.pi / 3; px, py = x + math.cos(a) * r * .62, y + math.sin(a) * r * .62; d.ellipse([px - r * .5, py - r * .5, px + r * .5, py + r * .5], fill=col + (255,), outline=(255, 255, 255, 120))
    d.ellipse([x - r * .38, y - r * .38, x + r * .38, y + r * .38], fill=(255, 214, 80, 255))
def crown():
    L = canvas(); d = ImageDraw.Draw(L); cols = [(255, 120, 170), (255, 255, 255), (190, 150, 255), (255, 170, 90), (120, 220, 255)]
    arc_c = (CX, CY - 10); rx, ry = R * .82, R * .90; pts = []
    for i in range(11):
        a = math.radians(196 + i * 14.8); pts.append((arc_c[0] + rx * math.cos(a), arc_c[1] + ry * math.sin(a)))
    for i, (x, y) in enumerate(pts):  # leaves first, then flowers
        d.ellipse([x - 14, y - 6, x + 14, y + 6], fill=(60, 190, 120, 255))
    for i, (x, y) in enumerate(pts): flower(d, x, y - 2, 13 + (i % 3) * 3, cols[i % 5])
    return glow(L, 3)
def star4(size, col):
    k = 4; im = Image.new("RGBA", (size * k, size * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = size * k / 2
    d.polygon([(c, 0), (c * 1.15, c * .85), (size * k, c), (c * 1.15, c * 1.15), (c, size * k), (c * .85, c * 1.15), (0, c), (c * .85, c * .85)], fill=col + (255,))
    return glow(im.resize((size, size), Image.LANCZOS), size * .12, 1)
def ring():
    k = 2; im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0)); yy, xx = np.mgrid[0:S * k, 0:S * k].astype("float32"); ang = (np.degrees(np.arctan2(yy - S * k / 2, xx - S * k / 2)) + 180) / 360; rr = np.hypot(xx - S * k / 2, yy - S * k / 2) / k
    cols = np.array([(255, 90, 190), (150, 110, 255), (60, 220, 255), (255, 225, 90), (255, 90, 190)], "float32"); idx = ang * 4; i0 = np.floor(idx).astype(int) % 4; fr = (idx - np.floor(idx))[..., None]; c = cols[i0] * (1 - fr) + cols[i0 + 1] * fr
    a = np.clip(1 - np.abs(rr - (R + 9)) / 4.2, 0, 1); out = Image.fromarray(np.dstack([c, a * 255]).astype("uint8"), "RGBA"); out = glow(out, 8, 1); return out.resize((S, S), Image.LANCZOS)
def hand_sprite():
    k = 4; W = 90; im = Image.new("RGBA", (W * k, W * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); sk = (255, 205, 70, 255); ol = (190, 120, 30, 255)
    for ang, ln in ((-28, 34), (-10, 40), (8, 38), (25, 31)):
        a = math.radians(ang - 90); x0, y0 = 45 * k, 62 * k; x1, y1 = x0 + math.cos(a) * ln * k, y0 + math.sin(a) * ln * k; d.line([(x0, y0), (x1, y1)], fill=sk, width=11 * k); d.ellipse([x1 - 5.5 * k, y1 - 5.5 * k, x1 + 5.5 * k, y1 + 5.5 * k], fill=sk)
    d.ellipse([27 * k, 48 * k, 63 * k, 82 * k], fill=sk); d.line([(30 * k, 62 * k), (14 * k, 48 * k)], fill=sk, width=10 * k); d.ellipse([9 * k, 43 * k, 21 * k, 55 * k], fill=sk)
    return glow(im.resize((W, W), Image.LANCZOS), 1.2, 1)
def bubble(txt):
    k = 3; W, H = 96, 64; im = Image.new("RGBA", (W * k, H * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([4 * k, 4 * k, 92 * k, 46 * k], radius=22 * k, fill=(255, 255, 255, 255)); d.polygon([(62 * k, 44 * k), (74 * k, 44 * k), (80 * k, 60 * k)], fill=(255, 255, 255, 255))
    d.text((48 * k, 25 * k), txt, font=font("arialbd.ttf", 30 * k), fill=(255, 70, 160, 255), anchor="mm"); return glow(im.resize((W, H), Image.LANCZOS), 2, 1)

def bokeh_frames(n=12):
    base = [(rg.uniform(0, 450), rg.uniform(0, 450), rg.uniform(10, 38), rg.uniform(.4, 1.0), [(255, 90, 190), (150, 110, 255), (60, 220, 255), (255, 225, 90)][rg.integers(4)]) for _ in range(34)]; out = []
    for i in range(n):
        bg = grad(S, S, [(0, (30, 14, 66)), (.5, (84, 30, 110)), (1, (16, 60, 110))]); d_ = canvas(); d = ImageDraw.Draw(d_)
        for (x, y, r, sp, c) in base: yy = (y - i / n * 450 * sp * .5) % 520 - 35; d.ellipse([x - r, yy - r, x + r, yy + r], fill=c + (70,), outline=c + (150,), width=2)
        bg.alpha_composite(blur(d_, 2)); out.append(bg)
    return out
def heart(size, col):
    k = 4; im = Image.new("RGBA", (size * k,) * 2, (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = size * k
    d.ellipse([s * .08, s * .12, s * .55, s * .6], fill=col + (255,)); d.ellipse([s * .45, s * .12, s * .92, s * .6], fill=col + (255,)); d.polygon([(s * .1, s * .45), (s * .9, s * .45), (s * .5, s * .92)], fill=col + (255,))
    return glow(im.resize((size, size), Image.LANCZOS), 2, 1)
def reactions(n=12):
    A_, B_, C_ = [], [], []; hs = [(rg.uniform(70, 380), rg.uniform(.8, 1.4), rg.integers(16, 30), rg.uniform(0, 6)) for _ in range(10)]; cf = [(rg.uniform(20, 430), rg.uniform(-30, 0), rg.uniform(1, 2.4), rg.uniform(4, 9), [(255, 90, 190), (255, 225, 90), (60, 220, 255), (150, 110, 255), (120, 255, 160)][rg.integers(5)], rg.uniform(0, 6)) for _ in range(70)]
    for i in range(n):
        t = (i + 1) / n; a = canvas()
        for (x, sp, sz, ph) in hs:
            y = 420 - 380 * t * sp; xx = x + 14 * math.sin(t * 6 + ph); h = heart(int(sz), (255, 80, 130)); h.putalpha(h.split()[3].point(lambda v: int(v * min(1, (1 - t) * 2.2)))); a.alpha_composite(h, (int(xx - sz / 2), int(y - sz / 2)))
        A_.append(a); b = canvas(); d = ImageDraw.Draw(b)
        for (x, y0, vy, sz, c, ph) in cf:
            y = y0 + vy * t * 460 + 40 * t * t * 100; w = sz; ang = ph + t * 10; dx, dy = math.cos(ang) * w, math.sin(ang) * w * .5
            if 0 < y < 450: d.polygon([(x - dx, y - dy), (x + dx, y + dy), (x + dx + 2, y + dy + 4), (x - dx + 2, y - dy + 4)], fill=c + (int(255 * min(1, (1 - t) * 2.5)),))
        B_.append(b); c_ = canvas(); d = ImageDraw.Draw(c_); e = 1 - (1 - t) ** 3
        for k in range(16):
            a0 = k * 22.5 + t * 30; r0 = 150 * e; r1 = r0 + 60 * e; d.line([(225 + r0 * math.cos(math.radians(a0)), 190 + r0 * math.sin(math.radians(a0))), (225 + r1 * math.cos(math.radians(a0)), 190 + r1 * math.sin(math.radians(a0)))], fill=(255, 225, 90, int(230 * (1 - t))), width=4)
        d.ellipse([225 - 150 * e, 190 - 150 * e, 225 + 150 * e, 190 + 150 * e], outline=(255, 90, 190, int(220 * (1 - t))), width=6)
        s = font("arialbd.ttf", int(56 + 18 * math.sin(math.pi * min(1, t * 1.3)))); tt = Image.new("RGBA", (260, 100), (0, 0, 0, 0)); ImageDraw.Draw(tt).text((130, 50), "WOW!", font=s, fill=(255, 255, 255, int(255 * min(1, (1 - t) * 3))), anchor="mm", stroke_width=5, stroke_fill=(255, 70, 160, int(255 * min(1, (1 - t) * 3))))
        c_.alpha_composite(glow(tt.rotate(-8 * (1 - t), resample=Image.BICUBIC), 3, 1), (95, 80)); C_.append(glow(c_, 3, 1))
    return A_, B_, C_

f = Face(1, "MeFilter", "A")
bf = bokeh_frames(); [f.save(f"bk{i:02d}", im.convert("RGB"), lossy=True, q=85) for i, im in enumerate(bf)]; f.loop("bk", 12, 5); f.export("Background bokeh", bf[0])
port, _ = portrait(); f.save("ph", port); f.img("ph"); f.export("Your photo (graded, circle)", port)
rg_img = ring(); f.save("ring", rg_img); f.rot("ring", f"(({TSEC}*38)%360)"); f.export("Neon colour ring", rg_img)
cr = crown(); f.save("crown", cr); f.img("crown"); f.export("Flower crown", cr)
for k, c in enumerate(((255, 255, 255), (255, 225, 120), (150, 230, 255))): f.save(f"st{k}", star4(28, c))
spots = [(80, 130, 0, 1.0), (355, 100, 1, .8), (390, 200, 2, 1.1), (60, 240, 1, .7), (310, 40, 0, .9), (150, 55, 2, .8)]
for i, (x, y, c, sc) in enumerate(spots):
    f.img(f"st{c}", x - 14, y - 14, 28, 28, pivot=(.5, .5), tr=[("scaleX", f"0.35+0.65*abs(sin({TSEC}*{1.6 + i * .37:.2f}+{i * 1.3:.1f}))*{sc}"), ("scaleY", f"0.35+0.65*abs(sin({TSEC}*{1.6 + i * .37:.2f}+{i * 1.3:.1f}))*{sc}"), ("angle", f"({TSEC}*{25 + i * 9})%360")])
sp = canvas()
for (x, y, c, sc) in spots: sp.alpha_composite(Image.open(f"{f.dr}/st{c}.png"), (x - 14, y - 14))
f.export("Sparkles", sp)
# waving hand + Hi! bubble (pops every 12 s for 3.5 s)
f.save("hand", hand_sprite()); f.save("hi", bubble("Hi!"))
f.img("hand", 330, 118, 90, 90, pivot=(.5, .9), tr=[("angle", f"26*sin({TSEC}*5.5)")])
f.img("hi", 262, 62, 96, 64, pivot=(.8, .9), alpha=0, tr=[("alpha", f"(fract({TSEC}/12) < .3) ? 255 : 0"), ("scaleX", f"min(1, fract({TSEC}/12)*14)"), ("scaleY", f"min(1, fract({TSEC}/12)*14)")])
L = canvas(); L.alpha_composite(Image.open(f"{f.dr}/hand.png"), (330, 118)); L.alpha_composite(Image.open(f"{f.dr}/hi.png"), (262, 62)); f.export("Waving hand + Hi! bubble", L)
# tap reactions (cycle)
ra, rb, rc = reactions(); seqs = ""
for nm, fr in (("ra", ra), ("rb", rb), ("rc", rc)):
    for i, im in enumerate(fr): f.save(f"{nm}{i:02d}", im, lossy=True, q=82)
    seqs += N.seq(nm, 12, 12)
f.xml(f'    <PartAnimatedImage x="0" y="0" width="450" height="450" name="react"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" /><AnimatedImages change="TAP">{seqs}</AnimatedImages></PartAnimatedImage>\n')
# caption-bar time (like a camera caption), sticker date, steps star
band = canvas(); ImageDraw.Draw(band).rectangle([0, 322, 450, 384], fill=(0, 0, 0, 120)); f.save("band", band); f.img("band"); f.export("Caption bar", band)
def render(ch):
    cw, chh = 46, 62; im = canvas(cw, chh); d = ImageDraw.Draw(im)
    if ch == ":": d.ellipse([19, 18, 27, 26], fill=(255, 255, 255, 255)); d.ellipse([19, 38, 27, 46], fill=(255, 255, 255, 255)); return im
    sh = canvas(cw, chh); ImageDraw.Draw(sh).text((cw / 2 + 1, chh / 2 + 3), ch, font=font("arlrdbd.ttf", 54), fill=(0, 0, 0, 150), anchor="mm"); im.alpha_composite(blur(sh, 2)); d.text((cw / 2, chh / 2), ch, font=font("arlrdbd.ttf", 54), fill=(255, 255, 255, 255), anchor="mm"); return im
w, h = cell_sets(f.dr, "t", render, 46, 62); pos = [(92, 322), (136, 322), (222, 322), (266, 322)]; colon = (178, 322)
# (digit x positions give a centred 10:08 with a gap for the colon)
pos = [(128, 322), (168, 322), (240, 322), (280, 322)]; colon = (204, 322); f.xml(time_at("t", w, h, pos, colon=colon, amb=150)); tl = sim_time(f.dr, "t", w, h, pos, colon); f.export("Time (caption bar)", tl)
pill = canvas(130, 40); ImageDraw.Draw(pill).rounded_rectangle([2, 2, 128, 38], radius=19, fill=(255, 225, 90, 255), outline=(255, 255, 255, 255), width=3); pill = glow(pill.rotate(8, expand=True, resample=Image.BICUBIC), 2, 1); f.save("pill", pill); f.img("pill", 34, 70, pill.width, pill.height)
f.xml('    <PartText x="36" y="72" width="130" height="38" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="-8" /><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="17" color="#ff3a1560" weight="BOLD"><Template>%s %s %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /><Parameter expression="[MONTH_S]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="120" /></PartText>\n')
dd = L2 = canvas(); dd.alpha_composite(pill, (34, 70)); dd.alpha_composite(text_img("SAT 07 NOV", "arialbd.ttf", 17, (58, 21, 96), canvas_size=(130, 38)).rotate(8, expand=True), (36, 72)); f.export("Date sticker", dd)
f.text(100, 388, 250, 24, "%s steps  /  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 15, "#ffffffff", "BOLD")
N.icon("msg", f.dr + "/ic_msg.png", (255, 120, 210), 42); N.icon("bell", f.dr + "/ic_bell.png", (255, 225, 90), 42); f.img("ic_msg", 170, 400, 42, 42, launch="MESSAGE"); f.img("ic_bell", 238, 400, 42, 42, launch="CALENDAR")
prev = bf[0].copy(); [prev.alpha_composite(l) for l in (port, rg_img, cr, sp, L, band, tl, dd)]; print(f.finish(prev))
