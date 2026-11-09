"""R02 Monsoon Hills: code-drawn terraces, drifting mist and a live daylight sundial."""
from kit import *
import xml.etree.ElementTree as ET

f = Face(2, "MonsoonHills"); preview = canvas()


def layer(name, im, amb=70):
    f.save(name, im, lossy=im.mode == "RGB")
    f.xml(f'<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="{amb}" />'); f.img(name); f.xml('</Group>')
    f.export(name, im); preview.alpha_composite(im.convert("RGBA"))


bg = grad(S, S, [(0, (10, 24, 32)), (.45, (47, 78, 79)), (1, (7, 29, 26))])
n = noise(S, S, 100, 22)
cloud = Image.fromarray(np.dstack([np.full((S, S), 6), np.full((S, S), 18), np.full((S, S), 24), np.clip((n - .22) * 240 * (1 - np.arange(S)[:, None] / S), 0, 200)]).astype("uint8"), "RGBA")
bg.alpha_composite(blur(cloud, 9))
yy, xx = np.mgrid[:S, :S]; edge = 72+20*np.sin(xx/73)+22*noise(S, S, 74, 24)
bank = np.clip((edge-yy)/9, 0, 1); tone = 16+noise(S, S, 86, 25)*34
cloud = Image.fromarray(np.dstack([tone*.72, tone*.94, tone+6, bank*240]).astype("uint8"), "RGBA")
bg.alpha_composite(blur(cloud, 3)); layer("r02_storm_sky", bg.convert("RGB"))
hills = canvas(); d = ImageDraw.Draw(hills)
xs = np.arange(-10, 461, 3)
for j, (base, amp, col) in enumerate([(247, 35, (55, 101, 87)), (276, 44, (36, 89, 66)), (316, 36, (25, 74, 47)), (365, 30, (13, 53, 35))]):
    ys = base + amp * np.sin(xs / (83 - j * 9) + j * 1.9) + 9 * np.sin(xs / 31 + j)
    d.polygon(list(zip(xs, ys)) + [(460, 450), (-10, 450)], fill=col + (255,))
    for k in range(5):
        pts = list(zip(xs, ys + k * 9))
        d.line(pts, fill=tuple(min(255, c + 19) for c in col) + (170,), width=2)
layer("r02_rice_hills", hills)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
yy, xx = np.mgrid[:S, :S]; mistframes = []
for i in range(24):
    a = np.zeros((S, S), "float32")
    for j, y in enumerate((245, 291, 340)):
        ridge = y + 10 * np.sin(xx / 72 + i * math.tau / 24 + j * 2)
        a += np.exp(-((yy - ridge) / (7 + j * 3)) ** 2) * (23 + 14 * np.sin(xx / 100 + i * math.tau / 24 + j) ** 2)
    im = Image.fromarray(np.dstack([xx * 0 + 180, xx * 0 + 218, xx * 0 + 204, a]).astype("uint8"), "RGBA")
    f.save(f"r02_mist{i:02}", im, lossy=True); mistframes.append(im)
f.loop("r02_mist", 24, 6); f.xml('</Group>'); f.export("Drifting mist", mistframes[8]); preview.alpha_composite(mistframes[8])
drops = canvas()
for x, y, r in [(87, 180, 9), (348, 221, 12), (306, 296, 7), (143, 298, 5)]:
    sp = bg.crop((x-r*2, y-r*2, x+r*2, y+r*2)).rotate(180).resize((r*2, r*2), Image.LANCZOS)
    sp.putalpha(circle_mask(r*2, r, 1)); sd = ImageDraw.Draw(sp)
    sd.arc((1, 1, r*2-2, r*2-2), 30, 145, fill=(219, 255, 238, 220), width=1)
    sd.ellipse((r*.4, r*.35, r*.7, r*.55), fill=(238, 255, 245, 230)); drops.alpha_composite(sp, (x-r, y-r))
