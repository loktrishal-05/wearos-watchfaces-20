"""N-series: drawn (not photo) interactive faces. WFF v2. Personal project. Usage: python nfaces.py [aurora nova liquid orbit]"""
import os, sys, math, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import fx, wfpack as P
A = fx.A; ROOT = P.ROOT
def hsv(h, s=1, v=1):
    import colorsys; return np.array(colorsys.hsv_to_rgb(h % 1, s, v), "float32") * 255

def start(tag):
    wd = os.path.join(ROOT, "build/work", tag); shutil.rmtree(wd, ignore_errors=True); res = wd + "/res"; dr = res + "/drawable-nodpi"; os.makedirs(res + "/raw"); os.makedirs(dr); return wd, res, dr
def finish(wd, res, dr, nid, name, body, preview_img):
    preview_img.convert("RGB").resize((450, 450)).save(dr + "/preview.png")
    open(res + "/raw/watchface.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="utf-8"?>\n<WatchFace width="450" height="450">\n  <Metadata key="PREVIEW_TIME" value="10:08:32" />\n  <Scene backgroundColor="#ff000000">\n{body}  </Scene>\n</WatchFace>\n')
    return P.package(wd, f"com.nightglass.n{nid:02d}", f"N{nid:02d} {name}", os.path.join(ROOT, "build/apks", f"N{nid:02d}_{name.replace(' ', '')}.apk"), 2, 34)
def seq(pre, n, fps, tn=None): return f'<SequenceImages frameRate="{fps}" thumbnail="{tn or pre + "00"}">' + "".join(f'<Image resource="{pre}{i:02d}" />' for i in range(n)) + '</SequenceImages>'
def tap_anim(pre, n, fps, x, y, w, h): return f'    <PartAnimatedImage x="{x}" y="{y}" width="{w}" height="{h}" name="tap_{pre}"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" />{seq(pre, n, fps)}</PartAnimatedImage>\n'
def pimg(res_name, x, y, w, h, tr=(), launch=None, pivot=None, alpha=None, name=None):
    pv = f' pivotX="{pivot[0]}" pivotY="{pivot[1]}"' if pivot else ""; al = f' alpha="{alpha}"' if alpha is not None else ""
    t = "".join(f'<Transform target="{k}" value={A(v)} />' for k, v in tr); l = f'<Launch target="{launch}" />' if launch else ""
    return f'    <PartImage x="{x}" y="{y}" width="{w}" height="{h}"{pv}{al}><Image resource="{res_name}" />{t}{l}</PartImage>\n'
TSEC = "(([UTC_TIMESTAMP] % 3600000)/1000)"   # seconds in the current hour, rotations use (TSEC*deg_per_s)%360

# ---------- custom icons (the 'notification logo' buttons: tap launches the real app) ----------
def icon(kind, path, col, size=64):
    S = size * 4; im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = tuple(col) + (255,)
    if kind == "msg":
        d.rounded_rectangle([S * .12, S * .16, S * .88, S * .70], radius=S * .2, outline=c, width=int(S * .07)); d.polygon([(S * .30, S * .68), (S * .26, S * .88), (S * .50, S * .70)], fill=c)
        for i in range(3): d.ellipse([S * (.31 + i * .16), S * .39, S * (.39 + i * .16), S * .47], fill=c)
    elif kind == "phone":
        d.arc([S * .16, S * .16, S * .84, S * .84], 200, 340, fill=c, width=int(S * .09)); d.rounded_rectangle([S * .12, S * .52, S * .30, S * .80], radius=S * .06, fill=c); d.rounded_rectangle([S * .70, S * .52, S * .88, S * .80], radius=S * .06, fill=c)
    elif kind == "bell":
        d.pieslice([S * .2, S * .16, S * .8, S * .76], 180, 360, fill=c); d.rectangle([S * .2, S * .46, S * .8, S * .70], fill=c); d.rounded_rectangle([S * .14, S * .66, S * .86, S * .76], radius=S * .05, fill=c); d.ellipse([S * .42, S * .78, S * .58, S * .92], fill=c)
    g = Image.composite(Image.new("RGBA", im.size, tuple(col) + (255,)), Image.new("RGBA", im.size, (0, 0, 0, 0)), im.split()[3]).filter(ImageFilter.GaussianBlur(S * .05)); g.alpha_composite(g); g.alpha_composite(im)
    g.resize((size, size), Image.LANCZOS).save(path)

# ======================================================= N01 AURORA SMOKE
def aurora():
    wd, res, dr = start("aurora"); W, H = 900, 450; yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    layers = [(190, 34, 1, 0.0, 3, .85), (235, 28, 2, 1.3, 4, .8), (280, 24, 3, 2.1, 5, .75), (150, 40, 1, 3.2, 2, .55)]
    for j, (y0, amp, f, ph, k, st) in enumerate(layers):
        cy = y0 + amp * np.sin(2 * math.pi * xx / 450 * f + ph) + .45 * amp * np.sin(2 * math.pi * xx / 450 * (f + 1) + ph * 2)
        d = np.abs(yy - cy); core = np.exp(-(d / 5.5) ** 2); halo = np.exp(-(d / 42) ** 1.4) * .5
        hue = (xx / 450 * k / 3 + j * .23); col = np.stack([hsv(h, .75, 1) for h in (hue[0] % 1)], 0)[None].repeat(H, 0)
        a = np.clip((core + halo) * st, 0, 1); rgb = np.clip(col + core[..., None] * 90, 0, 255)
        Image.fromarray(np.dstack([rgb, a * 255]).astype("uint8"), "RGBA").save(f"{dr}/wave{j}.png", optimize=True)
    n = 12; frames = fx.smoke_frames(n, 320, [(0, 230, 255), (255, 60, 190), (255, 170, 50), (140, 90, 255)], seed=7)
    for i, f in enumerate(frames): f.save(f"{dr}/sm{i:02d}.png")
    for k, (nm, c) in enumerate((("msg", (120, 230, 255)), ("phone", (255, 120, 210)), ("bell", (255, 190, 90)))): icon(nm, f"{dr}/ic_{nm}.png", c, 60)
    dw, dh = fx.digit_set(dr, "t", "segoeuil.ttf", 78, (255, 255, 255), glow=3.5, glow_col=(150, 120, 255))
    body = "".join(pimg(f"wave{j}", -450, 0, 900, 450, tr=[("x", f"-450*fract({TSEC}/{p})"), ("y", f"{b}*sin({TSEC}*{s})")]) for j, (p, b, s) in enumerate(((19, 8, .35), (13, 10, .5), (9, 7, .7), (31, 12, .22))))
    body += tap_anim("sm", n, 14, 65, 65, 320, 320) + fx.time_parts("t", dw, dh, 225, 170, gap=0, amb=150)
    body += fx.text(75, 232, 300, 28, "%s  %s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]", "[MONTH_S]"], 19, "#ffd9f0ff", "BOLD")
    body += fx.text(75, 300, 300, 24, "%s steps", ["[STEP_COUNT]"], 15, "#ff9fe8ff") + fx.text(75, 322, 300, 24, "battery %s%%", ["[BATTERY_PERCENT]"], 15, "#ffffc4e8")
    body += pimg("ic_msg", 145, 350, 40, 40, launch="MESSAGE") + pimg("ic_bell", 205, 350, 40, 40, launch="CALENDAR") + pimg("ic_phone", 265, 350, 40, 40, launch="PHONE")
    return finish(wd, res, dr, 1, "Aurora Smoke", body, Image.open(f"{dr}/wave1.png").crop((225, 0, 675, 450)).convert("RGB"))

