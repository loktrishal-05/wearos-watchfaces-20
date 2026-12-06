"""Compose the cinematic watch studies with editable image and vector layers."""
import argparse
import base64
from html import escape
import io
import json
from math import cos, sin, radians
from pathlib import Path
import re
import runpy
from types import SimpleNamespace
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

import optics

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[2]
BASE = runpy.run_path(str(ROOT.parent / "Analogue_Collection" / "build_collection.py"))
OUT = ROOT / "exports"
S = optics.SIZE
C = S // 2
SVG_OPEN = BASE["SVG_OPEN"]
SHELL = '<rect id="Black-surround" width="466" height="466" fill="#000000"/>'

# Each path is normalised around its pivot. Profiles can be paired in different proportions.
PROFILES = {
    "wedge": "M0,-100 L10,-74 L6,6 L0,13 L-6,6 L-10,-74 Z",
    "sword": "M0,-100 L6,-80 L10,-48 L4,8 L0,13 L-4,8 L-10,-48 L-6,-80 Z",
    "wing": "M-3,-100 Q11,-83 10,-57 L5,6 L0,14 Q-8,8 -7,1 L-10,-76 Z",
    "diver": "M0,-100 L9,-84 L6,-72 L6,-55 L3,5 L0,13 L-3,5 L-6,-55 L-6,-72 L-9,-84 Z",
    "petal": "M0,-100 Q13,-78 10,-58 Q8,-22 4,7 L0,12 L-4,7 Q-8,-22 -10,-58 Q-13,-78 0,-100 Z",
    "quill": "M0,-100 Q6,-67 7,-34 L4,7 L0,12 L-4,7 L-9,-42 Q-8,-67 0,-100 Z",
    "block": "M-8,-100 L7,-100 L10,-95 L10,-28 L5,10 L-5,10 L-10,-28 L-10,-94 Z",
    "chisel": "M-9,-100 L6,-95 L10,-85 L7,-19 L4,7 L0,12 L-4,7 L-9,-30 Z",
    "signal": "M0,-100 L10,-84 L10,-68 L7,-62 L7,-31 L4,7 L0,13 L-4,7 L-7,-31 L-7,-62 L-10,-68 L-10,-84 Z",
    "rail": "M-5,-100 L5,-100 L7,-91 L7,-9 L4,8 L-4,8 L-7,-9 L-7,-91 Z",
    "lance": "M0,-100 L9,-63 L6,-35 L3,6 L0,13 L-3,6 L-6,-35 L-9,-63 Z",
    "wire": "M0,-100 L5,-90 L5,-65 L4,9 L0,13 L-4,9 L-5,-65 L-5,-90 Z",
    "blade": "M0,-100 L8,-80 L9,-25 L4,8 L-5,9 L-8,-24 L-9,-80 Z",
    "poker": "M0,-100 L9,-89 L6,-85 L4,8 L0,12 L-4,8 L-6,-85 L-9,-89 Z",
    "leaf": "M0,-100 Q13,-75 11,-49 Q7,-23 4,6 L0,12 L-4,6 Q-7,-23 -11,-49 Q-13,-75 0,-100 Z",
    "beacon": "M0,-100 L9,-81 L6,-74 L8,-49 L4,8 L0,13 L-4,8 L-8,-49 L-6,-74 L-9,-81 Z",
    "spear": "M0,-100 L9,-83 L5,-62 L4,9 L0,13 L-4,9 L-5,-62 L-9,-83 Z",
    "keel": "M-7,-100 L6,-100 L11,-80 L10,-50 L3,9 L0,14 L-3,9 L-8,-42 L-10,-80 Z",
    "needle": "M0,-100 L4,-79 L6,-40 L4,7 L0,11 L-4,7 L-6,-40 L-4,-79 Z",
    "twig": "M0,-100 L7,-82 L9,-48 L5,-23 L4,8 L-4,9 L-7,-40 L-10,-56 L-8,-78 Z",
    "shard": "M-3,-100 L9,-82 L8,-34 L3,8 L-5,11 L-10,-32 L-9,-78 Z",
    "crystal": "M0,-100 L8,-84 L6,-54 L3,9 L-4,11 L-6,-53 L-9,-84 Z",
    "open": "M0,-100 L9,-82 L8,-21 L4,8 L-4,8 L-8,-21 L-9,-82 Z",
    "foil": "M-1,-100 L7,-79 L5,4 L0,13 L-5,4 L-7,-56 L-8,-81 Z",
}
SUB = {
    "03": (162, 118, 29), "05": (233, 122, 30), "11": (284, 274, 29),
    "12": (318, 286, 31), "13": (306, 142, 28), "20": (302, 132, 29),
}
WIDTH = {"hour": 1.07, "minute": .74}
TRACKS = {
    "water": ("#99B7C6", 176, 188, 2.2), "mineral": ("#C5B6A6", 174, 187, 2.6),
    "snow": ("#ABC3D7", 173, 188, 2.2), "frost": ("#AFC8DA", 176, 189, 2.5),
    "storm": ("#BFCCD3", 174, 188, 2.65), "warm": ("#CEC2AB", 173, 189, 2.4),
    "leaf": ("#A6B8A2", 173, 188, 1.85), "astral": ("#ADB7CB", 176, 190, 2.1),
}


