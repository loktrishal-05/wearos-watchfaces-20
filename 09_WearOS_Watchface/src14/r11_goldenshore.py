"""R11 Golden Shore: code-drawn sunset, serif time and shell progress."""
from kit import *


def sea(t):
    im = canvas(); d = ImageDraw.Draw(im)
    for j in range(25):
        y = 280 + j * 7
        pts = [(x, y + (1 + j * .07) * math.sin(x / (21 + j) + t + j)) for x in range(0, 451, 3)]
        d.line(pts, fill=(223, 159, 105, max(12, 65 - j * 2)), width=1)
    for j in range(48):
        y = 281 + j * 3.3; x = 329 + 12 * math.sin(j * 2.7 + t)
        w = (3 + j * .38) * (.55 + .45 * math.sin(j * 1.9 + t) ** 2)
        d.line((x - w, y, x + w, y), fill=(255, 212, 138, int(160 * (1 - j / 60))), width=2)
    return im


def shell(filled):
    im = canvas(34 * 3, 30 * 3); d = ImageDraw.Draw(im)
    col = (250, 205, 133, 255) if filled else (99, 101, 108, 255)
    pts = [(51, 80)] + [(51 + 43 * math.cos(a), 47 - 37 * math.sin(a)) for a in np.linspace(0, math.pi, 40)]
    d.polygon(pts, fill=col)
    for a in np.linspace(.2, math.pi - .2, 7):
        d.line((51, 77, 51 + 40 * math.cos(a), 47 - 33 * math.sin(a)), fill=(90, 62, 47, 180), width=2)
    d.rounded_rectangle((41, 76, 61, 84), radius=3, fill=col)
    return im.resize((34, 30), Image.Resampling.LANCZOS)


f = Face(11, "GoldenShore")
bg = grad(S, S, [(0, (33, 27, 52)), (.40, (128, 65, 75)), (.615, (241, 154, 91)), (.62, (48, 56, 76)), (1, (12, 26, 41))])
sun = canvas(); d = ImageDraw.Draw(sun); d.ellipse((314, 96, 394, 176), fill=(255, 195, 119, 255))
bg.alpha_composite(blur(sun, 16)); bg.alpha_composite(sun)
# The water occludes the bottom of the setting sun.
d = ImageDraw.Draw(bg); d.rectangle((0, 279, 450, 450), fill=(17, 35, 53)); d.line((0, 279, 450, 279), fill=(252, 179, 113), width=1)
f.xml('<Group name="sunset"><Variant mode="AMBIENT" target="alpha" value="35" />')
f.save("shore_bg", bg, lossy=True); f.img("shore_bg"); f.xml('</Group>'); f.export("Sunset sky and sun", bg)
frames = [sea(i * math.tau / 24) for i in range(24)]
f.xml('<Group name="sea_motion"><Variant mode="AMBIENT" target="alpha" value="0" />')
for i, im in enumerate(frames): f.save(f"shore_wave{i:02d}", im, lossy=True)
f.loop("shore_wave", 24, 8)
glint = canvas(); ImageDraw.Draw(glint).line((318, 291, 340, 291), fill=(255, 238, 186, 255), width=2)
f.save("shore_glint", glint); f.img("shore_glint", tr=[("alpha", f"100+155*abs(sin({TSEC}*1.5))")]); f.xml('</Group>')
waves = frames[8].copy(); waves.alpha_composite(glint); f.export("Waves and sunset sparkle", waves)
divider = canvas(); d = ImageDraw.Draw(divider); d.line((139, 180, 311, 180), fill=(246, 211, 170, 210), width=1)
d.ellipse((222, 177, 228, 183), fill=(255, 229, 190))
f.save("shore_horizon", divider); f.img("shore_horizon"); f.export("Time horizon divider", divider)
for tag, col in (("shore_h", (255, 248, 233)), ("shore_m", (255, 211, 133))):
    cell_sets(f.dr, tag, lambda c: text_img(c if c != ':' else '', "constan.ttf", 88, col, canvas_size=(61, 108)), 61, 108)
hp, mp = [(164, 76), (225, 76)], [(164, 182), (225, 182)]
f.xml(two_digit_at("shore_h", 61, 108, hp, "[HOUR_0_23]", amb=160))
f.xml(two_digit_at("shore_m", 61, 108, mp, "[MINUTE]", amb=160))
time = canvas()
for tag, positions, val in (("shore_h", hp, "10"), ("shore_m", mp, "08")):
    for p, c in zip(positions, val): time.alpha_composite(Image.open(f"{f.dr}/{tag}{c}.png"), p)
f.export("Time white hours and gold minutes", time)
stamp = canvas(); d = ImageDraw.Draw(stamp); d.rectangle((152, 300, 298, 339), fill=(246, 216, 165), outline=(255, 237, 201), width=1)
for x in range(155, 299, 8):
    for y in (300, 339): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(17, 35, 53))
for y in range(304, 339, 8):
    for x in (152, 298): d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(17, 35, 53))
d.rectangle((158, 306, 292, 333), outline=(124, 88, 66), width=1)
f.save("shore_stamp", stamp); f.img("shore_stamp")
f.text(160, 310, 130, 24, "%s %s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]", "[MONTH_S]"], 15, "#ff50382e", amb=170)
stamp.alpha_composite(text_img("SAT 07 NOV", "constan.ttf", 15, (80, 56, 46), canvas_size=(130, 24)), (160, 310)); f.export("Postage stamp date", stamp)
info = canvas(); f.xml('<Group name="shell_steps"><Variant mode="AMBIENT" target="alpha" value="145" />')
for filled in (False, True): f.save(f"shore_shell{int(filled)}", shell(filled))
for i in range(5):
    x = 132 + i * 38; f.img("shore_shell0", x, 353, 34, 30)
    f.img("shore_shell1", x, 353, 34, 30, alpha=0, tr=[("alpha", f"([STEP_COUNT]/max(1,[STEP_GOAL]) >= {(i+1)/5}) ? 255 : 0")])
    info.alpha_composite(shell(i < 3), (x, 353))
f.xml('</Group>'); f.text(125, 389, 200, 22, "BATTERY  %s%%", ["[BATTERY_PERCENT]"], 13, "#ffe6cba3", amb=140)
info.alpha_composite(text_img("BATTERY  76%", "constan.ttf", 13, (230, 203, 163), canvas_size=(200, 22)), (125, 389)); f.export("Five seashell steps and battery", info)
N.icon("msg", f"{f.dr}/shore_message.png", (255, 214, 151), 30); f.img("shore_message", 316, 303, 30, 30, launch="MESSAGE")
icon = canvas(); icon.alpha_composite(Image.open(f"{f.dr}/shore_message.png"), (316, 303)); f.export("Tappable message", icon)
preview = bg.copy()
for layer in (waves, divider, time, stamp, info, icon): preview.alpha_composite(layer)
assert time.getbbox() and all(math.hypot(x-225, y-225) < 205 for x, y in ((132, 353), (318, 383), (225, 411)))
f.tap_fx(11); apk = f.finish(preview)
assert os.path.getsize(apk) < 6 * 1024 * 1024
print(apk)
