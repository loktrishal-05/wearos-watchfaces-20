"""Render the layered analogue design studies from the preserved ImageGen scenes."""
import base64
from dataclasses import dataclass
from html import escape
import io
import json
from math import cos, radians, sin
from pathlib import Path
import re
import runpy
import shutil
import sys
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT.parents[2]
LAST_LIGHT = ROOT.parent / "Lamplight_Analog_Study" / "Last_Light"
AMBIENT_BASELINE = LAST_LIGHT.parent / "Lamplight_Always_On_466.png"
OUT = ROOT / "exports"
SIZE = 466
CENTER = SIZE // 2
HOUR_ANGLE, MINUTE_ANGLE = 304, 48
CHROME = (
    Path("C:/Program Files/Google/Chrome/Application/chrome.exe"),
    Path("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"),
)
SVG_OPEN = '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"'

sys.path.insert(0, str(ROOT.parent))
from wfdc_check import contrast, lit


@dataclass(frozen=True)
class Dial:
    id: str
    slug: str
    name: str
    group: str
    scene: str
    hour: str
    minute: str
    hand: str
    track: str
    detail: str
    prompt: str


# Width and length are in dial pixels. Each profile changes the shoulder and tail geometry.
HANDS = {
    "dauphine": (10, 7, 117, 173, 15, .66, 15),
    "blade": (8, 6, 121, 172, 20, .66, 13),
    "leaf": (12, 7, 113, 168, 31, .42, 12),
    "baton": (9, 6, 118, 171, 5, 1.00, 11),
    "pencil": (8, 6, 123, 170, 16, .90, 13),
    "needle": (7, 5, 119, 175, 32, .68, 10),
    "spear": (9, 6, 120, 178, 23, .58, 13),
    "chisel": (11, 7, 115, 171, 8, .76, 14),
    "skeleton": (10, 7, 120, 174, 16, .65, 12),
}


def hex_rgb(color):
    return tuple(bytes.fromhex(color.lstrip("#")))


def tint(color, target, amount):
    a, b = hex_rgb(color), hex_rgb(target)
    return "#" + "".join(f"{round(p + (q - p) * amount):02x}" for p, q in zip(a, b))


def place(radius, angle, x_offset=0):
    t = radians(angle)
    return (CENTER + radius * sin(t) + x_offset * cos(t),
            CENTER - radius * cos(t) + x_offset * sin(t))


def mark_point(radius, degree, x_offset=0):
    return ",".join(f"{p:.2f}" for p in place(radius, degree, x_offset))


def line(start, end, degree, width, color, opacity=1, offset=0):
    return (f'<path d="M{mark_point(start, degree, offset)} L{mark_point(end, degree, offset)}" '
            f'fill="none" stroke="{color}" stroke-width="{width}" stroke-opacity="{opacity}" '
            'stroke-linecap="round"/>')


def hour_mark(dial, index, ambient):
    degrees = index * 6
    cardinal = index % 15 == 0
    color = "#CBD4D5" if ambient and cardinal else "#617077" if ambient else (
        tint(dial.hour, "#FFFFFF", .32) if cardinal else tint(dial.minute, "#FFFFFF", .12))
    depth = 12 if cardinal else 7
    width = 3.35 if cardinal else 1.8
    end = 181
    start = end - depth
    if dial.track in {"pin", "gem"}:
        mid = end - (6 if cardinal else 3.5)
        extent = 6 if cardinal else 3.4
        if dial.track == "pin" and not cardinal:
            x, y = place(mid, degrees)
            return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="1.65" fill="{color}"/>'
        points = [mark_point(mid + extent, degrees), mark_point(mid, degrees, width / 1.6),
                  mark_point(mid - extent, degrees), mark_point(mid, degrees, -width / 1.6)]
        return f'<polygon points="{" ".join(points)}" fill="{color}"/>'
    if dial.track == "paired" and cardinal:
        return "".join(line(start, end, degrees, 1.65, color, offset=offset) for offset in (-2.4, 2.4))
    if dial.track in {"chamfer", "ridge"} and cardinal:
        points = [mark_point(start, degrees, -1.2), mark_point(start + 2, degrees, 2.8),
                  mark_point(end - 2, degrees, 2.8), mark_point(end, degrees, 1.2),
                  mark_point(end, degrees, -2.8), mark_point(start + 2, degrees, -2.8)]
        return f'<polygon points="{" ".join(points)}" fill="{color}"/>'
    if dial.track in {"arc", "dash"}:
        width += .3 if cardinal else 0
        start += 2 if cardinal else 1
    return line(start, end, degrees, width, color)


