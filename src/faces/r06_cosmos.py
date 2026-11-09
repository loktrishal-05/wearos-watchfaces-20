"""R06 Cosmos: live constellation clock over a procedural nebula."""
from kit import *

f=Face(6,"Cosmos"); yy,xx=np.mgrid[:S,:S]; n=noise(S,S,125,606,5)
cloud=np.clip((n-.26)*1.7,0,1)*np.exp(-((yy-210-75*np.sin(xx/110))/120)**2)
rgb=np.zeros((S,S,3))+[4,5,19]
rgb+=cloud[...,None]*np.stack([75+65*np.sin(xx/160),25+20*np.cos(yy/100),120+50*np.cos(xx/130)],-1)
bg=Image.fromarray(np.uint8(np.clip(rgb,0,255))).convert("RGBA"); d=ImageDraw.Draw(bg); rg=np.random.default_rng(606)
stars=[(rg.uniform(15,435),rg.uniform(15,435),rg.uniform(.7,1.7),rg.uniform(0,math.tau)) for _ in range(150)]
stars=[s for s in stars if not (135<s[0]<315 and (105<s[1]<138 or 265<s[1]<315 or 350<s[1]<410))]
for x,y,r,p in stars: d.ellipse((x-r,y-r,x+r,y+r),fill=(148,170,221,150))
f.save("co_bg",bg,lossy=True); f.img("co_bg"); f.export("Fractal violet blue pink nebula",bg)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />'); frames=[]
for i in range(24):
    L=canvas(); d=ImageDraw.Draw(L)
    for x,y,r,p in stars[::3]:
        a=int(80+150*(.5+.5*math.sin(i*math.tau/24+p))); d.ellipse((x-r,y-r,x+r,y+r),fill=(213,225,255,a))
        if r>1.4: d.line((x-3,y,x+3,y),fill=(195,209,255,a//2)); d.line((x,y-3,x,y+3),fill=(195,209,255,a//2))
    f.save(f"co_tw{i:02d}",L,lossy=True); frames.append(L)
f.loop("co_tw",24,8); f.xml('</Group>'); f.export("Twinkling star field",frames[8])
cx,cy=225,211; radius=133
points=[(cx+radius*math.sin(j*math.tau/12),cy-radius*math.cos(j*math.tau/12)) for j in range(12)]
dial=canvas(); d=ImageDraw.Draw(dial)
d.line(points+[points[0]],fill=(133,150,210,60),width=1)
for j,(x,y) in enumerate(points):
    d.ellipse((x-2,y-2,x+2,y+2),fill=(174,191,237))
    if j in (0,3,6,9): d.text((cx+(radius+17)*math.sin(j*math.tau/12),cy-(radius+17)*math.cos(j*math.tau/12)),str(j or 12),font=font("consola.ttf",11),fill=(152,168,213),anchor="mm")
f.save("co_dial",dial); f.img("co_dial"); f.export("Twelve hour constellation",dial)
f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="125" />')
hx=f"225+133*sin(([HOUR_1_12]%12)*{math.tau}/12)"; hy=f"211-133*cos(([HOUR_1_12]%12)*{math.tau}/12)"
mx=f"225+82*sin(([MINUTE]+[SECOND]/60)*{math.tau}/60)"; my=f"211-82*cos(([MINUTE]+[SECOND]/60)*{math.tau}/60)"
trans=''.join(f'<Transform target="{key}" value={A(expr)} />' for key,expr in [("startX",hx),("startY",hy),("endX",mx),("endY",my)])
f.xml(f'<PartDraw x="0" y="0" width="450" height="450"><Line startX="110" startY="145" endX="286" endY="156">{trans}<Stroke color="#bbd2d0ff" thickness="1.4" /></Line></PartDraw>')
star=canvas(30,30); d=ImageDraw.Draw(star); d.line((15,3,15,27),fill=(239,221,255),width=2); d.line((3,15,27,15),fill=(239,221,255),width=2); d.ellipse((11,11,19,19),fill=(255,247,255)); star=glow(star,3,2); f.save("co_hour",star)
for j,(x,y) in enumerate(points): f.img("co_hour",x-15,y-15,30,30,alpha=0,tr=[("alpha",f"([HOUR_1_12]%12 == {j}) ? 255 : 0")])
minute=canvas(18,18); ImageDraw.Draw(minute).ellipse((6,6,12,12),fill=(148,243,255)); minute=glow(minute,2,2); f.save("co_min",minute)
f.img("co_min",0,0,18,18,tr=[("x",mx+"-9"),("y",my+"-9")]); f.xml('</Group>')
time=canvas(); d=ImageDraw.Draw(time); hp=points[10]; mp=(225+82*math.sin(8*math.tau/60),211-82*math.cos(8*math.tau/60)); d.line([hp,mp],fill=(210,208,255,187),width=1); over(time,star,(round(hp[0]-15),round(hp[1]-15))); over(time,minute,(round(mp[0]-9),round(mp[1]-9))); f.export("Live hour star minute star and joining line",time)
comet=canvas(); d=ImageDraw.Draw(comet)
for j in range(20):
    a=-math.pi/2-j*.011; x=cx+160*math.cos(a); y=cy+160*math.sin(a); r=2.8-j*.1
    d.ellipse((x-r,y-r,x+r,y+r),fill=(150,221,255,int(235*(1-j/20))))
f.save("co_comet",glow(comet,2)); f.xml('<Group x="0" y="0" width="450" height="450"><Variant mode="AMBIENT" target="alpha" value="0" />')
f.rot("co_comet",SEC_ANG,pivot=(.5,211/450)); f.xml('</Group>'); com=comet.rotate(-192,center=(225,211),resample=Image.BICUBIC); f.export("Orbiting seconds comet",com)
w,h=cell_sets(f.dr,"co_num",lambda c:text_img(c,"segoeuil.ttf",27,(225,224,252),canvas_size=(20,36)),20,36)
pos=[(176,273),(196,273),(234,273),(254,273)]; f.xml(time_at("co_num",w,h,pos,colon=(215,273),amb=125)); digital=sim_time(f.dr,"co_num",w,h,pos,(215,273)); f.export("Thin digital time",digital)
f.text(107,113,236,23,"%s / %s %s",["[DAY_OF_WEEK_S]","[DAY_Z]","[MONTH_S]"],13,"#ffc7b2e7",amb=100); date=text_img("SAT / 07 NOV","consola.ttf",13,(199,178,231),xy=(225,125)); f.export("Constellation date label",date)
info=canvas()
for i in range(5):
    x=171+i*27; y=367; pts=[(x+7*math.sin(j*math.pi/5),y-7*math.cos(j*math.pi/5)) if j%2==0 else (x+3*math.sin(j*math.pi/5),y-3*math.cos(j*math.pi/5)) for j in range(10)]
    for state in (0,1):
        L=canvas(20,20); local=[(px-x+10,py-y+10) for px,py in pts]; ImageDraw.Draw(L).polygon(local,fill=(222,194,255,255) if state else (83,76,113,200)); f.save(f"co_s{i}_{state}",L)
        f.img(f"co_s{i}_{state}",x-10,y-10,20,20,**({"alpha":0,"tr":[("alpha",f"([STEP_COUNT] >= max(1,[STEP_GOAL])*{i+1}/5) ? 255 : 0")]} if state else {}))
        if state==(1 if i<3 else 0): over(info,L,(x-10,y-10))
f.text(115,374,220,22,"%s steps / %s%%",["[STEP_COUNT]","[BATTERY_PERCENT]"],12,"#ffb1aed3",amb=95); over(info,text_img("6,432 steps / 76%","segoeuil.ttf",12,(177,174,211),xy=(225,385))); f.export("Five progress stars and battery",info)
N.icon("bell",f.dr+"/co_bell.png",(206,174,239),26); f.img("co_bell",212,50,26,26,launch="CALENDAR"); icon=canvas(); over(icon,Image.open(f.dr+"/co_bell.png"),(212,50)); f.export("Calendar launch",icon)
preview=canvas()
for _,im,xy in f.layers: over(preview,im,xy)
assert len(points)==12 and len(frames)+16<=60
f.tap_fx(6); apk=f.finish(preview); assert os.path.getsize(apk)<6*1024*1024; print(apk)
