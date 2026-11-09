"""R07 EmberNight: a handmade 5x7 ember clock above a pine camp."""
from kit import *

BITS=["01110/10001/10011/10101/11001/10001/01110","00100/01100/00100/00100/00100/00100/01110","01110/10001/00001/00010/00100/01000/11111","11110/00001/00001/01110/00001/00001/11110","00010/00110/01010/10010/11111/00010/00010","11111/10000/10000/11110/00001/00001/11110","01110/10000/10000/11110/10001/10001/01110","11111/00001/00010/00100/01000/01000/01000","01110/10001/10001/01110/10001/10001/01110","01110/10001/10001/01111/00001/00001/01110"]
assert len(BITS)==10 and all(len(rows:=b.split('/'))==7 and all(len(row)==5 for row in rows) for b in BITS)
f=Face(7,"EmberNight"); bg=grad(S,S,[(0,(9,12,19)),(.6,(16,17,24)),(1,(26,13,13))]); over(bg,radial(S,S,225,367,220,[(0,(235,74,12,115)),(.5,(92,37,20,50)),(1,(0,0,0,0))])); f.save("em_bg",bg,lossy=True); f.img("em_bg"); f.export("Night sky and campfire glow",bg)
forest=canvas(); d=ImageDraw.Draw(forest); rg=np.random.default_rng(707)
for depth in (0,1):
    for x in range(-12,475,23 if depth==0 else 39):
        h=rg.uniform(70,175); base=390+depth*38; col=(24,28,32) if depth==0 else (6,13,17)
        d.rectangle((x-2,base-h,x+2,450),fill=col)
        for k in range(6):
            y=base-h+k*h/7; w=(k+2)*h/27
            d.polygon([(x,y),(x-w,y+h*.24),(x+w,y+h*.24)],fill=col)
d.polygon([(0,420),(95,391),(170,415),(270,403),(360,398),(450,420),(450,450),(0,450)],fill=(9,12,15))
f.save("em_forest",forest); f.img("em_forest"); f.export("Layered pine forest",forest)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />'); frames=[]
for i in range(24):
    L=canvas(); d=ImageDraw.Draw(L); t=i*math.tau/24
    for j in range(24):
        p=(i/24+j*.137)%1; x=225+math.sin(t+j*2)*18*p+(j%5-2)*7; y=355-p*190; r=1+(j%3)*.4
        d.ellipse((x-r,y-r,x+r,y+r),fill=(255,133+j%3*30,47,int(230*(1-p))))
    for j,col in enumerate([(247,78,14),(255,153,39),(255,223,128)]):
        x=225+(j-1)*5; top=329+j*10+4*math.sin(t+j); width=15-j*4; tip=x+7*math.sin(t+j)
        points=[]
        for side in (1,-1):
            for u in np.linspace(0,1,24):
                v=u if side==1 else 1-u
                points.append(((1-v)**3*tip+3*(1-v)**2*v*(x+side*width)+3*(1-v)*v*v*(x+side*width)+v**3*x,(1-v)**3*top+3*(1-v)**2*v*(top+20)+3*(1-v)*v*v*377+v**3*372))
        d.polygon(points,fill=col)
    L=glow(L,4); f.save(f"em_fire{i:02d}",L,lossy=True); frames.append(L)
f.loop("em_fire",24,10); f.xml('</Group>'); f.export("Fire and drifting embers",frames[8])
digits=canvas(); pos=[(63,150),(136,150),(241,150),(314,150)]; expr=["floor([HOUR_0_23]/10)","[HOUR_0_23]%10","floor([MINUTE]/10)","[MINUTE]%10"]
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="135" />')
for number,b in enumerate(BITS):
    L=canvas(65,91); d=ImageDraw.Draw(L)
    for row,line in enumerate(b.split('/')):
        for col,on in enumerate(line):
            if on=='1':
                x=6+col*13; y=6+row*13; d.ellipse((x-4,y-4,x+4,y+4),fill=(255,181,84))
    L=glow(L,2,2); f.save(f"em_digit{number}",L)
    for slot,(x,y) in enumerate(pos): f.img(f"em_digit{number}",x,y,65,91,alpha=0,tr=[("alpha",f"({expr[slot]} == {number}) ? 255 : 0")])