def rgb(pixel):
    return "#" + "".join(f"{i:02x}" for i in pixel[:3])


def tint(color, other, fraction):
    return BASE["tint"](color, other, fraction)


def polar(radius, angle, x=C, y=C):
    heading = radians(angle)
    return x + radius * sin(heading), y - radius * cos(heading)


def xy(point):
    return ",".join(f"{value:.2f}" for value in point)


def arc(radius, angle, span, x=C, y=C):
    return f"M{xy(polar(radius, angle, x, y))} A{radius},{radius} 0 {int(span > 180)} 1 {xy(polar(radius, angle+span, x, y))}"


def radial(start, stop, angle, color, width, opacity=1, x=C, y=C):
    return (f'<path d="M{xy(polar(start, angle, x, y))} L{xy(polar(stop, angle, x, y))}" '
            f'fill="none" stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}" stroke-linecap="round"/>')


def angles(dial):
    h, m, s = dial.time
    return (h % 12 + m / 60 + s / 3600) * 30, (m + s / 60) * 6, s * 6


def check_layout(dial):
    hour, minute, _ = angles(dial)
    if abs((hour - minute + 180) % 360 - 180) < 28:
        raise ValueError(f"{dial.name}: preview time puts both hands too close together")
    if dial.seconds != "sub":
        return
    x, y, radius = SUB[dial.id]
    for angle, length in ((hour, 125), (minute, 176)):
        target = radians(angle)
        direction = np.array((sin(target), -cos(target)))
        delta = np.array((x - C, y - C))
        distance = np.linalg.norm(delta - direction * np.clip(delta @ direction, 0, length))
        if distance < radius + 4:
            raise ValueError(f"{dial.name}: small seconds would cover a main hand")


def zone_points(dial):
    a, b, _ = angles(dial)
    return [tuple(round(v) for v in polar(radius, angle))
            for angle, radii in ((a, (47, 76, 99)), (b, (62, 99, 132)))
            for radius in radii]


def layer(name, pixels):
    stream = io.BytesIO()
    if pixels.getbbox() is None:
        return ""
    # Weather layers are mostly transparent. Preserve their alphas and compress the unused margin.
    x, y, right, bottom = pixels.getbbox()
    cropped = pixels.crop((x, y, right, bottom))
    cropped.save(stream, format="PNG", optimize=True)
    raw = base64.b64encode(stream.getvalue()).decode("ascii")
    return (f'<image id="{name}" x="{x}" y="{y}" width="{cropped.width}" height="{cropped.height}" '
            f'xlink:href="data:image/png;base64,{raw}"/>')


