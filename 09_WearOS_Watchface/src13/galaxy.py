"""N06 GALAXY: user's own galaxy image (Loktrishal-Galaxy-DP.jpg) as a living 3D space. Personal project, WFF v2.
Idle: orbiting star-dust layers (different speeds/directions), wrist-tilt parallax (Gyro), planet-dot seconds orbit.
Tap A: crack -> galaxy SHATTERS into shards that fly toward the viewer, hyperspace tunnel, galaxy re-forms.
Tap B: warp FLIGHT into the galaxy (3D star streaks + endless zoom-in loop), ends on the exact idle image.
Usage: python galaxy.py [preview]"""
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import fx, nfaces as N
SRC = r"C:/Users/Lohith k/Downloads/Loktrishal-Galaxy-DP.jpg"; S = 450; C = S / 2; rng = np.random.default_rng(11)
sm = lambda x: x * x * (3 - 2 * x)

def base_img():  # the user's picture, circular soft-vignette so the black edge is clean on the round screen
    im = Image.open(SRC).convert("RGB").resize((S, S), Image.LANCZOS); yy, xx = np.mgrid[0:S, 0:S]; r = np.hypot(xx - C, yy - C) / C
    k = np.clip((1.0 - r) / .12, 0, 1)[..., None]; return Image.fromarray((np.asarray(im, "float32") * k).astype("uint8"))
def glow(im, rad, n=1):
    g = im.filter(ImageFilter.GaussianBlur(rad))
    for _ in range(n): im.alpha_composite(g)
    return im
STAR_COL = [(255, 255, 255), (190, 215, 255), (255, 236, 200), (210, 190, 255), (200, 245, 255)]