def chapters(dial, ambient):
    minor_color = tint(dial.minute, "#53616E", .60)
    minor = ""
    if not ambient:
        minor = "".join(line(178 if dial.track != "arc" else 176.4, 181,
                             i * 6, .72, minor_color, .70)
                        for i in range(60) if i % 5)
    hours = "".join(hour_mark(dial, i, ambient) for i in range(0, 60, 5))
    return f'<g id="Minute-track">{minor}</g><g id="Hour-markers">{hours}</g>'


def hand_shape(dial, label, angle, hour, ambient):
    w1, w2, l1, l2, shoulder, foot, tail = HANDS[dial.hand]
    color, width, length = (dial.hour, w1, l1) if hour else (dial.minute, w2, l2)
    edge = 1 if dial.hand in {"baton", "chisel"} else 0
    start = CENTER - length
    left = CENTER - width
    right = CENTER + width
    heel_left = CENTER - width * foot
    heel_right = CENTER + width * foot
    quarter = start + shoulder
    amp = width * .50 if edge else 0
    if dial.hand == "leaf":
        outline = (f"M233,{start} Q{right},{quarter} {right},{CENTER - 60} "
                   f"Q{right},{CENTER - 26} {heel_right},{CENTER + tail - 3} "
                   f"L233,{CENTER + tail} L{heel_left},{CENTER + tail - 3} "
                   f"Q{left},{CENTER - 26} {left},{CENTER - 60} Q{left},{quarter} 233,{start} Z")
        facet = (f"M233,{start} L233,{CENTER + tail} L{heel_left},{CENTER + tail - 3} "
                 f"Q{left},{CENTER - 26} {left},{CENTER - 60} Q{left},{quarter} 233,{start} Z")
    else:
        outline = (f"M{233-amp},{start} L{233+amp},{start} L{right},{quarter} "
                   f"L{heel_right},{CENTER + tail - 5} L233,{CENTER + tail} "
                   f"L{heel_left},{CENTER + tail - 5} L{left},{quarter} Z")
        facet = (f"M{233-amp},{start} L233,{start} L233,{CENTER + tail} "
                 f"L{heel_left},{CENTER + tail - 5} L{left},{quarter} Z")
    inlay_skirt = width * .34
    inlay = (f"M233,{start + max(shoulder, 12)} L{233 + inlay_skirt},{start + shoulder + 12} "
             f"L{233 + inlay_skirt * .68},215 L{233 - inlay_skirt * .68},215 "
             f"L{233 - inlay_skirt},{start + shoulder + 12} Z")
    if ambient:
        elements = (f'<path d="{outline}" fill="#0D1518" stroke="#C6D4D8" stroke-width="2.25" '
                    'stroke-linejoin="round"/>')
    else:
        body_color = tint(color, "#20343E", .30)
        facet_color = tint(color, "#FFFFFF", .26)
        fill = tint(color, "#FFFFFF", .48)
        elements = (f'<path d="{outline}" fill="{body_color}" stroke="#071017" stroke-width="1.9" '
                    f'stroke-linejoin="round"/><path d="{facet}" fill="{facet_color}"/>'
                    f'<path d="{inlay}" fill="{fill}"/>')
        if dial.hand == "skeleton":
            elements += (f'<path d="M233,{start + shoulder + 21} V204" stroke="#2E4047" '
                         'stroke-width="1" stroke-linecap="round"/>')
    return f'<g id="{label}" transform="rotate({angle} 233 233)">{elements}</g>'


