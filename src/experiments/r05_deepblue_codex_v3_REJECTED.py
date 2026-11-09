"""Photographic NOAA reef, floating glass dive computer; run from realistic."""
import os, sys, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'faces'))
from kit import *
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "realistic"))
import photo3d as photo
import cv2
import xml.etree.ElementTree as ET


def mask(box, radius=10):
    m = Image.new('L', (S, S)); ImageDraw.Draw(m).rounded_rectangle(box, radius, fill=255)
    return m


def glass(m, background, tint=(.36, .65, .72), opacity=.28):
    out = photo.contact_shadow(m, dx=1, dy=5, blur=5, op=.65)
    refr = np.asarray(background.filter(ImageFilter.GaussianBlur(3))).copy()
    refr[..., :3] = np.clip(refr[..., :3] * np.array(tint) + (4, 13, 18), 0, 255)
    refr[..., 3] = np.asarray(m)
    out.alpha_composite(Image.fromarray(refr))
    out.alpha_composite(photo.shade3d(m, light=(.6, -.8, .7), depth=3, bevel=3,
                                    base=(55, 100, 112), spec=.6, shin=55, alpha=opacity))
    return out


yy, xx = np.mgrid[:S, :S].astype('float32')
source = Image.open(os.path.join(photo.ASSETS, 'uw_reef_sanc0534.jpg')).convert('RGB')
assert source.size == (3760, 2500)
# Feather away the cropped diver's hose/arm with clean water from the same photograph.
reef = np.asarray(source.crop((0, 0, 2050, 2050))).astype('float32')
ry, rx = np.mgrid[:2050, :2050]
water = np.asarray(source.crop((80, 30, 660, 610)).resize((2050, 2050)).filter(ImageFilter.GaussianBlur(65)), 'float32')
erase = np.clip((rx-1730)/170, 0, 1) * np.clip((1690-ry)/240, 0, 1)
reef = Image.fromarray(np.uint8(reef*(1-erase[..., None])+water*erase[..., None]))


def camera(t):
    phase = math.tau*t; side = 1960+34*math.sin(phase)
    left = 39+20*math.cos(phase); top = 30+15*math.sin(phase)
    im = reef.crop((left, top, left+side, top+side)).resize((S, S), Image.Resampling.LANCZOS)
    rgb = np.asarray(im, 'float32')/255
    linear = rgb**2.2
    depth = np.clip(.65*xx/S+.45*(1-yy/S), 0, 1)
    linear *= (1-.54*depth[..., None])
    graded = photo.filmic(linear, contrast=1.08, sat=.92, gain=(.70, 1.01, 1.22), lift=(0, .002, .009))
    haze = np.clip((1-yy/S)*.09, 0, .09)[..., None]
    return photo.finish(np.uint8(graded*(1-haze)+np.array([14, 89, 118])*haze), vig=.67, grain=.009, seed=5)


def illumination(t):
    p = math.tau*t
    slope = (xx-398)/(yy+95)
    rays = sum(np.exp(-((slope-c-.018*math.sin(p))/.026)**2)*v
               for c, v in ((-.82, .10), (-.50, .17), (-.25, .12), (.05, .09)))
    rays *= np.clip(1-yy/570, 0, 1)
    # Interfering wave ridges form a moving caustic net, concentrated on the reef.
    wave = np.sin(xx*.060+np.sin(yy*.033+p)*1.8+p)+np.sin(yy*.072+np.cos(xx*.035-p)*1.5-p)
    caustic = np.exp(-((wave-.1)/.12)**2)*np.clip((yy-150)/260, 0, 1)*.13
    alpha = np.clip(rays+caustic, 0, .32)
    return Image.fromarray(np.uint8(np.dstack([np.full_like(xx, 119), np.full_like(xx, 225), np.full_like(xx, 235), alpha*255])))


def bubble(r):
    size = int(2*r+10); y, x = np.mgrid[:size, :size]; c = size/2
    dist = np.hypot(x-c, y-c)/r
    edge = np.exp(-((dist-.89)/.075)**2)
    highlight = np.exp(-(((x-c-r*.35)/(r*.22))**2+((y-c+r*.48)/(r*.19))**2))
    a = np.clip(edge*.40+highlight*.85+np.exp(-((dist-.72)/.15)**2)*.06, 0, 1)*(dist<1.1)
    rgb = np.zeros((size, size, 3))+[115, 190, 209]; rgb += highlight[..., None]*65
    return Image.fromarray(np.uint8(np.dstack([np.clip(rgb, 0, 255), a*255])))


