"""Writes live.json: a wooden boat whose sail is the stone, on a calm sea at sunset. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
shot = Shot((0.5, 0.745), (0, 1.9, 15), 0, 34, 190, 140)
GLASS, HULL, DECK, WOOD, BRASS = range(5)
stone = Stone((0.10, 3.25, 0.0), 4.3, 8, 6, 0.09)


def parts(x, y, z):
    yield stone.dist(x, y, z), GLASS
    t = np.clip((x + 2.6) / 5.4, 0, 1)
    wide = 0.80 * np.clip(np.sin(np.pi * np.clip(t * 0.86 + 0.14, 0, 1)), 0.001, 1) ** 0.7
    rail = 0.62 + 0.42 * (t - 0.45) ** 2 * 3
    low = -0.5
    body = np.maximum(np.abs(z) - wide * np.clip((y - low) / (rail - low), 0.05, 1) ** 0.45, np.maximum(y - rail, low - y))
    body = np.maximum(body, np.maximum(x - 2.8 + (rail - y) * 0.55, -2.5 - x)) * 0.55
    inner = np.maximum(np.abs(z) - wide + 0.12, np.maximum(0.40 - y, np.abs(x) - 2.2))
    yield np.maximum(body, -inner * 0.55), HULL
    yield np.maximum(np.maximum(np.abs(y - 0.42) - 0.03, np.abs(z) - wide + 0.1), np.abs(x) - 2.2) * 0.6, DECK
    yield stick(x, y, z, (-0.06, 0.3, -0.20), (-0.06, 5.65, -0.20), 0.085, 0.05), WOOD
    yield stick(x, y, z, (-1.75, 1.32, -0.05), (1.75, 1.18, -0.05), 0.06), WOOD
    yield stick(x, y, z, (2.3, 0.8, 0), (3.5, 1.15, 0), 0.06, 0.035), WOOD
    yield np.minimum(stick(x, y, z, (3.4, 1.12, 0), (-0.06, 5.55, -0.2), 0.014), stick(x, y, z, (-2.45, 0.85, 0), (-0.06, 5.55, -0.2), 0.014)), WOOD
    yield turned(np.hypot(x + 2.05, z), y, [(0.75, 0.10), (0.80, 0.12), (0.86, 0.10), (1.05, 0.11), (1.10, 0.13), (1.18, 0.03)]), BRASS


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#FFFFFF", "#F2EAE0", "#B87848", "#8A5432", "#EDB548")])[m].copy()
    h = m == HULL
    base = np.where((h & (y < 0.10))[:, None], rgb("#B8344A"), np.where((h & (np.abs(y - 0.15) < 0.05))[:, None], rgb("#24407A"), base))
    plank = np.abs(np.modf(np.abs(y + 3) / 0.17)[0] - 0.5) > 0.44
    base = np.where((h & plank)[:, None], base * 0.72, base)
    base = np.where((m == DECK)[:, None], base * np.where(np.modf(np.abs(z + 5) / 0.14)[0] < 0.12, 0.6, 1)[:, None], base)
    base = base * (0.88 + 0.24 * rough(x * 5, y * 9, z * 5))[:, None]
    emit = np.where((m == GLASS)[:, None], stone.look(p, n, 1.1, dark="#D8A0B8"), 0)
    return dict(base=base, metal=(m == BRASS) * 0.9, gloss=h * 0.3, emit=emit)


sky = fade([(0, "#FFC890"), (0.12, "#FF9A90"), (0.35, "#C078B8"), (0.65, "#5A58B0"), (1, "#2C3A88")])
scene = Scene(parts, surface, [((-3, -0.5, -1.2), (3.7, 1.7, 1.2)), ((-2.8, 1.0, -0.8), (3.6, 5.8, 0.8))], sky, sun=(-0.55, 0.40, 0.60), warm="#FFC090", bright=1.1, cool="#8878D0", dim=0.75, water=0.0, deep="#1C2C68", ripple=1.0, airy=(GLASS,))


def back(o, d):
    x, y, ok = far_away(d)
    r = np.hypot(x + 15, y - 4.0)
    isle = lambda at, wide, high, k: (y > 0) & (y < high * np.clip(1 - ((x - at) / wide) ** 2, 0, 1) ** 0.7 * (0.75 + 0.5 * rough(x / 3 + k, 2.0)))
    return layer([(rgb("#FFF0C8") * 1.5, ok & (r < 5.4) & (y > 0)), (rgb("#A8709C"), ok & isle(34, 24, 6.5, 0.0)), (rgb("#7C5490"), ok & isle(-42, 20, 5.0, 4.0)), (rgb("#8A5C94"), ok & isle(52, 16, 5.0, 9.0))])


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
sheet = palette(pic, mask, (165, 4, 160, 190), 90, ("#FFFFFF",))
rows = sheet.rows(pic, mask, 0.03)
first = int(np.where(wet.mean(1) > 0.55)[0][0]) + 26
layers = shot.cut(sheet, rows[:first + 1] + ["." * shot.wide] * (len(rows) - first - 1), 0.4) + shot.water(sheet, rows, first, (14, 30, 50, 74), 0.39, (6, 4, 8, 6, 12))
more = living(shot, scene, back, sheet, pic, mask & (np.arange(len(rows))[:, None] < first), (165, 4, 160, 190), 0.41, 14, 12, 0.08)
sun_ = (-15 / 100 * 15 * shot.scale * shot.cell, -(1.9 + 4 / 100 * 15) * shot.scale * shot.cell)
gull = [".x...x.", "x.x.x.x", "...x..."]
birds = [pixels(gull, {"x": "#4A3A78"}, shot.cell, 0.3, shot.at, (a, b), moves=[move("x", 24, -260, 260, phase=p, ease="line"), move("alpha", 24, 0, 0.8, 0.8, 0, phase=p), move("y", 6, 0, -5, 0, phase=p)]) for a, b, p in ((0, -250, 0), (22, -262, 0.02), (-90, -215, 0.5))]
write(__file__, [*stars(60, 9, 0.35), *halo(shot.at, [(*sun_, 150)], "#FFE0A8", 0.5, every=12, depth=0.1), *birds, *layers, *more, *glints(shot.at, [(-52, -210, 4), (4, -318, 3), (70, -140, 3), (-80, 60, 2), (90, 90, 2)], shot.cell), shot.under("#2C2C68")], ["#26327C", "#4C4CA4", "#B070B4", "#FF9A90", "#FFC890"], [0, 0.32, 0.52, 0.64, 0.72], L, still=1)
