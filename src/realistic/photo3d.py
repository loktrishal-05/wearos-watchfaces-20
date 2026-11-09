"""Real-photo toolkit for the 'cinematic' faces: equirect HDRI -> perspective camera view (real 3D scene, camera can pan/tilt), filmic grade, vignette, grain,
plus shade3d(): turn any alpha mask into a lit 3D bevelled object (glass / metal / ice) with a real normal-map lighting model."""
import os, sys, math; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "faces"))
import numpy as np, cv2
from PIL import Image, ImageFilter
HERE = os.path.dirname(__file__); ASSETS = os.path.join(HERE, "..", "..", "assets")
_cache = {}

def hdri(name):
    if name not in _cache: _cache[name] = cv2.imread(os.path.join(ASSETS, "hdri", name + "_4k.hdr"), cv2.IMREAD_ANYDEPTH | cv2.IMREAD_COLOR)[:, :, ::-1].astype("float32")
    return _cache[name]

def view(name, yaw=0., pitch=0., fov=75., size=450, exposure=1.0):
    """perspective camera inside the panorama. yaw/pitch/fov in degrees. returns float RGB linear (size,size,3)"""
    E = hdri(name); H, W = E.shape[:2]; f = (size / 2) / math.tan(math.radians(fov) / 2)
    xs = (np.arange(size) - size / 2 + .5) / f; ys = (np.arange(size) - size / 2 + .5) / f
    X, Y = np.meshgrid(xs, ys); Z = np.ones_like(X); n = np.sqrt(X * X + Y * Y + 1); X, Y, Z = X / n, -Y / n, Z / n
    p = math.radians(pitch); Y2 = Y * math.cos(p) + Z * math.sin(p); Z2 = -Y * math.sin(p) + Z * math.cos(p)
    a = math.radians(yaw); X3 = X * math.cos(a) + Z2 * math.sin(a); Z3 = -X * math.sin(a) + Z2 * math.cos(a)
    lon = np.arctan2(X3, Z3); lat = np.arcsin(np.clip(Y2, -1, 1))
    mx = ((lon / (2 * math.pi) + .5) * W).astype("float32"); my = ((.5 - lat / math.pi) * H).astype("float32")
    out = cv2.remap(E, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); return np.maximum(out, 0) * exposure

def filmic(x, contrast=1.0, sat=1.0, lift=(0, 0, 0), gain=(1, 1, 1), gamma=2.2):
    """ACES-like filmic tone map + colour grade; x linear float RGB -> uint8"""
    x = x * np.array(gain, "float32") + np.array(lift, "float32")
    a, b, c, d, e = 2.51, .03, 2.43, .59, .14; y = np.clip((x * (a * x + b)) / (x * (c * x + d) + e), 0, 1)
    y = y ** (1 / gamma); y = np.clip((y - .5) * contrast + .5, 0, 1); g = y.mean(2, keepdims=True); y = np.clip(g + (y - g) * sat, 0, 1)
    return (y * 255).astype("uint8")

def finish(img, vig=.55, grain=.025, seed=3):
    """vignette + film grain on uint8 RGB -> PIL RGBA"""
    S = img.shape[0]; yy, xx = np.mgrid[0:S, 0:S]; r = np.hypot(xx - S / 2, yy - S / 2) / (S / 2); v = 1 - vig * np.clip(r - .45, 0, 1) ** 1.6
    rg = np.random.default_rng(seed); o = img.astype("float32") * v[..., None] + rg.normal(0, grain * 255, img.shape[:2])[..., None]
    return Image.fromarray(np.clip(o, 0, 255).astype("uint8")).convert("RGBA")

