"""Install, verify and record the 20 rebuilt faces on emulator-5554.

Called by src/faces/rec_all.sh. --reset removes only these 20 old recording files.
R10 retains its untapped 60 s source and the requested 3..19 s final excerpt.
"""
from pathlib import Path
import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src/realistic'))
from faces_data import FACES
ADB=['adb','-s','emulator-5554']
os.environ['MSYS_NO_PATHCONV']='1'
CHECKS=ROOT/'build/emulator-checks'; REC=ROOT/'build/recordings'


def adb(*args):
    return subprocess.run([*ADB,*args],check=True,capture_output=True,text=True,encoding='utf-8',errors='replace').stdout


def home():
    state=adb('shell','dumpsys','activity','activities')
    resumed='\n'.join(s for s in state.splitlines() if 'ResumedActivity' in s)
    if re.search(r'/[^ ]*SysUiActivity\b',resumed): return resumed.strip()
    for key in ('4','4','3'): adb('shell','input','keyevent',key)
    for _ in range(8):
        state=adb('shell','dumpsys','activity','activities')
        resumed='\n'.join(s for s in state.splitlines() if 'ResumedActivity' in s)
        if re.search(r'/[^ ]*SysUiActivity\b',resumed): return resumed.strip()
        adb('shell','input','keyevent','4'); time.sleep(.35)
    raise RuntimeError('Watch home was not resumed: '+resumed)


def capture(path):
    with path.open('wb') as out: subprocess.run([*ADB,'exec-out','screencap','-p'],stdout=out,check=True)
    from PIL import Image
    with Image.open(path) as im: assert im.size==(454,454),im.size


def package(fid):
    tag=fid[:3].lower()
    return 'com.nightglass.'+tag+('v2' if tag[0] in 'ra' else '')


def run(face):
    fid=face['id']; pkg=package(fid); apk=ROOT/'build/apks'/(fid+'.apk')
    result=adb('install','-r',str(apk)); assert 'Success' in result,result
    home(); adb('logcat','-c')
    result=adb('shell','am','broadcast','-a','com.google.android.wearable.app.DEBUG_SURFACE','--es','operation','set-watchface','--es','watchFaceId',pkg)
    time.sleep(4); resumed=home(); time.sleep(1)
    capture(CHECKS/(fid+'.png'))
    log=adb('logcat','-d','-v','brief')
    (CHECKS/(fid+'.log')).write_text(log,encoding='utf-8')
    assert 'FATAL EXCEPTION' not in log and 'Unable to inflate' not in log, f'{fid}: runtime exception; see log'
    assert 'Broadcast completed' in result,result
    record=REC/(fid+'.mp4')
    if not record.exists():
        duration=60 if fid=='R10_ThunderSky' else 12
        errors=[]
        def taps():
            try:
                started=time.monotonic()
                for deadline in (2.5,5.7):
                    time.sleep(max(0,deadline-(time.monotonic()-started)))
                    home(); adb('shell','input','tap','225','235')
            except Exception as exc: errors.append(str(exc))
        raw=REC/(fid+('_60s.mp4' if duration==60 else '_capture.mp4'))
        for attempt in range(2):
            adb('shell','input','keyevent','224')
            thread=None
            if fid not in ('R01_RainWindow','R10_ThunderSky'):
                thread=threading.Thread(target=taps); thread.start()
            adb('shell','screenrecord','--time-limit',str(duration+attempt*8),'/sdcard/compliance.mp4')
            if thread: thread.join()
            assert not errors,errors
            adb('pull','/sdcard/compliance.mp4',str(raw)); adb('shell','rm','/sdcard/compliance.mp4')
            seconds=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=nw=1:nk=1',str(raw)],text=True))
            if seconds >= (59 if duration==60 else 9): break
        assert seconds >= (59 if duration==60 else 9),(fid,'short capture',seconds)
        subprocess.run(['ffmpeg','-v','error','-y','-ss','3' if duration==60 else '0','-i',str(raw),'-t','16' if duration==60 else '9','-an','-c:v','libx264','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',str(record)],check=True)
    assert record.stat().st_size>1000
    # A tap must leave the renderer alive, too.
    log=adb('logcat','-d','-v','brief'); (CHECKS/(fid+'.log')).write_text(log,encoding='utf-8')
    assert 'FATAL EXCEPTION' not in log and 'keeps stopping' not in log.lower(), f'{fid}: crash after recording'
    capture(CHECKS/(fid+'_after.png'))
    return dict(id=fid,package=pkg,install='Success',launch='OK',resumed=resumed,screenshot=str(CHECKS/(fid+'.png')),video=str(record))


if __name__=='__main__':
    parser=argparse.ArgumentParser(); parser.add_argument('--reset',action='store_true'); parser.add_argument('ids',nargs='*'); args=parser.parse_args()
    assert len(FACES)==20 and len({package(f['id']) for f in FACES})==20
    assert package('N06_GalaxyWarp')=='com.nightglass.n06' and package('R10_ThunderSky')=='com.nightglass.r10v2'
    CHECKS.mkdir(parents=True,exist_ok=True); REC.mkdir(parents=True,exist_ok=True)
    assert adb('get-state').strip()=='device'
    adb('shell','dumpsys','battery','unplug'); adb('shell','settings','put','system','screen_off_timeout','1800000')
    game=ROOT/'dist/apks/PixelQuest_Game.apk'
    assert 'Success' in adb('install','-r',str(game))
    selected=[f for f in FACES if not args.ids or f['id'][:3] in args.ids]
    assert selected and (not args.ids or len(selected)==len(set(args.ids))), 'Unknown face id'
    if args.reset:
        for face in selected:
            path=REC/(face['id']+'.mp4'); assert path.parent.resolve()==REC.resolve()
            path.unlink(missing_ok=True)
    status_path=CHECKS/'results.json'; results=json.loads(status_path.read_text()) if status_path.exists() else []
    for face in selected:
        print('VERIFY / RECORD',face['id'],flush=True)
        result=run(face); results=[r for r in results if r['id']!=face['id']]+[result]
        status_path.write_text(json.dumps(results,indent=2),encoding='utf-8')
        print('OK',face['id'],flush=True)
    print(f'{len(selected)} faces verified and recorded',flush=True)
