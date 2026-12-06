"""Foreground optical illustrations driven by the dial artwork under the pane."""
import numpy as np
from PIL import Image, ImageFilter

from crystal_model import CENTER, SIZE, color, layer, sample

Y, X = np.mgrid[:SIZE, :SIZE]
X, Y = X.astype(float), Y.astype(float)
DX, DY = X - CENTER, Y - CENTER
R = np.hypot(DX, DY)
T = np.arctan2(DY, DX)
U, V = DX / np.maximum(R, 1), DY / np.maximum(R, 1)


def smooth(value, low, high):
    t = np.clip((value - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


def bell(value, center, width):
    return np.exp(-0.5 * ((value - center) / width) ** 2)


def sector(bearing, width):
    delta = (T - np.deg2rad(bearing) + np.pi) % (2 * np.pi) - np.pi
    return bell(delta, 0, np.deg2rad(width))


def grain(seed):
    noise = np.random.default_rng(seed).random((SIZE, SIZE))
    field = Image.fromarray(np.uint8(noise * 255))
    soft = np.asarray(field.filter(ImageFilter.GaussianBlur(4)), dtype=float) / 255
    return noise, soft


class Pane:
    def __init__(self, scene):
        self.scene = scene
        self.effects = []

    def put(self, name, rgb, alpha):
        data = np.empty((SIZE, SIZE, 4))
        data[..., :3] = rgb
        data[..., 3] = alpha * (1 - smooth(R, 226, 232))
        data[data[..., 3] * 255 < .5, :3] = 0
        self.effects.append((name, layer(data)))

    def light(self, name, shade, alpha):
        self.put(name, color(shade), alpha)

    def bend(self, name, dx, dy, alpha, gain=1, shade="#000000", tint=0):
        pixels = sample(self.scene, (X + dx, Y + dy))[..., :3]
        self.put(name, pixels * np.asarray(gain) + color(shade) * tint, alpha)

    def dome(self, name, x, y, w, h, angle, zoom, shade, strength):
        a = np.deg2rad(angle)
        xx, yy = X - x, Y - y
        q = (xx * np.cos(a) + yy * np.sin(a)) / w
        p = (yy * np.cos(a) - xx * np.sin(a)) / h
        radius = np.hypot(q, p)
        cap = 1 - smooth(radius, .66, 1)
        roll = bell(radius, .91, .095)
        self.light(name + "-seat", "#030707", strength * .72 * bell(radius, 1.01, .10)
                   * smooth(p + .35 * q, -.25, .72))
        self.bend(name + "-magnification", -xx * zoom * cap + 8 * roll * q,
                  -yy * zoom * cap + 8 * roll * p, strength * (1 - smooth(radius, .78, 1.06)), 1.13)
        self.light(name + "-upper-catchlight", shade, strength * .64 * bell(radius, .90, .053)
                   * smooth(-p - q * .42, .12, .93))
        self.light(name + "-return", shade, strength * .29 * bell(radius, .77, .065)
                   * smooth(p + q * .62, .33, 1.11))

    def drops(self, name, points, shade, strength=1):
        displacement_x, displacement_y, alpha, glint, shadow = (np.zeros_like(X) for _ in range(5))
        for x, y, w, h in points:
            u, v = (X - x) / w, (Y - y) / h
            radius = np.hypot(u + .08 * v ** 2, v)
            footprint = 1 - smooth(radius, .82, 1.06)
            shear = -1.6 * footprint + .56 * bell(radius, .83, .10)
            displacement_x += shear * (X - x)
            displacement_y += shear * (Y - y)
            alpha = np.maximum(alpha, footprint)
            glint = np.maximum(glint, bell(radius, .82, .095) * smooth(-v - .4 * u, .20, .88))
            shadow = np.maximum(shadow, bell(radius, 1.0, .13) * smooth(v + .38 * u, .05, .84))
        self.light(name + "-footprints", "#030708", strength * .69 * shadow)
        self.bend(name + "-refraction", displacement_x, displacement_y, strength * .85 * alpha, 1.16)
        self.light(name + "-catchlights", shade, strength * .77 * glint)

    def channel(self, name, delta, width, extent, distance, nx, ny, shade):
        core = bell(delta, 0, width)
        change = distance * np.tanh(delta / width) * core * extent
        self.light(name + "-shadow-wall", "#02070A", .62 * extent * bell(delta, width * 1.3, width * .43))
        self.bend(name + "-transmission", change * nx, change * ny, .97 * extent * core, 1.24)
        self.light(name + "-grazing-wall", shade, .48 * extent * bell(delta, -width * 1.15, max(.75, width * .28)))

    def facets(self, name, count, angle, bearing, inner, breadth, extent, strength, shade):
        phase = (T - np.deg2rad(angle) + np.pi / count) % (2 * np.pi / count) - np.pi / count
        axis = T - phase
        path = R * np.cos(phase) - inner
        block = smooth(path, -1, 2) * (1 - smooth(path, breadth - 4, breadth))
        seams = smooth(np.abs(phase), np.pi / count - .027, np.pi / count)
        nudge = path * .67 + np.sin(axis * 4 + .7) * 11
        self.light(name + "-angular-seat", "#030508", .75 * strength * extent * bell(path, -1, 3.0))
        self.bend(name + "-faceted-fragments", -nudge * np.cos(axis), -nudge * np.sin(axis),
                  strength * extent * block, (.78 + .47 * np.cos(axis - np.deg2rad(bearing)))[..., None],
                  shade, .065)
        self.light(name + "-facet-seams", shade, .58 * strength * extent *
                   (seams * block + .64 * bell(path, 1.0, 1.05)))
        return path, block


def tide(p):
    path = R - (186 + 14 * np.sin(2 * T - .2) + 5 * np.sin(5 * T))
    weight = sector(57, 67) * smooth(Y, 235, 293)
    p.light("Wet-seat", "#07171D", .67 * weight * bell(path, 19, 5))
    p.channel("Surf-fold", path, 10.4, weight, 55, U, V, "#D2C8B0")
    p.drops("Saltwater-beads", [(404, 277, 10, 13), (415, 260, 5, 6), (382, 297, 5, 8),
                              (393, 248, 2.8, 4), (406, 310, 4, 4)], "#D9E5E3")


def reef(p):
    light = .37 + .62 * sector(12, 72)
    p.light("Pressure-gasket", "#020D13", .95 * bell(R, 214, 7.8))
    p.bend("Pressure-port-cyan-collar", -33 * U, -33 * V, .90 * bell(R, 191, 9.0),
           (.64, 1.06, 1.12), "#16879D", .19)
    p.light("Port-inner-lip", "#79C8CC", .66 * light * bell(R, 180, 1.6))
    p.light("Port-outer-bevel", "#3C8596", .75 * light * bell(R, 204, 2.1))
    p.drops("Trapped-bubbles", [(374, 105, 12, 12), (391, 126, 7.0, 7), (362, 135, 6, 5),
                              (382, 144, 3.3, 3.5), (353, 112, 3, 3)], "#ADF4F6")


def koi(p):
    xx, yy = X - 375, (Y - 366) * 1.33
    radial = np.hypot(xx, yy)
    rx, ry = xx / np.maximum(radial, 1), yy / np.maximum(radial, 1)
    weight = smooth(R, 115, 180) * smooth(Y, 252, 304) * smooth(X, 225, 306)
    for i, (r, w) in enumerate(((44, 4.9), (69, 4.2), (95, 3.2)), 1):
        p.channel(f"Pond-ring-{i}", radial - r - 2 * np.sin(X / 13), w, weight, 30, rx, ry, "#D5BE85")


def salt(p):
    local = .25 + .75 * np.maximum(sector(93, 59), sector(-32, 31) * .83)
    path, block = p.facets("Salt-cut-edge", 10, 17, 64, 179, 36, local, .97, "#ECCAD2")
    fine, soft = grain(5)
    visible = (fine > .82) * smooth(soft, .482, .519)
    p.light("Salt-crust", "#E4CDD1", .31 * visible * local * (block * .7 + bell(path, 5, 6)))


def aurora(p):
    weight = sector(-34, 48) * smooth(X, 324, 367)
    edge = 191 + 10 * np.sin(2 * T + .6) + 5 * np.sin(5 * T + .7)
    d = R - edge
    p.bend("Folded-sky-transmission", -44 * U, -44 * V, .86 * weight * bell(d, 8, 9),
           (.66, 1.22, .89), "#5CEAAA", .14)
    p.light("Interference-green", "#93FFD0", .67 * weight * bell(d, 0, 1.75))
    p.light("Interference-violet", "#AC8DE3", .50 * weight * bell(d, 5.9, 1.5))
    p.light("Coating-return", "#64D8BF", .54 * weight * bell(d, 17 + 3 * np.sin(4 * T), 2.4))


def thunder(p):
    shear, trail, glint = (np.zeros_like(X) for _ in range(3))
    streaks = [(83, 106, 48, .21, 2.5, .82), (53, 203, 42, .31, 2.0, .67),
               (100, 302, 19, .20, 1.2, .49), (369, 119, 33, .26, 1.5, .39),
               (405, 195, 57, .20, 2.7, .49), (407, 291, 24, .17, 1.7, .43)]
    for x, top, length, slope, width, light in streaks:
        t = np.clip((Y - top) / length, 0, 1)
        distance = X - x - length * slope * t - np.sin(np.pi * t) * width * 1.12
        wet = light * smooth(t, 0, .32) * (1 - smooth(t, .87, 1))
        extent = width * (.37 + .63 * t)
        profile = wet * bell(distance, 0, extent)
        shear += profile * np.tanh(distance / extent) * 12
        trail = np.maximum(trail, profile)
        glint = np.maximum(glint, wet * bell(distance, -extent * .72, .65))
    p.bend("Short-windblown-rain-traces", shear, shear * -.40, trail, 1.21)
    p.light("Lightning-catchlights", "#D1DADF", glint * .24)
    p.drops("Backlit-windward-droplets",
            [(93, 151, 3, 5.6), (80, 156, 2.1, 3.1), (68, 244, 4.2, 6.4),
             (44, 233, 2.0, 2.9), (55, 269, 2.5, 3.1), (103, 322, 2.7, 4.7),
             (117, 350, 3.2, 3.5), (78, 329, 2.3, 2.8)], "#E1E1DA", .73)
    p.drops("Shadow-side-droplets",
            [(420, 251, 4.0, 5.4), (405, 242, 2.1, 3.2), (416, 315, 3.2, 4.2),
             (378, 152, 2.9, 3.8), (385, 177, 2.2, 3.0), (391, 333, 2.5, 3.2)],
            "#BECBD4", .48)


def ember(p):
    fine, soft = grain(9)
    path = R - (155 + 16 * np.sin(T * 3 + 1.1) + 10 * np.cos(T * 6))
    weight = (.72 * sector(109, 45) + .39 * sector(198, 33)) * smooth(path + 80 * (soft - .5), -9, 46)
    p.bend("Smoked-amber-glass", 16 * U, 15 * V, weight, (.87, .40, .30), "#4F2116", .20)
    p.light("Soot-accumulation", "#100A08", weight * (.54 + .40 * fine))
    p.light("Settled-cinder-dust", "#D28955", .37 * (fine > .92) * weight * bell(path, 34, 17))
    p.light("Amber-edge", "#CB6838", .65 * sector(113, 46) * bell(R, 213 + 5 * np.sin(5 * T), 2.25))


def copper(p):
    p.dome("Hanging-leaf-bead", 390, 286, 31, 65, 24, .73, "#F9C27F", 1)
    p.drops("Decanted-beads", [(363, 337, 8, 12), (359, 356, 4, 6),
                              (389, 219, 5, 6), (375, 226, 3, 4)], "#FBCAA0")


def canyon(p):
    sectors = sector(13, 31) + .57 * sector(139, 22) + .46 * sector(-133, 15)
    p.facets("Cut-canyon-prisms", 7, 15, 38, 158, 48, sectors, 1, "#F4BE8C")
    p.light("Copper-seat-below-cut", "#371710", .19 * sectors * bell(R, 214, 13))


def lighthouse(p):
    weight = sector(142, 37) * smooth(R, 126, 154)
    for i, r in enumerate((157, 177, 198), 1):
        d = R - r - 4 * np.sin(2 * T)
        groove = smooth(d, -1.0, 1.7) * (1 - smooth(d, 11.0, 15.0))
        travel = -26 + d * 2.2
        p.bend(f"Stepped-lens-{i}", U * travel + 8, V * travel, .91 * weight * groove,
               (1.26, 1.15, .93), "#D9B77D", .045)
        p.light(f"Lens-step-shadow-{i}", "#041219", .68 * weight * bell(d, 13, 1.9))
        p.light(f"Lens-step-ridge-{i}", "#E5CE9A", .63 * weight * bell(d, 0, 1.25))


def ferry(p):
    fine, soft = grain(13)
    x, y = X - 215, Y - 211
    ellipse = np.hypot((x + y * .26) / 167, (y - x * .18) / 144)
    boundary = ellipse + .020 * np.sin(Y / 15) + .016 * np.cos(X / 18)
    haze = smooth(boundary + .55 * (soft - .5), .91, 1.18)
    weight = haze * (.73 + .23 * sector(67, 69))
    bloom = np.asarray(p.scene.filter(ImageFilter.GaussianBlur(9)), dtype=float)[..., :3] / 255
    p.put("Condensation-glow", bloom * np.array((.97, .91, .82)) + color("#8FA9B0") * .17,
          weight * .85)
    p.light("Misted-pore-texture", "#B8C3BE",
            weight * (.10 + .16 * smooth(soft, .480, .530) + .077 * (fine > .80)))
    p.light("Wipe-moisture-bank", "#B8C1BB",
            .52 * bell(boundary, 1.015, .022) * (.26 + .74 * sector(65, 60)))
    p.drops("Cabin-window-condensation", [(352, 385, 6, 11), (337, 394, 3, 7), (331, 412, 4, 7),
                                          (365, 370, 4, 6), (91, 129, 5, 7)], "#DDD2A9")


def fern(p):
    p.dome("Vein-magnifying-bulge", 367, 309, 58, 35, -43, .66, "#E5EDAA", .97)
    p.drops("Frond-bead-pair", [(348, 367, 6, 8), (338, 382, 4, 5)], "#D2E8A4")


def basalt(p):
    angle = (T + np.deg2rad(16)) % (np.pi / 4) - np.pi / 8
    shoulder = R * (.33 + .67 * np.cos(angle)) - 195 + .70 * np.sin(T * 8)
    surf = .16 + .84 * np.maximum(sector(135, 39), .60 * sector(188, 27))
    recess = smooth(shoulder, -.5, 4.8) * (1 - smooth(R, 217, 229))
    return_light = smooth(shoulder, 0, 2) * (1 - smooth(shoulder, 11, 17))
    p.light("Smoked-glass-recess", "#050709", recess * (.68 - .22 * surf))
    travel = -7 - smooth(shoulder, 0, 13) * 5
    p.bend("Surf-return-in-cut-bevel", travel * U, travel * V, .82 * surf * return_light,
           (.88, .92, .95))
    p.light("Lower-seat-contact-shadow", "#0A0C0D", .56 * bell(shoulder, 11.6, 2.5) * surf)
    p.light("Grazing-wet-edge", "#ADB9BD", .32 * surf * bell(shoulder, 1.1, 1.0))
    p.light("Machined-dark-edge", "#526069", .34 * sector(229, 30) * bell(R, 225, 1.3))


def understory(p):
    for i, (x, slope, top, bottom, width) in enumerate(
            [(361, -.31, 178, 427, 7.3), (402, -.27, 217, 427, 4.0),
             (326, -.18, 319, 438, 4.3), (105, -.31, 280, 414, 4.7)], 1):
        path = X - (x + slope * (Y - 280) + 6 * np.sin(Y / 25 + i) + 1.6 * np.cos(Y / 8.5))
        weight = smooth(Y, top, top + 35) * (1 - smooth(Y, bottom - 33, bottom)) * smooth(R, 105, 153)
        p.channel(f"Creek-glass-stream-{i}", path, width, weight, 50, 1, .65, "#C0B27D")
    p.drops("Creek-bead-ends", [(288, 410, 4.5, 7), (322, 414, 6, 10), (71, 382, 5, 7)], "#CFC4A2")


def ice(p):
    for i, (slope, y, x, end) in enumerate(((.57, 374, 302, 160), (-.94, 419, 262, 182),
                                             (.11, 427, 284, 114), (.77, 331, 387, 81)), 1):
        delta = Y - y + (X - x) * slope
        weight = smooth(X, x, x + 31) * (1 - smooth(X, x + end - 35, x + end)) * smooth(R, 112, 169)
        profile = smooth(delta, -1, 3) * (1 - smooth(delta, 15, 24))
        p.bend(f"Clear-ice-plate-{i}", -14 + 1.2 * delta, 17 - delta, .89 * weight * profile,
               (.93, 1.16, 1.25), "#81BDD4", .07)
        p.light(f"Ice-ridge-{i}", "#A7D3E1", .68 * weight * bell(delta, 1, 1.85))
        p.light(f"Ice-interface-depth-{i}", "#16384B", .71 * weight * bell(delta, 6, 2.3))


def orbital(p):
    light = sector(88, 43)
    p.light("Viewing-port-dark-collar", "#050710", .94 * smooth(R, 197, 203) * (1 - smooth(R, 218, 224)))
    p.bend("Airglow-reflected-at-port", -41 * U, -41 * V, .90 * light * bell(R, 191, 4.6),
           (.78, .96, 1.37), "#3D8DDE", .13)
    p.light("Cool-inner-coating-edge", "#82B3FF", .72 * light * bell(R, 196, 1.35))
    p.light("Warm-coating-return", "#B47B75", .46 * sector(133, 19) * bell(R, 202, 1.15))
    p.light("Upper-port-seat", "#516177", .42 * sector(-109, 54) * bell(R, 213, 1.2))


def moth(p):
    p.dome("Off-axis-wing-macro-dome", 362, 298, 70, 77, -26, .53, "#D0C299", .92)
    p.light("Inward-dome-reflection", "#9EA081", .34 * sector(18, 37) * bell(R, 200, 3.6))


RECIPES = {
    "02": ("Tidal meniscus", tide),
    "03": ("Recessed pressure port", reef),
    "04": ("Elliptical pond ripples", koi),
    "05": ("Salt-cut mineral facets", salt),
    "07": ("Iridescent coating fold", aurora),
    "08": ("Wind-driven rain droplets", thunder),
    "09": ("Smoked amber deposit", ember),
    "10": ("Hanging leaf bead", copper),
    "11": ("Discontinuous canyon prisms", canyon),
    "12": ("Stepped lighthouse lens", lighthouse),
    "13": ("Hand-wiped cabin window", ferry),
    "14": ("Vein magnifying bulge", fern),
    "15": ("Sea-worn smoked bevel", basalt),
    "16": ("Creek-lit glass streams", understory),
    "17": ("Transparent ice plates", ice),
    "19": ("Atmospheric viewing port", orbital),
    "20": ("Wing macro dome", moth),
}