# ---------- idle: orbiting dust following log-spiral arms (alpha PNG, rotates by transform) ----------
def dust_layer(path, n, seed, rmax=215, size=(1.2, 2.4), arms=2, twist=3.4, alpha=210, cols=STAR_COL):
    r_ = np.random.default_rng(seed); im = Image.new("RGBA", (S * 3, S * 3), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for _ in range(n):
        r = rmax * r_.random() ** .75; a = (r_.integers(arms) / arms) * 2 * math.pi + twist * math.log(1 + r / 40) + r_.normal(0, .26 + .5 * (1 - r / rmax) * .3)
        x, y = C + r * math.cos(a), C + r * math.sin(a); s = r_.uniform(*size) * (1.4 if r_.random() < .06 else 1); c = cols[r_.integers(len(cols))]; al = int(alpha * r_.uniform(.45, 1))
        d.ellipse([(x - s) * 3, (y - s) * 3, (x + s) * 3, (y + s) * 3], fill=c + (al,))
    big = im.crop((0, 0, S * 3, S * 3)); a_ = big.split()[3]; hl = big.filter(ImageFilter.GaussianBlur(3)); hl.putalpha(hl.split()[3].point(lambda v: v // 2)); out = hl; out.alpha_composite(big); out.crop((0, 0, S * 3, S * 3)).resize((S, S), Image.LANCZOS).save(path)

def planet(path, col, r=6, tail=70):  # a glowing dot at 12 o'clock on the rim + comet tail trailing counter-clockwise
    sc = 3; im = Image.new("RGBA", (S * sc, S * sc), (0, 0, 0, 0)); d = ImageDraw.Draw(im); R = (C - 14) * sc
    for k in range(tail):
        t = k / tail; a = -math.radians(t * 38) - math.pi / 2; x, y = C * sc + R * math.cos(a), C * sc + R * math.sin(a); s = (r * (1 - t * .75)) * sc
        d.ellipse([x - s, y - s, x + s, y + s], fill=col + (int(235 * (1 - t) ** 1.7),))
    im = glow(im, 5 * sc, 2); d = ImageDraw.Draw(im); d.ellipse([C * sc - r * sc * .8, C * sc - R - r * sc * .8, C * sc + r * sc * .8, C * sc - R + r * sc * .8], fill=(255, 255, 255, 255)); im.resize((S, S), Image.LANCZOS).save(path)

def dim_plate(path):  # soft dark pad behind the time so it reads over the bright arms
    yy, xx = np.mgrid[0:S, 0:S].astype("float32"); r = np.hypot((xx - C) / 150, (yy - 312) / 62); a = np.clip(1 - r, 0, 1) ** .8 * .72
    Image.fromarray(np.dstack([np.zeros((S, S, 3), "uint8"), (a * 255).astype("uint8")]), "RGBA").save(path)

# ---------- tap clips ----------
def stars3d(n, seed):  # (x, y, z0, hue) 3D star field inside a cylinder around the camera axis
    r_ = np.random.default_rng(seed); ang = r_.random(n) * 2 * np.pi; rad = np.sqrt(r_.random(n)) * 1.0 + .03
    return np.c_[np.cos(ang) * rad, np.sin(ang) * rad, r_.random(n) * .95 + .05, r_.integers(len(STAR_COL), size=n)]
def streaks(im, st, zt, dz, strength=1.0, f=210):
    """draw every star as a streak from its projection at z+dz to z (perspective: screen = f*x/z)"""
    d = ImageDraw.Draw(im, "RGBA")
    for x, y, z0, h in st:
        z = (z0 - zt) % 1.0 + .02; z2 = min(z + dz, 1.6); p = (C + f * x / z * .32, C + f * y / z * .32); q = (C + f * x / z2 * .32, C + f * y / z2 * .32)
        if not (-40 < p[0] < S + 40 and -40 < p[1] < S + 40): continue
        near = 1 - min(1, z); w = .7 + 1.5 * near ** 1.6; c = tuple(int(v * .45 + 255 * .55) for v in STAR_COL[int(h)]); a = int(255 * min(1, strength * (.2 + near * 1.0)))
        m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)  # taper: faint tail, brighter head
        d.line([q, m], fill=c + (a // 4,), width=max(1, round(w * .6))); d.line([m, p], fill=c + (a,), width=max(1, round(w)))
        if near > .6: d.ellipse([p[0] - w * .9, p[1] - w * .9, p[0] + w * .9, p[1] + w * .9], fill=(255, 255, 255, a))
    return im

def lum(rgb, a):  # picture -> RGBA whose alpha is its own brightness, so black is see-through
    g = rgb.convert('RGBA'); g.putalpha(Image.fromarray((np.asarray(rgb.convert('RGB'), 'float32').max(2) * 1.25).clip(0, 255).astype('uint8')).point(lambda v: v * a // 255)); return g

def shard_cells(k, seed):  # polygon-ish cells: voronoi labels on a 450 grid around random seeds (denser near the centre = cracks start there)
    r_ = np.random.default_rng(seed); pts = [(C, C)]
    for i in range(k):
        a = r_.random() * 2 * np.pi; rr = (r_.random() ** 1.15) * 235; pts.append((C + rr * math.cos(a), C + rr * math.sin(a)))
    pts = np.array(pts); yy, xx = np.mgrid[0:S, 0:S]; dist = np.stack([(xx - px) ** 2 + (yy - py) ** 2 for px, py in pts]); return pts, dist.argmin(0)

def clip_shatter(base, dr, n=40):
    pts, lab = shard_cells(30, 4); k = len(pts); b = np.asarray(base, "uint8"); st = stars3d(190, 2); out = []
    # per-shard motion: direction away from the centre, spin and an approach-the-camera scale
    mov = []
    for i, (px, py) in enumerate(pts):
        v = np.array([px - C, py - C]); L = np.hypot(*v) + 1e-3; v = v / L if L > 6 else np.array([math.cos(i), math.sin(i)])
        mov.append((v, rng.uniform(-70, 70), rng.uniform(.9, 1.6)))
    cracks = []
    for i in range(1, k):  # crack lines = the shard borders nearest the centre, as a set of radial jagged lines
        a = math.atan2(pts[i][1] - C, pts[i][0] - C); cracks.append((a, rng.uniform(.5, 1)))
    for f in range(n):
        t = f / (n - 1); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        t_crack = sm(min(1, t / .16)); t_burst = max(0, (t - .16) / .5); t_back = max(0, (t - .70) / .30)
        if t < .16:  # hairline cracks spreading from the touch point, bright white-cyan
            for a, L in cracks:
                P0 = (C, C); length = 230 * L * t_crack; pts_l = [P0]; aa = a
                for j in range(1, 7):
                    aa += math.sin(j * 7 + a * 5) * .13; q = (C + length * j / 6 * math.cos(aa), C + length * j / 6 * math.sin(aa)); pts_l.append(q)
                d.line(pts_l, fill=(220, 245, 255, int(255 * (1 - t_crack * .2))), width=2)
            im = glow(im, 3, 1); ImageDraw.Draw(im).ellipse([C - 9, C - 9, C + 9, C + 9], fill=(255, 255, 255, 255)); im = glow(im, 8, 1)
        else:
            canvas = Image.new("RGBA", (S, S), (0, 0, 0, 255 if t_back < 1 else 0)); canvas = streaks(canvas, st, t * 2.4, .05 + .22 * math.sin(math.pi * min(1, t_burst)) * (1 - t_back), strength=1 - t_back * .8) if t_back < 1 else canvas
            canvas = glow(canvas, 2, 1)
            for i in range(k):  # draw each shard as the texture of the galaxy masked to its cell, then moved
                m = (lab == i); ys, xs = np.nonzero(m)
                if len(xs) < 20: continue
                x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
                sh = Image.fromarray(np.dstack([b[y0:y1, x0:x1], (m[y0:y1, x0:x1] * 255).astype("uint8")]), "RGBA")
                v, spin, sc_end = mov[i]; e = sm(min(1, t_burst)); e2 = e * (1 - t_back) if t_back > 0 else e
                dist = 330 * e2 * (.5 + .7 * (sc_end - .9)); sc = 1 + (sc_end - 1) * 1.8 * e2; al = int(255 * (1 - sm(min(1, max(0, (t_burst - .15) / .55)))) if t_back == 0 else 0)
                if al <= 2: continue
                sh = sh.rotate(spin * e2, expand=True, resample=Image.BICUBIC); sh = sh.resize((max(2, round(sh.width * sc)), max(2, round(sh.height * sc))), Image.BICUBIC)
                sh.putalpha(sh.split()[3].point(lambda v_: v_ * al // 255)); cx = (x0 + x1) / 2 + v[0] * dist; cy = (y0 + y1) / 2 + v[1] * dist; canvas.paste(sh, (round(cx - sh.width / 2), round(cy - sh.height / 2)), sh)
            if t_back > 0:  # galaxy flies in from the far end of the tunnel and settles exactly on the idle picture
                e3 = sm(t_back); sc = .35 + .65 * e3; g = lum(base.resize((round(S * sc), round(S * sc)), Image.LANCZOS), int(255 * min(1, e3 * 1.6)))
                canvas.alpha_composite(g, (max(0, round(C - g.width / 2)), max(0, round(C - g.height / 2)))) if g.width <= S else None
            fl = max(0, 1 - abs(t - .17) / .05)  # white flash at the break
            if fl > 0: canvas.alpha_composite(glow(Image.new("RGBA", (S, S), (255, 255, 255, int(150 * fl))), 30))
            if t_back > .85:  # last frames: dissolve to transparent so the live idle layers take over without a cut
                canvas.putalpha(canvas.split()[3].point(lambda v_: int(v_ * (1 - (t_back - .85) / .15))));
            im = canvas
        out.append(im)
    for i, im in enumerate(out): im.save(f"{dr}/sa{i:02d}.webp", quality=82, method=4)
    return out

def clip_flight(base, dr, n=44):
    st = stars3d(340, 7); out = []
    for f in range(n):
        t = f / (n - 1); im = Image.new("RGBA", (S, S), (0, 0, 0, 0)); acc = sm(min(1, t / .55)) * (1 - sm(max(0, (t - .72) / .28)))
        # 3D dive: two copies of the galaxy picture sweep toward the viewer; the newer one arrives from the centre
        for ph, base_s in ((t * 1.15, 1.0), (t * 1.15 - .5, 1.0)):
            ph = ph % 1.0 if ph >= 0 else ph + 1; sc = .25 + 3.2 * sm(ph) ; a = int(255 * math.sin(math.pi * ph) ** .9 * (.55 * acc + .0))
            if sc < 3.6 and a > 4 and f < n - 6:
                s = round(S * sc); g = lum(base.resize((s, s), Image.BILINEAR), a); l, tt = round(C - s / 2), round(C - s / 2)
                tmp = Image.new("RGBA", (S, S), (0, 0, 0, 0)); tmp.paste(g, (l, tt)); im.alpha_composite(tmp)
        im = streaks(im, st, t * 3.2, .03 + .34 * acc, strength=min(1, acc * 1.4 + .15 * (1 - t))); im = glow(im, 2, 1)
        if t > .72:  # settle: bright tide recedes, original galaxy image re-forms and then fades into the live layers
            e = sm((t - .72) / .28); g = base.convert("RGBA"); g.putalpha(g.split()[3].point(lambda v: int(v * min(1, e * 1.4) * (1 - max(0, (e - .8) / .2)))))
            im.alpha_composite(g)
        out.append(im)
    for i, im in enumerate(out): im.save(f"{dr}/sb{i:02d}.webp", quality=82, method=4)
    return out

# ---------- face ----------
def build():
    wd, res, dr = N.start("galaxy"); base = base_img(); base.save(dr + "/gal.png")
    # ghost copy of the picture that turns slowly (infinite revolution under the still picture)
    Image.eval(base, lambda v: v).convert("RGB").save(dr + "/ghost.png")
    dust_layer(dr + "/d1.png", 520, 1, 215, (.55, 1.0), 2, 3.4, 190); dust_layer(dr + "/d2.png", 340, 2, 200, (.6, 1.2), 3, 2.6, 190); dust_layer(dr + "/d3.png", 170, 3, 225, (.8, 1.5), 2, 4.2, 220)
    planet(dr + "/pl_s.png", (120, 230, 255)); planet(dr + "/pl_m.png", (255, 205, 120), r=7, tail=40)
    dim_plate(dr + "/dim.png"); N.icon("msg", dr + "/ic_msg.png", (150, 220, 255), 44); N.icon("bell", dr + "/ic_bell.png", (255, 200, 140), 44)
    clip_shatter(base, dr, 40); clip_flight(base, dr, 44)
    dw, dh = fx.digit_set(dr, "t", "Candara.ttf", 88, (255, 255, 255), glow=2.4, glow_col=(130, 170, 255))
    G = lambda k: f'<Gyro x="clamp([ACCELEROMETER_ANGLE_X],-30,30)*{k}" y="clamp([ACCELEROMETER_ANGLE_Y],-30,30)*{-k}" />'
    def layer(name, spd, k, alpha=None):
        tr = f'<Transform target="angle" value={fx.A(f"(({N.TSEC}*{spd})%360)")} />'; al = f' alpha="{alpha}"' if alpha is not None else ""
        return f'    <PartImage x="0" y="0" width="450" height="450" pivotX=".5" pivotY=".5"{al}><Image resource="{name}" />{tr}{G(k)}</PartImage>\n'
    live = ('    <PartImage x="0" y="0" width="450" height="450"><Image resource="gal" />' + G(.08) + '</PartImage>\n'
            + layer("ghost", 1.5, .04, alpha=70) + layer("d1", 2.4, .18) + layer("d2", -3.6, .3) + layer("d3", 5.2, .5))
    body = f'    <Group x="0" y="0" width="450" height="450" name="space">\n{live}      <Variant mode="AMBIENT" target="alpha" value="0" />\n    </Group>\n'
    body += f'    <PartImage x="0" y="0" width="450" height="450" alpha="0"><Image resource="gal" /><Variant mode="AMBIENT" target="alpha" value="55" /></PartImage>\n'
    # planets: seconds & minutes orbit the rim
    body += (f'    <Group x="0" y="0" width="450" height="450" name="orbits">\n'
             f'      <PartImage x="0" y="0" width="450" height="450" pivotX=".5" pivotY=".5"><Image resource="pl_s" /><Transform target="angle" value={fx.A("[SECOND]*6 + [SECOND_MILLISECOND]*.006")} /></PartImage>\n'
             f'      <PartImage x="0" y="0" width="450" height="450" pivotX=".5" pivotY=".5"><Image resource="pl_m" /><Transform target="angle" value={fx.A("[MINUTE]*6 + [SECOND]*.1")} /></PartImage>\n'
             f'      <Variant mode="AMBIENT" target="alpha" value="0" />\n    </Group>\n')
    react = N.seq("sa", 40, 20, "sa00") + N.seq("sb", 44, 20, "sb00")
    body += f'    <PartAnimatedImage x="0" y="0" width="450" height="450" name="react"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" /><AnimatedImages change="TAP">{react}</AnimatedImages></PartAnimatedImage>\n'
    body += N.pimg("dim", 0, 0, 450, 450) + fx.time_parts("t", dw, dh, 225, 312, gap=-24, amb=170)
    body += fx.text(75, 52, 300, 28, "%s  %s  %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]", "[MONTH_S]"], 19, "#ffdbe8ff", "BOLD")
    body += fx.text(75, 84, 300, 24, "%s steps  /  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 14, "#ff9fc4ff")
    body += N.pimg("ic_msg", 150, 388, 44, 44, launch="MESSAGE") + N.pimg("ic_bell", 256, 388, 44, 44, launch="CALENDAR")
    return N.finish(wd, res, dr, 6, "Galaxy Warp", body, Image.open(dr + "/gal.png"))

if __name__ == "__main__":
    print(build())