layer("r02_refracting_drops", drops)
dial = canvas(); d = ImageDraw.Draw(dial)
d.arc((88, 83, 362, 357), 180, 360, fill=(161, 207, 171, 180), width=2)
for k in range(13):
    a = math.pi + math.pi*k/12
    d.line([(225+137*math.cos(a), 220+137*math.sin(a)), (225+132*math.cos(a), 220+132*math.sin(a))], fill=(188, 224, 188, 180), width=1)
layer("r02_sundial_arc", dial)
dot = canvas(); ImageDraw.Draw(dot).ellipse((82, 219, 94, 231), fill=(250, 235, 170, 255)); dot = glow(dot, 4)
f.save("r02_sun", dot)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="100" />'); f.rot("r02_sun", "180*([HOUR_0_23]*60+[MINUTE])/1440", x=0, y=-5, pivot=(.5, .5)); f.xml('</Group>')
# The dial pivot is at y=220, five pixels above the canvas centre.
im = dot.rotate(-180*608/1440, resample=Image.BICUBIC).transform((450, 450), Image.Transform.AFFINE, (1, 0, 0, 0, 1, 5))
preview.alpha_composite(im); f.export("Sun at 10 08", im)
w, h = cell_sets(f.dr, "r02_digit", lambda c: text_img(c, "corbel.ttf", 46, (234, 245, 224), canvas_size=(29, 60)), 29, 60)
pos = [(160, 154), (188, 154), (232, 154), (260, 154)]; colon = (210, 154)
f.xml(time_at("r02_digit", w, h, pos, colon, amb=150)); im = sim_time(f.dr, "r02_digit", w, h, pos, colon); f.export("Small rounded time", im); preview.alpha_composite(im)
pill = canvas(); ImageDraw.Draw(pill).rounded_rectangle((180, 225, 270, 252), radius=13, fill=(43, 91, 58, 245), outline=(119, 164, 113, 200)); layer("r02_date_pill", pill)
f.text(180, 228, 90, 22, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]"], 14, "#ffe3f0ce", amb=110)
im = text_img("MON 07", "corbel.ttf", 14, (227, 240, 206), xy=(225, 239)); f.export("Live date", im); preview.alpha_composite(im)
gauge = canvas(); gd = ImageDraw.Draw(gauge)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="120" />')
for i in range(8):
    x, y = 139+i*21, 379-i*6
    sp = canvas(18, 6); ImageDraw.Draw(sp).rounded_rectangle((0, 0, 17, 5), radius=2, fill=(171, 219, 131, 255)); f.save(f"r02_step{i}", sp)
    gd.rounded_rectangle((x, y, x+17, y+5), radius=2, fill=(171, 219, 131, 255 if i < 5 else 55))
    f.img(f"r02_step{i}", x, y, 18, 6, tr=[("alpha", f"min(1,[STEP_COUNT]/max(1,[STEP_GOAL])) >= {(i+1)/8} ? 255 : 45")])
f.xml('</Group>')
f.export("Eight rice terrace steps", gauge); preview.alpha_composite(gauge)
f.text(123, 393, 204, 23, "%s steps  /  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 13, "#ffb4cfa5")
im = text_img("6,432 steps  /  76%", "corbel.ttf", 13, (180, 207, 165), xy=(225, 404)); f.export("Steps and battery", im); preview.alpha_composite(im)
N.icon("msg", f.dr+"/r02_message.png", (184, 218, 157), 28); f.img("r02_message", 211, 281, 28, 28, launch="MESSAGE")
im = canvas(); im.alpha_composite(Image.open(f.dr+"/r02_message.png"), (211, 281)); f.export("Message shortcut", im); preview.alpha_composite(im)
f.tap_fx(2)
ET.fromstring('<Scene>'+f.body+'</Scene>'); assert len(mistframes)+16 <= 60
apk = f.finish(preview); assert os.path.getsize(apk) < 6_000_000; print(apk)