def capture_scene(path, coordinates):
    with Image.open(path) as source:
        if source.width < SIZE or source.height < SIZE:
            raise ValueError(f"Scene is too small for the dial: {path}")
        scene = source.convert("RGB").resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    greys = np.asarray(scene.convert("L"), dtype=float)
    values = [greys[y, x] for x, y in coordinates]
    # Local exposure correction is confined to zones where brighter scenery competes with the hands.
    Y, X = np.ogrid[:SIZE, :SIZE]
    grade = np.ones((SIZE, SIZE))
    for (x, y), value in zip(coordinates, values):
        if value > 69:
            strength = min(.62, 1 - 56 / value)
            grade = np.minimum(grade, 1 - strength * np.exp(-((X-x)**2 + (Y-y)**2) / (2 * 27**2)))
    return Image.fromarray((np.asarray(scene) * grade[:, :, None]).round().astype("uint8"))


def inlay_points(dial):
    _, _, hour_length, minute_length, *_ = HANDS[dial.hand]
    for angle, length in ((HOUR_ANGLE, hour_length), (MINUTE_ANGLE, minute_length)):
        for proportion in (.32, .53, .73):
            # On the engraved hands, measure the bright facet beside the deliberately dark slit.
            x, y = place(proportion * length, angle, x_offset=-2.7 if dial.hand == "skeleton" else 0)
            yield round(x), round(y)


def dial_parts(dial, ambient, art=""):
    base = '<rect id="Plain-black" width="466" height="466" fill="#000000"/>'
    rim = ""
    if not ambient:
        rim = (f'<defs><linearGradient id="RimLight" x1="0%" y1="0%" x2="100%" y2="100%">'
               f'<stop stop-color="{dial.minute}" stop-opacity=".56"/>'
               f'<stop offset=".52" stop-color="{dial.minute}" stop-opacity=".18"/>'
               f'<stop offset="1" stop-color="{dial.hour}" stop-opacity=".48"/></linearGradient></defs>'
               '<circle id="Rim" cx="233" cy="233" r="230" stroke="url(#RimLight)" '
               'stroke-width="1.5" fill="none"/>'
               f'<circle id="Chapter-ring" cx="233" cy="233" r="185" stroke="{dial.minute}" '
               'stroke-opacity=".19" stroke-width=".9" fill="none"/>')
    pivot = '<circle cx="233" cy="233" r="5.6" fill="#101A20" stroke="#AABBC0" stroke-width="1.8"/>'
    if not ambient:
        pivot = (f'<circle cx="233" cy="233" r="8" fill="#111B22" stroke="{dial.minute}" '
                 f'stroke-width="1.4"/><circle cx="233" cy="233" r="3.5" fill="{dial.hour}"/>')
    return (base + art + rim + chapters(dial, ambient) +
            hand_shape(dial, "Hour-hand", HOUR_ANGLE, True, ambient) +
            hand_shape(dial, "Minute-hand", MINUTE_ANGLE, False, ambient) +
            f'<g id="Pivot">{pivot}</g>')


def circular_scene(image):
    scale = SIZE * 4
    shape = Image.new("L", (scale, scale))
    ImageDraw.Draw(shape).ellipse((0, 0, scale - 1, scale - 1), fill=255)
    result = image.convert("RGBA")
    result.putalpha(shape.resize((SIZE, SIZE), Image.Resampling.LANCZOS))
    return result


def image_layer(image):
    data = io.BytesIO()
    image.save(data, format="PNG", optimize=True)
    b64 = base64.b64encode(data.getvalue()).decode("ascii")
    return (f'<image id="ImageGen-scene" width="466" height="466" '
            f'xlink:href="data:image/png;base64,{b64}"/>')


def svg_document(parts, title):
    return (f'{SVG_OPEN} width="466" height="466" viewBox="0 0 466 466">'
            f'<title>{escape(title)}</title>{parts}</svg>')


def render(page, source, output):
    page.goto(source.resolve().as_uri(), wait_until="load")
    page.screenshot(path=str(output), animations="disabled")
    with Image.open(output) as img:
        if img.size != (SIZE, SIZE) or img.convert("RGB").getpixel((0, 0)) != (0, 0, 0):
            raise ValueError(f"Invalid round export {output}")
        return img.convert("RGB")


def hex_at(image, xy):
    return "".join(f"{n:02x}" for n in image.getpixel(xy))


