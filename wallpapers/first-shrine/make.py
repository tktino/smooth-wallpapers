"""Writes live.json: Hatsumode: a vermilion shrine gate, and the first sun of the year on top of Mount Fuji. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.75), (0, 1.9, 14), 0, 34, 200, 122)
RED, BLACK, ROPE, PAPER, BAMBOO, PINE, STONE, GROUND, SIGN, TREE = range(10)     # metres


def parts(x, y, z):
    a = np.abs(x)
    yield y, GROUND
    # the gate: pillars that lean in a little, a beam through them, and a roof beam in two layers that rises at the ends
    lean = a - 2.15 + y * 0.045
    yield tube(np.hypot(lean, z), y - 2.4, 0.235, 2.4, 0.03), RED
    yield tube(np.hypot(lean, z), y - 0.28, 0.30, 0.30, 0.05), BLACK
    yield tube(np.hypot(lean, z), y - 4.72, 0.31, 0.07, 0.03), RED
    yield box(x, y - 3.92, z, 2.62, 0.17, 0.10, 0.02), RED
    for s in (-1, 1):
        yield box(a - 1.99, y - 4.13, z - s * 0.0, 0.10, 0.06, 0.16, 0.01), BLACK
    rise = 0.034 * a * a
    slant = 0.10 * (y - 4.9)
    yield box(x, y - 4.93 - rise, z, 2.78 + slant, 0.15, 0.17, 0.02) * 0.9, RED
    yield box(x, y - 5.18 - rise, z, 3.02 + slant, 0.12, 0.25, 0.02) * 0.9, BLACK
    yield box(x, y - 4.40, z, 0.26, 0.36, 0.08, 0.02), SIGN
    # the straw rope, with tassels and folded paper
    drop = 3.74 - 0.22 * (1 - (np.clip(a, 0, 1.95) / 1.95) ** 2)
    turn_ = np.arctan2(y - drop, z - 0.30)
    yield (np.maximum(np.hypot(y - drop, z - 0.30) - (0.125 - 0.02 * a) - 0.018 * np.sin(turn_ * 2 + x * 22), a - 1.98)) * 0.7, ROPE
    for c in (0.0, 1.05):
        h = 3.74 - 0.22 * (1 - (c / 1.95) ** 2)
        yield turned(np.hypot(a - c, z - 0.30), y - h, [(-0.62, 0.115), (-0.35, 0.085), (-0.22, 0.045), (-0.1, 0.06)]), ROPE
    for c in (0.52, 1.55):
        h = 3.74 - 0.22 * (1 - (c / 1.95) ** 2)
        for k in range(4):
            yield box(a - c - (0.05 if k % 2 else -0.05), y - h + 0.20 + k * 0.125, z - 0.33 - 0.02 * k, 0.075, 0.066, 0.008), PAPER
    # New Year pines at both sides: three stems of bamboo, cut at a slant, in fir green and straw
    u, w = a - 2.28, z - 1.35
    for cx, cz, h in ((0.0, 0.04, 1.42), (-0.15, -0.06, 1.12), (0.15, -0.06, 0.90)):
        r = np.hypot(u - cx, w - cz)
        node = 0.012 * (np.abs(np.modf(np.maximum(y, 0) * 3.1)[0] - 0.5) > 0.44)
        yield np.maximum(tube(r, y - h / 2, 0.082, h / 2 + 0.1) - node, (y - h + (w - cz) * 1.6) * 0.53) * 0.9, BAMBOO
    r, t = np.hypot(u, w), np.arctan2(w, u)
    yield turned(r, y, [(0, 0.27), (0.1, 0.28), (0.45, 0.25), (0.5, 0.24)]) - 0.012 * np.abs(np.sin(t * 16)), ROPE
    for k, (many, h, long, up) in enumerate(((15, 0.50, 0.42, 0.35), (13, 0.62, 0.38, 0.75), (11, 0.70, 0.32, 1.15))):
        g = 6.28319 / many
        b = t + k * 0.2
        i = np.round(b / g)
        b = (b - i * g) * r
        s = np.clip((r * math.cos(up) + (y - h) * math.sin(up)), 0.05, long * (0.8 + 0.4 * chance(i, k)))
        d = np.sqrt((r - s * math.cos(up)) ** 2 + (y - h - s * math.sin(up)) ** 2 + b * b)
        yield (d - 0.045 + 0.03 * np.abs(np.sin(b * 60 + s * 40))) * 0.7, PINE
    # stone lanterns farther out, for wide screens
    r = np.hypot(a - 4.7, z + 0.6)
    f = np.maximum(np.abs(a - 4.7), np.abs(z + 0.6))
    yield turned(r, y, [(0, 0.42), (0.15, 0.42), (0.25, 0.2), (1.1, 0.16), (1.2, 0.36), (1.3, 0.38)]), STONE
    yield box(a - 4.7, y - 1.55, z + 0.6, 0.27, 0.26, 0.27, 0.02), STONE
    yield np.maximum(f - 0.62 + (y - 1.8) * 1.1 - 0.12 * np.clip(f - 0.4, 0, 1), np.maximum(1.8 - y, y - 2.2)) * 0.6, STONE
    yield ball(r, y - 2.3, 0, 0.13, 0.17, 1), STONE
    # cedars at the edge of the court
    k = np.clip(np.round((a - 7.4) / 1.9), 0, 6)
    r = np.hypot(a - 7.4 - k * 1.9, z + 4.5 + 1.2 * np.sin(k * 2.3))
    h = 5.6 + 1.6 * chance(k, 4)
    yield (np.maximum(r - (h - y) * 0.21 * (0.72 + 0.28 * np.modf(np.maximum(y, 0) * 1.3)[0]), 0.4 - y) + 0.4 * (rough(x * 2.4, y * 2.4, z * 2.4, 3) - 0.5)) * 0.55, TREE


def surface(p, n, m):
    x, y, z = p.T
    a = np.abs(x)
    base = np.stack([rgb(c) for c in ("#D8381E", "#1E1A20", "#D8B468", "#FFFFFF", "#7FAE4A", "#2E6A3C", "#A8A6A6", "#C9BEB0", "#1E1A20", "#24402E")])[m].copy()
    g = rough(x * 4, y * 4, z * 4)
    base = np.where((m == RED)[:, None], base * (0.88 + 0.2 * rough(x * 9, y * 1.2, z * 9))[:, None], base)
    base = np.where((m == STONE)[:, None], base * (0.6 + 0.7 * g)[:, None], base)
    base = np.where(((m == ROPE) & (y < 0.6) & (np.minimum(np.abs(y - 0.14), np.abs(y - 0.36)) < 0.03))[:, None], rgb("#A8281E"), base)
    tie = (m == BAMBOO) & (np.abs(np.modf(np.maximum(y, 0) * 3.1)[0] - 0.5) > 0.44)
    base = np.where(tie[:, None], base * 0.6, base)
    base = np.where(((m == BAMBOO) & (n[:, 2] > 0.35) & (n[:, 1] > 0.45))[:, None], rgb("#F2E4B0"), base)
    base = np.where((m == TREE)[:, None], base * (0.4 + 1.2 * rough(x * 5, y * 5, z * 5))[:, None], base)
    # the path of big slabs, raked gravel beside it
    f = m == GROUND
    row = np.floor(z / 0.95)
    off = np.modf(row * 0.5)[0] * 0.9
    u = np.modf(np.abs((x + off + 20) / 0.9))[0]
    v = np.modf(np.abs(z / 0.95 + 20))[0]
    slab = f & (a < 1.36)
    joint = (np.minimum(u, 1 - u) < 0.03) | (np.minimum(v, 1 - v) < 0.03)
    tone = 0.80 + 0.25 * chance(np.floor((x + off + 20) / 0.9), row) + 0.25 * (g - 0.5)
    base = np.where(slab[:, None], np.where(joint[:, None], rgb("#6E6460"), rgb("#BDB2A8") * tone[:, None]), base)
    edge = f & (np.abs(a - 1.46) < 0.10)
    base = np.where(edge[:, None], rgb("#8E8680") * (0.8 + 0.3 * chance(np.floor(z * 1.4), 3))[:, None], base)
    rake = f & (a > 1.56)
    base = np.where(rake[:, None], base * (0.86 + 0.10 * np.sin(a * 26) + 0.25 * (chance(np.floor(x * 26), np.floor(z * 14)) - 0.5))[:, None], base)
    q, h = x, y - 4.40
    rim = (np.abs(np.abs(q) - 0.225) < 0.03) | (np.abs(np.abs(h) - 0.32) < 0.03)
    sign = (np.abs(q) < 0.10) & (np.abs(h) < 0.24) & (rough(q * 26, h * 17, 5.0, 2) > 0.50)
    base = np.where(((m == SIGN) & (rim | sign))[:, None], rgb("#F0BE48"), base)
    glow = np.where(((m == STONE) & (np.abs(y - 1.55) < 0.15) & (np.abs(np.abs(a - 4.7)) < 0.14))[:, None], rgb("#FFC25A"), 0)
    return dict(base=base, gloss=(m == RED) * 0.35 + (m == BLACK) * 0.5 + slab * 0.15, metal=((m == SIGN) & (rim | sign)) * 0.7, thin=(m == PAPER) * 0.8, emit=glow)


sky = fade([(0, "#FFD08A"), (0.05, "#FFB37C"), (0.14, "#E8909A"), (0.3, "#8E7CB8"), (1, "#3A4C94")])


def view(o, d):
    """Mount Fuji with the sun on its top, hills with woods, mist in the valley."""
    x, y, ok = far_away(d)
    peak = 6.4
    side = peak - (np.abs(x) ** 1.0) * 0.36 + 0.0035 * x * x + 0.35 * (rough(x * 0.9, 2.0, times=3) - 0.5)
    fuji = ok & (y > 0) & (y < np.minimum(side, peak - 0.3 * (np.abs(x) < 1.0))) & (np.abs(x) < 48)
    ridge = rough(x * 0.55 + (y - peak) * x * 0.012, y * 0.16, 3.0, 4)
    lit = np.clip(0.5 + (rough(x * 0.8 + 0.2, y * 0.3, 1.0) - rough(x * 0.8 - 0.2, y * 0.3, 1.0)) * 3.2, 0, 1)
    snow = y > peak - 2.6 + (ridge - 0.5) * 5
    col = np.where(snow[:, None], mix(rgb("#8E8CC8"), rgb("#FFF0E4"), lit), mix(rgb("#4A4C86"), rgb("#7A6A9C"), lit))
    col = mix(col, rgb("#F2A890"), np.clip(1 - y / 5.5, 0, 1) * 0.75)
    r = np.hypot(x, y - peak - 0.2)
    sun_ = ok & (r < 1.35)
    lake = ok & (y < 0)
    wave = np.sin(y * 9 + np.sin(x * 0.7 + y * 3) * 1.4) * 0.5 + 0.5
    path_ = np.clip(1 - np.abs(x) / (2.2 - y * 0.35), 0, 1) * (wave > 0.35)
    deep = mix(mix(rgb("#F0A08E"), rgb("#5C62A4"), np.clip(-y / 9, 0, 1)), rgb("#FFE2A6"), path_ * 0.9) * (0.88 + 0.16 * wave)[:, None]
    hill = lambda h, s, k: ok & (y > 0) & (y < h * (0.45 + rough(x * s + k * 7, k * 3.0, times=4)))
    wood = lambda tone: rgb(tone) * (0.72 + 0.55 * rough(x * 1.6, y * 3.2, times=3))[:, None]
    return layer([(deep, lake), (rgb("#FFF6D8") * 1.6, sun_), (col, fuji), (mix(wood("#7A6A9A"), rgb("#F2A890"), np.clip(1 - y / 2.6, 0, 1) * 0.6), hill(2.0, 0.07, 1)), (wood("#4E5478"), hill(1.1, 0.10, 2))])


scene = Scene(parts, surface, [((-22, -0.05, -8), (22, 0.02, 11)), ((-3.6, 0, -0.6), (3.6, 5.8, 2.3)), ((-22, 0, -8), (-4, 7.6, 0.3)), ((4, 0, -8), (22, 7.6, 0.3))], sky, sun=(-0.42, 0.45, 0.62), warm="#FFCB98", bright=1.15, cool="#9C94D8", dim=0.62)
pic, cover, _ = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#FFF6D8", "#F0BE48", "#FFFFFF", "#E0402A"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
x, y = shot.spot(0, 1.9 + 14 * 0.066, 0)
layers += halo(shot.at, [(0, y, 120)], "#FFD9A0", 0.30, every=6, depth=0.31)
layers += falling(30, (22, 46), [[(rect(-1.25, -1.25, 2.5, 2.5), "#FFFFFF")], [(rect(-0.85, -0.85, 1.7, 1.7), "#FFE9E0")]], L, seed=4, drift=5, sway=(3, 8), depth=0.5, alpha=0.85)
write(__file__, [*layers, shot.under("#A89E94", 0.3)], ["#2E3C80", "#5A5CA4", "#A87CB0", "#F0A08E", "#FFD08A"], [0, 0.24, 0.40, 0.54, 0.64], L, still=2)
