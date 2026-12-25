"""Writes live.json: a skyline at dusk with the stone as its tallest house, over a river. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
shot = Shot((0.5, 0.75), (0, 2.4, 20), 0, 25, 205, 136)
GLASS, WALL, QUAY, LAMP, TREE = range(5)
stone = Stone((0.0, 3.75, -1.5), 7.2, 12, 0, 0.14)
HOUSES = []
for i in range(26):
    a = -17.5 + i * 1.4
    r = [float(chance(i, k)) for k in range(5)]
    if abs(a) > 3.3 or i % 2:
        HOUSES.append((a + r[0] * 0.5, -3.2 - 2.4 * r[1] - (2.5 if abs(a) < 3.4 else 0), 0.50 + 0.32 * r[2], 2.0 + 5.0 * r[3] ** 1.2 * (1 if abs(a) > 3 else 0.5), i % 3))
LIGHTS = [(-9 + 2.0 * i, 1.25, 1.25) for i in range(10)]


def parts(x, y, z):
    yield stone.dist(x, y, z), GLASS
    d = None
    for a, b, w, h, k in HOUSES:
        if k == 0:                                               # three-sided, like the stone
            e = np.maximum(tri((x - a) / (w * 1.7), (z - b) / (w * 1.7)) * w * 1.7, np.abs(y - h * 0.5 + (x - a) * 0.35) - h * 0.5)
        elif k == 1:
            e = np.minimum(box(x - a, y - h * 0.42, z - b, w, h * 0.42, w), box(x - a, y - h * 0.5, z - b, w * 0.6, h * 0.5, w * 0.6))
        else:
            e = tube(np.hypot(x - a, z - b), y - h * 0.46, w * 0.95, h * 0.46, 0.05)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.9, WALL
    yield box(x, y - 0.14, z + 5, 30, 0.26, 6.4, 0.03), QUAY
    d = None
    for a, h, b in LIGHTS:
        e = np.minimum(stick(x, y, z, (a, 0.3, b), (a, h, b), 0.035), ball(x - a, y - h, z - b, 0.11))
        d = e if d is None else np.minimum(d, e)
    yield d, LAMP
    d = None
    for i in range(9):
        a = -8 + 2.0 * i
        e = ball(x - a, y - 0.92, z - 0.5, 0.52) - 0.16 * (rough(x * 4, y * 4, z * 4, 2) - 0.5)
        e = np.minimum(e * 0.7, stick(x, y, z, (a, 0.3, 0.5), (a, 0.7, 0.5), 0.06))
        d = e if d is None else np.minimum(d, e)
    yield d, TREE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#FFFFFF", "#4A4A88", "#8A7898", "#3A3450", "#3E6A58")])[m].copy()
    w = m == WALL
    who, near = np.zeros(len(x), int), np.full(len(x), 99.0)
    for i, (a, b, wide, h, k) in enumerate(HOUSES):
        q = np.maximum(np.abs(x - a), np.abs(z - b)) / wide
        who, near = np.where(q < near, i, who), np.minimum(near, q)
    tint = rainbow(chance(who, 9.0))
    base = np.where(w[:, None], mix(base, tint * 0.45, np.full(len(x), 0.34)) * (0.8 + 0.4 * chance(who, 4.0))[:, None], base)
    s = np.where(np.abs(n[:, 2]) > 0.6, x, z)
    a, b = np.floor(s / 0.17), np.floor(y / 0.24)
    pane = w & (np.abs(s / 0.17 - a - 0.5) < 0.32) & (np.abs(y / 0.24 - b - 0.5) < 0.30) & (np.abs(n[:, 1]) < 0.5) & (y > 0.5)
    on = pane & (chance(a, b, who) < 0.36)
    base = np.where((pane & ~on)[:, None], base * 0.55, base)
    emit = np.where(on[:, None], np.where((chance(a, b, who + 0.5) < 0.2)[:, None], rgb("#A8E0FF"), rgb("#FFCB78")) * (0.6 + 0.7 * chance(b, a, who))[:, None], 0)
    emit = np.where((m == GLASS)[:, None], stone.look(p, n, 1.15, dark="#4A4A80"), emit)
    emit = np.where(((m == LAMP) & (y > 1.1))[:, None], rgb("#FFE0A0") * 1.6, emit)
    c, k = spill((x - stone.at[0]) / stone.s, np.full_like(x, -0.2), 0.9)
    base = base + rainbow(1 - (x + 3) / 6) * ((m == QUAY) * np.exp(-np.abs(x) * 0.25) * 0.5)[:, None]
    return dict(base=base, gloss=w * 0.6, emit=emit)


sky = fade([(0, "#FF9E8C"), (0.12, "#E07AA0"), (0.32, "#8A5CB4"), (0.6, "#3C3E92"), (1, "#1A2462")])
scene = Scene(parts, surface, [((-19, 0, -9), (19, 6.6, -2.4)), ((-19, 0, -2.6), (19, 1.7, 1.7)), ((-4.8, 0, -3), (4.8, 8.1, 0))], sky, sun=(-0.7, 0.35, 0.5), warm="#FFA890", bright=0.8, cool="#6A64C0", dim=0.75, lamps=[((x, y, z), "#FFC880", 0.8) for x, y, z in LIGHTS[2:8]], water=0.0, deep="#141C50", ripple=1.1, airy=(GLASS,))


def back(o, d):
    x, y, ok = far_away(d)
    out = []
    for j, (c, w, lo, hi) in enumerate((("#B0689C", 3.4, 3, 14), ("#7C5098", 2.7, 1, 10))):
        i = np.floor(x / w + j * 0.4)
        out.append((rgb(c), ok & (y > 0) & (y < lo + (hi - lo) * chance(i, j + 3.0) ** 1.6)))
    return layer(out)


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
sheet = palette(pic, mask, (165, 0, 160, 200), 90, ("#FFFFFF",))
rows = sheet.rows(pic, mask, 0.03)
first = int(np.where(wet.mean(1) > 0.8)[0][0])
layers = shot.cut(sheet, rows[:first + 1] + ["." * shot.wide] * (len(rows) - first - 1), 0.4) + shot.water(sheet, rows, first, (10, 24, 42, 66), 0.39, (6, 4, 8, 6, 12), 0.5)
more = living(shot, scene, back, sheet, pic, mask & (np.arange(len(rows))[:, None] < first), (165, 0, 160, 200), 0.41, 14, 12, 0.10)
plane = [pixels(["x"], {"x": c}, shot.cell, 0.3, (0.5, 0.33), (a, 0), moves=[move("x", 24, -230, 230, ease="line"), move("alpha", 24, 0, 1, 1, 0), *([move("alpha", 2, 1, 0, 1)] if k else [])]) for k, (c, a) in enumerate((("#FFFFFF", 0), ("#FF5A5A", 4)))]
write(__file__, [*stars(110, 8, 0.4), *layers, *more, *plane, *glints(shot.at, [(-46, -250, 4), (8, -338, 3), (76, -110, 3), (-60, 70, 2), (50, 100, 2)], shot.cell), shot.under("#1C2258")], ["#161E58", "#34388A", "#8A5CB4", "#E07AA0", "#FF9E8C"], [0, 0.32, 0.52, 0.65, 0.73], L, still=1)
