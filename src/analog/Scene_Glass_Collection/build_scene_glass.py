"""Export the scene-specific glass studies, proof sheets and Figma boards."""
from copy import deepcopy
import json
from pathlib import Path
import runpy
from shutil import copyfile
import sys
from types import SimpleNamespace
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "exports"
PREVIOUS = ROOT.parent / "Crystal_Edition"
sys.path.insert(0, str(PREVIOUS))
SOURCE = runpy.run_path(str(PREVIOUS / "build_crystal.py"))
CINEMA, BASE = SOURCE["CINEMA"], SOURCE["BASE"]

from scene_effects import Pane, RECIPES, R, SIZE

CHECK = runpy.run_path(str(ROOT.parent / "wfdc_check.py"))
OLD = PREVIOUS / "exports" / "faces"
SVG = "{" + SOURCE["SVG"] + "}"
RESAMPLE = Image.Resampling.LANCZOS
CORRECTED = {"08": "08-thunder-seam", "15": "15-basalt-coast"}


def image(path):
    with Image.open(path) as loaded:
        return loaded.convert("RGB")


def thumb(face, width):
    return BASE["circular_scene"](face).resize((width, width), RESAMPLE)


def svg_inner(path):
    root = ET.parse(path).getroot()
    return BASE["frame_contents"](ET.tostring(root, encoding="unicode"))


def text(draw, x, y, copy, size=15, fill="#D1DBDE", font="segoeui.ttf"):
    draw.text((x, y), copy, fill=fill, font=BASE["font"](font, size))


def paste(board, face, x, y, width):
    dial = thumb(face, width)
    board.paste(dial, (x, y), dial)


def review(items, pairs):
    board = Image.new("RGB", (1286, 1170), "#111821")
    draw = ImageDraw.Draw(board)
    text(draw, 36, 24, "AFTER THE WEATHER / SCENE GLASS", 35, "#ECE7DB", "georgia.ttf")
    text(draw, 37, 75, "20 analogue studies  /  scene-specific glass viewed straight on", 16, "#A9BEC8")
    for i, (_, name, effect, _, face, _) in enumerate(items):
        x, y = 36 + i % 5 * 248, 111 + i // 5 * 260
        paste(board, face, x, y, 215)
        text(draw, x, y + 219, name, 16, "#ECE7DB")
        text(draw, x, y + 239, effect, 13, "#9DB4C2")
    board.save(OUT / "Scene_Glass_Collection.png", optimize=True)

    for page, batch in enumerate((pairs[:9], pairs[9:]), 1):
        board = Image.new("RGB", (1074, 718), "#111821")
        draw = ImageDraw.Draw(board)
        text(draw, 28, 18, f"STRAIGHT-ON COMPARISON  /  {page}", 30, "#ECE7DB", "georgia.ttf")
        text(draw, 29, 62, "Previous crystal on the left   /   scene glass on the right   /   140 px each",
             15, "#9DB4C2")
        for i, (name, effect, old, new) in enumerate(batch):
            x, y = 28 + i % 3 * 350, 98 + i // 3 * 202
            text(draw, x, y, name, 17, "#ECE7DB")
            text(draw, x, y + 23, effect, 14, "#9DB4C2")
            paste(board, old, x, y + 46, 140)
            paste(board, new, x + 154, y + 46, 140)
        board.save(OUT / f"Before_After_{page}_140px.png", optimize=True)

    for number, name, effect, _, face, _ in items:
        if number in {"02", "03", "08", "13", "15", "17"}:
            previous = "Previous crystal"
            if number in CORRECTED:
                old = image(ROOT / "review_sources" / (CORRECTED[number] + ".png"))
                previous = "First Scene Glass version"
            else:
                old = next(pair[2] for pair in pairs if pair[0] == name)
            on_watch = image(next((OUT / "faces").glob(number + "-*")) / "On_Watch.jpg")
            on_watch = on_watch.crop((148, 138, 1052, 1042)).resize((SIZE, SIZE), RESAMPLE)
            SOURCE["presentation"]((previous + " / 466 px", "Scene glass / 466 px", "Scene glass / on watch"),
                                   (old, face, on_watch),
                                   name, effect, OUT / f"{number}_Detail_Comparison.png")


def pixel_delta(before, after):
    a = np.asarray(before, dtype=np.int16)[..., :3]
    b = np.asarray(after, dtype=np.int16)[..., :3]
    dimension = a.shape[0]
    yy, xx = np.ogrid[:dimension, :dimension]
    inside = np.hypot(yy - (dimension - 1) / 2, xx - (dimension - 1) / 2) < dimension * .48
    return float(np.mean(np.max(np.abs(a - b), axis=2)[inside] >= 20) * 100)


