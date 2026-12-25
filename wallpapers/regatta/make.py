"""Writes live.json: Bright sails lean into the wind on a blue bay; they pass each other, far ones slowly, near ones faster. Run it after changing anything here, then tools/build.py."""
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
def water(x, y, deep, light, near=24.0):
    """The color of the sea below the horizon, by the direction one looks."""
    t = np.clip(-y / near, 0, 1)
    c = mix(rgb(deep), rgb(light), t ** 0.7)
    w = rough(x * 0.35 / (0.2 + t), y * 2.6 / (0.1 + t), 0.0, 3)
    return np.where((w > 0.62)[:, None], c * 1.35 + 0.02, np.where((w < 0.36)[:, None], c * 0.80, c))

shot = Shot((0.5, 0.76), (0, 3.2, 14), 0, 40, 214, 106)
HOUSES, ROOFS, ROCK, TREEM, TOWER, LAMPM, QUAY = range(7)
r_ = np.random.RandomState(5)
HS = [(-9.5 + 1.15 * i + r_.uniform(-0.2, 0.2), -20 - 0.6 * r_.rand(), 0.42 + 0.14 * r_.rand(), 0.8 + 0.7 * r_.rand(), i) for i in range(9)]


def shore(x, z):
    """The land on the left, and the rock with the lighthouse on the right."""
    a = 1.9 * step(0, 1, (-1.0 - x) / 7) * step(0, 1, (-18.6 - z) / 3.2)
    b = 1.15 * np.clip(1 - (np.hypot((x - 5.6) / 2.6, (z + 17.5) / 1.8)) ** 2, 0, 1) ** 0.6
    return np.maximum(a, b) + 0.35 * (rough(x * 0.8, z * 0.8, 0.0, 4) - 0.5) * (np.maximum(a, b) > 0.03) - 0.05


