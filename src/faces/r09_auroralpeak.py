"""R09 Aurora Peak: gradient condensed time over code-drawn aurora and snow peaks."""
from kit import *
import xml.etree.ElementTree as ET

f = Face(9, "AuroraPeak"); preview = canvas(); rng = np.random.default_rng(909)


def layer(name, im, amb=50):
    f.save(name, im, lossy=im.mode == "RGB")
    f.xml(f'<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="{amb}" />'); f.img(name); f.xml('</Group>')
    f.export(name, im); preview.alpha_composite(im.convert("RGBA"))


bg = grad(S, S, [(0, (4, 11, 27)), (.65, (15, 27, 51)), (1, (25, 45, 66))]); d = ImageDraw.Draw(bg)
for _ in range(130):
    x, y = rng.uniform(20, 430), rng.uniform(20, 315); r = rng.choice([.5, .8, 1.1]); d.ellipse((x-r, y-r, x+r, y+r), fill=(190, 220, 229, int(rng.integers(80, 220))))
layer("r09_polar_stars", bg.convert("RGB"))
yy, xx = np.mgrid[:S, :S].astype("float32"); frames = []
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
for i in range(24):
    t = math.tau*i/24; out = canvas()
    for j, col in enumerate([(65, 246, 158), (97, 209, 220), (221, 81, 202)]):
        ridge = 106+j*27+36*np.sin(xx/87+t+j*1.4)+12*np.sin(xx/33-t+j)
        height = yy-ridge
        rays = (.35+.65*np.sin(xx/9 + .9*np.sin(xx/52+t)+j)**2)
        a = np.exp(-np.maximum(0, -height)/48)*np.exp(-np.maximum(0, height)/7)*rays
        a *= (1-np.clip((yy-230)/70, 0, 1)) * (np.sin(np.pi*xx/450)**.6) * 106
        im = Image.fromarray(np.dstack([xx*0+col[0], xx*0+col[1], xx*0+col[2], a]).astype("uint8"), "RGBA"); out.alpha_composite(blur(im, 1.4))
    f.save(f"r09_aurora{i:02}", out, lossy=True); frames.append(out)
f.loop("r09_aurora", 24, 8)
twinkle = canvas(); d = ImageDraw.Draw(twinkle)
for x, y in [(268, 63), (329, 154), (114, 85)]: d.line((x-2, y, x+2, y), fill=(213, 248, 243, 255)); d.line((x, y-2, x, y+2), fill=(213, 248, 243, 255))
f.save("r09_twinkle", twinkle); f.img("r09_twinkle", tr=[("alpha", f"110+100*sin({TSEC}*.8)")]); f.xml('</Group>')
f.export("Aurora curtains", frames[6]); preview.alpha_composite(frames[6]); f.export("Twinkling stars", twinkle); preview.alpha_composite(twinkle)
mountains = canvas(); d = ImageDraw.Draw(mountains)
for pts, col in [([(0,335),(73,245),(127,285),(216,216),(286,290),(345,248),(450,338)], (56,79,101)), ([(0,379),(85,306),(146,348),(279,253),(367,340),(450,294)], (31,51,73)), ([(0,432),(97,365),(186,390),(337,306),(450,397)], (18,34,53))]:
    d.polygon(pts+[(450,450),(0,450)], fill=col+(255,))
for pts in [[(73,245),(44,281),(71,273),(83,284),(93,270)], [(216,216),(168,254),(193,248),(212,260),(227,240),(252,260)], [(279,253),(234,287),(268,278),(282,294),(298,279)], [(337,306),(304,334),(331,327),(349,339),(361,329)]]:
    d.polygon(pts, fill=(168, 198, 211, 255))
d.line([(279,255),(294,308),(327,333)], fill=(96,128,151,255), width=2)
layer("r09_snowy_mountains", mountains)
shade = grad(S, S, [(0, (3, 9, 23, 0)), (.25, (3, 9, 23, 55)), (.65, (3, 9, 23, 110)), (1, (3, 9, 23, 0))]); layer("r09_time_contrast", shade, 0)
w, h = 80, 128


def digit(c):
    # Horizontal compression keeps Bahnschrift's strokes crisp in a condensed cell.
    mask = Image.new("L", (108*3, h*3)); d = ImageDraw.Draw(mask)
    d.text((162, h*1.5), c, font=font("bahnschrift.ttf", 143*3), anchor="mm", fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    im = grad(w, h, [(0, (166, 255, 187)), (.42, (100, 238, 222)), (.72, (150, 196, 248)), (1, (238, 140, 222))]); im.putalpha(mask); return im


cell_sets(f.dr, "r09_digit", digit, w, h); pos = [(101, 87), (180, 87), (101, 212), (180, 212)]
f.xml(time_at("r09_digit", w, h, pos, amb=150)); im = sim_time(f.dr, "r09_digit", w, h, pos, None); f.export("Aurora gradient stacked time", im); preview.alpha_composite(im)
rule = canvas(); ImageDraw.Draw(rule).line((290, 132, 290, 316), fill=(144, 196, 209, 130), width=1); layer("r09_date_rule", rule, 65)
f.xml('<PartText x="242" y="210" width="180" height="26" pivotX="0.5" pivotY="0.5"><Transform target="angle" value="90" /><Text align="CENTER"><Font family="SYNC_TO_DEVICE" size="17" color="#ffbde6e4"><Template>%s · %s %s<Parameter expression="[DAY_OF_WEEK_S]" /><Parameter expression="[DAY_Z]" /><Parameter expression="[MONTH_S]" /></Template></Font></Text><Variant mode="AMBIENT" target="alpha" value="115" /></PartText>')
date = text_img("MON · 07 NOV", "corbel.ttf", 17, (189, 230, 228), canvas_size=(180,26)).rotate(-90, expand=True)
im = canvas(); im.alpha_composite(date, (319, 133)); f.export("Vertical calendar", im); preview.alpha_composite(im)
track = canvas(); ImageDraw.Draw(track).rounded_rectangle((128, 355, 322, 358), radius=1, fill=(98, 136, 154, 120)); layer("r09_daylight_track", track, 70)
line = canvas(194,4); ImageDraw.Draw(line).rectangle((0,0,193,3), fill=(147, 235, 201, 255)); f.save("r09_daylight", line)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="120" />'); f.img("r09_daylight", 128, 355, 194, 4, pivot=(0,.5), tr=[("scaleX", "([HOUR_0_23]*60+[MINUTE])/1440")]); f.xml('</Group>')
im = canvas(); im.alpha_composite(line.resize((round(194*608/1440),4)), (128,355)); f.export("Daylight elapsed", im); preview.alpha_composite(im)
f.text(119, 367, 212, 22, "%s steps  ·  %s%%", ["[STEP_COUNT]", "[BATTERY_PERCENT]"], 13, "#ffb5d6dc")
im = text_img("6,432 steps  ·  76%", "corbel.ttf", 13, (181,214,220), xy=(225,378)); f.export("Steps and battery", im); preview.alpha_composite(im)
N.icon("msg", f.dr+"/r09_message.png", (135, 234, 199), 28); f.img("r09_message", 310, 322, 28, 28, launch="MESSAGE")
im = canvas(); im.alpha_composite(Image.open(f.dr+"/r09_message.png"), (310,322)); f.export("Message shortcut", im); preview.alpha_composite(im)
f.tap_fx(9); ET.fromstring('<Scene>'+f.body+'</Scene>'); assert len(frames)+16 <= 60
apk = f.finish(preview); assert os.path.getsize(apk) < 6_000_000; print(apk)
