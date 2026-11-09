"""A01 Me-Filter v5 - a real PBR 3D character (Mixamo 'Michelle' from the three.js examples: glossy skin/clothes, headphones, mirror shades), rendered with three.js
in headless Chrome with image-based lighting + key/rim lights, over a neon sticker-style backdrop. It waves (rig bones), sways, bounces; tap = 3 reactions
(blown kiss with 3D hearts, WOW cheer with stars, heart-eyes behind the shades + confetti). No photo of the user is used."""
import sys, os, math, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "vrm_render"))
from photo3d import *; from kit import *
import cv2; from grab2 import GLB
SS = 2; OUT = S * SS; DEST_C = np.array([OUT / 2, OUT * .40]); FOCAL = 1100.
src = open(os.path.join(os.path.dirname(__file__), "..", "experiments", "a01_avatar3d.py"), encoding="utf-8").read()
exec(src[src.index("def background(i, n, tint=0):"):src.index("def compose(")])   # bokeh background, particles, 3D hearts, glass bubble
AV = GLB("assets/glb/Michelle.glb")
REST = dict(RightArm=(1.3, 0, 0), LeftArm=(1.3, 0, 0))
CAM = {'dist': 1.95, 'y': .12, 'ly': -.03, 'x': -.12}


def smoothstep(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def pulse(i, a, b, c, d): return smoothstep((i - a) / max(1e-6, b - a)) * (1 - smoothstep((i - c) / max(1e-6, d - c)))
def lerp3(a, b, t): return tuple(a[k] * (1 - t) + b[k] * t for k in range(3))


def arms(rw=0.0, lw=0.0, wave_t=0.0, cheer=0.0, kiss=0.0):
    ra = lerp3(REST['RightArm'], (-.5, 0, -.1), rw); fr = lerp3((0, 0, 0), (-1.5, 0, .5 * math.sin(wave_t * 2 * math.pi * 2.0)), rw)
    la = REST['LeftArm']
    if cheer > 0: ra = lerp3(ra, (-1.2, 0, -.2), cheer); la = lerp3(la, (-1.2, 0, .2), cheer); fr = lerp3(fr, (0, 0, 0), cheer)
    if kiss > 0: ra = lerp3(ra, (-.5, 0, -.1), kiss); fr = lerp3(fr, (-2.0, 0, 0), kiss)
    return dict(RightArm=ra, LeftArm=la, RightForeArm=fr)


def scene(i, n, pose, extras=None, hi=0.0):
    pose = dict(pose); pose["cam"] = CAM; av = AV.frame(**pose); eyes = AV.eyes; mouth = AV.mouth; a = av.split()[3]
    out = background(i, n); sh = Image.new("RGBA", av.size, (10, 0, 30, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(12 * SS)).point(lambda v: int(v * .5))); out.alpha_composite(sh, (8 * SS, 14 * SS))
    outline = Image.new("RGBA", av.size, (255, 255, 255, 0)); outline.putalpha(a.filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(1.2)).point(lambda v: int(v * .85))); out.alpha_composite(outline)
    out.alpha_composite(av)
    if hi > 0: out.alpha_composite(bubble3d("Hi!", .55 + .45 * min(1, hi * 1.6)), (int(OUT * .56), int(OUT * .075 - 5 * SS * math.sin(hi * 6))))
    if extras: extras(out, eyes, mouth)
    return out.resize((S, S), Image.LANCZOS).convert("RGB")


NI = 48


def idle(i):
    t = i / NI; hi = pulse(i, 6, 10, 30, 35); bob = math.sin(4 * math.pi * t)
    pose = dict(yaw=.22 * math.sin(2 * math.pi * t) * (1 - .5 * hi), pitch=.05 * math.sin(4 * math.pi * t + 1) + .03 * hi, roll=.06 * math.sin(2 * math.pi * t + .5) - .1 * hi,
                arms=arms(rw=smoothstep(hi * 1.3), wave_t=(i - 8) / 12.0))
    return scene(i, NI, pose, hi=hi if 6 <= i <= 38 else 0)