def hand(dial, role, profile, angle, ambient):
    hour = role == "hour"
    length = (113 + int(dial.id) % 13) if hour else (164 + int(dial.id) % 13)
    width = WIDTH[role] + (.12 if profile in {"block", "signal", "wing"} else 0)
    hue = dial.accent if hour else dial.cool
    silver = tint(hue, "#FFFFFF", .51)
    shadow = tint(hue, "#2A3944", .70)
    path = PROFILES[profile]
    position = f"translate({C} {C}) rotate({angle:.4f}) scale({width:.3f} {length / 100:.3f})"
    if ambient:
        body = f'<path d="{path}" fill="#0D161C" stroke="{silver}" stroke-width="1.9" stroke-linejoin="round"/>'
    else:
        grad = f"metal-{role}"
        body = (f'<defs><linearGradient id="{grad}" x2="100%" y2="0%">'
                f'<stop stop-color="{shadow}"/><stop offset=".18" stop-color="{hue}"/>'
                f'<stop offset=".47" stop-color="{silver}"/><stop offset=".53" stop-color="{shadow}"/>'
                f'<stop offset=".78" stop-color="{hue}"/><stop offset="1" stop-color="{silver}"/></linearGradient></defs>'
                f'<path d="{path}" transform="translate(1.8 2.6)" fill="#000000" opacity=".78"/>'
                f'<path d="{path}" fill="url(#{grad})" stroke="#13202C" stroke-width="1.15" stroke-linejoin="round"/>'
                f'<path d="M0,-86 L2.45,-72 L1.85,-13 L-1.85,-13 L-2.45,-72 Z" fill="{silver}"/>')
        if profile in {"open", "rail", "wing", "leaf", "twig"}:
            body += f'<path d="M0,-75 V-25" fill="none" stroke="{shadow}" stroke-opacity=".56" stroke-width=".66"/>'
    return f'<g id="{role}-hand-{profile}" transform="{position}">{body}</g>'


def markers(dial, ambient):
    tone, inner, outer, wide = TRACKS[dial.material]
    parts = []
    if not ambient:
        parts.append(f'<circle cx="233" cy="233" r="{outer}" fill="none" stroke="{tone}" stroke-opacity=".26" stroke-width=".9"/>')
    for index in range(60):
        cardinal = index % 15 == 0
        hour = index % 5 == 0
        if ambient and not hour:
            continue
        a = index * 6
        ink = dial.accent if cardinal else dial.cool if hour else tone
        opacity = 1 if cardinal else .69 if hour else .38
        step = 13 if cardinal else 7 if hour else 3
        if dial.detail in {"dew", "wake", "porthole", "seed", "vein", "bead"} and hour and not cardinal:
            x, y = polar(inner + 4, a)
            parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.75" fill="{ink}" fill-opacity="{opacity}"/>')
        elif cardinal and dial.detail in {"signal", "fork", "porthole"}:
            parts.extend(radial(inner, inner+step, a+offset, ink, 1.65) for offset in (-.82, .82))
        else:
            start = inner if hour else inner + (7 if dial.detail in {"facet","rock","pillar"} else 10)
            parts.append(radial(start, start+step, a, ink, wide+1.2 if cardinal else 1.55 if hour else .8, opacity))
    return '<g id="Applied-hour-indexes-and-minute-scale">' + "".join(parts) + '</g>'


def indicator(detail, color):
    paths = {
        "foam": "M-5,0 Q-1,-7 5,-2 Q1,-1 1,4 Q-2,1 -5,0 Z",
        "bead": "M0,-5 A5,5 0 1 1 -.01,-5 Z M0,-2 A2,2 0 1 0 .01,-2 Z",
        "wake": "M0,-6 L4.2,4 L0,1 L-4.2,4 Z",
        "facet": "M0,-6 L4,-3 L4,2 L0,5 L-4,2 L-4,-3 Z",
        "comet": "M0,-5 Q5,-3 3,1 Q1,4 -2,6 Q0,2 -3,0 Q-5,-3 0,-5 Z",
        "fork": "M0,-6 L1,-1 L4,-3 L2,4 L-3,5 L-1,1 L-4,1 Z",
        "ember": "M0,-6 L4,-2 L2,5 L-3,4 L-4,-1 Z",
        "leaf": "M0,-6 Q8,-3 1,6 Q-4,4 -3,-1 Z",
        "rock": "M-4,-5 L1,-5 L1,-3 L4,-3 L4,4 L-2,5 L-5,1 Z",
        "beacon": "M-2,-5 L2,-5 L4,3 L-4,3 Z M-1,-2 H1 V1 H-1 Z",
        "porthole": "M-4,-4 H4 V4 H-4 Z M-2,-2 H2 V2 H-2 Z",
        "dew": "M0,-6 Q2,-1 4,1 Q5,5 0,5 Q-5,5 -4,1 Q-2,-1 0,-6 Z",
        "pillar": "M-2,-6 L2,-6 L3,-3 V4 L1,6 H-2 L-3,3 V-3 Z",
        "seed": "M0,-6 Q3,-5 4,0 Q2,5 0,6 Q-4,1 -3,-3 Z",
        "shard": "M-1,-6 L4,-2 L2,5 L0,3 L-4,5 L-3,-3 Z",
        "satellite": "M-1.5,-5 H1.5 V-1 H6 V2 H1.5 V5 H-1.5 V2 H-6 V-1 H-1.5 Z",
        "vein": "M0,-6 Q5,-4 4,1 L0,5 L-4,1 Q-5,-4 0,-6 Z M-.7,-3 H.7 V3 H-.7 Z",
        "signal": "M0,-5 L4.5,3 L-4.5,3 Z",
    }
    return (f'<path d="{paths[detail]}" fill="{color}" fill-rule="evenodd" '
            'stroke="#101820" stroke-width=".65" stroke-linejoin="round"/>')


