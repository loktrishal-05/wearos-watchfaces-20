"""R01 Rain Window v2 - code-drawn night street seen through a wet window. Time = frosted-glass outline numerals, hours above minutes (staggered);
date written sideways like a finger on the glass; steps = a row of 10 rain drops that fill. No tap effect (removed on request). Background = the earlier AI-made rain-window photo (restored on request; personal use only)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
rg = np.random.default_rng(101)

def scene():
    # user asked to bring back the earlier rainy-window background (AI-made photo, personal watch only)
    bg = Image.open(os.path.join(ROOT, "assets", "scenes_ai", "R01_old_bg_scene.png")).convert("RGBA").resize((S, S), Image.LANCZOS)
    bg.alpha_composite(Image.new("RGBA", (S, S), (0, 0, 8, 70))); return bg

def scene_code():
    bg = grad(S, S, [(0, (6, 9, 22)), (.55, (14, 26, 46)), (1, (10, 28, 40))])
    lights = canvas(); d = ImageDraw.Draw(lights)
    cols = [(255, 176, 74), (255, 90, 150), (70, 210, 225), (255, 236, 190), (255, 140, 60), (120, 150, 255)]
    for _ in range(95):
        x, y = rg.uniform(10, 440), rg.uniform(70, 300) if rg.random() < .8 else rg.uniform(20, 440); r = rg.uniform(6, 30) * (1.0 if y > 120 else .7); c = cols[rg.integers(len(cols))]; a = int(rg.uniform(35, 120))
        d.ellipse([x - r, y - r, x + r, y + r], fill=c + (a,)); d.ellipse([x - r, y - r, x + r, y + r], outline=tuple(min(255, v + 40) for v in c) + (min(255, a + 60),), width=2)
    lights = blur(lights, 2.2); bg.alpha_composite(lights)
    refl = canvas(); d = ImageDraw.Draw(refl)   # wet road: smeared vertical reflections of the lights
    for _ in range(70):
        x = rg.uniform(20, 430); y0 = rg.uniform(300, 360); h = rg.uniform(40, 130); w = rg.uniform(3, 11); c = cols[rg.integers(len(cols))]
        d.rounded_rectangle([x - w, y0, x + w, y0 + h], radius=w, fill=c + (int(rg.uniform(40, 110)),))
    refl = refl.filter(ImageFilter.GaussianBlur(5)); m = grad(S, S, [(0, (0, 0, 0, 0)), (.62, (0, 0, 0, 0)), (.72, (255, 255, 255, 255)), (1, (255, 255, 255, 70))]); refl.putalpha(Image.fromarray((np.asarray(refl.split()[3], "float32") * np.asarray(m.split()[3], "float32") / 255).astype("uint8"))); bg.alpha_composite(refl)
    n = noise(S, S, 60, 3); fog = np.clip((n - .45) * 2.4, 0, 1) * .30; fogim = Image.fromarray(np.dstack([np.full((S, S), 170), np.full((S, S), 195), np.full((S, S), 225), (fog * 255)]).astype("uint8"), "RGBA"); bg.alpha_composite(blur(fogim, 6))
    return bg

def lens(bg, x, y, r):
    """a refractive drop: shows the scene upside-down and magnified inside a small circle, with highlight + shadow rim"""
    k = 4; box = (int(x - r * 1.6), int(y - r * 1.6), int(x + r * 1.6), int(y + r * 1.6)); crop = bg.crop(box).rotate(180).resize((int(2 * r * k), int(2 * r * k)), Image.LANCZOS)
    m = Image.new("L", crop.size, 0); ImageDraw.Draw(m).ellipse([2, 2, crop.width - 3, crop.height - 3], fill=255); out = canvas(crop.width, crop.height); out.paste(crop, (0, 0), m)
    d = ImageDraw.Draw(out); W = crop.width; d.arc([2, 2, W - 3, W - 3], 200, 330, fill=(0, 0, 10, 160), width=int(k * 1.6)); d.arc([k * 2, k * 2, W - k * 2, W - k * 2], 20, 150, fill=(255, 255, 255, 190), width=int(k * 1.2))
    d.ellipse([W * .24, W * .2, W * .42, W * .32], fill=(255, 255, 255, 215)); return out.resize((int(2 * r), int(2 * r)), Image.LANCZOS)

def drops_layer(bg, n, seed, rmin=3, rmax=11):
    r_ = np.random.default_rng(seed); L = canvas()
    for _ in range(n):
        r = r_.uniform(rmin, rmax); x, y = r_.uniform(15, 435), r_.uniform(15, 435)
        if math.hypot(x - 225, y - 225) > 205: continue
        sp = lens(bg, x, y, r); L.alpha_composite(sp, (int(x - r), int(y - r)))
    return L

def numerals():
    cw, ch = 112, 170; f = font("segoeuil.ttf", 176)
    def render(chr_):
        if chr_ == ":": return canvas(cw, ch)
        m = Image.new("L", (cw * 3, ch * 3), 0); d = ImageDraw.Draw(m); big = font("segoeuil.ttf", 176 * 3); d.text((cw * 1.5, ch * 1.5), chr_, font=big, fill=255, anchor="mm")
        solid = m; thick = m.filter(ImageFilter.MaxFilter(13)); ring = Image.fromarray(np.clip(np.asarray(thick, "int16") - np.asarray(m.filter(ImageFilter.MinFilter(3)), "int16"), 0, 255).astype("uint8"))
        im = Image.new("RGBA", (cw * 3, ch * 3), (0, 0, 0, 0)); fillc = Image.new("RGBA", im.size, (215, 235, 255, 95)); im.paste(fillc, (0, 0), solid)
        edge = Image.new("RGBA", im.size, (235, 246, 255, 255)); im.paste(edge, (0, 0), ring.point(lambda v: min(255, v * 3)))
        sh = Image.new("RGBA", im.size, (0, 0, 20, 120)); shm = blur(Image.merge("RGBA", (solid, solid, solid, solid)), 10).split()[3].point(lambda v: v // 2); back = canvas(*im.size); back.paste(sh, (6, 14), shm); back.alpha_composite(im)
        return back.resize((cw, ch), Image.LANCZOS)
    return cell_sets(f_.dr, "t", render, cw, ch)

f_ = Face(1, "RainWindow"); bg = scene(); f_.save("bg", bg.convert("RGB"), lossy=True, q=90); f_.img("bg"); f_.export("Background rainy window photo", bg)
st = drops_layer(bg, 34, 5); f_.save("drops", st); f_.img("drops"); f_.export("Static refracting drops", st)
# sliding drops: 3 drops run down, leaving a thin clear trail (loop of 24 frames)
runs = [(92, 40, 8.5, 0), (318, 20, 7.0, 9), (268, 90, 5.5, 15)]; fr = []
for i in range(24):
    L = canvas(); d = ImageDraw.Draw(L)
    for (x, y0, r, ph) in runs:
        t = ((i + ph) % 24) / 24; y = y0 + t * 300
        d.line([(x, y - 70 * t), (x, y)], fill=(210, 232, 255, 45), width=2); sp = lens(bg, x, y, r); L.alpha_composite(sp, (int(x - r), int(y - r)))
    f_.save(f"sl{i:02d}", L, lossy=True, q=85); fr.append(L)
f_.loop("sl", 24, 8); f_.export("Sliding drops (frame 12)", fr[12])
w, h = numerals(); pos = [(100, 48), (196, 48), (166, 180), (262, 180)]
f_.xml(time_at("t", w, h, pos, amb=150)); tl = sim_time(f_.dr, "t", w, h, pos, None); f_.export("Time - frosted numerals", tl)
# date written on the glass, sideways on the right
f_.xml('    <PartText x="264" y="213" width="220" height="30" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="-90" /><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="17" color="#ccdcf0ff" weight="NORMAL"><Template>%s . %s . %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /><Parameter expression="[MONTH_S]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="110" /></PartText>\n')
dt = text_img("SAT . 07 . NOV", "segoeuil.ttf", 17, (220, 236, 255), canvas_size=(220, 30)).rotate(90, expand=True); L = canvas(); L.alpha_composite(dt, (359, 228 - dt.height // 2)); f_.export("Date (sideways, written on glass)", L)
# steps = a row of 10 rain drops that fill up
def drop(filled):
    k = 4; im = Image.new("RGBA", (24 * k, 30 * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); pts = [(12 * k, 2 * k), (21 * k, 17 * k), (12 * k, 28 * k), (3 * k, 17 * k)]
    d.polygon(pts, fill=(120, 205, 255, 235) if filled else (150, 190, 230, 40)); d.ellipse([3 * k, 11 * k, 21 * k, 28 * k], fill=(120, 205, 255, 235) if filled else (150, 190, 230, 40))
    d.arc([3 * k, 11 * k, 21 * k, 28 * k], 0, 360, fill=(220, 240, 255, 255), width=k // 2 + 1)
    if filled: d.ellipse([7 * k, 15 * k, 11 * k, 21 * k], fill=(255, 255, 255, 220))
    return glow(im.resize((24, 30), Image.LANCZOS), 1.5) if filled else im.resize((24, 30), Image.LANCZOS)
f_.save("dr0", drop(False)); f_.save("dr1", drop(True)); G = L2 = canvas()
for i in range(10):
    x = 125 + i * 20; y = 342; f_.img("dr0", x, y, 20, 25); f_.img("dr1", x, y, 20, 25, alpha=0, tr=[("alpha", f"([STEP_COUNT] >= max(1,[STEP_GOAL])*{i + .5}/10) ? 255 : 0")])
    G.alpha_composite(drop(i < 6).resize((20, 25), Image.LANCZOS), (x, y))
f_.export("Steps gauge (10 drops, 6 filled)", G)
f_.text(125, 373, 200, 20, "%s steps  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 13, "#ffbcd6f2")
prev = bg.copy(); [prev.alpha_composite(l) for l in (st, fr[12], tl, L, G)]
print(f_.finish(prev))
