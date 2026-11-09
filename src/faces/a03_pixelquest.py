"""A03 Pixel Quest - an 8-bit adventure face: a little explorer runs through a scrolling pixel world, time is the 'score', steps are 'coins',
battery is 'lives' (hearts). Tap = LEVEL UP (coin shower + pixel fireworks). Every pixel drawn by code (own sprite, own scene, system font rasterised without anti-alias)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(__file__))
from kit import *
rg = np.random.default_rng(8); U = 5            # logical pixel = 5 screen pixels (90 x 90 logical canvas)
PAL = {".": None, "k": (24, 18, 40), "h": (92, 150, 255), "s": (255, 205, 160), "r": (255, 70, 90), "b": (60, 90, 200), "w": (255, 255, 255), "y": (255, 214, 70), "g": (70, 200, 110), "G": (36, 130, 80), "d": (120, 78, 60), "D": (80, 50, 44), "c": (180, 220, 255), "p": (255, 130, 190), "o": (255, 150, 60)}
def sprite(rows, unit=U):
    h, w = len(rows), len(rows[0]); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); px = im.load()
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if PAL.get(ch): px[x, y] = PAL[ch] + (255,)
    return im.resize((w * unit, h * unit), Image.NEAREST)
HERO = [["....kkkkkk....", "...khhhhhhk...", "..khhhhhhhhk..", "..khhsssshhk..", "..khsksskshk..", "..khsssssshk..", "...kssssssk...", "..rrkbbbbkk...", ".rr.kbbbbbk...", ".r..kbbbbbk...", "....kbbbbk....", "....kbk.kbk...", "...kkk..kkk...", "..............."],
        ["....kkkkkk....", "...khhhhhhk...", "..khhhhhhhhk..", "..khhsssshhk..", "..khsksskshk..", "..khsssssshk..", "...kssssssk...", "...kbbbbbkk...", "..rrkbbbbbk...", ".rr.kbbbbbk...", "....kbbbbk....", "....kbbkkbk...", "...kkk..kkk...", "..............."]]
COIN = [["..yyyy..", ".yyyyyy.", "yyywyyyy", "yywyyyyy", "yywyyyyy", "yyyyyyyy", ".yyyyyy.", "..yyyy.."], ["...yy...", "..yyyy..", "..ywyy..", "..ywyy..", "..yyyy..", "..yyyy..", "..yyyy..", "...yy..."]]
HEART = ["..kk..kk..", ".kppkkppk.", "kppwppppok", "kpppppppok", ".kppppppk.", "..kppppk..", "...kppk...", "....kk...."]
HEART_E = ["..kk..kk..", ".k..kk..k.", "k........k", "k........k", ".k......k.", "..k....k..", "...k..k...", "....kk...."]
CASTLE = ["k.k.k..k.k.k", "kdkdk..kdkdk", "kdddkkkkdddk", "kdddddddddk", "kddkkdkkddk", "kddk.dk.kdk", "kddkkdkkddk", "kdddddddddk", "kdddkkkdddk", "kdddk.kdddk", "kdddk.kdddk", "kDDDkkkDDDk"]

def scene_frames(n=8):
    out = []
    for i in range(n):
        sk = grad(90, 90, [(0, (14, 10, 52)), (.5, (60, 40, 120)), (.72, (255, 130, 120)), (1, (255, 190, 110))]); im = sk.copy(); d = ImageDraw.Draw(im)
        for (x, y, b) in STARS: d.point((x, y), fill=(255, 255, 255, 255) if (i + b) % 4 else (150, 150, 200, 255))
        d.ellipse([66, 12, 80, 26], fill=(255, 240, 200, 255)); d.ellipse([70, 10, 82, 22], fill=(14, 10, 52, 0))
        for x in range(0, 90):  # hills (static)
            hh = int(8 + 5 * math.sin(x / 9.0) + 3 * math.sin(x / 4.0)); d.line([(x, 62 - hh), (x, 62)], fill=(48, 60, 130, 255))
        for x in range(0, 90):
            hh = int(4 + 3 * math.sin(x / 6.0 + 1)); d.line([(x, 62 - hh), (x, 62)], fill=(36, 100, 120, 255))
        d.rectangle([0, 66, 89, 89], fill=(120, 78, 60, 255)); d.rectangle([0, 66, 89, 68], fill=(70, 200, 110, 255)); d.rectangle([0, 69, 89, 69], fill=(36, 130, 80, 255))
        for k in range(-2, 14):  # ground bricks scroll left by 1px per frame, period 8px = n frames (seamless)
            bx = k * 8 - i
            d.rectangle([bx, 72, bx + 6, 76], fill=(150, 98, 72, 255)); d.rectangle([bx + 4, 80, bx + 10, 84], fill=(150, 98, 72, 255)); d.line([(bx, 77), (bx + 7, 77)], fill=(80, 50, 44, 255))
        out.append(im.convert("RGB").resize((450, 450), Image.NEAREST))
    return out
STARS = [(int(rg.integers(0, 90)), int(rg.integers(0, 40)), int(rg.integers(0, 4))) for _ in range(40)]

def pixfont(ch, size, scale, col, shadow=(24, 18, 40), mode="1"):
    f = ImageFont.truetype(FONTS + "consolab.ttf", size); bb = f.getbbox("0"); w = bb[2] + 2; h = size + 2
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im); d.fontmode = "1"; d.text((1, 0), ch, font=f, fill=255)
    big = im.resize((w * scale, h * scale), Image.NEAREST); out = Image.new("RGBA", (w * scale + scale, h * scale + scale), (0, 0, 0, 0))
    bm = big.point(lambda v: 255 if v > 100 else 0); ms = Image.new("L", out.size, 0); ms.paste(bm, (scale, scale)); mf = Image.new("L", out.size, 0); mf.paste(bm, (0, 0))
    out.paste(Image.new("RGBA", out.size, shadow + (255,)), (0, 0), ms); out.paste(Image.new("RGBA", out.size, col + (255,)), (0, 0), mf); return out

f = Face(3, "PixelQuest", "A"); fr = scene_frames(8)
for i, im in enumerate(fr): f.save(f"s{i:02d}", im, lossy=True, q=92)
f.loop("s", 8, 8); f.export("Pixel world (sky, hills, ground)", fr[0])
f.save("hero0", sprite(HERO[0])); f.save("hero1", sprite(HERO[1]))
f.xml('    <PartAnimatedImage x="70" y="260" width="75" height="70"><AnimationController play="ON_VISIBLE" repeat="TRUE" /><SequenceImages frameRate="6" thumbnail="hero0"><Image resource="hero0" /><Image resource="hero1" /></SequenceImages></PartAnimatedImage>\n')
f.save("castle", sprite(CASTLE, 7)); f.img("castle", 330, 246, 84, 84); hl = canvas(); hl.alpha_composite(Image.open(f.dr + "/hero0.png"), (70, 260)); hl.alpha_composite(Image.open(f.dr + "/castle.png"), (330, 246)); f.export("Hero + castle", hl)
# a drifting cloud made of pixels
cl = canvas(900, 120); cd = ImageDraw.Draw(cl)
for cx_ in (80, 460, 700):
    for (dx, dy, w, h) in ((0, 14, 60, 12), (10, 4, 40, 12), (22, 0, 20, 8)): cd.rectangle([cx_ + dx, 10 + dy, cx_ + dx + w, 10 + dy + h], fill=(255, 230, 240, 235))
cl = cl.resize((900, 120), Image.NEAREST); f.save("cloud", cl); f.img("cloud", -450, 150, 900, 120, tr=[("x", f"-450*fract({TSEC}/70)")])
# time as the SCORE: pixel digits at the top
size, scale = 16, 5
tmp = pixfont('0', size, scale, (255, 220, 70)); w, h = tmp.size
def _cell(ch):
    base = Image.new("RGBA", (w, h), (0, 0, 0, 0)); base.alpha_composite(pixfont(ch, size, scale, (255, 220, 70) if ch != ":" else (255, 255, 255)).crop((0, 0, w, h)), (0, 0)); return base
cell_sets(f.dr, "t", _cell, w, h)
pos = [(66 + k * (w - 6) + (14 if k >= 2 else 0), 60) for k in range(4)]; colon = (66 + 2 * (w - 6) + 14 - (w - 6) // 2 + 4, 60)
x0 = 225 - 2 * w
pos = [(x0, 64), (x0 + w - 8, 64), (x0 + 2 * (w - 8) + 24, 64), (x0 + 3 * (w - 8) + 24, 64)]; colon = (x0 + 2 * (w - 8) + 8 - w // 2 + 6, 64)
f.xml(time_at("t", w, h, pos, colon=colon, amb=150)); tl = sim_time(f.dr, "t", w, h, pos, colon); f.export("Time (score)", tl)
# date as a pixel caption: weekday sprite / day digits / month sprite
DAYS = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]; MON = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
def word(txt, sc=3):
    ims = [pixfont(c, 10, sc, (255, 255, 255)) for c in txt]; W = sum(i.width - sc for i in ims) + sc; I = Image.new("RGBA", (W, ims[0].height), (0, 0, 0, 0)); x = 0
    for i in ims: I.alpha_composite(i, (x, 0)); x += i.width - sc
    return I
ww = word("MMM"); WW, HH = ww.size; xs = 225 - WW - 34; DX = xs; DATE_Y = 152
for k, t in enumerate(DAYS):
    f.save(f"dw{k}", word(t).resize((WW, HH))); f.img(f"dw{k}", xs, DATE_Y, WW, HH, alpha=0, tr=[("alpha", f"([DAY_OF_WEEK] == {k + 1}) ? 255 : 0")])
for k, t in enumerate(MON): f.save(f"mw{k}", word(t).resize((WW, HH))); f.img(f"mw{k}", 225 + 34, DATE_Y, WW, HH, alpha=0, tr=[("alpha", f"([MONTH] == {k + 1}) ? 255 : 0")])
for d in range(10): f.save(f"dd{d}", pixfont(str(d), 10, 3, (255, 255, 255)))
dw_, dh_ = Image.open(f.dr + "/dd0.png").size
f.xml(two_digit_at("dd", dw_, dh_, [(225 - dw_ + 2, DATE_Y), (225 + 2 - 2, DATE_Y)], "[DAY]", amb=0).replace('value="0"', 'value="120"'))
dl = canvas(); dl.alpha_composite(word("SAT"), (xs, DATE_Y)); dl.alpha_composite(word("07"), (225 - 18, DATE_Y)); dl.alpha_composite(word("NOV"), (225 + 34, DATE_Y)); f.export("Date (pixel caption)", dl)
# steps = coins (5 digits, leading zeros) with a spinning coin; battery = hearts (5 lives)
f.save("coin0", sprite(COIN[0], 4)); f.save("coin1", sprite(COIN[1], 4)); f.xml('    <PartAnimatedImage x="116" y="304" width="32" height="32"><AnimationController play="ON_VISIBLE" repeat="TRUE" /><SequenceImages frameRate="4" thumbnail="coin0"><Image resource="coin0" /><Image resource="coin1" /></SequenceImages></PartAnimatedImage>\n')
for d in range(10): f.save(f"cd{d}", pixfont(str(d), 12, 3, (255, 255, 255)))
cw_, ch_ = Image.open(f.dr + "/cd0.png").size; cx0 = 160
for k in range(5):
    p = 10 ** (4 - k)
    for d in range(10): f.img(f"cd{d}", cx0 + k * (cw_ - 4), 302, cw_, ch_, alpha=0, tr=[("alpha", f"(floor([STEP_COUNT]/{p})%10 == {d}) ? 255 : 0")])
f.save("hf", sprite(HEART, 4)); f.save("he", sprite(HEART_E, 4)); hw = 36
for k in range(5):
    x = 120 + k * 44; f.img("he", x, 342, hw, 28); f.img("hf", x, 342, hw, 28, alpha=0, tr=[("alpha", f"([BATTERY_PERCENT] > {k * 20}) ? 255 : 0")])
st = canvas(); st.alpha_composite(Image.open(f.dr + "/coin0.png"), (116, 304)); [st.alpha_composite(pixfont(c, 12, 3, (255, 255, 255)), (cx0 + k * (cw_ - 4), 302)) for k, c in enumerate("00432")]
[st.alpha_composite(Image.open(f.dr + ("/hf.png" if k < 4 else "/he.png")).resize((36,28), Image.NEAREST), (120 + k * 44, 342)) for k in range(5)]; f.export("Coins + hearts", st)
def pix_icon(kind, col, name):
    N.icon(kind, f.dr + "/_i.png", col, 48); im = Image.open(f.dr + "/_i.png").convert("RGBA").resize((12, 12), Image.BOX); a = im.split()[3].point(lambda v: 255 if v > 90 else 0); im.putalpha(a); f.save(name, im.resize((48, 48), Image.NEAREST))
# tap = LEVEL UP: coin shower + pixel fireworks + banner
lv = []
for i in range(14):
    t = (i + 1) / 14; L = Image.new("RGBA", (90, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k in range(10):
        x = 8 + k * 8 + int(3 * math.sin(k + t * 9)); y = int(-6 + t * 66 * (.7 + .06 * k)); fr_ = COIN[int(t * 10 + k) % 2]; sp = Image.new("RGBA", (8, 8), (0, 0, 0, 0)); px = sp.load()
        for yy, r in enumerate(fr_):
            for xx, ch in enumerate(r):
                if PAL.get(ch): px[xx, yy] = PAL[ch] + (255,)
        L.alpha_composite(sp, (x, y)) if 0 <= y < 82 else None
    for k in range(12):
        a = k * 30 + 10; r_ = 4 + 24 * t; x = 45 + r_ * math.cos(math.radians(a)); y = 34 + r_ * math.sin(math.radians(a)) * .8
        if t < .9: d.rectangle([x, y, x + 1, y + 1], fill=[(255, 214, 70, 255), (255, 70, 90, 255), (110, 220, 255, 255), (255, 255, 255, 255)][k % 4])
    L = L.resize((450, 450), Image.NEAREST)
    if .12 < t < .85:
        bn = pixfont("L", 12, 1, (255, 255, 255)); txt = Image.new("RGBA", (260, 40), (0, 0, 0, 0)); x = 0
        for c in "LEVEL UP!":
            g = pixfont(c, 14, 4, (255, 214, 70)); txt.alpha_composite(g, (x, 0)); x += g.width - 6
        L.alpha_composite(txt.crop((0, 0, x + 6, 70)), (225 - (x + 6) // 2, 180 - int(10 * math.sin(math.pi * t))))
    f.save(f"lv{i:02d}", L, lossy=True, q=85); lv.append(L)
f.tap("lv", 14, 14)
# (placed AFTER the full-screen LEVEL UP tap layer so these buttons stay on top and receive their own taps)
# PLAY button: pixel-art green button with a triangle -> launches the real touch game app (apps/pixel-quest-android, com.nightglass.pixelquestgame)
pb = Image.new("RGBA", (16, 11), (0, 0, 0, 0)); pd = ImageDraw.Draw(pb); pd.rectangle([1, 0, 14, 10], fill=(24, 120, 60, 255)); pd.rectangle([0, 1, 15, 9], fill=(24, 120, 60, 255)); pd.rectangle([2, 1, 13, 8], fill=(70, 220, 110, 255)); pd.rectangle([2, 8, 13, 8], fill=(40, 170, 80, 255))
for k in range(5): pd.line([(6 + k * 0, 2 + k), (6 + 0, 2 + k)], fill=(255, 255, 255, 255)); pd.line([(6, 2 + k), (6 + min(k, 4 - k), 2 + k)], fill=(255, 255, 255, 255))
for r_, w_ in enumerate((1, 2, 3, 4, 3, 2, 1)): pd.line([(6, 2 + r_), (6 + w_ - 1, 2 + r_)], fill=(255, 255, 255, 255))
f.save("ic_play", pb.resize((64, 44), Image.NEAREST)); f.img("ic_play", 193, 370, 64, 34, launch="com.nightglass.pixelquestgame/com.nightglass.pixelquestgame.GameActivity")
pix_icon("bell", (255, 214, 70), "ic_bell"); f.img("ic_bell", 262, 370, 28, 28, launch="CALENDAR"); pix_icon("msg", (110, 220, 255), "ic_msg"); f.img("ic_msg", 160, 370, 28, 28, launch="MESSAGE")
prev = fr[0].convert("RGBA"); [prev.alpha_composite(l) for l in (hl, tl, dl, st)]; print(f.finish(prev))
