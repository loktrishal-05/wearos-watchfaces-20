"""A01 Me-Filter v3 - a REAL 3D head built from the user's own photo (stays local, never uploaded): MediaPipe face mesh (478 3D landmarks) + a depth-falling-off
hair/shoulder skirt -> textured 3D mesh that is rotated, blinked, smiled, mouth-opened and rendered with a software rasteriser (painter's algorithm, per-triangle affine texture warp).
Snapchat-style layer: 3D flower crown (lit spheres that orbit with the head), neon halo, glass "Hi!" bubble, 3 tap reactions (wink+kiss hearts, WOW, heart-eyes grin).
usage: python a01_avatar3d.py "path/to/photo.jpg"   (defaults to the best webcam shot found in Pictures/Camera Roll)"""
import sys, os, math, glob, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.dirname(__file__))
os.environ.setdefault("GLOG_minloglevel", "2"); os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
from photo3d import *; from kit import *
import cv2, mediapipe as mp
from scipy.spatial import Delaunay
PHOTO = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Pictures/Camera Roll/WIN_20261005_09_51_03_Pro.jpg")

# ---------------- 1. landmarks + person mask from the photo ----------------
img_bgr = cv2.imread(PHOTO); H0, W0 = img_bgr.shape[:2]; rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
fm = mp.solutions.face_mesh.FaceMesh(static_image_mode=True, refine_landmarks=True, max_num_faces=1, min_detection_confidence=.5); res = fm.process(rgb); assert res.multi_face_landmarks, "no face found in photo"
lm = res.multi_face_landmarks[0].landmark; P0 = np.array([[l.x * W0, l.y * H0, -l.z * W0] for l in lm], "float32")   # x,y in px, third = depth towards the camera
seg = mp.solutions.selfie_segmentation.SelfieSegmentation(model_selection=0).process(rgb).segmentation_mask; person = (seg > .5).astype("uint8")
nlab, lab = cv2.connectedComponents(person); cx0, cy0 = int(P0[1, 0]), int(P0[1, 1]); person = (lab == lab[cy0, cx0]).astype("uint8") if lab[cy0, cx0] > 0 else person
person = cv2.morphologyEx(person * 255, cv2.MORPH_CLOSE, np.ones((15, 15), "uint8")); oval_ = np.round(P0[[10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109], :2]).astype("int32"); fo = np.zeros_like(person); cv2.fillPoly(fo, [oval_], 255); person = cv2.GaussianBlur(np.maximum(person, cv2.dilate(fo, np.ones((9, 9), "uint8"))), (0, 0), 2.0)
# gentle retouch: smooth skin, lift exposure, warm grade, a little sharpening (all on the user's own pixels)
sm = cv2.bilateralFilter(img_bgr, 9, 38, 9); den = cv2.addWeighted(img_bgr, .45, sm, .55, 0); den = cv2.convertScaleAbs(den, alpha=1.10, beta=6)
den = cv2.addWeighted(den, 1.35, cv2.GaussianBlur(den, (0, 0), 1.6), -.35, 0).astype("float32"); den[..., 2] *= 1.04; den[..., 0] *= .97; den = np.clip(den, 0, 255).astype("uint8")
TEX = np.dstack([cv2.cvtColor(den, cv2.COLOR_BGR2RGB), person]); TEX = np.ascontiguousarray(TEX)

