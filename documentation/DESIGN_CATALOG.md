# Design catalog

Descriptions are generated from `src/realistic/faces_data.py`, the single source of truth. Run `python tools/build_catalog.py` after editing design descriptions.

## A01_MeFilter — Me-Filter

![Me-Filter](../docs/images/A01_MeFilter.jpg)

A glossy 3D avatar that waves hello - like a Snapchat 3D sticker on your wrist.

**Time:** White camera-caption bar at the bottom (like a photo caption).

**Date:** Yellow tilted sticker top-left.

**Info:** Steps and battery as a small caption line, message + calendar shortcut icons.

**Touch:** Each tap plays the next reaction: blown kiss with 3D hearts -> WOW cheer with stars -> heart-eyes behind the shades with confetti.

**How built:** A real PBR 3D character (free Mixamo 'Michelle' glTF) is lit with image-based light plus key / rim / fill lights and rendered frame by frame in headless Chrome with three.js. The rig bones drive the wave, sway and cheer poses. A neon bokeh backdrop, white sticker outline, glass 'Hi!' bubble and 3D hearts are added in Python. 48 idle frames + 3 x 12 reaction frames become a looping animation and a tap sequence in the Watch Face Format XML.

**Credit:** Avatar: Mixamo 'Michelle' (three.js examples).

## A02_SynthwaveDrive — Synthwave Drive

![Synthwave Drive](../docs/images/A02_SynthwaveDrive.jpg)

80s neon sunset with a road grid that keeps moving toward the horizon.

**Time:** Chrome italic numerals (Arial Black, skewed) with a white-to-cyan-to-pink gradient and neon edge.

**Date:** Flickering neon tube sign (alpha flicker driven by time expressions).

**Info:** Steps = a native progress ring around the sun; battery = a pink fuel gauge; steps/fuel text.

**Touch:** Tap = TURBO: 14 frames of speed lines radiating from the horizon plus a pink flash.

**How built:** Everything is drawn by code: a gradient sky, a sun with slits that slide down each frame, two wire-frame mountain ranges and a perspective grid whose lines advance in a 16-frame loop. The numerals are rendered with a vertical chrome gradient and glow, then selected live by alpha expressions on the real time.

## A03_PixelQuest — Pixel Quest

![Pixel Quest](../docs/images/A03_PixelQuest.jpg)

An 8-bit world where the time is your score - with a real game one tap away.

**Time:** The time is the score, in a yellow pixel font.

**Date:** Pixel sprites chosen by weekday / day / month expressions.

**Info:** Coins = steps, hearts = battery.

**Touch:** Tap the world = LEVEL UP animation. Tap the green PLAY button = opens the real touch game (tap to jump, tap again for a double jump, 3 hearts, level up every 10 coins, best score saved).

**How built:** Face: pixel art drawn with code and a hand-made 3x5 bitmap font. Game: a standalone Android app written in plain Java/Canvas (no Gradle, no libraries) by Codex, built with aapt2, d8 and apksigner, and verified on the emulator. A browser port is playable on this site.

**Credit:** Game code: Codex.

## R01_RainWindow — Rain Window

![Rain Window](../docs/images/R01_RainWindow.jpg)

A rainy night street seen through a wet window.

**Time:** Big frosted-glass outline numerals, hours above minutes, staggered.

**Date:** Written sideways on the glass like a finger trace.

**Info:** Steps = a row of 10 rain drops that fill up.

**Touch:** No touch effect (removed on request).

