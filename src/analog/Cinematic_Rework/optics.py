"""Scene masks and perspective-projected particles for static 466 px dials."""
from math import pi, radians, sin, cos

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SIZE = 466
CENTER = SIZE / 2
Y, X = np.ogrid[:SIZE, :SIZE]
R = np.hypot(X - CENTER, Y - CENTER)
THETA = np.arctan2(X - CENTER, CENTER - Y)
INSIDE = np.clip(232.5 - R, 0, 1)


def rgb(color):
    return np.array(tuple(bytes.fromhex(color.lstrip("#"))), dtype=float)


def color_layer(color, alpha):
    pixels = np.empty((SIZE, SIZE, 4), dtype="uint8")
    pixels[:, :, :3] = np.clip(color, 0, 255).astype("uint8")
    pixels[:, :, 3] = np.clip(alpha * INSIDE, 0, 255).astype("uint8")
    return Image.fromarray(pixels, "RGBA")


def compose(*layers):
    result = Image.new("RGBA", (SIZE, SIZE))
    for layer in layers:
        result.alpha_composite(layer)
    return result


def window(at, width):
    return np.exp(-((R - at) / width) ** 2)


def directional(angle, width):
    distance = (THETA - radians(angle) + pi) % (2 * pi) - pi
    return np.exp(-(distance / radians(width)) ** 2)


def graded_scene(source, hand_points):
    image = source.convert("RGB").resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    values = np.asarray(image.convert("L"), dtype=float)
    grade = 1 - .20 * np.clip((R - 169) / 65, 0, 1) ** 2
    for x, y in hand_points:
        level = max(0, min(.56, (values[y, x] - 64) / 180))
        grade = np.minimum(grade, 1 - level * np.exp(-((X - x) ** 2 + (Y - y) ** 2) / 1250))
    pixels = (np.asarray(image) * grade[:, :, None]).round().astype("uint8")
    result = Image.fromarray(pixels).convert("RGBA")
    result.putalpha(Image.fromarray((INSIDE * 255).astype("uint8")))
    return result


def rehaut(dial):
    """Approximate a recessed dark reflector with directional metallic light."""
    light = directional(dial.key, 32)
    opposite = directional(dial.key + 176, 56)
    shoulder = np.clip((R - 199) / 27, 0, 1)
    brush = 1.4 * np.cos(R * 6.2) + .95 * np.cos(THETA * 79)
    darkness = (95 if dial.material in {"water", "astral"} else 128) * shoulder ** 1.45
    metal = compose(
        color_layer((2, 6, 10), darkness + window(206.3, 2.0) * 59),
        color_layer(rgb(dial.cool) * .46, window(225.3, 5.1) * (20 + 35 * opposite) + brush),
        color_layer(rgb(dial.accent) * .76, window(225.5, 2.9) * 47 * light),
        color_layer(rgb(dial.cool), window(208.1, .8) * (23 + 36 * opposite)),
        color_layer(rgb(dial.accent), window(209.1, .6) * 63 * light),
    )
    return metal


def crystal(dial):
    """Render stronger grazing reflections and low central contrast through a convex radius."""
    roughness = {"snow": 2.7, "frost": 2.1, "water": 1.3, "astral": .7,
                 "storm": 2.4, "leaf": 1.1, "warm": 1.6, "mineral": .9}[dial.material]
    incidence = np.sqrt(1 - np.clip((R / 233.4) ** 2, 0, 1))
    fresnel = .04 + .96 * (1 - incidence) ** 5
    cool_spot = directional(dial.key + 179, 43)
    warm_spot = directional(dial.key, 35)
    # Shift the pale reflection beyond the centre so the time stays readable.
    glancing = np.exp(-((X + 1.15 * Y - 154) / (14 + roughness * 6)) ** 2)
    side = np.clip((144 - np.minimum(X, Y)) / 110, 0, 1)
    return compose(
        color_layer(rgb(dial.cool), 22 * glancing * side + 49 * fresnel * cool_spot),
        color_layer(rgb(dial.cool), window(229.7, roughness) * (12 + 102 * cool_spot)),
        color_layer(rgb(dial.accent), window(228.7, roughness) * 104 * warm_spot),
    )