# ---------------- 2. mesh: 478 face points + 3 skirts of hair/neck/shoulder points whose depth recedes ----------------
oval = [10, 338, 297, 332, 284, 251, 389, 356, 454, 323, 361, 288, 397, 365, 379, 378, 400, 377, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
fx0, fy0 = P0[:, 0].min(), P0[:, 1].min(); fx1, fy1 = P0[:, 0].max(), P0[:, 1].max(); FW, FH = fx1 - fx0, fy1 - fy0; CX, CY = (fx0 + fx1) / 2, (fy0 + fy1) / 2 - FH * .08; zoval = P0[oval, 2].mean()
ring = []
for k, (sx, sy, dz) in enumerate([(1.28, 1.32, .10), (1.75, 1.80, .20), (2.35, 2.5, .30)]):
    n = 40
    for a in np.linspace(0, 2 * math.pi, n, endpoint=False):
        x = CX + math.sin(a) * FW / 2 * sx; y = CY - math.cos(a) * FH / 2 * sy * (1.05 if math.cos(a) > 0 else 1.0) + (FH * .18 if k == 2 and math.cos(a) < 0 else 0)
        ring.append([np.clip(x, 2, W0 - 3), np.clip(y, 2, H0 - 3), zoval - FW * dz])
P = np.vstack([P0, np.array(ring, "float32")]); NF = len(P0); TRI = Delaunay(P[:, :2]).simplices
# drop silly long triangles that bridge across the empty space on the hull
keep = []
for t in TRI:
    pts = P[t, :2]; e = max(np.linalg.norm(pts[i] - pts[(i + 1) % 3]) for i in range(3))
    if e < FW * 1.0: keep.append(t)
TRI = np.array(keep)
# alpha fades out towards the outermost skirt so the bust dissolves into the background
r_all = np.hypot((P[:, 0] - CX) / (FW / 2 * 2.35), (P[:, 1] - CY) / (FH / 2 * 2.5))
UV = P[:, :2].copy()

# ---------------- 3. expressions as smooth displacement fields on landmarks ----------------
def L(i): return P0[i, :2]
def gauss(pts, c, r): return np.exp(-(((pts[:, 0] - c[0]) ** 2 + (pts[:, 1] - c[1]) ** 2) / (2 * r * r)))
UP_R = [246, 161, 160, 159, 158, 157, 173]; LO_R = [33, 7, 163, 144, 145, 153, 154, 155, 133]; UP_L = [466, 388, 387, 386, 385, 384, 398]; LO_L = [263, 249, 390, 373, 374, 380, 381, 382, 362]
BROW_R = [70, 63, 105, 66, 107]; BROW_L = [336, 296, 334, 293, 300]; INNER = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]
def deform(blink_r=0, blink_l=0, brow=0, smile=0, mouth=0, pucker=0, wide=0):
    Q = P.copy(); xy = Q[:, :2]
    def lids(UP, LO, b):
        if b <= 0: return
        lo = P0[LO]
        for i in UP:
            j = np.argmin(abs(lo[:, 0] - P0[i, 0])); Q[i, 1] = P0[i, 1] * (1 - b) + (lo[j, 1] - 1.0) * b
            for k in np.nonzero((gauss(P[:NF, :2], P0[i, :2], FW * .035) > .35) & (P0[:, 1] < P0[i, 1] - 3))[0]: Q[k, 1] += (Q[i, 1] - P0[i, 1]) * .6 * gauss(P[k:k + 1, :2], P0[i, :2], FW * .035)[0]
    lids(UP_R, LO_R, blink_r); lids(UP_L, LO_L, blink_l)
    d = np.zeros((len(Q), 2), "float32")
    for c in BROW_R + BROW_L: d[:, 1] -= brow * FH * .016 * gauss(xy, L(c), FW * .11)
    for c, s in ((61, -1), (291, 1)): d[:, 0] += s * smile * FW * .035 * gauss(xy, L(c), FW * .10); d[:, 1] -= smile * FH * .028 * gauss(xy, L(c), FW * .10)
    for c in (205, 425): d[:, 1] -= smile * FH * .02 * gauss(xy, L(c), FW * .13)
    d[:, 1] += mouth * FH * .105 * gauss(xy, L(17), FW * .12) + mouth * FH * .09 * gauss(xy, L(152), FW * .16); d[:, 1] -= mouth * FH * .012 * gauss(xy, L(0), FW * .09)
    for c, s in ((61, 1), (291, -1)): d[:, 0] += s * pucker * FW * .06 * gauss(xy, L(c), FW * .09)
    d[:, 1] -= wide * FH * .006 * gauss(xy, (L(159) + L(386)) / 2, FW * .2)
    Q[:, :2] += d; return Q

