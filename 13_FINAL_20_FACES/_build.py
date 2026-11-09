import os, subprocess, shutil, glob
R = r"C:/Users/Lohith k/Desktop/Titan , Fastrack warch"; W = R + "/09_WearOS_Watchface"; O = R + "/13_FINAL_20_FACES"
caps = {
 "R01_RainWindow": "Earlier rainy-window photo background (restored on request) with frosted outline numerals, date written sideways, steps = 10 rain drops. (no tap effect)",
 "R02_MonsoonHills": "REAL photographed misty monsoon forest (CC0 panorama, 3D camera drift) + live rain and mist; brass sun-dial arc with a lit sun / moon ball that follows the real time; frosted 3D glass digits; glass date pill; rice-terrace steps",
 "R03_SnowfallNight": "Word clock in serif (\"twenty to eleven\"); steps = footprints in the snow",
 "R04_FrostedPane": "Roman-numeral dial on drawn frost crystals; date window at 3; battery = thermometer",
 "R05_DeepBlue": "Real cinematic photo of a giant manta ray in deep blue water (Wikimedia, CC BY-SA, Arturo de Frias Marques), slow floating camera, only a clean time and a small date on top",
 "R06_Cosmos": "Constellation clock: hour star, minute star joined by a line, comet = seconds; steps = 5 stars",
 "R07_EmberNight": "Ember dot-matrix numerals with flicker; charred-wood date plaque; steps = logs",
 "R08_Fireflies": "Handwritten glowing digits along an arc; leaf date tag; battery = moon phase",
 "R09_AuroraPeak": "Huge condensed numerals filled with aurora colours; vertical date; daylight line; animated aurora over mountains (the earlier look, restored)",
 "R10_ThunderSky": "REAL coastal storm photo graded dark; live lightning with flicker and sky glow at irregular times; polished steel lance hands, red lightning seconds hand; glass date + storm meter. (no tap effect)",
 "R11_GoldenShore": "Serif hours (white) over minutes (gold) split by a horizon line; stamp date; steps = 5 shells",
 "R12_KoiPond": "Only two koi, swimming for real: each follows its own meandering lap around the pond with a live body wave and tail beat; time in pebble-white numerals in the middle; lotus-petal date; steps = pebbles",
 "A01_MeFilter": "Real glossy PBR 3D character (free Mixamo glTF, rendered with three.js lighting): waves and says Hi!, sways, sticker outline + neon halo. Tap = 3 reactions: blown kiss with 3D hearts, WOW cheer, heart-eyes behind the shades. No photo of you.",
 "A02_SynthwaveDrive": "80s neon: striped sun, moving grid, chrome italic time, neon-tube date, steps ring around the sun. Tap = turbo",
 "A03_PixelQuest": "8-bit world: time = score, steps = coins, battery = hearts. Tap = LEVEL UP. Press the green PLAY button to open the REAL touch game (tap = jump, double jump, coins, hearts, levels)",
 "N01_AuroraSmoke": "Glowing multicolour waves + smoke where you touch", "N02_Mochi": "Original kitten that reacts to taps (room is now code-drawn)",
 "N03_NovaHUD": "Assistant-style HUD rings, voice bars, greeting by hour", "N04_Orbit": "Seconds/minutes/hours as orbiting planets, star burst on tap",
 "N06_GalaxyWarp": "Your galaxy image: shatter + warp flight on tap, orbiting star dust, tilt parallax"}
srcs = {}
for k in caps:
    for p in (W + f"/rec_v2/{k}.mp4", R + f"/_ARCHIVE_AI_made_old_R_series/12_ALL_17_SHOWCASE/videos/{k.replace('NovaHUD', 'Nova')}.mp4"):
        if os.path.exists(p) and os.path.getsize(p) > 1000: srcs[k] = p; break
fig = ["A01_MeFilter", "A02_SynthwaveDrive", "A03_PixelQuest"] + [f"R0{i}" for i in range(1, 8)]
h = ['<!doctype html><meta charset=utf-8><title>20 watch faces</title><style>body{margin:0;background:#101014;color:#eee;font:15px Segoe UI,Arial}h1{padding:22px 28px 0}p.n{padding:0 28px;color:#9aa}main{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:22px;padding:24px 28px}figure{margin:0}video{width:100%;border-radius:50%;background:#000}figcaption b{display:block;margin-top:8px}figcaption span{color:#a9b;font-size:13px}</style><h1>20 watch faces (personal AI-assisted designs)</h1><p class=n>Time, date and info look different on every face. R01 uses its earlier AI-made background photo, N06 your galaxy image, A01 a free CC0 3D avatar; R02/R10 use free CC0 Poly Haven panoramas and R05 a CC BY-SA turtle photo; everything else is drawn by code. These are emulator recordings with real taps (center of screen). Not for the Titan contest.</p><main>']
for k, c in caps.items():
    if k not in srcs: print("missing", k); continue
    dst = f"{O}/videos/{k}.mp4"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", srcs[k], "-vf", "scale=454:454", "-c:v", "libx264", "-crf", "26", "-pix_fmt", "yuv420p", "-movflags", "+faststart", dst], check=True)
    h.append(f'<figure><video src="videos/{k}.mp4" autoplay muted loop playsinline></video><figcaption><b>{k.replace("_", " ")}</b><span>{c}</span></figcaption></figure>')
open(O + "/index.html", "w", encoding="utf-8").write("".join(h) + "</main>"); print(len(srcs), "videos")
