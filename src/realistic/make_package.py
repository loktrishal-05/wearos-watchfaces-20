"""Build the send-ready packages: 10 faces in Figma format (layered SVG with a watch mockup) + 10 in Adobe format (layered PSD with watch-mockup layers),
each with a mockup PNG, a flat design PNG, a live preview video, an overview sheet, a how-to-open note, and a zip. Output: build/design-handoff at the repository root."""
import os, sys, io, json, base64, shutil, zipfile
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import mockup as M
from psd_tools import PSDImage
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import BlendMode

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..")); WF = ROOT
EXP = os.path.join(WF, "build/export"); VID = os.path.join(ROOT, "dist", "videos"); OUT = os.path.join(ROOT, "build", "design-handoff")
FIGMA = ["A01_MeFilter", "A02_SynthwaveDrive", "A03_PixelQuest", "R01_RainWindow", "R02_MonsoonHills", "R03_SnowfallNight", "R04_FrostedPane", "R05_DeepBlue", "R06_Cosmos", "R07_EmberNight"]
ADOBE = ["R08_Fireflies", "R09_AuroraPeak", "R10_ThunderSky", "R11_GoldenShore", "R12_KoiPond", "N01_AuroraSmoke", "N02_Mochi", "N03_NovaHUD", "N04_Orbit", "N06_GalaxyWarp"]
NICE = {"A01_MeFilter": "Me-Filter (3D avatar)", "A02_SynthwaveDrive": "Synthwave Drive", "A03_PixelQuest": "Pixel Quest (playable game)", "R01_RainWindow": "Rain Window", "R02_MonsoonHills": "Monsoon Hills",
        "R03_SnowfallNight": "Snowfall Night (word clock)", "R04_FrostedPane": "Frosted Pane (roman dial)", "R05_DeepBlue": "Deep Blue (manta)", "R06_Cosmos": "Cosmos (constellation)", "R07_EmberNight": "Ember Night (dot matrix)",
        "R08_Fireflies": "Fireflies", "R09_AuroraPeak": "Aurora Peak", "R10_ThunderSky": "Thunder Sky (live lightning)", "R11_GoldenShore": "Golden Shore", "R12_KoiPond": "Koi Pond (swimming koi)",
        "N01_AuroraSmoke": "Aurora Smoke", "N02_Mochi": "Mochi (cat)", "N03_NovaHUD": "Nova HUD", "N04_Orbit": "Orbit", "N06_GalaxyWarp": "Galaxy Warp"}
SC = 2 * M.R_SCREEN / 450.


def layers_of(fid):
    d = os.path.join(EXP, fid); meta = json.load(open(os.path.join(d, "layers.json"), encoding="utf-8")); out = []
    for e in meta["layers"]: out.append((e["name"], Image.open(os.path.join(d, e["file"])).convert("RGBA"), e["x"], e["y"]))
    if fid.startswith("N"):      # sprite-only exports: use a real emulator capture (time/date included) as the full face
        import subprocess; tmp = os.path.join(OUT, "_n_frame.png"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "1.6", "-i", os.path.join(VID, fid + ".mp4"), "-frames:v", "1", tmp], check=True)
        shot = Image.open(tmp).convert("RGB"); w_, h_ = shot.size; shot = shot.resize((450, 450), Image.LANCZOS).convert("RGBA"); m_ = Image.new("L", (450, 450), 0); ImageDraw.Draw(m_).ellipse([0, 0, 449, 449], fill=255); shot.putalpha(m_)
        return out, shot
    return out, Image.open(os.path.join(d, "preview.png")).convert("RGBA")


def circle_mask(size, r): m = Image.new("L", (size, size), 0); ImageDraw.Draw(m).ellipse([size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r], fill=255); return m.resize((size, size), Image.LANCZOS)


def b64(im, fmt="PNG", **kw): b = io.BytesIO(); im.save(b, fmt, **kw); return base64.b64encode(b.getvalue()).decode()


def mock_svg_group(fid, lay, ox=0, oy=0, uid=""):
    p = M.parts(); cid = f"clip_{fid}{uid}"; g = f'<g id="{fid} - watch mockup" transform="translate({ox},{oy})">'
    g += f'<g id="Studio background"><image x="0" y="0" width="{M.W}" height="{M.H}" href="data:image/jpeg;base64,{b64(p["bg"].convert("RGB"), "JPEG", quality=88)}"/></g>'
    g += f'<g id="Strap"><image x="0" y="0" width="{M.W}" height="{M.H}" href="data:image/png;base64,{b64(p["strap"])}"/></g>'
    g += f'<clipPath id="{cid}"><circle cx="{M.CX}" cy="{M.CY}" r="{M.R_SCREEN}"/></clipPath><circle cx="{M.CX}" cy="{M.CY}" r="{M.R_SCREEN}" fill="#000"/><g id="Watch face (layers)" clip-path="url(#{cid})">'
    for i, (name, im, x, y) in enumerate(lay):
        g += f'<g id="{i:02d} {name.replace("&", "and")}"><image x="{M.CX - M.R_SCREEN + x * SC:.2f}" y="{M.CY - M.R_SCREEN + y * SC:.2f}" width="{im.width * SC:.2f}" height="{im.height * SC:.2f}" href="data:image/png;base64,{b64(im)}"/></g>'
    g += '</g>'
    g += f'<g id="Watch case, bezel and crown"><image x="0" y="0" width="{M.W}" height="{M.H}" href="data:image/png;base64,{b64(p["case"])}"/></g>'
    g += f'<g id="Glass reflection"><image x="0" y="0" width="{M.W}" height="{M.H}" href="data:image/png;base64,{b64(p["glass"])}"/></g></g>'
    return g


