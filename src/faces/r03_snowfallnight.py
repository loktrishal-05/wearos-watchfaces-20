"""R03 Snowfall Night: a village word clock with two parallax snow loops."""
from kit import *
import xml.etree.ElementTree as ET

f = Face(3, "SnowfallNight"); preview = canvas(); rng = np.random.default_rng(303)


def layer(name, im, amb=55):
    f.save(name, im, lossy=im.mode == "RGB")
    f.xml(f'<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="{amb}" />'); f.img(name); f.xml('</Group>')
    f.export(name, im); preview.alpha_composite(im.convert("RGBA"))


bg = grad(S, S, [(0, (7, 14, 33)), (.7, (25, 40, 65)), (1, (70, 91, 113))])
moon = radial(S, S, 316, 97, 62, [(0, (161, 193, 229, 55)), (1, (80, 130, 200, 0))]); md = ImageDraw.Draw(moon)
md.ellipse((296, 77, 336, 117), fill=(220, 231, 235, 255)); md.ellipse((305, 78, 342, 111), fill=(24, 37, 60, 255)); bg.alpha_composite(moon)
d = ImageDraw.Draw(bg)
for _ in range(65):
    x, y = rng.uniform(45, 405), rng.uniform(35, 255); d.ellipse((x, y, x+1, y+1), fill=(190, 212, 235, int(rng.integers(65, 170))))
layer("r03_midnight_and_moon", bg.convert("RGB"))
village = canvas(); d = ImageDraw.Draw(village)
for j, (x, y, w, h) in enumerate([(26, 298, 79, 53), (93, 275, 80, 77), (167, 313, 65, 45), (253, 298, 71, 61), (325, 281, 82, 82)]):
    d.rectangle((x, y, x+w, y+h), fill=(12, 24, 39, 255)); d.polygon([(x-8,y), (x+w*.5,y-36), (x+w+8,y)], fill=(17, 31, 48, 255))
    d.line([(x-8,y), (x+w*.5,y-36), (x+w+8,y)], fill=(153, 182, 204, 255), width=4)
    d.rectangle((x+w*.72, y-34, x+w*.82, y-12), fill=(18, 31, 46, 255))
    for wx in (x+18, x+w-25): d.rectangle((wx, y+17, wx+9, y+30), fill=(229, 172, 92, 190))
d.polygon([(0, 361), (80, 345), (170, 359), (277, 348), (380, 362), (450, 346), (450, 450), (0, 450)], fill=(101, 126, 148, 255))
d.polygon([(0, 387), (90, 366), (210, 383), (317, 371), (450, 389), (450, 450), (0, 450)], fill=(137, 157, 173, 255))
layer("r03_snow_rooftops", village)
lamp = canvas(); d = ImageDraw.Draw(lamp); d.line((96, 270, 96, 363), fill=(14, 23, 34, 255), width=5)
d.polygon([(83, 270), (87, 249), (105, 249), (109, 270)], fill=(28, 34, 39, 255)); d.rectangle((89, 253, 103, 267), fill=(255, 214, 141, 255)); d.line((83, 247, 109, 247), fill=(16, 26, 38, 255), width=4)
layer("r03_street_lamp", lamp)
halo = radial(S, S, 96, 260, 71, [(0, (255, 202, 111, 115)), (.3, (255, 193, 100, 44)), (1, (255, 180, 90, 0))]); f.save("r03_lamp_halo", halo)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
f.img("r03_lamp_halo", tr=[("alpha", f"225+25*sin({TSEC}*1.5)")]); f.export("Streetlight glow", halo); preview.alpha_composite(halo)
for j, (count, radius, speed) in enumerate([(48, 1.0, 32), (24, 2.0, 64)]):
    flakes = rng.uniform(0, 450, (count, 2)); frames = []
    for i in range(16):
        im = canvas(); d = ImageDraw.Draw(im)
        for x0, y0 in flakes:
            x = (x0 + 8*math.sin(math.tau*i/16+j)) % 450
            # Repeat flakes along the fall direction for a seamless tiled loop.
            y = (y0 % speed + i*speed/16) % speed + math.floor(y0/speed)*speed
            for oy in (-speed, 0, speed):
                if 0 <= y+oy < 450:
                    d.ellipse((x-radius, y+oy-radius, x+radius, y+oy+radius), fill=(223, 237, 249, 115 if j == 0 else 190))
        im = blur(im, .35 if j == 0 else .75)
        f.save(f"r03_snow{j}_{i:02}", im, lossy=True); frames.append(im)
    f.loop(f"r03_snow{j}_", 16, 5 if j == 0 else 8); f.export(f"Parallax snow {j+1}", frames[0]); preview.alpha_composite(frames[0])
