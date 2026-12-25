"""Writes live.json: a warm kitchen where the spoon stirs, a teapot pours and cups float, with nobody there. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 3.1, 13), 0, 38, 205, 95)
FLOOR, WALL, STONE_, FIRE, IRON, SOUP, WOOD, COPPER, GARLIC, HERB, CLOTH, PLATE, LOG, HOOD = range(14)


def parts(x, y, z):
    yield y, FLOOR
    yield z + 1.9, WALL
    # the hearth: a stone arch with a hood over it
    m = np.maximum(box(x, y - 1.12, z + 1.35, 1.75, 1.12, 0.62, 0.02), -np.maximum(arched(x, y, 1.18, 0.16, 0.86), -1.62 - z))
    m = np.minimum(m, box(x, y - 0.08, z + 0.95, 1.85, 0.08, 0.72, 0.02))
    yield m, STONE_
    yield box(x, y - 2.30, z + 1.28, 1.98, 0.075, 0.76, 0.02), WOOD
    yield np.maximum(np.maximum(np.abs(x) - np.interp(y, [2.37, 3.6, 5], [1.55, 0.72, 0.72]), np.abs(z + 1.45) - 0.48), 2.37 - y) * 0.8, HOOD
    d = None
    for i, (a, b, h, g) in enumerate(((-0.55, -1.15, 0.26, 0.10), (0.50, -1.10, 0.26, -0.12), (0.0, -0.95, 0.28, 0.03), (0.05, -1.25, 0.44, -0.2))):
        X, Y = spin(x - a, y - h, g * 57)
        e = np.maximum(np.hypot(Y, z - b) - 0.115, np.abs(X) - 0.52)
        d = e if d is None else np.minimum(d, e)
    yield d, LOG
    # the pot hangs from a chain
    r = np.hypot(x, z + 0.92)
    pot = np.maximum(turned(r, y - 0.78, [(0, 0.30), (0.10, 0.52), (0.34, 0.64), (0.62, 0.56), (0.70, 0.62), (0.76, 0.62)], False), -turned(r, y - 0.90, [(0, 0.28), (0.22, 0.56), (0.52, 0.50), (0.70, 0.52)], False))
    ringy = np.maximum(np.hypot(np.hypot(x, y - 1.44) - 0.56, z + 0.92) - 0.022, 1.44 - y)
    yield np.minimum(np.minimum(pot, ringy), np.hypot(x + 0.012 * np.sin(y * 60), z + 0.92 + (y < 2.0) * 0) - 0.022 + 9 * (y > 2.24) + 9 * (y < 1.98)), IRON
    yield tube(r, y - 1.36, 0.52, 0.03), SOUP
    # copper pans on a bar, shelves with plates and jars
    q = np.abs(x)
    yield np.minimum(box(q - 3.05, y - 2.62, z + 1.62, 0.95, 0.045, 0.30), box(q - 3.05, y - 1.55, z + 1.62, 0.95, 0.045, 0.30)), WOOD
    c = None
    for i, (a, s) in enumerate(((2.45, 0.24), (2.98, 0.19), (3.45, 0.26))):
        e = np.maximum(np.hypot(q - a, y - 2.02 + 0.02 * i) - s, np.abs(z + 1.66) - 0.07)
        e = np.minimum(e, box(q - a, y - 2.36, z + 1.70, 0.03, 0.22, 0.02))
        c = e if c is None else np.minimum(c, e)
    yield c, COPPER
    p_ = None
    for i, (a, s) in enumerate(((2.40, 0.24), (2.85, 0.24), (3.30, 0.24), (3.72, 0.20))):
        e = np.maximum(np.hypot(q - a, y - 2.68 - s) - s, np.abs(z + 1.78 - (y - 2.68) * -0.10) - 0.025)
        p_ = e if p_ is None else np.minimum(p_, e)
    for i, a in enumerate((2.4, 2.75, 3.12, 3.5)):
        rr = np.hypot(q - a, z + 1.60)
        p_ = np.minimum(p_, np.maximum(turned(rr, y - 1.595, [(0, 0.09), (0.05, 0.13), (0.24, 0.145)], False), -tube(rr, y - 1.75, 0.115, 0.10)))
    yield p_, PLATE
    g = None
    for i in range(4):                                           # garlic and herbs hang from the mantel
        a = (-1.72, -1.50, 1.52, 1.76)[i]
        for k in range(3):
            e = ball(x - a - 0.05 * (k % 2), y - 2.08 + 0.17 * k, z + 0.55, 0.085, 0.095, 0.085)
            g = e if g is None else np.minimum(g, e)
    yield g, GARLIC
    # two small tables with bread and apples; the middle stays free, to see the fire
    top = box(np.abs(x) - 2.30, y - 0.98, z - 1.30, 0.92, 0.055, 0.58, 0.02)
    legs = box(np.abs(np.abs(x) - 2.30) - 0.80, y - 0.48, np.abs(z - 1.30) - 0.46, 0.07, 0.48, 0.07)
    yield np.minimum(top, legs), WOOD
    yield np.minimum(box(x + 1.86, y - 0.92, z - 1.90, 0.40, 0.13, 0.02), box(x + 1.86, y - 1.045, z - 1.30, 0.40, 0.012, 0.60)), CLOTH
    b = ball(x - 2.28, y - 1.18, z - 1.15, 0.42, 0.20, 0.24)
    b = np.maximum(b, -np.maximum(np.abs(np.modf(np.abs((x - 2.28) * 3.6 + (z - 1.3) + 20))[0] - 0.5) / 3.6 - 0.018, 1.30 - y))
    yield b, LOG + 20
    yield box(x - 2.28, y - 1.05, z - 1.17, 0.58, 0.02, 0.34, 0.01), WOOD
    v = np.min([ball(x - 1.52 - 0.26 * i, y - 1.17 + 0.01 * i, z - 1.52 - 0.10 * (i % 2), 0.15, 0.14, 0.15) for i in range(3)], 0)
    yield v, 40
    yield np.min([stick(x, y, z, (-2.75 + 0.1 * i, 1.10, 1.55 - 0.1 * i), (-2.35 + 0.05 * i, 1.08, 1.30 + 0.14 * i), 0.075, 0.02) for i in range(3)], 0), 41


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#8A6A56", "#9C7666", "#9A8E86", "#FF9A32", "#3A3A46", "#E8A23A", "#7E4E30", "#D8763A", "#F6EEDC", "#5E8A4A", "#C8404A", "#E8EEF4", "#5A3A28", "#C8A88A"]
    base = np.stack([rgb(c) for c in tab + ["#808080"] * 18 + ["#D89A4E"] * 8 + ["#E8483A", "#F28A2E"]])[m].copy()
    emit = np.zeros_like(base)
    f = m == FLOOR
    i, j = np.floor(x / 0.55), np.floor(z / 0.55)
    gap = np.maximum(np.abs(x / 0.55 - i - 0.5), np.abs(z / 0.55 - j - 0.5)) > 0.46
    base = np.where(f[:, None], np.where(((i + j) % 2 == 0)[:, None], rgb("#A8705A"), rgb("#D8BC98")) * (0.72 + 0.35 * chance(i, j) + 0.2 * (rough(x * 5, z * 5) - 0.5))[:, None] * np.where(gap, 0.6, 1)[:, None], base)
    w = m == WALL
    tile = w & (y < 1.50)
    a, b = np.modf(np.abs(x / 0.26 + 40))[0] - 0.5, np.modf(np.abs(y / 0.26))[0] - 0.5
    t = np.where(((np.floor(x / 0.26 + 40) + np.floor(y / 0.26)) % 2 == 0)[:, None], rgb("#F0E6D4"), np.where((np.abs(a) + np.abs(b) < 0.34)[:, None], rgb("#3A72A8"), rgb("#F0E6D4")))
    base = np.where(w[:, None], base * (0.95 if NIGHT else 1.2) * (0.88 + 0.22 * rough(x * 2.2, y * 2.2))[:, None], base)
    base = np.where(tile[:, None], t * np.where(np.maximum(np.abs(a), np.abs(b)) > 0.45, 0.7, 1)[:, None], base)
    s = (m == STONE_) | (m == HOOD)
    base = np.where(s[:, None], base * blocks(p, n, 0.55, 0.28, 0.04)[:, None], base)
    inside = (m == STONE_) & (np.abs(x) < 1.16) & (z < -0.8) & (y > 0.17) & (y < 2.0)
    base = np.where(inside[:, None], base * 0.35, base)
    base = np.where((m == WOOD)[:, None], base * grain(p, 0.7)[:, None], base)
    l = m == LOG
    base = np.where(l[:, None], base * grain(p, 1.0)[:, None], base)
    ember = l & (rough(x * 9, y * 9, z * 9, 3) > 0.50)
    emit = np.where(ember[:, None], rgb("#FF6A20") * 1.1, emit)
    q = m == SOUP
    r, g = np.hypot(x, z + 0.92), np.arctan2(z + 0.92, x)
    c = mix(rgb("#E8902A"), rgb("#FFD060"), 0.5 + 0.5 * np.sin(g * 2 + r * 14))
    c = np.where((chance(np.floor(x * 9), np.floor(z * 9)) < 0.14)[:, None], rgb("#6AAE4A"), c)
    base = np.where(q[:, None], c, base)
    emit = np.where(q[:, None], c * 0.35, emit)
    pl = m == PLATE
    ring_ = pl & (y > 2.6) & (np.abs(np.hypot(np.min([np.abs(np.abs(x) - a) for a in (2.40, 2.85, 3.30, 3.72)], 0), y - 2.92) - 0.18) < 0.022)
    base = np.where((ring_ | pl & (y < 2.0) & (np.abs(y - 1.76) < 0.025))[:, None], rgb("#3A72A8"), base)
    k = m == CLOTH
    c = np.where(((np.floor(x / 0.12 + 40) + np.floor((z + y) / 0.12 + 40)) % 2 == 0)[:, None], rgb("#C8404A"), rgb("#F8EADC"))
    base = np.where(k[:, None], c, base)
    d = m == LOG + 20
    base = np.where(d[:, None], mix(rgb("#B8662E"), rgb("#F0C07A"), rough(x * 6, y * 9, z * 6)), base)
    return dict(base=base, emit=emit, gloss=(m == COPPER) * 0.9 + (m == IRON) * 0.35 + f * 0.25 + pl * 0.3 + (m == 40) * 0.5)


scene = Scene(parts, surface, [((-8.2, -0.02, -1.95), (8.2, 6.9, 2.1)), ((-8.2, -0.02, 2.0), (8.2, 0.05, 6.5))], fade([(0, "#38242E"), (1, "#241A2E")]), sun=(0.40, 0.55, 0.74), warm="#A8A8E0", bright=0.50, cool="#6A5088", dim=0.58, lamps=[((0, 0.75, -0.25), "#FF8A30", 3.0), ((-2.8, 3.2, 1.6), "#FFB860", 2.0), ((2.8, 3.2, 1.6), "#FFB860", 2.0)], airy=(LOG,))
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 44)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
fx, fy = shot.spot(0, 0.32, -0.75)
layers += halo(shot.at, [(round(fx, 1), round(fy - 22, 1), 120)], "#FF9A40", 0.36)
for i, (a, s) in enumerate(((-30, 0.95), (-11, 1.25), (12, 1.15), (31, 0.85))):
    layers += burning(shot.at, (round(fx + a, 1), round(fy + 2, 1)), shot.cell, s, i * 0.27, 0.42, (0.75, 1.0, 0.8, 1.0)[i])
# the spoon goes round in the pot by itself
sx, sy = shot.spot(0, 1.40, -0.92)
spoon = ["..ab..", ".aabb.", ".aabb.", ".aabb.", "..ab..", *["..ab.."] * 20]
layers.append(pixels(spoon, {"a": "#D8A468", "b": "#8A5A34"}, shot.cell, 0.45, shot.at, (round(sx, 1), round(sy, 1)), (0.5, 0.96), moves=[*along(4, lambda t: (17 * math.cos(6.28319 * t), 3.5 * math.sin(6.28319 * t)), 24, turn=False), move("turn", 4, *[round(13 * math.cos(6.28319 * k / 16), 2) for k in range(17)], ease="line")]))
puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
layers += [pixels(puff, {"x": "#F4E4D8"}, shot.cell, 0.46, shot.at, (round(sx + 8 * (q % 3 - 1), 1), round(sy - 4, 1)), moves=[move("y", 8, 0, -96, phase=q / 5, ease="line"), move("x", 8, 0, 8, -7, 5, phase=q / 5), move("scale", 8, 0.6, 2.4, phase=q / 5, ease="line"), move("alpha", 8, (0, 0), (0.15, 0.32), (0.6, 0.16), (1, 0), phase=q / 5)]) for q in range(5)]
# a teapot that pours, over a cup on the cloth
tx, ty = shot.spot(-2.02, 1.95, 1.35)
cx, cy = shot.spot(-1.60, 1.06, 1.45)
POT_ = [".........kk.........", "........bbbb........", "......bbbbbbbb......", ".hhh.bwbbbbbbbb.....", "h..hbwwbbbbbbbbb..ss", "h...bwbbbbbbbbbbbsss", "h...bbbyybbyybbbbss.", "h..hbbyyyyyyyybbbs..", ".hhhbbbyybbyybbbb...", "....dbbbbbbbbbbd....", ".....dddddddddd.....", "......dddddddd......"]
CUP_ = [".wwwwwwww....", "wttttttttw...", "wwwwwwwwwwhh.", "wwbwwbwwbw.h.", ".wwwwwwwwwhh.", ".dwwwwwwwd...", "..dddddd.....", ".wwwwwwwwww.."]
tilt = [move("turn", 12, (0, 4), (0.25, 4), (0.36, 34), (0.64, 34), (0.75, 4), (1, 4)), move("y", 6, -3, 3, -3)]
layers.append(pixels(POT_, {"k": "#F6D070", "b": "#3E8A9A", "w": "#A8E0E8", "y": "#F6D070", "d": "#2A6070", "h": "#2A6070", "s": "#3E8A9A"}, 1.9, 0.6, shot.at, (round(tx, 1), round(ty, 1)), moves=tilt))
layers.append(pixels(["a", "b"] * 13, {"a": "#C87A3A", "b": "#E8A050"}, 1.9, 0.58, shot.at, (round(tx + 21, 1), round(ty + 16, 1)), (0.5, 0), moves=[move("alpha", 12, (0, 0), (0.38, 1), (0.62, 0), (1, 0), ease="step"), move("y", 1, 0, 3.8, ease="line")]))
layers.append(pixels(CUP_, {"w": "#F8F2E8", "t": "#C87A3A", "b": "#D8505A", "d": "#C8BCB0", "h": "#F8F2E8"}, 1.9, 0.59, shot.at, (round(tx + 24, 1), round(cy, 1)), (0.45, 1)))
for i, (a, b, c) in enumerate(((-2.35, 2.95, "#D8505A"), (2.25, 2.75, "#3E8A9A"), (1.45, 1.80, "#E8A03A"))):   # and cups that float
    x, y = shot.spot(a, b, 0.6)
    layers.append(pixels(CUP_, {"w": "#F8F2E8", "t": "#6A4028", "b": c, "d": "#C8BCB0", "h": "#F8F2E8"}, 1.8, 0.6, shot.at, (round(x, 1), round(y, 1)), moves=[move("y", (6, 8, 4)[i], -6, 6, -6, phase=i * 0.3), move("x", 12, -5, 5, -5, phase=i * 0.4), move("turn", (8, 6, 12)[i], -9, 9, -9, phase=i * 0.21)]))
layers += twinkles(shot.at, shot.cell, [(round(tx + 6, 1), round(ty - 22, 1), 3), (round(sx + 20, 1), round(sy - 40, 1), 2), (round(cx + 60, 1), round(cy - 70, 1), 3), (round(cx - 120, 1), round(cy - 110, 1), 2)])
write(__file__, layers + [shot.under("#2E2028" if NIGHT else "#9A7060")], [PLAIN_, PLAIN_], [0, 1], L, still=5)