def flat_svg(fid, lay):
    g = f'<svg xmlns="http://www.w3.org/2000/svg" width="450" height="450" viewBox="0 0 450 450"><title>{fid}</title><defs><clipPath id="r"><circle cx="225" cy="225" r="225"/></clipPath></defs><g clip-path="url(#r)">'
    for i, (name, im, x, y) in enumerate(lay): g += f'<g id="{i:02d} {name.replace("&", "and")}"><image x="{x}" y="{y}" width="{im.width}" height="{im.height}" href="data:image/png;base64,{b64(im)}"/></g>'
    return g + "</g></svg>"


def psd_with_mockup(fid, lay, flat, path, capture=False):
    p = M.parts(); psd = PSDImage.new("RGBA", (M.W, M.H), depth=8)
    def add(name, im, left=0, top=0, visible=True):
        l = PixelLayer.frompil(im.convert("RGBA"), psd, name=name, left=left, top=top); l.blend_mode = BlendMode.NORMAL; l.opacity = 255; l.visible = visible; return l
    add("Studio background", p["bg"]); add("Strap", p["strap"])
    D = 2 * M.R_SCREEN; mask = circle_mask(D, M.R_SCREEN)
    black = Image.new("RGBA", (D, D), (0, 0, 0, 255)); black.putalpha(mask); add("Screen (black)", black, M.CX - M.R_SCREEN, M.CY - M.R_SCREEN)
    for (name, im, x, y) in lay:
        can = Image.new("RGBA", (D, D), (0, 0, 0, 0)); s = im.resize((int(im.width * SC), int(im.height * SC)), Image.LANCZOS); can.alpha_composite(s, (int(x * SC), int(y * SC))) if x >= 0 and y >= 0 else can.paste(s, (int(x * SC), int(y * SC)))
        a = np.asarray(can.split()[3], "float32") * np.asarray(mask, "float32") / 255; can.putalpha(Image.fromarray(a.astype("uint8"))); add(name, can, M.CX - M.R_SCREEN, M.CY - M.R_SCREEN, visible=not capture)
    extra = 0
    if capture:
        can = Image.new("RGBA", (D, D), (0, 0, 0, 0)); can.alpha_composite(flat.resize((D, D), Image.LANCZOS)); a = np.asarray(can.split()[3], "float32") * np.asarray(mask, "float32") / 255; can.putalpha(Image.fromarray(a.astype("uint8"))); add("FULL FACE (emulator capture with live time/date) - hide to see the sprite layers", can, M.CX - M.R_SCREEN, M.CY - M.R_SCREEN); extra = 1
    add("Watch case, bezel and crown", p["case"]); add("Glass reflection", p["glass"])
    psd.save(path); r = PSDImage.open(path); assert len(r) == len(lay) + 5 + extra and r.size == (M.W, M.H); return len(r)


def label(im, text, w=420):
    can = Image.new("RGB", (w, w + 44), (16, 17, 24)); can.paste(im.resize((w, w), Image.LANCZOS), (0, 0)); d = ImageDraw.Draw(can)
    try: f = ImageFont.truetype(os.path.join(os.environ.get("WINDIR", ""), "Fonts", "segoeuib.ttf"), 20)
    except Exception: f = ImageFont.load_default()
    d.text((w / 2, w + 22), text, font=f, fill=(235, 238, 248), anchor="mm"); return can