def seconds(dial, angle):
    accent = "#FF7667" if dial.detail in {"signal", "fork"} else tint(dial.accent, "#FFFFFF", .24)
    pin = indicator(dial.detail, accent)
    if dial.seconds == "orbit":
        radius = 159 + int(dial.id) % 8
        x, y = polar(radius, angle)
        return (f'<g id="Travelling-seconds-{dial.detail}">'
                f'<path d="{arc(radius, angle-42, 42)}" fill="none" stroke="{accent}" opacity=".66" stroke-width="1.25"/>'
                f'<g transform="translate({x:.2f} {y:.2f}) rotate({angle})">{pin}</g></g>')
    if dial.seconds == "sub":
        x, y, radius = SUB[dial.id]
        ticks = "".join(radial(radius-7 if n%3==0 else radius-4, radius-1,
                               n*30, dial.cool, 1, .72, x, y) for n in range(12))
        tip_x, tip_y = polar(radius-9, angle, x, y)
        return (f'<g id="Small-seconds-{dial.detail}">'
                f'<circle cx="{x}" cy="{y}" r="{radius}" fill="#061019" fill-opacity=".66" stroke="{accent}" stroke-opacity=".75" stroke-width="1.15"/>'
                f'{ticks}{radial(-4,radius-8,angle,accent,1.5,x=x,y=y)}'
                f'<g transform="translate({tip_x:.2f} {tip_y:.2f}) scale(.68) rotate({angle})">{pin}</g>'
                f'<circle cx="{x}" cy="{y}" r="2.1" fill="{accent}"/></g>')
    tip = -161 if dial.detail == "signal" else -155
    if dial.detail == "fork":
        shape = f'<path d="M0,24 V-112 L3,-105 L0,{tip} L-2,-97 L0,-100 Z" fill="{accent}"/>'
    else:
        shape = f'<path d="M0,26 V{tip}" stroke="{accent}" stroke-width="1.8" stroke-linecap="round"/>'
    if dial.detail == "signal":
        crown = f'<circle cy="{tip+7}" r="5.1" fill="#372125" stroke="{accent}" stroke-width="1.5"/><circle cy="{tip+7}" r="2.5" fill="{accent}"/>'
        tail = f'<rect x="-2.7" y="12" width="5.4" height="14" rx="1.2" fill="{accent}" stroke="#16090D"/>'
    else:
        crown = f'<g transform="translate(0 {tip+9}) scale(.84)">{pin}</g>'
        tail = f'<path d="M0,17 L3.5,23 L0,29 L-3.5,23 Z" fill="{accent}"/>'
    return (f'<g id="Central-seconds-{dial.detail}" transform="translate(233 233) rotate({angle})">'
            f'{shape}{crown}{tail}</g>')


def svg(title, inner):
    return f'{SVG_OPEN} viewBox="0 0 466 466" width="466" height="466"><title>{escape(title)}</title>{inner}</svg>'