def build_dial(page, dial, mockup):
    folder = OUT / "faces" / f"{dial.id}-{dial.slug}"
    folder.mkdir(parents=True, exist_ok=True)
    source = ROOT / "scenes" / f"{dial.id}-{dial.slug}.png"
    points = list(inlay_points(dial))
    scene = capture_scene(source, points)
    active = dial_parts(dial, False, image_layer(circular_scene(scene)))
    ambient = dial_parts(dial, True)
    title = dial.name + " / AI-assisted analogue study"
    active_svg = folder / "Active.svg"
    ambient_svg = folder / "Always_On.svg"
    active_svg.write_text(svg_document(active, title), encoding="utf-8")
    ambient_svg.write_text(svg_document(ambient, title + " / always-on"), encoding="utf-8")
    dial_png = render(page, active_svg, folder / "Active.png")
    render(page, ambient_svg, folder / "Always_On.png")
    lit_pixels = lit(folder / "Always_On.png")
    if lit_pixels > 10:
        raise ValueError(f"{dial.name} always-on lit area exceeds target: {lit_pixels:.2f}%")
    scores = [contrast(hex_at(dial_png, point), hex_at(scene, point)) for point in points]
    if min(np.median(scores[:3]), np.median(scores[3:])) < 7:
        raise ValueError(f"Legibility sample failed for {dial.name}: {scores}")
    mockup(dial_png.resize((450, 450), Image.Resampling.LANCZOS)).save(
        folder / "On_Watch.jpg", quality=92)
    print(f"{dial.id} {dial.name}: {lit_pixels:.2f}% AOD, median hand contrast {np.median(scores):.1f}:1",
          flush=True)
    return (dial.id, dial.name, dial.group, active, dial_png, {
        "face": dial.name,
        "folder": folder.relative_to(OUT).as_posix(),
        "scene": source.relative_to(ROOT).as_posix(),
        "hand": dial.hand,
        "track": dial.track,
        "always_on_lit_percent": round(lit_pixels, 2),
        "time_contrast_min": round(min(scores), 2),
        "time_contrast_median": round(float(np.median(scores)), 2),
    })


def frame_contents(svg):
    return svg[svg.index(">") + 1:svg.rindex("</svg>")]


def baseline():
    svg = (LAST_LIGHT / "Last_Light_Figma_Import.svg").read_text(encoding="utf-8")
    with Image.open(LAST_LIGHT / "Last_Light_Active_466.png") as image:
        face = image.convert("RGB")
    folder = OUT / "faces" / "01-last-light"
    folder.mkdir(parents=True, exist_ok=True)
    for source, filename in (
        (LAST_LIGHT / "Last_Light_Figma_Import.svg", "Active.svg"),
        (LAST_LIGHT / "Last_Light_Active_466.png", "Active.png"),
        (AMBIENT_BASELINE, "Always_On.png"),
        (LAST_LIGHT / "Last_Light_On_Watch.jpg", "On_Watch.jpg"),
    ):
        shutil.copyfile(source, folder / filename)
    return ("01", "Last Light", "Rain glass", frame_contents(svg), face, {
        "face": "Last Light",
        "folder": "faces/01-last-light",
        "scene": "Earlier independently saved Lamplight study",
        "always_on_lit_percent": round(lit(AMBIENT_BASELINE), 2),
    })


def font(name, size):
    location = Path("C:/Windows/Fonts") / name
    return (ImageFont.truetype(location, size) if location.is_file()
            else ImageFont.load_default(size=size))