# ---------------- 4. software rasteriser ----------------
SS = 2; OUT = S * SS; FOCAL = 1100.
def rot(yaw, pitch, roll):
    a, b, c = map(math.radians, (yaw, pitch, roll)); Ry = np.array([[math.cos(a), 0, math.sin(a)], [0, 1, 0], [-math.sin(a), 0, math.cos(a)]]); Rx = np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]]); Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return (Rz @ Rx @ Ry).astype("float32")
HEAD_C = np.array([CX, CY + FH * .05, zoval - FW * .38], "float32"); SCALE0 = .98 * SS; DEST_C = np.array([OUT / 2, OUT * .50])
def project(Q, yaw, pitch, roll, scale=1.0):
    R = rot(yaw, pitch, roll); V = (Q - HEAD_C) @ R.T; z = V[:, 2]; s = FOCAL / (FOCAL - z) * SCALE0 * scale
    return np.stack([DEST_C[0] + V[:, 0] * s, DEST_C[1] + V[:, 1] * s], 1), z
def raster(Q, yaw=0, pitch=0, roll=0, scale=1.0):
    pts, z = project(Q, yaw, pitch, roll, scale); canvas_ = np.zeros((OUT, OUT, 4), "float32"); order = np.argsort(z[TRI].mean(1))   # far first
    texH, texW = TEX.shape[:2]
    for ti in order:
        t = TRI[ti]; dst = pts[t].astype("float32"); src = UV[t].astype("float32"); x0 = int(max(0, math.floor(dst[:, 0].min()) - 1)); y0 = int(max(0, math.floor(dst[:, 1].min()) - 1)); x1 = int(min(OUT, math.ceil(dst[:, 0].max()) + 2)); y1 = int(min(OUT, math.ceil(dst[:, 1].max()) + 2))
        if x1 <= x0 or y1 <= y0: continue
        M = cv2.getAffineTransform(src, dst - np.array([x0, y0], "float32")); patch = cv2.warpAffine(TEX, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype("float32")
        c_ = dst.mean(0); big = (dst - c_) * 1.06 + c_ - np.array([x0, y0], "float32"); m = np.zeros((y1 - y0, x1 - x0), "uint8"); cv2.fillConvexPoly(m, np.round(big).astype("int32"), 255, cv2.LINE_8)
        a = (m / 255.) * (patch[..., 3] / 255.)
        reg = canvas_[y0:y1, x0:x1]; ia = a[..., None]; reg[..., :3] = patch[..., :3] * ia + reg[..., :3] * (1 - ia); reg[..., 3] = a + reg[..., 3] * (1 - a)
    yy, xx = np.mgrid[0:OUT, 0:OUT]; cxp, cyp = pts[:NF].mean(0); rr = np.hypot((xx - cxp) / (FW * 1.55 * SCALE0 * scale), (yy - (cyp + FH * .35 * SCALE0)) / (FH * 1.75 * SCALE0 * scale)); canvas_[..., 3] *= np.clip((1.0 - rr) * 3.2, 0, 1) * 255   # soft screen-space vignette so the shoulders dissolve
    return Image.fromarray(np.clip(canvas_, 0, 255).astype("uint8"), "RGBA"), pts

def mouth_overlay(img, pts, amt):
    if amt < .06: return img
    d = ImageDraw.Draw(img, "RGBA"); poly = [tuple(pts[i]) for i in INNER]; m = Image.new("L", img.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255); lay = Image.new("RGBA", img.size, (48, 10, 18, 255))
    d2 = ImageDraw.Draw(lay); ys = [p[1] for p in poly]; xs = [p[0] for p in poly]; top, bot = min(ys), max(ys); h = bot - top
    d2.rectangle([min(xs), top, max(xs), top + h * .36], fill=(246, 244, 236, 255)); d2.ellipse([min(xs) + (max(xs) - min(xs)) * .2, top + h * .62, max(xs) - (max(xs) - min(xs)) * .2, bot + h * .5], fill=(205, 84, 104, 255))
    lay.putalpha(m.filter(ImageFilter.GaussianBlur(.8 * SS))); img.alpha_composite(lay); return img

# ---------------- 5. Snapchat-style 3D accessories ----------------
def flower_sprite(r, col, seed):
    s = r * 5; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); c = s // 2
    for k in range(6):
        a = k * math.pi / 3 + seed; p = sphere(max(2, int(r * .62)), col, shin=26); im.alpha_composite(p, (int(c + math.cos(a) * r * .95 - p.width / 2), int(c + math.sin(a) * r * .95 - p.height / 2)))
    p = sphere(max(2, int(r * .5)), (255, 214, 90), shin=40); im.alpha_composite(p, (int(c - p.width / 2), int(c - p.height / 2))); return im
