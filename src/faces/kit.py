"""KIT for the v2 watch faces (R01-R12 rebuilt, A01-A03 new). Personal project, WFF v2 (Wear OS 4/5, minSdk 34).
RULES: every pixel is drawn by code (numpy / PIL). NO AI-generated images, no photos, no third-party art.
Build with:  f = Face(1, "RainWindow");  ...  f.finish(preview_image)   -> APK in build/apks/, export layers in build/export/R01_RainWindow/
Coordinates: watch canvas is 450x450, centre (225,225). Round display: keep important things inside radius ~205.
"""
import os, sys, math, shutil, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "engine"))
import fx, wfpack as P, nfaces as N
S = 450; C = 225; A = fx.A; ROOT = P.ROOT; FONTS = fx.FONTS
TSEC = N.TSEC                       # seconds into the current hour: use  (TSEC*deg_per_s)%360  for endless rotations
HOUR_ANG = "(([HOUR_0_23]%12)*30+[MINUTE]*0.5)"; MIN_ANG = "([MINUTE]*6+[SECOND]*0.1)"; SEC_ANG = "([SECOND]*6+[SECOND_MILLISECOND]*0.006)"
OUT_APK = os.path.join(ROOT, "build/apks"); OUT_EXP = os.path.join(ROOT, "build/export")
rng = np.random.default_rng(1)

# ---------------- small drawing helpers ----------------
def canvas(w=S, h=S, col=(0, 0, 0, 0)): return Image.new("RGBA", (w, h), col)
def blur(im, r): return im.filter(ImageFilter.GaussianBlur(r))
def glow(im, r, k=1):
    """add a soft halo behind the drawn pixels (blur only the alpha-weighted colour)"""
    g = im.filter(ImageFilter.GaussianBlur(r))
    for _ in range(k): im.alpha_composite(g)
    return im
def over(base, top, xy=(0, 0)): base.alpha_composite(top, xy); return base
def grad(w, h, stops, vertical=True):
    """linear gradient image. stops = [(pos0..1, (r,g,b[,a])), ...]"""
    n = h if vertical else w; t = np.linspace(0, 1, n); ch = []
    for k in range(4): ch.append(np.interp(t, [p for p, _ in stops], [(c + (255,))[k] if len(c) == 3 else c[k] for _, c in stops]))
    a = np.stack(ch, -1).astype("uint8"); a = np.repeat(a[:, None, :], w, 1) if vertical else np.repeat(a[None, :, :], h, 0)
    return Image.fromarray(a, "RGBA")
def radial(w, h, cx, cy, r, stops):
    yy, xx = np.mgrid[0:h, 0:w].astype("float32"); d = np.clip(np.hypot(xx - cx, yy - cy) / r, 0, 1); ch = [np.interp(d, [p for p, _ in stops], [(c + (255,))[k] if len(c) == 3 else c[k] for _, c in stops]) for k in range(4)]
    return Image.fromarray(np.stack(ch, -1).astype("uint8"), "RGBA")
def noise(w, h, scale, seed=0, octaves=4):
    """fractal value noise in 0..1 (float32 h x w)"""
    r = np.random.default_rng(seed); out = np.zeros((h, w), "float32"); amp = 1; tot = 0
    for o in range(octaves):
        gw, gh = max(2, int(w / scale * 2 ** o) + 2), max(2, int(h / scale * 2 ** o) + 2); g = r.random((gh, gw)).astype("float32")
        im = Image.fromarray((g * 255).astype("uint8")).resize((w, h), Image.BICUBIC); out += np.asarray(im, "float32") / 255 * amp; tot += amp; amp *= .5
    return out / tot
def circle_mask(size=S, r=None, feather=2):
    yy, xx = np.mgrid[0:size, 0:size].astype("float32"); r = r or size / 2; return Image.fromarray((np.clip((r - np.hypot(xx - size / 2, yy - size / 2)) / feather, 0, 1) * 255).astype("uint8"))
