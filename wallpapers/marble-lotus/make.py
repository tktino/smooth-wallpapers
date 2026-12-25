"""Writes live.json: Paryushan and Mahavir Jayanti: a white Jain temple with carved spires at sunrise, lotus flowers on its pond. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.625), (0, 3.4, 58), 0, 6.0, 170, 184)
WALL, GOLD, FLOOR, TREE, DARK = range(5)                       # metres
SEA = -0.9


def spire(x, y, z, high, wide):
    """A curved tower with stepped corners, a ribbed stone on top and a golden pot."""
    t = np.clip(y / high, 0, 1)
    w = wide * (1 - 0.80 * t ** 1.75) * (1 + 0.028 * np.sin(y * 6.3 / max(high / 17, 0.55)))
    a, b = np.abs(x), np.abs(z)
    d = np.minimum(np.minimum(np.maximum(a - w, b - w * 0.40), np.maximum(a - w * 0.40, b - w)), np.minimum(np.maximum(a - w * 0.90, b - w * 0.66), np.maximum(a - w * 0.66, b - w * 0.90)))
    d = np.minimum(d, np.maximum(a, b) - w * 0.80)
    r, s = np.hypot(x, z), np.arctan2(z, x)
    top = tube(r, y - high - wide * 0.09, wide * 0.36 + wide * 0.03 * np.cos(s * 12), wide * 0.10, wide * 0.06)
    pot = turned(r, y - high - wide * 0.18, [(0, wide * 0.10), (wide * 0.08, wide * 0.17), (wide * 0.2, wide * 0.12), (wide * 0.26, wide * 0.05), (wide * 0.5, 0.01)])
    return np.minimum(np.maximum(d, np.maximum(y - high, -y)) * 0.62, top * 0.8), pot


def parts(x, y, z):
    a, b = np.abs(x), np.abs(z)
    yield box(x, y + 0.45, z + 2, 90, 0.45, 23, 0.05), FLOOR
    yield box(x, y - 0.6, z + 2, 16.4, 0.6, 12.5, 0.08), WALL
    yield box(x, y - 1.25, z + 2, 16.8, 0.14, 12.9, 0.05), WALL
    for k in range(4):                                           # steps to the water
        yield box(x, y - 1.05 + k * 0.3, z - 15.0 - k * 0.75, 4.2, 0.16, 0.6), WALL
    # the main shrine, with four smaller spires leaning on it
    yield box(x, y - 4.2, z + 5, 6.0, 3.0, 6.0, 0.1), WALL
    yield box(x, y - 7.2, z + 5, 6.4, 0.22, 6.4, 0.05), WALL
    v, g = spire(x, y - 7.3, z + 5, 16.6, 5.6)
    for px, pz, h, w in ((0, 4.0, 9.6, 2.7), (3.9, 0, 9.6, 2.7)):
        q, k = spire(a - px, y - 7.3, np.abs(z + 5) - pz, h, w)
        v, g = np.minimum(v, q), np.minimum(g, k)
    q, k = spire(a - 4.5, y - 7.3, np.abs(z + 5) - 4.5, 5.6, 1.75)
    v, g = np.minimum(v, q), np.minimum(g, k)
    yield v, WALL
    yield g, GOLD
    # shrines at both sides
    u, w = a - 12.2, z + 1.5
    yield box(u, y - 3.3, w, 2.9, 2.1, 2.9, 0.08), WALL
    yield box(u, y - 5.45, w, 3.2, 0.16, 3.2, 0.05), WALL
    v, g = spire(u, y - 5.6, w, 8.6, 2.7)
    q, k = spire(np.abs(u) - 1.7, y - 5.6, np.abs(w) - 1.7, 4.2, 1.2)
    yield np.minimum(v, q), WALL
    yield np.minimum(g, k), GOLD
    # the open hall in front: columns, brackets, a roof with a ribbed dome
    w = z - 6.0
    c = np.abs(a - np.clip(np.round((a - 1.6) / 2.35), 0, 2) * 2.35 - 1.6)
    s = np.hypot(c, np.abs(w) - 3.6)
    yield turned(s, y - 1.3, [(0, 0.55), (0.35, 0.55), (0.45, 0.34), (1.6, 0.32), (1.75, 0.42), (1.9, 0.32), (3.0, 0.32), (3.2, 0.5), (3.6, 0.85)]), WALL
    yield box(x, y - 5.15, w, 7.1, 0.28, 4.4, 0.05), WALL
    yield box(x, y - 5.62, w, 7.5, 0.18, 4.8, 0.05), WALL
    r, t = np.hypot(x, w), np.arctan2(w, x)
    yield turned(r, y - 5.7, [(0, 4.5), (0.5, 4.4), (0.6, 4.0), (1.6, 3.5), (2.5, 2.2), (3.0, 0.8)]) - 0.07 * np.abs(np.sin(t * 14)), WALL
    yield turned(r, y - 8.6, [(0, 0.5), (0.3, 0.7), (0.8, 0.45), (1.1, 0.15), (1.8, 0.03)]), GOLD
    yield box(x, y - 3.0, z + 0.2, 1.3, 1.8, 0.3), DARK
    for px in (6.9,):
        q, k = spire(a - px, y - 5.8, np.abs(w) - 4.2, 1.9, 0.62)
        yield q, WALL
        yield k, GOLD
    k = np.clip(np.round((a - 21) / 5.0), 0, 12)
    h = 4.2 + 2.6 * chance(k, 6, np.sign(x))
    yield (ball(a - 21 - k * 5.0, y - h * 0.8, z + 6 + 4 * chance(k, 2), 3.6, h * 0.8, 3.6) + 1.6 * (rough(x * 0.7, y * 0.7, z * 0.7, 3) - 0.5)) * 0.6, TREE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F6F0E8", "#F2B83A", "#D8CCC0", "#4A7A4A", "#5A3A34")])[m].copy()
    w = m == WALL
    base = np.where(w[:, None], base * (0.86 + 0.22 * rough(x * 0.8, y * 0.8, z * 0.8))[:, None], base)
    q = np.where(np.abs(n[:, 2]) > np.abs(n[:, 0]), x, z)
    up = np.abs(n[:, 1]) < 0.6
    # carving: bands of small niches on the walls, rows of little towers on the spires
    band = w & up & (y > 1.4) & (y < 7.0)
    f, h = np.modf(np.abs(q) / 0.8)[0] - 0.5, np.modf((y - 1.4) / 1.35)[0]
    niche = band & (np.abs(f) < 0.27) & (h > 0.2) & (h < 0.60 + 0.22 * np.sqrt(np.clip(1 - (f / 0.27) ** 2, 0, 1)))
    base = np.where(niche[:, None], base * 0.62, base)
    base = np.where((band & (h < 0.08))[:, None], base * 0.7, base)
    tall = w & up & (y > 7.6)
    f, h = np.modf(np.abs(q) / 0.62)[0] - 0.5, np.modf(y / 0.95)[0]
    cut = tall & ((np.abs(f) > 0.38) & (h > 0.25) | (h < 0.14))
    base = np.where(cut[:, None], base * 0.68, base)
    base = np.where((m == TREE)[:, None], base * (0.45 + 1.1 * rough(x * 1.5, y * 1.5, z * 1.5))[:, None], base)
    lamp = np.where((m == DARK)[:, None], rgb("#FFB24A") * (0.9 - 0.25 * np.abs(y - 2.6))[:, None], 0)
    return dict(base=base, metal=(m == GOLD) * 0.85, emit=np.clip(lamp, 0, None), size=2.2)


sky = fade([(0, "#FFDDB4"), (0.08, "#FFC0A0"), (0.22, "#D898B4"), (0.45, "#7C80C0"), (1, "#3A4C96")])


def view(o, d):
    x, y, ok = far_away(d)
    hill = lambda h, s, k: ok & (y > 0) & (y < h * (0.35 + rough(x * s + k * 7, k * 3.0, times=4)))
    tone = lambda c: mix(rgb(c), rgb("#FFC8A4"), np.clip(1 - y / 7, 0, 1) * 0.55) * (0.88 + 0.24 * rough(x * 0.8, y * 1.5))[:, None]
    return layer([(tone("#A88CB4"), hill(13, 0.035, 1)), (tone("#7E86A0"), hill(8.5, 0.06, 2)), (tone("#6E8A70"), hill(4.6, 0.10, 3))])


scene = Scene(parts, surface, [((-90, -1, -22), (90, 0.05, 26)), ((-17, 0, -12), (17, 9.6, 18)), ((-6.6, 7, -12), (6.6, 28, 2)), ((-15.6, 5, -5), (-8.8, 17, 2)), ((8.8, 5, -5), (15.6, 17, 2)), ((-7.8, 5, 0), (7.8, 10.8, 11.5)), ((-85, -1, -15), (-17, 10, 1)), ((17, -1, -15), (85, 10, 1))], sky, sun=(-0.6, 0.42, 0.6), warm="#FFD2A0", bright=1.25, cool="#A098DC", dim=0.66, water=SEA, deep="#3A5488", ripple=1.0, steps=130)
pic, cover, wet = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#F2B83A", "#FFF6EA", "#FFB24A"))
low = int(np.where((wet > 0.5).mean(1) > 0.5)[0].min())
code = sheet.rows(pic, mask)
layers = shot.cut(sheet, [r if i <= low else "." * shot.wide for i, r in enumerate(code)], 0.3)
layers += [shot.under("#8A7CA8", 0.2, low - shot.up), *shot.water(sheet, code, low, (8, 20, 38, 62, 96))]
# ---- flags on the spires
FLAGS = [["prrrr.....", "prrrrrrr..", "pwwwwwwwww", "prrrrrrr..", "prrrr.....", "p.........", "p.........", "p........."], ["prrr......", "prrrrrr...", "pwwwwwwww.", "p.rrrrrrrr", "p...rrrr..", "p.........", "p.........", "p........."], ["pr........", "prrrr.....", "prrwwwww..", "pwwrrrwwww", "p.rr..rrr.", "p.........", "p.........", "p........."], ["prrrrr....", "prrrwwwwr.", "pwwwrrrrrr", "prrr..rr..", "pr........", "p.........", "p.........", "p........."]]
for i, (px, py, pz) in enumerate(((0, 26.4, -5), (-12.2, 15.2, -1.5), (12.2, 15.2, -1.5))):
    layers += frames(FLAGS, {"r": "#D8323A", "w": "#FFF6EA", "p": "#8A6A3A"}, shot.cell, 1.2, 0.35, shot.at, shot.spot(px, py, pz), (0.05, 1), phase=i * 0.3)


# ---- lotus flowers and their leaves, near the eye
def flower(x, y, z):
    d, h = lotus(x, y - 0.05, z)
    yield d, 0
    yield h, 1
    for cx, cz, R in ((-1.25, 0.25, 0.85), (1.2, -0.25, 0.95), (0.25, 0.75, 0.75)):
        r, t = np.hypot(x - cx, z - cz), np.arctan2(z - cz, x - cx)
        yield np.maximum(np.maximum(r - R - 0.02 * np.sin(t * 9), np.abs(y + 0.04 - 0.10 * (r / R) ** 4) - 0.018), 0.06 - np.abs(t - 1.2) * r) * 0.7, 2


def bloom_(p, n, m):
    x, y, z = p.T
    vein = np.abs(np.modf(np.abs(np.arctan2(z - 0.2, x - np.where(x < -0.5, -1.25, np.where(x > 0.7, 1.2, 0.25)))) * 3.2)[0] - 0.5)
    leaf_ = mix(rgb("#2E7A4E"), rgb("#8AC070"), np.clip(1 - vein * 5, 0, 1) * 0.7 + 0.3 * rough(x * 3, z * 3))
    base = np.where((m == 0)[:, None], petals(p - V(0, 0.05, 0)), np.where((m == 1)[:, None], rgb("#F6CE4A"), leaf_))
    return dict(base=base, thin=(m == 0) * 1.0, gloss=(m == 2) * 0.4)


buds = Scene(flower, bloom_, [((-2.2, -0.1, -1.4), (2.2, 1.25, 1.6))], sky, sun=(-0.6, 0.6, 0.5), warm="#FFDCB4", bright=1.15, cool="#A8A4E4", dim=0.62)
for size, spots in ((19, ((-104, 0.795, 0.0), (112, 0.775, 0.5), (-300, 0.80, 0.3), (268, 0.81, 0.7))), (37, ((-4, 0.915, 0.25),))):
    w, h = round(size * 4.5), round(size * 2.0)
    img, on, _ = buds.picture(w, h, (0, 4.2, 12), (0, 0, 0), size, (0.5, 0.60))
    one = Sheet([(img, on > 0.5)], 60)
    rows = one.rows(img, on > 0.5, 0.03)
    for x, y, p in spots:
        layers += one.cut(rows, shot.cell, 0.55, (0.5, y), (x, 0), (0.5, 0.60), moves=[move("y", 6, -1.1, 1.1, -1.1, phase=p), move("x", 12, -2, 2, -2, phase=p)])
write(__file__, [*layers, shot.under("#4A5488", 0.24)], ["#32448C", "#6870B4", "#C890B4", "#FFC0A0", "#FFDDB4"], [0, 0.26, 0.42, 0.52, 0.60], L, still=2)
