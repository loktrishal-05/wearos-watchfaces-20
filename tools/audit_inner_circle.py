"""Audit generated WFF resources, including every digit/state and full rotation envelopes.

All nonzero alpha pixels count (including glows); pixel corners are measured.
Native text uses the emulator's Roboto fonts, English dates, 0..999999 daily
steps and 0..100 battery. Both top and bottom ink alignment are covered.
Only the per-face art allowlist below is exempt. Unknown resources fail closed.
Run --baseline before rebuilding; normal runs retain and compare that baseline.
"""
from pathlib import Path
import argparse
import hashlib
import itertools
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from functools import lru_cache

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT/'build/work'
REPORT = ROOT/'build/compliance'
DEVICE_FONTS = REPORT/'device_fonts'
sys.path.insert(0, str(ROOT / 'src/realistic'))
from faces_data import FACES

TAGS = dict(N01='aurora', N02='mochi', N03='nova', N04='orbit', N06='galaxy')
# Backgrounds, scene art, bezel ornaments, touch effects and invisible hit targets.
ART = {
 'R01': r'bg|drops|sl\d+',
 'R02': r'bg\d+|rn\d+|mist\d+|pill|tp\d+',
 'R03': r'r03_(midnight_and_moon|snow_rooftops|street_lamp|lamp_halo|snow\d_\d+)|tp\d+',
 'R04': r'r04_(twilight_glass|branching_ice|window_rim|glint\d+|frosted_date_window)|tp\d+',
 'R05': r'bg\d+|sn\d+|tp\d+',
 'R06': r'co_bg|co_tw\d+|tp\d+',
 'R07': r'em_bg|em_forest|em_fire\d+|em_wood|tp\d+',
 'R08': r'ff_bg|ff_mist|ff_loop\d+|ff_leaf|tp\d+',
 'R09': r'r09_(polar_stars|twinkle|snowy_mountains|time_contrast|aurora\d+|date_rule)|tp\d+',
 'R10': r'test_white|storm_(blank|camera\d+|lit\d+|bolt\d+_\d+|strike\d+_\d+|after\d+|far\d+|near\d+|rain\d+_\d+|drops|studs|date|flash\d+)',
 'R11': r'shore_bg|shore_wave\d+|shore_glint|shore_stamp|shore_horizon|tp\d+',
 'R12': r'koi_water|koi_ripple\d+|koi_sw\d+|koi_lilies|koi_date|tp\d+',
 'A01': r'bf\d+|r[abc]\d+|band|pill',
 'A02': r'g\d+|tb\d+|sign',
 'A03': r's\d+|hero\d+|castle|cloud|lv\d+',
 'N01': r'wave\d+|sm\d+',
 'N02': r'bg|idle\d+|r[abcd]\d+',
 'N03': r'bg|ring[A-D]|bar|ls\d+',
 'N04': r'bg|rings|sp\d+',
 'N06': r'gal|ghost|d[123]|dim|s[ab]\d+',
}
DATA = {
 'R01': r't\d|dr[01]', 'R02': r't[\dc]|arc|sun|moon|st\d[01]|ic_b',
 'R03': r'r03_(phrase\d+|hour\d+|day\d+|month\d+|print\d+|calendar)',
 'R04': r'r04_(roman_dial|hour|minute|hub|second|thermometer|mercury|message)',
 'R05': r't[\dc]|ic_b', 'R06': r'co_(dial|hour|min|comet|num[\dc]|s\d_[01]|bell)',
 'R07': r'em_(digit\d|spark\d_\d|colon|label|log\d_[01]|msg)',
 'R08': r'ff_digit[\dc]|ff_phase\d|ff_msg',
 'R09': r'r09_digit\d|r09_daylight_track|r09_daylight|r09_message',
 'R10': r'storm_(day[\dc]|gauge|needle|hour|minute|seconds|hub)',
 'R11': r'shore_[hm][\dc]|shore_shell[01]|shore_message',
 'R12': r'koi_digit[\dc]|koi_stone[01]|koi_calendar',
 'A01': r't[\dc]|ic_msg|ic_bell', 'A02': r't[\dc]|fuel[01]|ic_msg|ic_bell',
 'A03': r't[\dc]|[dm]w\d+|dd\d|cd\d|coin[01]|h[ef]|ic_(play|bell|msg)',
 'N01': r't[\dc]|ic_(msg|bell|phone)', 'N02': r't[\dc]',
 'N03': r'g\d|t[\dc]|ic_(msg|bell)|listen',
 'N04': r'p(Hour|Min|Sec)|t[\dc]', 'N06': r'pl_[sm]|t[\dc]|ic_(msg|bell)',
}


def classify(fid, resource):
    if resource == 'hit_px': return 'hit target (alpha=2, not displayed information)'
    if re.fullmatch(DATA[fid], resource): return 'data'
    if re.fullmatch(ART[fid], resource): return 'decoration'
    raise ValueError(f'{fid}: unclassified resource {resource}')


