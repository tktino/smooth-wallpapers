"""Writes live.json: Diwali: a big rangoli of colored powder before a carved door, with clay lamps and marigolds. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.775), (0, 3.0, 10.5), 0, 62, 205, 128)
FLOOR, POWDER, CLAY, DOOR, GOLD, FRAME, FLOWER, LEAF, STEP, POT = range(10)
RZ, RR = 2.35, 1.36
DIYAS = [(1.60 * math.sin(i * 0.5236), RZ + 1.60 * math.cos(i * 0.5236)) for i in range(12)]
SILL = [(-1.35, -0.35), (-0.45, -0.35), (0.45, -0.35), (1.35, -0.35), (-2.2, -0.35), (2.2, -0.35)]


def parts(x, y, z):
    yield y, FLOOR
    q = np.hypot(x, z - RZ)
    yield np.maximum(q - RR - 0.03, np.abs(y - 0.010) - 0.014 - 0.006 * chance(np.floor(x * 40), np.floor(z * 40))), POWDER
    c = None
    for a, b in DIYAS:
        s = np.hypot(x - a, z - b)
        e = np.maximum(turned(s, y, [(0, 0.08), (0.03, 0.13), (0.08, 0.155), (0.09, 0.155)]), -np.maximum(s - 0.130, 0.06 - y))
        c = e if c is None else np.minimum(c, e)
    for a, b in SILL:
        s = np.hypot(x - a, z - b)
        c = np.minimum(c, np.maximum(turned(s, y - 0.30, [(0, 0.07), (0.03, 0.11), (0.08, 0.13), (0.09, 0.13)]), -np.maximum(s - 0.108, 0.35 - y)))
    yield c, CLAY
    yield np.minimum(box(x, y - 0.15, z + 0.75, 4.2, 0.15, 0.62, 0.015), box(x, y - 0.07, z + 0.35, 4.6, 0.07, 0.62, 0.015)), STEP
    # two carved leaves in a deep frame
    s = np.abs(x)
    yield box(s - 0.63, y - 1.55, z + 1.52, 0.61, 1.27, 0.05, 0.005), DOOR
    fr = np.minimum(np.maximum(box(x, y - 1.75, z + 1.40, 1.72, 1.50, 0.16, 0.01), -box(x, y - 1.35, z + 1.4, 1.26, 1.50, 1.0)), box(x, y - 3.05, z + 1.30, 1.92, 0.12, 0.30, 0.02))
    fr = np.minimum(fr, turned(np.hypot(s - 1.50, z + 1.12), y - 0.30, [(0, 0.20), (0.10, 0.21), (0.18, 0.12), (0.40, 0.15), (0.60, 0.11), (2.0, 0.10), (2.2, 0.15), (2.35, 0.12), (2.50, 0.20), (2.60, 0.21)]))
    yield fr, FRAME
    # brass bosses and rings
    U = np.abs(s - 0.63)
    k = np.round(np.clip((y - 0.50) / 0.42, 0, 5))
    b = ball(U - 0.46, y - 0.50 - 0.42 * k, z + 1.46, 0.045, 0.045, 0.045)
    b = np.minimum(b, np.minimum(ball(s - 0.20, y - 1.55, z + 1.44, 0.075, 0.075, 0.05), np.hypot(np.hypot(s - 0.20, y - 1.43) - 0.105, z + 1.40) - 0.017))
    yield b, GOLD
    # garland over the door: marigolds and mango leaves
    d, l = None, None
    for i in range(4):
        a = -1.26 + 0.84 * i
        t = np.clip((x - a) / 0.42, -1, 1)
        yy = 2.86 - 0.24 * (1 - t * t)
        e = np.maximum(np.hypot((y - yy) / np.sqrt(1 + (1.14 * t) ** 2), z + 1.12) - 0.052 - 0.014 * np.sin(x * 56), np.abs(x - a) - 0.43)
        d = e if d is None else np.minimum(d, e)
    for a, h in ((1.68, 1.15), (0.84, 0.42), (0.0, 0.34)):
        d = np.minimum(d, np.maximum(np.hypot(s - a, z + 1.02) - 0.055 - 0.014 * np.sin(y * 56), np.maximum(y - 2.86, 2.86 - h - y)))
    k = np.clip(np.round(x / 0.21), -7, 7)
    f = x - k * 0.21
    u = np.clip((2.88 - y) / 0.42, 0, 1)
    l = np.maximum(np.maximum(np.abs(f) - 0.070 * np.sin(np.pi * np.clip(0.12 + 0.86 * u, 0, 1)), np.abs(z + 1.18 - 0.04 * u) - 0.012), np.maximum(y - 2.88, 2.46 - y)) * 0.7
    yield d * 0.7, FLOWER
    yield l, LEAF
    # brass pots with flowers on the step
    p, h = None, None
    for a in (-2.35, 2.35):
        q = np.hypot(x - a, z + 0.72)
        e = turned(q, y - 0.30, [(0, 0.16), (0.05, 0.20), (0.18, 0.31), (0.32, 0.27), (0.42, 0.15), (0.48, 0.14), (0.54, 0.22), (0.56, 0.22)])
        p = e if p is None else np.minimum(p, e)
        for j in range(8):
            g = j * 2.4
            e = ball(x - a - 0.19 * math.cos(g) * (j > 0), y - 0.98 - 0.12 * (j < 3), z + 0.72 - 0.17 * math.sin(g) * (j > 0), 0.115) - 0.018 * np.sin(x * 60) * np.sin(y * 60)
            h = e if h is None else np.minimum(h, e)
    yield p, POT
    yield np.minimum(h * 0.8, 9), FLOWER


def powder(X, Z):
    """The colors of the rangoli: rings of petals, each petal shaded from its heart to its rim, outlined in white."""
    r, a = np.hypot(X, Z), np.arctan2(X, Z)
    col = np.broadcast_to(rgb("#5A1E5E"), (len(X), 3)).copy()
    white = np.zeros(len(X), bool)
    rings = [(16, 1.62, 1.06, 0.5, "#F0407A", "#FFB0C0"), (16, 1.36, 0.86, 0.0, "#FF9A1E", "#FFE080"), (12, 1.10, 0.60, 0.5, "#1E9A8A", "#9AF0D0"), (12, 0.86, 0.42, 0.0, "#6A3AC8", "#C8A8FF"), (8, 0.62, 0.16, 0.5, "#E82A3A", "#FFC048"), (8, 0.36, 0.0, 0.0, "#FFD02A", "#FFF8D0")]
    for n_, out, inn, tw, dark, light in rings:
        w = 6.28319 / n_
        f = (a - (np.round(a / w - tw) + tw) * w) / (w / 2)
        t = np.clip((r - inn) / (out - inn), 0, 1)
        half = np.clip(np.sin(np.pi * t ** 0.75), 0, 1) ** 0.62 * 1.08
        on = (r > inn) & (r < out) & (np.abs(f) < half)
        edge = on & ((half - np.abs(f)) * r * w / 2 < 0.024) & (r > 0.30)
        heart = np.hypot(f * r * w / 2, r - inn - (out - inn) * 0.52) < (out - inn) * 0.13
        c = mix(rgb(light), rgb(dark), np.clip(t * 1.15, 0, 1))
        col = np.where(on[:, None], np.where((heart & (inn > 0.3))[:, None], rgb("#FFFFFF"), c), col)
        white = np.where(on, edge, white)
    dots = np.hypot(r - 1.545, (np.modf(np.abs(a / 6.28319 * 32 + 64.0))[0] - 0.5) * r * 0.196) < 0.034
    return np.where((white | dots)[:, None], rgb("#FFFAF0"), col)


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#9A5A4A", "#FFFFFF", "#C8643A", "#6A3420", "#F4C050", "#7A4024", "#FFA41E", "#4E9A44", "#B8705A", "#F0B848")])[m].copy()
    f = m == FLOOR
    i, j = np.floor(x / 0.9 + 0.5), np.floor(z / 0.9)
    u, v = np.modf(np.abs(x / 0.9 + 40.5))[0], np.modf(np.abs(z / 0.9 + 40))[0]
    base = np.where(f[:, None], base * (0.74 + 0.22 * chance(i, j) + 0.25 * rough(x * 3, z * 3))[:, None] * np.where((np.minimum(u, 1 - u) < 0.018) | (np.minimum(v, 1 - v) < 0.024), 0.6, 1)[:, None], base)
    w = m == POWDER
    base = np.where(w[:, None], powder(x * 1.62 / RR, (z - RZ) * 1.62 / RR) * (0.86 + 0.26 * chance(np.floor(x * 44), np.floor(z * 44)))[:, None], base)
    d = m == DOOR
    s = np.abs(np.abs(x) - 0.63)
    pv = np.modf(np.abs(y - 0.29) / 0.42)[0] - 0.5
    q = np.maximum(np.abs(s) / 0.62, np.abs(pv) * 0.68)
    wood = (0.62 + 0.75 * rough(x * 12, y * 1.6, z, 3))[:, None]
    r, a = np.hypot(s / 0.42 if False else np.abs(np.abs(x) - 0.63) / 0.42, pv), np.arctan2(pv, (np.abs(x) - 0.63) / 0.42)
    flower = (r < 0.30 * (0.60 + 0.40 * np.abs(np.cos(a * 4)))) & (r > 0.07) | (np.abs(r - 0.38) < 0.028)
    line = (np.abs(pv) > 0.46) | (s > 0.545)
    base = np.where(d[:, None], np.where((flower | line)[:, None], rgb("#B06A34"), rgb("#7A3E22")) * wood, base)
    k = m == FRAME
    carve = np.abs(np.abs(np.modf(np.abs(x + 9) / 0.16)[0] - 0.5) + np.abs(np.modf(np.abs(y) / 0.16)[0] - 0.5) - 0.32) < 0.08
    base = np.where(k[:, None], np.where((carve & (np.abs(n[:, 2]) > 0.6))[:, None], rgb("#C07A3E"), base) * (0.75 + 0.5 * rough(x * 8, y * 2, z * 8, 3))[:, None], base)
    g = m == FLOWER
    base = np.where(g[:, None], np.where((np.modf(np.abs(x * 4.2 + y * 4.2 + 40))[0] < 0.5)[:, None], rgb("#FF9420"), rgb("#FFCC30")) * (0.75 + 0.45 * rough(x * 26, y * 26, z * 26, 2))[:, None], base)
    t = m == STEP
    base = np.where(t[:, None], base * (0.8 + 0.35 * rough(x * 3, y * 3, z * 3))[:, None], base)
    hem = t & (n[:, 2] > 0.6) & (np.abs(np.modf(np.abs(x + 9) / 0.22)[0] - 0.5) * 0.44 + np.abs(np.modf(np.abs(y + 0.0) / 0.15)[0] - 0.5) * 0.15 < 0.10)
    base = np.where(hem[:, None], rgb("#FFF0DC"), base)
    return dict(base=base, metal=((m == GOLD) | (m == POT)) * 0.9, gloss=d * 0.35 + f * 0.25 + k * 0.3, emit=np.where(w[:, None], 0, 0))


sky = fade([(0, "#8A5060"), (0.5, "#4A3468"), (1, "#241E48")])
lamps = [((a, 0.26, b), "#FFB050", 0.52) for a, b in DIYAS] + [((a, 0.56, b), "#FFB050", 0.55) for a, b in SILL[:4]] + [((0, 3.4, 4.2), "#FFC890", 1.9)]
scene = Scene(parts, surface, [((-8, -0.02, -2), (8, 0.17, 8.5)), ((-4.7, 0, -1.7), (4.7, 0.48, 0.05)), ((-2.0, 0.2, -1.7), (2.0, 3.3, -0.8)), ((-2.8, 0.2, -1.2), (2.8, 1.4, -0.3))], sky, sun=(-0.3, 0.75, 0.55), warm="#C8B0E8", bright=0.42, cool="#7A6AB8", dim=0.66, lamps=lamps, steps=125)
WALL = "#241A44"


def back(o, d):
    b = (-1.72 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    glow = np.exp(-(x / 3.0) ** 2 - ((y - 0.8) / 1.4) ** 2)
    c = mix(rgb("#3E2A5C"), rgb("#E08A5A"), glow * 0.85) * (0.85 + 0.25 * rough(x * 2, y * 2))[:, None]
    # painted plants on both sides of the door
    X = np.abs(x) - 2.55
    stem = (np.abs(X - 0.05 * np.sin(y * 5)) < 0.022) & (y < 2.3)
    k = np.round((y - 0.5) / 0.32)
    fy = y - 0.5 - k * 0.32
    leaf = (np.hypot((np.abs(X) - 0.19) / 0.15, (fy - 0.30 * (np.abs(X) - 0.1)) / 0.06) < 1) & (y < 2.2) & (y > 0.4)
    bloom = np.hypot(X, y - 2.36) < 0.20 * (0.7 + 0.3 * np.abs(np.cos(np.arctan2(y - 2.36, X) * 4)))
    c = np.where((stem | leaf | bloom)[:, None], np.minimum(c * 1.9 + 0.03, 1), c)
    # a string of small lights
    sag = 2.62 + 0.20 * ((np.modf(np.abs(x + 8.4) / 1.4)[0] - 0.5) * 2) ** 2
    bulb = np.hypot((np.modf(np.abs(x + 9) / 0.20)[0] - 0.5) * 0.20, y - sag) < 0.038
    hue = np.floor(np.abs(x + 9) / 0.20).astype(int) % 4
    c = np.where((bulb & (np.abs(x) > 1.95))[:, None], np.stack([rgb("#FFE070"), rgb("#FF8AA0"), rgb("#8AE0FF"), rgb("#A8F0A0")])[hue] * 1.1, c)
    return mix(c, np.broadcast_to(rgb(WALL), c.shape), step(2.7, 3.35, y)), np.ones(len(x), bool)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 24, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = Sheet([(pic, mask), (pic[-150:-20, 130:356], mask[-150:-20, 130:356])], 90, keep=(WALL, "#FFFAF0"))
rows_ = sheet.rows(pic, mask)
rows_[0] = SIGNS[len(sheet.pal) - 2] * W
layers = shot.cut(sheet, rows_, 0.4)
fire = []
for i, (a, h, b) in enumerate([(a, 0.07, b) for a, b in DIYAS] + [(a, 0.37, b) for a, b in SILL[1:3]]):
    x, y = shot.spot(a, h, b)
    if abs(x) < 200:
        fire.append((x, y, i))
flames = []
for group in range(4):                                           # lamps that share a flame picture: four pictures for every group
    from paint import tongue
    mine = [f_ for f_ in fire if f_[2] % 4 == group]
    x0, y0 = min(f_[0] for f_ in mine) - 12, min(f_[1] for f_ in mine) - 24
    c_ = shot.cell * 0.6
    gw, gh = int((max(f_[0] for f_ in mine) + 12 - x0) / c_) + 1, int((max(f_[1] for f_ in mine) + 2 - y0) / c_) + 1
    for x, y, i in mine:
        pass
    for x, y, i in mine:
        flames += burning(shot.at, (round(x, 1), round(y, 1)), c_, 0.72, i * 0.29 % 1, 0.6, 1.0) if len(flames) < 40 else []
bits = [pixels(["x"], {"x": "#FFD890"}, shot.cell, 0.7, shot.at, (round(-105 + 210 * float(chance(i, 4.0)), 1), 60), moves=[move("y", 24, 0, -230, phase=i / 8, ease="line"), move("alpha", 24, 0, 0.9, 0.4, 0.9, 0, phase=i / 8), move("x", 8, -5, 5, -5, phase=i * 0.37 % 1)]) for i in range(8)]
write(__file__, [path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.4, shot.at), *layers, *halo(shot.at, [(x, y - 6, 34) for x, y, _ in fire if abs(x) < 130], "#FFB45A", 0.30, every=3, depth=0.55, levels=3), *flames, *bits, shot.under("#5A3438")], [WALL, WALL], [0, 1], L, still=3)