def paint_particle(layer, x, y, radius, blur, color, alpha, length, angle, crystalline):
    margin = int(6 + 4 * blur + radius + length)
    stamp = Image.new("RGBA", (2 * margin + 1, 2 * margin + 1))
    draw = ImageDraw.Draw(stamp)
    ink = (*color, alpha)
    dx, dy = sin(angle) * length, cos(angle) * length
    if crystalline:
        for spoke in range(3):
            a = angle + spoke * pi / 3
            u, v = cos(a) * radius, sin(a) * radius
            draw.line((margin - u, margin - v, margin + u, margin + v), fill=ink, width=1)
        draw.ellipse((margin - .7, margin - .7, margin + .7, margin + .7), fill=ink)
    else:
        draw.line((margin - dx / 2, margin - dy / 2, margin + dx / 2, margin + dy / 2),
                  fill=ink, width=max(1, round(radius * 1.22)))
        draw.ellipse((margin - radius, margin - radius, margin + radius, margin + radius), fill=ink)
    if blur > .27:
        stamp = stamp.filter(ImageFilter.GaussianBlur(blur))
    layer.alpha_composite(stamp, (round(x - margin), round(y - margin)))


def atmosphere(dial, hand_points):
    """Project a frozen field into the picture and partition it by camera depth."""
    rng = np.random.default_rng(int(dial.id) * 4471 + 821)
    snow = dial.material == "snow"
    style = {
        "snow": (146, 84, 27, 1.0),
        "frost": (42, 24, 10, .5),
        "storm": (48, 29, 8, .48),
        "water": (20, 15, 6, .35),
        "leaf": (18, 13, 6, .35),
        "warm": (13, 8, 4, .44),
        "astral": (9, 5, 0, .10),
        "mineral": (20, 9, 4, .25),
    }[dial.material]
    front = Image.new("RGBA", (SIZE, SIZE))
    back = Image.new("RGBA", (SIZE, SIZE))
    focus, focal_length = 3.3, 259
    lamp_x, lamp_y = (371, 269) if snow else (350, 323)
    depths = ((7.4, 19.0, style[0]), (3.0, 7.4, style[1]), (1.15, 3.0, style[2]))
    for depth_index, (near, far, count) in enumerate(depths):
        for _ in range(count):
            z = rng.uniform(near, far)
            world_x, world_y = rng.uniform(-.91 * z, .91 * z, size=2)
            x, y = CENTER + focal_length * world_x / z, CENTER + focal_length * world_y / z
            if np.hypot(x - CENTER, y - CENTER) > 227:
                continue
            if any((x - px)**2 + (y - py)**2 < (12 if snow else 21)**2 for px, py in hand_points):
                continue
            if not snow and np.hypot(x - CENTER, y - CENTER) < 132:
                continue
            projected = focal_length * rng.uniform(.009, .033 if snow else .018) / z
            radius = max(.37, projected)
            blur = abs(1 / z - 1 / focus) * (4.1 if snow else 2.5) + rng.uniform(.1, .38)
            if snow and depth_index == 2:
                blur += .62
            intensity = (.57 if depth_index == 0 else .87 if depth_index == 1 else .76)
            source = np.exp(-((x - lamp_x)**2 + (y - lamp_y)**2) / (2 * 66**2))
            cool = rgb(dial.cool) if not snow else np.array((169., 209., 242.))
            warm = rgb(dial.accent) if not snow else np.array((255., 116., 98.))
            color = tuple((cool * (1 - source*.76) + warm * source*.76).round().astype(int))
            alpha = min(230, round(rng.uniform(82, 215) * intensity * style[3]
                                   + source * (68 if snow else 39)))
            slant = -radians(21 if snow else 35)
            length = (focal_length / z) * rng.uniform(.007, .027 if snow else .012)
            paint_particle(front if depth_index == 2 else back, x, y, radius, blur, color, alpha,
                           length, slant, snow and depth_index == 1 and radius >= 1.1)
    for image in (back, front):
        mask = np.asarray(image.getchannel("A")) * INSIDE
        image.putalpha(Image.fromarray(mask.astype("uint8")))
    return back, front