def contact_sheet(items, thumb, filename, header):
    gap, margin, top = 22, 24, 114
    step = thumb + gap
    row = thumb + 48
    width, height = margin * 2 + 5 * step - gap, top + 4 * row + 18
    board = Image.new("RGB", (width, height), "#12191F")
    draw = ImageDraw.Draw(board)
    draw.text((margin, 19), "AFTER THE WEATHER", font=font("georgia.ttf", 37), fill="#EEE8DB")
    draw.text((margin + 1, 68), header, font=font("segoeui.ttf", 14), fill="#A0B6BF")
    draw.line((margin, 96, width - margin, 96), fill="#34434B")
    for i, (_, name, group, _, face, _) in enumerate(items):
        x, y = margin + (i % 5) * step, top + (i // 5) * row
        scaled = circular_scene(face).resize((thumb, thumb), Image.Resampling.LANCZOS)
        board.paste(scaled, (x, y), scaled)
        draw.text((x, y + thumb + 6), name, font=font("segoeui.ttf", 16), fill="#E8ECEA")
        draw.text((x, y + thumb + 25), group, font=font("segoeui.ttf", 12), fill="#91A5AD")
    board.save(OUT / filename, optimize=True)


def figma_gallery(items):
    width, height = 2686, 2348
    body = [f'<rect width="{width}" height="{height}" fill="#12191F"/>',
            '<text x="52" y="86" fill="#EEE8DB" font-size="60" font-family="Georgia">After the Weather</text>',
            '<text x="55" y="130" fill="#A0B6BF" font-size="20" font-family="Arial">20 STATIC ANALOGUE STUDIES | AI-ASSISTED COLLECTION | 466 PX</text>',
            '<path d="M54 153 H2628" stroke="#34434B" fill="none"/>']
    for i, (number, name, group, parts, _, _) in enumerate(items):
        x = 54 + (i % 5) * 527
        y = 183 + (i // 5) * 538
        parts = re.sub(r'id="([^"]+)"', rf'id="dial{number}-\1"', parts)
        parts = re.sub(r'url\(#([^)]+)\)', rf'url(#dial{number}-\1)', parts)
        body.append(f'<g id="{number}-{escape(name)}" transform="translate({x} {y})">{parts}</g>')
        body.append(f'<text x="{x}" y="{y + 492}" font-family="Arial" font-size="21" '
                    f'fill="#E8ECEA">{escape(name)}</text>')
        body.append(f'<text x="{x}" y="{y + 515}" font-family="Arial" font-size="14" '
                    f'fill="#91A5AD">{escape(group)}</text>')
    path = OUT / "After_The_Weather_Figma_Gallery.svg"
    path.write_text(f'{SVG_OPEN} width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
                    + "".join(body) + '</svg>', encoding="utf-8")


def package():
    archive = ROOT / "After_The_Weather.zip"
    files = [ROOT / name for name in ("README.md", "CONCEPT_NOTES.md", "designs.json", "build_collection.py")]
    files.extend(sorted((ROOT / "scenes").glob("*.png")))
    files.extend(sorted(path for path in OUT.rglob("*") if path.is_file()))
    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
        for path in files:
            bundle.write(path, path.relative_to(ROOT))
    with ZipFile(archive) as bundle:
        entries = bundle.namelist()
        face_pngs = sum(name.endswith("/Active.png") for name in entries)
        ambient_pngs = sum(name.endswith("/Always_On.png") for name in entries)
        if bundle.testzip() is not None or (face_pngs, ambient_pngs) != (20, 20):
            raise ValueError("Malformed collection archive")


def main():
    raw = json.loads((ROOT / "designs.json").read_text(encoding="utf-8-sig"))
    dials = [Dial(**metadata) for metadata in raw]
    numbers = [dial.id for dial in dials]
    if numbers != [f"{i:02d}" for i in range(2, 21)] or len({d.slug for d in dials}) != 19:
        raise ValueError("Expected 19 distinct studies numbered 02 to 20")
    OUT.mkdir(exist_ok=True)
    mockup = runpy.run_path(str(WORKSPACE / "src/realistic/mockup.py"))["compose"]
    items = [baseline()]
    with sync_playwright() as tools:
        browser_path = next((str(path) for path in CHROME if path.is_file()), None)
        browser = tools.chromium.launch(executable_path=browser_path, headless=True)
        page = browser.new_page(viewport={"width": SIZE, "height": SIZE}, device_scale_factor=1)
        for dial in dials:
            items.append(build_dial(page, dial, mockup))
        browser.close()
    contact_sheet(items, 235, "After_The_Weather_Collection.png", "20 analogue studies at 10:08")
    contact_sheet(items, 140, "After_The_Weather_140px.png", "140 px preview, with every face shown at the same size")
    figma_gallery(items)
    (OUT / "verification.json").write_text(json.dumps([item[5] for item in items], indent=2) + "\n",
                                           encoding="utf-8")
    package()
    print("Rendered 19 new dials and packaged the existing Last Light baseline.")


if __name__ == "__main__":
    main()