def build_face(dial, page, mockup):
    check_layout(dial)
    folder = OUT / "faces" / f"{dial.id}-{dial.slug}"
    folder.mkdir(parents=True, exist_ok=True)
    sample = zone_points(dial)
    with Image.open(ROOT / "scenes" / f"{dial.id}-{dial.slug}.png") as art:
        scene = optics.graded_scene(art, sample)
    behind, front = optics.atmosphere(dial, sample)
    metal = optics.rehaut(dial)
    optic = optics.crystal(dial)
    under = optics.compose(scene, behind, metal)
    hour, minute, sec = angles(dial)
    clock = (markers(dial, False) + hand(dial, "hour", dial.hour, hour, False) +
             hand(dial, "minute", dial.minute, minute, False) + seconds(dial, sec) +
             f'<g id="Stepped-jewel-pivot"><circle cx="233" cy="233" r="7.1" fill="#101A24" stroke="{dial.cool}" stroke-width="1.35"/>'
             f'<circle cx="233" cy="233" r="3.2" fill="{dial.accent}"/></g>')
    source = SHELL + layer("Cinematic-scene", scene) + layer("Distant-air-and-particles", behind) + layer("Recessed-metal-wall", metal) + clock + layer("Close-particles", front) + layer("Convex-crystal-reflections", optic)
    ambient = (SHELL + markers(dial, True) + hand(dial, "hour", dial.hour, hour, True) + hand(dial, "minute", dial.minute, minute, True) +
               '<circle cx="233" cy="233" r="5.5" fill="#121B1F" stroke="#C1CFD1" stroke-width="1.4"/>')
    for name, vector in (("Active", source), ("Always_On", ambient)):
        path = folder / f"{name}.svg"
        path.write_text(svg(f"{dial.name}: {name}", vector), encoding="utf-8")
        output = BASE["render"](page, path, folder / f"{name}.png")
        if name == "Active":
            face = output
    pixel_count = BASE["lit"](folder / "Always_On.png")
    contrast = BASE["contrast"]
    ratios = []
    for x, y in sample:
        # The brightest of three adjacent points captures the lit facet rather than a dark bevel.
        nearby = [contrast(rgb(face.getpixel((i,y))),rgb(under.getpixel((i,y)))) for i in range(x-1,x+2)]
        ratios.append(max(nearby))
    stable = [float(np.median(ratios[:3])), float(np.median(ratios[3:]))]
    if pixel_count > 10 or min(stable) < 6.5:
        raise ValueError((dial.name, stable, pixel_count))
    mockup(face.resize((450,450),Image.Resampling.LANCZOS)).save(folder / "On_Watch.jpg",quality=94)
    print(f"{dial.id} {dial.name}: {dial.seconds} seconds, {pixel_count:.2f}% always-on, contrast {min(stable):.1f}:1", flush=True)
    return (dial.id,dial.name,dial.seconds,source,face,{
        "name":dial.name,"time":dial.time,"seconds_position":dial.seconds,"seconds_detail":dial.detail,
        "size": [S,S],"always_on_lit_pct":round(pixel_count,2),
        "median_hour_contrast":round(stable[0],1),"median_minute_contrast":round(stable[1],1),
    })


def accepted(source_id):
    source = ROOT.parent / "Analogue_Collection" / "exports" / "faces" / source_id
    with Image.open(source / "Active.png") as img:
        face = img.convert("RGB")
    inner = BASE["frame_contents"]((source / "Active.svg").read_text(encoding="utf-8"))
    name = {"01-last-light":"Last Light","18-umbra":"Umbra"}[source_id]
    return source_id[:2],name,"Accepted reference",inner,face,{"name":name,"retained":True}


