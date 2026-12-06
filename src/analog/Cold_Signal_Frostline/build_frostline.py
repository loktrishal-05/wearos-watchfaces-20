"""Build the front-view Frostline crystal study from the existing Cold Signal layers."""
from copy import deepcopy
import io
from pathlib import Path
import runpy
import sys
import tempfile
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
CRYSTAL = ROOT.parent / "Crystal_Edition"
PREVIOUS = CRYSTAL / "exports" / "faces" / "06-cold-signal"
sys.path.insert(0, str(CRYSTAL))
SOURCE = runpy.run_path(str(CRYSTAL / "build_crystal.py"))
BASE = SOURCE["BASE"]
MODEL = SOURCE["glass"]
SVG = SOURCE["SVG"]
S = MODEL.SIZE
C = MODEL.CENTER
Y, X = np.mgrid[:S, :S]
R = np.hypot(X - C, Y - C)
U = (X - C) / np.maximum(R, 1)
V = (Y - C) / np.maximum(R, 1)
ANGLE = np.arctan2(X - C, C - Y)
MASK = np.clip(232.0 - R, 0, 1)


def ramp(value, lower, upper):
    t = np.clip((value - lower) / (upper - lower), 0, 1)
    return t * t * (3 - 2 * t)


def lobe(bearing, spread):
    difference = (ANGLE - np.radians(bearing) + np.pi) % (2 * np.pi) - np.pi
    return np.exp(-(difference / np.radians(spread)) ** 2)


def rgba(color, amount):
    result = np.empty((S, S, 4))
    result[:, :, :3] = color
    result[:, :, 3] = amount * MASK
    return MODEL.layer(result)


def glass_shoulder(back):
    # The near corner of the box crystal has a steeper optical bend than the centre.
    band = ramp(R, 189, 203) * (1 - ramp(R, 227, 232))
    shoulder = np.sin(np.pi * np.clip((R - 190) / 42, 0, 1)) ** 2
    displacement = 20 * shoulder
    base = MODEL.sample(back, (X - U * displacement, Y - V * displacement))
    echo = MODEL.sample(back, (X - U * (34 + 8 * shoulder), Y - V * (34 + 8 * shoulder)))
    warm = lobe(121, 48)
    cold = lobe(311, 47)
    bounced = (.19 + .26 * warm) * ramp(R, 204, 228)
    color = base[:, :, :3] * (1 - bounced[:, :, None]) + echo[:, :, :3] * bounced[:, :, None]
    color *= (.68 + .38 * shoulder)[:, :, None]
    color += cold[:, :, None] * shoulder[:, :, None] * np.array((.039, .082, .127))
    color += warm[:, :, None] * shoulder[:, :, None] * np.array((.074, .029, .013))
    result = rgba(color, band * (.39 + .38 * shoulder))
    # The inside ledge produces a graduated occlusion where it meets the recessed dial.
    result.alpha_composite(rgba((.018, .030, .045), .42 * np.exp(-((R - 195) / 5.4) ** 2)))
    result.alpha_composite(rgba((.62, .79, .90),
                                (.09 + .44 * cold) * np.exp(-((R - 227.5) / 1.55) ** 2)))
    result.alpha_composite(rgba((.96, .57, .45), .31 * warm * np.exp(-((R - 218.5) / 1.5) ** 2)))
    result.alpha_composite(rgba((.51, .65, .78), .20 * cold * np.exp(-((R - 202.5) / 1.12) ** 2)))
    return result


def ice_deposit():
    with Image.open(ROOT / "Frost_ImageGen_Source.png") as source:
        original = source.convert("RGBA").resize((S, S), Image.Resampling.LANCZOS)
    # Move the generated texture's curve inward and retain its actual alpha.
    ux = C + (X - C) * 1.10
    vy = C + (Y - C) * 1.10
    frost = MODEL.sample(original, (ux, vy))
    good = (ux >= 0) & (vy >= 0) & (ux < S - 1) & (vy < S - 1)
    gain = .88 * ramp(R, 171, 208) * (1 - .24 * ramp(R, 222, 232)) * lobe(234, 59)
    gray = np.clip(frost[:, :, 0] * .28 + frost[:, :, 1] * .56 + frost[:, :, 2] * .16, 0, 1)
    # Use the texture luminance and remove RGB spill from the transparent edge.
    pigment = (.21 + .79 * gray**1.25)[:, :, None] * np.array((.66, .80, .89))
    return rgba(pigment, frost[:, :, 3] * gain * good)


def condensation(scene):
    output = Image.new("RGBA", (S, S))
    for cx, cy, rx, ry in ((324, 398, 13.5, 19.5), (417, 285, 7., 10.8),
                           (398, 323, 5.2, 8.0), (361, 388, 4.2, 6.1)):
        a = (X - cx + .15 * (Y - cy)) / rx
        b = (Y - cy) / ry
        radius = np.hypot(a, b)
        dome = np.sqrt(np.maximum(1 - radius**2, 0))
        normal = MODEL.unit(np.stack((a, -b, dome), axis=-1))
        ray, fresnel, valid = MODEL.refract(np.array((0., 0., -1.)), normal, 1., 1.333)
        distance = (4.5 + 9 * dome) / np.maximum(-ray[:, :, 2], .15)
        image = MODEL.sample(scene, (X + ray[:, :, 0] * distance, Y - ray[:, :, 1] * distance))
        contact = ramp(radius, .66, .99) * (1 - ramp(radius, 1.04, 1.12))
        output.alpha_composite(rgba((.012, .019, .032), .38 * contact))
        footprint = (1 - ramp(radius, .91, 1.015)) * valid
        pigment = image[:, :, :3] * (.84 + .11 * dome[:, :, None])
        output.alpha_composite(rgba(pigment, .84 * footprint))
        glint = np.exp(-((a + .41)**2/.074 + (b + .53)**2/.029))
        sharp = np.exp(-((a + .46)**2/.058 + (b + .61)**2/.008))
        secondary = np.exp(-((a - .26)**2/.12 + (b - .71)**2/.032))
        output.alpha_composite(rgba((.78, .91, 1), footprint * (glint * .37 + sharp * .59 + fresnel * .21)))
        output.alpha_composite(rgba((1., .55, .38), footprint * secondary * .33))
    return output