def font(name, size): return ImageFont.truetype(FONTS + name, size)
def text_img(txt, fontname, size, col, glow_r=0, glow_col=None, stroke=0, canvas_size=None, anchor="mm", xy=None):
    """render text to a transparent layer (used for export previews and sprites)"""
    im = canvas(*(canvas_size or (S, S))); d = ImageDraw.Draw(im); f = font(fontname, size); xy = xy or (im.width / 2, im.height / 2)
    d.text(xy, txt, font=f, fill=tuple(col) + (255,), anchor=anchor, stroke_width=stroke, stroke_fill=tuple(col) + (255,))
    if glow_r: g = Image.composite(Image.new("RGBA", im.size, tuple(glow_col or col) + (255,)), canvas(*im.size), im.split()[3]).filter(ImageFilter.GaussianBlur(glow_r)); g.alpha_composite(g); g.alpha_composite(im); im = g
    return im
def hand(kind="line", length=150, width=8, col=(255, 255, 255), tail=0, glow_r=0, hub=0):
    """hand sprite on a 450 canvas pointing to 12 o'clock around the centre (rotate with Transform angle, pivot .5/.5).
    kind: line | taper | dot | lance"""
    k = 3; im = Image.new("RGBA", (S * k, S * k), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = tuple(col) + (255,); cx = cy = S * k / 2
    if kind == "line": d.rounded_rectangle([cx - width * k / 2, cy - length * k, cx + width * k / 2, cy + tail * k], radius=width * k / 2, fill=c)
    elif kind == "taper": d.polygon([(cx - width * k / 2, cy + tail * k), (cx + width * k / 2, cy + tail * k), (cx + width * k / 5, cy - length * k), (cx - width * k / 5, cy - length * k)], fill=c)
    elif kind == "dot": d.ellipse([cx - width * k, cy - length * k - width * k, cx + width * k, cy - length * k + width * k], fill=c)
    elif kind == "lance": d.polygon([(cx - width * k / 2, cy), (cx, cy - length * k), (cx + width * k / 2, cy), (cx, cy + tail * k)], fill=c)
    if hub: d.ellipse([cx - hub * k, cy - hub * k, cx + hub * k, cy + hub * k], fill=c)
    im = im.resize((S, S), Image.LANCZOS); return glow(im, glow_r) if glow_r else im
def cell_sets(dr, tag, render, w, h):
    """10 digit PNGs + colon from render(ch) -> RGBA (w x h)"""
    for d in "0123456789:":
        im = render(d); assert im.size == (w, h), (im.size, w, h); im.save(os.path.join(dr, f"{tag}{'c' if d == ':' else d}.png"))
    return w, h
def time_at(tag, w, h, pos, colon=None, amb=140, h24=True, lead_zero=True):
    """time as 4 digit slots at ANY positions (list of 4 (x,y) top-left) - stacked / vertical / diagonal layouts are all possible.
    colon=(x,y) adds a blinking colon sprite. amb = alpha in ambient (dim) mode."""
    hr = "[HOUR_0_23]" if h24 else "[HOUR_1_12]"; ex = [f"floor({hr}/10)", f"{hr}%10", "floor([MINUTE]/10)", "[MINUTE]%10"]; xml = ""
    for i, (x, y) in enumerate(pos):
        for d in range(10):
            if i == 0 and d == 0 and not lead_zero: continue
            xml += f'    <PartImage x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}" alpha="0"><Image resource="{tag}{d}" /><Transform target="alpha" value={A(f"({ex[i]} == {d}) ? 255 : 0")} /></PartImage>\n'
    if colon: xml += f'    <PartImage x="{colon[0]:.0f}" y="{colon[1]:.0f}" width="{w}" height="{h}"><Image resource="{tag}c" /><Transform target="alpha" value={A("([SECOND_MILLISECOND] < 600) ? 255 : 110")} /></PartImage>\n'
    return f'    <Group x="0" y="0" width="450" height="450" name="time_{tag}">\n{xml}      <Variant mode="AMBIENT" target="alpha" value="{amb}" />\n    </Group>\n'
def two_digit_at(tag, w, h, pos, expr, amb=0):
    """a 2-digit live number (e.g. seconds) built from the same digit sprites; expr is a WFF expression giving 0..99"""
    xml = ""
    for i, (x, y) in enumerate(pos):
        e = f"floor(({expr})/10)" if i == 0 else f"({expr})%10"
        for d in range(10): xml += f'    <PartImage x="{x:.0f}" y="{y:.0f}" width="{w}" height="{h}" alpha="0"><Image resource="{tag}{d}" /><Transform target="alpha" value={A(f"({e} == {d}) ? 255 : 0")} /></PartImage>\n'
    return f'    <Group x="0" y="0" width="450" height="450">\n{xml}      <Variant mode="AMBIENT" target="alpha" value="{amb}" />\n    </Group>\n'
def arc(x, y, w, h, start, end_expr, color, thick=8, cap="ROUND", direction="CLOCKWISE", amb=0, track=None):
    """native progress arc (PartDraw). end_expr = WFF expression for the END angle in degrees (start..start+360), e.g. steps ring:
    f'{start}+360*min(1,[STEP_COUNT]/[STEP_GOAL])'.  track=colour of the faint full ring behind it."""
    xml = ""
    if track: xml += f'      <Arc centerX="{x + w / 2}" centerY="{y + h / 2}" width="{w}" height="{h}" startAngle="{start}" endAngle="{start + 359.9}" direction="{direction}"><Stroke thickness="{thick}" color="{track}" cap="{cap}" /></Arc>\n'
    xml += f'      <Arc centerX="{x + w / 2}" centerY="{y + h / 2}" width="{w}" height="{h}" startAngle="{start}" endAngle="{start + 1}" direction="{direction}"><Transform target="endAngle" value={A(end_expr)} /><Stroke thickness="{thick}" color="{color}" cap="{cap}" /></Arc>\n'
    return f'    <PartDraw x="0" y="0" width="450" height="450">\n{xml}      <Variant mode="AMBIENT" target="alpha" value="{amb}" />\n    </PartDraw>\n'

class Face:
    """one watch face: collects resources + xml, then packages the APK and an export folder (layers for PSD/Figma)."""
    def __init__(self, num, name, series="R"):
        self.num, self.name, self.series = num, name, series; self.tag = f"{series.lower()}{num:02d}"; self.id = f"{series}{num:02d}_{name}"
        self.wd, self.res, self.dr = N.start("v2_" + self.tag); self.body = ""; self.layers = []; self.fx = None
    def save(self, resname, im, lossy=False, q=88):
        """save an image resource into the face (png, or webp for big/opaque frames)"""
        if lossy: im.save(f"{self.dr}/{resname}.webp", quality=q, method=4)
        else: im.save(f"{self.dr}/{resname}.png", optimize=True)
        return resname
    def img(self, resname, x=0, y=0, w=450, h=450, **kw): self.body += N.pimg(resname, x, y, w, h, **kw)
    def xml(self, s): self.body += s
    def loop(self, prefix, n, fps, x=0, y=0, w=450, h=450):
        """endless animation: frames prefix00..prefix{n-1} (png/webp resources already saved)"""
        self.body += f'    <PartAnimatedImage x="{x}" y="{y}" width="{w}" height="{h}"><AnimationController play="ON_VISIBLE" repeat="TRUE" /><SequenceImages frameRate="{fps}" thumbnail="{prefix}00">' + "".join(f'<Image resource="{prefix}{i:02d}" />' for i in range(n)) + '</SequenceImages></PartAnimatedImage>\n'
    def tap(self, prefix, n, fps, x=0, y=0, w=450, h=450): self.body += N.tap_anim(prefix, n, fps, x, y, w, h)
    def rot(self, resname, expr, x=0, y=0, w=450, h=450, pivot=(.5, .5), **kw): self.body += N.pimg(resname, x, y, w, h, tr=[("angle", expr)], pivot=pivot, **kw)
    def text(self, *a, **k): self.body += fx.text(*a, **k)
    def export(self, name, im, xy=(0, 0)): self.layers.append((name, im.convert("RGBA"), xy))   # a layer for the PSD/Figma export, bottom -> top order
    def finish(self, preview, label=None):
        os.makedirs(OUT_APK, exist_ok=True); preview = preview.convert("RGB").resize((450, 450))
        apk = N.finish(self.wd, self.res, self.dr, 0, "x", self.body, preview) if False else self._finish(preview, label)
        self._export(preview); return apk
    def tap_fx(self, idx):
        """soft touch effect from engine/touch_fx2.py (idx = 1..12, the theme number). NOT used for R01 and R10 (removed on request)."""
        self.fx = idx
    def _finish(self, preview, label):
        if self.fx:
            import touch_fx2 as T2
            for k, t in enumerate(T2.T()): T2.frame(self.fx, t).save(f"{self.dr}/tp{k:02d}.webp", quality=90, method=4)
            self.body += f'    <PartAnimatedImage x="0" y="0" width="450" height="450" name="tap_fx"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" /><SequenceImages frameRate="{T2.FPS_FX}" thumbnail="tp00">' + "".join(f'<Image resource="tp{k:02d}" />' for k in range(T2.NF)) + '</SequenceImages></PartAnimatedImage>' + chr(10)
        import re
        # tappable icons: the visual stays where it is, but its Launch moves to an almost invisible hit-target ABOVE the full-screen tap-effect layer (which would swallow the tap)
        pat = re.compile(r'    <PartImage x="(\d+)" y="(\d+)" width="(\d+)" height="(\d+)"([^>]*)>(<Image [^>]*/>)((?:<Transform [^>]*/>)*)<Launch target="([^"]*)" /></PartImage>\n')
        hits = ''
        for m_ in list(pat.finditer(self.body)):
            x_, y_, w_, h_, at_, im_, tr_, tg_ = m_.groups(); hits += f'    <PartImage x="{x_}" y="{y_}" width="{w_}" height="{h_}" alpha="2"><Image resource="hit_px" /><Launch target="{tg_}" /></PartImage>\n'
            self.body = self.body.replace(m_.group(0), f'    <PartImage x="{x_}" y="{y_}" width="{w_}" height="{h_}"{at_}>{im_}{tr_}</PartImage>\n', 1)
        if hits:
            Image.new('RGBA', (8, 8), (255, 255, 255, 255)).save(f'{self.dr}/hit_px.png'); self.body += hits
        self.body = re.sub(r'<Group(?=[ >])(?![^>]*width=)', '<Group x="0" y="0" width="450" height="450"', self.body)   # Group needs a size or it clips its children
        preview.save(self.dr + "/preview.png")
        open(self.res + "/raw/watchface.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="utf-8"?>\n<WatchFace width="450" height="450">\n  <Metadata key="PREVIEW_TIME" value="10:08:32" />\n  <Scene backgroundColor="#ff000000">\n{self.body}  </Scene>\n</WatchFace>\n')
        return P.package(self.wd, f"com.nightglass.{self.tag}v2", label or f"{self.series}{self.num:02d} {self.name}", os.path.join(OUT_APK, self.id + ".apk"), 2, 34)
    def _export(self, preview):
        d = os.path.join(OUT_EXP, self.id); shutil.rmtree(d, ignore_errors=True); os.makedirs(d + "/layers"); meta = []
        for i, (n, im, xy) in enumerate(self.layers):
            fn = f"{i:02d}_{n.replace(' ', '_')}.png"; im.save(f"{d}/layers/{fn}"); meta.append({"name": n, "file": "layers/" + fn, "x": xy[0], "y": xy[1], "w": im.width, "h": im.height})
        preview.save(d + "/preview.png"); json.dump({"id": self.id, "size": [S, S], "layers": meta, "note": "personal project"}, open(d + "/layers.json", "w"), indent=1)

def sim_time(dr, tag, w, h, pos, colon, hhmm="1008"):
    """compose the digit sprites at the given positions -> RGBA layer (for previews/export)"""
    im = canvas()
    for i, (x, y) in enumerate(pos): im.alpha_composite(Image.open(f"{dr}/{tag}{hhmm[i]}.png").convert("RGBA"), (int(x), int(y)))
    if colon: im.alpha_composite(Image.open(f"{dr}/{tag}c.png").convert("RGBA"), (int(colon[0]), int(colon[1])))
    return im