def reaction(kind, j, n=12):
    p = j / (n - 1); e = smoothstep(min(1, p * 2.2)) * (1 - smoothstep((p - .8) / .2))
    if kind == "a":     # blown kiss
        pose = dict(arms=arms(kiss=e), roll=.1 * e, yaw=.15 * e, pitch=-.04 * e); ex = lambda im, eyes, mouth: particles(im, j, n, "heart", p, (mouth[0], mouth[1])); return scene(j, n, pose, ex)
    if kind == "b":     # WOW cheer
        pose = dict(arms=arms(cheer=e), pitch=-.12 * e)
        def ex(im, eyes, mouth): particles(im, j, n, "star", p, (OUT / 2, OUT * .42)); im.alpha_composite(bubble3d("WOW!", .5 + .55 * smoothstep(p * 2)), (int(OUT * .52), int(OUT * .07)))
        return scene(j, n, pose, ex)
    pose = dict(arms=arms(), yaw=.2 * math.sin(p * 9), roll=.08 * math.sin(p * 9 + 1))    # heart-eyes behind the shades + confetti
    def ex(im, eyes, mouth):
        for (x, y) in eyes:
            hs = heart_sprite(int(17 * SS * (.5 + .7 * e))); im.alpha_composite(hs, (int(x - hs.width / 2), int(y - hs.height / 2)))
        particles(im, j, n, "conf", p, (OUT / 2, OUT * .5))
    return scene(j, n, pose, ex)


if __name__ == "__main__":
    f = Face(1, "MeFilter", "A")
    idle_fr = [idle(i) for i in range(NI)]
    for i, im in enumerate(idle_fr): f.save(f"bf{i:02d}", im, lossy=True, q=85)
    f.loop("bf", NI, 8); f.export("3D avatar (PBR glTF) + sticker outline + neon halo (idle frame 0)", idle_fr[0].convert("RGBA"))
    seqs = ""
    for nm in "abc":
        fr = [reaction(nm, j) for j in range(12)]
        for j, im in enumerate(fr): f.save(f"r{nm}{j:02d}", im, lossy=True, q=85)
        seqs += N.seq(f"r{nm}", 12, 12)
    AV.close()
    f.xml(f'    <PartAnimatedImage x="0" y="0" width="450" height="450" name="react"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" /><AnimatedImages change="TAP">{seqs}</AnimatedImages></PartAnimatedImage>\n')
    band = canvas(); ImageDraw.Draw(band).rectangle([0, 298, 450, 360], fill=(0, 0, 0, 120)); f.save("band", band); f.img("band"); f.export("Caption bar", band)

    def render(ch):
        cw, chh = 46, 62; im = canvas(cw, chh); d = ImageDraw.Draw(im)
        if ch == ":": d.ellipse([19, 18, 27, 26], fill=(255, 255, 255, 255)); d.ellipse([19, 38, 27, 46], fill=(255, 255, 255, 255)); return im
        sh = canvas(cw, chh); ImageDraw.Draw(sh).text((cw / 2 + 1, chh / 2 + 3), ch, font=font("arlrdbd.ttf", 54), fill=(0, 0, 0, 150), anchor="mm"); im.alpha_composite(blur(sh, 2)); d.text((cw / 2, chh / 2), ch, font=font("arlrdbd.ttf", 54), fill=(255, 255, 255, 255), anchor="mm"); return im
    w, h = cell_sets(f.dr, "t", render, 46, 62); pos = [(128, 298), (168, 298), (240, 298), (280, 298)]; colon = (204, 298); f.xml(time_at("t", w, h, pos, colon=colon, amb=150)); tl = sim_time(f.dr, "t", w, h, pos, colon); f.export("Time (caption bar)", tl)
    pill = canvas(130, 40); ImageDraw.Draw(pill).rounded_rectangle([2, 2, 128, 38], radius=19, fill=(255, 225, 90, 255), outline=(255, 255, 255, 255), width=3); pill = glow(pill.rotate(8, expand=True, resample=Image.BICUBIC), 2, 1); f.save("pill", pill); f.img("pill", 88, 104, pill.width, pill.height)
    f.xml('    <PartText x="90" y="106" width="130" height="38" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="-8" /><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="17" color="#ff3a1560" weight="BOLD"><Template>%s %s %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /><Parameter expression="[MONTH_S]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="120" /></PartText>\n')
    dd = canvas(); dd.alpha_composite(pill, (88, 104)); dd.alpha_composite(text_img("SAT 07 NOV", "arialbd.ttf", 17, (58, 21, 96), canvas_size=(130, 38)).rotate(8, expand=True), (90, 106)); f.export("Date sticker", dd)
    f.text(100, 355, 250, 20, "%s steps  /  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 14, "#ffffffff", "BOLD")
    N.icon("msg", f.dr + "/ic_msg.png", (255, 120, 210), 42); N.icon("bell", f.dr + "/ic_bell.png", (255, 225, 90), 42); f.img("ic_msg", 174, 370, 32, 32, launch="MESSAGE"); f.img("ic_bell", 244, 370, 32, 32, launch="CALENDAR")
    prev = idle_fr[0].convert("RGBA"); [prev.alpha_composite(l) for l in (band, tl, dd)]; print(f.finish(prev))
