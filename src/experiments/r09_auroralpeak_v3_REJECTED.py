"""R09 Aurora Peak v3 - real night sky (Poly Haven CC0 HDRI: stars + Milky Way) + volumetric-looking aurora curtains (code, 20-frame loop),
a genuinely 3D snow mountain range (height-field ray-casting, snow/rock shading lit by the aurora, aerial fog), and huge bevelled ice-glass numerals filled with aurora colour."""
import sys, os, math; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "realistic"))
from photo3d import *; from kit import *
NF = 20; HZ = 300


def tile_noise(w, h, seed, k):
    r_ = np.random.default_rng(seed); F = np.fft.fft2(r_.normal(size=(h, w))); fy = np.fft.fftfreq(h)[:, None]; fx_ = np.fft.fftfreq(w)[None, :]; rr = np.sqrt(fy ** 2 + fx_ ** 2) + 1e-6
    n = np.real(np.fft.ifft2(F / rr ** k)); return (n - n.min()) / (n.max() - n.min())


# ---------------- 3D mountains: height-field ray-casting, painter's algorithm far -> near ----------------
def mountains():
    n = 1024; b = tile_noise(n, n, 5, 2.05); ridge = 1 - np.abs(2 * b - 1); Hm = ridge ** 2.0 * .62 + tile_noise(n, n, 6, 1.3) * .22 + tile_noise(n, n, 7, .9) * .06; Hm = (Hm - Hm.min()) / (Hm.max() - Hm.min())
    Hs = cv2.GaussianBlur(Hm, (0, 0), 1.0); gy, gx = np.gradient(Hs); slope = np.hypot(gx, gy) * 70; shade = np.clip(.55 - (gx * .9 + gy * .5) * 90, .12, 1.15).astype("float32")
    sc_h = 330.; f = 268.; img = np.zeros((S, S, 4), "float32"); cols = np.arange(S); phi = (cols - S / 2 + .5) / f; dx0 = np.sin(np.arctan(phi)); dz0 = np.cos(np.arctan(phi)); best = None
    for cand in np.random.default_rng(3).uniform(0, n, (60, 2)):     # pick the vantage point whose skyline is the most dramatic (high, jagged ridge line filling the view)
        cx0, cz0 = cand; hc = Hs[int(cz0), int(cx0)] * sc_h + 22; sky_y = np.full(S, 999.)
        for d in np.linspace(500, 80, 40):
            Hh = Hs[(cz0 + dz0 * d).astype(int) % n, (cx0 + dx0 * d).astype(int) % n]; sky_y = np.minimum(sky_y, HZ + (hc - Hh * sc_h) * f / d)
        sc = (HZ - sky_y).clip(0, 120).mean() + .6 * np.std(sky_y) - 400 * (sky_y < 130).mean() - 200 * (sky_y > 295).mean(); best = max(best or (-1, 0, 0), (sc, cx0, cz0))
    _, camx, camz = best; camh = Hs[int(camz), int(camx)] * sc_h + 22
    dirx = np.sin(np.arctan(phi)); dirz = np.cos(np.arctan(phi)); rows = np.arange(S)[:, None]
    fog = np.array([12, 30, 38], "float32"); rock = np.array([46, 56, 74], "float32"); snowc = np.array([225, 245, 250], "float32"); aur = np.array([.55, 1.0, .85], "float32")

    def bil(M, X, Z):
        x0 = np.floor(X).astype(int); z0 = np.floor(Z).astype(int); fx_ = X - x0; fz = Z - z0; x1 = (x0 + 1) % n; z1 = (z0 + 1) % n; x0 %= n; z0 %= n
        return (M[z0, x0] * (1 - fx_) + M[z0, x1] * fx_) * (1 - fz) + (M[z1, x0] * (1 - fx_) + M[z1, x1] * fx_) * fz
    for d in np.linspace(600, 50, 700):
        X = (camx + dirx * d) % n; Z = (camz + dirz * d) % n; H = bil(Hs, X, Z); sl = bil(slope, X, Z); sh = bil(shade, X, Z)
        ytop = np.clip(HZ + (camh - H * sc_h) * f / d, 0, S).astype(int)
        snow = np.clip((H - .16) * 7 - sl * .25, 0, 1); base = rock[None] * (1 - snow[:, None]) + snowc[None] * snow[:, None]
        col = base * (.22 + .95 * sh[:, None]) * aur[None] * .85
        k = 1 - np.exp(-d / 260.); col = col * (1 - k) + fog[None] * k; mask = rows >= ytop[None, :]
        img[..., :3][mask] = np.broadcast_to(col[None], (S, S, 3))[mask]; img[..., 3][mask] = 255
    return Image.fromarray(np.clip(img, 0, 255).astype("uint8"), "RGBA")


