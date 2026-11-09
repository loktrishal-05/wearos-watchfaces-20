"""R02 Monsoon Hills v3 - REAL photographed misty monsoon forest (Poly Haven CC0 HDRI, 3D camera drift), live rain + drifting mist,
sun-dial arc as a brass tube with a lit 3D sun / moon ball that follows the real time of day, frosted 3D glass digits, glass date pill, rice-terrace steps as glass slabs."""
import sys, os, math; sys.path.insert(0, os.path.dirname(__file__))
from photo3d import *; from kit import *
rg = np.random.default_rng(22); NF = 18


def bgframe(i):
    t = i / NF * 2 * math.pi; v = view("misty_pines", yaw=198 + 4.5 * math.sin(t), pitch=3 + 1.2 * math.cos(t), fov=66 - 1.5 * math.sin(t), exposure=1.0)
    a = filmic(v * .62, 1.18, 1.18, lift=(0, .004, .003), gain=(.92, 1.02, 1.0)); return finish(a, vig=.7, grain=.02, seed=i)


f = Face(2, "MonsoonHills"); frames = [bgframe(i) for i in range(NF)]; base = frames[0]
for i, im in enumerate(frames): f.save(f"bg{i:02d}", im.convert("RGB"), lossy=True, q=84)
f.loop("bg", NF, 8); f.export("Photo background - misty monsoon forest (camera drift)", base)


# rain: two depth layers, vertical scroll loop (tileable), motion-blurred
def rainframe(k, nfr=10):
    L = canvas(); d = ImageDraw.Draw(L); r_ = np.random.default_rng(5)
    for layer, (n, ln, sp, al, wd) in enumerate([(120, 14, 1, 60, 1), (60, 30, 2, 110, 2)]):
        for _ in range(n):
            x = r_.uniform(-40, S + 40); y0 = r_.uniform(0, S); y = (y0 + sp * k * S / nfr) % S
            for yy in (y, y - S): d.line([(x, yy), (x - ln * .18, yy + ln)], fill=(215, 230, 240, al), width=wd)
    return blur(L, .5)


rf = [rainframe(k) for k in range(10)]
for k, im in enumerate(rf): f.save(f"rn{k:02d}", im)
f.xml('<Group name="rain"><Variant mode="AMBIENT" target="alpha" value="0" />'); f.loop("rn", 10, 14); f.xml('</Group>'); f.export("Rain streaks (2 depth layers)", rf[3])


# drifting ground mist (tileable fbm), two layers moving at different speeds = parallax
def tile_noise(w, h, seed, k):
    r_ = np.random.default_rng(seed); z = r_.normal(size=(h, w)); F = np.fft.fft2(z); fy = np.fft.fftfreq(h)[:, None]; fx_ = np.fft.fftfreq(w)[None, :]; rr = np.sqrt(fy ** 2 + fx_ ** 2) + 1e-6
    n = np.real(np.fft.ifft2(F / rr ** k)); n = (n - n.min()) / (n.max() - n.min()); return n


for j, (seed, sp, y0, al) in enumerate([(31, 5, 205, .22), (32, 11, 250, .26)]):
    n = tile_noise(450, 140, seed, 1.7); a = np.clip((n - .42) * 3.0, 0, 1) * al; a *= np.sin(np.linspace(0, math.pi, 140))[:, None] ** 1.2
    m = Image.fromarray(np.dstack([np.full((140, 450), 230), np.full((140, 450), 240), np.full((140, 450), 238), a * 255]).astype("uint8"), "RGBA"); w2 = Image.new("RGBA", (900, 140)); w2.paste(m, (0, 0)); w2.paste(m, (450, 0))
    f.save(f"mist{j}", w2); f.xml('<Group name="mist"><Variant mode="AMBIENT" target="alpha" value="0" />'); f.img(f"mist{j}", 0, y0, 900, 140, tr=[("x", f"-(({TSEC}*{sp})%450)")]); f.xml('</Group>')
mp = canvas(); mp.alpha_composite(w2.crop((0, 0, 450, 140)), (0, 205)); f.export("Drifting mist", mp)

# ---- sun-dial arc: brass tube (3D shaded) + tick studs
cx, cy, R = 225, 225, 168; m = Image.new("L", (S * 2, S * 2), 0); md = ImageDraw.Draw(m)
md.arc([2 * (cx - R), 2 * (cy - R), 2 * (cx + R), 2 * (cy + R)], 180, 360, fill=255, width=14); mk = m.resize((S, S), Image.LANCZOS)
brass = shade3d(mk, depth=6, bevel=3.2, base=(205, 160, 78), spec=1.1, shin=26, rim=(255, 225, 150), env=(1, .9, .7)); arcim = contact_shadow(mk, 2, 5, 4, .6); arcim.alpha_composite(brass)
studs = canvas()
for k in range(13):
    a = math.pi + k * math.pi / 12; sx, sy = cx + (R - 20) * math.cos(a), cy + (R - 20) * math.sin(a); s_ = sphere(3 if k % 3 else 4, (230, 200, 130)); studs.alpha_composite(s_, (int(sx - s_.width / 2), int(sy - s_.height / 2)))
arcim.alpha_composite(studs); f.save("arc", arcim); f.xml('<Group name="dial"><Variant mode="AMBIENT" target="alpha" value="120" />'); f.img("arc"); f.xml('</Group>'); f.export("Brass sun-dial arc", arcim)

