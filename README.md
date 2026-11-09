<div align="center">

# 20 Wear OS Watch Faces

**Designed with code, real photography and 3D lighting - with touch reactions, a playable game, and Figma + Adobe design files.**

![Wear OS](https://img.shields.io/badge/Wear%20OS-4%20%2F%205-4285F4?logo=wearos&logoColor=white) ![WFF](https://img.shields.io/badge/Watch%20Face%20Format-v2-34A853) ![faces](https://img.shields.io/badge/faces-20-ff7ad9) ![game](https://img.shields.io/badge/game-Pixel%20Quest-yellow) ![AI](https://img.shields.io/badge/AI--assisted-Claude%20%2B%20Codex-7cf0ff)

### [>> Live demo: see every design and TEST THE TOUCH in your browser <<](https://loktrishal-05.github.io/wearos-watchfaces-20/)
### [Play Pixel Quest in the browser](https://loktrishal-05.github.io/wearos-watchfaces-20/game/) &nbsp;|&nbsp; [Download APKs / Figma / Adobe files](https://github.com/loktrishal-05/wearos-watchfaces-20/releases/latest)

<img src="docs/gifs/A01_MeFilter.gif" width="190"> <img src="docs/gifs/R10_ThunderSky.gif" width="190"> <img src="docs/gifs/R12_KoiPond.gif" width="190"> <img src="docs/gifs/A03_PixelQuest.gif" width="190">

</div>

---

## Contents
1. [What this is](#what-this-is)
2. [Gallery](#gallery)
3. [Every design explained](#every-design-explained)
4. [How the faces are designed and built](#how-the-faces-are-designed-and-built)
5. [Test the touch features](#test-the-touch-features)
6. [Design files (Figma and Adobe)](#design-files-figma-and-adobe)
7. [Build from source](#build-from-source)
8. [Repository layout](#repository-layout)
9. [Hosting](#hosting)
10. [Known limits](#known-limits)
11. [Credits, licences and AI disclosure](#credits-licences-and-ai-disclosure)

## What this is
Twenty watch faces for round Wear OS watches (450 x 450), each with its **own way of showing time, date and health info** - not one layout with different wallpapers. Highlights:

- **Real 3D and real photography** - a glossy 3D avatar rendered with three.js, a live-lightning storm over a real panorama, a misty monsoon forest, a manta ray in deep water.
- **Touch** - 18 of 20 faces react to touch (R01 and R10 have none by design): reactions, speed lines, a kitten, a shattering galaxy, ripples.
- **A real game** - tap the PLAY button on *Pixel Quest* and it opens a standalone Android game (jump, double jump, coins, hearts, levels).
- **Living animation** - koi that swim laps with body waves, rain, mist, fireflies, aurora, a moving synthwave grid.
- **Design hand-off** - every face is exported as layered **SVG for Figma** and **PSD for Photoshop**, placed in a watch mockup (10 + 10).

## Gallery
<table>
<tr><td align='center'><img src='docs/gifs/A01_MeFilter.gif' width='170'><br><b>A01 - Me-Filter</b><br><sub>A glossy 3D avatar that waves hello - like a Snapchat 3D sticker on your wrist.</sub></td><td align='center'><img src='docs/gifs/A02_SynthwaveDrive.gif' width='170'><br><b>A02 - Synthwave Drive</b><br><sub>80s neon sunset with a road grid that keeps moving toward the horizon.</sub></td><td align='center'><img src='docs/gifs/A03_PixelQuest.gif' width='170'><br><b>A03 - Pixel Quest</b><br><sub>An 8-bit world where the time is your score - with a real game one tap away.</sub></td><td align='center'><img src='docs/gifs/R01_RainWindow.gif' width='170'><br><b>R01 - Rain Window</b><br><sub>A rainy night street seen through a wet window.</sub></td></tr>
<tr><td align='center'><img src='docs/gifs/R02_MonsoonHills.gif' width='170'><br><b>R02 - Monsoon Hills</b><br><sub>A real misty monsoon forest with a brass sun-dial that follows the sky.</sub></td><td align='center'><img src='docs/gifs/R03_SnowfallNight.gif' width='170'><br><b>R03 - Snowfall Night</b><br><sub>A snowy village at night that tells time in words.</sub></td><td align='center'><img src='docs/gifs/R04_FrostedPane.gif' width='170'><br><b>R04 - Frosted Pane</b><br><sub>Ice crystals growing on a twilight window around a Roman dial.</sub></td><td align='center'><img src='docs/gifs/R05_DeepBlue.gif' width='170'><br><b>R05 - Deep Blue</b><br><sub>A giant manta ray gliding through deep blue water - just the time on top.</sub></td></tr>
<tr><td align='center'><img src='docs/gifs/R06_Cosmos.gif' width='170'><br><b>R06 - Cosmos</b><br><sub>Time as a constellation in a purple nebula.</sub></td><td align='center'><img src='docs/gifs/R07_EmberNight.gif' width='170'><br><b>R07 - Ember Night</b><br><sub>A campfire in a pine forest with glowing dot-matrix numerals.</sub></td><td align='center'><img src='docs/gifs/R08_Fireflies.gif' width='170'><br><b>R08 - Fireflies</b><br><sub>Handwritten glowing digits floating over a dark meadow.</sub></td><td align='center'><img src='docs/gifs/R09_AuroraPeak.gif' width='170'><br><b>R09 - Aurora Peak</b><br><sub>Aurora curtains over snowy peaks with huge gradient numerals.</sub></td></tr>
<tr><td align='center'><img src='docs/gifs/R10_ThunderSky.gif' width='170'><br><b>R10 - Thunder Sky</b><br><sub>A real coastal storm with lightning that strikes live.</sub></td><td align='center'><img src='docs/gifs/R11_GoldenShore.gif' width='170'><br><b>R11 - Golden Shore</b><br><sub>A golden sunset over the sea with a split serif clock.</sub></td><td align='center'><img src='docs/gifs/R12_KoiPond.gif' width='170'><br><b>R12 - Koi Pond</b><br><sub>Two koi really swim laps around a lily pond.</sub></td><td align='center'><img src='docs/gifs/N01_AuroraSmoke.gif' width='170'><br><b>N01 - Aurora Smoke</b><br><sub>Flowing multicolour light waves with smoke where you touch.</sub></td></tr>
<tr><td align='center'><img src='docs/gifs/N02_Mochi.gif' width='170'><br><b>N02 - Mochi</b><br><sub>A kitten that lives in your watch and reacts when you touch it.</sub></td><td align='center'><img src='docs/gifs/N03_NovaHUD.gif' width='170'><br><b>N03 - Nova HUD</b><br><sub>An assistant-style HUD with voice bars and an hour-based greeting.</sub></td><td align='center'><img src='docs/gifs/N04_Orbit.gif' width='170'><br><b>N04 - Orbit</b><br><sub>Hours, minutes and seconds as planets on orbits.</sub></td><td align='center'><img src='docs/gifs/N06_GalaxyWarp.gif' width='170'><br><b>N06 - Galaxy Warp</b><br><sub>Your galaxy picture as a living 3D space - touch to fly through it.</sub></td></tr>
</table>

## Every design explained
Each entry: what the face shows, how touch behaves, and how it was made.

### A01 - Me-Filter
<table><tr><td width="330"><img src="docs/images/A01_MeFilter.jpg" width="320"><br><img src="docs/gifs/A01_MeFilter.gif" width="150"></td><td valign="top">

*A glossy 3D avatar that waves hello - like a Snapchat 3D sticker on your wrist.*

| | |
|---|---|
| **Time** | White camera-caption bar at the bottom (like a photo caption). |
| **Date** | Yellow tilted sticker top-left. |
| **Info** | Steps and battery as a small caption line, message + calendar shortcut icons. |
| **Touch** | Each tap plays the next reaction: blown kiss with 3D hearts -> WOW cheer with stars -> heart-eyes behind the shades with confetti. |
| **Tech** | three.js, glTF, PBR, Playwright, Pillow, WFF AnimatedImages |
| **Credit** | Avatar: Mixamo 'Michelle' (three.js examples). |

**How it was designed:** A real PBR 3D character (free Mixamo 'Michelle' glTF) is lit with image-based light plus key / rim / fill lights and rendered frame by frame in headless Chrome with three.js. The rig bones drive the wave, sway and cheer poses. A neon bokeh backdrop, white sticker outline, glass 'Hi!' bubble and 3D hearts are added in Python. 48 idle frames + 3 x 12 reaction frames become a looping animation and a tap sequence in the Watch Face Format XML.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/A01_MeFilter.apk`

</td></tr></table>

### A02 - Synthwave Drive
<table><tr><td width="330"><img src="docs/images/A02_SynthwaveDrive.jpg" width="320"><br><img src="docs/gifs/A02_SynthwaveDrive.gif" width="150"></td><td valign="top">

*80s neon sunset with a road grid that keeps moving toward the horizon.*

| | |
|---|---|
| **Time** | Chrome italic numerals (Arial Black, skewed) with a white-to-cyan-to-pink gradient and neon edge. |
| **Date** | Flickering neon tube sign (alpha flicker driven by time expressions). |
| **Info** | Steps = a native progress ring around the sun; battery = a pink fuel gauge; steps/fuel text. |
| **Touch** | Tap = TURBO: 14 frames of speed lines radiating from the horizon plus a pink flash. |
| **Tech** | numpy, Pillow, WFF PartDraw arcs, alpha expressions |


**How it was designed:** Everything is drawn by code: a gradient sky, a sun with slits that slide down each frame, two wire-frame mountain ranges and a perspective grid whose lines advance in a 16-frame loop. The numerals are rendered with a vertical chrome gradient and glow, then selected live by alpha expressions on the real time.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/A02_SynthwaveDrive.apk`

</td></tr></table>

### A03 - Pixel Quest
<table><tr><td width="330"><img src="docs/images/A03_PixelQuest.jpg" width="320"><br><img src="docs/gifs/A03_PixelQuest.gif" width="150"></td><td valign="top">

*An 8-bit world where the time is your score - with a real game one tap away.*

| | |
|---|---|
| **Time** | The time is the score, in a yellow pixel font. |
| **Date** | Pixel sprites chosen by weekday / day / month expressions. |
| **Info** | Coins = steps, hearts = battery. |
| **Touch** | Tap the world = LEVEL UP animation. Tap the green PLAY button = opens the real touch game (tap to jump, tap again for a double jump, 3 hearts, level up every 10 coins, best score saved). |
| **Tech** | Java Canvas, Android SDK tools, Codex, WFF Launch |
| **Credit** | Game code: Codex. |

**How it was designed:** Face: pixel art drawn with code and a hand-made 3x5 bitmap font. Game: a standalone Android app written in plain Java/Canvas (no Gradle, no libraries) by Codex, built with aapt2, d8 and apksigner, and verified on the emulator. A browser port is playable on this site.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/A03_PixelQuest.apk`

</td></tr></table>

### R01 - Rain Window
<table><tr><td width="330"><img src="docs/images/R01_RainWindow.jpg" width="320"><br><img src="docs/gifs/R01_RainWindow.gif" width="150"></td><td valign="top">

*A rainy night street seen through a wet window.*

| | |
|---|---|
| **Time** | Big frosted-glass outline numerals, hours above minutes, staggered. |
| **Date** | Written sideways on the glass like a finger trace. |
| **Info** | Steps = a row of 10 rain drops that fill up. |
| **Touch** | No touch effect (removed on request). |
| **Tech** | Pillow, numpy, lens refraction math |
| **Credit** | Background image: AI-generated (owner's choice). |

**How it was designed:** The background is an AI-made rainy-window photo (kept at the owner's request). 34 refractive drops are computed in code: each drop shows an upside-down magnified crop of the scene with highlight and shadow rim. Three drops slide down in a 24-frame loop leaving a clear trail.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R01_RainWindow.apk`

</td></tr></table>

### R02 - Monsoon Hills
<table><tr><td width="330"><img src="docs/images/R02_MonsoonHills.jpg" width="320"><br><img src="docs/gifs/R02_MonsoonHills.gif" width="150"></td><td valign="top">

*A real misty monsoon forest with a brass sun-dial that follows the sky.*

| | |
|---|---|
| **Time** | Frosted 3D-glass digits (bevel + normal-map lighting) under a brass arc; a lit sun ball (06:00-18:00) and moon ball travel along the arc with the real time of day. |
| **Date** | Frosted glass pill. |
| **Info** | Steps = 8 rice-terrace glass slabs that fill; steps and battery text. |
| **Touch** | Soft water-ripple touch effect. |
| **Tech** | equirect projection, ACES tone mapping, FFT noise, normal-map shading |
| **Credit** | Panorama: Poly Haven (CC0). |

**How it was designed:** A CC0 360-degree panorama (Poly Haven 'misty_pines') is projected through a virtual camera that drifts slowly (18 frames). Rain (two depth layers) and tileable FFT-noise mist drift on top. The brass arc, studs, sun, moon and glass digits are shaded in Python with a small normal-map lighting model.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R02_MonsoonHills.apk`

</td></tr></table>

### R03 - Snowfall Night
<table><tr><td width="330"><img src="docs/images/R03_SnowfallNight.jpg" width="320"><br><img src="docs/gifs/R03_SnowfallNight.gif" width="150"></td><td valign="top">

*A snowy village at night that tells time in words.*

| | |
|---|---|
| **Time** | Word clock in serif: 'ten past / ten', 'quarter to / eleven'... 12 phrase and 12 hour-word sprites chosen live. |
| **Date** | Small italic date under the words. |
| **Info** | Steps = footprints in the snow (up to 10). |
| **Touch** | Soft ripple touch effect. |
| **Tech** | Pillow, WFF alpha expressions |


**How it was designed:** Rooftop silhouettes, a glowing lamp and moon are painted in code; snow falls in two parallax loops. The word clock is built from sprites; expressions pick the phrase (round(minute/5)) and switch to the next hour word after 32 minutes.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R03_SnowfallNight.apk`

</td></tr></table>

### R04 - Frosted Pane
<table><tr><td width="330"><img src="docs/images/R04_FrostedPane.jpg" width="320"><br><img src="docs/gifs/R04_FrostedPane.gif" width="150"></td><td valign="top">

*Ice crystals growing on a twilight window around a Roman dial.*

| | |
|---|---|
| **Time** | Analog dial with Roman numerals and slim hands. |
| **Date** | Small frosted window at 3 o'clock. |
| **Info** | Battery = a thermometer glyph filled by percentage; steps text. |
| **Touch** | Soft ripple touch effect. |
| **Tech** | recursive line drawing, WFF rotation expressions |


**How it was designed:** The frost is drawn by a recursive branching (dendrite) algorithm growing inward from the rim over a blue gradient. Numerals are drawn in a serif font; the hands rotate with native angle expressions.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R04_FrostedPane.apk`

</td></tr></table>

### R05 - Deep Blue
<table><tr><td width="330"><img src="docs/images/R05_DeepBlue.jpg" width="320"><br><img src="docs/gifs/R05_DeepBlue.gif" width="150"></td><td valign="top">

*A giant manta ray gliding through deep blue water - just the time on top.*

| | |
|---|---|
| **Time** | Clean white numerals with a soft shadow. |
| **Date** | One small line of text. |
| **Info** | Minimal on purpose. |
| **Touch** | Soft ripple touch effect. |
| **Tech** | OpenCV, Pillow, Ken-Burns camera loop |
| **Credit** | Photo: Arturo de Frias Marques (CC BY-SA 4.0). |

**How it was designed:** A real photo (giant manta ray, Wikimedia Commons CC BY-SA) is extended to a square with blurred water and a darkening reef, then a slow floating camera (24 frames) and subtle marine snow are added. The UI was deliberately reduced to a clean time and date after feedback.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R05_DeepBlue.apk`

</td></tr></table>

### R06 - Cosmos
<table><tr><td width="330"><img src="docs/images/R06_Cosmos.jpg" width="320"><br><img src="docs/gifs/R06_Cosmos.gif" width="150"></td><td valign="top">

*Time as a constellation in a purple nebula.*

| | |
|---|---|
| **Time** | 12 star points on a ring: the hour star is bright, a smaller minute star on an inner ring, joined by a line; a comet orbits as the seconds. |
| **Date** | Small constellation-style label. |
| **Info** | Steps = a row of 5 stars that light up. |
| **Touch** | Soft ripple touch effect. |
| **Tech** | fractal noise, WFF expressions |


**How it was designed:** The nebula is fractal noise coloured purple/blue/pink; stars twinkle in a looping animation. Hour and minute stars are placed by sin/cos expressions of the live time.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R06_Cosmos.apk`

</td></tr></table>

### R07 - Ember Night
<table><tr><td width="330"><img src="docs/images/R07_EmberNight.jpg" width="320"><br><img src="docs/gifs/R07_EmberNight.gif" width="150"></td><td valign="top">

*A campfire in a pine forest with glowing dot-matrix numerals.*

| | |
|---|---|
| **Time** | Dot-matrix numerals (own 5x7 bitmap font) drawn as glowing ember dots that flicker. |
| **Date** | Charred wooden plaque. |
| **Info** | Steps = stacked logs (up to 5). |
| **Touch** | Soft ripple touch effect. |
| **Tech** | bitmap fonts, alpha expressions |


**How it was designed:** Forest silhouettes and fire glow are painted in code; embers rise in a loop. Each digit is a grid of ember dots, and a few dots per digit flicker with sin(time) alpha expressions.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R07_EmberNight.apk`

</td></tr></table>

### R08 - Fireflies
<table><tr><td width="330"><img src="docs/images/R08_Fireflies.jpg" width="320"><br><img src="docs/gifs/R08_Fireflies.gif" width="150"></td><td valign="top">

*Handwritten glowing digits floating over a dark meadow.*

| | |
|---|---|
| **Time** | Glowing handwritten digits placed along a gentle arc. |
| **Date** | Tiny leaf-shaped tag. |
| **Info** | Battery = a moon whose lit part shows the percentage (8 phases). |
| **Touch** | Soft ripple touch effect. |
| **Tech** | Pillow, handwriting font, WFF expressions |


**How it was designed:** Tree silhouettes, a big moon and ground mist are drawn by code; fireflies drift and blink in a loop. The 8 moon phases are pre-rendered and picked by the battery expression.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R08_Fireflies.apk`

</td></tr></table>

### R09 - Aurora Peak
<table><tr><td width="330"><img src="docs/images/R09_AuroraPeak.jpg" width="320"><br><img src="docs/gifs/R09_AuroraPeak.gif" width="150"></td><td valign="top">

*Aurora curtains over snowy peaks with huge gradient numerals.*

| | |
|---|---|
| **Time** | Huge condensed numerals filled with an aurora gradient (green-cyan-magenta): hours on top, minutes below. |
| **Date** | Vertical text on the right. |
| **Info** | A daylight progress line along the bottom plus steps. |
| **Touch** | Soft ripple touch effect. |
| **Tech** | Pillow, gradients, looping animation |


**How it was designed:** Mountain silhouettes, stars and animated aurora curtains are generated by code; the numerals are cut from a gradient. (An experimental ray-cast 3D version was tried and rejected - this is the earlier look, restored.)

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R09_AuroraPeak.apk`

</td></tr></table>

### R10 - Thunder Sky
<table><tr><td width="330"><img src="docs/images/R10_ThunderSky.jpg" width="320"><br><img src="docs/gifs/R10_ThunderSky.gif" width="150"></td><td valign="top">

*A real coastal storm with lightning that strikes live.*

| | |
|---|---|
| **Time** | Analog with big polished-steel lance hands and a red lightning-bolt seconds hand. |
| **Date** | Frosted glass window. |
| **Info** | 'Storm meter': steps move a needle on a glass gauge; battery text. |
| **Touch** | No touch effect (by design). |
| **Tech** | midpoint displacement, panorama projection, WFF SequenceImages, Codex |
| **Credit** | Panorama: Poly Haven (CC0). Base code: Codex. |

**How it was designed:** A CC0 panorama (Poly Haven 'red_hill_cloudy') is graded into a dark storm with drifting procedural clouds and two rain layers. Eight lightning bolts are generated by midpoint displacement with branching forks. Each bolt is a frame sequence with a different prime period, so strikes come at irregular times: four quick flicker pulses plus a sky glow. (Sub-second timing cannot come from expressions, which refresh about once a second, so strikes are frame loops.) Hands are shaded with a bevel/normal-map lighting model.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R10_ThunderSky.apk`

</td></tr></table>

### R11 - Golden Shore
<table><tr><td width="330"><img src="docs/images/R11_GoldenShore.jpg" width="320"><br><img src="docs/gifs/R11_GoldenShore.gif" width="150"></td><td valign="top">

*A golden sunset over the sea with a split serif clock.*

| | |
|---|---|
| **Time** | Serif numerals: hours in white above, minutes in gold below, separated by a thin horizon line. |
| **Date** | Postage-stamp date with serrated edges. |
| **Info** | Steps = 5 seashells that fill; battery text. |
| **Touch** | Soft ripple touch effect. |
| **Tech** | Pillow, gradients, looping animation |


**How it was designed:** Sunset gradient, sun disc and animated wave bands with sun sparkle are drawn in code. The stamp edge is a procedurally serrated polygon.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R11_GoldenShore.apk`

</td></tr></table>

### R12 - Koi Pond
<table><tr><td width="330"><img src="docs/images/R12_KoiPond.jpg" width="320"><br><img src="docs/gifs/R12_KoiPond.gif" width="150"></td><td valign="top">

*Two koi really swim laps around a lily pond.*

| | |
|---|---|
| **Time** | Pebble-white numerals in the middle (hours over minutes). |
| **Date** | Lotus-petal shaped label. |
| **Info** | Steps = 5 pebbles that light up; battery text. |
| **Touch** | Soft ripple touch effect. |
| **Tech** | Pillow, OpenCV, 240-frame WFF sequence |


**How it was designed:** Each koi is a top-view body drawn with a travelling sine wave (12 body poses), shaded with a distance-field bevel, with veined translucent fins and a soft water shadow. A 240-frame, 24-second loop moves both fish on meandering orbits (radius wobble, speed changes) with the heading following the path tangent.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/R12_KoiPond.apk`

</td></tr></table>

### N01 - Aurora Smoke
<table><tr><td width="330"><img src="docs/images/N01_AuroraSmoke.jpg" width="320"><br><img src="docs/gifs/N01_AuroraSmoke.gif" width="150"></td><td valign="top">

*Flowing multicolour light waves with smoke where you touch.*

| | |
|---|---|
| **Time** | Large thin numerals over the waves. |
| **Date** | Small date and battery line. |
| **Info** | Steps/battery text and shortcut icons. |
| **Touch** | Touch spawns a smoke burst through the waves. |
| **Tech** | additive blending, WFF AnimationController TAP |


**How it was designed:** Glowing waves are pre-rendered with additive gradients and looped; the smoke burst is a tap-triggered frame sequence.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/N01_AuroraSmoke.apk`

</td></tr></table>

### N02 - Mochi
<table><tr><td width="330"><img src="docs/images/N02_Mochi.jpg" width="320"><br><img src="docs/gifs/N02_Mochi.gif" width="150"></td><td valign="top">

*A kitten that lives in your watch and reacts when you touch it.*

| | |
|---|---|
| **Time** | Large light numerals above the cat. |
| **Date** | Cozy room scene with a window. |
| **Info** | Idle animation and reaction frames. |
| **Touch** | Tap and the kitten reacts (several reactions). |
| **Tech** | toon drawing, WFF AnimatedImages |


**How it was designed:** The kitten and the room are drawn by code in a toon style; reactions are tap-triggered sequences.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/N02_Mochi.apk`

</td></tr></table>

### N03 - Nova HUD
<table><tr><td width="330"><img src="docs/images/N03_NovaHUD.jpg" width="320"><br><img src="docs/gifs/N03_NovaHUD.gif" width="150"></td><td valign="top">

*An assistant-style HUD with voice bars and an hour-based greeting.*

| | |
|---|---|
| **Time** | Large digits inside concentric rings. |
| **Date** | Small date at the bottom. |
| **Info** | Rings for steps and power, voice-bar equaliser, greeting by hour (GOOD EVENING...). |
| **Touch** | Tap shows a 'listening' pulse. |
| **Tech** | WFF PartDraw, expressions |


**How it was designed:** Neon rings are native arcs driven by steps and battery; the equaliser is a looped animation; the greeting is chosen by the hour expression.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/N03_NovaHUD.apk`

</td></tr></table>

### N04 - Orbit
<table><tr><td width="330"><img src="docs/images/N04_Orbit.jpg" width="320"><br><img src="docs/gifs/N04_Orbit.gif" width="150"></td><td valign="top">

*Hours, minutes and seconds as planets on orbits.*

| | |
|---|---|
| **Time** | Planets orbit on rings; digits at the centre. |
| **Date** | Date + moon day text. |
| **Info** | Steps text. |
| **Touch** | Tap = a star burst. |
| **Tech** | WFF rotation expressions |


**How it was designed:** Planet sprites rotate on orbit rings with angle expressions of the real time; the burst is a tap sequence.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/N04_Orbit.apk`

</td></tr></table>

### N06 - Galaxy Warp
<table><tr><td width="330"><img src="docs/images/N06_GalaxyWarp.jpg" width="320"><br><img src="docs/gifs/N06_GalaxyWarp.gif" width="150"></td><td valign="top">

*Your galaxy picture as a living 3D space - touch to fly through it.*

| | |
|---|---|
| **Time** | Serif digits at the bottom. |
| **Date** | Small date and steps at the top. |
| **Info** | Orbiting star dust and a comet. |
| **Touch** | Tap shatters the galaxy and launches a warp flight, then the galaxy reforms; tilting the watch shifts the layers (Gyro parallax). |
| **Tech** | WFF Gyro, AnimatedImages TAP, numpy |
| **Credit** | Image: owner's own picture. |

**How it was designed:** The owner's galaxy image is split into depth layers with code; a shatter clip (40 frames) and a warp-flight clip (44 frames) play on touch; dust layers orbit and a gyro element gives parallax.

[Try it in the live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) &nbsp;|&nbsp; APK: `13_FINAL_20_FACES/APKs/N06_GalaxyWarp.apk`

</td></tr></table>

## How the faces are designed and built

```mermaid
flowchart LR
  A[Python generators<br/>numpy, Pillow, OpenCV] --> B[Sprites + frame loops<br/>webp / png]
  P[CC0 / public-domain photos<br/>3D models, three.js renders] --> B
  B --> C[Watch Face Format XML<br/>expressions for time, steps, battery]
  C --> D[aapt2 + zipalign + apksigner<br/>signed APK]
  D --> E[Wear OS emulator<br/>live check + recorded taps]
  B --> F[Layer export]
  F --> G[SVG for Figma]
  F --> H[PSD for Photoshop]
  E --> I[Live demo site]
```

**1. Draw.** Every sprite is generated by code (`09_WearOS_Watchface/src14/kit.py` is the shared toolkit: gradients, noise, glow, digit sets, arcs). Where realism matters, real CC0 / public-domain photos are used: equirectangular panoramas are projected through a virtual camera (`src15/photo3d.py`), tone-mapped (ACES) and graded. UI elements (glass digits, brass arcs, steel hands, 3D hearts) are *lit* with a small normal-map model: a bevelled height field from a distance transform, Blinn-Phong highlights and a fake environment reflection (`photo3d.shade3d`).

**2. Make it live.** The Watch Face Format has no scripting; everything dynamic is an *expression*. Digits are 10-sprite sets whose alpha is `([HOUR_0_23] == d) ? 255 : 0`; hands rotate with `angle` expressions; gauges are native arcs or `scaleX` of `[BATTERY_PERCENT]/100`; word clocks pick sprites with `round([MINUTE]/5)`; sun and moon ride an arc with `([HOUR_0_23]*60+[MINUTE])`. Animation that must look smooth is a **frame sequence** (`PartAnimatedImage`), because expressions refresh only about once per second on the emulator.

**3. Touch.** A tap layer (`AnimationController play="TAP"`) plays reaction frames. Lesson learned: a full-screen tap layer swallows taps of buttons beneath it, so tappable icons get an almost invisible hit-target on top (see `Face._finish`). App launching uses `<Launch target="package/package.Activity"/>`.

**4. Package and verify.** XML + resources -> `aapt2 link` -> `zipalign` -> `apksigner`. Each face is installed on a Wear OS emulator, set as the active face with `DEBUG_SURFACE set-watchface`, and recorded while a script taps the screen - those recordings are the videos and GIFs here.

**5. Realistic scenes (3D).** *Me-Filter* renders a glTF character offline in headless Chrome (three.js, IBL lighting, bone poses); *Thunder Sky* generates branching lightning with midpoint displacement; *Koi Pond* pre-renders 12 body-wave poses and flies them along meandering orbits (240 frames).

**6. Hand-off.** `src15/make_package.py` exports each face's layers to layered SVG (Figma) and PSD (Photoshop) and composes them into a procedurally drawn watch mockup.

**Tools.** Claude (design + code) and Codex (OpenAI) wrote the code; Codex wrote the Pixel Quest app, the base of Thunder Sky and the browser port of the game. Logged in `06_Compliance_Records/AI_Use_Log.md`.

## Test the touch features
**A. In the browser (nothing to install):** open the [live demo](https://loktrishal-05.github.io/wearos-watchfaces-20/) (or run `python -m http.server -d docs 8000` locally), pick a design, click the watch screen. You see the real recorded reaction for that touch (faces with several reactions cycle through them). Arrow keys switch designs. The [Pixel Quest page](https://loktrishal-05.github.io/wearos-watchfaces-20/game/) is playable - mouse, touch or Space.

**B. On a Wear OS emulator or your own watch:**
```bash
# emulator: Android Studio > Device Manager > Wear OS (API 34+) round device
adb install -r 13_FINAL_20_FACES/APKs/R12_KoiPond.apk
adb install -r 13_FINAL_20_FACES/APKs/PixelQuest_Game.apk         # needed for A03's PLAY button
adb shell am broadcast -a com.google.android.wearable.app.DEBUG_SURFACE --es operation set-watchface --es watchFaceId com.nightglass.r12v2   # emulator only
# real watch: enable Developer options > Wireless debugging, then
adb connect <ip>:<port>      # then adb install as above, and long-press the current face to pick the new one
```
Face ids are `com.nightglass.<aNN|rNN>v2` (e.g. `a01v2`, `r10v2`); the N-series are `com.nightglass.n01` ... `n06`.

**C. What to try:** A01 tap 3 times (3 reactions) - A02 tap (turbo) - A03 tap the world (LEVEL UP) and the green button (game) - N06 tap (shatter + warp) and tilt the watch - N02 tap the kitten - R10 just wait ~10 s for lightning.

## Design files (Figma and Adobe)
`14_SEND_READY/` holds two sets:

| Set | Faces | Files per face |
|---|---|---|
| `FIGMA_10` | A01-A03, R01-R07 | `*_WITH_MOCKUP.svg` (layered, drag into Figma), `*_DESIGN_ONLY.svg`, mockup PNG, flat PNG, live video; plus `ALL_10_BOARD.svg` |
| `ADOBE_10` | R08-R12, N01-N04, N06 | `*_WITH_MOCKUP.psd` (1200 x 1200, layers: background, strap, screen, design layers, case, glass), mockup PNG, flat PNG, live video |

Faces N01-N06 draw time/date as live system text, so their PSD has the sprite layers (hidden) plus one visible emulator-capture layer.

## Hosting
The demo is the static folder `docs/` served by GitHub Pages (Settings > Pages > Deploy from branch > `main` / `/docs`). No build step; it also works on Netlify / Vercel or locally with `python -m http.server -d docs 8000`. Downloads (APKs, Figma set, Adobe set) are attached to the [latest release](https://github.com/loktrishal-05/wearos-watchfaces-20/releases/latest).

## Build from source
Requirements: Windows or Linux, Python 3.10+ (`numpy pillow opencv-python psd-tools scipy`), Android SDK build-tools 34+, a keystore of your own (the original is not in the repo), Chrome + `pip install playwright` and `npm i three @pixiv/three-vrm` for the 3D avatar.
```bash
cd 09_WearOS_Watchface/src14 && python r12_koipond.py        # -> APKs_v2/R12_KoiPond.apk + export14/R12_KoiPond/
cd ../src15 && python r02_monsoonhills.py                    # photo-based faces need the panoramas listed in assets_web/LICENSES.txt
cd ../src15 && python make_package.py                        # Figma / Adobe sets with mockups
cd ../game_a03 && bash build.sh                              # Pixel Quest app
```

## Repository layout
```
13_FINAL_20_FACES/   APKs (20 faces + game), videos, showcase page, Figma/Adobe exports
14_SEND_READY/       FIGMA_10 + ADOBE_10 with mockups, overview sheets, how-to notes
09_WearOS_Watchface/
  src13/             first-generation faces (N-series) and the packaging code (wfpack.py)
  src14/             shared kit.py + R/A faces + exporters (psd, svg)
  src15/             photo/3D toolkit, realistic faces, 3D avatar, mockup + package + site builders
  game_a03/          Pixel Quest Android source (plain SDK, no Gradle)
06_Compliance_Records/AI_Use_Log.md
```

## Known limits
- Tested on the **Wear OS emulator only** - not yet on a physical watch (battery use and real-device frame rate are unverified).
- The emulator refreshes expressions about once a second, so every smooth effect is a pre-rendered frame loop; a real watch may refresh faster.
- Photo-based faces use CC0 / CC BY-SA photos (credits below); R01 keeps an AI-generated background image.
- The Figma cloud copy from an earlier session is outdated - use the SVGs in this repo.

## Credits, licences and AI disclosure
- **Code and layouts:** AI-assisted (Claude, Codex). These are personal designs, **not hand-made contest entries**, and must not be submitted to the Titan Watch Face Design Challenge.
- **Panoramas:** Poly Haven (CC0): `misty_pines`, `red_hill_cloudy`, `qwantani_night`, `kloofendal_misty_morning`.
- **Photos:** giant manta ray - Arturo de Frias Marques (CC BY-SA 4.0, Wikimedia Commons); other NOAA reef photos are public domain.
- **3D avatar:** Mixamo "Michelle" glTF from the three.js examples (MIT-licensed examples; asset terms of Mixamo apply).
- **Fonts:** system fonts from Windows only for generating the sprites.
- **Game:** Pixel Quest by Codex; a browser port for this site.