def build(kind, ids, fmt):
    base = os.path.join(OUT, kind.lower()); shutil.rmtree(base, ignore_errors=True); os.makedirs(base); thumbs = []; board = ""; k = 0
    for n, fid in enumerate(ids, 1):
        lay, flat = layers_of(fid); sprite_note = fid.startswith("N"); face_dir = os.path.join(base, f"{n:02d}_{fid}"); os.makedirs(face_dir)
        mock = M.compose(flat); mock.save(os.path.join(face_dir, f"{fid}_mockup.png")); flat.convert("RGB").save(os.path.join(face_dir, f"{fid}_flat_450.png")); thumbs.append(label(mock, f"{n:02d}  {NICE[fid]}"))
        if os.path.exists(os.path.join(VID, fid + ".mp4")): shutil.copy(os.path.join(VID, fid + ".mp4"), os.path.join(face_dir, f"{fid}_live_preview.mp4"))
        if fmt == "figma":
            open(os.path.join(face_dir, f"{fid}_WITH_MOCKUP.svg"), "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{M.W}" height="{M.H}" viewBox="0 0 {M.W} {M.H}"><title>{fid}</title>{mock_svg_group(fid, lay)}</svg>')
            open(os.path.join(face_dir, f"{fid}_DESIGN_ONLY.svg"), "w", encoding="utf-8").write(flat_svg(fid, lay))
            board += mock_svg_group(fid, lay, (k % 5) * (M.W + 60), (k // 5) * (M.H + 60), uid=str(k)); k += 1
        else:
            nl = psd_with_mockup(fid, lay, flat, os.path.join(face_dir, f"{fid}_WITH_MOCKUP.psd"), capture=sprite_note); print(fid, nl, "psd layers")
        print(kind, n, fid)
    if fmt == "figma": open(os.path.join(base, "ALL_10_BOARD.svg"), "w", encoding="utf-8").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{5 * (M.W + 60)}" height="{2 * (M.H + 60)}" viewBox="0 0 {5 * (M.W + 60)} {2 * (M.H + 60)}"><rect width="100%" height="100%" fill="#101018"/>{board}</svg>')
    sheet = Image.new("RGB", (5 * 420, 2 * 464), (16, 17, 24))
    for i, t in enumerate(thumbs): sheet.paste(t, ((i % 5) * 420, (i // 5) * 464))
    sheet.save(os.path.join(base, "ALL_10_OVERVIEW.png"))
    how = ("HOW TO OPEN IN FIGMA\n1. In Figma press Ctrl+O / File > Import... or just drag a *_WITH_MOCKUP.svg file (or ALL_10_BOARD.svg for all ten at once) onto the canvas.\n"
           "2. Every layer arrives as its own named group: Studio background, Strap, 'Watch face (layers)' (all design layers inside, named 00..NN), Watch case, Glass reflection.\n3. *_DESIGN_ONLY.svg = the same face without the watch (450x450, circle-clipped).\n"
           "4. *_mockup.png = ready picture for chats/slides, *_flat_450.png = the bare face, *_live_preview.mp4 = recording of the real watch face running with taps.\n") if fmt == "figma" else \
          ("HOW TO OPEN IN PHOTOSHOP / ADOBE\n1. Double-click a *_WITH_MOCKUP.psd (1200x1200, RGB 8-bit). Layers (bottom to top): Studio background, Strap, Screen (black), the design layers, Watch case/bezel/crown, Glass reflection. The five N faces (Aurora Smoke, Mochi, Nova HUD, Orbit, Galaxy Warp) draw their time/date as live system text, so their PSD holds the sprite layers (hidden) plus one visible 'FULL FACE' capture layer from the emulator.\n"
           "2. Edit or hide the design layers to change the face; hide the case/strap layers for a bare face. Layers are pixel layers (text is already rasterised; the real faces use live system text).\n"
           "3. *_mockup.png = ready picture for chats/slides, *_flat_450.png = the bare face, *_live_preview.mp4 = recording of the real watch face running with taps.\n")
    open(os.path.join(base, "HOW_TO_OPEN.txt"), "w", encoding="utf-8").write(how)
    return base


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fb = build("FIGMA", FIGMA, "figma"); ab = build("ADOBE", ADOBE, "adobe")
    open(os.path.join(OUT, "README.txt"), "w", encoding="utf-8").write(
        "20 SMARTWATCH FACES - personal project (Wear OS), 10 in Figma format + 10 in Adobe format, each shown on a watch mockup.\n\n"
        "figma  : layered SVG (open/drag into Figma) + mockup PNG + flat PNG + live video per face + ALL_10_BOARD.svg + ALL_10_OVERVIEW.png\n"
        "adobe  : layered PSD (open in Photoshop) + mockup PNG + flat PNG + live video per face + ALL_10_OVERVIEW.png\n\n"
        "Notes\n- These are AI-assisted personal watch-face designs (Claude + Codex wrote the code). They are NOT hand-made contest entries and must not be submitted to the Titan Watch Face Design Challenge.\n"
        "- Photo credits: R02/R10 Poly Haven panoramas (CC0); R05 manta photo by Arturo de Frias Marques (CC BY-SA 4.0, Wikimedia Commons); R01 background is an AI-made image; N06 uses the owner's galaxy image; A01 avatar = free Mixamo 'Michelle' glTF from the three.js examples.\n"
        "- The faces run on Wear OS 4/5 watches (APKs are in the separate dist folder). Mockup watch drawn by code.\n")
    for kind, base in (("FIGMA", fb), ("ADOBE", ab)):
        z = os.path.join(OUT, f"Titan_Watchfaces_{kind}_10.zip")
        with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
            for dp, dn, fn in os.walk(base):
                for f in fn: zf.write(os.path.join(dp, f), os.path.relpath(os.path.join(dp, f), OUT))
            zf.write(os.path.join(OUT, "README.txt"), "README.txt")
        print(z, round(os.path.getsize(z) / 1e6, 1), "MB")
    z = os.path.join(OUT, "ALL_20_SEND_THIS.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for dp, dn, fn in os.walk(OUT):
            for f in fn:
                if f.endswith(".zip"): continue
                zf.write(os.path.join(dp, f), os.path.relpath(os.path.join(dp, f), OUT))
    print(z, round(os.path.getsize(z) / 1e6, 1), "MB")
