"""Writes live.json: Sukkot: a wooden hut with a roof of branches, fruit and paper chains, the lulav and etrog on the table, stars above. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.765), (0, 2.0, 11), 0, 60, 190, 114)
WOOD, SHEET, GREEN, FRUIT, TABLE, LINEN, PALM, ETROG, BREAD, SILVER, GRASS, CHAIN, RUG, PLANK, CORD, GRAPE, BUSH = range(17)       # metres
HANG = [(-1.18, 1.98, 0.35, 0), (-0.72, 1.86, -0.30, 1), (-0.30, 2.02, 0.50, 2), (0.26, 1.88, -0.10, 3), (0.70, 2.00, 0.45, 0), (1.20, 1.86, -0.20, 1)]


def parts(x, y, z):
    a = np.abs(x)
    yield y + 0.02 * np.sin(x * 3) * np.sin(z * 2.3), GRASS
    yield box(x, y - 0.02, z, 1.62, 0.03, 1.12, 0.02), RUG
    # posts and beams
    yield box(a - 1.60, y - 1.18, np.abs(z) - 1.12, 0.055, 1.18, 0.055, 0.01), WOOD
    yield box(x, y - 2.30, np.abs(z) - 1.12, 1.72, 0.055, 0.045, 0.01), WOOD
    yield box(a - 1.60, y - 2.30, z, 0.045, 0.055, 1.16, 0.01), WOOD
    k = np.clip(np.round(x / 0.40), -4, 4)
    yield box(x - k * 0.40, y - 2.38, z, 0.028, 0.028, 1.32, 0.005), WOOD
    # back wall of boards, cloth at the sides
    k = np.round(x / 0.2)
    yield box(x - k * 0.2, y - 1.12, z + 1.12, 0.094, 1.12, 0.02, 0.01) + 9.0 * (np.abs(k) > 7.6), PLANK
    fold = 0.045 * np.sin(z * 15 + np.sin(y * 1.3))
    yield np.maximum(np.maximum(np.abs(a - 1.58 - fold) - 0.012, np.abs(z + 0.1) - 1.0), np.abs(y - 1.14) - 1.12) * 0.7, SHEET
    # the roof of cut branches: one can see the stars through it
    d = None
    for i, (gap, lean, h, long, s) in enumerate(((0.15, 0.10, 2.44, 0.78, 0), (0.17, -0.16, 2.50, 0.72, 1), (0.19, 0.25, 2.55, 0.66, 2))):
        u, w = spin(x, z - 0.05, math.degrees(lean))
        k = np.clip(np.round(u / gap), -11, 11)
        q = u - k * gap
        e = w - (chance(k, i) - 0.5) * 0.5
        stem = stick(q, y, e, (0, h, -1.35), (0, h - 0.02, 1.35), 0.012)
        c = np.round(e / 0.085)
        f = np.abs(q) - np.clip(np.abs(q), 0, 0.15 + 0.05 * chance(k, c))
        leafy = np.hypot(np.hypot(f, (y - h + 0.28 * np.abs(q) * (0.3 + 1.2 * chance(k, c, 2)))), (e - c * 0.085 - 0.25 * np.abs(q))) - 0.021
        v = np.minimum(stem, np.maximum(leafy, np.abs(e) - 1.38))
        d = v if d is None else np.minimum(d, v)
    yield np.maximum(d, a - 1.98) * 0.55, GREEN
    # fruit and gourds on strings
    for px, py, pz, kind in HANG:
        u, v, w = x - px, y - py, z - pz
        yield stick(u, v, w, (0, 0.05, 0), (0, 2.36 - py, 0), 0.006), CORD
        if kind == 0:
            yield ball(u, v, w, 0.085), FRUIT
        elif kind == 1:                                          # grapes
            g = None
            for i, (r, h, many) in enumerate(((0.055, 0.04, 5), (0.06, -0.02, 5), (0.045, -0.08, 4), (0.018, -0.135, 2))):
                for j in range(many):
                    t = 6.28319 * (j + 0.5 * i) / many
                    b = ball(u - r * math.cos(t), v - h, w - r * math.sin(t), 0.034)
                    g = b if g is None else np.minimum(g, b)
            yield g, GRAPE
        elif kind == 2:
            yield np.maximum(ball(u, v, w, 0.082, 0.078) - 0.006 * np.cos(np.arctan2(w, u) * 6), -9), FRUIT
        else:
            yield melt(ball(u, v + 0.05, w, 0.075), ball(u, v - 0.05, w, 0.042), 0.04), ETROG
    # paper chains
    for z0, h, sag, n_ in ((0.95, 2.20, 0.30, 26), (-0.95, 2.12, 0.34, 26)):
        q = np.clip(a / 1.55, 0, 1) if n_ else 0
        t = np.abs(np.sin(q * 1.5 * 3.14159))
        line = h - sag * t
        s = np.modf(np.abs(x) * 11.5)[0] - 0.5
        ring = np.hypot(s / 11.5, y - line)
        yield np.maximum(np.maximum(np.abs(ring - 0.036) - 0.010, np.abs(z - z0) - 0.016), a - 1.55) * 0.6, CHAIN
    # the table
    yield box(x, y - 0.76, z - 0.05, 0.98, 0.02, 0.46, 0.01), LINEN
    drop = 0.018 * np.sin(x * 24) * np.clip(0.76 - y, 0, 1) * 3
    yield np.maximum(np.maximum(np.abs(z - 0.52 - drop) - 0.010, np.abs(x) - 0.985), np.abs(y - 0.60) - 0.165 - 0.015 * np.cos(x * 34)) * 0.7, LINEN
    yield box(a - 0.86, y - 0.37, np.abs(z - 0.05) - 0.36, 0.035, 0.37, 0.035, 0.005), TABLE
    # the four kinds: a closed palm frond, myrtle at its right, willow at its left, and the etrog
    big = 1.38
    u, w = (x + 0.44) / big, (z - 0.10) / big
    q, v = spin(u, (y - 0.78) / big, 4)
    yield stick(q, v, w, (0, 0.0, 0), (0, 0.98, 0), 0.034, 0.008) * big + 0.004 * np.sin(v * 90 + np.abs(q) * 300), PALM
    yield turned(np.hypot(q, w), v, [(0, 0.075), (0.02, 0.08), (0.10, 0.055), (0.2, 0.06)]) * big, SILVER
    d = None
    for s, long, lean, many in ((1, 0.60, 0.075, 3), (-1, 0.50, 0.095, 2)):
        for j in range(many):
            b, h = spin(q - s * (0.032 + 0.010 * j), v - 0.05, -s * (4 + 5 * j))
            t = np.clip(h, 0, long)
            c = np.round(t / 0.045)
            e = np.abs(b) + 0.0
            m_ = np.minimum(np.hypot(np.hypot(b, w - 0.012 * j), h - t) - 0.006, np.maximum(ball(e - 0.028, h - c * 0.045 - e * (0.9 if s > 0 else 1.8), w - 0.012 * j, 0.026 if s > 0 else 0.020, 0.013 if s > 0 else 0.030, 0.010), h - long))
            d = m_ if d is None else np.minimum(d, m_)
    yield d * 0.6 * big, GREEN
    u, w = x + 0.02, z - 0.22
    yield melt(ball(u, y - 0.865, w, 0.068, 0.085, 0.068), ball(u, y - 0.95, w, 0.022, 0.03, 0.022), 0.02) - 0.005 * np.sin(y * 90) * np.sin(np.arctan2(w, u) * 9), ETROG
    yield turned(np.hypot(u, w), y - 0.78, [(0, 0.05), (0.015, 0.055), (0.03, 0.09), (0.04, 0.095)]), SILVER
    # bread and a cup
    u, w = x - 0.42, z - 0.12
    d = ball(u, y - 0.83, w, 0.23, 0.05, 0.085)
    for i in range(-3, 4):
        e = 1 - (abs(i) / 4.3) ** 2.2
        s = 1 if i % 2 else -1
        b, c = spin(u - i * 0.062, w - s * 0.03 * e, -s * 38)
        d = melt(d, ball(b, y - 0.80 - 0.05 * e, c, 0.082 * e, 0.058 * e, 0.044 * e), 0.006)
    yield d * 0.8, BREAD
    q = np.hypot(x - 0.80, z - 0.08)
    yield turned(q, y - 0.78, [(0, 0.05), (0.01, 0.055), (0.03, 0.02), (0.08, 0.016), (0.11, 0.04), (0.16, 0.055), (0.22, 0.06)]), SILVER
    # benches
    yield box(a - 1.28, y - 0.44, z - 0.1, 0.14, 0.02, 0.55, 0.01), TABLE
    yield box(a - 1.28, y - 0.21, np.abs(z - 0.1) - 0.46, 0.12, 0.21, 0.025, 0.005), TABLE
    # bushes of the garden
    k = np.clip(np.round((a - 2.75) / 0.95), 0, 6)
    h = 0.62 + 0.55 * chance(k, 4, np.sign(x))
    yield (ball(a - 2.75 - k * 0.95, y - h * 0.8, z + 1.7, 0.68, h, 0.6) + 0.30 * (rough(x * 4, y * 4, z * 4, 3) - 0.5)) * 0.55, BUSH


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B07A48", "#F0E2C4", "#4E9A3E", "#D8303A", "#8A5430", "#F8F4EC", "#8CB850", "#F4D23A", "#C97A32", "#DCE0EA", "#3E6E3A", "#FFFFFF", "#B8483A", "#C08A56", "#E8DCC0", "#7A3A9A", "#2E5A3A")])[m].copy()
    g = rough(x * 5, y * 5, z * 5)
    wood = np.isin(m, (WOOD, TABLE, PLANK))
    k = np.round(x / 0.2)
    grain = np.where(m == PLANK, rough(x * 22 + k * 5, y * 1.6, k, 3), rough(x * 6 + z * 20, y * 5, z * 6, 3))
    base = np.where(wood[:, None], base * (0.62 + 0.75 * grain)[:, None], base)
    base = np.where((m == PLANK)[:, None], base * (0.85 + 0.25 * chance(k, 7))[:, None], base)
    base = np.where((m == GREEN)[:, None], mix(rgb("#2A6A30"), rgb("#9AC85A"), np.clip(chance(np.floor(x * 9), np.floor(z * 11)) * 0.8 + (g - 0.4) * 0.6, 0, 1)), base)
    f = m == FRUIT
    base = np.where((f & (np.modf(np.abs(x * 1.3))[0] > 0.6))[:, None], rgb("#F08A2A"), base)
    colors = np.stack([rgb(c) for c in ("#E83A4A", "#F6C63A", "#3A9AD8", "#5AB85A", "#F08A2A", "#B05AC0")])
    base = np.where((m == CHAIN)[:, None], colors[np.floor(np.abs(x) * 11.5).astype(int) % 6], base)
    c = m == GRASS
    base = np.where(c[:, None], mix(rgb("#22482E"), rgb("#6A9A4A"), rough(x * 9, z * 5, 1.0) * 0.9 + 0.25 * (chance(np.floor(x * 40), np.floor(z * 22)) - 0.5)), base)
    base = np.where((m == BUSH)[:, None], base * (0.4 + 1.2 * rough(x * 8, y * 8, z * 8))[:, None], base)
    r = m == RUG
    u, v = np.modf(np.abs(x) * 3.2)[0] - 0.5, np.modf(np.abs(z + 5) * 3.2)[0] - 0.5
    rug = np.abs(u) + np.abs(v)
    base = np.where((r & ((np.abs(rug - 0.33) < 0.07) | (rug < 0.10)))[:, None], rgb("#F0D090"), base)
    base = np.where((r & (np.maximum(np.abs(x) / 1.62, np.abs(z) / 1.12) > 0.94))[:, None], rgb("#2A3A6A"), base)
    # pictures on the back wall: the seven kinds, simply drawn as a sheet with a star
    w = (m == PLANK) & (np.abs(y - 1.42) < 0.24)
    q = np.abs(np.abs(x) - 0.95)
    sheet_ = w & (q < 0.24)
    base = np.where(sheet_[:, None], rgb("#F6ECD2"), base)
    a, b = q, y - 1.42
    tri = lambda s: np.maximum(np.abs(a) * 0.866 + s * b * 0.5, -s * b)
    star6 = sheet_ & ((np.abs(tri(1) - 0.08) < 0.012) | (np.abs(tri(-1) - 0.08) < 0.012))
    edge = sheet_ & (np.maximum(a, np.abs(b)) > 0.205)
    base = np.where((star6 | edge)[:, None], rgb("#2F62B8"), base)
    base = np.where((m == BREAD)[:, None], mix(rgb("#E2A256"), rgb("#8A4418"), np.clip((y - 0.82) * 9 * (0.4 + g), 0, 1)), base)
    return dict(base=base, metal=(m == SILVER) * 0.9, gloss=np.isin(m, (FRUIT, GRAPE, ETROG)) * 0.7, thin=np.isin(m, (GREEN, SHEET, CHAIN, PALM)) * 0.6, size=0.5)


night = fade([(0, "#4E5A98"), (0.2, "#2A3474"), (1, "#101638")])
BULBS = [(s * v, 2.24 - 0.10 * abs(math.sin(v * 3.4)), 1.17) for v in (0.18, 0.55, 0.92, 1.29) for s in (-1, 1)]
scene = Scene(parts, surface, [((-9, -0.05, -3), (9, 0.05, 6)), ((-2.0, 0, -1.4), (2.0, 2.75, 1.45)), ((-9, 0, -2.5), (-2.0, 1.9, -0.9)), ((2.0, 0, -2.5), (9, 1.9, -0.9))], night, sun=(-0.4, 0.75, 0.55), warm="#B8C0FF", bright=0.55, cool="#5C68B8", dim=0.5, lamps=[((0, 1.95, 0.35), "#FFB45C", 2.1), ((-0.9, 1.8, 0.9), "#FFB45C", 1.2), ((0.9, 1.8, 0.9), "#FFB45C", 1.2)], steps=130)


def view(o, d):
    x, y, ok = far_away(d)
    hill = lambda h, s, k: ok & (y < h * (0.4 + rough(x * s + k * 7, k * 3.0, times=4)))
    i = np.floor(x / 1.1)
    Y = y + 0.8 * chance(i, 5.0)                                 # no two houses at one height
    j = np.floor(Y / 0.8)
    town_ = hill(2.7, 0.05, 1) & (y > 0.3) & (chance(i, j) > 0.86) & (np.abs(np.modf(np.abs(x) / 1.1)[0] - 0.5) < 0.16) & (np.abs(np.modf(np.abs(Y) / 0.8)[0] - 0.5) < 0.22)
    return layer([(rgb("#34407A"), hill(6.0, 0.03, 0)), (rgb("#283464"), hill(3.4, 0.05, 1)), (rgb("#FFCB78"), town_)])


pic, cover, _ = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#E83A4A", "#F6C63A", "#3A9AD8", "#F4D23A", "#2F62B8", "#9A5AC0"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# ---- small lamps on a string, the light of the hut
BULB = [".oo.", "owwo", "owwo", ".oo."]
for i, (x, y, z) in enumerate(BULBS):
    layers.append(pixels(BULB, {"o": "#FFC24A", "w": "#FFF8DC"}, shot.cell, 0.5, shot.at, shot.spot(x, y, z), moves=[move("alpha", 4, 1, 0.55, 1, phase=i * 0.37 % 1)]))
u, v = shot.spot(0, 1.75, 0)
layers += halo(shot.at, [(u, v, 190)], "#FFB45A", 0.20, every=8, depth=0.05, alpha=(0.85, 1, 0.85))
write(__file__, [*stars(150, 15, 0.62), *layers, shot.under("#1E3A2C", 0.3)], ["#0C1032", "#1A2258", "#34407A", "#4E5A98"], [0, 0.30, 0.54, 0.72], L, still=2)