FL = [flower_sprite(11 * SS, c, i) for i, c in enumerate([(255, 120, 170), (255, 245, 250), (190, 130, 255), (255, 170, 110), (255, 120, 170), (255, 245, 250), (190, 130, 255), (120, 220, 255), (255, 170, 110)] * 2)]
def crown(img_front, img_back, yaw, pitch, roll, scale=1.0):
    N_ = 11; R = rot(yaw, pitch, roll); items = []
    top = L(10)[1] + FH * .02
    for k in range(N_):
        u = -1 + 2 * k / (N_ - 1); x = CX + u * FW * .56; y = top + FH * .05 * (u * u) - FH * .02 + (-FH * .07) * (1 - u * u) * .0; zf = zoval - FW * (.04 + .34 * (u * u)) + FW * .18 * (1 - u * u) * .0
        pt = np.array([[x, y, zf + FW * .1 * (1 - abs(u))]], "float32"); p2, z = project(pt, yaw, pitch, roll, scale); items.append((z[0], p2[0], k))
    for z, p, k in sorted(items, key=lambda it: it[0]):
        sp = FL[k % len(FL)]; tgt = img_front if z > zoval - FW * .25 else img_back; sc = FOCAL / (FOCAL - z) / 1.0; w = int(sp.width * min(1.25, max(.8, sc)) * (1 + .1 * (1 - abs(-1 + 2 * k / (N_ - 1)))))
        tgt.alpha_composite(sp.resize((w, w), Image.LANCZOS), (int(p[0] - w / 2), int(p[1] - w / 2)))

# ---------------- 6. scene composition ----------------
def background(i, n, tint=0):
    t = 2 * math.pi * i / n; bg = grad(OUT, OUT, [(0, (40, 18, 92)), (.55, (150, 40, 150)), (1, (255, 112, 130))]).convert("RGBA")
    bk = Image.new("RGBA", (OUT, OUT), (0, 0, 0, 0)); d = ImageDraw.Draw(bk); r_ = np.random.default_rng(4)
    for k in range(26):
        x = r_.uniform(0, OUT); y = r_.uniform(0, OUT); rr = r_.uniform(10, 46) * SS * .5; ph = r_.uniform(0, 6.28); yy = y + 14 * SS * math.sin(t + ph)
        d.ellipse([x - rr, yy - rr, x + rr, yy + rr], fill=(255, 255, 255, int(26 + 22 * math.sin(t * 2 + ph))), outline=(255, 255, 255, 60))
    bg.alpha_composite(blur(bk, 2.2 * SS)); ring_ = Image.new("RGBA", (OUT, OUT), (0, 0, 0, 0)); rd = ImageDraw.Draw(ring_); cx, cy = DEST_C
    for k, col in enumerate([(120, 245, 255), (255, 120, 220)]):
        rr = (.40 + k * .018) * OUT; rd.ellipse([cx - rr, cy - rr * 1.04, cx + rr, cy + rr * 1.04], outline=col + (230,), width=int(5 * SS))
    bg.alpha_composite(glow(ring_, 7 * SS, 2)); vig = Image.fromarray((np.clip(np.hypot(*np.mgrid[0:OUT, 0:OUT] - OUT / 2) / (OUT * .72), 0, 1) ** 3 * 150).astype("uint8")); black = Image.new("RGBA", (OUT, OUT), (10, 0, 30, 255)); black.putalpha(vig); bg.alpha_composite(black)
    return bg