def parts(x, y, z):
    yield (y - shore(x, z)) * 0.6, ROCK
    h = f = None
    for a, b, w, t, i in HS:
        g = float(shore(np.array([a], F), np.array([b], F))[0])
        q = box(x - a, y - g - t / 2, z - b, w, t / 2 + 0.2, w)
        f0 = np.maximum((np.abs(x - a) * 0.62 + (y - g - t - 0.42) * 0.78), np.maximum(np.abs(z - b) - w - 0.08, g + t - y))
        h, f = (q, f0) if h is None else (np.minimum(h, q), np.minimum(f, f0))
    yield h, HOUSES
    yield f, ROOFS
    u, v = 5.6, -17.5
    r = np.hypot(x - u, z - v)
    yield np.minimum(np.maximum(r - 0.44 + 0.055 * (y - 1), np.abs(y - 2.3) - 1.6), np.maximum(r - 0.50, np.abs(y - 3.92) - 0.06)), TOWER
    yield np.minimum(np.maximum(r - 0.24, np.abs(y - 4.18) - 0.24), 9), LAMPM
    yield np.maximum((r - 0.36) * 0.8 + (y - 4.42) * 0.75, 4.42 - y), ROOFS
    t = np.min([ball(x - a, y - shore(np.array([a], F), np.array([b], F))[0] - 0.4, z - b, 0.42, 0.52, 0.42) for a, b in ((-2.4, -20.4), (-3.6, -21.6), (-5.9, -21.8), (-8.0, -21.6), (-1.5, -20.6), (4.5, -17.9))], 0)
    yield (t + 0.16 * (rough(x * 4, y * 4, z * 4, 3) - 0.5)) * 0.7, TREEM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F8E8D0", "#D0603E", "#8A8078", "#4A8A4A", "#FFFFFF", "#FFF0B0", "#8A8078")])[m].copy()
    emit = np.zeros_like(base)
    r = m == ROCK
    gr = np.clip((n[:, 1] - 0.55) * 4 + (y - 0.5) * 2, 0, 1)
    base = np.where(r[:, None], mix(base * (0.7 + 0.5 * rough(x * 3, y * 6, z * 3, 3))[:, None], rgb("#6AA048") * (0.8 + 0.4 * rough(x * 4, z * 4, 0.0, 3))[:, None], gr), base)
    h = m == HOUSES
    if h.any():
        k = np.abs(x[h][:, None] - np.array([a for a, *_ in HS])).argmin(1)
        c = np.stack([rgb(v) for v in ("#F8E0B0", "#F0A080", "#FFFFFF", "#A8D0D8", "#F8C860", "#F0B0B8")])[k % 6]
        u = x[h] - np.array([a for a, *_ in HS])[k]
        wi = (np.abs(np.abs(u) - 0.20) < 0.085) & (np.abs(np.modf(np.abs(y[h] * 1.7 + 0.2))[0] - 0.5) < 0.22)
        base[h] = np.where(wi[:, None], rgb("#5A7A9A"), c)
        emit[h] = np.where((wi & (chance(np.floor(x[h] * 2.4), np.floor(y[h] * 1.7)) < 0.75))[:, None], rgb("#FFC060") * (1.2 if not DAY else 0.0), 0)
    t = m == TOWER
    base = np.where((t & (np.modf(np.abs(y * 0.92))[0] < 0.5) & (y < 3.8))[:, None], rgb("#E8484E"), base)
    emit = np.where((m == LAMPM)[:, None], rgb("#FFF0B0") * (1.5 if not DAY else 0.3), emit)
    q = m == TREEM
    base = np.where(q[:, None], base * (0.66 + 0.62 * rough(x * 5, y * 5, z * 5, 2))[:, None], base)
    return dict(base=base, emit=emit, gloss=np.full(len(x), 0.05))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#6A94A8", "#9ABCC4") if DAY else ("#26305E", "#3A4680")
    t = 2.0 + 9 * (rough(x / 14 + 3, 2.0, 0.0, 4) - 0.36) * 2
    c = water(x, y, "#2A78C0" if DAY else "#22306E", "#4ABCD0" if DAY else "#3458A0")
    if not DAY:                                                  # the way of the light on the water
        g = (rough(x * 1.2, y * 5.0, 0.0, 2) > 0.52) & (np.abs(x - 21) < 1.2 + -y * 0.35)
        c = np.where(g[:, None], rgb("#FFE0A0") * 0.8, c)
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.6, y * 0.6, 0.0, 4))), ok & (y < t) & (y > -0.05)), (far(c), ok & (y <= 0))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-12, -0.02, -24), (12, 5.4, -14.5))], SKY_, **LIGHT), back)
mask = cover > 0.5
# ---- one boat for each pair of colors: hull, crew, a big sail with panels, a round one in front
def boat(main, stripe, spin_, hull):
    def q(x, y, z):
        w = 0.36 * np.sqrt(np.clip(1 - ((x + 0.15) / 1.45) ** 2, 0, 1)) + 0.02
        deck = 0.42 + 0.05 * x
        yield np.maximum(np.maximum(np.abs(z) - w, y - deck), np.maximum(-y - 0.1, np.maximum(-x - 1.30 - 0.15 * y, (x - 0.98 - 0.85 * y) * 0.76))) * 0.7, 0
        yield stick(x, y, z, (0.18, 0.3, 0), (0.10, 4.05, 0), 0.035, 0.022), 1
        yield stick(x, y, z, (0.16, 0.78, 0), (-1.28, 0.74, 0.16), 0.032), 1
        e = np.clip((y - 0.82) / 3.15, 0, 1)
        back_ = -1.30 + 1.36 * e ** 1.25 - 0.18 * np.sin(np.pi * e)
        belly = 0.26 * np.sin(np.pi * np.clip((0.15 - x) / 1.4, 0, 1)) * (1 - 0.5 * e) + 0.10 * (1 - e)
        yield np.maximum(np.maximum(np.abs(z - belly) - 0.016, back_ - x), np.maximum(x - 0.15 + 0.02 * y, np.maximum(0.82 - y, y - 3.98))) * 0.7, 2
        # the big round sail
        A, B = (x - 0.92) / 0.86, (y - 2.18) / 1.36
        b = 0.55 * np.sqrt(np.clip(1 - A * A * 0.9 - B * B * 0.9, 0, 1))
        sh = np.maximum(np.hypot(A, B * (1 + 0.18 * A)) - 1, -9) * 0.7
        yield np.maximum(np.abs(z - b + 0.10) - 0.016, sh) * 0.6, 3
        for i, (u, v) in enumerate(((-0.95, 0.34), (-0.55, 0.40), (-0.15, 0.40))):
            yield np.minimum(ball(x - u, y - 0.62, z - v, 0.12, 0.20, 0.12), 9), 4
            yield ball(x - u - 0.02, y - 0.90, z - v, 0.085, 0.10, 0.085), 5
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in (hull, "#D8DCE4", main, "#FFFFFF", "#F8C030", "#D8A078")])[m].copy()
        h = m == 0
        base = np.where((h & (y > 0.27) & (y < 0.33))[:, None], rgb(stripe), np.where((h & (n[:, 1] > 0.8))[:, None], rgb("#E8D0A0"), np.where((h & (y < 0.05))[:, None], rgb("#2A3A5A"), base)))
        s = m == 2
        se = np.abs(np.modf(np.abs(y * 1.55 + 0.35 * x))[0] - 0.5) > 0.475
        base = np.where((s & se)[:, None], base * 0.84, base)
        base = np.where((s & (y > 2.95) & (y < 3.32))[:, None], rgb(stripe), base)
        g = m == 3
        A, B = (x - 0.92) / 0.86, (y - 2.18) / 1.36
        k = np.floor((np.arctan2(A, B + 1.55) + 0.9) / 0.20).astype(int)
        base = np.where(g[:, None], np.stack([rgb(c) for c in spin_])[k % len(spin_)], base)
        cr = (m == 4)
        base = np.where(cr[:, None], np.stack([rgb(c) for c in ("#F0484E", "#F8C030", "#3AA0D8")])[np.clip(np.round((x + 0.95) / 0.4), 0, 2).astype(int)], base)
        top = (m == 5) & (y > 0.93)
        base = np.where(top[:, None], rgb("#FFFFFF"), base)
        return dict(base=base, gloss=np.where(h, 0.3, 0.04), thin=np.where(s | g, 0.35, 0.0))
    return Scene(q, f, [((-1.65, -0.1, -0.45), (1.9, 4.2, 0.8))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.1})
