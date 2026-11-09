"""Photographic coastal storm, live irregular lightning, and machined analog hands."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'faces'))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'realistic'))
from kit import *
import photo3d as photo
import cv2
import xml.etree.ElementTree as ET

Y, X = np.mgrid[:S, :S].astype('float32')
CLOUD = noise(700, 540, 135, 104, 6)


def scene(t=0, lit=False, source=(125, 100)):
    phase = math.tau*t
    raw = photo.view('red_hill_cloudy', yaw=26+1.1*math.sin(phase),
                     pitch=8+.35*math.cos(phase), fov=80, exposure=.105*(3 if lit else 1))
    rgb = photo.filmic(raw, contrast=1.15, sat=.30, gain=(.52, .76, 1.13)).astype('float32')/255
    # Two periodic cloud drifts preserve the seam of the camera loop.
    cloud = cv2.remap(CLOUD, X+100+18*math.sin(phase), Y+28+8*math.cos(phase), cv2.INTER_CUBIC)
    sky = np.clip((270-Y)/95, 0, 1)
    density = np.clip((cloud-.24)*1.8, 0, 1)*sky
    rgb *= 1-.76*density[..., None]
    edge = np.clip(cloud-cv2.GaussianBlur(cloud, (0, 0), 13), 0, 1)
    rgb += edge[..., None]*sky[..., None]*np.array([.13, .18, .25])
    mist = np.exp(-((Y-281)/21)**2)*(.25+.75*cloud)
    rgb = rgb*(1-mist[..., None]*.15)+mist[..., None]*np.array([.015, .025, .037])
    if lit:
        halo = np.exp(-((X-source[0])/94)**2-((Y-source[1])/80)**2)
        rgb += halo[..., None]*np.array([.19, .23, .37])*sky[..., None]
        wet = np.exp(-((X-source[0])/(10+(Y-290).clip(0)*.35))**2)*np.clip((Y-300)/100, 0, 1)
        rgb += wet[..., None]*(.3+.7*cloud[..., None])*np.array([.065, .09, .14])
    return photo.finish(np.clip(rgb*255, 0, 255).astype('uint8'), vig=.48, grain=.009, seed=10)


def bolt(seed, start, end, sheet=False):
    rg = np.random.default_rng(seed)
    def path(a, b, rough, depth):
        if depth == 0: return [a, b]
        a, b = np.array(a), np.array(b)
        delta = b-a; normal = np.array([-delta[1], delta[0]])/(np.linalg.norm(delta)+1e-6)
        mid = (a+b)/2+normal*rg.normal(0, rough)
        return path(a, mid, rough*.53, depth-1)[:-1]+path(mid, b, rough*.53, depth-1)
    main = path(start, end, 25 if not sheet else 17, 7)
    core = canvas(); d = ImageDraw.Draw(core)
    for j in (24, 42, 66, 87):
        root = main[j]; tip = (root[0]+rg.uniform(-64, 64), root[1]+rg.uniform(18, 69))
        branch = path(root, tip, 9, 5)
        d.line([tuple(p) for p in branch], fill=(153, 168, 255, 135), width=1)
        for k in (12, 20):
            sub = path(branch[k], (branch[k][0]+rg.uniform(-24, 24), branch[k][1]+18), 4, 3)
            d.line([tuple(p) for p in sub], fill=(123, 147, 244, 65), width=1)
    pts = [tuple(p) for p in main]
    d.line(pts, fill=(132, 158, 255, 220), width=3)
    for i in range(len(pts)-1):
        d.line(pts[i:i+2], fill=(231, 240, 255, int(255-i*.45)), width=1)
    halo = blur(core, 9); halo.alpha_composite(blur(core, 3)); halo.alpha_composite(core)
    if sheet:
        # Cloud-to-cloud channels are partly concealed by the cloud body.
        a = np.asarray(halo).copy(); a[..., 3] = (a[..., 3]*.62).astype('uint8'); halo = Image.fromarray(a)
    return halo


def metal(mask, base=(139, 163, 186), bevel=4, depth=7):
    im = photo.contact_shadow(mask, dx=3, dy=6, blur=4, op=.85)
    im.alpha_composite(photo.shade3d(mask, base=base, bevel=bevel, depth=depth,
                                   spec=.85, shin=52, env=(.20, .31, .48)))
    return im


def glass(bg, box, radius=12):
    m = Image.new('L', (S, S)); d = ImageDraw.Draw(m); d.rounded_rectangle(box, radius, fill=255)
    im = photo.contact_shadow(m, dy=5, blur=5, op=.8)
    frosted = np.asarray(blur(bg, 7)).copy(); frosted[..., :3] = (frosted[..., :3]*.40+np.array([12, 20, 28])).astype('uint8')
    pane = Image.fromarray(frosted); pane.putalpha(m); im.alpha_composite(pane)
    reflection = np.exp(-((Y-(box[1]+6)-(X-box[0])*.13)/9)**2)*.13
    sheen = np.dstack([np.full((S,S),c) for c in (175,207,239)]+[reflection*np.asarray(m)])
    im.alpha_composite(Image.fromarray(sheen.astype('uint8'),'RGBA'))
    rim = Image.new('L', (S, S)); d = ImageDraw.Draw(rim); d.rounded_rectangle(box, radius, outline=255, width=2)
    im.alpha_composite(photo.shade3d(rim, depth=2, bevel=1.5, base=(65, 89, 111), spec=.65, alpha=.8))
    d = ImageDraw.Draw(im); x0,y0,x1,y1=box
    d.line((x0+radius,y0+3,x1-radius,y0+3), fill=(205, 225, 247, 110), width=1)
    d.line((x0+radius,y1-3,x1-radius,y1-3), fill=(0, 0, 0, 160), width=2)
    return im


# Strike schedule WITHOUT hashing: bolt i fires every P[i] seconds (different primes => an irregular, never-obviously-repeating storm, ~1 strike per 5 s overall).
# Each strike = 4 quick flicker pulses + a fading afterglow. Only comparisons/%/min/max are used so every WFF runtime evaluates it.
PERIODS = [31, 37, 41, 43, 47, 53, 29, 59]; PHASES = [4.1, 11.3, 20.7, 7.9, 33.4, 15.2, 25.6, 1.8]


T10 = '(([MINUTE]*60+[SECOND])+[SECOND_MILLISECOND]/1000)'   # per-frame clock ([UTC_TIMESTAMP] only ticks once a second: strikes would be missed)


def age_expr(i): u = f'({T10}+{PHASES[i]})'; return f'({u}-{PERIODS[i]}*floor({u}/{PERIODS[i]}))'   # float-safe modulo


def pulse_expr(i):
    A_ = age_expr(i); return '('+'+'.join(f'(({A_}>={a_} && {A_}<{b_}) ? {st} : 0)' for a_, b_, st in [(0, .12, 1), (.18, .27, .66), (.35, .46, .92), (.54, .62, .43)])+')'


def glow_expr(i): A_ = age_expr(i); return f'(({A_}>=0.62 && {A_}<1.7) ? max(0,1-({A_}-0.62)/1.08)*0.12 : 0)'


def flash_expr(i): return f'min(1,({pulse_expr(i)}+{glow_expr(i)}))'


def build():
    f = Face(10, 'ThunderSky')
    bg = scene()
    f.xml('<Group name="storm_scene"><Variant mode="AMBIENT" target="alpha" value="0" />')
    frames = [scene(i/20) for i in range(20)]
    for i, im in enumerate(frames): f.save(f'storm_camera{i:02d}', im, lossy=True, q=82)
    f.loop('storm_camera', 20, 2); f.export('Photographic bay and drifting storm clouds', bg)
    strikes = []
    specs = [((103, 35),(137, 274)), ((325, 29),(294, 275)), ((211, 52),(180, 282)),
             ((364, 88),(338, 278)), ((67, 97),(92, 266)), ((274, 26),(240, 270)),
             ((84, 94),(243, 142)), ((240, 74),(374, 129))]
    f.save('test_white', Image.new('RGBA', (450, 450), (255, 255, 255, 255)), lossy=False); f.img('test_white', alpha=0, tr=[('alpha', '([SECOND_MILLISECOND] < 500) ? 255 : 0')])
    lit_layers = []; FPS = 12; blank = canvas(8, 8); f.save('storm_blank', blank)
    def glow_img(src, level):
        yy, xx = np.mgrid[0:S, 0:S]; d = np.hypot(xx - src[0], yy - src[1]); a_ = np.clip(1 - d / 330, 0, 1) ** 1.6 * 190 + 36; a_ = a_ * level
        im = Image.fromarray(np.dstack([np.full((S, S), 150), np.full((S, S), 178), np.full((S, S), 255), np.clip(a_, 0, 255)]).astype('uint8'), 'RGBA'); return im
    LEV = [(1, .55), (.66, .38), (.92, .5), (.43, .28)]          # (bolt opacity, scene light) of the 4 flicker pulses
    AFTER = [.18, .12, .08, .05, .03]                           # afterglow frames
    for k, lv in enumerate(AFTER): f.save(f'storm_after{k}', glow_img((225, 40), lv), lossy=True, q=80)
    for i, (start, end) in enumerate(specs):
        channel = bolt(410+i, start, end, i>=6); lit = scene(lit=True, source=start); lit_layers.append(lit); strikes.append(channel)
        for k, (bo, gl) in enumerate(LEV):
            im = glow_img(start, gl); b_ = channel.copy(); b_.putalpha(b_.getchannel('A').point(lambda v, bo=bo: int(v * bo))); im.alpha_composite(b_); f.save(f'storm_strike{i}_{k}', im, lossy=True, q=82)
        seq = ['storm_strike%d_0' % i, 'storm_blank', 'storm_strike%d_1' % i, 'storm_after0', 'storm_strike%d_2' % i, 'storm_after1', 'storm_strike%d_3' % i, 'storm_after2', 'storm_after3', 'storm_after4']
        total = int(PERIODS[i] * FPS); frames_i = (['storm_blank'] * int(PHASES[i] * FPS) + seq)[:total]; frames_i += ['storm_blank'] * (total - len(frames_i))
        f.xml(f'<PartAnimatedImage x="0" y="0" width="450" height="450" name="strike{i}"><AnimationController play="ON_VISIBLE" repeat="TRUE" /><SequenceImages frameRate="{FPS}" thumbnail="storm_blank">' + ''.join(f'<Image resource="{r}" />' for r in frames_i) + '</SequenceImages></PartAnimatedImage>')
    def faint(im, alpha=0):
        im=im.copy(); im.putalpha(im.getchannel('A').point(lambda a: int(a*alpha))); return im
    for i, lit in enumerate(lit_layers): f.export(f'Live strike {i+1} scene illumination', faint(lit,.43 if i==0 else 0))
    for i, channel in enumerate(strikes): f.export(f'Live lightning channel {i+1}', channel if i==0 else faint(channel))
    rain_layers=[]
    for tag, count, length, opacity in [('far', 165, 12, 45), ('near', 65, 31, 85)]:
        rg=np.random.default_rng(20+count); points=rg.uniform(-50,500,(count,2)); rain=[]
        for j in range(12):
            im=canvas(); d=ImageDraw.Draw(im)
            for x,y in points:
                yy=(y+600*j/12)%600-75; xx=x-.29*yy+70
                d.line((xx,yy,xx-9*length/31,yy+length), fill=(160,187,219,opacity), width=1)
            rain.append(blur(im,.45 if tag=='near' else .65)); f.save(f'storm_{tag}{j:02d}',rain[-1],lossy=True,q=82)
        f.loop(f'storm_{tag}',12,18 if tag=='near' else 10)
        rain_layers.append(rain[0]); f.export(f'{tag.title()} wind driven rain',rain[0])
    f.xml('</Group>')

    drops=canvas(); d=ImageDraw.Draw(drops)
    for x,y,r in [(63,185,4),(369,201,5),(134,332,3),(311,98,3),(85,286,3)]:
        m=Image.new('L',(S,S)); ImageDraw.Draw(m).ellipse((x-r,y-r*1.6,x+r,y+r*1.6),fill=170)
        ref=blur(bg,2); ref.putalpha(m); drops.alpha_composite(ref)
        d=ImageDraw.Draw(drops); d.arc((x-r,y-r*1.6,x+r,y+r*1.6),190,285,fill=(193,216,235,155),width=1)
        d.arc((x-r,y-r*1.6,x+r,y+r*1.6),20,90,fill=(0,0,0,180),width=2)
    f.save('storm_drops',drops); f.xml('<Group name="lens"><Variant mode="AMBIENT" target="alpha" value="0" />'); f.img('storm_drops'); f.xml('</Group>'); f.export('Refracting lens droplets',drops)
    studs=Image.new('L',(S,S)); d=ImageDraw.Draw(studs)
    for j in range(60):
        a=j*math.tau/60; x,y=225+191*math.sin(a),225-191*math.cos(a); r=2.5 if j%5==0 else .8
        d.ellipse((x-r,y-r,x+r,y+r),fill=255 if j%5==0 else 110)
    dial=metal(studs,base=(120,148,171),depth=2,bevel=2)
    f.save('storm_studs',dial); f.xml('<Group name="dial"><Variant mode="AMBIENT" target="alpha" value="85" />'); f.img('storm_studs'); f.xml('</Group>'); f.export('Inset steel minute studs',dial)

    date=glass(bg,(284,239,371,282),10)
    f.save('storm_date',date); f.xml('<Group name="date"><Variant mode="AMBIENT" target="alpha" value="130" />'); f.img('storm_date',launch='CALENDAR')
    f.text(289,243,77,12,'%s',['[MONTH_S]'],10,'#ffb7c9dc',amb=160)
    cell_sets(f.dr,'storm_day',lambda c: text_img(c,'bahnschrift.ttf',24,(229,238,248),canvas_size=(17,29)),17,29)
    f.xml(two_digit_at('storm_day',17,29,[(311,254),(328,254)],'[DAY]',amb=160)); f.xml('</Group>')
    date.alpha_composite(text_img('NOV','corbel.ttf',10,(183,201,220),canvas_size=(77,12)),(289,243))
    date.alpha_composite(text_img('07','bahnschrift.ttf',24,(229,238,248),canvas_size=(44,29)),(306,254)); f.export('Frosted live calendar window',date)

    gauge=glass(bg,(145,304,305,388),14); d=ImageDraw.Draw(gauge)
    d.text((225,315),'STORM METER',font=font('bahnschrift.ttf',11),anchor='mm',fill=(184,203,222))
    for j in range(21):
        a=math.pi+j*math.pi/20; r=58; x,y=225+r*math.cos(a),374+r*.68*math.sin(a)
        d.line((x,y,225+(r-5)*math.cos(a),374+(r-5)*.68*math.sin(a)),fill=(164,190,209,190),width=1)
    d.text((177,377),'0',font=font('corbel.ttf',9),anchor='mm',fill=(144,167,187)); d.text((274,377),'GOAL',font=font('corbel.ttf',9),anchor='mm',fill=(144,167,187))
    f.save('storm_gauge',gauge); f.xml('<Group name="storm_meter"><Variant mode="AMBIENT" target="alpha" value="110" />'); f.img('storm_gauge')
    needle_mask=Image.new('L',(160,160)); ImageDraw.Draw(needle_mask).polygon([(78,80),(80,38),(82,80),(80,85)],fill=255)
    needle=metal(needle_mask,base=(178,143,116),bevel=1,depth=2)
    f.save('storm_needle',needle); f.rot('storm_needle','-90+180*min(1,max(0,[STEP_COUNT]/max(1,[STEP_GOAL])))',145,294,160,160)
    f.text(169,351,112,17,'%s',['[STEP_COUNT]'],13,'#ffdce7ef',amb=140)
    f.text(155,393,140,17,'BATTERY  %s%%',['[BATTERY_PERCENT]'],11,'#ffacc1d4',amb=125); f.xml('</Group>')
    gauge.alpha_composite(needle.rotate(-25.2,Image.Resampling.BICUBIC),(145,294))
    gauge.alpha_composite(text_img('6,432','corbel.ttf',13,(220,231,239),canvas_size=(112,17)),(169,351))
    gauge.alpha_composite(text_img('BATTERY  76%','corbel.ttf',11,(172,193,212),canvas_size=(140,17)),(155,393)); f.export('Glass storm meter and live steps needle',gauge)

    hands=[]
    for name,length,width,angle in [('hour',124,25,304),('minute',165,18,48.053)]:
        mask=hand('lance',length,width,tail=23).getchannel('A')
        im=metal(mask,base=(152,171,188),bevel=5,depth=9)
        d=ImageDraw.Draw(im); d.line((225,225-length+15,225,210),fill=(214,232,246,150),width=1)
        f.save(f'storm_{name}',im); hands.append(im.rotate(-angle,Image.Resampling.BICUBIC))
    f.xml('<Group name="steel_hands"><Variant mode="AMBIENT" target="alpha" value="155" />'); f.rot('storm_hour',HOUR_ANG); f.rot('storm_minute',MIN_ANG); f.xml('</Group>')
    both=hands[0].copy(); both.alpha_composite(hands[1])
    f.export('Polished steel hour hand at 10 08',hands[0]); f.export('Polished steel minute hand at 10 08',hands[1])
    sm=Image.new('L',(S,S)); ImageDraw.Draw(sm).polygon([(224,249),(224,188),(216,178),(229,144),(222,148),(226,58),(228,58),(226,139),(235,134),(221,177),(228,186),(227,249)],fill=255)
    second=photo.shade3d(sm,base=(248,45,22),spec=.55,bevel=1,depth=2,env=(.2,0,0),rim=(255,98,49))
    red=canvas(); red.paste((255,47,17,255),(0,0,S,S),sm); halo=blur(red,4); halo.putalpha(halo.getchannel('A').point(lambda a:int(a*.45))); halo.alpha_composite(second); second=halo
    f.save('storm_seconds',second); f.xml('<Group name="red_seconds"><Variant mode="AMBIENT" target="alpha" value="0" />'); f.rot('storm_seconds',SEC_ANG); f.xml('</Group>'); second=second.rotate(-192,Image.Resampling.BICUBIC); f.export('Red hot lightning seconds hand',second)
    hm=Image.new('L',(S,S)); ImageDraw.Draw(hm).ellipse((216,216,234,234),fill=255); hub=metal(hm,base=(75,95,116),bevel=4,depth=4)
    ImageDraw.Draw(hub).ellipse((223,223,227,227),fill=(242,109,71))
    f.save('storm_hub',hub); f.xml('<Group name="hub"><Variant mode="AMBIENT" target="alpha" value="140" />'); f.img('storm_hub'); f.xml('</Group>'); f.export('Machined central pin',hub)
    preview=bg.copy(); preview.alpha_composite(faint(lit_layers[0],.43))
    for layer in [strikes[0],*rain_layers,drops,dial,date,gauge,both,second,hub]: preview.alpha_composite(layer)
    ambient=canvas(col=(0,0,0,255))
    for layer,alpha in [(dial,85),(date,100),(gauge,85),(both,155),(hub,140)]: ambient.alpha_composite(faint(layer,alpha/255))
    root=ET.fromstring('<WatchFace>'+f.body+'</WatchFace>')
    assert len(root.findall('.//AnimationController[@play="TAP"]'))==0
    assert len(strikes)==8 and all(im.getbbox() for im in strikes)
    assert all(root.find(f'.//Group[@name="{name}"]/Variant[@mode="AMBIENT"]') is not None for name in ['storm_scene','red_seconds','steel_hands','date','storm_meter'])
    assert 'max(1,[STEP_GOAL])' in f.body and HOUR_ANG in f.body
    for node in root.findall('.//Image'):
        assert any(os.path.isfile(os.path.join(f.dr,node.attrib['resource']+ext)) for ext in ('.png','.webp'))
    apk=f.finish(preview)
    ambient.save(os.path.join(OUT_EXP,f.id,'ambient.png'))
    assert os.path.getsize(apk)<6*1024*1024
    print(apk)


if __name__=='__main__': build()
