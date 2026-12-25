"""Writes live.json: Neilah, the last prayer of Yom Kippur: the ark stands open, everything is white, and the sun goes down. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.80), (0, 1.55, 6), 0, 98, 234, 110)
FLOOR, STONE, GOLD, WOOD, VELVET, SILVER, CURTAIN, INSIDE, PAPER, RUG, SHAWL, HORN, CUP = range(13)          # metres
SCROLLS = [(0.0, 0.60, 0.02, 1.0, 0), (-0.42, 0.60, -0.16, 0.90, 1), (0.42, 0.60, -0.16, 0.90, 2), (-0.80, 0.60, -0.10, 0.80, 3), (0.80, 0.60, -0.10, 0.80, 4)]
CLOTH = ["#F6F2EA", "#F2ECE2", "#F6F0E8", "#EEE8E0", "#F2ECE4"]


def crown(r, a, y):
    """A silver crown: a band, six arches that bow to the middle, a small ball."""
    d = np.maximum(np.abs(r - 0.125 - 0.10 * np.clip(y, 0, 0.05)) - 0.010, np.abs(y - 0.03) - 0.03)
    w = 6.28319 / 6
    f = (a - np.round(a / w) * w) * np.maximum(r, 0.02)
    t = np.clip((y - 0.05) / 0.20, 0, 1)
    way = 0.130 + 0.055 * np.sin(t * 3.14159 * 0.80) - 0.115 * t ** 2.2
    d = np.minimum(d, np.maximum(np.hypot(r - way, f) - 0.013, np.abs(y - 0.15) - 0.115) * 0.7)
    d = np.minimum(d, np.maximum(np.hypot(f, r - 0.135) - 0.030 + (y - 0.06) * 0.40, np.abs(y - 0.09) - 0.045) * 0.7)
    return np.minimum(d, turned(r, y, [(0.225, 0.02), (0.24, 0.05), (0.262, 0.022), (0.285, 0.040), (0.31, 0.030), (0.335, 0.006)]))


def finial(r, a, y):
    """A rimon: a small tower with bells."""
    d = turned(r, y, [(0, 0.022), (0.05, 0.024), (0.07, 0.046), (0.11, 0.054), (0.15, 0.040), (0.17, 0.026), (0.19, 0.036), (0.225, 0.034), (0.25, 0.014), (0.29, 0.006)])
    w = 6.28319 / 6
    f = (a - np.round(a / w) * w) * r
    return np.minimum(d, ball(f, y - 0.075, r - 0.062, 0.013))


def parts(x, y, z):
    s = np.abs(x)
    yield y, FLOOR
    # before the steps a table with a white cloth, a prayer shawl, a ram's horn and a memorial light
    yield box(x, y - 0.27, z - 1.55, 0.62, 0.27, 0.24, 0.02) - 0.006 * np.sin(x * 38) * np.clip(0.5 - y, 0, 0.5), RUG
    yield np.maximum(box(x + 0.22, y - 0.560, z - 1.60, 0.27, 0.022, 0.15, 0.012), -9), SHAWL
    h, prev = None, None
    for i in range(12):
        g = i / 11
        q = (-0.08 + 0.46 * g, 0.590 + 0.02 * g + 0.17 * np.clip(g - 0.52, 0, 1) ** 1.4 * 1.9, 1.64 + 0.05 * math.sin(g * 5))
        if prev:
            e = stick(x, y, z, prev, q, 0.012 + 0.026 * (i - 1) / 11, 0.012 + 0.026 * g)
            h = e if h is None else np.minimum(h, e)
        prev = q
    yield h, HORN
    yield np.maximum(np.hypot(x - 0.47, z - 1.50) - 0.040, np.abs(y - 0.60) - 0.055), CUP
    for k in range(3):                                           # steps
        yield box(x, y - 0.06 - k * 0.12, z - 0.62 + k * 0.17, 1.55 - k * 0.10, 0.06, 0.46, 0.008), STONE
    # the ark: a base with panels, columns, a beam, an arched top
    yield np.maximum(box(x, y - 0.46, z + 0.10, 1.12, 0.12, 0.36, 0.01), -9), WOOD
    yield box(x, y - 1.05, z + 0.46, 1.10, 0.60, 0.03), INSIDE
    yield box(s - 1.08, y - 1.05, z + 0.12, 0.04, 0.55, 0.34), WOOD
    r = np.hypot(s - 1.18, z - 0.26)
    a = np.arctan2(z - 0.26, s - 1.18)
    yield turned(r, y - 0.36, [(0, 0.115), (0.05, 0.115), (0.07, 0.085), (0.10, 0.10), (0.13, 0.072), (0.7, 0.066), (1.10, 0.058)]) - 0.004 * np.cos(a * 14), STONE
    yield turned(r, y - 0.36, [(1.08, 0.062), (1.11, 0.072), (1.20, 0.098), (1.25, 0.115), (1.28, 0.10)]) - 0.006 * np.cos(a * 8), GOLD
    yield box(s - 1.18, y - 1.665, z - 0.24, 0.125, 0.025, 0.125, 0.005), STONE
    yield box(x, y - 1.745, z - 0.05, 1.33, 0.055, 0.36, 0.01), WOOD
    yield np.minimum(box(x, y - 1.815, z - 0.07, 1.38, 0.018, 0.38, 0.005), box(x, y - 1.70, z - 0.33, 1.33, 0.010, 0.09, 0.003)), GOLD
    q = np.hypot(x, (y - 1.83) * 1.45)
    yield np.maximum(np.maximum(q - 0.72, np.abs(z - 0.16) - 0.10), 1.83 - y) * 0.8, WOOD
    yield np.maximum(np.maximum(np.abs(q - 0.72) - 0.030, np.abs(z - 0.18) - 0.13), 1.83 - y) * 0.65, GOLD
    # the two tablets, with lines instead of words
    t = np.maximum(np.abs(np.abs(x) - 0.105) - 0.098, np.where(y > 2.12, np.hypot(np.abs(x) - 0.105, y - 2.12) - 0.098, 1.89 - y))
    yield np.maximum(t, np.abs(z - 0.27) - 0.03), PAPER
    yield turned(np.hypot(s - 1.18, z - 0.10), y - 1.83, [(0, 0.05), (0.03, 0.06), (0.06, 0.03), (0.12, 0.075), (0.19, 0.06), (0.24, 0.02), (0.28, 0.012)]), GOLD
    # the curtain, drawn to both sides
    k = np.clip((1.70 - y) / 1.1, 0, 1)
    edge = 0.99 - 0.12 * np.sin(np.clip(k * 1.25, 0, 1) * 3.14159) ** 1.0 + 0.06 * k
    fold = 0.028 * np.sin(x * 62 + np.sin(y * 3) * 1.5)
    yield np.maximum(np.maximum(np.abs(z - 0.28 - fold) - 0.018, np.maximum(edge - 0.10 - s, s - 1.10)), np.maximum(y - 1.70, 0.60 - y)) * 0.55, CURTAIN
    f = np.modf(np.abs(x) / 0.30)[0] - 0.5
    val = np.maximum(np.maximum(np.abs(z - 0.31 - 0.012 * np.sin(x * 50)) - 0.012, s - 1.08), np.maximum(y - 1.70, 1.60 - 0.055 * np.sqrt(np.clip(1 - (f * 2) ** 2, 0, 1)) - y))
    yield val * 0.6, CURTAIN
    # the scrolls
    for cx, cy, cz, size, k in SCROLLS:
        X, Y, Z = (x - cx) / size, (y - cy) / size, (z - cz) / size
        S = np.abs(X)
        wave = 0.006 * np.sin(X * 60) * np.clip(0.5 - Y, 0, 0.5) * 2
        body = np.sqrt(np.maximum(S - 0.085, 0) ** 2 + Z * Z) - 0.105 - 0.016 * np.clip(0.55 - Y, 0, 1) - wave
        yield np.maximum(body, np.abs(Y - 0.34) - 0.31) * 0.8 * size, (VELVET + 0 * k)
        yield np.minimum(tube(np.hypot(S - 0.085, Z), Y - 0.02, 0.030, 0.04), tube(np.hypot(S - 0.085, Z), Y - 0.70, 0.020, 0.06)) * size, WOOD
        if k == 0:
            yield crown(np.hypot(X * 0.86, Z), np.arctan2(Z, X * 0.86), Y - 0.66) * size * 0.9, SILVER
        else:
            yield finial(np.hypot(S - 0.085, Z), np.arctan2(Z, S - 0.085), Y - 0.66) * size, SILVER
        # breastplate on its chain, and the pointer beside it
        F_ = Z - 0.112
        plate = np.maximum(np.maximum(S - 0.070, np.where(Y > 0.44, np.hypot(S, (Y - 0.44) * 1.3) - 0.070, 0.33 - Y)), np.abs(F_) - 0.014)
        yield plate * size * 0.9, SILVER
        yield np.minimum(stick(S, Y, F_, (0.050, 0.47, 0.0), (0.085, 0.655, -0.03), 0.005), np.minimum(stick(X, Y, F_, (0.105, 0.60, 0.0), (0.112, 0.30, 0.004), 0.004), stick(X, Y, F_, (0.112, 0.30, 0.004), (0.113, 0.17, 0.004), 0.009, 0.005))) * size, SILVER


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B89878", "#EFE4D2", "#EDB548", "#8A4E2A", "#1E3FA0", "#E6EAF4", "#F4F0EA", "#5A4A5A", "#F6ECD4", "#E8E4EC", "#F8F6F2", "#8A6A48", "#F0E8D8")])[m].copy()
    emit = np.zeros((len(p), 3), F)
    f = m == FLOOR
    i, j = np.floor(x / 0.5), np.floor(z / 0.5)
    u, v = np.modf(np.abs(x) / 0.5)[0] - 0.5, np.modf(np.abs(z + 20) / 0.5)[0] - 0.5
    tile_ = np.where(((np.floor(x / 0.5) + np.floor(z / 0.5)) % 2 == 0)[:, None], rgb("#E8D8BC"), rgb("#8A6A5E")) * (0.85 + 0.2 * rough(x * 3, z * 3, 1.0))[:, None]
    base = np.where(f[:, None], np.where((np.maximum(np.abs(u), np.abs(v)) > 0.475)[:, None], rgb("#5A4038"), tile_), base)
    q = m == SHAWL
    base = np.where((q & (np.abs(np.modf(np.abs(x + 9) / 0.075)[0] - 0.5) < 0.17) & (np.abs(x + 0.22) > 0.10))[:, None], rgb("#2A3A78"), base)
    q = m == HORN
    base = np.where(q[:, None], mix(rgb("#D8B890"), rgb("#5A4030"), np.clip((x + 0.1) / 0.45, 0, 1)) * (0.7 + 0.6 * rough(x * 40, y * 9, z * 9))[:, None], base)
    q = m == RUG
    front = q & (n[:, 2] > 0.6)
    u, v = np.modf(np.abs(x + 9) / 0.155)[0] - 0.5, np.modf(np.abs(y + 0.02) / 0.155)[0] - 0.5
    weave = (np.abs(np.abs(u) + np.abs(v) - 0.42) < 0.05) | (np.hypot(u, v) < 0.13)          # white on white
    base = np.where((front & weave & (y > 0.13))[:, None], base * 0.86, base)
    lace = (np.abs(y - 0.085) < 0.006) | (np.abs(y - 0.105 - 0.010 * np.cos(x * 80)) < 0.005) | (y < 0.05) & (np.modf(np.abs(x + 9) * 55)[0] < 0.6)
    base = np.where((front & lace)[:, None], rgb("#C8A860"), base)
    w = m == WOOD
    base = np.where(w[:, None], base * (0.65 + 0.7 * rough(x * 3, y * 22, z * 3, 3))[:, None], base)
    # panels with gold lines in the base of the ark, stars in its arch
    k = np.modf(np.abs(x) / 0.44 + 0.5)[0] - 0.5
    pan = w & (z > 0.2) & (y < 0.6) & (y > 0.34) & (np.abs(np.maximum(np.abs(k) * 0.44 - 0.17, np.abs(y - 0.46) - 0.065)) < 0.010)
    ray = w & (y > 1.85) & (z > 0.2) & (np.hypot(x, (y - 1.83) * 1.45) > 0.36) & (np.hypot(x, (y - 1.83) * 1.45) < 0.62) & (np.abs(np.modf(np.arctan2((y - 1.83) * 1.45, x) * 5.1)[0] - 0.5) < 0.13)
    beam = w & (np.abs(y - 1.745) < 0.022) & (z > 0.2) & (np.abs(np.modf(np.abs(x) / 0.09)[0] - 0.5) < 0.24)
    base = np.where((pan | ray | beam)[:, None], rgb("#F0C050"), base)
    # velvet: a color for each scroll, gold thread
    q = m == VELVET
    for cx, cy, cz, size, k in SCROLLS:
        on = q & (np.abs(x - cx) < 0.215 * size) & (np.abs(z - cz) < 0.16 * size)
        X, Y = (x - cx) / size, (y - cy) / size
        a, b = np.abs(X), Y - 0.215
        tri = lambda s: np.maximum(a * 0.866 + s * b * 0.5, -s * b)
        star6 = (np.abs(tri(1) - 0.036) < 0.006) | (np.abs(tri(-1) - 0.036) < 0.006)
        gold = (np.abs(Y - 0.095) < 0.007) | (Y < 0.062) & (np.modf(np.abs(X) * 60)[0] < 0.66) | (np.abs(Y - 0.625) < 0.008) | star6 | (np.abs(Y - 0.120 - 0.012 * np.cos(X * 90)) < 0.005) 
        ink = "#C09A4A"
        base = np.where(on[:, None], np.where((gold & (z > cz))[:, None], rgb(ink), rgb(CLOTH[k]) * (0.85 + 0.3 * rough(x * 20, y * 5, 1.0))[:, None]), base)
    c = m == CURTAIN
    trim = c & ((np.abs(y - 1.615 + 0.055 * np.sqrt(np.clip(1 - ((np.modf(np.abs(x) / 0.30)[0] - 0.5) * 2) ** 2, 0, 1))) < 0.012) & (z > 0.29))
    base = np.where(trim[:, None], rgb("#F0C050"), base)
    t = m == PAPER
    lines = t & (z < 0.5) & (np.abs(np.modf(y / 0.045)[0] - 0.5) < 0.2) & (np.abs(np.abs(x) - 0.105) < 0.065) & (y < 2.15) & (y > 1.92)
    base = np.where(lines[:, None], rgb("#8A6A3A"), base)
    s = m == SILVER
    dots = np.sin(x * 190) * np.sin(y * 190)
    return dict(base=base, metal=(m == GOLD) * 0.9 + s * 0.85, gloss=(m == STONE) * 0.3 + f * 0.4, bump=np.where(s & (z > 0.0) & (np.abs(dots) > 0.2), dots * 0.7, 0), emit=emit, size=0.35)


hall = fade([(0, "#8A6A5A"), (0.4, "#6A5470"), (1, "#3A3460")])
scene = Scene(parts, surface, [((-9, -0.02, -1), (9, 0.05, 5.6)), ((-0.70, 0, 1.25), (0.70, 0.80, 1.85)), ((-1.66, 0, -0.55), (1.66, 0.40, 1.15)), ((-1.45, 0.3, -0.55), (1.45, 1.87, 0.5)), ((-1.3, 1.8, -0.3), (1.3, 2.38, 0.36))], hall, sun=(-0.30, 0.55, 0.80), warm="#FFE2B8", bright=0.85, cool="#9A8CC8", dim=0.55, lamps=[((0, 1.62, 0.45), "#FFC070", 0.75), ((-1.0, 1.5, 1.3), "#FFB860", 0.8), ((1.0, 1.5, 1.3), "#FFB860", 0.8)], steps=130)
WALL = "#2E2450"


def room(o, d):
    b = (-0.75 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    glow = np.exp(-(x / 1.9) ** 2 - ((y - 1.3) / 1.0) ** 2)
    i, j = np.floor(x / 0.42 + 0.5 * (np.floor(y / 0.21) % 2)), np.floor(y / 0.21)
    f, g = np.modf(np.abs(x / 0.42 + 0.5 * (np.floor(y / 0.21) % 2)))[0], np.modf(np.abs(y / 0.21))[0]
    c = mix(rgb(WALL), rgb("#C88A6A"), glow * 0.8) * (0.86 + 0.24 * chance(i, j))[:, None] * np.where((np.minimum(f, 1 - f) < 0.03) | (np.minimum(g, 1 - g) < 0.06), 0.72, 1)[:, None]
    # high windows with colored glass at both sides
    X = np.abs(x) - 2.05
    hole = (np.abs(X) < 0.32) & np.where(y > 1.85, np.hypot(X, y - 1.85) < 0.32, y > 0.75)
    k = chance(np.floor(X / 0.107 + 9), np.floor(y / 0.14), np.sign(x))
    glass = np.stack([rgb(v) for v in ("#3A6AD8", "#E8B83A", "#D83A4A", "#3AA86A", "#8A5AD0")])[(k * 5).astype(int) % 5] * 0.9
    lead = (np.modf(np.abs(X / 0.107 + 9))[0] < 0.12) | (np.modf(np.abs(y / 0.14))[0] < 0.10)
    c = np.where(hole[:, None], np.where(lead[:, None], rgb("#1A1430"), glass), c)
    return c, np.ones(len(o), bool)


pic, cover, _ = shot.take(scene, room)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 34, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = Sheet([(pic, mask)], keep=("#1E3FA0", "#F4C658", "#1E7A5A", "#5A2A8A", "#A01E38"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# ---- light on the silver, and in the open ark
GLINT = ["..x..", "..x..", "xxwxx", "..x..", "..x.."]
for i, (x, y, z) in enumerate(((0.06, 1.56, 0.12), (-0.49, 1.41, -0.1), (0.36, 1.40, -0.1), (0.02, 1.01, 0.14), (-0.79, 1.33, -0.05), (0.86, 1.34, -0.05), (-1.18, 1.99, 0.15), (1.18, 1.99, 0.15))):
    layers.append(pixels(GLINT, {"x": "#FFF2C0", "w": "#FFFFFF"}, shot.cell, 0.31, shot.at, shot.spot(x, y, z), moves=[move("alpha", 6, (0, 0), (0.08, 1), (0.16, 0), (1, 0), phase=i * 0.29 % 1), move("scale", 6, (0, 0.4), (0.08, 1), (0.16, 0.4), (1, 0.4), phase=i * 0.29 % 1)]))
u, v = shot.spot(0, 1.25, 0.2)
cu, cv = shot.spot(0.47, 0.66, 1.5)
layers += burning(shot.at, (cu, cv), shot.cell * 0.6, 0.8, 0.0, 0.31, 1.0)
layers += halo(shot.at, [(cu, cv - 6, 46)], "#FFB45A", 0.32, every=3, depth=0.5, levels=3)
layers += halo(shot.at, [(u, v, 175)], "#FFC46A", 0.26, every=8, levels=5)
write(__file__, [*layers, shot.under("#5A4038", 0.3)], [WALL, WALL], [0, 1], L, still=1)
