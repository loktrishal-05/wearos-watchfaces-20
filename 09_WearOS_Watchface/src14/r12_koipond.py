"""R12 Koi Pond: two shaded koi swim as the hour/minute hands: body wave + tail beat (12-frame cycle chosen live), sway, shadows on dark water."""
import cv2
from kit import *


def pad(im, x, y, r, angle):
    leaf = canvas(2*r+4, 2*r+4); d = ImageDraw.Draw(leaf); c = r+2
    d.pieslice((2, 2, 2*r+2, 2*r+2), 24, 356, fill=(35, 80, 65), outline=(78, 123, 89), width=1)
    for a in range(45, 350, 45):
        d.line((c, c, c+(r-4)*math.cos(math.radians(a)), c+(r-4)*math.sin(math.radians(a))), fill=(58, 103, 75), width=1)
    im.alpha_composite(leaf.rotate(angle, Image.Resampling.BICUBIC), (x-c, y-c))


def lotus(im, x, y, r):
    petals = canvas(); d = ImageDraw.Draw(petals)
    for j in range(8):
        a = j*math.tau/8; tip = (x+r*math.cos(a), y+r*math.sin(a)); side = (-math.sin(a)*r*.28, math.cos(a)*r*.28)
        d.polygon([(x, y), (x+side[0]+r*.42*math.cos(a), y+side[1]+r*.42*math.sin(a)), tip, (x-side[0]+r*.42*math.cos(a), y-side[1]+r*.42*math.sin(a))], fill=(220+j*3, 157+j*5, 169+j*5))
    d.ellipse((x-4, y-4, x+4, y+4), fill=(247, 211, 128)); im.alpha_composite(petals)


