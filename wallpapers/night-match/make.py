"""Writes live.json: Football under the lights: a full stand, a goal, and a ball that curls into the corner of the net. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24
def drift(seed=4, y=-300):
    clo, cm = puffs(300, 84, seed, "#FFFFFF", "#E8F2FA", "#B8D0E8", many=3)
    cs = Sheet([(clo, cm)], 14)
    kit.OWN.update(cs.ink.values())
    return [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), 2.5, 0.08, shot.at, (0, y))]

shot = Shot((0.5, 0.78), (0, 2.6, 13), 0, 42, 216, 98)
GRASS, POSTS, CROWD, POLE, LAMPM, FLAG, ROOFM = range(7)
ST = Stand(-13.0, 0.9, 7.0, 4.6, board="#1E7A5A")
GZ, GW, GH = -5.2, 2.75, 2.05


def parts(x, y, z):
    yield y - 0.03 * rough(x * 9, z * 9, 0.0, 2), GRASS
    yield np.min([stick(x, y, z, (s * GW, 0, GZ), (s * GW, GH, GZ), 0.075) for s in (-1, 1)] + [stick(x, y, z, (-GW, GH, GZ), (GW, GH, GZ), 0.075)], 0), POSTS
    yield ST.dist(x, y, z), CROWD
    p = l = None
    for u, h in ((-5.2, 7.2), (5.0, 7.0)):
        a, c = mast(x, y, z, u, h, -13.4)
        p, l = (a, c) if p is None else (np.minimum(p, a), np.minimum(l, c))
    yield p, POLE
    yield l, LAMPM
    f = np.min([stick(x, y, z, (u, 0, GZ), (u, 1.1, GZ), 0.03) for u in (-7.4, 7.4)], 0)
    yield np.minimum(f, np.min([box(x - u - 0.22, y - 0.95, z - GZ, 0.22, 0.14, 0.012) for u in (-7.4, 7.4)], 0)), FLAG


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#4E9A3E", "#FFFFFF", "#808080", "#5A6078", "#FFFFFF", "#F8C030", "#4A5068")])[m].copy()
    emit = np.zeros_like(base)
    g = m == GRASS
    if g.any():
        X, Z = x[g], z[g]
        c = lawn(X, Z, a="#3E9A3E", b="#54B04A", wide=1.7, along_="z")
        T = np.abs
        ln = (T(Z - GZ) < 0.10) & (T(X) < 9) | (T(T(X) - 4.6) < 0.09) & (Z > GZ) & (Z < -2.6) | (T(Z + 2.6) < 0.09) & (T(X) < 4.6) | (T(Z - 1.4) < 0.095) & (T(X) < 8.4) | (T(T(X) - 8.4) < 0.10) & (Z < 1.4) | (np.hypot(X, Z + 0.6) < 0.10) | (T(np.hypot(X, Z + 0.6) - 3.0) < 0.09) & (Z > 1.4)
        base[g] = np.where(ln[:, None], rgb("#FFFFFF") * (0.84 + 0.2 * rough(X * 9, Z * 9))[:, None], c)
    c = m == CROWD
    if c.any():
        base[c] = ST.color(x[c], y[c], z[c], seed=7.0, full=0.94)
    emit = np.where((m == LAMPM)[:, None], rgb("#FFFBE8") * (1.6 if not DAY else 0.3), emit)
    return dict(base=base, emit=emit, gloss=np.where(m == POSTS, 0.4, 0.03))


pic, cover, _ = shot.take(Scene(parts, surface, [((-14, -0.02, -20.5), (14, 8.2, -5.0)), ((-10, -0.02, -5.3), (10, 0.1, 6.9))], SKY_, **LIGHT))
mask = cover > 0.5
BALLS = orb(13, football, 6, (1, 0.5, 0.2), warm=LIGHT["warm"], bright=1.2)
sheet = Sheet([(pic, mask), *BALLS], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(40, 12, 0.32)] if not DAY else drift(8)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if not DAY:
    for i, (u, h) in enumerate(((-5.2, 7.2), (5.0, 7.0))):
        a, b = shot.spot(u, h, -13.2)
        layers += halo(shot.at, [(round(a, 1), round(b, 1), 80)], "#E8F0FF", 0.42, every=(8, 6)[i], levels=4, alpha=(0.85, 1, 0.85))
# the net: squares that hang back from the bar; it bulges where the ball comes in
HIT = (1.75, 1.45)
def net(k):
    x0, y0 = shot.spot(-GW, GH, GZ)
    x1, y1 = shot.spot(GW, 0, GZ)
    w, h = round((x1 - x0) / C) + 4, round((y1 - y0) / C) + 10
    g = [["."] * w for _ in range(h)]
    def dot(u, v, s):
        bz = GZ - 0.35 - 1.1 * (1 - v / GH) ** 0.8 - k * 0.9 * math.exp(-((u - HIT[0]) ** 2 + (v - HIT[1]) ** 2) / 0.5)
        a, b = shot.spot(u + k * 0.05 * (u - HIT[0]), v, bz)
        i, j = round((a - x0) / C + 2), round((b - y0) / C + 2)
        if 0 <= i < w and 0 <= j < h and g[j][i] == ".":
            g[j][i] = s
    for i in range(23):
        for j in range(160):
            dot(-GW + 2 * GW * i / 22, GH * j / 159, "x")
    for j in range(9):
        for i in range(400):
            dot(-GW + 2 * GW * i / 399, GH * j / 8, "x")
    return ["".join(r) for r in g], (x0 + (w / 2 - 2) * C, y0 + (h / 2 - 2) * C)
E = 8
T0, T1, T2 = 0.18, 0.42, 0.50
ink = {"x": "#D8DEF0"}
kit.OWN.update(ink.values())
for k, keys in ((0, [(0, 1), (T1, 0), (T1 + 0.05, 1), (1, 1)]), (1, [(0, 0), (T1, 1), (T1 + 0.05, 0), (1, 0)])):
    rows, off = net(k)
    layers.insert(len(layers), pixels(rows, ink, C, 0.31, shot.at, (round(off[0], 1), round(off[1], 1)), alpha=0.75, moves=[move("alpha", E, *keys, ease="step")]))
def way(t):
    s = t * (1 - T0) + T0
    if s < T1:
        k = (s - T0) / (T1 - T0)
        return (-1.0 + (HIT[0] + 1.0) * k + 1.5 * k * (1 - k), 0.30 + (HIT[1] - 0.30) * k + 3.6 * k * (1 - k), 3.4 + (GZ - 0.7 - 3.4) * k)
    if s < T2:
        k = (s - T1) / (T2 - T1)
        return (HIT[0] - 0.2 * k, HIT[1] - (HIT[1] - 0.30) * k * k, GZ - 0.7)
    k = (s - T2) / (1 - T2)
    e = 1 - (1 - min(1, k * 1.7)) ** 2
    return (HIT[0] - 0.2 - 0.7 * e, 0.30 + 0.5 * max(0, math.sin(min(1, k * 4) * math.pi)) * (k < 0.25), GZ - 0.7 + 0.25 * e)
go = fly(shot, E, way, 50, T0, 1.0)
sh = fly(shot, E, lambda t: (way(t)[0] + 0.25, 0.0, way(t)[2]), 50, T0, 1.0)
kit.OWN.add("#123018")
vis = move("alpha", E, (0, 0), (0.05, 0), (0.10, 1), (0.92, 1), (0.98, 0), (1, 0))
layers.append(pixels(["...xxxxxx...", ".xxxxxxxxxx.", "xxxxxxxxxxxx", ".xxxxxxxxxx.", "...xxxxxx..."], {"x": "#123018"}, C, 0.4, shot.at, (0, 0), alpha=0.45, moves=[*sh, vis]))
KS = (0.0, T0, T0 + 0.5 * (T1 - T0), T1)
a, b = BALLS[0]
rolling = lambda on: [move("alpha", E, *([(0, 1), (T0, 0), (T2 + 0.06, 1), (1, 1)] if on else [(0, 0), (T0, 1), (T2 + 0.06, 0), (1, 0)]), ease="step")]
layers.append(lone(sheet.rows(a, b), sheet.ink, C * 0.80, 0.5, shot.at, (0, 0), (0.5, 0.5), moves=[*go, vis, *rolling(True)]))
layers += turning(sheet, BALLS, C * 0.80, 0.5, shot.at, (0, 0), 0.5, [*go, *rolling(False)])
layers += flashes(shot.at, C, [shot.spot(-8 + 16 * ((i * 0.618) % 1), 1.8 + 3.2 * ((i * 0.382) % 1), -16) for i in range(10)])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=2.4)