@lru_cache(maxsize=None)
def pixels(path, width, height):
    with Image.open(path) as source:
        alpha = source.convert('RGBA').getchannel('A').resize((width, height), Image.Resampling.LANCZOS)
    yy, xx = np.nonzero(np.asarray(alpha))
    # Include each visible pixel's four corners, rather than its box's empty corners.
    return np.concatenate([np.c_[xx+dx, yy+dy] for dx, dy in ((0,0),(1,0),(0,1),(1,1))])


def radius(points, x, y, w, h, element):
    p = points.astype(float) + (x, y)
    pivot = np.array([x+w*float(element.get('pivotX', '.5')), y+h*float(element.get('pivotY', '.5'))])
    transforms = {t.get('target'): t.get('value') for t in element.findall('Transform')}
    if 'angle' in transforms:
        try: angle = float(transforms['angle'])
        except ValueError:
            # Exact full-rotation envelope, also conservative for limited gauge sweeps.
            return float(np.linalg.norm(p-pivot, axis=1).max()+np.linalg.norm(pivot-225))
        a = math.radians(angle)
        p = (p-pivot) @ np.array([[math.cos(a), math.sin(a)],[-math.sin(a),math.cos(a)]]) + pivot
    if 'x' in transforms or 'y' in transforms:
        # The sole moving data image is Cosmos's minute star (82 px orbit at 225,211).
        assert element.find('Image').get('resource') == 'co_min', transforms
        return float(np.linalg.norm(points-(w/2,h/2), axis=1).max()+82+14)
    # Progress scaling is <=1 around a pivot inside the sprite, so the full state bounds it.
    for key, expression in transforms.items():
        assert key in ('angle','alpha','x','y','scaleX','scaleY'), (key, expression)
    return float(np.linalg.norm(p-225, axis=1).max()) if len(p) else 0.


def values(expression):
    if expression == '[DAY_OF_WEEK_S]': return 'MON TUE WED THU FRI SAT SUN'.split()
    if expression == '[MONTH_S]': return 'JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC'.split()
    if expression in ('[DAY]', '[DAY_Z]'): return [f'{v:02}' for v in range(1,32)]
    if expression == '[BATTERY_PERCENT]': return [str(v) for v in range(101)]
    if expression == '[STEP_COUNT]': return [str(v) for v in range(10)] + [str(v)*n for v in range(10) for n in range(2,7)]
    if expression == 'floor([MOON_PHASE_POSITION])': return [str(v) for v in range(30)]
    raise ValueError('Uncovered native text expression: '+expression)


@lru_cache(maxsize=None)
def font_for(family, weight, size, res):
    if family not in ('SYNC_TO_DEVICE','MONOSPACE'):
        return ImageFont.truetype(str(Path(res)/'font'/f'{family}.ttf'), size)
    filename = 'RobotoMono-Regular.ttf' if family == 'MONOSPACE' else 'Roboto-Regular.ttf'
    path = DEVICE_FONTS/filename
    if not path.exists(): raise FileNotFoundError(f'Pull /system/fonts/{filename} from emulator into {path}')
    font = ImageFont.truetype(str(path), size)
    if family != 'MONOSPACE':
        axes = font.get_variation_axes()
        font.set_variation_by_axes([700 if weight == 'BOLD' else 400] + [axis['default'] for axis in axes[1:]])
    return font


def native_text(el, res):
    cache = DEVICE_FONTS/'text_masks'
    cache.mkdir(parents=True, exist_ok=True)
    cache_path = cache/(hashlib.sha256(b'four-corners:'+ET.tostring(el)).hexdigest()+'.npy')
    if cache_path.exists(): return np.load(cache_path), 'text '+el.findtext('.//Template')
    node = el.find('.//Font'); template = node.find('Template')
    f = font_for(node.get('family'), node.get('weight','NORMAL'), int(node.get('size')), str(res))
    strings = ((template.text or '') % args for args in itertools.product(*(values(p.get('expression')) for p in template.findall('Parameter'))))
    # Retain extrema of actual ink, which bound all date/number combinations.
    extrema = {}
    for txt in strings:
        bbox = f.getbbox(txt, anchor='mt'); advance = f.getlength(txt)
        key = (round(bbox[0]-advance/2,2), round(bbox[2]-advance/2,2), bbox[1], bbox[3])
        extrema[key] = txt
    chosen = set()
    for axis in range(4):
        for fn in (min,max): chosen.add(extrema[fn(extrema,key=lambda v:v[axis])])
    w,h = int(float(el.get('width'))),int(float(el.get('height')))
    p=[]
    for txt in chosen:
        im=Image.new('L',(w,h)); d=ImageDraw.Draw(im)
        # WFF uses the text layout's font metrics. Union its legal vertical placements.
        for anchor,y in (('mt',0),('mb',h)):
            d.text((w/2,y),txt,font=f,anchor=anchor,fill=255)
        yy,xx=np.nonzero(np.asarray(im))
        for dx,dy in ((0,0),(1,0),(0,1),(1,1)): p.extend(np.c_[xx+dx,yy+dy])
    points = np.array(p)
    np.save(cache_path, points)
    return points, 'text '+(template.text or '')


