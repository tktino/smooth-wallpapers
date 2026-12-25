"""Writes live.json: A straw target in a meadow: arrow after arrow flies into the gold. Run it after changing anything here, then tools/build.py."""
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
def drift(seed=4, y=-300):
    clo, cm = puffs(300, 84, seed, "#FFFFFF", "#E8F2FA", "#B8D0E8", many=3)
    cs = Sheet([(clo, cm)], 14)
    kit.OWN.update(cs.ink.values())
    return [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), 2.5, 0.08, shot.at, (0, y))]

shot = Shot((0.5, 0.78), (0, 3.0, 13), 0, 42, 210, 98)
GRASS, FACE, STRAW, WOODM, TREEM, TRUNK, FLAGM, POLE = range(8)
TX, TY, TZ, TR = 0.0, 2.25, -1.2, 1.55                           # the target; it leans back a little


def lean(x, y, z):
    a, b = spin(y - TY, z - TZ, -9)
    return x - TX, a, b


r_ = np.random.RandomState(3)
TRS = [(-9.4 + 1.9 * i + r_.rand() * 0.8, -14 - 2.5 * r_.rand(), 1.05 + 0.5 * r_.rand()) for i in range(11)]


def parts(x, y, z):
    g = 0.16 * (rough(x * 0.5, z * 0.5, 0.0, 3) - 0.5)
    tall = np.clip((np.abs(x) - 1.6) * 0.5 + (-z - 2) * 0.12, 0, 1)
    b = (0.04 + 0.14 * tall) * chance(np.floor(x * 17), np.floor(z * 11))
    yield (y - g - b) * 0.55, GRASS
    a, b, c = lean(x, y, z)
    r = np.hypot(a, b)
    yield np.maximum(r - TR * 0.93, np.abs(c - 0.17) - 0.012), FACE
    yield np.maximum(np.hypot(np.maximum(r - TR + 0.10, 0), np.maximum(np.abs(c) - 0.08, 0)) - 0.09, -9) + 0.012 * np.sin(r * 38), STRAW
    w = np.min([stick(x, y, z, (s * 0.35, 4.0, TZ - 0.42), (s * 1.42, 0, TZ + 0.42), 0.075) for s in (-1, 1)] + [stick(x, y, z, (0, 4.0, TZ - 0.42), (0, 0, TZ - 1.7), 0.075), box(x, y - 0.62, z - TZ - 0.32, 1.35, 0.07, 0.07)], 0)
    yield w, WOODM
    t = k = None
    for u, v, s in TRS:
        d = np.minimum(ball(x - u, y - 1.95 * s, z - v, 1.1 * s, 0.95 * s, s), ball(x - u - 0.6 * s, y - 1.45 * s, z - v - 0.2, 0.7 * s))
        q = stick(x, y, z, (u, 0, v), (u, 1.3 * s, v), 0.16 * s, 0.1 * s)
        t, k = (d, q) if t is None else (np.minimum(t, d), np.minimum(k, q))
    yield (t + 0.18 * (rough(x * 3, y * 3, z * 3, 3) - 0.5)) * 0.7, TREEM
    yield k, TRUNK


RINGS = ["#F8D030", "#F8D030", "#E8404A", "#E8404A", "#3A9AE0", "#3A9AE0", "#2A2A34", "#2A2A34", "#F8F8F4", "#F8F8F4"]


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5AA046", "#FFFFFF", "#E0B868", "#A8703E", "#4A8A42", "#7A5A42", "#F0484A", "#FFFFFF")])[m].copy()
    g = m == GRASS
    c = mix(rgb("#3E8A38"), rgb("#8AC04A"), np.clip(rough(x * 1.4, z * 1.4, 0.0, 4) * 1.6 - 0.3, 0, 1)) * (0.84 + 0.24 * chance(np.floor(x * 17), np.floor(z * 11)))[:, None]
    fl = (chance(np.floor(x * 8.5), np.floor(z * 5.5), 3.0) < 0.05) & (np.abs(x) > 0.9)
    c = np.where(fl[:, None], np.stack([rgb("#FFFFFF"), rgb("#F05A5A"), rgb("#F8D040"), rgb("#B08AF0")])[(chance(np.floor(x * 8.5), np.floor(z * 5.5), 7.0) * 3.99).astype(int)], c)
    way_ = np.abs(x + 0.4 * np.sin(z * 0.5)) < 0.75
    c = np.where((way_ & (z > -0.4))[:, None], rgb("#7AB85A") * (0.86 + 0.2 * chance(np.floor(x * 17), np.floor(z * 11)))[:, None], c)
    base = np.where(g[:, None], c, base)
    f = m == FACE
    a, b, _ = lean(x, y, z)
    r = np.hypot(a, b)
    k = np.clip(np.floor(r / (TR * 0.093)), 0, 9).astype(int)
    e = np.abs(np.modf(r / (TR * 0.093) + 0.5)[0] - 0.5) * TR * 0.093 < 0.0165
    q = np.stack([rgb(v) for v in RINGS])[k] * (0.92 + 0.10 * rough(x * 12, y * 12, 0.0, 2))[:, None]
    q = np.where((e & (k < 9))[:, None], np.where(((k == 6) | (k == 7))[:, None], rgb("#F8F8F4"), rgb("#2A2A34")), q)
    hole = chance(np.floor(a * 24), np.floor(b * 24)) > 0.985
    q = np.where((hole & (r < 0.8))[:, None], q * 0.5, q)
    base = np.where(f[:, None], q, base)
    s = m == STRAW
    base = np.where(s[:, None], base * (0.70 + 0.5 * chance(np.floor(np.arctan2(b, a) * 40), np.floor(r * 26)))[:, None], base)
    w = m == WOODM
    base = np.where(w[:, None], base * grain(p[:, [1, 0, 2]], 0.4)[:, None], base)
    t = m == TREEM
    kk = np.argmin([np.hypot((x - u) / s_, (z - v) / s_) for u, v, s_ in TRS], 0)
    base = np.where(t[:, None], np.where((chance(kk * 1.0, 2.0) < 0.3)[:, None], rgb("#7E9A3E"), base) * (0.64 + 0.66 * rough(x * 4, y * 4, z * 4, 3))[:, None], base)
    return dict(base=base, gloss=np.full(len(x), 0.04))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#7AA08A", "#A8C8A8") if DAY else ("#26305E", "#3A4A7E")
    t = 3.0 + 12 * (rough(x / 18 + 3, 2.0, 0.0, 4) - 0.36) * 2
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.5, y * 0.5, 0.0, 4))), ok & (y < t))])


