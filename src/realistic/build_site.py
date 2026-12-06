"""Generate docs/index.html (interactive showcase) from faces_data.py"""
import os, sys, json, html
sys.path.insert(0, os.path.dirname(__file__))
from faces_data import FACES
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); SITE = os.path.join(ROOT, "docs")
REPO = "loktrishal-05/wearos-watchfaces-20"
for f in FACES:
    f["taps"] = [t for t in ("tap1", "tap2") if os.path.exists(os.path.join(SITE, "videos", f"{f['id']}_{t}.mp4"))]
data = json.dumps(FACES, ensure_ascii=False)
page = r"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>20 Wear OS Watch Faces</title>
<meta name="description" content="20 designed Wear OS watch faces with touch demos, a playable game, Figma and Adobe design files.">
<style>
:root{--bg:#0b0c12;--card:#14161f;--line:#252838;--tx:#e9ecf8;--mut:#98a0bd;--acc:#7cf0ff;--acc2:#ff7ad9}
@media (prefers-color-scheme: light){:root{--bg:#f4f5fa;--card:#fff;--line:#dfe2ee;--tx:#171a29;--mut:#5a6180;--acc:#0a7d96;--acc2:#c0207e}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--tx);font:16px/1.55 system-ui,Segoe UI,Roboto,sans-serif}
a{color:var(--acc)}header{padding:64px 20px 24px;text-align:center;background:radial-gradient(ellipse at 50% 0,rgba(124,240,255,.14),transparent 60%)}
h1{font-size:clamp(2rem,5vw,3.4rem);margin:0 0 8px;letter-spacing:-.02em}header p{max-width:680px;margin:0 auto 22px;color:var(--mut)}
.btns{display:flex;gap:12px;justify-content:center;flex-wrap:wrap}.btn{display:inline-block;padding:11px 20px;border-radius:999px;border:1px solid var(--line);color:var(--tx);text-decoration:none;font-weight:600;background:var(--card)}
.btn.p{background:linear-gradient(90deg,var(--acc),var(--acc2));color:#05060a;border:0}
section{max-width:1180px;margin:0 auto;padding:36px 20px}h2{font-size:1.7rem;margin:0 0 6px}.sub{color:var(--mut);margin:0 0 22px}
.demo{display:grid;grid-template-columns:minmax(300px,520px) 1fr;gap:34px;align-items:start}@media(max-width:860px){.demo{grid-template-columns:1fr}}
.watch{position:relative;width:100%;aspect-ratio:1;border-radius:18px;overflow:hidden;box-shadow:0 20px 60px rgba(0,0,0,.45);user-select:none;-webkit-user-select:none}
.watch img{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}.screen{position:absolute;left:23.333%;top:22.5%;width:53.333%;height:53.333%;border-radius:50%;overflow:hidden;background:#000;cursor:pointer;touch-action:manipulation}
.screen video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.screen video.tap{display:none}.rip{position:absolute;border-radius:50%;border:2px solid rgba(255,255,255,.8);pointer-events:none;animation:rip .7s ease-out forwards}
@keyframes rip{from{width:0;height:0;opacity:.9;transform:translate(-50%,-50%)}to{width:90px;height:90px;opacity:0;transform:translate(-50%,-50%)}}
.hint{text-align:center;color:var(--mut);margin-top:10px;font-size:.92rem}.hint b{color:var(--acc)}
.info h3{margin:0 0 4px;font-size:1.6rem}.tag{color:var(--mut);margin:0 0 14px}.badge{display:inline-block;padding:3px 10px;border-radius:999px;background:rgba(124,240,255,.12);color:var(--acc);font-size:.8rem;font-weight:700;margin-right:6px}
dl{margin:14px 0;display:grid;grid-template-columns:90px 1fr;gap:8px 14px}dt{color:var(--mut);font-weight:600}dd{margin:0}.how{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px;margin-top:12px;font-size:.95rem}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0}.chip{padding:6px 12px;border-radius:999px;border:1px solid var(--line);background:var(--card);color:var(--tx);cursor:pointer;font-size:.85rem}.chip.on{background:var(--acc);color:#04070b;border-color:var(--acc);font-weight:700}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:16px}.card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;cursor:pointer;transition:transform .15s}.card:hover{transform:translateY(-3px)}
.card img{width:100%;display:block;aspect-ratio:1;object-fit:cover}.card div{padding:10px 12px}.card b{display:block}.card span{color:var(--mut);font-size:.82rem}
.game{display:flex;justify-content:center}iframe{width:100%;max-width:560px;aspect-ratio:1/1.08;border:1px solid var(--line);border-radius:16px;background:#000}
.steps{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;counter-reset:s}.step{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:14px 16px}.step:before{counter-increment:s;content:counter(s);display:inline-grid;place-items:center;width:26px;height:26px;border-radius:50%;background:var(--acc);color:#04070b;font-weight:800;margin-bottom:6px}
footer{padding:30px 20px 60px;text-align:center;color:var(--mut);font-size:.9rem}code{background:var(--card);padding:2px 6px;border-radius:6px}
</style></head><body>
<header><h1>20 Wear OS Watch Faces</h1><p>Designed with code, real photography and 3D lighting. Tap the watch below to test the touch reactions, play the Pixel Quest game in your browser, and read how each design was made.</p>
<div class="btns"><a class="btn p" href="#demo">Try the touch demo</a><a class="btn" href="#game">Play Pixel Quest</a><a class="btn" href="#gallery">All 20 Wear OS designs</a><a class="btn" href="analog/">20 analogue designs</a><a class="btn" href="https://github.com/__REPO__/releases/latest">Downloads (APK, Figma, Adobe)</a></div></header>
<section id="demo"><h2>Touch demo</h2><p class="sub">These are real recordings of the faces running on a Wear OS emulator. Click / tap the screen: the watch plays the reaction recorded for that touch.</p>
<div class="demo"><div><div class="watch" id="watch"><img src="frame/bg.jpg" alt=""><div class="screen" id="screen"><video id="vi" class="idle" muted loop playsinline autoplay></video><video id="vt" class="tap" muted playsinline></video></div><img src="frame/over.png" alt=""></div><div class="hint" id="hint"></div></div>
<div class="info"><div><span class="badge" id="b1"></span><span class="badge" id="b2"></span></div><h3 id="nm"></h3><p class="tag" id="tg"></p>
<dl><dt>Time</dt><dd id="tm"></dd><dt>Date</dt><dd id="dt"></dd><dt>Info</dt><dd id="inf"></dd><dt>Touch</dt><dd id="th"></dd></dl><div class="how"><b>How it was designed</b><br><span id="hw"></span><div style="margin-top:8px;color:var(--mut);font-size:.85rem" id="te"></div><div style="color:var(--mut);font-size:.85rem" id="cr"></div></div><div class="chips" id="chips"></div></div></div></section>
<section id="gallery"><h2>All 20 designs</h2><p class="sub">Click a design to load it into the demo.</p><div class="grid" id="grid"></div></section>
<section id="game"><h2>Play Pixel Quest</h2><p class="sub">The real Android game that opens from the A03 face, ported to the browser. Tap / click / Space to jump, again in the air to double-jump. Collect 10 coins to level up.</p><div class="game"><iframe src="game/index.html" title="Pixel Quest" loading="lazy"></iframe></div></section>
<section id="how"><h2>How the faces are made</h2><p class="sub">No templates and no design app: every face is generated by Python and packaged as a Wear OS Watch Face Format (WFF v2) APK.</p>
<div class="steps"><div class="step"><b>Draw</b><br>Backgrounds, sprites and digit sets are drawn with numpy / Pillow, or taken from CC0 / public-domain photos and panoramas, then lit with a small normal-map shading model.</div>
<div class="step"><b>Animate</b><br>Loops are frame sequences (webp). Time, steps and battery are live WFF expressions that pick digits, rotate hands and fill gauges.</div>
<div class="step"><b>Package</b><br>XML + resources are compiled with aapt2, aligned with zipalign and signed with apksigner.</div>
<div class="step"><b>Verify</b><br>Every face is installed on a Wear OS emulator, set live and recorded with real taps (that is what you see here).</div>
<div class="step"><b>Export</b><br>Each face's layers are exported to layered SVG (Figma) and PSD (Adobe) and placed in a watch mockup.</div></div></section>
<footer>AI-assisted personal designs (code and layouts by Claude and Codex) - not hand-made contest entries. Photo credits: Poly Haven (CC0), NOAA / Wikimedia Commons, Arturo de Frias Marques (CC BY-SA 4.0).<br>Source & files: <a href="https://github.com/__REPO__">github.com/__REPO__</a></footer>
<script>
const FACES=__DATA__;let cur=0,tapIdx=0;const $=id=>document.getElementById(id);
const vi=$('vi'),vt=$('vt');
function show(i){cur=i;tapIdx=0;const f=FACES[i];vi.src='videos/'+f.id+'_idle.mp4';vi.play().catch(()=>{});vt.style.display='none';
 $('b1').textContent=f.group;$('b2').textContent=f.badge;$('nm').textContent=f.id.replace('_',' ').replace('_',' - ').replace(/([a-z])([A-Z])/g,'$1 $2');$('tg').textContent=f.tagline;$('tm').textContent=f.time;$('dt').textContent=f.date;$('inf').textContent=f.info;$('th').textContent=f.touch;$('hw').textContent=f.how;$('te').textContent='Tech: '+f.tech;$('cr').textContent=f.credit?'Credit: '+f.credit:'';
 $('hint').innerHTML=f.taps.length?'<b>Tap the watch screen</b> to see this design react':'This design has no touch effect (by design).';
 document.querySelectorAll('.chip').forEach((c,k)=>c.classList.toggle('on',k===i));}
$('screen').addEventListener('pointerdown',e=>{const r=$('screen').getBoundingClientRect(),d=document.createElement('div');d.className='rip';d.style.left=(e.clientX-r.left)+'px';d.style.top=(e.clientY-r.top)+'px';$('screen').appendChild(d);setTimeout(()=>d.remove(),750);
 const f=FACES[cur];if(!f.taps.length)return;const t=f.taps[tapIdx%f.taps.length];tapIdx++;vt.src='videos/'+f.id+'_'+t+'.mp4';vt.style.display='block';vt.currentTime=0;vt.play().catch(()=>{});});
vt.addEventListener('ended',()=>{vt.style.display='none'});
FACES.forEach((f,i)=>{const c=document.createElement('button');c.className='chip';c.textContent=f.id.slice(0,3)+' '+f.name;c.onclick=()=>{show(i);$('demo').scrollIntoView({behavior:'smooth'})};$('chips').appendChild(c);
 const k=document.createElement('div');k.className='card';k.innerHTML='<img loading="lazy" src="images/'+f.id+'.jpg" alt="'+f.name+'"><div><b>'+f.name+'</b><span>'+f.badge+'</span></div>';k.onclick=()=>{show(i);$('demo').scrollIntoView({behavior:'smooth'})};$('grid').appendChild(k)});
document.addEventListener('keydown',e=>{if(e.key==='ArrowRight')show((cur+1)%FACES.length);if(e.key==='ArrowLeft')show((cur+FACES.length-1)%FACES.length)});
show(0);
</script></body></html>"""
page = page.replace("__DATA__", data).replace("__REPO__", REPO)
open(os.path.join(SITE, "index.html"), "w", encoding="utf-8").write(page); open(os.path.join(SITE, ".nojekyll"), "w").write("")
print("index.html", len(page) // 1024, "KB")
