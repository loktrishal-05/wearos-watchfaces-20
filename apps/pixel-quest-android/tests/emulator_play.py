"""Touch-only QA driver; screenshots and observations, no game debug hooks."""
import io
from pathlib import Path
import subprocess
import time
from PIL import Image

ADB = ['adb', '-s', 'emulator-5554']
shots = Path(__file__).resolve().parents[3] / 'build/shots'
shots.mkdir(parents=True, exist_ok=True)

def touch(*args):
    subprocess.run(ADB + ['shell', 'input', *args], check=True, stdout=subprocess.DEVNULL)

def capture(name=None):
    raw = subprocess.check_output(ADB + ['exec-out', 'screencap', '-p'])
    if name:
        (shots / (name + '.png')).write_bytes(raw)
    im = Image.open(io.BytesIO(raw)).convert('RGB')
    left, top = (im.width - 450) // 2, (im.height - 450) // 2
    return im.crop((left, top, left + 450, top + 450)).resize((90, 90), Image.Resampling.NEAREST)

time.sleep(1)
touch('tap', '225', '225')
time.sleep(.4)
baseline = capture('touch-baseline')
def hero_top(im):
    return min(y for y in range(5, 70) for x in range(24, 33)
               if im.getpixel((x, y)) == (52, 91, 211))
assert hero_top(baseline) == 59, 'Tap did not start the game'
touch('motionevent', 'DOWN', '225', '225')
time.sleep(.23)
held = capture('hold-jump')
touch('motionevent', 'UP', '225', '225')
time.sleep(1.5)
touch('tap', '225', '225')
time.sleep(.15)
touch('tap', '225', '225')
time.sleep(.2)
double = capture('double-jump')
assert hero_top(double) < hero_top(held) < 59, 'Hold or double jump failed'
print('Observed jump heights:', 59 - hero_top(held), 59 - hero_top(double), flush=True)
end = time.monotonic() + 48
jumps = 0
while time.monotonic() < end:
    im = capture()
    if im.getpixel((8, 39)) == (25, 19, 52):
        im.resize((450, 450), Image.Resampling.NEAREST).save(shots / 'level-up.png')
    # Pink GAME OVER letters occupy this band; hearts are much higher up.
    if any(im.getpixel((x, 28)) == (255, 119, 187) for x in range(10, 80)):
        capture('bot-gameover')
        touch('tap', '225', '225')
        continue
    grounded = im.getpixel((27, 59)) == (52, 91, 211)
    hazard = any(im.getpixel((x, yy)) in [(114, 222, 128), (255, 244, 205)]
                 for x in range(36, 47) for yy in (65, 68))
    pit = any(im.getpixel((x, 71)) == (16, 13, 41) for x in range(36, 47))
    if pit:
        im.resize((450, 450), Image.Resampling.NEAREST).save(shots / 'pit.png')
    if grounded and (hazard or pit):
        touch('motionevent', 'DOWN', '225', '225')
        time.sleep(.23)
        touch('motionevent', 'UP', '225', '225')
        jumps += 1
        capture('bot-jump-' + str(jumps))
    if jumps > 0 and jumps % 4 == 0:
        capture('progress-' + str(jumps))
capture('bot-final')
print('Touch QA complete; obstacle jumps:', jumps)
