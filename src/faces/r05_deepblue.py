"""R05 DeepBlue: a code-drawn, live dive computer beneath the reef."""
from kit import *

f = Face(5, "DeepBlue")
bg = grad(S, S, [(0, (3, 48, 73)), (.45, (2, 24, 47)), (1, (1, 8, 19))])
f.save("db_bg", bg, lossy=True); f.img("db_bg"); f.export("Deep water", bg)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
frames = []
for i in range(20):
    t = i / 20 * math.tau; L = canvas(); d = ImageDraw.Draw(L)
    for x, width, phase in [(100, 40, 0), (210, 24, 1), (330, 55, 2)]:
        sway = 24 * math.sin(t + phase)
        d.polygon([(x-12, 0), (x+12, 0), (x+width+sway, 390), (x-width+sway, 390)], fill=(70, 205, 226, 17))
    L = blur(L, 12); d = ImageDraw.Draw(L)
    for j in range(15):
        y = 450 - ((i / 20 * 450 + j * 73) % 450); x = 55 + (j * 79) % 345 + 5 * math.sin(t+j)
        r = 2 + j % 4
        d.ellipse((x-r, y-r, x+r, y+r), outline=(130, 230, 248, 90), width=1)
        d.arc((x-r+1, y-r+1, x+r-1, y+r-1), 210, 290, fill=(220, 255, 255, 150))
    f.save(f"db_water{i:02d}", L, lossy=True); frames.append(L)
f.loop("db_water", 20, 8); f.xml('</Group>'); f.export("Swaying rays and rising bubbles", frames[8])
reef = canvas(); d = ImageDraw.Draw(reef); rg = np.random.default_rng(505)
for side in (0, 1):
    for j in range(19):
        x = rg.uniform(20, 125) if side == 0 else rg.uniform(325, 430); y = rg.uniform(360, 435); h = rg.uniform(20, 85)
        col = (10, 58, 68, 255) if j % 2 else (8, 37, 55, 255)
        d.line([(x, 450), (x, y-h)], fill=col, width=4)
        for k in range(3):
            yy = y-h+k*16; dx = (-1 if k%2 else 1)*(12+k*3)
            d.line([(x, yy+16), (x+dx, yy), (x+dx, yy-12)], fill=col, width=3)
f.save("db_reef", reef); f.img("db_reef"); f.export("Branching coral silhouettes", reef)
dial = canvas(); d = ImageDraw.Draw(dial)
d.ellipse((71, 71, 379, 379), outline=(28, 91, 111, 200), width=10)
for j in range(12):
    a = j*math.tau/12-math.pi/2
    d.line([(225+166*math.cos(a),225+166*math.sin(a)), (225+173*math.cos(a),225+173*math.sin(a))], fill=(112, 185, 199), width=2)
d.line((352, 163, 352, 279), fill=(69, 133, 150), width=2)
for y in range(163, 280, 19): d.line((348, y, 356, y), fill=(104, 176, 190))
for txt, y in [("DIVE / MIN", 157), ("AIR", 321)]: over(dial, text_img(txt, "consola.ttf", 12, (111, 191, 204), xy=(225,y)))
f.save("db_dial", dial); f.img("db_dial"); f.export("Dive instrument markings", dial)
f.xml(arc(71,71,308,308,-90,"-90+360*([HOUR_1_12]+[MINUTE]/60)/12", "#ff75e4e9", thick=10, amb=105))
ring = canvas(); ImageDraw.Draw(ring).arc((71,71,379,379), -90, -90+360*(10+8/60)/12, fill=(117,228,233), width=10)
f.export("Live hour ring at 10 08", ring)
w,h = cell_sets(f.dr, "db_digit", lambda c: text_img(c, "bahnschrift.ttf", 110, (222,255,255), canvas_size=(72,125)),72,125)
pos=[(146,171),(218,171)]; f.xml(two_digit_at("db_digit",w,h,pos,"[MINUTE]",amb=145))
time = canvas()
for c,xy in zip("08",pos): over(time, Image.open(f"{f.dr}/db_digit{c}.png"),xy)
f.export("Big live minutes", time)
bubble=canvas(16,16); ImageDraw.Draw(bubble).ellipse((2,2,13,13),outline=(197,255,255),width=2)
f.save("db_second",glow(bubble,2)); f.img("db_second",344,210,16,16,tr=[("y","271-116*([SECOND]+[SECOND_MILLISECOND]/1000)/60")])
sec=canvas(); over(sec,bubble,(344,209)); f.export("Seconds bubble gauge",sec)
os.makedirs(f.res+"/font",exist_ok=True); shutil.copyfile(FONTS+"consola.ttf",f.res+"/font/db_mono.ttf")
datexml=fx.text(109,112,232,25,"DAY %s %s",["[DAY_Z]","[MONTH_S]"],17,"#ffc6edf0",amb=110).replace('family="SYNC_TO_DEVICE"','family="db_mono"')
f.xml(datexml); date=text_img("DAY 07 NOV","consola.ttf",17,(198,237,240),xy=(225,125)); f.export("Monospaced live date",date)
f.text(105,282,240,27,"DEPTH %s m",["[STEP_COUNT]"],19,"#ffd6f6f6",amb=110)
info=text_img("DEPTH 6,432 m","segoeui.ttf",19,(214,246,246),xy=(225,295))
tank=canvas(114,13); ImageDraw.Draw(tank).rounded_rectangle((1,1,112,11),radius=4,outline=(100,168,180),width=1)
f.save("db_tank",tank); f.img("db_tank",168,338,114,13)
air=canvas(108,7,(109,222,211,255)); f.save("db_air",air); f.img("db_air",171,341,108,7,pivot=(0,.5),tr=[("scaleX","clamp([BATTERY_PERCENT]/100,0,1)")])
over(info,tank,(168,338)); over(info,air.crop((0,0,82,7)),(171,341)); f.export("Depth steps and live air tank",info)
N.icon("msg",f.dr+"/db_msg.png",(119,222,231),30); f.img("db_msg",210,365,30,30,launch="MESSAGE"); icon=canvas(); over(icon,Image.open(f.dr+"/db_msg.png"),(210,365)); f.export("Message launch",icon)
preview=canvas()
for _,im,xy in f.layers: over(preview,im,xy)
assert len(frames)+16<=60 and time.getbbox() is not None
f.tap_fx(5); apk=f.finish(preview); assert os.path.getsize(apk)<6*1024*1024; print(apk)
