"""R08 Fireflies: code-drawn moonlit meadow, handwritten time and a lunar battery."""
from kit import *

f = Face(8, "Fireflies")
rg = np.random.default_rng(108)
bg = grad(S, S, [(0, (4, 12, 24)), (.6, (12, 31, 33)), (1, (3, 12, 14))])
bg.alpha_composite(radial(S, S, 300, 104, 145, [(0, (130, 173, 159, 65)), (1, (0, 0, 0, 0))]))
d = ImageDraw.Draw(bg)
for _ in range(70):
    x, y = rg.uniform(20, 430), rg.uniform(20, 210)
    d.ellipse((x, y, x+1, y+1), fill=(177, 207, 200, 110))
d.ellipse((264, 68, 336, 140), fill=(217, 230, 200))
for _ in range(22):
    x, y = rg.uniform(275, 326), rg.uniform(79, 129); r = rg.uniform(1, 5)
    if math.hypot(x-300, y-104) < 31: d.ellipse((x-r, y-r, x+r, y+r), fill=(187, 204, 178, 170))
for x, y, h in [(24, 340, 240), (63, 350, 179), (405, 348, 218), (438, 365, 260)]:
    d.line((x, y, x+5, y-h), fill=(3, 13, 19), width=8)
    for j in range(8):
        yy = y-h+25+j*22; spread = 13+j*6
        d.polygon([(x+4, yy-30), (x-spread, yy+35), (x+spread, yy+35)], fill=(3, 15, 20))
d.polygon([(0, 367), (90, 345), (180, 361), (280, 352), (450, 337), (450, 450), (0, 450)], fill=(4, 18, 17))
for _ in range(240):
    x, y = rg.uniform(0, 450), rg.uniform(366, 450)
    d.line((x, y, x+rg.uniform(-8, 8), y-rg.uniform(9, 28)), fill=(19, 44, 32), width=1)
f.save("ff_bg", bg, lossy=True)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="35" />')
f.img("ff_bg"); f.xml('</Group>'); f.export("Moonlit meadow and trees", bg)
mist = canvas(); md = ImageDraw.Draw(mist)
for y, x in [(330, 180), (350, 280), (372, 100)]: md.ellipse((x-220, y-8, x+200, y+10), fill=(126, 176, 163, 37))
mist = blur(mist, 11); f.save("ff_mist", mist)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
f.img("ff_mist", tr=[("x", f"5*sin({TSEC}*0.3)")]); f.export("Ground mist", mist)
flies = [(rg.uniform(55, 395), rg.uniform(140, 378), rg.uniform(0, 2*math.pi)) for _ in range(27)]
frames = []
for i in range(24):
    t = i/24*2*math.pi; im = canvas(); dd = ImageDraw.Draw(im)
    for x, y, p in flies:
        xx, yy = x+9*math.sin(t+p), y+7*math.cos(t+p); a = int(30+225*((1+math.sin(t*2+p))/2)**3)
        dd.ellipse((xx-2, yy-2, xx+2, yy+2), fill=(218, 252, 121, a))
    im = glow(im, 4, 2); f.save(f"ff_loop{i:02d}", im, lossy=True); frames.append(im)
f.loop("ff_loop", 24, 8); f.xml('</Group>'); f.export("Drifting blinking fireflies", frames[8])
w, h = 68, 104
def digit(ch):
    return text_img(ch, "segoesc.ttf", 79, (233, 255, 182), glow_r=3, canvas_size=(w, h))
cell_sets(f.dr, "ff_digit", digit, w, h)
pos = [(75, 204), (139, 188), (231, 188), (295, 204)]
f.xml(time_at("ff_digit", w, h, pos, colon=(185, 190), amb=135))
tl = sim_time(f.dr, "ff_digit", w, h, pos, (185, 190)); f.export("Handwritten time on a gentle arc", tl)
leaf = canvas(); dd = ImageDraw.Draw(leaf)
dd.polygon([(155, 321), (174, 306), (265, 303), (290, 318), (269, 333), (178, 334)], fill=(37, 67, 43), outline=(116, 147, 76))
dd.line((169, 329, 277, 326), fill=(96, 123, 63), width=1)
f.save("ff_leaf", leaf); f.img("ff_leaf"); f.export("Leaf date tag", leaf)
f.text(164, 308, 116, 23, "%s %s", ["[DAY_OF_WEEK_S]", "[DAY_Z]"], 13, "#ffe2ebbd", amb=120)
dt = text_img("SAT 07", "segoeui.ttf", 13, (226, 235, 189), xy=(222, 319)); f.export("Live date", dt)
info = canvas()
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="110" />')
for phase in range(8):
    im = canvas(38, 38); dd = ImageDraw.Draw(im); dd.ellipse((3, 3, 35, 35), fill=(33, 52, 49))
    yy, xx = np.mgrid[:38, :38]; u = (xx-19)/16; v = (yy-19)/16
    inside = u*u+v*v <= 1; fraction = phase/7
    lit = inside & (u >= (1-2*fraction)*np.sqrt(np.clip(1-v*v, 0, 1)))
    a = np.asarray(im).copy(); a[lit] = (226, 239, 181, 255); im = Image.fromarray(a)
    f.save(f"ff_phase{phase}", im)
    f.img(f"ff_phase{phase}", 267, 334, 38, 38, alpha=0, tr=[("alpha", f"(min(7,floor(clamp([BATTERY_PERCENT],0,100)*8/100)) == {phase}) ? 255 : 0")])
    if phase == 5: info.alpha_composite(im, (267, 334))
f.xml('</Group>')
f.text(124, 351, 131, 25, "%s steps", ["[STEP_COUNT]"], 15, "#ffb9d2a7")
f.text(262, 373, 49, 18, "%s%%", ["[BATTERY_PERCENT]"], 11, "#ffb9d2a7")
info.alpha_composite(text_img("6,432 steps", "segoeui.ttf", 15, (185, 210, 167), xy=(190, 364)))
info.alpha_composite(text_img("72%", "segoeui.ttf", 11, (185, 210, 167), xy=(286, 382))); f.export("Steps and eight phase moon battery", info)
N.icon("msg", f.dr+"/ff_msg.png", (191, 222, 146), 26); f.img("ff_msg", 212, 96, 26, 26, launch="MESSAGE")
icon = canvas(); icon.alpha_composite(Image.open(f.dr+"/ff_msg.png"), (212, 96)); f.export("Message shortcut", icon)
prev = bg.copy()
for layer in (mist, frames[8], tl, leaf, dt, info, icon): prev.alpha_composite(layer)
assert len(frames)+16 <= 60 and all(im.size == (450, 450) for im in frames)
f.tap_fx(8); apk = f.finish(prev); assert os.path.getsize(apk) < 6*1024*1024; print(apk)