def koi_frame(length, white, ph, SS=3):
    """top-view koi with a travelling body wave (ph 0..1 = one tail-beat), shaded body, patches, translucent veined fins, soft water shadow"""
    W = S * SS; top = 225 - length; n = 90; s = np.linspace(0, 1, n); L = length * .84
    ys = (top + s * L) * SS; amp = length * .075 * SS; xs = 225 * SS + amp * s ** 1.5 * np.sin(2 * np.pi * (s * .95 - ph))
    hw = length * .15 * SS * (np.sin(np.pi * np.clip(s ** .6, 0, 1)) ** .5) * (1.06 - .62 * s) + 1.0 * SS * (1 - s)
    dx = np.gradient(xs); dy = np.gradient(ys); nn = np.hypot(dx, dy); nx, ny = -dy / nn, dx / nn
    left = np.c_[xs + nx * hw, ys + ny * hw]; right = np.c_[xs - nx * hw, ys - ny * hw]
    body = Image.new("L", (W, W), 0); ImageDraw.Draw(body).polygon([tuple(p) for p in left] + [tuple(p) for p in right[::-1]], fill=255)
    base = np.array((236, 240, 232) if white else (232, 116, 44), "float32"); patch = np.array((214, 58, 34) if white else (246, 240, 226), "float32")
    yy, xx = np.mgrid[0:W, 0:W]; rg = np.random.default_rng(7 if white else 9)
    nz = cv2.GaussianBlur(rg.random((W // 24 + 2, W // 24 + 2)).astype("float32"), (0, 0), 1.2); nz = cv2.resize(nz, (W, W), interpolation=cv2.INTER_CUBIC); nz = (nz - nz.min()) / (nz.max() - nz.min())
    pm = np.clip((nz - (.52 if white else .56)) * 9, 0, 1) if white else np.clip((nz - .58) * 9, 0, 1)
    col = base[None, None] * (1 - pm[..., None]) + patch[None, None] * pm[..., None]
    if not white: col = col * (1 - .75 * (np.clip((nz - .3) * 0 + (np.roll(nz, 40, 0) > .62) * (1 - pm), 0, 1))[..., None]) + np.array((40, 36, 32), "float32") * (.75 * (np.roll(nz, 40, 0) > .62) * (1 - pm))[..., None]
    m = np.asarray(body, "float32") / 255; inside = (m > .5).astype("uint8"); dist = cv2.distanceTransform(inside, cv2.DIST_L2, 5)
    h = np.minimum(dist / (length * .05 * SS), 1); h = np.sin(h * np.pi / 2); gx = cv2.Sobel(cv2.GaussianBlur(h, (0, 0), 2 * SS), cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(cv2.GaussianBlur(h, (0, 0), 2 * SS), cv2.CV_32F, 0, 1, ksize=3)
    light = np.clip(.62 + .5 * h - .9 * gx * 1.0 - .5 * gy, .35, 1.25); sc = (.94 + .06 * np.sin(yy / (2.4 * SS) + np.sin(xx / (2.4 * SS)) * 1.3)); col = col * (light * sc)[..., None]
    spec = np.clip(h * (1 + .8 * (-gx) + .6 * (-gy)) - .9, 0, 1) ** 2 * 140; col = col + spec[..., None]
    out = Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype("uint8"), "RGBA")
    fins = Image.new("RGBA", (W, W), (0, 0, 0, 0)); fd = ImageDraw.Draw(fins); fc = tuple(int(v) for v in (base * .8 + 40 * .2)); fa = 150
    for side in (1, -1):  # pectoral fins: leaf shapes that flutter with the body wave
        i = int(n * .24); x0, y0 = xs[i] + side * hw[i] * .75, ys[i]; fl = length * .24 * SS; fw = math.sin(2 * np.pi * (ph + .25)) * .22; a0 = side * (.75 + fw)
        pts = [(x0, y0), (x0 + side * fl * .55, y0 + fl * .08), (x0 + side * fl * .95, y0 + fl * .42 + fw * fl * .2), (x0 + side * fl * .72, y0 + fl * .78), (x0 + side * fl * .25, y0 + fl * .5), (x0, y0 + fl * .22)]
        fd.polygon(pts, fill=fc + (fa,))
        for k in range(1, 5): fd.line([(x0, y0 + fl * .1), pts[2 if k < 3 else 3]], fill=(255, 255, 255, 55), width=SS)
    tl = length * .30 * SS; tx, ty = xs[-1], ys[-1]; ang = math.atan2(dx[-1], dy[-1]) + .3 * math.sin(2 * np.pi * (ph - .1))
    for layer in range(6):  # soft fan: nested lobes, increasing opacity towards the body
        sc_ = 1 - layer * .13; tail = []
        for sgn, rng_ in ((-1, range(0, 9)), (1, range(8, -1, -1))):
            for k in rng_:
                f_ = k / 8; aa = ang + sgn * (.1 + .62 * f_ + .06 * math.sin(f_ * 6 + ph * 6.28)); r = tl * sc_ * (.62 + .55 * math.sin(math.pi * (f_ * .8 + .12)) ** 1.3); tail.append((tx + math.sin(aa) * r, ty + math.cos(aa) * r))
        fd.polygon([(tx, ty)] + tail, fill=fc + (58 + layer * 22,))
    for sgn in (-1, 1):
        for k in range(8):
            aa = ang + sgn * (.1 + .62 * k / 7); r = tl * (.55 + .5 * math.sin(math.pi * (k / 7 * .8 + .12)) ** 1.3); fd.line([(tx, ty), (tx + math.sin(aa) * r, ty + math.cos(aa) * r)], fill=(255, 255, 255, 50), width=SS)
    fins = fins.filter(ImageFilter.GaussianBlur(.7 * SS))
    sh = Image.new("RGBA", (W, W), (0, 0, 0, 0)); sa = Image.merge("L", [out.split()[3]]).point(lambda v: int(v * .5)); fa_ = fins.split()[3].point(lambda v: int(v * .4))
    shadow_m = np.maximum(np.asarray(sa), np.asarray(fa_)); shm = Image.fromarray(shadow_m); shm = Image.fromarray(np.roll(np.roll(np.asarray(shm), 9 * SS, 1), 12 * SS, 0)).filter(ImageFilter.GaussianBlur(5 * SS))
    sh.putalpha(shm); res = sh; res.alpha_composite(fins); res.alpha_composite(out)
    d = ImageDraw.Draw(res)
    for sgn in (-1, 1):
        i = int(n * .085); ex, ey = xs[i] + sgn * hw[i] * .6, ys[i]; r = 1.9 * SS * length / 120 + SS
        d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(14, 14, 18, 255)); d.ellipse([ex - r * .4, ey - r * .6, ex + r * .1, ey - r * .1], fill=(255, 255, 255, 230))
    return res.resize((S, S), Image.Resampling.LANCZOS)


def koi(length, white): return koi_frame(length, white, 0)


def ripples(t):
    im = canvas(); d = ImageDraw.Draw(im)
    for x, y, offset in ((112, 175, 0), (323, 282, .5)):
        for j in range(3):
            age = (t+j/3+offset)%1; r = 8+age*78
            d.ellipse((x-r, y-r*.42, x+r, y+r*.42), outline=(113, 178, 165, int(75*(1-age)**1.5)), width=1)
    return im


f = Face(12, "KoiPond")
bg = radial(S, S, 210, 195, 310, [(0, (23, 57, 59)), (.6, (9, 35, 41)), (1, (3, 15, 25))])
n = noise(S, S, 60, 12); water = np.asarray(bg).copy(); water[:, :, :3] = np.clip(water[:, :, :3].astype(float) + (n[..., None]-.5)*10, 0, 255); bg = Image.fromarray(water)
f.xml('<Group name="pond"><Variant mode="AMBIENT" target="alpha" value="30" />'); f.save("koi_water", bg, lossy=True); f.img("koi_water"); f.xml('</Group>'); f.export("Dark pond water", bg)
f.xml('<Group name="ripple_motion"><Variant mode="AMBIENT" target="alpha" value="0" />')
frames = [ripples(i/24) for i in range(24)]
for i, im in enumerate(frames): f.save(f"koi_ripple{i:02d}", im, lossy=True)
f.loop("koi_ripple", 24, 8); f.xml('</Group>'); f.export("Expanding ripples", frames[8])
# two koi really SWIM: pre-rendered 10 fps loop (24 s lap): each fish follows a meandering orbit around the pond (radius wobble + speed changes), heading = path tangent,
# body wave + tail beat phase advances with the swimming speed. (Hands are gone: time is the pebble numerals in the middle.)
FPSW = 10; TL = 24; NFR = FPSW * TL; NPOSE = 12
fish = [(koi_frame(112, False, k / NPOSE), ) for k in range(NPOSE)]; fish = [x[0] for x in fish]; fishw = [koi_frame(138, True, k / NPOSE) for k in range(NPOSE)]
def crop_c(im): bb = im.getbbox(); return im.crop(bb), ((bb[0] + bb[2]) / 2 - 225, (bb[1] + bb[3]) / 2 - 225)   # sprite + offset of its centre
def path(t, R, direction, ph, wob):
    u = t / TL; th = direction * (2 * math.pi * u + .30 * math.sin(2 * math.pi * 2 * u + ph)) + ph; r = R + wob * math.sin(2 * math.pi * 3 * u + ph * 1.7) + .5 * wob * math.sin(2 * math.pi * 5 * u)
    return 225 + r * math.sin(th), 228 - r * math.cos(th)
def swim_frame(k):
    t = k / FPSW; L_ = canvas()
    for sprites, R, dr_, ph, wob, beats in ((fishw, 84, -1, 1.2, 9, 1.35), (fish, 122, 1, 3.9, 11, 1.1)):
        x0, y0 = path(t, R, dr_, ph, wob); x1, y1 = path(t + .08, R, dr_, ph, wob); hd = math.degrees(math.atan2(x1 - x0, -(y1 - y0)))
        pose = int(((beats * t + ph) % 1) * NPOSE) % NPOSE; sp, off = crop_c(sprites[pose]); rs = sp.rotate(-hd, Image.Resampling.BICUBIC, expand=True)
        a = math.radians(hd); ox = off[0] * math.cos(a) - off[1] * math.sin(a) * -1 * -1; ox, oy = off[0] * math.cos(a) + off[1] * math.sin(a) * -1 * -1, 0
        # rotate the centre offset with the sprite (clockwise heading hd)
        cx_, cy_ = off[0], off[1]; rx = cx_ * math.cos(a) - cy_ * math.sin(a); ry = cx_ * math.sin(a) + cy_ * math.cos(a)
        L_.alpha_composite(rs, (int(x0 + rx - rs.width / 2), int(y0 + ry - rs.height / 2)))
    return L_
swim_frames = [swim_frame(k) for k in range(NFR)]
for k, im in enumerate(swim_frames): f.save(f"koi_sw{k:02d}", im, lossy=True, q=84)   # 256 px frames stretched to 450: 240 full-size frames would exhaust the WFF runtime memory (crash seen)
f.xml('<Group name="swimming_koi"><Variant mode="AMBIENT" target="alpha" value="0" />'); f.loop("koi_sw", NFR, FPSW); f.xml('</Group>'); f.export("Two koi swimming laps around the pond (frame 40)", swim_frames[40])
dial = canvas(); d = ImageDraw.Draw(dial)
for j in range(12):
    a = j*math.tau/12; x, y = 225+142*math.sin(a), 225-142*math.cos(a)
    d.ellipse((x-2, y-2, x+2, y+2), fill=(139, 172, 145, 210))
for args in ((124, 288, 27, 50), (325, 150, 31, 140), (281, 290, 15, 90), (96, 150, 18, 200)): pad(dial, *args)
lotus(dial, 329, 145, 18); lotus(dial, 124, 284, 13)
f.save("koi_lilies", dial); f.xml('<Group name="lily_dial"><Variant mode="AMBIENT" target="alpha" value="85" />'); f.img("koi_lilies"); f.xml('</Group>'); f.export("Lily pad dial and flowers", dial)
date = canvas(); d = ImageDraw.Draw(date)
d.polygon([(145, 79), (163, 61), (195, 57), (225, 43), (255, 57), (287, 61), (305, 79), (275, 97), (225, 102), (175, 97)], fill=(60, 81, 77), outline=(153, 173, 144))
f.save("koi_date", date); f.img("koi_date"); f.text(153, 70, 144, 24, "%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]", "[MONTH_S]"], 15, "#ffe0e7cf", amb=140)
date.alpha_composite(text_img("SAT 07 NOV", "corbel.ttf", 15, (224, 231, 207), canvas_size=(144, 24)), (153, 70)); f.export("Lotus petal date label", date)
cell_sets(f.dr, "koi_digit", lambda c: text_img(c, "segoeuil.ttf", 54, (236, 244, 230), canvas_size=(34, 52)), 34, 52)
pos = [(190, 150), (226, 150), (190, 200), (226, 200)]
f.xml(time_at("koi_digit", 34, 52, pos, amb=170)); digital = sim_time(f.dr, "koi_digit", 34, 52, pos, None); f.export("Pebble-white time (hours over minutes)", digital)
stones = canvas(); f.xml('<Group name="pebble_steps"><Variant mode="AMBIENT" target="alpha" value="135" />')
for filled in (False, True):
    im = canvas(27, 20); d = ImageDraw.Draw(im); d.ellipse((1, 3, 26, 19), fill=(170, 190, 158) if filled else (45, 65, 65)); d.arc((4, 5, 23, 18), 195, 285, fill=(212, 222, 189) if filled else (77, 94, 87), width=1); f.save(f"koi_stone{int(filled)}", im)
for i in range(5):
    x = 148+i*32; f.img("koi_stone0", x, 379, 27, 20); f.img("koi_stone1", x, 379, 27, 20, alpha=0, tr=[("alpha", f"([STEP_COUNT]/max(1,[STEP_GOAL]) >= {(i+1)/5}) ? 255 : 0")]); stones.alpha_composite(Image.open(f"{f.dr}/koi_stone{int(i<3)}.png"), (x, 379))
f.xml('</Group>'); f.text(130, 406, 190, 18, "%s%% battery", ["[BATTERY_PERCENT]"], 11, "#ffaebfa8", amb=130)
stones.alpha_composite(text_img("76% battery", "corbel.ttf", 11, (174, 191, 168), canvas_size=(190, 18)), (130, 406)); f.export("Five step pebbles and battery", stones)
N.icon("bell", f"{f.dr}/koi_calendar.png", (212, 183, 158), 28); f.img("koi_calendar", 319, 320, 28, 28, launch="CALENDAR")
icon = canvas(); icon.alpha_composite(Image.open(f"{f.dr}/koi_calendar.png"), (319, 320)); f.export("Tappable calendar", icon)
preview = bg.copy()
for layer in (frames[8], swim_frames[40], dial, date, digital, stones, icon): preview.alpha_composite(layer)
f.tap_fx(12); apk = f.finish(preview)
assert os.path.getsize(apk) < 6*1024*1024
print(apk)