def review(items, width, filename):
    margin, gap, top = 26, 24, 110
    step, row = width + gap, width + 45
    height = top + ((len(items)+4)//5) * row + 20
    board = Image.new("RGB",(2*margin+5*step-gap,height),"#131A21")
    draw = ImageDraw.Draw(board)
    font = BASE["font"]
    draw.text((margin,18),"AFTER THE WEATHER",font=font("georgia.ttf",35),fill="#EEE9DF")
    draw.text((margin,67),"Cinematic edition / 18 redesigned faces and two retained references",
              font=font("segoeui.ttf",14),fill="#B1C3CB")
    for i, (_, name, motion, _, face, _) in enumerate(items):
        x,y = margin+(i%5)*step, top+(i//5)*row
        thumb = BASE["circular_scene"](face).resize((width,width),Image.Resampling.LANCZOS)
        board.paste(thumb,(x,y),thumb)
        draw.text((x,y+width+6),name,font=font("segoeui.ttf",16),fill="#E8ECEA")
        label = motion if motion == "Accepted reference" else motion.title() + " seconds"
        draw.text((x,y+width+25),label,font=font("segoeui.ttf",12),fill="#9FB1BC")
    board.save(OUT/filename,optimize=True)


def gallery(items):
    width, height = 2210, 1194
    for group in range(3):
        selected=items[group*8:(group+1)*8]
        if not selected:
            continue
        body=[f'<rect width="{width}" height="{height}" fill="#131A21"/>',
              f'<text x="48" y="67" font-family="Georgia" font-size="43" fill="#EEE9DF">Cinematic edition / {group+1}</text>',
              '<text x="50" y="102" font-family="Arial" font-size="18" fill="#A2B6C1">AI-ASSISTED ANALOGUE STUDIES</text>']
        for index,(number,name,_,inner,_,_) in enumerate(selected):
            x,y=48+index%4*545,125+index//4*530
            inner=re.sub(r'id="([^"]+)"',rf'id="face{number}-\1"',inner)
            inner=re.sub(r'url\(#([^)]+)\)',rf'url(#face{number}-\1)',inner)
            body.append(f'<g id="{number}-{escape(name)}" transform="translate({x} {y})">{inner}</g>')
            body.append(f'<text x="{x}" y="{y+494}" font-family="Arial" font-size="20" fill="#E8ECEA">{escape(name)}</text>')
        (OUT/f"Figma_Board_{group+1}.svg").write_text(
            f'{SVG_OPEN} width="{width}" height="{height}" viewBox="0 0 {width} {height}">'+''.join(body)+'</svg>',encoding="utf-8")


def package():
    names = ("README.md","RESEARCH_AND_PLAN.md","designs.json","optics.py","build_rework.py")
    paths = [ROOT/name for name in names] + sorted((ROOT/"scenes").glob("*.png"))
    paths += sorted(p for p in OUT.rglob("*") if p.is_file())
    with ZipFile(ROOT/"After_The_Weather_Cinematic_Edition.zip","w",ZIP_DEFLATED) as z:
        for path in paths:
            z.write(path,path.relative_to(ROOT))
    with ZipFile(ROOT/"After_The_Weather_Cinematic_Edition.zip") as z:
        assert z.testzip() is None
        assert sum(name.endswith("/Active.png") for name in z.namelist()) == 18


def main():
    args=argparse.ArgumentParser()
    args.add_argument("--face")
    selected=args.parse_args().face
    data=json.loads((ROOT/"designs.json").read_text(encoding="utf-8-sig"))
    dials=[SimpleNamespace(**row) for row in data if selected is None or row["id"]==selected]
    if not dials or (selected is None and len(dials)!=18):
        raise ValueError("Unexpected collection size")
    mockup=runpy.run_path(str(WORKSPACE/"src/realistic/mockup.py"))["compose"]
    results=[]
    with sync_playwright() as driver:
        executable=next((str(path) for path in BASE["CHROME"] if path.is_file()),None)
        browser=driver.chromium.launch(headless=True,executable_path=executable)
        page=browser.new_page(viewport={"width":S,"height":S},device_scale_factor=1)
        for dial in dials:
            results.append(build_face(dial,page,mockup))
        browser.close()
    if selected is None:
        items=sorted([accepted("01-last-light"),accepted("18-umbra"),*results],key=lambda item:item[0])
        review(items,234,"Cinematic_Edition.png")
        review(items,140,"Cinematic_Edition_140px.png")
        gallery(items)
        (OUT/"verification.json").write_text(json.dumps([item[-1] for item in items],indent=2)+"\n",encoding="utf-8")
        package()


if __name__ == "__main__":
    main()