f.xml('</Group>')
hours = ["twelve", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven"]
phrases = ["o'clock", "five past", "ten past", "quarter past", "twenty past", "twenty-five past", "half past", "twenty-five to", "twenty to", "quarter to", "ten to", "five to"]
assert len(hours) == len(phrases) == 12
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="155" />')
for tag, words, y, size, expr in [("phrase", phrases, 130, 30, "round([MINUTE]/5)%12"), ("hour", hours, 177, 48, "([HOUR_0_23]+([MINUTE] >= 33 ? 1 : 0))%12")]:
    for i, word in enumerate(words):
        im = text_img(word, "georgia.ttf", size, (231, 235, 231), canvas_size=(312, 64))
        assert font("georgia.ttf", size).getlength(word) <= 302
        f.save(f"r03_{tag}{i}", im); f.img(f"r03_{tag}{i}", 69, y, 312, 64, alpha=0, tr=[("alpha", f"({expr}) == {i} ? 255 : 0")])
        if i == (2 if tag == "phrase" else 10):
            out = canvas(); out.alpha_composite(im, (69, y)); f.export(f"Word clock {tag}", out); preview.alpha_composite(out)
f.xml('</Group>')
# Local font sprites preserve italic lowercase month names on every device.
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="120" />')
for day in range(1, 32):
    im = text_img(str(day), "georgiai.ttf", 15, (179, 200, 218), canvas_size=(27, 26)); f.save(f"r03_day{day}", im)
    f.img(f"r03_day{day}", 164, 237, 27, 26, alpha=0, tr=[("alpha", f"[DAY] == {day} ? 255 : 0")])
months = ["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"]
for i, month in enumerate(months):
    im = text_img(month, "georgiai.ttf", 15, (179, 200, 218), canvas_size=(101, 26)); f.save(f"r03_month{i}", im)
    f.img(f"r03_month{i}", 190, 237, 101, 26, alpha=0, tr=[("alpha", f"[MONTH] == {i+1} ? 255 : 0")])
f.xml('</Group>')
im = text_img("7 november", "georgiai.ttf", 15, (179, 200, 218), xy=(225, 250)); f.export("Italic calendar", im); preview.alpha_composite(im)
prints = canvas()
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="120" />')
for i in range(10):
    x = 170+i*11; y = 354-i*4 + (i%2)*11; sp = canvas(10, 17); d = ImageDraw.Draw(sp)
    d.ellipse((2, 1, 7, 9), fill=(34, 62, 85, 255)); d.ellipse((3, 12, 7, 15), fill=(34, 62, 85, 255)); sp = sp.rotate(-25 if i%2 else 18)
    f.save(f"r03_print{i}", sp); f.img(f"r03_print{i}", x, y, 10, 17, alpha=0, tr=[("alpha", f"min(1,[STEP_COUNT]/max(1,[STEP_GOAL])) >= {(i+1)/10} ? 255 : 0")])
    if i < 6: prints.alpha_composite(sp, (x, y))
f.xml('</Group>')
f.export("Footprint steps trail", prints); preview.alpha_composite(prints)
f.text(135, 376, 180, 20, "%s steps · %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 12, "#ffdce6eb")
im = text_img("6,432 steps · 76%", "corbel.ttf", 12, (220, 230, 235), xy=(225, 386)); f.export("Steps and battery", im); preview.alpha_composite(im)
N.icon("bell", f.dr+"/r03_calendar.png", (233, 204, 153), 26); f.img("r03_calendar", 300, 326, 26, 26, launch="CALENDAR")
im = canvas(); im.alpha_composite(Image.open(f.dr+"/r03_calendar.png"), (300, 326)); f.export("Calendar shortcut", im); preview.alpha_composite(im)
f.tap_fx(3); ET.fromstring('<Scene>'+f.body+'</Scene>'); assert 16*2+16 <= 60
apk = f.finish(preview); assert os.path.getsize(apk) < 6_000_000; print(apk)