f = Face(5, 'DeepBlue'); bg = camera(0); preview = bg.copy(); ambient = canvas(col=(0, 0, 0, 255))
f.xml('<Group name="reef_camera"><Variant mode="AMBIENT" target="alpha" value="0" />')
for i in range(20): f.save(f'db_camera{i:02}', camera(i/20), lossy=True, q=82)
f.loop('db_camera', 20, 2); f.xml('</Group>'); f.export('NOAA reef - diver removed - cinematic camera', bg)
f.xml('<Group name="underwater_life"><Variant mode="AMBIENT" target="alpha" value="0" />')
for i in range(20): f.save(f'db_light{i:02}', illumination(i/20), lossy=True, q=82)
f.loop('db_light', 20, 4); light = illumination(0); preview.alpha_composite(light); f.export('Swaying god rays and reef caustics', light)

rg = np.random.default_rng(505); snow_prev = canvas()
for near in (False, True):
    sp = canvas(12, 12); ImageDraw.Draw(sp).ellipse((5, 5, 7, 7), fill=(170, 221, 226, 90 if near else 65))
    sp = sp.filter(ImageFilter.GaussianBlur(1.5 if near else .35)); name = f'db_snow{int(near)}'; f.save(name, sp)
    for j in range(30):
        x, y, ph = rg.uniform(15, 430), rg.uniform(0, 450), rg.uniform(0, 6.28)
        speed = 3 if near else 1.2
        f.img(name, 0, 0, 12, 12, tr=[('x', f'({x:.2f}+{TSEC}*{speed})%470-10'), ('y', f'({y:.2f}+{TSEC}*.6+4*sin({TSEC}*.3+{ph:.2f}))%470-10')])
        snow_prev.alpha_composite(sp, (int(x), int(y)))
preview.alpha_composite(snow_prev); f.export('Marine snow - two depth layers with near defocus', snow_prev)

fish = canvas(64, 28); fm = Image.new('L', fish.size); fd = ImageDraw.Draw(fm)
fd.ellipse((13, 7, 54, 21), fill=255); fd.polygon([(19, 14), (2, 3), (3, 25)], fill=255)
fd.polygon([(29, 9), (36, 2), (43, 10)], fill=180)
fy, fx_ = np.mgrid[:28, :64]; belly = np.exp(-((fy-18)/4)**2)
frgb = np.dstack([12+belly*37, 40+belly*47, 51+belly*47])
fish = Image.fromarray(np.uint8(np.dstack([frgb, np.asarray(fm)*.8])))
ImageDraw.Draw(fish).ellipse((48, 11, 50, 13), fill=(4, 18, 25, 220)); f.save('db_fish', fish)
school = canvas()
for i in range(12):
    x = rg.uniform(32, 166); y = 117+(x-90)*.12+rg.normal(0, 15); w = int(rg.uniform(15, 27)); h = int(w*28/64)
    f.img('db_fish', 0, 0, w, h, tr=[('x', f'({TSEC}*5+{x:.2f})%620-80'), ('y', f'{y:.2f}+5*sin({TSEC}*.7+{i*.5})')])
    school.alpha_composite(fish.resize((w, h), Image.Resampling.LANCZOS), (int(x), int(y)))
preview.alpha_composite(school); f.export('Twelve silver-bellied swimming fish', school)
bubbles = canvas()
for i in range(25):
    r = rg.uniform(2, 6) if i<19 else rg.uniform(6, 10); sp = bubble(r); name=f'db_bubble{i}'; f.save(name, sp)
    x, y, ph = rg.uniform(30, 410), rg.uniform(0, 440), rg.uniform(0, 6.28); speed = 5+r*1.7
    f.img(name, 0, 0, *sp.size, tr=[('x', f'{x:.2f}+{r*1.6:.2f}*sin({TSEC}*.45+{ph:.2f})'), ('y', f'470-({TSEC}*{speed:.2f}+{y:.2f})%510')])
    bubbles.alpha_composite(sp, (int(x), int(470-y)))
