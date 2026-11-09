"""A02 Synthwave Drive - 80s neon: striped sun, moving perspective grid (you are driving toward the horizon), chrome italic numerals,
steps = native progress ring around the sun, date = flickering neon tube sign, fuel-gauge battery. Tap = TURBO (speed lines + flash). All drawn by code."""
import sys, os, math; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
rg = np.random.default_rng(80); HZ = 300; NF = 16

def frame(i):
    ph = i / NF; im = grad(S, S, [(0, (14, 4, 40)), (.35, (60, 10, 90)), (.62, (190, 40, 130)), (.67, (255, 120, 90)), (.671, (10, 2, 24)), (1, (24, 4, 50))])
    d = ImageDraw.Draw(im)
    for (x, y, b) in STARS: d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(255, 255, 255, int(120 + 120 * math.sin(i / NF * 6.28 * 2 + b))))
    sun = canvas(); sd = ImageDraw.Draw(sun); sy = 262; r = 104
    sg = grad(2 * r, 2 * r, [(0, (255, 235, 90)), (.5, (255, 120, 120)), (1, (255, 40, 170))]); m = Image.new("L", (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * r - 1, 2 * r - 1], fill=255)
    sun.paste(sg, (225 - r, sy - r), m)
    for k in range(7):  # slits get thicker toward the bottom and slide down with the loop so the sun 'pulses'
        yy = sy + 6 + k * 15 + ph * 15; th = 1.5 + k * 1.6; sd.rectangle([225 - r, yy, 225 + r, yy + th], fill=(0, 0, 0, 0))
    ca = np.asarray(sun).copy(); yy_, _ = np.mgrid[0:S, 0:S]
    for k in range(7):
        y0 = sy + 6 + k * 15 + ph * 15; th = 1.5 + k * 1.6; ca[(yy_ >= y0) & (yy_ < y0 + th)] = 0
    ca[HZ:] = 0; sun = Image.fromarray(ca, "RGBA"); im.alpha_composite(glow(sun.copy(), 14, 1)); im.alpha_composite(sun)
    mt = canvas(); md = ImageDraw.Draw(mt); pts = [(0, HZ), (40, HZ - 36), (70, HZ - 14), (118, HZ - 62), (160, HZ - 18), (190, HZ)]; md.polygon(pts, fill=(14, 2, 36, 255)); md.line(pts, fill=(255, 60, 200, 255), width=2)
    pts2 = [(260, HZ), (300, HZ - 24), (340, HZ - 70), (378, HZ - 30), (414, HZ - 52), (450, HZ)]; md.polygon(pts2, fill=(14, 2, 36, 255)); md.line(pts2, fill=(255, 60, 200, 255), width=2); im.alpha_composite(glow(mt, 3, 1))
    gl = canvas(); gd = ImageDraw.Draw(gl); H = S - HZ
    for k in range(0, 16):
        u = max(0, (k + ph)) / 11; y = HZ + H * (u ** 2.1) * 1.05
        if y > HZ and y < S + 4: gd.line([(0, y), (S, y)], fill=(255, 70, 210, int(255 * min(1, (y - HZ) / 30))), width=2 if y < 380 else 3)
    for j in range(-12, 13):
        xb = 225 + j * 62; gd.line([(225 + j * 6, HZ), (xb * 1.0 + (xb - 225) * 1.2, S + 60)], fill=(255, 70, 210, 215), width=2)
    gl = glow(gl, 3, 2); im.alpha_composite(gl); hz = canvas(); ImageDraw.Draw(hz).line([(0, HZ), (S, HZ)], fill=(120, 240, 255, 255), width=3); im.alpha_composite(glow(hz, 4, 1))
    return im
STARS = [(rg.uniform(20, 430), rg.uniform(15, 200), rg.uniform(0, 6)) for _ in range(46)]

f = Face(2, "SynthwaveDrive", "A"); fr = [frame(i) for i in range(NF)]
for i, im in enumerate(fr): f.save(f"g{i:02d}", im.convert("RGB"), lossy=True, q=85)
f.loop("g", NF, 12); f.export("Sky + sun + mountains + grid", fr[0])
# chrome italic numerals
def render(ch):
    cw, chh = 74, 112; k = 3; m = Image.new("L", (cw * k, chh * k), 0); d = ImageDraw.Draw(m)
    if ch == ":": d.rectangle([cw * k * .42, chh * k * .32, cw * k * .56, chh * k * .42], fill=255); d.rectangle([cw * k * .42, chh * k * .6, cw * k * .56, chh * k * .7], fill=255)
    else: d.text((cw * k / 2, chh * k / 2), ch, font=font("ariblk.ttf", 100 * k), fill=255, anchor="mm")
    m = m.transform(m.size, Image.AFFINE, (1, .26, -.13 * chh * k, 0, 1, 0), Image.BICUBIC)
    fill = grad(cw * k, chh * k, [(0, (255, 255, 255)), (.42, (140, 230, 255)), (.5, (40, 20, 110)), (.56, (255, 90, 200)), (1, (255, 190, 120))]); body = canvas(cw * k, chh * k); body.paste(fill, (0, 0), m)
    edge = Image.fromarray(np.clip(np.asarray(m.filter(ImageFilter.MaxFilter(7)), "int16") - np.asarray(m, "int16"), 0, 255).astype("uint8")); neon = canvas(cw * k, chh * k); neon.paste(Image.new("RGBA", m.size, (255, 60, 210, 255)), (0, 0), edge); body.alpha_composite(neon)
    body = glow(body, 9 * k / 3, 1); return body.resize((cw, chh), Image.LANCZOS)