def minimum_contrast(front, background, dial, transform):
    points = CINEMA["zone_points"](dial)
    scale = float(transform.split("scale(")[1].split(")")[0])
    ratios = []
    for point in points:
        x, y = (round((a - 232.5) * scale + 232.5) for a in point)
        surface = background.getpixel((x, y))[:3]
        shade = bytes(surface).hex()
        ratios.append(max(CHECK["contrast"](bytes(front.getpixel((x + dx, y + dy))).hex(), shade)
                          for dx in (-1, 0, 1) for dy in (-1, 0, 1)))
    return round(min(ratios), 2)


def build_face(dial, page, mockup):
    slug = f"{dial.id}-{dial.slug}"
    old = OLD / slug
    output = OUT / "faces" / slug
    output.mkdir(parents=True, exist_ok=True)
    before = image(old / "Active.png")
    effect, render_effect = RECIPES[dial.id]
    root = ET.parse(old / "Active.svg").getroot()
    hands = root.find(f"{SVG}g[@id='Editable-hands-and-dial']")
    assert hands is not None
    if dial.id == "08":
        seconds = hands.find(f"{SVG}g[@id='Central-seconds-fork']")
        for child in list(seconds):
            seconds.remove(child)
        for width, shade, opacity in (("2.4", "#101820", ".75"), ("1.15", "#D1DDE2", ".87")):
            ET.SubElement(seconds, SVG + "path", {"d": "M0,19 V-117 L1.9,-122 L0,-125 V-150",
                                                   "fill": "none", "stroke": shade, "stroke-width": width,
                                                   "stroke-opacity": opacity, "stroke-linejoin": "round",
                                                   "stroke-linecap": "round"})
        ET.SubElement(seconds, SVG + "circle", {"cy": "17.5", "r": "1.6", "fill": "#A7BCC8"})
    hand_markup = ET.tostring(hands)
    glare = root.find(f"{SVG}image[@id='Sapphire-front-and-inner-reflections']")
    root.remove(glare)
    scene = Image.new("RGBA", (SIZE, SIZE), "#000000")
    for child in list(root)[:list(root).index(hands)]:
        if child.tag == SVG + "image":
            scene.alpha_composite(SOURCE["unpack_layer"](child))
    pane = Pane(scene)
    render_effect(pane)
    group = ET.Element(SVG + "g", {"id": effect.replace(" ", "-")})
    for name, rendered in pane.effects:
        SOURCE["add_image"](group, name, rendered)
        scene.alpha_composite(rendered)
    root.insert(list(root).index(hands), group)
    assert hand_markup == ET.tostring(hands)
    ET.ElementTree(root).write(output / "Active.svg", encoding="utf-8")
    front = BASE["render"](page, output / "Active.svg", output / "Active.png")
    mockup(front.resize((450, 450), RESAMPLE)).save(output / "On_Watch.jpg", quality=94)
    for name in ("Always_On.png", "Always_On.svg"):
        copyfile(old / name, output / name)
    impact = pixel_delta(before, front)
    small_impact = pixel_delta(thumb(before, 140), thumb(front, 140))
    assert min(impact, small_impact) >= .35, f"{dial.name}: negligible front change"
    assert all(np.asarray(img)[R >= 233, 3].max() == 0 for _, img in pane.effects)
    data = {"name": dial.name, "foreground": effect, "preview_time": dial.time,
            "editable_overlay_images": len(group), "changed_area_466px_percent": round(impact, 2),
            "changed_area_140px_percent": round(small_impact, 2),
            "six_point_hand_contrast_min": minimum_contrast(front, scene, dial, hands.get("transform")),
            "always_on_lit_percent": round(CHECK["lit"](output / "Always_On.png"), 2)}
    assert data["six_point_hand_contrast_min"] >= 4.5, f"{dial.name}: hand contrast falls below 4.5:1"
    print(f"{dial.id} {dial.name}: {small_impact:.1f}% change at 140 px, "
          f"{data['six_point_hand_contrast_min']:.2f}:1 hand sample", flush=True)
    return (dial.id, dial.name, effect, svg_inner(output / "Active.svg"), front, data), (dial.name, effect, before, front)