def shade3d(mask, light=(-.5, -.7, .55), depth=7.0, bevel=5.0, base=(210, 225, 245), spec=.9, shin=38, env=None, alpha=1.0, rim=(180, 220, 255)):
    """mask: PIL 'L' or float array (0..1). Builds a bevelled height field (distance transform), normals, Blinn-Phong + fake env reflection. -> PIL RGBA (same size)"""
    m = np.asarray(mask, "float32"); m = m / 255. if m.max() > 1.5 else m; inside = (m > .5).astype("uint8")
    d = cv2.distanceTransform(inside, cv2.DIST_L2, 5); h = np.minimum(d, bevel) / bevel; h = np.sin(h * math.pi / 2) * depth  # rounded bevel profile
    h = cv2.GaussianBlur(h, (0, 0), 1.0); gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8; gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True); L = np.array(light, "float32"); L /= np.linalg.norm(L)
    diff = np.clip((n * L).sum(2), 0, 1); Hv = L + np.array([0, 0, 1], "float32"); Hv /= np.linalg.norm(Hv); sp = np.clip((n * Hv).sum(2), 0, 1) ** shin * spec
    R = 2 * n[..., 2:3] * n - np.array([0, 0, 1], "float32"); refl = np.clip(.5 - .5 * R[..., 1], 0, 1)  # env: bright sky above, dark ground below
    envc = np.dstack([refl * c for c in (env or (1, 1, 1))]) if not callable(env) else env(refl)
    col = np.array(base, "float32") * (.35 + .75 * diff[..., None]) + sp[..., None] * 255 + envc * 80
    edge = np.clip(1 - h / max(depth, 1e-3), 0, 1)[..., None] * np.array(rim, "float32") * .35; col = col + edge * (m[..., None] > .5)
    a = (m * 255 * alpha); return Image.fromarray(np.dstack([np.clip(col, 0, 255), a]).astype("uint8"), "RGBA")

def contact_shadow(mask, dx=3, dy=6, blur=6, op=.55):
    m = Image.fromarray((np.asarray(mask, "float32") * (1 if np.asarray(mask).max() <= 1.5 else 1 / 255) * 255 * op).astype("uint8")); S = m.size
    sh = Image.new("L", S, 0); sh.paste(m, (dx, dy)); sh = sh.filter(ImageFilter.GaussianBlur(blur)); out = Image.new("RGBA", S, (0, 0, 0, 0)); out.putalpha(sh); return out

def glass_panel(mask, bg, tint=(210, 235, 225), tint_a=.18, blur_r=7, rim=(255, 255, 255), shadow=True):
    """frosted-glass plate: blurred+tinted copy of the background inside the mask, bright bevel rim, soft drop shadow. mask 'L'/float, bg RGBA/RGB PIL same size -> RGBA"""
    m = np.asarray(mask, "float32"); m = m / 255. if m.max() > 1.5 else m; S = bg.size
    b = np.asarray(bg.convert("RGB").filter(ImageFilter.GaussianBlur(blur_r)), "float32"); t = np.array(tint, "float32"); body = b * (1 - tint_a) + t * tint_a
    lit = shade3d(m, depth=3.0, bevel=3.0, base=(255, 255, 255), spec=.7, shin=20, rim=rim)  # rim highlight from the bevel
    L = np.asarray(lit, "float32"); hl = np.clip((L[..., :3].mean(2) - 150) / 105, 0, 1)[..., None]
    inner = body * (1 - hl * .55) + L[..., :3] * hl * .55; out = Image.fromarray(np.dstack([inner, m * 255]).astype("uint8"), "RGBA")
    res = contact_shadow(m, 2, 5, 6, .5) if shadow else Image.new("RGBA", S, (0, 0, 0, 0)); res.alpha_composite(out); return res

def sphere(r, base=(255, 220, 140), light=(-.5, -.6, .62), spec=1.0, shin=40, glow_c=None, ss=3):
    """lit 3D ball sprite (2r+glow)^2 RGBA for sun/moon/orbs"""
    R = r * ss; n = 2 * R; yy, xx = np.mgrid[0:n, 0:n]; x = (xx - R + .5) / R; y = (yy - R + .5) / R; d2 = x * x + y * y; m = d2 <= 1
    z = np.sqrt(np.clip(1 - d2, 0, 1)); L = np.array(light, "float32"); L /= np.linalg.norm(L); dif = np.clip(x * L[0] + y * L[1] + z * L[2], 0, 1)
    Hv = L + np.array([0, 0, 1], "float32"); Hv /= np.linalg.norm(Hv); sp = np.clip(x * Hv[0] + y * Hv[1] + z * Hv[2], 0, 1) ** shin * spec
    col = np.array(base, "float32") * (.25 + .85 * dif[..., None]) + sp[..., None] * 255; im = Image.fromarray(np.dstack([np.clip(col, 0, 255), m * 255]).astype("uint8"), "RGBA")
    return im.resize((2 * r, 2 * r), Image.LANCZOS)