def builder():
    return ET.Element(f"{{{SVG}}}svg", {"width": str(S), "height": str(S), "viewBox": "0 0 466 466"})


def write(root, path):
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)


def shadow(page, dials, directory):
    result = Image.new("RGBA", (S, S))
    track = dials.get("transform", "")
    for prefix, offset, blur in (("hour-hand-", (-3, -3), 2.0),
                                 ("minute-hand-", (-3, -6), 2.5),
                                 ("Central-seconds-", (-2, -4), 1.8),
                                 ("Stepped-jewel-pivot", (-2, -2), 1.7)):
        group = next(node for node in dials if node.get("id", "").startswith(prefix))
        root = builder()
        wrapper = ET.SubElement(root, f"{{{SVG}}}g", {"transform": track})
        wrapper.append(deepcopy(group))
        path = directory / "shadow.svg"
        write(root, path)
        page.goto(path.resolve().as_uri(), wait_until="load")
        with Image.open(io.BytesIO(page.screenshot(omit_background=True))) as actual:
            alpha = actual.getchannel("A").filter(ImageFilter.GaussianBlur(blur)).point(lambda i: i * .78)
        caster = Image.new("RGBA", (S, S), "#050912")
        caster.putalpha(alpha)
        result.alpha_composite(caster, offset)
    return result


def compare(old, new):
    board = Image.new("RGB", (1160, 889), "#121A22")
    draw = ImageDraw.Draw(board)
    font = BASE["font"]
    draw.text((65, 26), "Cold Signal / Frostline", font=font("georgia.ttf", 55), fill="#F0E7DA")
    draw.text((68, 102), "The glass from the front, with the same scene and time",
              font=font("segoeui.ttf", 17), fill="#B2C4CC")
    draw.line((65, 145, 1095, 145), fill="#3B4B54")
    for x, label, face in ((65, "PREVIOUS CRYSTAL EDITION", old), (629, "FROSTLINE", new)):
        draw.text((x, 172), label, font=font("segoeui.ttf", 14), fill="#DFC0B0")
        board.paste(face, (x, 201))
        draw.text((x, 696), "140 PX", font=font("segoeui.ttf", 13), fill="#B2C4CC")
        board.paste(face.resize((140, 140), Image.Resampling.LANCZOS), (x, 721))
    board.save(ROOT / "Frostline_Comparison.png", optimize=True)


def main():
    source = ET.parse(PREVIOUS / "Active.svg").getroot()
    paths = {node.get("id"): node for node in source if node.get("id")}
    background = Image.new("RGBA", (S, S), "black")
    for name in ("Refracted-scene", "Refracted-distant-air", "Refracted-metal-well"):
        background.alpha_composite(SOURCE["unpack_layer"](paths[name]))
    shoulder = glass_shoulder(background)
    frosted_edge = ice_deposit()
    drops = condensation(background)
    assert frosted_edge.getchannel("A").getextrema()[1] > 85
    assert drops.getchannel("A").getextrema()[1] > 150
    output = builder()
    with tempfile.TemporaryDirectory() as work, sync_playwright() as driver:
        executable = next((str(path) for path in BASE["CHROME"] if path.is_file()), None)
        browser = driver.chromium.launch(headless=True, executable_path=executable)
        page = browser.new_page(viewport={"width": S, "height": S}, device_scale_factor=1)
        dial = paths["Editable-hands-and-dial"]
        for node in source:
            name = node.get("id")
            if name == "Sapphire-front-and-inner-reflections":
                continue
            if name == "Editable-hands-and-dial":
                SOURCE["add_image"](output, "Refractive-box-crystal-shoulder", shoulder)
                SOURCE["add_image"](output, "Raised-hand-contact-shadows", shadow(page, dial, Path(work)))
            output.append(deepcopy(node))
        SOURCE["add_image"](output, "Meltwater-beads-refracted-against-scene", drops)
        SOURCE["add_image"](output, "Surface-hoarfrost", frosted_edge)
        filename = ROOT / "Frostline_Editable.svg"
        write(output, filename)
        face = BASE["render"](page, filename, ROOT / "Frostline_Active_466.png")
        browser.close()
    with Image.open(PREVIOUS / "Active.png") as original:
        old = original.convert("RGB")
    compare(old, face)
    mockup = runpy.run_path(str(BASE["WORKSPACE"] / "src/realistic/mockup.py"))["compose"]
    mockup(face.resize((450, 450), Image.Resampling.LANCZOS)).save(ROOT / "Frostline_On_Watch.jpg", quality=95)
    print("Built editable Frostline, front comparison, and watch mockup.")


if __name__ == "__main__":
    main()