def particles(img, i, n, kind, p=1.0, anchor=(0, 0)):
    d = ImageDraw.Draw(img, "RGBA"); r_ = np.random.default_rng({"heart": 1, "star": 2, "conf": 3}[kind])
    for k in range(14):
        a = r_.uniform(-.7, .7); sp = r_.uniform(.5, 1.0); ph = r_.uniform(0, .4); tt = np.clip((p - ph) / (1 - ph), 0, 1)
        if tt <= 0: continue
        x = anchor[0] + (math.sin(a) * 160 * sp * tt + 18 * math.sin(tt * 8 + k)) * SS; y = anchor[1] - (210 * sp * tt) * SS; al = int(255 * (1 - tt) ** .8); s_ = (10 + 14 * r_.random()) * SS
        if kind == "heart":
            hs = heart_sprite(int(s_)); hs.putalpha(hs.split()[3].point(lambda v: int(v * al / 255))); img.alpha_composite(hs, (int(x - hs.width / 2), int(y - hs.height / 2)))
        elif kind == "star": d.polygon([(x, y - s_), (x + s_ * .3, y - s_ * .3), (x + s_, y), (x + s_ * .3, y + s_ * .3), (x, y + s_), (x - s_ * .3, y + s_ * .3), (x - s_, y), (x - s_ * .3, y - s_ * .3)], fill=(255, 240, 150, al))
        else:
            col = [(255, 120, 190), (120, 230, 255), (255, 230, 90), (170, 255, 150)][k % 4]; d.rectangle([x - s_ * .3, y - s_ * .15, x + s_ * .3, y + s_ * .15], fill=col + (al,))