**How built:** The background is an AI-made rainy-window photo (kept at the owner's request). 34 refractive drops are computed in code: each drop shows an upside-down magnified crop of the scene with highlight and shadow rim. Three drops slide down in a 24-frame loop leaving a clear trail.

**Credit:** Background image: AI-generated (owner's choice).

## R02_MonsoonHills — Monsoon Hills

![Monsoon Hills](../docs/images/R02_MonsoonHills.jpg)

A real misty monsoon forest with a brass sun-dial that follows the sky.

**Time:** Frosted 3D-glass digits (bevel + normal-map lighting) under a brass arc; a lit sun ball (06:00-18:00) and moon ball travel along the arc with the real time of day.

**Date:** Frosted glass pill.

**Info:** Steps = 8 rice-terrace glass slabs that fill; steps and battery text.

**Touch:** Soft water-ripple touch effect.

**How built:** A CC0 360-degree panorama (Poly Haven 'misty_pines') is projected through a virtual camera that drifts slowly (18 frames). Rain (two depth layers) and tileable FFT-noise mist drift on top. The brass arc, studs, sun, moon and glass digits are shaded in Python with a small normal-map lighting model.

**Credit:** Panorama: Poly Haven (CC0).

## R03_SnowfallNight — Snowfall Night

![Snowfall Night](../docs/images/R03_SnowfallNight.jpg)

A snowy village at night that tells time in words.

**Time:** Word clock in serif: 'ten past / ten', 'quarter to / eleven'... 12 phrase and 12 hour-word sprites chosen live.

**Date:** Small italic date under the words.

**Info:** Steps = footprints in the snow (up to 10).

**Touch:** Soft ripple touch effect.

**How built:** Rooftop silhouettes, a glowing lamp and moon are painted in code; snow falls in two parallax loops. The word clock is built from sprites; expressions pick the phrase (round(minute/5)) and switch to the next hour word after 32 minutes.

## R04_FrostedPane — Frosted Pane

![Frosted Pane](../docs/images/R04_FrostedPane.jpg)

Ice crystals growing on a twilight window around a Roman dial.

**Time:** Analog dial with Roman numerals and slim hands.

**Date:** Small frosted window at 3 o'clock.

**Info:** Battery = a thermometer glyph filled by percentage; steps text.

**Touch:** Soft ripple touch effect.

**How built:** The frost is drawn by a recursive branching (dendrite) algorithm growing inward from the rim over a blue gradient. Numerals are drawn in a serif font; the hands rotate with native angle expressions.

## R05_DeepBlue — Deep Blue

![Deep Blue](../docs/images/R05_DeepBlue.jpg)

A giant manta ray gliding through deep blue water - just the time on top.

**Time:** Clean white numerals with a soft shadow.

**Date:** One small line of text.

**Info:** Minimal on purpose.

**Touch:** Soft ripple touch effect.

**How built:** A real photo (giant manta ray, Wikimedia Commons CC BY-SA) is extended to a square with blurred water and a darkening reef, then a slow floating camera (24 frames) and subtle marine snow are added. The UI was deliberately reduced to a clean time and date after feedback.

**Credit:** Photo: Arturo de Frias Marques (CC BY-SA 4.0).

## R06_Cosmos — Cosmos

![Cosmos](../docs/images/R06_Cosmos.jpg)

Time as a constellation in a purple nebula.

**Time:** 12 star points on a ring: the hour star is bright, a smaller minute star on an inner ring, joined by a line; a comet orbits as the seconds.

**Date:** Small constellation-style label.

**Info:** Steps = a row of 5 stars that light up.

**Touch:** Soft ripple touch effect.

**How built:** The nebula is fractal noise coloured purple/blue/pink; stars twinkle in a looping animation. Hour and minute stars are placed by sin/cos expressions of the live time.

## R07_EmberNight — Ember Night

![Ember Night](../docs/images/R07_EmberNight.jpg)

A campfire in a pine forest with glowing dot-matrix numerals.

**Time:** Dot-matrix numerals (own 5x7 bitmap font) drawn as glowing ember dots that flicker.

**Date:** Charred wooden plaque.

**Info:** Steps = stacked logs (up to 5).

**Touch:** Soft ripple touch effect.

**How built:** Forest silhouettes and fire glow are painted in code; embers rise in a loop. Each digit is a grid of ember dots, and a few dots per digit flicker with sin(time) alpha expressions.

## R08_Fireflies — Fireflies

![Fireflies](../docs/images/R08_Fireflies.jpg)

Handwritten glowing digits floating over a dark meadow.

**Time:** Glowing handwritten digits placed along a gentle arc.

**Date:** Tiny leaf-shaped tag.

**Info:** Battery = a moon whose lit part shows the percentage (8 phases).

**Touch:** Soft ripple touch effect.

**How built:** Tree silhouettes, a big moon and ground mist are drawn by code; fireflies drift and blink in a loop. The 8 moon phases are pre-rendered and picked by the battery expression.

## R09_AuroraPeak — Aurora Peak

![Aurora Peak](../docs/images/R09_AuroraPeak.jpg)

Aurora curtains over snowy peaks with huge gradient numerals.

**Time:** Huge condensed numerals filled with an aurora gradient (green-cyan-magenta): hours on top, minutes below.

**Date:** Vertical text on the right.

**Info:** A daylight progress line along the bottom plus steps.

**Touch:** Soft ripple touch effect.

**How built:** Mountain silhouettes, stars and animated aurora curtains are generated by code; the numerals are cut from a gradient. (An experimental ray-cast 3D version was tried and rejected - this is the earlier look, restored.)

## R10_ThunderSky — Thunder Sky

![Thunder Sky](../docs/images/R10_ThunderSky.jpg)

A real coastal storm with lightning that strikes live.

**Time:** Analog with big polished-steel lance hands and a red lightning-bolt seconds hand.

**Date:** Frosted glass window.

**Info:** 'Storm meter': steps move a needle on a glass gauge; battery text.

**Touch:** No touch effect (by design).

**How built:** A CC0 panorama (Poly Haven 'red_hill_cloudy') is graded into a dark storm with drifting procedural clouds and two rain layers. Eight lightning bolts are generated by midpoint displacement with branching forks. Each bolt is a frame sequence with a different prime period, so strikes come at irregular times: four quick flicker pulses plus a sky glow. (Sub-second timing cannot come from expressions, which refresh about once a second, so strikes are frame loops.) Hands are shaded with a bevel/normal-map lighting model.

**Credit:** Panorama: Poly Haven (CC0). Base code: Codex.

## R11_GoldenShore — Golden Shore

![Golden Shore](../docs/images/R11_GoldenShore.jpg)

A golden sunset over the sea with a split serif clock.

**Time:** Serif numerals: hours in white above, minutes in gold below, separated by a thin horizon line.

**Date:** Postage-stamp date with serrated edges.

**Info:** Steps = 5 seashells that fill; battery text.

**Touch:** Soft ripple touch effect.

**How built:** Sunset gradient, sun disc and animated wave bands with sun sparkle are drawn in code. The stamp edge is a procedurally serrated polygon.

## R12_KoiPond — Koi Pond

![Koi Pond](../docs/images/R12_KoiPond.jpg)

Two koi really swim laps around a lily pond.

**Time:** Pebble-white numerals in the middle (hours over minutes).

**Date:** Lotus-petal shaped label.

**Info:** Steps = 5 pebbles that light up; battery text.

**Touch:** Soft ripple touch effect.

**How built:** Each koi is a top-view body drawn with a travelling sine wave (12 body poses), shaded with a distance-field bevel, with veined translucent fins and a soft water shadow. A 240-frame, 24-second loop moves both fish on meandering orbits (radius wobble, speed changes) with the heading following the path tangent.

## N01_AuroraSmoke — Aurora Smoke

![Aurora Smoke](../docs/images/N01_AuroraSmoke.jpg)

Flowing multicolour light waves with smoke where you touch.

**Time:** Large thin numerals over the waves.

**Date:** Small date and battery line.

**Info:** Steps/battery text and shortcut icons.

**Touch:** Touch spawns a smoke burst through the waves.

**How built:** Glowing waves are pre-rendered with additive gradients and looped; the smoke burst is a tap-triggered frame sequence.

## N02_Mochi — Mochi

![Mochi](../docs/images/N02_Mochi.jpg)

A kitten that lives in your watch and reacts when you touch it.

**Time:** Large light numerals above the cat.

**Date:** Cozy room scene with a window.

**Info:** Idle animation and reaction frames.

**Touch:** Tap and the kitten reacts (several reactions).

**How built:** The kitten and the room are drawn by code in a toon style; reactions are tap-triggered sequences.

## N03_NovaHUD — Nova HUD

![Nova HUD](../docs/images/N03_NovaHUD.jpg)

An assistant-style HUD with voice bars and an hour-based greeting.

**Time:** Large digits inside concentric rings.

**Date:** Small date at the bottom.

**Info:** Rings for steps and power, voice-bar equaliser, greeting by hour (GOOD EVENING...).

**Touch:** Tap shows a 'listening' pulse.

**How built:** Neon rings are native arcs driven by steps and battery; the equaliser is a looped animation; the greeting is chosen by the hour expression.

## N04_Orbit — Orbit

![Orbit](../docs/images/N04_Orbit.jpg)

Hours, minutes and seconds as planets on orbits.

**Time:** Planets orbit on rings; digits at the centre.

**Date:** Date + moon day text.

**Info:** Steps text.

**Touch:** Tap = a star burst.

**How built:** Planet sprites rotate on orbit rings with angle expressions of the real time; the burst is a tap sequence.

## N06_GalaxyWarp — Galaxy Warp

![Galaxy Warp](../docs/images/N06_GalaxyWarp.jpg)

Your galaxy picture as a living 3D space - touch to fly through it.

**Time:** Serif digits at the bottom.

**Date:** Small date and steps at the top.

**Info:** Orbiting star dust and a comet.

**Touch:** Tap shatters the galaxy and launches a warp flight, then the galaxy reforms; tilting the watch shifts the layers (Gyro parallax).

**How built:** The owner's galaxy image is split into depth layers with code; a shatter clip (40 frames) and a warp-flight clip (44 frames) play on touch; dust layers orbit and a gyro element gives parallax.

**Credit:** Image: owner's own picture.
