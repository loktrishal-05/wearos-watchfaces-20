"""Smartwatch mockup parts (all drawn by code): studio background, strap, metal case + bezel + crown, glass reflection. 1200x1200, round screen of 640 px at (600,590)."""
import math, numpy as np, cv2
from PIL import Image, ImageFilter, ImageDraw

W = H = 1200; CX, CY = 600, 590; R_SCREEN = 320; R_BEZ = 342; R_OUT = 398


def _grid(): yy, xx = np.mgrid[0:H, 0:W].astype("float32"); return xx - CX, yy - CY


def background():
    x, y = _grid(); r = np.hypot(x, y * .9) / 760.; t = np.clip(r, 0, 1)
    c0 = np.array([86, 90, 110], "float32"); c1 = np.array([14, 15, 22], "float32"); img = c0[None, None] * (1 - t[..., None]) + c1[None, None] * t[..., None]
    rg = np.random.default_rng(1); img += rg.normal(0, 1.4, (H, W))[..., None]; return Image.fromarray(np.clip(img, 0, 255).astype("uint8")).convert("RGBA")


def strap():
    im = np.zeros((H, W, 4), "float32"); xx, yy = np.meshgrid(np.arange(W, dtype="float32"), np.arange(H, dtype="float32")); half = 128
    for side in (-1, 1):                                  # -1 top, +1 bottom
        y0 = CY + side * (R_OUT - 40); y_end = 0 if side < 0 else H
        yd = (yy - CY) * side; inside = (yd > R_OUT - 60) & (np.abs(xx - CX) < (half + np.clip((yd - (R_OUT - 60)) * .06, 0, 40))); m = inside.astype("float32")
        u = np.clip((xx - CX) / (half + 40), -1, 1); shade = .55 + .45 * np.cos(u * 1.35) ** 2                       # rounded rubber: lighter in the middle
        base = np.array([30, 32, 40], "float32")[None, None] * shade[..., None] * 1.35
        tex = cv2.GaussianBlur(np.random.default_rng(3 + side).normal(0, 7, (H, W)).astype("float32"), (0, 0), 1.1); base += tex[..., None]
        # fade to darker toward the free end + stitching along both edges
        fade = np.clip(1.0 - (yd - R_OUT) / 520, .55, 1)[..., None]; base *= fade
        im[..., :3] = np.where(inside[..., None], base, im[..., :3]); im[..., 3] = np.maximum(im[..., 3], m * 255)
    out = Image.fromarray(np.clip(im, 0, 255).astype("uint8"), "RGBA"); d = ImageDraw.Draw(out)
    for side in (-1, 1):
        for sx in (-1, 1):
            xline = CX + sx * 108
            for yy_ in range(int(CY + side * (R_OUT + 6)), 0 if side < 0 else H, 14 * side): d.line([(xline, yy_), (xline, yy_ + 7 * side)], fill=(150, 154, 168, 200), width=3)
    for k in range(7):                                                                   # strap holes on the bottom piece
        yy_ = CY + R_OUT + 330 + k * 56
        if yy_ < H - 30: d.ellipse([CX - 12, yy_ - 12, CX + 12, yy_ + 12], fill=(8, 8, 10, 255), outline=(60, 62, 72, 255), width=3)
    sh = out.filter(ImageFilter.GaussianBlur(14)); res = Image.new("RGBA", out.size, (0, 0, 0, 0)); a = sh.split()[3].point(lambda v: int(v * .55)); res.paste((0, 0, 0, 255), (10, 18), a); res.alpha_composite(out); return res