_hs = {}
def heart_sprite(r):
    if r in _hs: return _hs[r]
    k = 4; sz = r * 2 * k; m = Image.new("L", (sz * 2, sz * 2), 0); d = ImageDraw.Draw(m)
    d.ellipse([sz * .15, sz * .25, sz * .95, sz * 1.05], fill=255); d.ellipse([sz * 1.05, sz * .25, sz * 1.85, sz * 1.05], fill=255); d.polygon([(sz * .18, sz * .85), (sz * 1.82, sz * .85), (sz, sz * 1.9)], fill=255)
    sh = shade3d(m, depth=12 * k / 3, bevel=9 * k / 3, base=(255, 70, 130), spec=1.2, shin=36, rim=(255, 190, 210)); bb = sh.getbbox(); sh = sh.crop(bb); sh = sh.resize((max(2, sh.width // k), max(2, sh.height // k)), Image.LANCZOS); _hs[r] = sh; return sh
def bubble3d(txt, scale=1.0):
    W_, H_ = 170, 92; k = 3; m = Image.new("L", (W_ * k, H_ * k), 0); d = ImageDraw.Draw(m); d.rounded_rectangle([10 * k, 8 * k, 160 * k, 66 * k], radius=30 * k, fill=255); d.polygon([(40 * k, 60 * k), (62 * k, 60 * k), (36 * k, 88 * k)], fill=255)
    base_ = Image.new("RGBA", (W_ * k, H_ * k), (255, 255, 255, 0)); gl = glass_panel(m, Image.new("RGB", m.size, (255, 130, 210)), tint=(255, 255, 255), tint_a=.55, blur_r=1, rim=(255, 255, 255)); base_.alpha_composite(gl)
    ImageDraw.Draw(base_).text((85 * k, 36 * k), txt, font=font("arialbd.ttf", 46 * k), fill=(255, 60, 150, 255), anchor="mm"); return base_.resize((int(W_ * scale * SS), int(H_ * scale * SS)), Image.LANCZOS)

def compose(i, n, yaw, pitch, roll, expr, extras=None, hi=0.0, scale=1.0):
    Q = deform(**expr); face, pts = raster(Q, yaw, pitch, roll, scale); face = mouth_overlay(face, pts, expr.get("mouth", 0))
    # rim light (cool from the left, warm from the right) + soft contact shadow so the head reads as a lit 3D object
    a = face.split()[3]; sh = Image.new("RGBA", face.size, (10, 0, 30, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(10 * SS)).point(lambda v: int(v * .55))); out = background(i, n)
    out.alpha_composite(sh, (6 * SS, 12 * SS)); back = Image.new("RGBA", face.size, (0, 0, 0, 0)); front = Image.new("RGBA", face.size, (0, 0, 0, 0)); crown(front, back, yaw, pitch, roll, scale)
    out.alpha_composite(back); out.alpha_composite(face)
    edge = np.asarray(a, "float32") / 255; ed = np.clip(edge - cv2.GaussianBlur(edge, (0, 0), 6 * SS), 0, 1) * 1.6; rl = np.zeros((OUT, OUT, 4), "float32"); rl[..., 0] = 120; rl[..., 1] = 230; rl[..., 2] = 255; rl[..., 3] = ed * 190 * (np.linspace(1, 0, OUT)[None, :] ** 1.5)
    out.alpha_composite(Image.fromarray(rl.astype("uint8"), "RGBA")); out.alpha_composite(front)
    if hi > 0: bsp = bubble3d("Hi!", .55 + .45 * min(1, hi * 1.6)); out.alpha_composite(bsp, (int(OUT * .55), int(OUT * .05 - 6 * SS * math.sin(hi * 6))))
    if extras: extras(out, pts)
    return out.resize((S, S), Image.LANCZOS).convert("RGB")

# ---------------- 7. timelines ----------------
def smoothstep(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def pulse(i, a, b, c, d): return smoothstep((i - a) / max(1e-6, b - a)) * (1 - smoothstep((i - c) / max(1e-6, d - c)))
NI = 48
def idle(i):
    t = i / NI; yaw = 8 * math.sin(2 * math.pi * t) + 3 * math.sin(4 * math.pi * t + .6); pitch = 2.5 * math.sin(4 * math.pi * t + 1) - 1; roll = 2 * math.sin(2 * math.pi * t + .5)
    hi = pulse(i, 6, 11, 24, 30); bl = pulse(i, 36, 38, 38, 41) * 1.0; tilt = -7 * hi
    expr = dict(blink_r=bl, blink_l=bl, brow=.25 + .9 * hi, smile=.35 + .65 * hi, mouth=.5 * hi, wide=hi)
    return compose(i, NI, yaw * (1 - .6 * hi), pitch, roll + tilt, expr, hi=hi if 6 <= i <= 34 else 0, scale=1 + .02 * hi)
def reaction(kind, j, n=12):
    p = j / (n - 1); e = smoothstep(min(1, p * 2.2)) * (1 - smoothstep((p - .8) / .2))
    if kind == "a":     # wink + kiss, hearts float up
        expr = dict(blink_l=e, brow=.3, smile=.25, pucker=e); ex = lambda im, pts: particles(im, j, n, "heart", p, (pts[17][0], pts[17][1])); return compose(j, n, 4 * e, -1, 4 * e, expr, ex)
    if kind == "b":     # WOW
        expr = dict(brow=1.6 * e, mouth=1.05 * e, wide=1.4 * e, smile=-.1 * e)
        def ex(im, pts):
            particles(im, j, n, "star", p, (OUT / 2, OUT * .5)); bs = bubble3d("WOW!", .5 + .55 * smoothstep(p * 2)); im.alpha_composite(bs, (int(OUT * .52), int(OUT * .04)))
        return compose(j, n, 0, 3 * e, 0, expr, ex, scale=1 + .05 * e)
    expr = dict(brow=.8 * e, smile=1.1 * e, mouth=.6 * e)       # heart-eyes grin + confetti
    def ex(im, pts):
        for c in (468, 473):
            hs = heart_sprite(int(11 * SS * (.5 + .7 * e))); im.alpha_composite(hs, (int(pts[c][0] - hs.width / 2), int(pts[c][1] - hs.height / 2)))
        particles(im, j, n, "conf", p, (OUT / 2, OUT * .6))
    return compose(j, n, 3 * math.sin(p * 6), 0, 0, expr, ex)

if __name__ == "__main__":
    f = Face(1, "MeFilter", "A")
    idle_fr = [idle(i) for i in range(NI)]
    for i, im in enumerate(idle_fr): f.save(f"bf{i:02d}", im, lossy=True, q=82)
    f.loop("bf", NI, 8); f.export("3D head from your photo + Snapchat filter (idle loop frame 0)", idle_fr[0].convert("RGBA"))
    seqs = ""
    for nm in "abc":
        fr = [reaction(nm, j) for j in range(12)]
        for j, im in enumerate(fr): f.save(f"r{nm}{j:02d}", im, lossy=True, q=82)
        seqs += N.seq(f"r{nm}", 12, 12)
    f.xml(f'    <PartAnimatedImage x="0" y="0" width="450" height="450" name="react"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" /><AnimatedImages change="TAP">{seqs}</AnimatedImages></PartAnimatedImage>\n')
    # caption-bar time (camera caption), sticker date, steps
    band = canvas(); ImageDraw.Draw(band).rectangle([0, 322, 450, 384], fill=(0, 0, 0, 120)); f.save("band", band); f.img("band"); f.export("Caption bar", band)
    def render(ch):
        cw, chh = 46, 62; im = canvas(cw, chh); d = ImageDraw.Draw(im)
        if ch == ":": d.ellipse([19, 18, 27, 26], fill=(255, 255, 255, 255)); d.ellipse([19, 38, 27, 46], fill=(255, 255, 255, 255)); return im
        sh = canvas(cw, chh); ImageDraw.Draw(sh).text((cw / 2 + 1, chh / 2 + 3), ch, font=font("arlrdbd.ttf", 54), fill=(0, 0, 0, 150), anchor="mm"); im.alpha_composite(blur(sh, 2)); d.text((cw / 2, chh / 2), ch, font=font("arlrdbd.ttf", 54), fill=(255, 255, 255, 255), anchor="mm"); return im
    w, h = cell_sets(f.dr, "t", render, 46, 62); pos = [(128, 322), (168, 322), (240, 322), (280, 322)]; colon = (204, 322); f.xml(time_at("t", w, h, pos, colon=colon, amb=150)); tl = sim_time(f.dr, "t", w, h, pos, colon); f.export("Time (caption bar)", tl)
    pill = canvas(130, 40); ImageDraw.Draw(pill).rounded_rectangle([2, 2, 128, 38], radius=19, fill=(255, 225, 90, 255), outline=(255, 255, 255, 255), width=3); pill = glow(pill.rotate(8, expand=True, resample=Image.BICUBIC), 2, 1); f.save("pill", pill); f.img("pill", 34, 70, pill.width, pill.height)
    f.xml('    <PartText x="36" y="72" width="130" height="38" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="-8" /><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="17" color="#ff3a1560" weight="BOLD"><Template>%s %s %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /><Parameter expression="[MONTH_S]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="120" /></PartText>\n')
    dd = canvas(); dd.alpha_composite(pill, (34, 70)); dd.alpha_composite(text_img("SAT 07 NOV", "arialbd.ttf", 17, (58, 21, 96), canvas_size=(130, 38)).rotate(8, expand=True), (36, 72)); f.export("Date sticker", dd)
    f.text(100, 388, 250, 24, "%s steps  /  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 15, "#ffffffff", "BOLD")
    N.icon("msg", f.dr + "/ic_msg.png", (255, 120, 210), 42); N.icon("bell", f.dr + "/ic_bell.png", (255, 225, 90), 42); f.img("ic_msg", 170, 400, 42, 42, launch="MESSAGE"); f.img("ic_bell", 238, 400, 42, 42, launch="CALENDAR")
    prev = idle_fr[0].convert("RGBA"); [prev.alpha_composite(l) for l in (band, tl, dd)]; print(f.finish(prev))