f.xml('</Group>'); preview.alpha_composite(bubbles); f.export('Twenty-five refracting bubbles - near and far', bubbles)

# A recessed glass race holds the live hour arc; the clear centre preserves the reef.
rim_mask = Image.new('L', (S, S)); rd = ImageDraw.Draw(rim_mask)
rd.ellipse((94, 70, 390, 366), outline=255, width=13)
rim = glass(rim_mask, bg, opacity=.45)
f.save('db_rim', rim); f.xml('<Group name="glass_race"><Variant mode="AMBIENT" target="alpha" value="55" />'); f.img('db_rim'); f.xml('</Group>')
preview.alpha_composite(rim); f.export('Bevelled smoked glass hour race', rim)
end = '-90+360*(([HOUR_0_23]%12)+[MINUTE]/60)/12'
f.xml(arc(101, 77, 282, 282, -90, end, '#3049e8ce', 10, amb=0))
f.xml(arc(101, 77, 282, 282, -90, end, '#af72e5d4', 4, amb=90))
hour = canvas(); hd=ImageDraw.Draw(hour); hd.arc((101,77,383,359), -90, 214, fill=(72,194,181,190), width=5)
preview.alpha_composite(hour); ambient.alpha_composite(Image.blend(canvas(), hour, .35)); f.export('Live hour fill - 10 hours 08 minutes', hour)

plates = canvas()
for box, radius in (((158, 305, 325, 334), 9), ((145, 343, 339, 372), 8), ((115, 168, 134, 284), 8), ((359, 162, 377, 286), 8)):
    plates.alpha_composite(glass(mask(box, radius), bg, opacity=.20))
f.save('db_plates', plates); f.xml('<Group name="glass_windows"><Variant mode="AMBIENT" target="alpha" value="35" />'); f.img('db_plates'); f.xml('</Group>')
preview.alpha_composite(plates); f.export('Refracting date depth and gauge glass', plates)

def digit(c):
    m = Image.new('L', (86, 126)); ImageDraw.Draw(m).text((43, 61), c, font=font('bahnschrift.ttf', 114), anchor='mm', fill=255)
    out = photo.contact_shadow(m, dx=-2, dy=6, blur=4, op=.8)
    refr = bg.crop((186, 154, 272, 280)).filter(ImageFilter.GaussianBlur(2))
    refr.putalpha(m); out.alpha_composite(refr)
    out.alpha_composite(photo.shade3d(m, light=(.65,-.8,.8), depth=6, bevel=3, base=(141,196,206), spec=.55, shin=44, alpha=.88))
    return out

cell_sets(f.dr, 'db_min', digit, 86, 126)
f.xml(two_digit_at('db_min', 86, 126, [(163,155),(246,155)], '[MINUTE]', amb=145))
minutes = canvas(); minutes.alpha_composite(digit('0'),(163,155)); minutes.alpha_composite(digit('8'),(246,155))
preview.alpha_composite(minutes); ambient.alpha_composite(Image.blend(canvas(),minutes,.56)); f.export('Frosted bevel glass minutes - live digits', minutes)

labels = canvas(); ld = ImageDraw.Draw(labels)
for txt, xy, size in (('MINUTES', (247,282),11), ('HOUR', (246,108),10), ('AIR', (124,153),9), ('SEC', (368,148),9)):
    ld.text(xy,txt,font=font('consola.ttf',size),fill=(174,220,222,220),anchor='mm')
for x in (137,353):
    for j in range(6): ld.line((x,174+j*20,x+4,174+j*20), fill=(150,207,211,150))
f.save('db_labels',labels); f.xml('<Group name="instrument_engraving"><Variant mode="AMBIENT" target="alpha" value="80" />'); f.img('db_labels'); f.xml('</Group>')
preview.alpha_composite(labels); f.export('Instrument engraving',labels)

