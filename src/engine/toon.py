"""Tiny cartoon drawing kit (PIL, supersampled) + the original kitten 'Mochi'. Personal project, original character."""
import math, os
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

SS = 3
def rgb(h, a=255): h = h.lstrip("#"); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

class Cv:
    def __init__(s, n=300):
        s.n = n; s.im = Image.new("RGBA", (n * SS, n * SS), (0, 0, 0, 0))
    def lay(s): return Image.new("RGBA", s.im.size, (0, 0, 0, 0))
    def put(s, layer): s.im.alpha_composite(layer)
    def _mask_ell(s, cx, cy, rx, ry, ang=0):
        m = Image.new("L", s.im.size, 0); d = ImageDraw.Draw(m)
        d.ellipse([(cx - rx) * SS, (cy - ry) * SS, (cx + rx) * SS, (cy + ry) * SS], fill=255)
        return m.rotate(-ang, center=(cx * SS, cy * SS), resample=Image.BICUBIC) if ang else m
    def _mask_poly(s, pts, rnd=3):
        m = Image.new("L", s.im.size, 0); ImageDraw.Draw(m).polygon([(x * SS, y * SS) for x, y in pts], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(rnd * SS)); return m.point(lambda v: 255 if v > 118 else 0).filter(ImageFilter.GaussianBlur(.7))
    def fill(s, mask, color, ow=0, ocol=None):
        if ow and ocol:
            big = mask.filter(ImageFilter.MaxFilter(2 * int(ow * SS) + 1)).filter(ImageFilter.GaussianBlur(.8))
            l = s.lay(); l.paste(Image.new("RGBA", s.im.size, ocol), (0, 0), big); s.put(l)
        l = s.lay(); l.paste(Image.new("RGBA", s.im.size, color), (0, 0), mask); s.put(l); return mask
    def ell(s, cx, cy, rx, ry, color, ow=0, ocol=None, ang=0): return s.fill(s._mask_ell(cx, cy, rx, ry, ang), color, ow, ocol)
    def poly(s, pts, color, ow=0, ocol=None, rnd=3): return s.fill(s._mask_poly(pts, rnd), color, ow, ocol)
    def glow(s, mask, color, dx, dy, blur, strength=1.0):
        """soft light/shade blob clipped to a shape"""
        blob = ImageChops.offset(mask, int(dx * SS), int(dy * SS)).filter(ImageFilter.GaussianBlur(blur * SS))
        inv = ImageChops.invert(blob); inside = ImageChops.multiply(mask, inv if strength < 0 else blob)
        a = inside.point(lambda v: int(v * abs(strength))); l = s.lay(); l.paste(Image.new("RGBA", s.im.size, color), (0, 0), a); s.put(l)
    def shade_edge(s, mask, color, dx, dy, blur, alpha):
        """darken the part of the shape that is NOT covered by the shape shifted by (dx,dy): rim shading"""
        sh = ImageChops.offset(mask, int(dx * SS), int(dy * SS)).filter(ImageFilter.GaussianBlur(blur * SS))
        rim = ImageChops.multiply(mask, ImageChops.invert(sh)); a = rim.point(lambda v: int(v * alpha)); l = s.lay(); l.paste(Image.new("RGBA", s.im.size, color), (0, 0), a); s.put(l)
    def stroke(s, pts, color, w, cap=True):
        l = s.lay(); d = ImageDraw.Draw(l); P = [(x * SS, y * SS) for x, y in pts]; d.line(P, fill=color, width=max(1, int(w * SS)), joint="curve")
        if cap:
            r = w * SS / 2
            for x, y in (P[0], P[-1]): d.ellipse([x - r, y - r, x + r, y + r], fill=color)
        s.put(l)
    def out(s): return s.im.resize((s.n, s.n), Image.LANCZOS)

def arc_pts(cx, cy, rx, ry, a0, a1, n=24): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
def rot(p, c, deg): a = math.radians(deg); x, y = p[0] - c[0], p[1] - c[1]; return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a))
def bez(p0, p1, p2, n=20): return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]

def heart(c, cx, cy, s, col, ocol=None):
    pts = [(cx + s * 16 * math.sin(t) ** 3 / 16, cy - s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 16) for t in [i * 2 * math.pi / 60 for i in range(60)]]
    c.poly(pts, col, 1.2 if ocol else 0, ocol, rnd=1.2)
def sparkle(c, cx, cy, s, col):
    pts = []
    for i in range(8):
        a = math.radians(i * 45 - 90); r = s if i % 2 == 0 else s * .28; pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    c.poly(pts, col, rnd=.6)

