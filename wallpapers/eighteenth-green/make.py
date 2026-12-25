"""Writes live.json: The last putt on a quiet green: the white ball rolls over the long way, bends, and drops into the hole. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.78), (0, 3.6, 13), 0, 42, 216, 98)
GRASS, SANDM, TREEM, TRUNK, WATERM, FLAGM, POLE, CUP, HOUSE, ROOFM, PUTT, GRIP = range(12)
HOLE = (0.95, -3.4)


def green(x, z):
    return np.hypot((x - 0.1) / 3.9, (z + 0.6) / 5.4) + 0.16 * (rough(x * 0.35, z * 0.35, 0.0, 2) - 0.5)


def bunker(x, z):
    return np.minimum(np.hypot((x + 3.9) / 1.35, (z + 2.8) / 1.5), np.hypot((x - 4.6) / 1.2, (z + 0.6) / 1.5)) + 0.35 * (rough(x * 0.9, z * 0.9, 3.0, 2) - 0.5)


def pond(x, z):
    return np.hypot((x - 1.5) / 5.5, (z + 11.5) / 2.2) + 0.2 * (rough(x * 0.5, z * 0.5, 5.0, 2) - 0.5)


r_ = np.random.RandomState(6)
TR = [(-6.4 + 13.0 * i / 10 + r_.rand() * 0.7, -15.5 - 2.5 * r_.rand(), 1.1 + 0.6 * r_.rand(), i % 3) for i in range(11)] + [(-6.6, -6.5, 1.5, 0), (6.6, -7.0, 1.6, 1)]


def parts(x, y, z):
    g, b, w = green(x, z), bunker(x, z), pond(x, z)
    h = 0.10 * np.clip(1.3 - g, 0, 1) * 0 + 0.16 * step(1.0, 1.35, g) * rough(x * 0.7, z * 0.7, 0.0, 2) * 1.5 - 0.30 * np.clip(1.05 - b, 0, 1) - 0.30 * np.clip(1.1 - w, 0, 0.6)
    blade = 0.05 * chance(np.floor(x * 18), np.floor(z * 12)) * step(1.08, 1.2, g) * (b > 1.1) * (w > 1.1)
    yield np.maximum((y - h - blade) * 0.6, 0.115 - np.hypot(x - HOLE[0], z - HOLE[1])), GRASS
    yield np.maximum(y + 0.14, w - 1.25), WATERM
    yield np.maximum(np.maximum(np.abs(np.hypot(x - HOLE[0], z - HOLE[1]) - 0.115) - 0.012, np.abs(y + 0.09) - 0.09), -9), CUP
    yield stick(x, y, z, (HOLE[0], -0.15, HOLE[1]), (HOLE[0], 3.0, HOLE[1]), 0.028), POLE
    t = k = None
    for u, v, s, kind in TR:
        if kind == 2:
            d = np.maximum(np.hypot(x - u, z - v) - 0.62 * s * np.clip((3.1 * s - y) / (2.6 * s), 0, 1) - 0.08 * np.modf(np.abs(y * 2.2))[0], np.maximum(y - 3.1 * s, 0.4 - y)) * 0.7
        else:
            d = np.minimum(ball(x - u, y - 1.75 * s, z - v, 0.95 * s, 0.85 * s, 0.9 * s), ball(x - u - 0.5 * s, y - 1.35 * s, z - v - 0.2, 0.62 * s))
        t = d if t is None else np.minimum(t, d)
        q = stick(x, y, z, (u, 0, v), (u, 1.2 * s, v), 0.15 * s, 0.1 * s)
        k = q if k is None else np.minimum(k, q)
    yield (t + 0.16 * (rough(x * 3, y * 3, z * 3, 3) - 0.5)) * 0.7, TREEM
    yield k, TRUNK
    a, c = spin(x + 3.4, z + 14.2, 12)
    yield box(a, y - 0.6, c, 1.5, 0.6, 0.9), HOUSE
    yield np.maximum(np.abs(np.abs(c) * 0.62 + (y - 1.95) * 0.80) - 0.07, np.maximum(np.abs(a) - 1.75, np.abs(c) - 1.25)), ROOFM
    # the putter lies beside the way
    a, c = spin(x + 1.75, z - 3.1, 40)
    yield np.minimum(stick(a, y, c, (-0.55, 0.10, 0), (0.45, 0.07, 0), 0.026), box(a + 0.62, y - 0.075, c - 0.12, 0.055, 0.07, 0.24, 0.02)), PUTT
    yield stick(a, y, c, (0.45, 0.075, 0), (1.05, 0.085, 0), 0.042, 0.052), GRIP


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5AA046", "#F0DCA8", "#4A8A42", "#7A5A42", "#4AA0D0", "#F0484A", "#FFF8E8", "#F8F8F8", "#F8F0E0", "#B85A48", "#C8CCD8", "#2A2A38")])[m].copy()
    g = m == GRASS
    if g.any():
        X, Z = x[g], z[g]
        e, b, w = green(X, Z), bunker(X, Z), pond(X, Z)
        c = mix(rgb("#3E8A38"), rgb("#7AB84A"), np.clip(rough(X * 2.2, Z * 2.2, 0.0, 4) * 1.6 - 0.3, 0, 1)) * (0.78 + 0.34 * chance(np.floor(X * 18), np.floor(Z * 12)))[:, None]
        k = np.floor(X / 0.8 + Z * 0.12 + 40) % 2
        fine_ = np.where((k > 0)[:, None], rgb("#6CC254"), rgb("#7ECC62")) * (0.92 + 0.12 * rough(X * 7, Z * 7, 0.0, 2))[:, None]
        c = np.where((e < 1.12)[:, None], rgb("#5AAA48") * (0.90 + 0.16 * rough(X * 7, Z * 7, 0.0, 2))[:, None], c)
        c = np.where((e < 1.0)[:, None], fine_, c)
        c = np.where((b < 1.0)[:, None], rgb("#F4E0B0") * (0.88 + 0.18 * (np.modf(np.abs(Z * 4 + 0.4 * np.sin(X * 3) + 40))[0] < 0.6))[:, None], c)
        c = np.where(((w < 1.2) & (w > 1.0))[:, None], rgb("#C8B88A"), c)
        base[g] = c
    w = m == WATERM
    v = rough(x * 0.8, z * 5, 0.0, 3)
    base = np.where(w[:, None], mix(rgb("#3A84B8"), rgb("#8ACBE8"), np.clip(v * 2.2 - 0.6, 0, 1)), base)
    t = m == TREEM
    k = chance(np.argmin([np.hypot((x - u) / s, (z - v) / s) for u, v, s, _ in TR], 0) * 1.0)
    base = np.where(t[:, None], np.where((k < 0.3)[:, None], rgb("#7E9A3E"), base) * (0.64 + 0.66 * rough(x * 4, y * 4, z * 4, 3))[:, None], base)
    h = m == HOUSE
    a, c = spin(x + 3.4, z + 14.2, 12)
    wi = h & (np.abs(np.abs(a) - 0.75) < 0.28) & (np.abs(y - 0.8) < 0.26) & (c > 0.85)
    base = np.where(wi[:, None], rgb("#6A8AB0"), base)
    em = np.where(wi[:, None], rgb("#FFC060") * (0.0 if DAY else 1.0), 0)
    q = (m == POLE) & (np.modf(np.abs(y * 1.6))[0] < 0.3)
    base = np.where(q[:, None], rgb("#F0484A"), base)
    return dict(base=base, emit=em * np.ones((len(x), 1)), gloss=np.where(w, 0.5, np.where((m == PUTT) | (m == CUP), 0.5, 0.03)))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#7AA08A", "#A8C8A8") if DAY else ("#26305E", "#3A4A7E")
    t = 3.0 + 12 * (rough(x / 18 + 3, 2.0, 0.0, 4) - 0.36) * 2
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.5, y * 0.5, 0.0, 4))), ok & (y < t))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-11, -0.6, -19), (11, 5.6, 6.2))], SKY_, **LIGHT), back)
mask = cover > 0.5
BALLS = orb(9, lambda x, y, z: rgb("#FFFFFF") * np.where((np.modf(np.abs(np.arctan2(z, x) * 3.2 + np.floor(y * 5) * 0.5 + 40))[0] - 0.5) ** 2 + (np.modf(np.abs(y * 5 + 40))[0] - 0.5) ** 2 < 0.08, 0.72, 1.0)[:, None], 4, (1, 0.0, 0.3), warm=LIGHT["warm"], bright=1.1)
sheet = Sheet([(pic, mask), *BALLS], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(5, -300)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the flag, two pictures of its wave
def flag(ph):
    rows = [["."] * 26 for _ in range(20)]
    for i in range(24):
        o = 2.2 * math.sin(i * 0.36 - ph) * min(1, i / 6) + 3
        for j in range(12 - i // 5):
            rows[round(o + j + i * 0.12)][i] = "a" if math.cos(i * 0.36 - ph) > -0.1 else "b"
    return ["".join(r) for r in rows]
kit.OWN.update(["#F0484A", "#B82A38"])
a, b = shot.spot(HOLE[0], 2.95, HOLE[1])
fc = ("#F0484A", "#B82A38") if DAY else ("#B83E5A", "#7E2A4E")
kit.OWN.update(fc)
layers += frames([flag(6.28319 * k / 6) for k in range(6)], {"a": fc[0], "b": fc[1]}, C * 0.9, 1.5, 0.4, shot.at, (round(a + 0.5, 1), round(b, 1)), (0, 0.1))
# the putt
T0, T1 = 0.12, 0.60
A_ = (-1.35, 3.7)
def way(t):
    e = 1 - (1 - t) ** 1.9
    x = A_[0] + (HOLE[0] - A_[0]) * e + 0.95 * math.sin(math.pi * e) * (1 - 0.3 * e)
    return x, 0.11, A_[1] + (HOLE[1] - A_[1]) * e
go = fly(shot, 12, way, 40, T0, T1)
vis = move("alpha", 12, (0, 0), (0.02, 0), (0.06, 1), (T1 - 0.002, 1), (T1 + 0.004, 0), (1, 0))
kit.OWN.add("#2A5A2E")
layers.append(pixels([".xxxxxxxx.", "xxxxxxxxxx", ".xxxxxxxx."], {"x": "#2A5A2E"}, C * 0.9, 0.4, shot.at, (3, 6), alpha=0.55, moves=[*go, vis]))
roll = lambda on: move("alpha", 12, *([(0, 1), (T0, 0), (1, 0)] if on else [(0, 0), (T0, 1), (T1, 1), (1, 1)]), ease="step")
layers.append(lone(sheet.rows(*BALLS[0]), sheet.ink, C * 0.62, 0.45, shot.at, (0, 0), (0.5, 0.5), moves=[*go, vis, roll(True)]))
layers += turning(sheet, BALLS, C * 0.62, 0.45, shot.at, (0, 0), 0.5, [*go, vis, roll(False)])
kit.OWN.add("#FFF8D0")
a, b = shot.spot(HOLE[0], 0.1, HOLE[1])
for i in range(8):                                               # a small cheer out of the hole
    t = 6.28319 * i / 8
    layers.append(dict(pixels(["x"], {"x": "#FFF8D0"}, C * 1.2, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("x", 12, (0, 0), (T1, 0), (T1 + 0.06, 26 * math.cos(t)), (1, 26 * math.cos(t))), move("y", 12, (0, 0), (T1, 0), (T1 + 0.03, -26 + 12 * math.sin(t)), (T1 + 0.06, -14 + 14 * math.sin(t)), (1, -14 + 14 * math.sin(t))), move("alpha", 12, (0, 0), (T1, 0), (T1 + 0.004, 1), (T1 + 0.06, 0), (1, 0))]), _glow="fire"))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=4.0)