MT = mountains(); a_ = np.asarray(MT).copy(); a_[..., :3] = cv2.GaussianBlur(a_[..., :3], (0, 0), .6); MT = Image.fromarray(a_, "RGBA")


# ---------------- aurora curtains (animated, seamless loop) ----------------
def aurora(i):
    t = i / NF; x = np.linspace(0, 1, S)[None, :]; y = np.arange(S)[:, None].astype("float32"); out = np.zeros((S, S, 3), "float32")
    rg = np.random.default_rng(11)
    for c, (y0, amp, hgt, phs, col, w_) in enumerate([(165, 38, 150, 0, (.15, 1.0, .55), 1.0), (125, 30, 120, 2.1, (.25, .9, .9), .7), (200, 26, 110, 4.0, (.9, .35, 1.0), .55)]):
        base = y0 + amp * np.sin(2 * math.pi * (1.3 * x + t) + phs) + .45 * amp * np.sin(2 * math.pi * (3.1 * x - 2 * t) + 2 * phs) + .2 * amp * np.sin(2 * math.pi * (6.3 * x + 3 * t))
        rays = .55 + .45 * np.sin(2 * math.pi * (11 * x + 2 * t + phs)) * np.sin(2 * math.pi * (27 * x - t)) ; rays2 = .6 + .4 * np.sin(2 * math.pi * (45 * x + t * 1 + c))
        prof = np.exp(-np.clip(y - base, 0, None) / (hgt * .35)) * np.clip(1 - np.clip(base - y, 0, None) / 6, 0, 1)         # bright low edge fading upward (aurora curtains are lit from below)
        up = np.clip((y - (base - hgt)) / hgt, 0, 1) ; vert = np.clip(1 - np.abs(y - base) / hgt, 0, 1) ** 1.4 * (y < base + 14)
        inten = (vert * rays * rays2 * .95 + prof * .25) * w_ * np.clip(np.sin(math.pi * (x + .0)) ** .5 * 1.2, 0, 1)
        grad_c = np.array(col)[None, None] * np.array([1, 1, 1])[None, None]; top = np.clip((base - y) / hgt, 0, 1)[..., None]
        cc = grad_c * (1 - top) + np.array([.7, .35, 1.0])[None, None] * top * .7 * (c < 2)
        out += inten[..., None] * cc
    out = cv2.GaussianBlur(out, (0, 0), 1.6) + .35 * cv2.GaussianBlur(out, (0, 0), 14); return out


def nightsky():
    """real stars + Milky Way pulled out of the long-exposure night HDRI (high-pass = stars, band-pass = Milky Way) over a deep blue gradient"""
    v = view("qwantani_night", yaw=-110, pitch=30, fov=80).mean(2); low = cv2.GaussianBlur(v, (0, 0), 7); hf = np.clip(v - low, 0, None); mw = np.clip(cv2.GaussianBlur(v, (0, 0), 5) - cv2.GaussianBlur(v, (0, 0), 45), 0, None)
    yy = np.linspace(0, 1, S)[:, None] * np.ones((S, S)); base = np.dstack([.004 + .012 * yy, .010 + .022 * yy, .030 + .05 * yy])
    return base + hf[..., None] * np.array([1.0, 1.05, 1.2]) * 3.2 + mw[..., None] * np.array([.9, 1.0, 1.35]) * 2.2


SKY = nightsky()


def sky(i):
    au = aurora(i); a = SKY * .85; comp = 1 - np.exp(-(a + au * .95))                       # additive light, filmic roll-off
    img = Image.fromarray((np.clip(comp, 0, 1) ** (1 / 1.25) * 255).astype("uint8")).convert("RGBA"); img.alpha_composite(MT)
    return finish(np.asarray(img.convert("RGB")), vig=.75, grain=.018, seed=i)