# sun (lit ball + bloom) and moon (cratered ball) ride the arc; angle -90 at 06:00, 0 at noon, +90 at 18:00; the moon is on the opposite side
sunb = canvas(80, 80); sunb.alpha_composite(sphere(14, (255, 214, 120), shin=60), (26, 26)); sunb = glow(sunb, 9, 2)
mn = sphere(13, (225, 228, 235), light=(-.6, -.4, .6), spec=.25); a_ = np.asarray(mn).copy(); nz = noise(26, 26, 5, 8, 2); a_[..., :3] = (a_[..., :3] * (.82 + .3 * nz[..., None])).clip(0, 255).astype("uint8"); mn = glow(Image.fromarray(a_), 6, 1)


def orbit_sprite(ball, name):
    c = canvas(); c.alpha_composite(ball, (cx - ball.width // 2, cy - R - ball.height // 2)); f.save(name, c); return c


ang = "((([HOUR_0_23]*60+[MINUTE]+[SECOND]/60)-360+1440)%1440)/4-90"   # 06:00 -> -90 deg, 18:00 -> +90 deg, keeps swinging below the horizon at night
sc = orbit_sprite(sunb, "sun"); mc = orbit_sprite(mn, "moon")
f.xml('<Group name="orbs"><Variant mode="AMBIENT" target="alpha" value="150" />')
f.img("sun", tr=[("angle", ang), ("alpha", f"(abs({ang})<=92) ? 255 : 0")], pivot=(.5, .5))
f.img("moon", tr=[("angle", f"{ang}+180"), ("alpha", f"(abs({ang}-180)<=92 || abs({ang}+180)<=92) ? 255 : 0")], pivot=(.5, .5)); f.xml('</Group>')
oprev = sc.rotate(28); f.export("Sun ball on the dial (live)", oprev)

# ---- frosted 3D glass digits
cw, ch = 50, 84


def render(c):
    m_ = Image.new("L", (cw * 4, ch * 4), 0)
    if c == ":":
        d_ = ImageDraw.Draw(m_)
        for yy in (.34, .62): d_.ellipse([cw * 2 - 20, ch * 4 * yy - 20, cw * 2 + 20, ch * 4 * yy + 20], fill=255)
    else: ImageDraw.Draw(m_).text((cw * 2, ch * 2), c, font=font("bahnschrift.ttf", 384), fill=255, anchor="mm")
    sh_ = shade3d(m_, depth=22, bevel=14, base=(232, 242, 240), spec=1.0, shin=30, alpha=.92, rim=(190, 235, 230), env=(.7, 1, .9)); sh = contact_shadow(m_, 10, 18, 14, .7); sh.alpha_composite(sh_)
    return sh.resize((cw, ch), Image.LANCZOS)


w, h = cell_sets(f.dr, "t", render, cw, ch); pos = [(72, 190), (126, 190), (254, 190), (308, 190)]; colon = (189, 190)
f.xml(time_at("t", w, h, pos, colon=colon, amb=170)); tl = sim_time(f.dr, "t", w, h, pos, colon); f.export("Time - frosted 3D glass digits", tl)

# ---- date: glass pill
pm = Image.new("L", (S * 2, S * 2), 0); ImageDraw.Draw(pm).rounded_rectangle([2 * 160, 2 * 300, 2 * 290, 2 * 334], radius=34, fill=255); pm = pm.resize((S, S), Image.LANCZOS)
pill = glass_panel(pm, base.convert("RGB"), tint=(120, 190, 140), tint_a=.30); f.save("pill", pill); f.img("pill")
f.xml('    <PartText x="160" y="304" width="130" height="28"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="17" color="#ffeaf6e8" weight="BOLD"><Template>%s  %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="150" /></PartText>\n')
dt = text_img("SAT  07", "arialbd.ttf", 17, (234, 246, 232), canvas_size=(130, 28)); dl = canvas(); dl.alpha_composite(pill); dl.alpha_composite(dt, (160, 307)); f.export("Date - glass pill", dl)


# ---- steps: 8 rice-terrace slabs (glass), fill with progress
def slab(lit, wd, ht):
    mm = Image.fromarray(np.pad(np.full((ht, wd), 255, "uint8"), 6)).filter(ImageFilter.GaussianBlur(.8))
    return shade3d(mm, depth=9, bevel=4, base=(120, 215, 140) if lit else (60, 90, 70), spec=.9 if lit else .3, shin=24, alpha=.95 if lit else .55, rim=(200, 255, 205))


G = canvas()
for i in range(8):
    wd, ht = 20, 10 + i * 4; x = 128 + i * 24; y = 388 - ht
    for lit in (0, 1): f.save(f"st{i}{lit}", slab(lit, wd, ht))
    f.img(f"st{i}0", x - 6, y - 6, wd + 12, ht + 12); f.img(f"st{i}1", x - 6, y - 6, wd + 12, ht + 12, alpha=0, tr=[("alpha", f"([STEP_COUNT] >= max(1,[STEP_GOAL])*{i + .5}/8) ? 255 : 0")]); G.alpha_composite(slab(i < 5, wd, ht), (x - 6, y - 6))
f.export("Steps - rice terrace glass slabs", G)
f.text(150, 394, 150, 20, "%s steps  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 12, "#ffd4ecd6", amb=120)
N.icon("bell", f"{f.dr}/ic_b.png", (226, 245, 214), 34); f.img("ic_b", 330, 250, 34, 34, launch="CALENDAR")
f.tap_fx(2); prev = base.copy(); [prev.alpha_composite(l) for l in (rf[3], mp, arcim, oprev, tl, dl, G)]; print(f.finish(prev))
