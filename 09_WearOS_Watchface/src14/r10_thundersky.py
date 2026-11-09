"""R10 ThunderSky: bold storm dial with rare lightning and a live storm meter. No touch effect."""
from kit import *

f = Face(10, "ThunderSky"); rg = np.random.default_rng(110)
yy, xx = np.mgrid[:S, :S].astype("float32")
n = noise(S, S, 110, 110, 5); bands = .5+.5*np.sin(yy/37+n*5)
rgb = np.stack([10+n*22+bands*5, 17+n*28+bands*7, 29+n*38+bands*10], -1)
bg = Image.fromarray(np.uint8(rgb), "RGB").convert("RGBA")
sea = canvas(); d = ImageDraw.Draw(sea); d.rectangle((0, 322, 450, 450), fill=(6, 19, 30))
for j in range(13):
    y = 328+j*10
    points = [(x, y+2*math.sin(x/31+j*.8)+1.3*math.sin(x/14+j*1.2)) for x in range(0, 451, 2)]
    d.line(points, fill=(29+j, 53+j, 67+j, 160), width=1)
bg.alpha_composite(blur(sea, .45)); f.save("ts_bg", bg, lossy=True)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="30" />')
f.img("ts_bg"); f.xml('</Group>'); f.export("Layered storm clouds and dark sea", bg)
frames = []; rain = [(rg.uniform(-20, 470), rg.uniform(0, 450), rg.uniform(8, 21)) for _ in range(90)]
for i in range(20):
    im = canvas(); d = ImageDraw.Draw(im)
    for x, y, length in rain:
        y = (y+i*450/20)%450; x = (x-5*math.sin(i/20*2*math.pi))%450
        d.line((x, y, x-5, y+length), fill=(134, 173, 198, 65), width=1)
    f.save(f"ts_rain{i:02d}", im, lossy=True); frames.append(im)
flash = radial(S, S, 302, 98, 340, [(0, (193, 217, 248, 160)), (.45, (158, 194, 237, 75)), (1, (113, 154, 207, 0))])
bolt = canvas(); d = ImageDraw.Draw(bolt); d.line([(303, 33), (286, 70), (308, 66), (277, 112), (286, 110), (264, 152)], fill=(207, 231, 251, 170), width=2); flash.alpha_composite(glow(bolt, 5))
f.save("ts_flash", flash, lossy=True)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
f.loop("ts_rain", 20, 12)
f.img("ts_flash", alpha=0, tr=[("alpha", f"(({TSEC}%47) < 0.18) ? 170 : ((({TSEC}%47) > 0.32 && ({TSEC}%47) < 0.48) ? 90 : 0)")])
f.xml('</Group>'); f.export("Rain streaks", frames[7]); f.export("Rare lightning flash (normally hidden)", flash)
dial = canvas(); d = ImageDraw.Draw(dial)
for i in range(12):
    a = i*math.pi/6; r1, r2 = (178, 194) if i%3 == 0 else (185, 193)
    d.line((225+math.sin(a)*r1, 225-math.cos(a)*r1, 225+math.sin(a)*r2, 225-math.cos(a)*r2), fill=(172, 200, 215, 240), width=4 if i%3 == 0 else 2)
f.save("ts_dial", dial); f.img("ts_dial"); f.export("Minimal storm dial ticks", dial)
datebg = canvas(); d = ImageDraw.Draw(datebg); d.rounded_rectangle((269, 208, 361, 242), radius=9, fill=(9, 23, 35, 235), outline=(86, 119, 140), width=1)
f.save("ts_date", datebg); f.img("ts_date"); f.export("Rounded date gauge window", datebg)
f.text(274, 214, 82, 24, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]"], 13, "#ffd6e4ed")
dt = text_img("SAT 07", "bahnschrift.ttf", 13, (214, 228, 237), xy=(315, 225)); f.export("Date", dt)
gauge = canvas(); d = ImageDraw.Draw(gauge)
d.arc((177, 298, 273, 394), 180, 360, fill=(69, 99, 117), width=4)
d.arc((177, 298, 273, 394), 300, 360, fill=(153, 185, 202), width=4)
for i in range(5):
    a = math.pi+i*math.pi/4
    d.line((225+43*math.cos(a), 346+43*math.sin(a), 225+49*math.cos(a), 346+49*math.sin(a)), fill=(177, 201, 213), width=2)
