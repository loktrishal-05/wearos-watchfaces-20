"""Plain Android SDK packaging, invoked by build.sh in Git Bash."""
import os
from pathlib import Path
import shutil
import subprocess
import zipfile
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
SDK = Path(os.environ['ANDROID_SDK_ROOT'])
BT = SDK / 'build-tools' / os.environ.get('ANDROID_BUILD_TOOLS', '36.0.0')
JDK = Path(os.environ['JAVA_HOME']) / 'bin'
JAR = SDK / 'platforms/android-34/android.jar'
os.environ['JAVA_HOME'] = str(JDK.parent)
os.environ['PATH'] = str(JDK) + os.pathsep + os.environ['PATH']
os.environ['MSYS_NO_PATHCONV'] = '1'

def run(*args):
    subprocess.run([str(a) for a in args], check=True)

build = ROOT.parents[1] / 'build/pixel-quest'
classes = build / 'classes'
dex = build / 'dex'
for directory in (classes, dex, ROOT / 'res/mipmap'):
    directory.mkdir(parents=True, exist_ok=True)

icon = Image.new('RGB', (24, 24), '#211444')
d = ImageDraw.Draw(icon)
d.rectangle((0, 18, 23, 19), fill='#4bc775')
d.rectangle((0, 20, 23, 23), fill='#99664b')
d.rectangle((7, 5, 16, 10), fill='#345bd3')
d.rectangle((8, 6, 15, 9), fill='#ffcd9d')
for x in (9, 14): d.point((x, 7), fill='#171632')
d.rectangle((8, 11, 15, 15), fill='#345bd3')
d.rectangle((8, 16, 10, 17), fill='#11102d')
d.rectangle((13, 16, 15, 17), fill='#11102d')
d.rectangle((5, 11, 7, 14), fill='#ff5471')
d.rectangle((19, 3, 21, 6), fill='#ffdf38')
icon.resize((96, 96), Image.Resampling.NEAREST).save(ROOT / 'res/mipmap/icon.png')

sources = sorted((ROOT / 'src').rglob('*.java'))
run(JDK / 'javac.exe', '-encoding', 'UTF-8', '-source', '8', '-target', '8',
    '-classpath', JAR, '-d', classes, *sources)
run(JDK / 'javac.exe', '-encoding', 'UTF-8', '-classpath', classes, '-d', build / 'tests',
    ROOT / 'tests/com/nightglass/pixelquestgame/RulesCheck.java')
run(JDK / 'java.exe', '-cp', str(classes) + os.pathsep + str(build / 'tests'),
    'com.nightglass.pixelquestgame.RulesCheck')
run(BT / 'aapt2.exe', 'compile', '--dir', ROOT / 'res', '-o', build / 'resources.zip')
run(BT / 'aapt2.exe', 'link', '-o', build / 'unsigned.apk', '-I', JAR,
    '--manifest', ROOT / 'AndroidManifest.xml', '--min-sdk-version', '30',
    '--target-sdk-version', '34', '--version-code', '1', '--version-name', '1.0',
    '-R', build / 'resources.zip', '--auto-add-overlay')
run(BT / 'd8.bat', '--lib', JAR, '--min-api', '30', '--output', dex, *sorted(classes.rglob('*.class')))
with zipfile.ZipFile(build / 'unsigned.apk', 'a') as apk:
    apk.write(dex / 'classes.dex', 'classes.dex')
run(BT / 'zipalign.exe', '-p', '-f', '4', build / 'unsigned.apk', build / 'aligned.apk')
out = build / 'PixelQuest_Game.apk'
run(BT / 'apksigner.bat', 'sign', '--ks', ROOT.parents[1] / 'night_glass_personal.keystore',
    '--ks-pass', 'pass:YOUR_KEYSTORE_PASSWORD', '--key-pass', 'pass:YOUR_KEYSTORE_PASSWORD', '--out', out, build / 'aligned.apk')
run(BT / 'apksigner.bat', 'verify', out)
# Export alongside the generated watch-face APKs.
if not os.environ.get('PIXELQUEST_SKIP_EXPORT'):
    export = ROOT.parents[1] / 'build/apks/PixelQuest_Game.apk'
    export.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out, export)
print(out)
