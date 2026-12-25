"""Writes live.json: the stone opens into seven slices that turn into towers, a whole city rises around them, and folds back into the stone. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 16
CELL, AT, K = 5 / 3, (0.5, 0.60), 82.0
OPEN, CLOSE = 0.13, 0.78
GROUND = 96                                                      # units below the middle: where the city stands
P = Plate(112, 56, 56, K)
u, v = P.u, P.v
pic, mask = P.look(glass(u, v), tri(u, v))


def tower(w, h, c, seed, crown):
    """A tower of colored glass: floors, windows with light, a bright edge and a roof of its own."""
    G = Plate(w, h + 26, 0, 1.0)
    x, y = G.u, G.v
    half = w / 2 - 1
    top = h - 0.0
    if crown == 0:
        roof = top - np.abs(x) * 0.9 + half * 0.45
    elif crown == 1:
        roof = top + np.sqrt(np.clip(1 - (x / half) ** 2, 0, 1)) * half * 0.8
    elif crown == 2:
        roof = top + 6 - 6 * (np.abs(x) > half * 0.62) - 5 * (np.abs(x) > half * 0.85)
    else:
        roof = top + (x + half) * 0.55
    d = np.maximum(np.abs(x) - half, y - roof)
    mast = (np.abs(x) < 0.8) & (y < top + 23) & (y > top - 2) & (crown < 3)
    base = COLORS[c] * 0.42 + V(0.02, 0.02, 0.05)
    shade = 0.50 + 0.55 * step(half, -half, x)
    col = base * (shade * (0.55 + 0.6 * np.clip(y / h, 0, 1)))[..., None]
    fx, fy = np.modf((x + half) / 4.0)[0], np.modf(np.abs(y + 0.5) / 5.0)[0]
    pane = (np.abs(fx - 0.5) < 0.30) & (np.abs(fy - 0.5) < 0.30) & (np.abs(x) < half - 1.5) & (y < roof - 3)
    k = chance(np.floor((x + half) / 4.0), np.floor(np.abs(y + 0.5) / 5.0), seed)
    glow_ = np.where((k < 0.42)[..., None], V(1.5, 1.15, 0.55), np.where((k < 0.55)[..., None], COLORS[c] * 1.5 + 0.25, base * 0.35))
    col = np.where(pane[..., None], glow_, col)
    edge = np.exp(-((x + half - 1.0) / 0.9) ** 2) + 0.5 * np.exp(-((y - roof + 1.0) / 0.8) ** 2)
    col = mix(col, COLORS[c] * 0.8 + 0.9, np.clip(edge, 0, 1) * 0.75)
    col = np.where(mast[..., None], V(0.8, 0.85, 1.0), col)
    return G.look(col, np.where(mast, -1.0, d))


FRONT = [(-153, 26, 62, 0, 2), (-104, 28, 92, 1, 0), (-54, 28, 116, 2, 1), (0, 32, 146, 3, 0), (54, 28, 122, 4, 2), (104, 28, 88, 5, 1), (153, 26, 66, 6, 3)]
REAR = [(-178, 24, 84, 6, 3), (-129, 22, 104, 4, 1), (-79, 22, 134, 5, 2), (-28, 22, 152, 0, 3), (28, 22, 158, 6, 1), (80, 22, 140, 1, 0), (129, 22, 100, 2, 2), (180, 24, 78, 3, 0)]
pics = [(pic, mask)] + [tower(w, h, c, 3.0 + i, k) for i, (_, w, h, c, k) in enumerate(FRONT)]
rear = []
for i, (_, w, h, c, k) in enumerate(REAR):
    p, m = tower(w, h, c, 23.0 + i, k)
    rear.append((p * 0.50 + np.array([0.07, 0.06, 0.17]), m))
# ---- the square in front: wet stone that shows the lights
Q = Plate(486, 0, 100, 1.0, 2)
x, deep = Q.u, -Q.v
wave = (rough(x * 0.05, deep * 0.5, 2.0) - 0.5) * 9
col = np.broadcast_to(rgb("#141432"), (*x.shape, 3)) * (0.55 + 0.9 * rough(x * 0.05, deep * 0.16, 4.0))[..., None]
for (a, w, h, c, k), a_ in [(t, 0.55) for t in FRONT] + [(t, 0.14) for t in REAR]:
    on = step(w / CELL * 0.95, w / CELL * 0.55, np.abs((x + wave) - a / CELL) * CELL * 0.62)
    col = col + COLORS[c] * (on * a_ * np.exp(-deep / (h * 0.30)) * (0.55 + 0.75 * rough(x * 0.2, deep * 0.55, 1.0)))[..., None]
lines = (np.abs(np.modf(np.abs(x / (1 + deep * 0.045) / 17 + 60))[0] - 0.5) > 0.475) | (np.abs(np.modf(np.log(deep + 6) * 4.2)[0] - 0.5) > 0.47)
col = col * np.where(lines, 0.55, 1)[..., None]
col = np.where((deep < 1.6)[..., None], V(0.35, 0.35, 0.7), col) * step(104, 40, deep)[..., None] + rgb("#080818") * 0.8
sq = Q.small(col)
plain = np.ones(sq.shape[:2], bool)
Q0 = np.broadcast_to(rgb("#141432"), (*x.shape, 3)) * (0.55 + 0.9 * rough(x * 0.05, deep * 0.16, 4.0))[..., None]
plain_ = Q.small(np.where((deep < 1.6)[..., None], V(0.35, 0.35, 0.7), Q0 * np.where(lines, 0.55, 1)[..., None]) * step(104, 40, deep)[..., None] + rgb("#080818") * 0.8)
sheet = Sheet([*pics, *rear], 84, keep=("#FFFFFF",))
gs = Sheet([(sq, plain), (plain_, plain)], 44)
square = gs.cut(gs.rows(plain_, plain, 0.03), CELL, 0.6, AT, (0, GROUND), (0.5, 0))
shine_ = np.abs(sq - plain_).max(-1) > 0.02
square += gs.cut(gs.rows(sq, shine_, 0.03), CELL, 0.61, AT, (0, GROUND), (0.5, 0), lap=0, moves=[move("alpha", L, (0, 0.10), (OPEN + 0.03, 0.10), (OPEN + 0.12, 1), (CLOSE - 0.03, 1), (CLOSE + 0.05, 0.10), (1, 0.10))])


def rise(t, h, back_=0.0):
    """Comes up from behind the ground, a little too far, and goes down again."""
    down = h * CELL + 46
    e = CLOSE - 0.02 - t * 0.35
    b = OPEN + 0.035 + t
    return [move("y", L, (0, down), (b, down), (b + 0.035, -13), (b + 0.055, 5), (b + 0.072, -2), (b + 0.088, 0), (e, 0), (e + 0.018, -7), (e + 0.055, down), (1, down))]


city = []
for i, ((a, w, h, c, k), (p, m)) in enumerate(zip(REAR, rear)):
    city += sheet.cut(sheet.rows(p, m, 0.02), CELL, 0.40, AT, (a, GROUND), (0.5, 1), moves=rise(0.055 + 0.006 * abs(a) / 26, h))
for (a, w, h, c, k), (p, m) in zip(FRONT, pics[1:]):
    city += sheet.cut(sheet.rows(p, m, 0.02), CELL, 0.50, AT, (a, GROUND + 14), (0.5, 1), moves=rise(0.008 + 0.010 * abs(a) / 50, h))
# ---- the stone: whole at first, then in seven slices that go to their towers and sink in
rows_ = sheet.rows(pic, mask, 0.03)
whole = sheet.cut(rows_, CELL, 0.7, AT, (0, 0), P.hold, moves=[move("alpha", L, (0, 1), (OPEN, 0), (CLOSE + 0.105, 1), (1, 1), ease="step"), move("y", L, (0, 0), (0.05, -5), (OPEN - 0.012, 6), (OPEN, 0), (CLOSE + 0.105, 0), (CLOSE + 0.125, -9), (CLOSE + 0.15, 0), (1, 0))])
slices = []
xs = np.where(mask.any(0))[0]
cut_ = np.linspace(xs[0], xs[-1] + 1, 8).round().astype(int)
for i in range(7):
    part = ["." * cut_[i] + r[cut_[i]:cut_[i + 1]] + "." * (len(r) - cut_[i + 1]) for r in rows_]
    l, (mx, my) = loose(sheet, part, CELL, 0.45 if i != 3 else 0.46, AT, (0, 0), P.hold)
    to, e, late = FRONT[i][0] - mx, CLOSE + 0.105, 0.004 * abs(i - 3)
    lift = -34 + 9 * abs(i - 3)
    sink = GROUND + 62 - my
    l["moves"] = [move("x", L, (0, 0), (OPEN, 0), (OPEN + 0.012, to * 0.16), (OPEN + 0.036 + late, to), (e - 0.054, to), (e - 0.012, to * 0.10), (e, 0), (1, 0)),
                  move("y", L, (0, 0), (OPEN, 0), (OPEN + 0.022, lift), (OPEN + 0.036 + late, lift * 0.6), (OPEN + 0.062 + late, sink), (e - 0.086, sink), (e - 0.052, lift * 0.6), (e, 0), (1, 0)),
                  move("alpha", L, (0, 0), (OPEN, 1), (OPEN + 0.066 + late, 0), (e - 0.088, 1), (e, 0), (1, 0), ease="step")]
    slices.append(l)
# ---- sky glow, ring at the moment it opens, lights of cars and a few sparks
G = Plate(243, 72, 40, 40.0, 2)
c, k = spill(G.u, G.v + 0.1, 0.9)
sky_ = dust(G, wheel(0.55 + 0.2 * G.u) * (np.exp(-np.hypot(G.u * 0.55, G.v + 0.7) ** 2 / 0.9) * 0.20 * (0.6 + 0.8 * rough(G.u * 2, G.v * 2)) * step(1.8, 0.9, G.v))[..., None], 0.13, 0.12)
g = Sheet([sky_], 14)
glow_ = g.cut(g.rows(*sky_, 0.05), 3.3, 0.1, AT, (0, 0), G.hold, lap=0, moves=[move("alpha", L, (0, 0.35), (OPEN, 0.35), (OPEN + 0.10, 1), (CLOSE, 1), (CLOSE + 0.10, 0.35), (1, 0.35))])
rings = [path(outline(82, 2.0), "#FFFFFF", 0.55, AT, moves=[move("scale", L, (0, 1), (t, 1), (t + 0.045, 2.3), (t + 0.05, 1), (1, 1), ease="line"), move("alpha", L, (0, 0), (t, 0), (t + 0.002, 0.9), (t + 0.042, 0), (1, 0), ease="line")]) for t in (OPEN, CLOSE + 0.105)]
cars = [pixels(["xxx" if i % 2 else "xx"], {"x": "#FFF0B0" if i % 2 else "#FF5A5A"}, CELL, 0.65, AT, (0, GROUND + 5 + 3 * (i % 2)), moves=[move("x", 8, *((-240, 240) if i % 2 else (240, -240)), phase=i / 8, ease="line"), move("alpha", L, (0, 0), (OPEN + 0.12, 0), (OPEN + 0.17, 1), (CLOSE - 0.07, 1), (CLOSE - 0.02, 0), (1, 0))]) for i in range(8)]
write(__file__, [*stars(90, 6, 0.45), *glow_, *city, *slices, *square, *cars, *rings, *whole, path(rect(-2000, GROUND + 100 * CELL - 2, 4000, 2000), "#0B0B1C", 0.6, AT)], ["#0A0A20", "#14143A", "#241E50", "#0B0B1C"], [0, 0.40, 0.70, 0.73], L, still=8)