gauge.alpha_composite(text_img("STORM METER", "bahnschrift.ttf", 11, (166, 194, 210), xy=(225, 286)))
f.save("ts_meter", gauge); f.img("ts_meter"); f.export("Steps semicircle storm meter", gauge)
needle = canvas(120, 120); d = ImageDraw.Draw(needle); d.polygon([(57, 62), (60, 19), (63, 62)], fill=(247, 205, 123)); d.ellipse((56, 56, 64, 64), fill=(226, 232, 233))
f.save("ts_needle", needle)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="110" />')
f.rot("ts_needle", "-90+180*min(1,max(0,[STEP_COUNT]/max(1,[STEP_GOAL])))", 165, 286, 120, 120); f.xml('</Group>')
ng = canvas(); ng.alpha_composite(needle.rotate(-(-90+180*.6432), Image.BICUBIC), (165, 286)); f.export("Live step goal needle", ng)
f.text(144, 357, 162, 22, "%s / %s", ["[STEP_COUNT]", "[STEP_GOAL]"], 12, "#ffb6cbd9")
f.text(158, 91, 134, 22, "BATTERY %s%%", ["[BATTERY_PERCENT]"], 11, "#ffb6cbd9")
info = text_img("6,432 / 10,000", "bahnschrift.ttf", 12, (182, 203, 217), xy=(225, 369)); info.alpha_composite(text_img("BATTERY 72%", "bahnschrift.ttf", 11, (182, 203, 217), xy=(225, 103))); f.export("Step and battery readings", info)
hl = canvas()
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="140" />')
for name, im, expr, angle in [("ts_hour", hand("lance", 111, 29, (155, 187, 205), tail=19), HOUR_ANG, 304), ("ts_minute", hand("lance", 159, 22, (231, 242, 246), tail=25), MIN_ANG, 48)]:
    f.save(name, im); f.rot(name, expr); rotated = im.rotate(-angle, Image.BICUBIC); hl.alpha_composite(rotated); f.export(name, rotated)
f.xml('</Group>')
second = canvas(); d = ImageDraw.Draw(second)
d.polygon([(224, 57), (216, 130), (228, 123), (220, 194), (229, 180), (226, 246), (231, 246), (235, 164), (227, 175), (238, 110), (225, 118), (228, 57)], fill=(246, 204, 118))
f.save("ts_second", second)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
f.rot("ts_second", SEC_ANG); f.xml('</Group>')
sr = second.rotate(-192, Image.BICUBIC); f.export("Lightning bolt second hand", sr)
hub = canvas(); d = ImageDraw.Draw(hub); d.ellipse((217, 217, 233, 233), fill=(16, 33, 46), outline=(224, 233, 238), width=2); f.save("ts_hub", hub); f.img("ts_hub"); f.export("Hand hub", hub)
N.icon("phone", f.dr+"/ts_phone.png", (170, 203, 223), 27); f.img("ts_phone", 87, 213, 27, 27, launch="PHONE")
icon = canvas(); icon.alpha_composite(Image.open(f.dr+"/ts_phone.png"), (87, 213)); f.export("Phone shortcut", icon)
prev = bg.copy()
for layer in (frames[7], dial, datebg, dt, gauge, ng, info, hl, sr, hub, icon): prev.alpha_composite(layer)
assert len(frames) <= 60 and all(im.size == (450, 450) for im in frames)
apk = f.finish(prev); assert os.path.getsize(apk) < 6*1024*1024; print(apk)