li = dict(LIGHT)
if not DAY:
    li["lamps"] = [((-2.6, 4.6, 3.0), "#FFD8A0", 4.2)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-11, -0.1, -18.5), (11, 5.4, 6.2))], SKY_, **li), back)
mask = cover > 0.5
# ---- arrows as they stick in the straw, seen from the front: a shaft that comes toward us, three feathers, a nock
def arrow(col, tilt_):
    def q(x, y, z):
        yield stick(x, y, z, (0, 0, 0), (0, 0, 2.1), 0.030), 0
        a = np.arctan2(y, x)
        r = np.hypot(x, y)
        u = np.modf(np.abs((a - 1.5708) / 2.0944 + 20.5))[0] - 0.5
        ln = np.clip((z - 1.35) / 0.16, 0, 1) * np.clip((2.02 - z) / 0.05, 0, 1)
        yield np.maximum(np.maximum(np.abs(u) * 2.0944 * r - 0.014, r - 0.03 - 0.20 * ln), np.abs(z - 1.68) - 0.36) * 0.7, 1
        yield ball(x, y, z - 2.1, 0.050, 0.050, 0.06), 2
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#D8A860", col, "#FFFFFF")])[m].copy()
        cock = (m == 1) & (y > 0.03)
        base = np.where(cock[:, None], rgb("#FFFFFF"), base)
        return dict(base=base, gloss=np.full(len(x), 0.1))
    return Scene(q, f, [((-0.3, -0.3, -0.05), (0.3, 0.3, 2.2))], SKY_, **{**LIGHT, "bright": 1.1})
AS = Shot(shot.at, (-0.55, 0.75, 7.0), 0.0, 52, 28, 24, wide=60)
KINDS = ["#F0484E", "#2A8AE0", "#F8A020"]
AP = [AS.take(arrow(c, 0), None, 4) for c in KINDS]
AP = [(a, b > 0.45) for a, b, _ in AP]
sheet = Sheet([(pic, mask)], 88)
toys = Sheet(AP, 40)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(5, -296)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
E = 12
HIT = [(0.05, 0.06), (-0.16, -0.05), (0.13, -0.15), (-0.04, 0.17)]
KS = 13 / (13 - TZ) * 42 / (52 * 7.0 / 7.0)
LAND = [0.10, 0.28, 0.46, 0.64]
kit.OWN.update(["#FFF8D8", "#3A2A20"])
for i, ((u, v), t) in enumerate(zip(HIT, LAND)):
    a, b = shot.spot(TX + u, TY + v, TZ + 0.18)
    rows = toys.rows(*AP[i % 3])
    f0 = t - 0.030                                               # it comes from our side, large and quick, and gets smaller
    keys = lambda far_, home=0: [(0, far_), (f0, far_), (t, home), (1, home)]
    layers.append(lone(rows, toys.ink, round(C * KS, 3), 0.5, shot.at, (round(a, 1), round(b, 1)), AS.hold, moves=[
        move("x", E, (0, 70), (f0, 70), (t, 0), (0.94, 0), (1, 0), ease="line"),
        move("y", E, (0, 150), (f0, 150), (f0 + 0.016, 40), (t, 0), (0.94, 0), (1, 0), ease="line"),
        move("scale", E, (0, 4.2), (f0, 4.2), (f0 + 0.012, 1.9), (t, 1), (1, 1), ease="line"),
        move("turn", E, (0, 0), (t, 0), (t + 0.006, 5), (t + 0.014, -4), (t + 0.022, 2.5), (t + 0.032, -1), (t + 0.045, 0), (1, 0)),
        move("alpha", E, (0, 0), (f0, 0), (f0 + 0.006, 1), (0.92, 1), (0.98, 0), (1, 0))]))
    for j in range(5):                                           # bits of straw jump
        q = 6.28319 * j / 5 + i
        layers.append(pixels(["x"] if j % 2 else ["xx"], {"x": "#FFF8D8"}, C, 0.51, shot.at, (round(a, 1), round(b, 1)), moves=[move("x", E, (0, 0), (t, 0), (t + 0.04, round(34 * math.cos(q), 1)), (1, round(34 * math.cos(q), 1))), move("y", E, (0, 0), (t, 0), (t + 0.02, round(-16 + 22 * math.sin(q), 1)), (t + 0.045, round(14 + 26 * math.sin(q), 1)), (1, round(14 + 26 * math.sin(q), 1))), move("alpha", E, (0, 0), (t, 0), (t + 0.003, 1), (t + 0.045, 0), (1, 0))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=9.0)
