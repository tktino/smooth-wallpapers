"""Writes live.json: the last night of Hanukkah: a brass lamp with all eight lights and the helper light in the middle. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L, A, C, W, UP, DOWN = 12, (0.5, 0.70), 1.5, 540, 196, 172
CUP = 2.72                                                      # decimetres: how high the eight cups stand, all at one height
PLACES = [(s * r, CUP) for r in (0.6, 1.2, 1.8, 2.4) for s in (-1, 1)] + [(0, CUP + 0.62)]
BRASS, WAX, CLOTH, WOOD, COIN, TOP = range(6)


def parts(x, y, z):
    yield box(x, y + 0.3, z - 0.6, 14, 0.27, 3.2, 0.05), WOOD
    fold = 0.012 * np.sin(x * 2.1 + np.sin(z * 1.3))
    yield box(x, y + 0.02 - fold, z - 1.0, 3.7, 0.03, 2.86, 0.02), CLOTH
    yield np.maximum(np.maximum(np.abs(z - 3.86) - 0.03, np.abs(x) - 3.7), np.maximum(y - 0.04, -2.9 - y)), CLOTH
    r = np.hypot(x, z)
    yield turned(r, y, [(0.02, 1.02), (0.10, 1.05), (0.18, 0.86), (0.28, 0.62), (0.34, 0.30), (0.5, 0.15), (0.75, 0.10), (0.95, 0.12), (1.08, 0.24), (1.2, 0.12), (1.5, 0.085), (1.78, 0.2), (1.95, 0.09), (2.35, 0.17), (2.5, 0.085), (2.95, 0.085), (3.1, 0.16), (3.2, 0.09), (3.3, 0.10)]), BRASS
    ring, a = np.hypot(x, y - CUP + 0.12), np.abs(x)
    for i, R in enumerate((0.6, 1.2, 1.8, 2.4)):
        yield np.where(y < CUP - 0.1, np.hypot(ring - R, z) - 0.062, np.hypot(np.hypot(a - R, y - CUP + 0.1), z) - 0.062), BRASS
        for k in (0.35, 0.8, 1.2):                              # beads along the branches
            yield ball(a - R * math.cos(k), y - CUP + 0.12 + R * math.sin(k), z, 0.10), BRASS
    q = np.minimum(np.minimum(np.abs(a - 0.6), np.abs(a - 1.2)), np.minimum(np.abs(a - 1.8), np.abs(a - 2.4)))
    r = np.hypot(q, z)
    cup = [(-0.12, 0.05), (-0.04, 0.10), (0.02, 0.17), (0.08, 0.2), (0.11, 0.2)]
    yield turned(r, y - CUP, cup), BRASS
    yield turned(r, y - CUP, [(0.05, 0.085), (0.2, 0.08), (0.70, 0.075), (0.74, 0.05)]), WAX
    r = np.hypot(x, z)
    yield turned(r, y - CUP - 0.62, cup), BRASS
    yield turned(r, y - CUP - 0.62, [(0.05, 0.085), (0.2, 0.08), (0.78, 0.075), (0.82, 0.05)]), WAX
    # a dreidel at rest, and chocolate coins
    u, v = spin(x + 2.35, z - 2.45, 38)
    v, h = spin(v, y - 0.34, 0)
    t = np.clip((h + 0.42) / 0.3, 0, 1)
    yield np.maximum(np.maximum(np.abs(u), np.abs(v)) - 0.30 * t - 0.015, np.maximum(-h - 0.36, h - 0.34)) * 0.7, TOP
    yield np.minimum(tube(np.hypot(u, v), h - 0.5, 0.045, 0.2, 0.02), ball(u, h - 0.72, v, 0.065)), TOP
    for cx, cy, cz, n in ((1.75, 0.07, 2.6, 0), (2.45, 0.07, 2.2, 1), (2.1, 0.135, 2.45, 2), (2.85, 0.07, 2.85, 3), (1.15, 0.07, 3.05, 4)):
        r = np.hypot(x - cx, z - cz)
        yield tube(r, y - cy, 0.29 + 0.006 * np.cos(np.arctan2(z - cz, x - cx) * 40), 0.028, 0.015), COIN


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F0B93E", "#F4EEE2", "#EDF0F8", "#6E4128", "#F0BE48", "#2F5FB0")])[m].copy()
    a = np.abs(x)
    q = np.argmin(np.stack([np.abs(a - R) for R in (0, 0.6, 1.2, 1.8, 2.4)]), 0)
    blue = (m == WAX) & (q % 2 == 1)
    base = np.where(blue[:, None], rgb("#4F86F0"), base)
    g = rough(x * 0.5, z * 5 + 3, y * 3)
    base = np.where((m == WOOD)[:, None], base * (0.55 + 0.9 * g)[:, None] * np.where(np.abs(np.modf(z * 0.62 + 7)[0] - 0.5) > 0.485, 0.45, 1)[:, None], base)
    c = (m == CLOTH)
    s = np.abs(a - 3.2)
    base = np.where((c & ((s < 0.13) | (np.abs(s - 0.24) < 0.035)))[:, None], rgb("#3767B8"), base)
    drop = c & (z > 3.8)                                         # the side that hangs down: stripes and a row of stars
    for h0, w0 in ((-0.32, 0.06), (-0.46, 0.025), (-1.02, 0.025), (-1.16, 0.06)):
        base = np.where((drop & (np.abs(y - h0) < w0))[:, None], rgb("#3767B8"), base)
    u, v = (np.modf(np.abs(x) / 0.62 + 0.5)[0] - 0.5) * 0.62, y + 0.74
    tri = lambda k: np.maximum(np.abs(u) * 0.866 + k * v * 0.5, -k * v) - 0.092
    base = np.where((drop & ((np.abs(tri(1)) < 0.017) | (np.abs(tri(-1)) < 0.017)))[:, None], rgb("#3767B8"), base)
    weave = 0.94 + 0.06 * np.sin(x * 60) * np.sin((z + y) * 60)
    base = np.where(c[:, None], base * weave[:, None], base)
    # letters on the dreidel: he on the right side, shin on the left one, as the four letters are read
    u, v = spin(x + 2.35, z - 2.45, 38)
    h = y - 0.34
    side = np.abs(v) > np.abs(u)
    w = np.where(side, u, -v)
    pen = lambda x0, x1, y0, y1: (w > x0) & (w < x1) & (h > y0) & (h < y1)
    he = pen(-0.15, 0.17, 0.13, 0.20) | pen(0.10, 0.17, -0.12, 0.2) | pen(-0.15, -0.09, -0.12, 0.05)
    shin = pen(-0.17, 0.17, -0.13, -0.06) | pen(-0.17, -0.11, -0.13, 0.19) | pen(0.11, 0.17, -0.13, 0.19) | pen(-0.03, 0.03, -0.13, 0.19)
    ink = (m == TOP) & (np.abs(n[:, 1]) < 0.5) & np.where(side, shin, he)
    base = np.where(ink[:, None], rgb("#F2D68A"), base)
    coin = (m == COIN)
    bump = np.zeros(len(p), F)
    for cx, cz in ((1.75, 2.6), (2.45, 2.2), (2.1, 2.45), (2.85, 2.85), (1.15, 3.05)):
        r = np.hypot(x - cx, z - cz)
        bump = np.where(coin & (r < 0.3), np.cos(r * 42) * 0.8, bump)
    top = np.clip((y - np.where(q == 0, CUP + 0.62, CUP) - 0.35) / 0.4, 0, 1) * (m == WAX)
    base = base + rgb("#FFB45A") * (top ** 2 * 0.9)[:, None]
    return dict(base=base, metal=np.isin(m, (BRASS, COIN)) * 0.95, gloss=(m == TOP) * 0.7 + (m == WOOD) * 0.35, bump=bump, thin=(m == WAX) * 0.7)


night = fade([(0, "#8A5A54"), (0.12, "#4A3A68"), (0.45, "#1E2658"), (1, "#141A40")])
scene = Scene(parts, surface, [((-14, -3, -2.7), (14, 4.6, 4.0))], night, sun=(-0.3, 0.62, 0.72), warm="#FFC888", bright=0.42, cool="#5C6CB8", dim=0.42, lamps=[((x, y + 1.05, 0.25), "#FFA648", 1.15) for x, y in PLACES])
pic, cover, _ = scene.picture(W, UP + DOWN, (0, 4.3, 17), (0, 0.6, 0), 36, (0.5, UP / (UP + DOWN)), back=town(70, (1.5, 5.5), 6, wall="#1E2150", mist="#363768", lit="#D99A58", share=0.2, seed=3.3))
sheet = Sheet([(pic, cover > 0.5)], keep=("#FFE9A8", "#3767B8", "#F4EEE2"))
layers = sheet.cut(sheet.rows(pic, cover > 0.5), C, 0.3, A, (0, 0), (0.5, UP / (UP + DOWN)))
eye = lambda x, y, z=0.0: ((x * 17 / (17 - z)) * 36 * C, -((y - 4.3) * 17 / (17 - z) + 3.7) * 36 * C)
shine, many = [], len(layers)
for i, (x, y) in enumerate(PLACES):
    u, v = eye(x, y + (0.80 if i < 8 else 0.88))
    shine.append((u, v - 12, 80 if i < 8 else 120))
    layers += burning(A, (u, v + 3), C, 0.8, i * 0.37 % 1)
layers = [*stars(60, 5, 0.42), path(rect(-2000, DOWN * C - 2, 4000, 900), "#2A1820", 0.3, A), *layers[:many], *halo(A, shine), *layers[many:]]
write(__file__, layers, ["#0E1236", "#1A2152", "#33376E", "#4A3A5C"], [0, 0.3, 0.55, 0.72], L, still=1)