w, h = cell_sets(f.dr, "t", render, 74, 112); pos = [(60, 66), (122, 66), (254, 66), (316, 66)]; colon = (188, 66)
f.xml(time_at("t", w, h, pos, colon=colon, amb=150)); tl = sim_time(f.dr, "t", w, h, pos, colon); f.export("Time chrome numerals", tl)
# date: neon tube sign (flickers)
sign = canvas(210, 40); ImageDraw.Draw(sign).rounded_rectangle([3, 3, 206, 36], radius=10, outline=(90, 240, 255, 255), width=3); sign = glow(sign, 4, 2); f.save("sign", sign)
f.img("sign", 120, 196, 210, 40, tr=[("alpha", f"(sin({TSEC}*9)*sin({TSEC}*23) > .93) ? 120 : 255")])
f.xml('    <PartText x="120" y="203" width="210" height="28"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="17" color="#ffd8fbff" weight="BOLD"><Template>%s  %s  %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /><Parameter expression="[MONTH_S]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="120" /></PartText>\n')
sg = canvas(); sg.alpha_composite(sign, (120, 196)); sg.alpha_composite(text_img("SAT  07  NOV", "arialbd.ttf", 17, (216, 251, 255), canvas_size=(210, 28)), (120, 203)); f.export("Date neon sign", sg)
# steps = native ring around the sun, battery = fuel gauge
f.xml(arc(110, 158, 230, 230, 135, "135+270*min(1,[STEP_COUNT]/max(1,[STEP_GOAL]))", "#ff5ff0ff", 6, track="#33ffffff"))
bar = canvas(160, 14); ImageDraw.Draw(bar).rounded_rectangle([0, 0, 159, 13], radius=7, outline=(255, 120, 210, 255), width=2); f.save("fuel0", glow(bar, 2, 1)); fill = canvas(160, 14); ImageDraw.Draw(fill).rounded_rectangle([2, 2, 157, 11], radius=5, fill=(255, 120, 210, 255)); f.save("fuel1", glow(fill, 2, 1))
f.img("fuel0", 145, 392, 160, 14); f.img("fuel1", 145, 392, 160, 14, pivot=(0, .5), tr=[("scaleX", "max(.02,[BATTERY_PERCENT]/100)")])
f.text(100, 330, 250, 24, "%s steps  .  fuel %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 14, "#ffffd0f0", "BOLD")
N.icon("msg", f.dr + "/ic_msg.png", (90, 240, 255), 40); N.icon("bell", f.dr + "/ic_bell.png", (255, 120, 210), 40); f.img("ic_msg", 172, 410, 40, 40, launch="MESSAGE"); f.img("ic_bell", 238, 410, 40, 40, launch="CALENDAR")
# tap = TURBO: speed lines radiate from the horizon centre + a quick white-pink flash
tb = []
for i in range(14):
    t = (i + 1) / 14; L = canvas(); d = ImageDraw.Draw(L); e = 1 - (1 - t) ** 2
    for k in range(70):
        a = rg.uniform(0, 6.283); r0 = 30 + 190 * e * rg.uniform(.3, 1); r1 = r0 + 45 + 120 * e; al = int(255 * (1 - t) ** .8 * rg.uniform(.4, 1)); c = [(255, 255, 255), (90, 240, 255), (255, 90, 210)][k % 3]
        d.line([(225 + r0 * math.cos(a), HZ - 20 + r0 * math.sin(a) * .8), (225 + r1 * math.cos(a), HZ - 20 + r1 * math.sin(a) * .8)], fill=c + (al,), width=2)
    L = glow(L, 2, 1); fl = max(0, 1 - t * 3); L.alpha_composite(Image.new("RGBA", (S, S), (255, 200, 240, int(120 * fl)))); f.save(f"tb{i:02d}", L, lossy=True, q=80); tb.append(L)
f.tap("tb", 14, 16)
prev = fr[0].copy(); [prev.alpha_composite(l) for l in (tl, sg)]; print(f.finish(prev))