def audit(face):
    fid=face['id'][:3]; wd=WORK/TAGS.get(fid,'v2_'+fid.lower()); res=wd/'res'
    xml=ET.parse(res/'raw/watchface.xml').getroot()
    assert xml.get('width') == xml.get('height') == '450'
    assert any('[HOUR' in t.get('value','') for t in xml.iter('Transform')), f'{fid}: no live time'
    records=[]; excluded=set()
    def walk(el, ox=0., oy=0.):
        if el.tag=='Group': ox+=float(el.get('x',0)); oy+=float(el.get('y',0))
        if el.tag in ('PartImage','PartAnimatedImage','PartText','PartDraw'):
            x,y=ox+float(el.get('x',0)),oy+float(el.get('y',0)); w,h=float(el.get('width',450)),float(el.get('height',450))
            if el.tag in ('PartImage','PartAnimatedImage'):
                for im in el.iter('Image'):
                    name=im.get('resource'); kind=classify(fid,name)
                    if kind!='data': excluded.add(name); continue
                    path=next((res/'drawable-nodpi'/(name+ext) for ext in ('.png','.webp') if (res/'drawable-nodpi'/(name+ext)).exists()),None)
                    assert path, name
                    r=radius(pixels(str(path),round(w),round(h)),x,y,w,h,el)
                    records.append((r,name))
            elif el.tag=='PartText':
                p,name=native_text(el,res); records.append((radius(p,x,y,w,h,el),name))
            else:
                for shape in el:
                    if shape.tag=='Variant': continue
                    stroke=shape.find('Stroke'); thick=float(stroke.get('thickness',1)) if stroke is not None else 0
                    if shape.tag=='Arc':
                        # Cover every progress value, the round caps and track.
                        cx,cy=float(shape.get('centerX')),float(shape.get('centerY'))
                        r=max(float(shape.get('width')),float(shape.get('height')))/2+thick/2+1
                        records.append((math.hypot(x+cx-225,y+cy-225)+r,'native progress arc'))
                    elif shape.tag=='Line' and fid=='R06': records.append((14+133+thick/2+1,'constellation joining line'))
                    else: raise ValueError(f'{fid}: unsupported shape '+shape.tag)
            return
        for child in el: walk(child,ox,oy)
    walk(xml)
    records.sort(reverse=True)
    return dict(id=face['id'],max_radius=round(records[0][0],3),worst=records[0][1],parts=len(records),offenders=[(round(r,3),n) for r,n in records if r>185],excluded=sorted(excluded))


def self_check():
    e=ET.fromstring('<PartImage/>'); p=np.array([[0,0],[10,10]])
    assert abs(radius(p,225,225,10,10,e)-math.sqrt(200))<1e-9
    e.append(ET.fromstring('<Transform target="angle" value="[SECOND]*6"/>'))
    assert abs(radius(p,220,220,10,10,e)-math.sqrt(50))<1e-9
    assert classify('N04','pSec')=='data' and classify('N04','rings')=='decoration'
    try: classify('N04','new_resource')
    except ValueError: pass
    else: raise AssertionError('unknown data silently exempted')


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--baseline',action='store_true'); args=parser.parse_args()
    self_check(); result=[]
    for face in FACES:
        result.append(audit(face))
        print(face['id'], f"{result[-1]['max_radius']:.2f} px", flush=True)
    assert len(result)==20
    REPORT.mkdir(parents=True, exist_ok=True)
    target=REPORT/('compliance_before.json' if args.baseline else 'compliance_after.json')
    if args.baseline and target.exists(): raise FileExistsError('Baseline is immutable; retain the first measurement')
    target.write_text(json.dumps(result,indent=2),encoding='utf-8')
    baseline=REPORT/'compliance_before.json'
    if not baseline.exists(): baseline=ROOT/'documentation/compliance/compliance_before.json'
    before=json.loads(baseline.read_text(encoding='utf-8')) if baseline.exists() else result
    old={r['id']:r['max_radius'] for r in before}
    lines=['Visible-content audit: centre (225,225), limit 185 px; all alpha > 0; pixel corners.',
           'Native text: emulator Roboto, English dates, 0..999999 daily steps, 0..100 battery; vertical alignment envelope.',
           'Rotating data: full analytic envelope; progress gauges: full state. Explicit scene-art allowlist in tools/audit_inner_circle.py.', '']
    for r in sorted(result,key=lambda r:r['id']):
        status='PASS' if not r['offenders'] else 'FAIL'
        lines.append(f"{r['id']:23} {status} {old[r['id']]:7.2f} -> {r['max_radius']:7.2f} px; {r['parts']} data parts; worst: {r['worst']}")
        if status=='FAIL': lines.append('  '+str(r['offenders'][:8]))
    lines.append(f"\n{sum(not r['offenders'] for r in result)}/20 PASS")
    output='\n'.join(lines)+'\n'; print(output)
    (REPORT/('compliance_baseline.txt' if args.baseline else 'compliance_audit.txt')).write_text(output,encoding='utf-8')
    if not args.baseline and any(r['offenders'] for r in result): sys.exit(1)