# ------------------------------------------------------------------ Mochi, an original kitten
FUR = rgb("#f7b56d"); FUR_D = rgb("#e58f48"); FUR_L = rgb("#ffd9a3"); WHITE = rgb("#fff6ea"); LINE = rgb("#7b4526"); PINK = rgb("#f6a3b3"); NOSE = rgb("#ef7f99"); EYE = rgb("#2a1a1c")
def font(sz, bold=True):
    for f in (os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts_compat", n) for n in ("segoeuib.ttf", "arialbd.ttf")):
        try: return ImageFont.truetype(f, sz * SS)
        except Exception: pass
    return ImageFont.load_default()

def kitten(p=None, **kw):
    q = dict(ox=0, oy=0, sx=1.0, sy=1.0, tilt=0.0, hx=0.0, hy=0.0, eyes="open", blink=0.0, look=(0, 0), mouth="smile", ear_l=0.0, ear_r=0.0, tail=0.0,
             paw_l=0.0, paw_r=0.0, blush=.55, hearts=(), sparkles=(), bubble=None, shadow=True, zzz=0, lift=0.0, sweat=False, bg=None)
    q.update(p or {}); q.update(kw); c = Cv(300)
    cx0 = 150 + q["ox"]; gy = 286; oy = q["oy"] - q["lift"]
    if q["shadow"]:
        c.glow(c._mask_ell(150, gy + 2, 70 * (1 - q["lift"] / 140), 9 * (1 - q["lift"] / 200), 0), (60, 30, 20, 255), 0, 0, 5, 0)  # (kept simple, see below)
        l = c.lay(); m = c._mask_ell(150, gy + 3, 66 * (1 - q["lift"] / 160), 8, 0).filter(ImageFilter.GaussianBlur(4 * SS)); l.paste(Image.new("RGBA", c.im.size, (30, 15, 10, 70)), (0, 0), m); c.put(l)
    # tail (behind body)
    base = (cx0 + 44 * q["sx"], gy - 38 + oy); ang = q["tail"]
    tp = [rot(p_, base, ang) for p_ in bez(base, (base[0] + 62, base[1] - 6), (base[0] + 52, base[1] - 78), 24)]
    c.stroke(tp, LINE, 19); c.stroke(tp, FUR, 15); c.stroke(tp[-8:], FUR_D, 15, cap=True)
    bx, by, brx, bry = cx0, gy - 56 + oy + (1 - q["sy"]) * 50, 56 * q["sx"], 50 * q["sy"]
    # body
    m_body = c.ell(bx, by, brx, bry, FUR, 2.2, LINE)
    c.shade_edge(m_body, FUR_D, 0, -9, 10, 80)
    belly = c.ell(bx, by + 8 * q["sy"], 33 * q["sx"], 36 * q["sy"], WHITE)
    c.glow(m_body, (255, 255, 255, 255), -12, -14, 12, .35)
    for k in (-1, 1): c.stroke([(bx + k * 40 * q["sx"], by - 16 * q["sy"]), (bx + k * 31 * q["sx"], by - 12 * q["sy"])], FUR_D, 3.2)
    # feet
    for k in (-1, 1): c.ell(bx + k * 26 * q["sx"], gy - 3 + oy, 20 * q["sx"], 11, WHITE, 2.0, LINE)
    # front paws
    for k, pw in ((-1, q["paw_l"]), (1, q["paw_r"])):
        px, py = bx + k * 22 * q["sx"], by + 26 * q["sy"] - pw * 0.0
        if pw > 0:  # raised paw for waving
            a = k * (35 + 20 * math.sin(pw * 6.28))
            ax, ay = bx + k * 40 * q["sx"], by - 4
            end = rot((ax + k * 6, ay - 52), (ax, ay), a * 0.5)
            c.stroke([(ax, ay), end], LINE, 21); c.stroke([(ax, ay), end], FUR, 17); c.ell(end[0], end[1], 12, 12, WHITE, 2.0, LINE)
        else:
            c.ell(px, py, 14, 15, WHITE, 2.0, LINE)
    # head
    hx, hy = cx0 + q["hx"], gy - 136 + oy + q["hy"] + (1 - q["sy"]) * 50; T = q["tilt"]; H = (hx, hy)
    def hp(x, y): return rot((hx + x, hy + y), H, T)
    # ears
    for k, ea in ((-1, q["ear_l"]), (1, q["ear_r"])):
        outer = [hp(k * 74, -30), hp(k * 62, -80 - ea * .1), hp(k * 24, -56)]
        outer = [rot(pt, hp(k * 52, -48), k * ea) for pt in outer]
        m = c.poly(outer, FUR, 2.2, LINE, rnd=5)
        inner = [rot(pt, hp(k * 52, -48), k * ea) for pt in [hp(k * 64, -38), hp(k * 58, -68), hp(k * 36, -52)]]
        c.poly(inner, PINK, rnd=3)
    mh = c.ell(*hp(0, 0), 80, 66, FUR, 2.4, LINE, ang=T)
    c.shade_edge(mh, FUR_D, 0, -8, 9, 60); c.glow(mh, (255, 255, 255, 255), -16, -18, 14, .30)
    # forehead stripes
    for dx, ln in ((-14, 17), (0, 22), (14, 17)):
        a, b = hp(dx, -58), hp(dx * .8, -58 + ln); c.stroke([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b], FUR_D, 4.2)
    for k in (-1, 1):
        for j in range(2): c.stroke([hp(k * 74, -6 + j * 9), hp(k * 62, -4 + j * 9)], FUR_D, 3.2)
    # muzzle
    c.ell(*hp(0, 26), 31, 22, WHITE); c.ell(*hp(-15, 28), 17, 15, WHITE); c.ell(*hp(15, 28), 17, 15, WHITE)
    # blush
    for k in (-1, 1):
        l = c.lay(); m = c._mask_ell(*hp(k * 52, 22), 15, 9, T).filter(ImageFilter.GaussianBlur(3 * SS)); l.paste(Image.new("RGBA", c.im.size, (255, 120, 140, int(210 * q["blush"]))), (0, 0), m); c.put(l)
    # eyes
    for k in (-1, 1):
        ex, ey = hp(k * 34 + q["look"][0], 6 + q["look"][1])
        st = q["eyes"]; bl = q["blink"]
        if st in ("happy", "closed", "sleepy") or bl > .85:
            if st == "sleepy": pts = [hp(k * 34 - 14, 6), hp(k * 34, 10), hp(k * 34 + 14, 6)]
            elif st == "closed" or bl > .85: pts = [hp(k * 34 - 14, 6), hp(k * 34, 11), hp(k * 34 + 14, 6)]
            else: pts = [hp(k * 34 + dx, 6 - 13 * math.sin(math.pi * (dx + 14) / 28)) for dx in range(-14, 15, 2)]
            c.stroke(pts, EYE, 4.4)
        else:
            op = max(.12, 1 - bl); rx = 17 if st != "wide" else 19; ry = (21 if st != "wide" else 25) * op
            m = c.ell(ex, ey, rx, ry, EYE, 0)
            iris = c._mask_ell(ex, ey + ry * .32, rx * .78, ry * .62, T); iris = ImageChops.multiply(iris, m)
            l = c.lay(); l.paste(Image.new("RGBA", c.im.size, rgb("#c9731f", 200)), (0, 0), iris.filter(ImageFilter.GaussianBlur(2 * SS))); c.put(l)
            c.ell(ex - 5.5, ey - ry * .38, 6.2, 6.8 * op + .5, (255, 255, 255, 255)); c.ell(ex + 5, ey + ry * .38, 3, 3 * op + .3, (255, 255, 255, 235))
            if st == "sparkle": sparkle(c, ex + 6, ey - 6, 6, (255, 255, 255, 255))
    # nose + mouth
    nx, ny = hp(0, 22)
    c.poly([(nx - 6.5, ny - 3), (nx + 6.5, ny - 3), (nx, ny + 5)], NOSE, 1.2, rgb("#b8566e"), rnd=2)
    mo = q["mouth"]
    if mo == "smile":
        c.stroke(arc_pts(*hp(-7, 31), 7, 6, 10, 170), LINE, 2.6); c.stroke(arc_pts(*hp(7, 31), 7, 6, 10, 170), LINE, 2.6); c.stroke([hp(0, 27), hp(0, 31)], LINE, 2.4)
    elif mo in ("open", "yawn", "o"):
        rx, ry = {"open": (11, 11), "yawn": (15, 19), "o": (7, 8)}[mo]; mx, my = hp(0, 38)
        mm = c.ell(mx, my, rx, ry, rgb("#8a2b3a"), 2.0, LINE, ang=T)
        t = c._mask_ell(mx, my + ry * .5, rx * .75, ry * .55, T); t = ImageChops.multiply(t, mm); l = c.lay(); l.paste(Image.new("RGBA", c.im.size, rgb("#ff8fa3")), (0, 0), t); c.put(l)
        c.stroke([hp(0, 27), hp(0, 31)], LINE, 2.4)
    elif mo == "cat":  # :3
        c.stroke(arc_pts(*hp(-8, 32), 8, 7, 0, 170), LINE, 2.6); c.stroke(arc_pts(*hp(8, 32), 8, 7, 10, 180), LINE, 2.6); c.stroke([hp(0, 27), hp(0, 32)], LINE, 2.4)
    # whiskers
    for k in (-1, 1):
        for dy, da in ((-2, -10), (6, 4), (14, 16)):
            a = hp(k * 50, 26 + dy * .6); b = hp(k * 92, 26 + dy * 1.0 + da); c.stroke([a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 3), b], (255, 250, 240, 235), 1.7)
    if q["sweat"]: c.ell(*hp(70, -34), 5, 8, rgb("#9bd8ff", 230), 1.2, rgb("#4a90c0"))
    for (x, y, s, a) in q["hearts"]: heart(c, x, y, s, (255, 92, 130, a), (200, 40, 80, a))
    for (x, y, s) in q["sparkles"]: sparkle(c, x, y, s, rgb("#fff2a8"))
    if q["zzz"]:
        for i in range(q["zzz"]): c.im.alpha_composite(_text("z", 20 + 8 * i, (150 + 22 * i), 70 - 24 * i, rgb("#9fb6ff")))
    if q["bubble"]: _bubble(c, *q["bubble"])
    return c.out()

