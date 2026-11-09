"""R04 Frosted Pane: recursive rim frost around a Roman analog dial."""
from kit import *
import xml.etree.ElementTree as ET

f = Face(4, "FrostedPane"); preview = canvas(); rng = np.random.default_rng(404)


def layer(name, im, amb=60):
    f.save(name, im, lossy=im.mode == "RGB")
    f.xml(f'<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="{amb}" />'); f.img(name); f.xml('</Group>')
    f.export(name, im); preview.alpha_composite(im.convert("RGBA"))


bg = radial(S, S, 225, 217, 268, [(0, (48, 88, 125)), (.55, (28, 55, 88)), (1, (7, 22, 49))])
texture = noise(S, S, 65, 404); a = np.array(bg); a[:, :, :3] = np.clip(a[:, :, :3].astype(float) + (texture[:, :, None]-.5)*8, 0, 255).astype("uint8")
layer("r04_twilight_glass", Image.fromarray(a, "RGBA").convert("RGB"))
k = 3; frost = canvas(S*k, S*k); d = ImageDraw.Draw(frost)


def crystal(x, y, angle, length, depth):
    end = (x+math.cos(angle)*length, y+math.sin(angle)*length)
    d.line((x*k, y*k, end[0]*k, end[1]*k), fill=(176, 217, 241, 105+depth*24), width=max(1, depth))
    if depth:
        for t in (.36, .61, .82):
            for side in (-1, 1):
                crystal(x+(end[0]-x)*t, y+(end[1]-y)*t, angle+side*.69, length*(1-t)*.66, depth-1)
    return end


for i in range(48):
    a = math.tau*i/48+rng.uniform(-.025, .025); r = rng.uniform(210, 224)
    crystal(225+r*math.cos(a), 225+r*math.sin(a), a+math.pi+rng.uniform(-.13, .13), rng.uniform(35, 83), 3)
frost = frost.resize((S, S), Image.LANCZOS); layer("r04_branching_ice", frost, 45)
rim = canvas(); d = ImageDraw.Draw(rim); d.ellipse((24, 24, 426, 426), outline=(161, 209, 233, 100), width=1)
layer("r04_window_rim", rim, 40)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
sparkles = [(225+rr*math.cos(a), 225+rr*math.sin(a), rng.uniform(0, math.tau)) for a, rr in zip(rng.uniform(0, math.tau, 34), rng.uniform(166, 206, 34))]
frames = []
for i in range(16):
    im = canvas(); d = ImageDraw.Draw(im)
    for x, y, ph in sparkles:
        alpha = int(180*max(0, math.sin(i*math.tau/16+ph))**5)
        d.line((x-2, y, x+2, y), fill=(213, 244, 255, alpha)); d.line((x, y-2, x, y+2), fill=(213, 244, 255, alpha))
    f.save(f"r04_glint{i:02}", im, lossy=True); frames.append(im)
f.loop("r04_glint", 16, 5); f.xml('</Group>'); f.export("Ice glints", frames[4]); preview.alpha_composite(frames[4])
numerals = canvas(); d = ImageDraw.Draw(numerals)
roman = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
for i, word in enumerate(roman):
    a = math.tau*i/12-math.pi/2; x, y = 225+159*math.cos(a), 225+159*math.sin(a)
    d.text((x, y), word, font=font("georgia.ttf", 23), anchor="mm", fill=(214, 232, 241, 255))
for i in range(60):
    if i%5 == 0: continue
    a = math.tau*i/60; d.line((225+180*math.sin(a), 225-180*math.cos(a), 225+183*math.sin(a), 225-183*math.cos(a)), fill=(147, 184, 210, 170), width=1)
layer("r04_roman_dial", numerals, 145)
date = canvas(); d = ImageDraw.Draw(date); d.rounded_rectangle((303, 207, 350, 243), radius=9, fill=(163, 203, 223, 52), outline=(188, 225, 244, 135), width=1)
layer("r04_frosted_date_window", date, 85)
f.text(303, 211, 47, 29, "%s", ["[DAY_Z]"], 21, "#ffe8f4fa", amb=130)
im = text_img("07", "georgia.ttf", 21, (232, 244, 250), xy=(326, 225)); f.export("Day at three oclock", im); preview.alpha_composite(im)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="165" />')
for name, im, expr, angle in [("hour", hand("taper", 101, 8, (237, 245, 247), tail=14), HOUR_ANG, 304), ("minute", hand("line", 142, 3, (208, 235, 249), tail=18), MIN_ANG, 51.2)]:
    f.save(f"r04_{name}", im); f.rot(f"r04_{name}", expr)
    out = im.rotate(-angle, resample=Image.BICUBIC); f.export(f"Slim {name} hand", out); preview.alpha_composite(out)
hub = canvas(); ImageDraw.Draw(hub).ellipse((219, 219, 231, 231), fill=(224, 243, 251, 255)); f.save("r04_hub", hub); f.img("r04_hub"); f.export("Hand pin", hub); preview.alpha_composite(hub)
f.xml('</Group>')
second = hand("dot", 174, 2, (151, 215, 245)); f.save("r04_second", second)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />'); f.rot("r04_second", SEC_ANG); f.xml('</Group>')
im = second.rotate(-192, resample=Image.BICUBIC); f.export("Tiny second dot", im); preview.alpha_composite(im)
thermo = canvas(); d = ImageDraw.Draw(thermo)
d.rounded_rectangle((214, 277, 228, 321), radius=7, outline=(157, 204, 228, 255), width=2); d.ellipse((210, 309, 232, 331), fill=(33, 64, 92, 255), outline=(157, 204, 228, 255), width=2)
d.ellipse((215, 314, 227, 326), fill=(134, 214, 239, 255)); layer("r04_thermometer", thermo, 120)
fill = canvas(6, 35); ImageDraw.Draw(fill).rectangle((0, 0, 5, 34), fill=(134, 214, 239, 255)); f.save("r04_mercury", fill)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="120" />'); f.img("r04_mercury", 218, 282, 6, 35, pivot=(.5, 1), tr=[("scaleY", "clamp([BATTERY_PERCENT]/100,0,1)")]); f.xml('</Group>')
im = canvas(); im.alpha_composite(fill.resize((6, 27)), (218, 290)); f.export("Battery mercury", im); preview.alpha_composite(im)
f.text(231, 293, 55, 24, "%s%%", ["[BATTERY_PERCENT]"], 14, "#ffb9ddeb")
f.text(125, 337, 200, 24, "%s steps", ["[STEP_COUNT]"], 15, "#ffb9ddeb")
im = text_img("76%", "corbel.ttf", 14, (185, 221, 235), xy=(259, 305)); over(im, text_img("6,432 steps", "corbel.ttf", 15, (185, 221, 235), xy=(225, 349))); f.export("Battery and steps", im); preview.alpha_composite(im)
N.icon("msg", f.dr+"/r04_message.png", (170, 215, 238), 26); f.img("r04_message", 212, 370, 26, 26, launch="MESSAGE")
im = canvas(); im.alpha_composite(Image.open(f.dr+"/r04_message.png"), (212, 370)); f.export("Message shortcut", im); preview.alpha_composite(im)
f.tap_fx(4); ET.fromstring('<Scene>'+f.body+'</Scene>'); assert len(roman) == 12 and len(frames)+16 <= 60
apk = f.finish(preview); assert os.path.getsize(apk) < 6_000_000; print(apk)