def case():
    x, y = _grid(); r = np.hypot(x, y); a = np.arctan2(y, x); img = np.zeros((H, W, 4), "float32")
    ring = (r >= R_BEZ) & (r <= R_OUT); rn = np.clip((r - R_BEZ) / (R_OUT - R_BEZ), 0, 1)
    ang_noise = np.random.default_rng(9).normal(0, 1, 720); ang_noise = np.convolve(ang_noise, np.ones(9) / 9, "same"); an = ang_noise[((a + math.pi) / (2 * math.pi) * 719).astype(int)]
    metal = 126 + 70 * np.cos(a - 2.3) + 34 * np.cos(2 * a + .9) + 16 * an                                         # brushed titanium: light from the top-left
    metal = metal * (.82 + .30 * np.abs(np.sin(rn * math.pi)) ** .6)                                                    # chamfered edges
    metal += 55 * np.exp(-((rn - .93) / .035) ** 2) + 34 * np.exp(-((rn - .07) / .05) ** 2) - 36 * np.exp(-((rn - .5) / .06) ** 2) * .3
    col = np.clip(np.dstack([metal * .97, metal * 1.0, metal * 1.05]), 0, 255); img[..., :3] = np.where(ring[..., None], col, img[..., :3]); img[..., 3] = np.where(ring, 255, 0)
    bez = (r >= R_SCREEN - 2) & (r < R_BEZ); bn = np.clip((r - R_SCREEN) / (R_BEZ - R_SCREEN), 0, 1)
    bc = 16 + 26 * np.exp(-((bn - .5) / .25) ** 2) + 30 * np.cos(a - 2.3).clip(0, 1) * np.exp(-((bn - .85) / .12) ** 2)
    img[..., :3] = np.where(bez[..., None], np.dstack([bc, bc, bc * 1.1]), img[..., :3]); img[..., 3] = np.where(bez, 255, img[..., 3])
    out = Image.fromarray(np.clip(img, 0, 255).astype("uint8"), "RGBA")
    # lugs where the strap enters the case + side buttons / crown
    d = ImageDraw.Draw(out)
    cr = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cd = ImageDraw.Draw(cr); x0 = CX + R_OUT - 6
    cd.rounded_rectangle([x0, CY - 44, x0 + 46, CY + 44], radius=14, fill=(138, 142, 150, 255), outline=(210, 214, 222, 255), width=3)
    for k in range(11): cd.line([(x0 + 6, CY - 38 + k * 7.6), (x0 + 40, CY - 38 + k * 7.6)], fill=(86, 90, 98, 255), width=2)
    cd.rounded_rectangle([x0 - 2, CY - 150, x0 + 32, CY - 104], radius=10, fill=(120, 124, 132, 255), outline=(196, 200, 208, 255), width=3)
    sh = cr.filter(ImageFilter.GaussianBlur(5)); res = Image.new("RGBA", out.size, (0, 0, 0, 0)); a_ = sh.split()[3].point(lambda v: int(v * .5)); res.paste((0, 0, 0, 255), (5, 8), a_); res.alpha_composite(cr); res.alpha_composite(out)
    # soft contact shadow of the whole case on the strap/background (under the case)
    ring_a = out.split()[3].filter(ImageFilter.GaussianBlur(18)).point(lambda v: int(v * .6)); shadow = Image.new("RGBA", out.size, (0, 0, 0, 0)); shadow.paste((0, 0, 0, 255), (8, 22), ring_a); shadow.alpha_composite(res); return shadow


def glass():
    x, y = _grid(); r = np.hypot(x, y); inside = r <= R_SCREEN; a = np.zeros((H, W), "float32")
    band = np.clip(1 - np.abs((x * .7 + y * .7) + 120) / 150, 0, 1) ** 2.2; a += band * .13 * inside                      # diagonal sheen
    a += np.exp(-(((x + 190) ** 2 + (y + 210) ** 2) / 4200)) * .22 * inside; a += np.clip((r - 270) / 50, 0, 1) * .16 * inside   # edge darkening + small hotspot
    col = np.dstack([np.full((H, W), 255), np.full((H, W), 255), np.full((H, W), 255), np.clip(a, 0, 1) * 255]).astype("uint8")
    dark = np.clip((r - 285) / 36, 0, 1) ** 1.5 * 70 * inside; col[..., :3] = np.where((r > 285)[..., None] & inside[..., None], np.dstack([255 - dark * 3, 255 - dark * 3, 255 - dark * 3]).clip(0, 255), col[..., :3])
    return Image.fromarray(col, "RGBA")


def screen_mask():
    x, y = _grid(); r = np.hypot(x, y); m = np.clip((R_SCREEN + .5 - r) * 1.2, 0, 1); return Image.fromarray((m * 255).astype("uint8"))


_cache = {}


def parts():
    if not _cache: _cache.update(bg=background(), strap=strap(), case=case(), glass=glass(), mask=screen_mask())
    return _cache


def place(img450, scale=2 * R_SCREEN / 450.):
    """a 450 px RGBA face/layer -> full 1200 canvas RGBA, scaled + clipped to the round screen"""
    s = img450.convert("RGBA").resize((int(img450.width * scale), int(img450.height * scale)), Image.LANCZOS); can = Image.new("RGBA", (W, H), (0, 0, 0, 0)); return can, s


def compose(face450):
    p = parts(); out = p["bg"].copy(); out.alpha_composite(p["strap"])
    can, s = place(face450); can.alpha_composite(s, (CX - R_SCREEN, CY - R_SCREEN)); al = np.asarray(can.split()[3], "float32") * np.asarray(p["mask"], "float32") / 255; can.putalpha(Image.fromarray(al.astype("uint8")))
    base = Image.new("RGBA", (W, H), (0, 0, 0, 255)); base.putalpha(p["mask"]); out.alpha_composite(base); out.alpha_composite(can); out.alpha_composite(p["case"]); out.alpha_composite(p["glass"]); return out.convert("RGB")


if __name__ == "__main__":
    import sys; im = Image.open(sys.argv[1]).convert("RGB"); compose(im).save(sys.argv[2])
