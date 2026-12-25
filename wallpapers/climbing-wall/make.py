"""Writes live.json: Bright holds on a steep wall; a rope swings in front and a small light wanders from hold to hold. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24

shot = Shot((0.5, 0.80), (0, 3.6, 13), 0, 44, 330, 92, wide=440)
FLOOR, WALL, HOLDS, VOL, BOLT, SIDE = range(6)
r_ = np.random.RandomState(12)
COLS = ["#F0484E", "#F8C030", "#2A9AE0", "#3AB868", "#F078B0", "#8A5AD8", "#F08030", "#FFFFFF"]
HO = []
for i in range(900):
    x, y = r_.uniform(-6, 6), r_.uniform(0.6, 7.1)
    if any(np.hypot(x - a[0], y - a[1]) < 0.62 for a in HO) or len(HO) > 90:
        continue
    HO.append((x, y, 0.13 + 0.13 * r_.rand(), r_.randint(4), r_.randint(8), r_.uniform(0, 6.28)))
WAY = [(-1.2, 0.95), (0.35, 1.55), (-0.75, 2.25), (0.85, 2.75), (1.35, 3.6), (0.15, 4.05), (-0.95, 4.6), (0.35, 5.25)]
HO = [h for h in HO if min(np.hypot(h[0] - a, h[1] - b) for a, b in WAY) > 0.55] + [(a, b, 0.24, (i % 3), 1, i * 1.3) for i, (a, b) in enumerate(WAY)]
VOLS = [(-1.95, 3.35, 0.75, 0.2), (1.9, 2.0, 0.65, 1.2), (1.75, 4.9, 0.7, 2.0), (-1.9, 5.5, 0.6, 0.7), (-4.2, 2.2, 0.8, 0.4), (4.3, 3.4, 0.8, 1.7)]


def tilt(y):
    """The wall leans toward us above."""
    return 0.10 * np.clip(y - 2.6, 0, 9) ** 1.35 - 0.6


def parts(x, y, z):
    yield y - 0.28 * (z > -0.45) * 0, FLOOR
    w = z - tilt(y)
    yield w * 0.85, WALL
    d = np.full(x.shape, 9.0, F)
    for a, b, s, kind, _, t in HO:
        X, Y, Z = x - a, y - b, w
        near_ = np.hypot(X, Y)
        if near_.min() > 0.6:
            continue
        A, B = X * math.cos(t) + Y * math.sin(t), -X * math.sin(t) + Y * math.cos(t)
        if kind == 0:                                            # a jug with a hollow on top
            q = np.maximum(ball(X, Y, Z - 0.02, s * 1.25, s * 0.85, s * 1.1), -ball(X, Y - s * 0.55, Z - s * 1.0, s * 0.85, s * 0.42, s * 0.8))
        elif kind == 1:                                          # a sloper
            q = ball(X, Y, Z, s * 1.35, s * 1.15, s * 0.85)
        elif kind == 2:                                          # a crimp, a narrow edge
            q = box(X, Y, Z - 0.03, s * 1.35, s * 0.36, s * 0.55, 0.05)
        else:                                                    # a pinch
            q = np.maximum(ball(A, B, Z, s * 1.5, s * 0.62, s * 0.95), -ball(A, B - s * 0.8, Z - s * 0.6, s * 0.6, s * 0.4, s))
        d = np.minimum(d, q)
    yield (d + 0.012 * (rough(x * 14, y * 14, z * 14, 2) - 0.5)) * 0.8, HOLDS
    v = np.full(x.shape, 9.0, F)
    for a, b, s, t in VOLS:                                      # wooden pyramids
        X, Y = x - a, y - b
        q = np.max([X * math.cos(t + k * 2.0944) + Y * math.sin(t + k * 2.0944) for k in range(3)], 0)
        v = np.minimum(v, np.maximum(q * 0.72 + w * 0.70 - s * 0.36, w - 0.42 * s))
    yield v, VOL
    yield box(x, y - 0.14, z - 2.4, 6.5, 0.15, 1.85, 0.06), SIDE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A6078", "#5E7A96", "#FFFFFF", "#D8A870", "#3A3A48", "#3A5AA8")])[m].copy()
    w = m == WALL
    if w.any():
        X, Y = x[w], y[w]
        pan = np.floor(X / 1.62 + 40.5), np.floor(Y / 1.62)
        c = np.stack([rgb("#54708E"), rgb("#5C7A98"), rgb("#4C6886")])[(chance(*pan) * 2.99).astype(int)] * (0.92 + 0.12 * rough(X * 6, Y * 6, 0.0, 3))[:, None]
        # a big soft shape painted over the wall
        k = Y - 3.4 - 1.1 * np.sin(X * 0.7 + 0.6)
        c = np.where((k > 0)[:, None], c * np.array([1.10, 0.96, 1.10]), c)
        e = np.minimum(np.abs(np.modf(X / 1.62 + 40.5)[0] - 0.5) * -1 + 0.5, np.abs(np.modf(Y / 1.62)[0] - 0.5) * -1 + 0.5) * 1.62 < 0.016
        c = np.where(e[:, None], c * 0.55, c)
        hx, hy = np.abs(np.modf(np.abs(X / 0.27 + 80.5))[0] - 0.5) * 0.27, np.abs(np.modf(np.abs(Y / 0.27 + 80.5))[0] - 0.5) * 0.27
        c = np.where((np.hypot(hx, hy) < 0.022)[:, None], c * 0.45, c)
        base[w] = c
    h = m == HOLDS
    if h.any():
        q = np.array([[a[0], a[1]] for a in HO], F)
        k = np.hypot(x[h][:, None] - q[:, 0], y[h][:, None] - q[:, 1]).argmin(1)
        c = np.stack([rgb(v) for v in COLS])[np.array([a[4] for a in HO])[k]]
        r = np.hypot(x[h] - q[k, 0], y[h] - q[k, 1])
        c = np.where((r < 0.034)[:, None], rgb("#3A3A48"), c * (0.90 + 0.18 * rough(x[h] * 22, y[h] * 22, z[h] * 22, 2))[:, None])
        base[h] = c
    v = m == VOL
    base = np.where(v[:, None], base * grain(p, 0.5)[:, None], base)
    s = m == SIDE
    base = np.where((s & (np.abs(np.modf(np.abs(x / 2.1 + 40.5))[0] - 0.5) < 0.012))[:, None], rgb("#22386E"), base * (0.94 + 0.08 * rough(x * 8, z * 8))[:, None])
    return dict(base=base, gloss=np.where(h, 0.16, 0.05))


li = dict(sun=(-0.45, 0.62, 0.62), warm="#FFF0D8", bright=1.0 if DAY else 0.30, cool="#8AA0D0" if DAY else "#4A50A0", dim=0.60)
if not DAY:
    li["lamps"] = [((-1.6, 5.2, 3.4), "#FFD8A0", 3.8), ((1.8, 2.0, 3.6), "#FFD8A0", 3.4)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-7, -0.02, -0.9), (7, 9.0, 5.0))], SKY_, **li))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 118, 178, "#33475E" if DAY else "#1A2240")
sheet = Sheet([(pic, mask)], 88, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the light goes the yellow way, stays on each hold for a while
S_ = [shot.spot(a, b, float(tilt(np.array([b]))[0]) + 0.2) for a, b in WAY]
N = len(S_)
def go(i):
    xs, ys = [], []
    for k in range(N):
        t0, t1 = k / N, (k + 0.62) / N
        for t in (t0, t1):
            xs.append((round(t, 4), round(S_[k][0], 1)))
            ys.append((round(t, 4), round(S_[k][1], 1)))
    return [move("x", 24, *xs, (1, round(S_[0][0], 1))), move("y", 24, *ys, (1, round(S_[0][1], 1)))]
kit.OWN.update(["#FFE890"])
for q in halo(shot.at, [(0, 0, 46)], "#FFE890", 0.85, every=2, depth=0.4, levels=4, alpha=(0.75, 1, 0.75)):
    layers.append({**q, "moves": [*q["moves"], *go(0)]})
# chalk dust where it arrives
kit.OWN.add("#FFFFFF")
for k in range(N):
    for j in range(3):
        a = 2.1 * j + k
        t = k / N
        keys = [(0, 0), (t + 0.001, 1), (t + 0.045, 0), (1, 0)] if t else [(0, 1), (0.045, 0), (1, 0)]
        layers.append(pixels(["x"] if j % 2 else ["xx"], {"x": "#FFFFFF"}, C, 0.41, shot.at, (round(S_[k][0] + 16 * math.cos(a), 1), round(S_[k][1] + 12 * math.sin(a), 1)), moves=[move("alpha", 24, *keys), move("y", 24, *([(0, 0), (t, 0)] if t else [(0, 0)]), (t + 0.045, 16), (1, 0))]))
# the rope: hangs from above and swings, with a figure of eight knot and a carabiner
R = 9
g = [["."] * R for _ in range(224)]
for j in range(224):
    if j < 50 or (j < 66 and j % 2):                             # it fades in below the clock
        continue
    for i in range(3, 6):
        g[j][i] = "b" if (j + i * 2) % 6 < 2 else "a" if (j + i) % 9 else "c"
KN = [".........", "...aaa...", "..abaab..", ".aab.aab.", ".ab...ba.", ".aba.aab.", "..abaab..", "...aab...", "..abaab..", ".aab.aab.", ".ab...ba.", ".aba.aab.", "..abaab..", "...aaa...", "...aba...", "..gggg...", ".gg..gg..", ".g....g..", ".g....g..", ".g....h..", ".g....h..", ".g....g..", ".gg..gg..", "..gggg..."]
rows = ["".join(r) for r in g] + KN
ink = {"a": "#F07A3A", "b": "#C84A2A", "c": "#FFD890", "g": "#D8E0F0", "h": "#8A96B0"}
if not DAY:
    ink = {"a": "#C8683E", "b": "#8A3A34", "c": "#E8B878", "g": "#A8B0D0", "h": "#6A749A"}
kit.OWN.update(ink.values())
layers.append(hang(rows, ink, C, 0.7, shot.at, (96, -452), 8, -2.2, 2.2, -2.2))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=7.0)