bs = Shot(shot.at, (0, 1.4, 16), 0, 33, 138, 2, wide=126)
FLEET = [("#FFFFFF", "#F0484E", ("#F0484E", "#FFFFFF", "#F8C030"), "#F8F8F8"), ("#FFF4DC", "#2A7AD8", ("#2A7AD8", "#F8C030", "#FFFFFF"), "#2A4A8A"), ("#FFFFFF", "#28A070", ("#F08030", "#FFF4DC", "#28A070"), "#E8484E")]
BT = [bs.take(boat(*c), None, 3) for c in FLEET]
BT = [(a, b > 0.5) for a, b, _ in BT]
sheet = Sheet([(pic, mask)], 88)
toys = Sheet(BT, 64)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(4, -296)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if not DAY:
    a, b = shot.spot(5.6, 4.18, -17.5)
    layers += halo(shot.at, [(round(a, 1), round(b, 1), 70)], "#FFE8A0", 0.6, every=6, levels=4, alpha=(0.3, 1, 0.3))
FO = ["....xxxxxx......xxxxxxxx.......xxxx......", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "...xxxxxxxx...xxxxxxxxxx...xxxxxxxxx....."]
fo = "#F4FCFF" if DAY else "#A8B8F0"
kit.OWN.add(fo)
# they cross the whole picture, far beyond both edges
SH = [(2, -9.5, 24, 1, 0.42), (0, -5.0, 24, -1, 0.66), (1, -0.5, 24, 1, 0.92)]
for i, z, every, way_, ph in SH:
    k = 14 / (14 - z)
    c = round(C * 40 / 33 * k, 3)
    y0 = shot.spot(0, 0, z)[1]
    rows = toys.rows(*BT[i])
    if way_ < 0:
        rows = [r.ljust(126, ".")[::-1] for r in rows]
    D = 560
    go = [move("x", every, -D * way_, D * way_, phase=ph, ease="line"), move("y", 4, 0, 4 * k, 0, phase=ph)]
    # its picture in the water, dark and broken
    layers.append(pixels(FO, {"x": fo}, round(c * 1.0, 3), 0.40 + 0.02 * k, shot.at, (0, round(y0 + 1, 1)), alpha=0.95, moves=go))
    layers.append(lone(rows, toys.ink, c, 0.40 + 0.02 * k, shot.at, (0, round(y0, 1)), bs.hold, moves=[*go, move("turn", 4, 5 * way_, 8.5 * way_, 5 * way_, phase=(ph + 0.2) % 1)]))
    layers.append(pixels(FO, {"x": fo}, max(1.0, round(c * 0.8, 3)), 0.41 + 0.02 * k, shot.at, (round(-8 * way_, 1), round(y0 + 6 * k, 1)), alpha=0.8, moves=go))
hz, dn = shot.spot(0, 3.2, 0)[1], 780 * 0.24 - 6
for i in range(16):                                              # glitter and small crests
    t = ((i * i * 0.382 + 0.1) % 1)
    layers.append(pixels([["xxx"], ["..xxxx..", "xxxxxxxx"], [".xxxxxxx...", "xxxx...xxxx"]][min(2, int(t * 3))], {"x": fo}, C, 0.31, shot.at, (round(-200 + 400 * ((i * 0.618) % 1), 1), round(hz + 12 + (dn - hz - 20) * t, 1)), alpha=0.85, moves=[move("alpha", (3, 4, 6)[i % 3], 0.05, 1, 0.05, phase=i * 0.27 % 1), move("y", (3, 4, 6)[i % 3], 2, -2, 2, phase=i * 0.27 % 1)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=12.0)
