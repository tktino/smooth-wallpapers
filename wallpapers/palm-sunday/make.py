"""Writes live.json: the road to the city gate, spread with palm branches and cloaks. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

def frond(x, y, z, at, turn, long, up, wide=0.42):
    """One palm leaf from `at`: it rises by `up` and bends down under its own weight; cut into narrow leaflets."""
    X, Z = spin(x - at[0], z - at[2], turn)
    Y = y - at[1]
    u = np.clip(X / long, 0, 1)
    line = long * (up * u - (up + 0.55) * u * u * 0.8)
    v = np.abs(Z)
    w = wide * np.sin(np.pi * np.clip(0.10 + 0.88 * u, 0, 1)) ** 0.7
    k = np.modf(np.abs(X - v * 0.9 + 9) / 0.115)[0] - 0.5
    leaf_ = np.maximum(np.maximum(np.abs(Y - line + v * 0.55) - 0.012, v - w), (np.abs(k) - 0.30 + 0.16 * v / wide) * 0.115)
    rib = np.maximum(np.hypot(Y - line, Z) - 0.022, 0)
    d = np.minimum(leaf_, rib)
    return np.maximum(d, np.maximum(-X, X - long)) * 0.6


L = 24
shot = Shot((0.5, 0.76), (0, 2.7, 17), 0, 31, 205, 140)
ROAD, WALL, LEAF, TRUNK, CLOAK, GATE = range(6)                  # metres, about
PALMS = [(-3.7, -1.6, 4.4, 5), (3.9, -2.4, 4.9, -6), (-7.4, -3.2, 5.2, -4), (8.0, -1.0, 4.4, 6), (6.2, -5.0, 5.4, 3), (-11.0, -1.4, 4.6, 5), (11.6, -4.0, 5.0, -4)]
LAID = [(-1.35, 3.1, 28, 1.9), (0.35, 2.2, 158, 1.8), (1.25, 4.4, 200, 1.9), (-0.2, 5.6, 12, 1.8), (-1.5, 6.6, 50, 1.7), (1.7, 6.9, 140, 1.8), (0.2, 0.6, 20, 1.6), (0.5, 8.2, 170, 1.7), (-0.9, -1.0, 35, 1.5)]
CLOAKS = [(-0.75, 4.3, 18, "#B8443A"), (0.85, 3.2, -14, "#3E5C9C"), (0.55, 6.6, 9, "#C8923C"), (-0.35, 1.7, -8, "#6E4A86"), (-1.0, 8.0, -20, "#4E8068")]


def lie(x, z):
    return 0.03 * rough(x * 1.2, z * 1.2, 2.0)


def parts(x, y, z):
    yield y - lie(x, z), ROAD
    # the wall of the city with its towers and an open gate
    w = box(x, y - 1.75, z + 7.6, 22, 1.75, 0.5)
    for a in (-2.35, 2.35):
        w = np.minimum(w, box(x - a, y - 2.45, z + 7.2, 1.05, 2.45, 1.0, 0.03))
    over = box(x, y - 3.6, z + 7.3, 1.4, 0.72, 0.8)
    w = np.minimum(w, over)
    top = np.where(np.abs(x) < 3.5, np.where(np.abs(x) < 1.32, 4.32, 4.9), 3.5)
    tooth = np.maximum(np.maximum(np.abs(np.modf(np.abs(x + 30.35) / 0.70)[0] - 0.5) * 0.70 - 0.21, np.abs(y - top - 0.18) - 0.20), np.where(np.abs(x) < 3.5, np.abs(z + 6.35) - 0.16, np.abs(z + 7.2) - 0.16))
    arch = np.where(y > 2.0, np.hypot(x, y - 2.0) - 1.12, np.abs(x) - 1.12)
    yield np.maximum(np.minimum(w, tooth * 0.8), -np.maximum(arch, np.abs(z + 7) - 3)), WALL
    yield np.maximum(np.maximum(np.abs(np.abs(x) - 1.55 + (z + 6.2) * 0.35) - 0.05, np.abs(z + 5.75) - 0.52), y - 2.6), GATE
    d, t = None, None
    for i, (a, b, h, lean) in enumerate(PALMS):
        X = x - a - math.sin(math.radians(lean)) * np.clip(y, 0, 9) ** 1.4 * 0.45
        q = np.hypot(X, z - b)
        e = np.maximum(q - 0.17 - 0.025 * np.abs(np.modf(y / 0.20)[0] - 0.5) * 2 + 0.012 * y, y - h)
        t = e if t is None else np.minimum(t, e)
        cx = a + math.sin(math.radians(lean)) * h ** 1.4 * 0.45
        near = np.maximum(np.hypot(np.hypot(x - cx, y - h), z - b) - 2.5, 0.3)
        k = near < 0.8
        e = np.array(near)
        if k.any():
            g = np.full(int(k.sum()), 9.0)
            for j in range(13):
                g = np.minimum(g, frond(x[k], y[k], z[k], (cx, h - 0.05, b), j * 137.5 + i * 40, 1.7 + 0.5 * float(chance(j, i)), (0.95, 0.45, 0.05)[j % 3], 0.40))
            e[k] = g
        d = e if d is None else np.minimum(d, e)
    yield t, TRUNK
    for j, (a, b, turn, long) in enumerate(LAID):                # on the road
        X, Z = spin(x - a, z - b, turn)
        u = np.clip(X / long, 0, 1)
        v = np.abs(Z + 0.12 * np.sin(u * 3) * (1 if j % 2 else -1))
        wide = 0.50 * np.sin(np.pi * np.clip(0.16 + 0.80 * u, 0, 1)) ** 0.8 * (0.86 + 0.14 * np.cos(np.floor((X - v * 1.3 + 9) / 0.19) * 2.3))
        k = np.modf(np.abs(X - v * 1.3 + 9) / 0.19)[0] - 0.5
        q = np.maximum(np.maximum(v - wide, (np.abs(k) - 0.33 * (1 - 0.75 * np.clip(v / 0.5, 0, 1))) * 0.19 * 0.62), np.maximum(-X, X - long))
        q = np.minimum(q, np.maximum(v - 0.022, np.maximum(-X, X - long)))
        e = np.maximum(q, np.abs(y - 0.075 - 0.05 * np.sin(u * 3) + 0.05 * v) - 0.016) * 0.6
        d = np.minimum(d, e)
    yield d, LEAF
    c = None
    for a, b, turn, _ in CLOAKS:
        X, Z = spin(x - a, z - b, turn)
        e = np.maximum(np.maximum(np.abs(X) - 0.62 - 0.05 * np.sin(Z * 7), np.abs(Z) - 0.48 - 0.05 * np.sin(X * 6)), np.abs(y - 0.045 - 0.022 * np.sin(X * 9 + Z * 4)) - 0.022) * 0.7
        c = e if c is None else np.minimum(c, e)
    yield c, CLOAK


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8B988", "#E8CFA0", "#5E9A3C", "#9A7248", "#FFFFFF", "#8A5A34")])[m].copy()
    r = m == ROAD
    i = np.floor(z / 0.62)
    j = np.floor(x / 0.85 + 0.5 * (i % 2))
    f, g = np.modf(np.abs(x / 0.85 + 0.5 * (i % 2) + 40))[0], np.modf(np.abs(z / 0.62 + 40))[0]
    way = np.abs(x) < 2.35 + 0.18 * np.sin(z * 1.7)
    slab = rgb("#E4CDA4") * (0.76 + 0.34 * chance(i, j))[:, None] * np.where((np.minimum(f, 1 - f) < 0.05) | (np.minimum(g, 1 - g) < 0.07), 0.66, 1)[:, None]
    dry = mix(rgb("#C8A468"), rgb("#9A9A54"), step(0.45, 0.62, rough(x * 0.8, z * 0.8, 6.0)))
    base = np.where(r[:, None], np.where(way[:, None], slab, dry) * (0.8 + 0.4 * rough(x * 6, z * 6))[:, None], base)
    w = m == WALL
    s = np.where(np.abs(n[:, 0]) > 0.6, z, x)
    i = np.floor(y / 0.34)
    a = s / 0.72 + 0.5 * (i % 2) + 0.2 * chance(i, 3.0)
    f, g = np.modf(np.abs(a + 60))[0], np.modf(np.abs(y / 0.34 + 20))[0]
    base = np.where(w[:, None], base * (0.74 + 0.36 * chance(np.floor(a), i))[:, None] * np.where((np.minimum(f, 1 - f) < 0.05) | (np.minimum(g, 1 - g) < 0.09), 0.70, 1)[:, None] * (0.85 + 0.3 * rough(x * 3, y * 3, z * 3))[:, None], base)
    ring = w & (z > -6.7) & (y > 0.3) & (np.abs(np.where(y > 2.0, np.hypot(x, y - 2.0), np.abs(x)) - 1.29) < 0.17)
    base = np.where(ring[:, None], rgb("#F6E4BC") * (0.8 + 0.3 * chance(np.floor(np.arctan2(y - 2, x) * 4.5), 2.0))[:, None], base)
    base = np.where((m == LEAF)[:, None], base * (0.70 + 0.65 * rough(x * 3, z * 3, y * 3))[:, None], base)
    for a, b, turn, c in CLOAKS:
        X, Z = spin(x - a, z - b, turn)
        on = (m == CLOAK) & (np.abs(X) < 0.72) & (np.abs(Z) < 0.58)
        band = (np.abs(np.abs(X) - 0.50) < 0.035) | (np.abs(np.abs(X) - 0.42) < 0.015)
        base = np.where(on[:, None], np.where(band[:, None], rgb("#F2DFB8"), rgb(c)), base)
    return dict(base=base, thin=(m == LEAF) * 0.6)


sky = fade([(0, "#F6E6C4"), (0.15, "#CDE0E4"), (0.5, "#7FB4DC"), (1, "#4A8CC8")])
scene = Scene(parts, surface, [((-24, -0.05, -9), (24, 0.25, 11)), ((-24, 0, -8.4), (24, 5.4, -5)), ((-13.5, 0, -7.5), (14, 7.0, 1.6))], sky, sun=(-0.55, 0.62, 0.48), warm="#FFE4B4", bright=1.3, cool="#90B0E0", dim=0.62)


def back(o, d):
    x, y, ok = far_away(d)
    # the city behind the wall: flat roofs, small domes, cypresses, and a hill
    hill = ok & (y < 13 + 5 * np.cos(x * 0.045 + 0.4) + 1.2 * rough(x * 0.3, 2.0))
    out = [(mix(rgb("#D8C49A"), rgb("#B8B888"), rough(x * 0.35, y * 0.7)), hill)]
    for row, (lo, hi, w, c) in enumerate(((12, 17.5, 4.6, "#E8D4AC"), (9, 14.5, 5.4, "#F0DCB2"))):
        i = np.floor(x / w + row * 0.5)
        f = (np.modf(np.abs(x / w + row * 0.5 + 60))[0] - 0.5) * w
        top = lo + (hi - lo) * chance(i, row + 1.0)
        shade = np.where(f > w * 0.22, 0.78, 1)[:, None] * (0.85 + 0.25 * chance(i, 5.0))[:, None]
        win = (np.abs(np.abs(f) - 1.0) < 0.28) & (np.abs(y - top + 1.7) < 0.55)
        dome = (chance(i, row + 7.0) < 0.35) & (np.hypot(f, (y - top) * 1.1) < w * 0.33)
        out += [(rgb(c) * shade * 0.95, ok & dome), (rgb(c) * shade, ok & (y < top) & (np.abs(f) < w * 0.47)), (rgb("#7A6450"), ok & win)]
    for a, h in ((-19, 20), (-16.6, 17.5), (13.5, 18.5), (25, 21), (-34, 19), (38, 18), (-47, 20)):
        k = np.clip((h - y) / 9.0, 0, 1)
        out.append((rgb("#4E6E42") * (0.75 + 0.5 * rough(x * 2, y * 2))[:, None], ok & (y < h) & (np.abs(x - a) < 1.25 * np.sqrt(k) * (1 - 0.3 * k))))
    # the street inside the gate, in shade, with steps and awnings
    gate = ok & (np.abs(x) < 5.2) & (y < 7.5)
    f = np.abs(x)
    lane = f < 1.2 + 0.30 * np.clip(3.5 - y, 0, 9)
    wall_ = rgb("#B89468") * (0.62 + 0.10 * (np.floor(y / 0.8 + x * 0.1) % 2) + 0.22 * np.clip(f / 5, 0, 1))[:, None]
    step_ = rgb("#E0C898") * (0.70 + 0.28 * (np.modf(np.abs(y + 40) / 0.55)[0] > 0.4))[:, None]
    out += [(wall_, gate), (rgb("#F4E4C0"), gate & (f < 1.2) & (y > 2.6)), (step_, gate & lane & (y < 2.6)), (rgb("#B8443A") * (0.8 + 0.3 * (np.floor(x / 0.35) % 2))[:, None], gate & (x > 0.9) & (x < 3.6) & (np.abs(y - 4.6 + 0.35 * (x - 0.9)) < 0.45)), (rgb("#3E5C9C") * (0.8 + 0.3 * (np.floor(x / 0.35) % 2))[:, None], gate & (x < -1.1) & (x > -3.8) & (np.abs(y - 3.8 - 0.35 * (x + 1.1)) < 0.4))]
    return layer(out)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90, keep=("#4A6CA8", "#3A5488", "#7A5494", "#5E4074"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
# ---- two doves cross the sky, leaves blow over the road, light moves with the haze
dove = [["..x.....x..", "...x...x...", "....xxx....", ".....x....."], ["...........", ".xx.....xx.", "...xxxxx...", ".....x....."], ["...........", "....xxx....", "..xxxxxxx..", ".x...x...x."], ["...........", ".xx.....xx.", "...xxxxx...", ".....x....."]]
birds = [l for p, y in ((0, -262), (0.03, -276), (0.5, -240)) for l in frames(dove, {"x": "#FFFFFF"}, shot.cell, 0.8, 0.3, shot.at, (0, y), moves=[move("x", 24, 240, -240, phase=p, ease="line"), move("y", 12, 0, -14, 0, phase=p)])]
bits = []
for i in range(9):
    a = float(chance(i, 3.0))
    bits.append(pixels([".x.", "xxo", ".o."] if i % 2 else ["xx.", ".xo"], {"x": "#8CC050", "o": "#5E9A3C"}, shot.cell, 0.7, shot.at, (0, round(-90 + 200 * a, 1)), moves=[move("x", 24 / (1 + i % 2), -230, 230, phase=i / 9, ease="line"), move("y", 6, 0, -9, 0, phase=a), move("turn", 6, 0, 360, ease="line")]))
write(__file__, [*halo(shot.at, [(-150, -215, 190)], "#FFF6D8", 0.5, every=12, depth=0.1), *birds, *layers, *bits, shot.under("#C09A62")], ["#3E80BE", "#6FA8D8", "#B8D6E4", "#F6E6C4"], [0, 0.30, 0.52, 0.66], L, still=3)