for slot,(x,y) in enumerate(pos):
    over(digits,Image.open(f.dr+f"/em_digit{'1008'[slot]}.png"),(x,y))
    for number,b in enumerate(BITS):
        row=number%7; col=(number*3)%5
        if b.split('/')[row][col]!='1': continue
        dot=canvas(13,13); ImageDraw.Draw(dot).ellipse((2,2,10,10),fill=(255,236,166)); f.save(f"em_spark{slot}_{number}",glow(dot,2))
        f.img(f"em_spark{slot}_{number}",x+col*13,y+row*13,13,13,alpha=0,tr=[("alpha",f"({expr[slot]} == {number}) ? 90+110*abs(sin({TSEC}*2.3+{number+slot})) : 0")])
colon=canvas(); d=ImageDraw.Draw(colon)
for y in (177,216): d.ellipse((217,y-4,225,y+4),fill=(239,150,61))
f.save("em_colon",glow(colon,2)); f.img("em_colon"); over(digits,colon); f.xml('</Group>'); f.export("Live handmade 5x7 glowing dot time",digits)
label=text_img("EMBER / NIGHT","consola.ttf",12,(178,131,91),xy=(225,113)); f.save("em_label",label); f.img("em_label"); f.export("Ember night label",label)
plaque=canvas(); d=ImageDraw.Draw(plaque); d.polygon([(132,265),(307,261),(321,270),(314,297),(139,299),(128,286)],fill=(37,27,23),outline=(92,57,35))
for j in range(7): d.line((139,269+j*4,304-j%3*11,267+j*4),fill=(58,38,27),width=1)
f.save("em_wood",plaque); f.img("em_wood"); f.export("Charred wooden date plaque",plaque)
f.text(129,267,190,26,"%s  %s %s",["[DAY_OF_WEEK_S]","[DAY_Z]","[MONTH_S]"],15,"#ffdfb887",amb=110); date=text_img("SAT  07 NOV","consola.ttf",15,(223,184,135),xy=(225,280)); f.export("Live date on wood",date)
info=canvas()
for i in range(5):
    x=133+i*3; y=327-i*5
    for state in (0,1):
        log=canvas(47,10); d=ImageDraw.Draw(log); d.rounded_rectangle((1,1,45,8),radius=3,fill=(134,72,35) if state else (42,31,27),outline=(177,112,56) if state else (76,52,35)); d.ellipse((3,2,9,7),outline=(237,163,79) if state else (96,65,40)); f.save(f"em_log{i}_{state}",log)
        f.img(f"em_log{i}_{state}",x,y,47,10,**({"alpha":0,"tr":[("alpha",f"([STEP_COUNT] >= max(1,[STEP_GOAL])*{i+1}/5) ? 255 : 0")]} if state else {}))
        if state==(1 if i<3 else 0): over(info,log,(x,y))
f.text(109,340,99,23,"%s steps",["[STEP_COUNT]"],12,"#ffc5996d",amb=100); over(info,text_img("6,432 steps","segoeui.ttf",12,(197,153,109),xy=(158,351)))
f.text(257,312,85,25,"%s%%",["[BATTERY_PERCENT]"],18,"#ffdda66b",amb=100); over(info,text_img("76%","segoeuil.ttf",18,(221,166,107),xy=(300,324))); f.export("Stacked progress logs and battery",info)
N.icon("msg",f.dr+"/em_msg.png",(235,161,84),30); f.img("em_msg",285,347,30,30,launch="MESSAGE"); icon=canvas(); over(icon,Image.open(f.dr+"/em_msg.png"),(285,347)); f.export("Warm message launch",icon)
preview=canvas()
for _,im,xy in f.layers: over(preview,im,xy)
assert len(frames)+16<=60
f.tap_fx(7); apk=f.finish(preview); assert os.path.getsize(apk)<6*1024*1024; print(apk)
