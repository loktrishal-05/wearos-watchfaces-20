"""Shared pieces for the new 'N' series: glowing digit sprites, WFF xml helpers, noise smoke. Personal project."""
import math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from xml.sax.saxutils import quoteattr
A = quoteattr
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "fonts_compat", "")  # OFL fonts under legacy filenames

def digit_set(draw, tag, font, size, col, glow=0.0, glow_col=None, stroke=0):
    """10 digit PNGs + colon in one cell size. returns (w, h)"""
    f = ImageFont.truetype(FONTS + font, size * 3); pad = int(size * .16 * 3) if glow else 6
    bb = [f.getbbox(str(d)) for d in range(10)]; cw = max(b[2] for b in bb) + 2 * pad
    top = min(b[1] for b in bb); bot = max(b[3] for b in bb); ch = bot - top + 2 * pad
    def one(txt):
        im = Image.new("RGBA", (cw, ch), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.text((cw / 2, pad - top), txt, font=f, fill=tuple(col) + (255,), anchor="ma", stroke_width=stroke * 3, stroke_fill=tuple(col) + (255,))
        if glow:
            g = Image.composite(Image.new("RGBA", im.size, tuple(glow_col or col) + (255,)), Image.new("RGBA", im.size, (0, 0, 0, 0)), im.split()[3]).filter(ImageFilter.GaussianBlur(glow * 3))
            g.alpha_composite(g); g.alpha_composite(im); im = g
        return im.resize((round(cw / 3), round(ch / 3)), Image.LANCZOS)
    for dgt in range(10): one(str(dgt)).save(os.path.join(draw, f"{tag}{dgt}.png"))
    one(":").save(os.path.join(draw, f"{tag}c.png")); return one("0").size

def time_parts(tag, w, h, cx, cy, gap=0, h24=True, colon=True, lead_zero=True, amb=140):
    """time as 4 digit slots (10 images each, alpha picks the value) + blinking colon, centred at (cx, cy)"""
    hr = "[HOUR_0_23]" if h24 else "[HOUR_1_12]"; cwid = w * .45
    total = 4 * w + cwid + 3 * gap; x0 = cx - total / 2
    xs = [x0, x0 + w + gap, x0 + 2 * w + gap * 2 + cwid, x0 + 3 * w + gap * 3 + cwid]
    ex = [f"floor({hr}/10)", f"{hr}%10", "floor([MINUTE]/10)", "[MINUTE]%10"]; xml = ""
    for i in range(4):
        for dgt in range(10):
            if i == 0 and dgt == 0 and not lead_zero: continue
            cond = f"({ex[i]} == {dgt}) ? 255 : 0"
            xml += f'    <PartImage x="{xs[i]:.0f}" y="{cy - h / 2:.0f}" width="{w}" height="{h}" alpha="0"><Image resource="{tag}{dgt}" /><Transform target="alpha" value={A(cond)} /></PartImage>\n'
    if colon:
        xml += f'    <PartImage x="{x0 + 2 * w + gap + (cwid - w) / 2:.0f}" y="{cy - h / 2:.0f}" width="{w}" height="{h}"><Image resource="{tag}c" /><Transform target="alpha" value={A("([SECOND_MILLISECOND] < 600) ? 255 : 110")} /></PartImage>\n'
    return f'    <Group x="0" y="0" width="450" height="450" name="time_{tag}">\n{xml}      <Variant mode="AMBIENT" target="alpha" value="{amb}" />\n    </Group>\n'

def text(x, y, w, h, tpl, params, size, color, weight="NORMAL", amb=110, extra=""):
    ps = "".join(f'<Parameter expression={A(p)} />' for p in params)
    return f'    <PartText x="{x}" y="{y}" width="{w}" height="{h}"><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="{size}" color="{color}" weight="{weight}"><Template>{tpl}{ps}</Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="{amb}" />{extra}</PartText>\n'

def smoke_frames(n, size, cols, seed=1):
    """transparent, expanding multicolour smoke burst (numpy fractal noise)"""
    rng = np.random.default_rng(seed)
    def noise(s, sc):
        a = rng.random((s // sc + 2, s // sc + 2)).astype("float32"); return np.asarray(Image.fromarray((a * 255).astype("uint8")).resize((s, s), Image.BICUBIC)).astype("float32") / 255
    N = sum(noise(size, sc) * w for sc, w in ((64, .5), (32, .3), (16, .2))); yy, xx = np.mgrid[0:size, 0:size].astype("float32"); out = []
    cx = cy = size / 2; ang = np.arctan2(yy - cy, xx - cx) / (2 * math.pi) + .5; r = np.hypot(xx - cx, yy - cy); C = np.array(cols, "float32")
    for i in range(n):
        t = (i + 1) / n; R = size * (.12 + .42 * t); band = np.exp(-((r - R) / (size * (.06 + .1 * t))) ** 2); core = np.clip(1 - r / (R * 1.05), 0, 1) ** 2 * (1 - t)
        dens = np.clip((band + .5 * core) * (.35 + 1.0 * N), 0, 1) * (1 - t) ** .8
        k = (ang * len(cols) + N * 1.2 + t) % len(cols); i0 = k.astype(int) % len(cols); i1 = (i0 + 1) % len(cols); f = (k % 1)[..., None]
        col = C[i0] * (1 - f) + C[i1] * f; rgba = np.dstack([col / 255, np.clip(dens * 1.4, 0, 1)])
        im = Image.fromarray((rgba * 255).astype("uint8"), "RGBA"); a = im.split()[3].filter(ImageFilter.GaussianBlur(1.2)); im.putalpha(a); out.append(im)
    return out