def _text(t, size, x, y, col):
    l = Image.new("RGBA", (300 * SS, 300 * SS), (0, 0, 0, 0)); ImageDraw.Draw(l).text((x * SS, y * SS), t, font=font(size), fill=col, anchor="mm"); return l
def _bubble(c, text, x, y, w=84, h=44, tail="left", col=(255, 255, 255, 255), tcol=rgb("#7b4526")):
    d = ImageDraw.Draw(c.im)
    l = c.lay(); dl = ImageDraw.Draw(l)
    dl.rounded_rectangle([(x - w / 2) * SS, (y - h / 2) * SS, (x + w / 2) * SS, (y + h / 2) * SS], radius=h * .5 * SS, fill=col, outline=rgb("#7b4526"), width=int(2.2 * SS))
    tx = x - w * .28 if tail == "left" else x + w * .28
    dl.polygon([((tx - 7) * SS, (y + h / 2 - 2) * SS), ((tx + 7) * SS, (y + h / 2 - 2) * SS), ((tx + (-12 if tail == "left" else 12)) * SS, (y + h / 2 + 15) * SS)], fill=col)
    dl.line([((tx - 7) * SS, (y + h / 2) * SS), ((tx + (-12 if tail == "left" else 12)) * SS, (y + h / 2 + 15) * SS), ((tx + 7) * SS, (y + h / 2) * SS)], fill=rgb("#7b4526"), width=int(2.2 * SS))
    dl.rounded_rectangle([(x - w / 2 + 2) * SS, (y - h / 2 + 1) * SS, (x + w / 2 - 2) * SS, (y + h / 2 - 3) * SS], radius=(h * .5 - 2) * SS, fill=col)
    dl.text((x * SS, (y - 1) * SS), text, font=font(int(h * .5)), fill=tcol, anchor="mm"); c.put(l)

if __name__ == "__main__":
    import os
    poses = [dict(), dict(eyes="happy", mouth="open", hearts=[(60, 90, 22, 255), (240, 70, 16, 220)], blush=.9, sy=.9, sx=1.06),
             dict(eyes="wide", mouth="o", lift=40, ear_l=-8, ear_r=8, sweat=True), dict(eyes="sparkle", mouth="cat", sparkles=[(70, 80, 10), (235, 110, 8)], tilt=-6, paw_r=.2),
             dict(eyes="sleepy", mouth="yawn", zzz=2), dict(eyes="happy", mouth="smile", bubble=("Mew!", 218, 58), tilt=5), dict(blink=1.0, mouth="cat"), dict(eyes="open", mouth="open", tilt=8, hx=4)]
    sheet = Image.new("RGBA", (4 * 300, 2 * 300), (255, 226, 190, 255))
    for i, p in enumerate(poses): sheet.alpha_composite(kitten(p), ((i % 4) * 300, (i // 4) * 300))
    out = os.path.join(os.environ.get("TMPDIR", "."), "kitten_sheet.png"); sheet.convert("RGB").save(out); print(out)
