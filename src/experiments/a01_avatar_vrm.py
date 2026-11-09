"""A01 Me-Filter v4 - a REAL 3D avatar (VRoid Studio sample 'Base_Male', CC0, VRM) rendered with three.js + three-vrm in headless Chrome, Snapchat-sticker style:
white sticker outline + drop shadow, neon halo, glass 'Hi!' bubble. It really waves (rig bones), blinks, smiles; tap = 3 reactions (wink+kiss hearts, WOW, heart-eyes grin).
No photo of the user is used."""
import sys, os, math, warnings; warnings.filterwarnings("ignore"); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "realistic")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "realistic", "vrm_render"))
from photo3d import *; from kit import *
import cv2; from grab import Avatar
SS = 2; OUT = S * SS; DEST_C = np.array([OUT / 2, OUT * .47]); FOCAL = 1100.
src = open(os.path.join(os.path.dirname(__file__), "a01_avatar3d.py"), encoding="utf-8").read()
exec(src[src.index("def background(i, n, tint=0):"):src.index("def compose(")])   # reuse bokeh background, particles, 3D hearts, glass bubble
MODEL = sys.argv[1] if len(sys.argv) > 1 else "assets/vrm/base_male/Base_Male.vrm"
AV = Avatar(MODEL)


def smoothstep(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def pulse(i, a, b, c, d): return smoothstep((i - a) / max(1e-6, b - a)) * (1 - smoothstep((i - c) / max(1e-6, d - c)))


CAM = dict(dist=1.02, x=-.03, y=-.02, ly=-.005)


def scene(i, n, pose, extras=None, hi=0.0):
    pose = dict(pose); pose["cam"] = CAM; av = AV.frame(**pose); eyes = AV.eyes; a = av.split()[3]
    out = background(i, n); sh = Image.new("RGBA", av.size, (10, 0, 30, 0)); sh.putalpha(a.filter(ImageFilter.GaussianBlur(12 * SS)).point(lambda v: int(v * .5))); out.alpha_composite(sh, (8 * SS, 14 * SS))
    outline = Image.new("RGBA", av.size, (255, 255, 255, 0)); outline.putalpha(a.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(1.2))); out.alpha_composite(outline)   # sticker outline
    out.alpha_composite(av)
    if hi > 0: out.alpha_composite(bubble3d("Hi!", .55 + .45 * min(1, hi * 1.6)), (int(OUT * .60), int(OUT * .04 - 5 * SS * math.sin(hi * 6))))
    if extras: extras(out, eyes)
    return out.resize((S, S), Image.LANCZOS).convert("RGB")


NI = 48


def idle(i):
    t = i / NI; hi = pulse(i, 6, 10, 28, 33); bl = pulse(i, 38, 40, 40, 43)
    expr = {'relaxed': .35 * (1 - hi), 'happy': .45 + .55 * hi, 'blink': bl, 'aa': .25 * hi}
    pose = dict(expr=expr, yaw=.16 * math.sin(2 * math.pi * t) * (1 - .6 * hi), pitch=.04 * math.sin(4 * math.pi * t + 1) + .02, roll=.04 * math.sin(2 * math.pi * t + .5) - .09 * hi, wave=smoothstep(hi * 1.3), wt=(i - 6) / 12.0)
    return scene(i, NI, pose, hi=hi if 6 <= i <= 36 else 0)


def reaction(kind, j, n=12):
    p = j / (n - 1); e = smoothstep(min(1, p * 2.2)) * (1 - smoothstep((p - .8) / .2))
    if kind == "a":
        pose = dict(expr={'blinkLeft': e, 'happy': .5, 'oh': .7 * e}, yaw=.2 * e, roll=.08 * e); ex = lambda im, eyes: particles(im, j, n, "heart", p, (OUT * .52, OUT * .70)); return scene(j, n, pose, ex)
    if kind == "b":
        pose = dict(expr={'surprised': e, 'aa': .75 * e}, pitch=-.05 * e)

        def ex(im, eyes): particles(im, j, n, "star", p, (OUT / 2, OUT * .66)); im.alpha_composite(bubble3d("WOW!", .5 + .55 * smoothstep(p * 2)), (int(OUT * .56), int(OUT * .03)))
        return scene(j, n, pose, ex)
    pose = dict(expr={'happy': e, 'aa': .35 * e}, yaw=.1 * math.sin(p * 6))

    def ex(im, eyes):
        for (x, y) in eyes:
            hs = heart_sprite(int(14 * SS * (.5 + .7 * e))); im.alpha_composite(hs, (int(x - hs.width / 2), int(y - hs.height / 2)))
        particles(im, j, n, "conf", p, (OUT / 2, OUT * .55))
    return scene(j, n, pose, ex)


if __name__ == "__main__":
    f = Face(1, "MeFilter", "A")
    idle_fr = [idle(i) for i in range(NI)]
    for i, im in enumerate(idle_fr): f.save(f"bf{i:02d}", im, lossy=True, q=84)
    f.loop("bf", NI, 8); f.export("3D avatar (CC0 VRM) + sticker outline + neon halo (idle frame 0)", idle_fr[0].convert("RGBA"))
    seqs = ""
    for nm in "abc":
        fr = [reaction(nm, j) for j in range(12)]
        for j, im in enumerate(fr): f.save(f"r{nm}{j:02d}", im, lossy=True, q=84)
        seqs += N.seq(f"r{nm}", 12, 12)
    AV.close()
    f.xml(f'    <PartAnimatedImage x="0" y="0" width="450" height="450" name="react"><AnimationController play="TAP" beforePlaying="HIDE" afterPlaying="HIDE" /><AnimatedImages change="TAP">{seqs}</AnimatedImages></PartAnimatedImage>\n')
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
