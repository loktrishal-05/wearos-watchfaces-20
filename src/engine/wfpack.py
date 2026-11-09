"""Package a WFF res/ folder into a signed APK (personal key). Shared by the new interactive faces."""
import os, shutil, subprocess
SDK = os.environ.get("ANDROID_SDK_ROOT", os.environ.get("ANDROID_HOME", "")); BT = os.path.join(SDK, "build-tools", os.environ.get("ANDROID_BUILD_TOOLS", "36.0.0")); AJAR = os.path.join(SDK, "platforms", "android-34", "android.jar")
JBR = os.path.join(os.environ.get("JAVA_HOME", ""), "bin")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

def package(wd, pkg, label, out, wff_version=1, minsdk=33, permissions=()):
    res = os.path.join(wd, "res")
    os.makedirs(os.path.join(res, "values"), exist_ok=True); os.makedirs(os.path.join(res, "xml"), exist_ok=True)
    open(os.path.join(res, "xml", "watch_face_info.xml"), "w", encoding="utf-8").write('<?xml version="1.0" encoding="utf-8"?>\n<WatchFaceInfo>\n  <Preview value="@drawable/preview" />\n</WatchFaceInfo>\n')
    open(os.path.join(res, "values", "strings.xml"), "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <string name="watch_face_name">{label}</string>\n</resources>\n')
    perms = "".join(f'  <uses-permission android:name="{p}" />\n' for p in permissions)
    man = os.path.join(wd, "AndroidManifest.xml")
    open(man, "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="utf-8"?>\n<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{pkg}">\n  <uses-feature android:name="android.hardware.type.watch" />\n{perms}  <application android:label="@string/watch_face_name" android:hasCode="false">\n    <meta-data android:name="com.google.android.wearable.standalone" android:value="true" />\n    <property android:name="com.google.wear.watchface.format.version" android:value="{wff_version}" />\n  </application>\n</manifest>\n')
    env = dict(os.environ); env["PATH"] = JBR + os.pathsep + env["PATH"]; env["JAVA_HOME"] = os.path.dirname(JBR)
    def run(cmd):
        r = subprocess.run(cmd, env=env, capture_output=True, text=True, shell=isinstance(cmd, str))
        if r.returncode != 0: raise RuntimeError(f"{pkg}: {str(cmd)[:110]}\n{r.stderr[:1500]}")
    run([BT + "/aapt2.exe", "compile", "--dir", res, "-o", wd + "/compiled.zip"])
    run([BT + "/aapt2.exe", "link", "-o", wd + "/unsigned.apk", "-I", AJAR, "--manifest", man, "--min-sdk-version", str(minsdk), "--target-sdk-version", "34", "--version-code", "1", "--version-name", "1.0", "-R", wd + "/compiled.zip", "--auto-add-overlay"])
    run([BT + "/zipalign.exe", "-p", "-f", "4", wd + "/unsigned.apk", wd + "/aligned.apk"])
    ks = os.path.join(ROOT, "night_glass_personal.keystore"); os.makedirs(os.path.dirname(out), exist_ok=True)
    run(f'"{BT}/apksigner.bat" sign --ks "{ks}" --ks-pass pass:YOUR_KEYSTORE_PASSWORD --key-pass pass:YOUR_KEYSTORE_PASSWORD --out "{out}" "{wd}/aligned.apk"')
    if os.path.exists(out + ".idsig"): os.remove(out + ".idsig")
    return out