def references():
    items = []
    for slug in ("01-last-light", "18-umbra"):
        source = ROOT.parent / "Analogue_Collection" / "exports" / "faces" / slug
        output = OUT / "faces" / slug
        output.mkdir(parents=True, exist_ok=True)
        for path in source.iterdir():
            if path.name in {"Active.svg", "Active.png", "Always_On.svg", "Always_On.png", "On_Watch.jpg"}:
                copyfile(path, output / path.name)
        items.append(CINEMA["accepted"](slug))
    slug = "06-cold-signal"
    source = ROOT.parent / "Cold_Signal_Frostline"
    output = OUT / "faces" / slug
    output.mkdir(parents=True, exist_ok=True)
    for name, target in (("Frostline_Editable.svg", "Active.svg"), ("Frostline_Active_466.png", "Active.png"),
                         ("Frostline_On_Watch.jpg", "On_Watch.jpg")):
        copyfile(source / name, output / target)
    for name in ("Always_On.png", "Always_On.svg"):
        copyfile(OLD / slug / name, output / name)
    front = image(output / "Active.png")
    name, effect = "Cold Signal", "Frostline"
    items.append(("06", name, effect, svg_inner(output / "Active.svg"), front,
                  {"name": name, "retained_frostline": True}))
    return items, (name, effect, image(OLD / slug / "Active.png"), front)


def correction_board(items, boards):
    root = ET.Element(SVG + "svg", {"viewBox": "0 0 1082 640", "width": "1082", "height": "640"})
    ET.SubElement(root, SVG + "rect", {"width": "1082", "height": "640", "fill": "#131A21"})
    title = ET.SubElement(root, SVG + "text", {"x": "42", "y": "51", "font-family": "Georgia",
                                             "font-size": "32", "fill": "#EEE9DF"})
    title.text = "Scene Glass / Thunder Seam and Basalt Coast"
    for i, number in enumerate(CORRECTED):
        _, name, effect, *_ = next(item for item in items if item[0] == number)
        group = next(board.find(f"{SVG}g[@id='{number}-{name}']") for board in boards
                     if board.find(f"{SVG}g[@id='{number}-{name}']") is not None)
        x = str(42 + i * 533)
        face = deepcopy(group)
        face.set("transform", f"translate({x} 80)")
        root.append(face)
        label = ET.SubElement(root, SVG + "text", {"x": x, "y": "578", "font-family": "Arial",
                                                 "font-size": "20", "fill": "#E8ECEA"})
        label.text = name
        detail = ET.SubElement(root, SVG + "text", {"x": x, "y": "605", "font-family": "Arial",
                                                  "font-size": "16", "fill": "#A9BEC8"})
        detail.text = effect
    path = OUT / "Figma_Thunder_Basalt.svg"
    ET.ElementTree(root).write(path, encoding="utf-8")
    assert path.stat().st_size < 10_000_000


def main():
    data = json.loads((PREVIOUS.parent / "Cinematic_Rework" / "designs.json").read_text("utf-8-sig"))
    dials = [SimpleNamespace(**entry) for entry in data if entry["id"] in RECIPES]
    assert len(dials) == len(RECIPES) == 17
    items, cold = references()
    pairs = []
    mockup = runpy.run_path(str(BASE["WORKSPACE"] / "src/realistic/mockup.py"))["compose"]
    with sync_playwright() as driver:
        exe = next((str(p) for p in BASE["CHROME"] if p.is_file()), None)
        browser = driver.chromium.launch(executable_path=exe, headless=True)
        page = browser.new_page(viewport={"width": SIZE, "height": SIZE}, device_scale_factor=1)
        for dial in dials:
            result, pair = build_face(dial, page, mockup)
            pairs.append(pair)
            items.append(result)
        browser.close()
    pairs.insert(4, cold)
    items.sort(key=lambda item: item[0])
    assert [item[0] for item in items] == [f"{i:02d}" for i in range(1, 21)]
    review(items, pairs)
    CINEMA["gallery"].__globals__["OUT"] = OUT
    CINEMA["gallery"](items)
    boards = []
    for board in sorted(OUT.glob("Figma_Board_*.svg")):
        markup = board.read_text(encoding="utf-8").replace("Cinematic edition /", "Scene Glass /")
        boards.append(ET.fromstring(markup))
        board.write_text(markup, encoding="utf-8")
        assert board.stat().st_size < 10_000_000, f"Figma import size exceeded for {board.name}"
    correction_board(items, boards)
    (OUT / "verification.json").write_text(json.dumps([item[-1] for item in items], indent=2) + "\n", encoding="utf-8")
    with ZipFile(ROOT / "After_The_Weather_Scene_Glass.zip", "w", ZIP_DEFLATED) as archive:
        archive.write(ROOT / "README.md", "README.md")
        archive.write(ROOT / "RESEARCH_AND_PLAN.md", "RESEARCH_AND_PLAN.md")
        for path in sorted(OUT.rglob("*")):
            if path.is_file():
                archive.write(path, path.relative_to(OUT).as_posix())


if __name__ == "__main__":
    main()
