import os, shutil
from PIL import Image
import wfpack as P
wd = os.path.join(P.ROOT, "build/work", "probe"); shutil.rmtree(wd, ignore_errors=True)
res = os.path.join(wd, "res"); os.makedirs(res + "/raw"); os.makedirs(res + "/drawable-nodpi")
Image.new("RGBA", (450, 450), (30, 30, 40, 255)).save(res + "/drawable-nodpi/preview.png")
def t(y, label, expr): return f'<PartText x="40" y="{y}" width="370" height="30"><Text><Font color="#ffffffff" family="SYNC_TO_DEVICE" size="20"><Template>{label} %s<Parameter expression="{expr}" /></Template></Font></Text></PartText>\n'
rows = [("steps", "[STEP_COUNT]"), ("goal", "[STEP_GOAL]"), ("hr", "[HEART_RATE]"), ("bat", "[BATTERY_PERCENT]"), ("dayF", "[DAY_OF_WEEK_F]"), ("monF", "[MONTH_F]"), ("h12", "[HOUR_1_12]"), ("h24", "[HOUR_0_23_Z]"), ("floor", "floor([MINUTE]/10)"), ("chg", "[BATTERY_IS_CHARGING]"), ("moon", "[MOON_PHASE_POSITION]"), ("sec", "[SECOND]"), ("ms", "[SECOND_MILLISECOND]")]
body = "".join(t(20 + i * 29, a, b) for i, (a, b) in enumerate(rows))
open(res + "/raw/watchface.xml", "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="utf-8"?>\n<WatchFace width="450" height="450"><Scene backgroundColor="#ff101018">{body}</Scene></WatchFace>\n')
print(P.package(wd, "com.nightglass.probe", "Probe", os.path.join(P.ROOT, "build/work", "probe.apk"), 1, 33))