# ======================================================= N03 NOVA (assistant-style HUD)
def nova():
    wd, res, dr = start("nova"); S = 450; CY = (0, 220, 255)
    def ring(name, r, thick, segs, gap, col, ticks=0):
        sc = 3; im = Image.new("RGBA", (S * sc, S * sc), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = tuple(col) + (255,); bb = [(S / 2 - r) * sc, (S / 2 - r) * sc, (S / 2 + r) * sc, (S / 2 + r) * sc]
        for i in range(segs): a0 = i * 360 / segs; d.arc(bb, a0 - 90, a0 + 360 / segs - gap - 90, fill=c, width=int(thick * sc))
        for i in range(ticks):
            a = math.radians(i * 360 / ticks); L = 9 if i % 6 == 0 else 5; d.line([(S / 2 + (r - L) * math.cos(a)) * sc, (S / 2 + (r - L) * math.sin(a)) * sc, (S / 2 + r * math.cos(a)) * sc, (S / 2 + r * math.sin(a)) * sc], fill=c, width=int(1.6 * sc))
        g = im.filter(ImageFilter.GaussianBlur(4 * sc)); g.alpha_composite(g); g.alpha_composite(im); g.resize((S, S), Image.LANCZOS).save(f"{dr}/{name}.png")
    ring("ringA", 214, 5, 3, 24, CY); ring("ringB", 192, 2, 1, 0, (90, 150, 255), ticks=72); ring("ringC", 168, 3, 6, 30, (255, 90, 190)); ring("ringD", 144, 1.6, 24, 6, (170, 230, 255))
    yy, xx = np.mgrid[0:S, 0:S].astype("float32"); r = np.hypot(xx - 225, yy - 225)
    core = np.clip(1 - r / 130, 0, 1) ** 2.2; bgc = np.dstack([np.zeros_like(r) + 2, 8 + 30 * core, 20 + 70 * core]); Image.fromarray(bgc.astype("uint8")).save(dr + "/bg.png")
    bar = np.zeros((70, 8, 4), "float32"); t = np.linspace(-1, 1, 70)[:, None]; bar[..., :3] = np.array(CY) / 255; bar[..., 3] = np.clip(1 - np.abs(t) ** 1.5, .15, 1) * np.ones((1, 8)); Image.fromarray((bar * 255).astype("uint8"), "RGBA").save(dr + "/bar.png")
    f = ImageFont.truetype(fx.FONTS + "bahnschrift.ttf", 40)
    for k, txt in enumerate(("GOOD MORNING", "GOOD AFTERNOON", "GOOD EVENING", "GOOD NIGHT")):
        im = Image.new("RGBA", (360, 44), (0, 0, 0, 0)); ImageDraw.Draw(im).text((180, 22), txt, font=f, fill=(150, 235, 255, 255), anchor="mm"); im.resize((180, 22), Image.LANCZOS).save(f"{dr}/g{k}.png")
    ft = ImageFont.truetype(fx.FONTS + "bahnschrift.ttf", 44); im = Image.new("RGBA", (300, 50), (0, 0, 0, 0)); ImageDraw.Draw(im).text((150, 25), "LISTENING...", font=ft, fill=(255, 255, 255, 255), anchor="mm"); im.resize((150, 25), Image.LANCZOS).save(dr + "/listen.png")
    n = 12
    for i in range(n):
        t = (i + 1) / n; im = Image.new("RGBA", (450, 450), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for j in range(3):
            rr = 30 + 190 * max(0, t - j * .12); a = int(255 * (1 - t) ** .8 * (0 if t < j * .12 else 1)); d.ellipse([225 - rr, 225 - rr, 225 + rr, 225 + rr], outline=(0, 230, 255, a), width=4)
        g = im.filter(ImageFilter.GaussianBlur(5)); g.alpha_composite(im)
        lt = Image.open(dr + "/listen.png").copy(); lt.putalpha(lt.split()[3].point(lambda v: int(v * min(1, t * 3) * min(1, (1 - t) * 4)))); g.alpha_composite(lt, (150, 238)); g.save(f"{dr}/ls{i:02d}.png")
    for nm, c in (("msg", (0, 220, 255)), ("bell", (255, 90, 190))): icon(nm, f"{dr}/ic_{nm}.png", c, 50)
    dw, dh = fx.digit_set(dr, "t", "bahnschrift.ttf", 74, (225, 250, 255), glow=3, glow_col=(0, 200, 255))
    body = pimg("bg", 0, 0, 450, 450)
    for nm, sp, sg in (("ringA", 14, 1), ("ringB", 5, -1), ("ringC", 22, -1), ("ringD", 9, 1)): body += pimg(nm, 0, 0, 450, 450, tr=[("angle", f"(({TSEC}*{sp})%360)*{sg}")], pivot=(.5, .5))
    for k, (lo, hi) in enumerate(((5, 12), (12, 17), (17, 21), (21, 29))):  # greeting by hour of day (hi exclusive; 21-29 wraps via +24)
        cond = f"(([HOUR_0_23] >= {lo % 24} && [HOUR_0_23] < {hi % 24}) || ({hi} > 24 && ([HOUR_0_23] >= {lo} || [HOUR_0_23] < {hi - 24}))) ? 255 : 0" if hi > 24 else f"([HOUR_0_23] >= {lo} && [HOUR_0_23] < {hi}) ? 255 : 0"
        body += pimg(f"g{k}", 135, 100, 180, 22, tr=[("alpha", cond)], alpha=0)
    body += fx.time_parts("t", dw, dh, 225, 190, gap=-6, amb=150)
    for i in range(21): body += pimg("bar", 120 + i * 10, 250, 8, 52, tr=[("scaleY", f"0.12 + 0.88*abs(sin({TSEC}*{1.3 + (i % 5) * .45:.2f} + {i * .7:.2f}))*(0.55 + 0.45*sin({TSEC}*0.9 + {i * .31:.2f}))")], pivot=(.5, .5))
    body += fx.text(80, 306, 290, 24, "%s  %s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]", "[MONTH_S]"], 17, "#ffbfeaff", "BOLD") + fx.text(95, 333, 130, 22, "STEPS %s", ["[STEP_COUNT]"], 13, "#ff6fd8ff") + fx.text(225, 333, 130, 22, "PWR %s%%", ["[BATTERY_PERCENT]"], 13, "#ffff7fd0")
    body += pimg("ic_msg", 170, 360, 40, 40, launch="MESSAGE") + pimg("ic_bell", 240, 360, 40, 40, launch="CALENDAR")
    body += tap_anim("ls", n, 14, 0, 0, 450, 450) + f'    <PartImage x="150" y="305" width="150" height="25" alpha="0"><Image resource="listen" /></PartImage>\n'
    return finish(wd, res, dr, 3, "Nova HUD", body, Image.open(dr + "/bg.png"))

# ======================================================= N05 LIQUID HOUR (the minute is the water level)
def liquid():
    wd, res, dr = start("liquid"); W, H = 900, 520; yy, xx = np.mgrid[0:H, 0:W].astype("float32")
    for nm, c1, c2, amp, f, ph in (("A", (0, 200, 255), (20, 70, 200), 11, 2, 0.0), ("B", (110, 240, 255), (40, 120, 230), 8, 3, 1.4), ("C", (255, 110, 190), (120, 40, 200), 11, 2, 0.0), ("D", (255, 190, 120), (230, 60, 130), 8, 3, 1.4)):
        top = 24 + amp * np.sin(2 * math.pi * xx / 450 * f + ph); inside = np.clip((yy - top) / 2.0, 0, 1); depth = np.clip((yy - top) / 420, 0, 1)[..., None]
        col = np.array(c1) * (1 - depth) + np.array(c2) * depth; edge = np.exp(-((yy - top) / 3.0) ** 2)[..., None] * 140
        a = inside * (0.62 if nm in "AC" else .45); Image.fromarray(np.dstack([np.clip(col + edge, 0, 255), a * 255]).astype("uint8"), "RGBA").save(f"{dr}/liq{nm}.png", optimize=True)
    yy2, xx2 = np.mgrid[0:450, 0:450].astype("float32"); r = np.hypot(xx2 - 225, yy2 - 225); Image.fromarray(np.dstack([4 + 8 * (1 - r / 320).clip(0, 1) * 3, 6 + 10 * (1 - r / 320).clip(0, 1) * 3, 16 + 22 * (1 - r / 320).clip(0, 1) * 3]).astype("uint8")).save(dr + "/bg.png")
    n = 12; rng = np.random.default_rng(5); bubs = [(rng.uniform(40, 410), rng.uniform(10, 34), rng.uniform(.5, 1.4)) for _ in range(22)]
    for i in range(n):
        t = (i + 1) / n; im = Image.new("RGBA", (450, 450), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for (bx, br, sp) in bubs:
            by = 450 - 450 * min(1, t * sp * 1.1) ; a = int(220 * (1 - t) ** .7); d.ellipse([bx - br / 2, by - br / 2, bx + br / 2, by + br / 2], outline=(220, 250, 255, a), width=2); d.ellipse([bx - br * .25, by - br * .3, bx - br * .05, by - br * .1], fill=(255, 255, 255, a))
        im.save(f"{dr}/bu{i:02d}.png")
    dw, dh = fx.digit_set(dr, "t", "ariblk.ttf", 76, (255, 255, 255), glow=2.5, glow_col=(0, 40, 90))
    lvl = "(450 - 450*(([MINUTE]*60 + [SECOND])/3600))"; night = "(([HOUR_0_23] >= 6 && [HOUR_0_23] < 18) ? 0 : 255)"; day = "(([HOUR_0_23] >= 6 && [HOUR_0_23] < 18) ? 255 : 0)"
    body = pimg("bg", 0, 0, 450, 450)
    for nm, p, s, al in (("A", 17, .6, day), ("C", 17, .6, night), ("B", 11, .9, day), ("D", 11, .9, night)):
        sgn = 1 if nm in "AC" else -1
        body += pimg(f"liq{nm}", -450, 0, 900, 520, tr=[("x", f"-450*fract({TSEC}/{p})" if sgn > 0 else f"-450*(1-fract({TSEC}/{p}))"), ("y", f"{lvl} - 24 + 4*sin({TSEC}*{s})"), ("alpha", al)], alpha=0)
    body += tap_anim("bu", n, 14, 0, 0, 450, 450) + fx.time_parts("t", dw, dh, 225, 160, gap=-4, amb=150)
    body += fx.text(75, 238, 300, 26, "%s  %s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]", "[MONTH_S]"], 19, "#ffffffff", "BOLD") + fx.text(75, 266, 300, 24, "level %s%% of the hour", ["floor(([MINUTE]*60 + [SECOND])/36)"], 14, "#ffd8f4ff")
    body += fx.text(75, 388, 300, 24, "%s steps  /  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 15, "#ffffffff")
    return finish(wd, res, dr, 5, "Liquid Hour", body, Image.open(dr + "/bg.png"))

# ======================================================= N04 ORBIT (planets are the hands)
def orbit():
    wd, res, dr = start("orbit"); S = 450; rng = np.random.default_rng(3); sc = 3
    bg = Image.new("RGB", (S, S), (3, 4, 14)); d = ImageDraw.Draw(bg)
    for _ in range(150): x, y = rng.uniform(0, S, 2); v = int(rng.uniform(70, 230)); d.point((x, y), fill=(v, v, min(255, v + 25)))
    bg.save(dr + "/bg.png")
    rings = Image.new("RGBA", (S * sc, S * sc), (0, 0, 0, 0)); d = ImageDraw.Draw(rings)
    for r, a in ((104, 90), (132, 90), (158, 90), (214, 70)): d.ellipse([(225 - r) * sc, (225 - r) * sc, (225 + r) * sc, (225 + r) * sc], outline=(160, 190, 255, a), width=2 * sc)
    rings.resize((S, S), Image.LANCZOS).save(dr + "/rings.png")
    def planet(name, r, pr, col, ringed=False, dot_glow=14):
        im = Image.new("RGBA", (S * sc, S * sc), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = 225 * sc, (225 - r) * sc
        g = Image.new("RGBA", im.size, (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([cx - (pr + dot_glow) * sc, cy - (pr + dot_glow) * sc, cx + (pr + dot_glow) * sc, cy + (pr + dot_glow) * sc], fill=tuple(col) + (150,)); g = g.filter(ImageFilter.GaussianBlur(dot_glow * sc * .7)); im.alpha_composite(g)
        if ringed: d.ellipse([cx - pr * 1.9 * sc, cy - pr * .5 * sc, cx + pr * 1.9 * sc, cy + pr * .5 * sc], outline=(255, 230, 190, 230), width=int(2.4 * sc))
        for k in range(int(pr * sc), 0, -2):  # shaded sphere
            t = k / (pr * sc); sh = .45 + .55 * (1 - t); d.ellipse([cx - k + (1 - t) * pr * sc * .35, cy - k + (1 - t) * pr * sc * .35, cx + k + (1 - t) * pr * sc * .35, cy + k + (1 - t) * pr * sc * .35], fill=tuple(int(c * sh) for c in col) + (255,))
        im.resize((S, S), Image.LANCZOS).save(f"{dr}/{name}.png")
    planet("pHour", 104, 17, (255, 170, 80), True); planet("pMin", 132, 11, (90, 200, 255)); planet("pSec", 158, 5, (255, 255, 255), dot_glow=7)
    n = 12
    for i, f in enumerate(fx.smoke_frames(n, 450, [(255, 220, 120), (120, 200, 255), (255, 140, 220)], seed=11)): f.save(f"{dr}/sp{i:02d}.png")
    dw, dh = fx.digit_set(dr, "t", "bahnschrift.ttf", 60, (240, 245, 255), glow=2, glow_col=(120, 160, 255))
    ang = lambda e: [("angle", e)]
    body = pimg("bg", 0, 0, 450, 450) + pimg("rings", 0, 0, 450, 450)
    body += pimg("pHour", 0, 0, 450, 450, tr=ang("([HOUR_0_23]%12 + [MINUTE]/60)*30"), pivot=(.5, .5)) + pimg("pMin", 0, 0, 450, 450, tr=ang("([MINUTE] + [SECOND]/60)*6"), pivot=(.5, .5))
    body += pimg("pSec", 0, 0, 450, 450, tr=ang("([SECOND] + [SECOND_MILLISECOND]/1000)*6"), pivot=(.5, .5))
    body += tap_anim("sp", n, 14, 0, 0, 450, 450) + fx.time_parts("t", dw, dh, 225, 205, gap=0, amb=170)
    body += fx.text(100, 245, 250, 24, "%s  %s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]", "[MONTH_S]"], 16, "#ffc8d8ff", "BOLD") + fx.text(100, 270, 250, 22, "moon day %s", ["floor([MOON_PHASE_POSITION])"], 13, "#ffffd89a") + fx.text(100, 292, 250, 22, "%s steps", ["[STEP_COUNT]"], 13, "#ff9fe0ff")
    return finish(wd, res, dr, 4, "Orbit", body, Image.open(dr + "/bg.png"))

if __name__ == "__main__":
    for k in (sys.argv[1:] or ["aurora", "nova", "liquid", "orbit"]): print(k, globals()[k](), flush=True)