f = Face(9, "AuroraPeak"); frames = [sky(i) for i in range(NF)]; base = frames[0]
for i, im in enumerate(frames): f.save(f"bg{i:02d}", im.convert("RGB"), lossy=True, q=86)
f.loop("bg", NF, 7); f.export("Real night sky + animated aurora + 3D snow peaks", base)

# ---------------- huge 3D ice-glass numerals filled with aurora gradient ----------------
cw, ch = 86, 138


def render(c):
    m_ = Image.new("L", (cw * 4, ch * 4), 0)
    if c == ":": return canvas(cw, ch)
    ImageDraw.Draw(m_).text((cw * 2, ch * 2 + 8), c, font=font("bahnschrift.ttf", 560), fill=255, anchor="mm")
    lit = shade3d(m_, depth=26, bevel=16, base=(255, 255, 255), spec=1.2, shin=34, alpha=1.0, rim=(210, 255, 240), env=(.8, 1, 1))
    g = grad(cw * 4, ch * 4, [(0, (120, 255, 190, 255)), (.5, (80, 220, 255, 255)), (1, (230, 120, 255, 255))]); L = np.asarray(lit, "float32"); G = np.asarray(g, "float32")[..., :3] / 255
    lum = L[..., :3].mean(2, keepdims=True) / 255; col = G * (.35 + .8 * lum) * 255 + np.clip(lum - .75, 0, 1) * 255 * 1.3
    glassa = L[..., 3:4] * .93; res = Image.fromarray(np.dstack([np.clip(col, 0, 255), glassa]).astype("uint8"), "RGBA"); sh = contact_shadow(m_, 10, 16, 12, .75); sh.alpha_composite(res)
    return sh.resize((cw, ch), Image.LANCZOS)


w, h = cell_sets(f.dr, "t", render, cw, ch); pos = [(48, 32), (136, 32), (78, 176), (166, 176)]
f.xml(time_at("t", w, h, pos, amb=190)); tl = sim_time(f.dr, "t", w, h, pos, None); f.export("Time - huge aurora ice-glass numerals", tl)
# ---------------- date (vertical, right) ----------------
f.xml('    <PartText x="268" y="212" width="220" height="30" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="90" /><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="19" color="#ffdcfff0" weight="BOLD"><Template>%s . %s . %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /><Parameter expression="[MONTH_S]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="150" /></PartText>\n')
dt = text_img("SAT . 07 . NOV", "bahnschrift.ttf", 19, (220, 255, 240), canvas_size=(220, 30)).rotate(-90, expand=True); dl = canvas(); dl.alpha_composite(dt, (378 - 15, 225 - dt.height // 2)); f.export("Date (vertical)", dl)
# ---------------- daylight bar (glass tube) + steps ----------------
tube = Image.new("L", (S * 2, S * 2), 0); ImageDraw.Draw(tube).rounded_rectangle([2 * 105, 2 * 392, 2 * 345, 2 * 404], radius=12, fill=255); tube = tube.resize((S, S), Image.LANCZOS)
tb = glass_panel(tube, base.convert("RGB"), tint=(120, 255, 200), tint_a=.15, blur_r=4); f.save("tube", tb); f.img("tube")
fill = Image.new("L", (S * 2, S * 2), 0); ImageDraw.Draw(fill).rounded_rectangle([2 * 108, 2 * 394, 2 * 342, 2 * 402], radius=8, fill=255); fill = fill.resize((S, S), Image.LANCZOS)
fl = shade3d(fill, depth=3, bevel=3, base=(110, 255, 190), spec=1.0, shin=20, rim=(220, 255, 240)); f.save("dayfill", fl)
f.img("dayfill", tr=[("scaleX", "max(.02,([HOUR_0_23]*60+[MINUTE])/1440)")], pivot=(108 / 450, .5)); gl = tb.copy(); gl.alpha_composite(fl)
f.export("Daylight bar (glass tube)", gl)
f.text(135, 366, 180, 22, "%s steps . %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 14, "#ffdcfff0", "BOLD", amb=120)
N.icon("msg", f"{f.dr}/ic_m.png", (170, 255, 220), 36); f.img("ic_m", 318, 330, 36, 36, launch="MESSAGE")
f.tap_fx(9); prev = base.copy(); [prev.alpha_composite(l) for l in (tl, dl, gl)]; print(f.finish(prev))