sec = bubble(5); f.save('db_second',sec)
f.xml('<Group name="seconds_bubble"><Variant mode="AMBIENT" target="alpha" value="0" />')
f.img('db_second',358,0,*sec.size,tr=[('y','269-([SECOND]+[SECOND_MILLISECOND]/1000)*1.72')]); f.xml('</Group>')
seconds = canvas(); seconds.alpha_composite(sec,(358,214)); preview.alpha_composite(seconds); f.export('Ascending live seconds bubble',seconds)
tank = canvas(9,100); tm=Image.new('L',tank.size); ImageDraw.Draw(tm).rounded_rectangle((0,0,8,99),4,fill=255)
tank=photo.shade3d(tm,light=(.7,-.8,.7),base=(30,144,135),depth=3,bevel=3,alpha=.85);f.save('db_air',tank)
f.xml('<Group name="air_tank"><Variant mode="AMBIENT" target="alpha" value="95" />')
f.img('db_air',120,176,9,100,tr=[('scaleY','clamp([BATTERY_PERCENT]/100,0,1)')],pivot=(.5,1));f.xml('</Group>')
air=canvas();air.alpha_composite(tank.resize((9,76)),(120,200));preview.alpha_composite(air);f.export('Live air tank battery fill',air)

f.text(158,310,167,22,'DAY %s %s',['[DAY_Z]','[MONTH_S]'],14,'#ffcae6e6',amb=120)
f.body=f.body.replace('family="SYNC_TO_DEVICE" size="14"','family="MONOSPACE" size="14"')
# Keep thousands grouped while allowing small and unusually large step counts.
for condition, template, params in (('[STEP_COUNT]>=1000','DEPTH %s,%s%s%s m',['floor([STEP_COUNT]/1000)','floor(([STEP_COUNT]%1000)/100)','floor(([STEP_COUNT]%100)/10)','[STEP_COUNT]%10']),('[STEP_COUNT]<1000','DEPTH %s m',['[STEP_COUNT]'])):
    f.xml(f'<Group><Transform target="alpha" value={A(f"({condition}) ? 255 : 0")} />')
    f.text(145,349,194,21,template,params,13,'#ffbddbdb',amb=115);f.xml('</Group>')
date_info=canvas();d=ImageDraw.Draw(date_info)
d.text((241,320),'DAY 07 NOV',font=font('consola.ttf',14),fill=(202,230,230),anchor='mm')
d.text((242,359),'DEPTH 6,432 m',font=font('consola.ttf',13),fill=(189,219,219),anchor='mm')
preview.alpha_composite(date_info);ambient.alpha_composite(Image.blend(canvas(),date_info,.46));f.export('Live date and step count as depth',date_info)
N.icon('bell', f'{f.dr}/db_calendar.png',(164,207,207),22)
f.xml('<Group name="calendar"><Variant mode="AMBIENT" target="alpha" value="0" />');f.img('db_calendar',231,382,22,22,launch='CALENDAR');f.xml('</Group>')
icon=canvas();icon.alpha_composite(Image.open(f'{f.dr}/db_calendar.png'),(231,382));preview.alpha_composite(icon);f.export('Tappable calendar bell',icon)

f.tap_fx(5)
# The kit appends tap frames at finish, so explicitly suppress that sequence in ambient.
class AmbientTapBody(str):
    def __add__(self, other):
        if 'name="tap_fx"' in other:
            other='<Group><Variant mode="AMBIENT" target="alpha" value="0" />'+other+'</Group>'
        return AmbientTapBody(super().__add__(other))
f.body=AmbientTapBody(f.body)
apk=f.finish(preview)
ambient = canvas(col=(0,0,0,255))
for layer, alpha in ((rim,55),(hour,90),(plates,35),(minutes,145),(labels,80),(air,95),(date_info,120)):
    dim = layer.copy(); dim.putalpha(dim.getchannel('A').point(lambda a: round(a*alpha/255)))
    ambient.alpha_composite(dim)
ambient.save(os.path.join(OUT_EXP,f.id,'ambient.png'))
root=ET.parse(os.path.join(f.res,'raw','watchface.xml')).getroot()
sequences=root.findall('.//SequenceImages')
assert sum(len(s.findall('Image')) for s in sequences)==56
assert all(len(s.findall('Image'))<=24 for s in sequences)
assert os.path.getsize(apk)<6*1024*1024
for token in ('[MINUTE]','[HOUR_0_23]','[SECOND]','[DAY_Z]','[MONTH_S]','[STEP_COUNT]','[BATTERY_PERCENT]'):
    assert token in f.body, token
for seq in sequences:
    assert any(seq in list(g.iter()) and g.find('Variant[@mode="AMBIENT"][@value="0"]') is not None for g in root.iter('Group'))
print(apk)
