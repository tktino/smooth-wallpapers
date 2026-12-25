"""Writes live.json: Beach volleyball by the sea: the ball floats over the net from side to side, waves come in behind it. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.78), (0, 3.0, 13), 0, 42, 206, 98)
SAND, POLE, NETM, TAPE, TRUNK, PALM, TOWEL, PARA, STICKM, BALLM = range(10)
NZ = -0.6


def ground_(x, z):
    return 0.10 * rough(x * 1.1, z * 1.1, 0.0, 3) + 0.03 * rough(x * 7, z * 7, 0.0, 2) - 0.05 - 0.10 * np.clip(-z - 8, 0, 9)


PALMS = [(-3.5, -5.5, 4.2, 0.5), (3.9, -6.5, 4.6, -0.6)]


def parts(x, y, z):
    yield (y - ground_(x, z)) * 0.7, SAND
    yield np.min([stick(x, y, z, (s * 2.45, 0, NZ), (s * 2.45, 2.9, NZ), 0.10, 0.085) for s in (-1, 1)] + [stick(x, y, z, (s * 2.45, 2.75, NZ), (s * 4.3, 0, NZ + 0.2), 0.016) for s in (-1, 1)], 0), POLE
    yield np.maximum(np.maximum(np.abs(z - NZ) - 0.02, np.abs(x) - 2.40), np.abs(y - 2.30) - 0.46), NETM
    yield np.maximum(np.maximum(np.abs(z - NZ) - 0.035, np.abs(x) - 2.40), np.minimum(np.abs(np.abs(y - 2.30) - 0.46) - 0.05, 9)), TAPE
    t = l = None
    for u, w, h, b in PALMS:
        s = np.clip(y / h, 0, 1)
        d = np.maximum(np.hypot(x - u - b * s * s, z - w) - 0.17 + 0.05 * s - 0.025 * np.modf(np.abs(y * 3.4))[0], y - h)
        t = d if t is None else np.minimum(t, d)
        for i in range(9):
            a = i * 0.698 + u
            X, Z = x - u - b, z - w
            A, B = X * math.cos(a) + Z * math.sin(a), -X * math.sin(a) + Z * math.cos(a)
            drop = h + 0.42 * np.clip(A, 0, 3) - 0.40 * np.clip(A, 0, 3) ** 2
            wide = 0.34 * np.sqrt(np.clip(1 - ((A - 0.95) / 1.0) ** 2, 0, 1)) * (0.62 + 0.38 * (np.modf(np.abs(A * 7 - np.abs(B) * 3 + 20))[0] < 0.7))
            f = np.maximum(np.maximum(np.abs(B) - wide, np.abs(y - drop + 0.55 * np.abs(B)) - 0.035), np.maximum(-A, A - 1.95)) * 0.6
            l = f if l is None else np.minimum(l, f)
    yield t * 0.8, TRUNK
    yield l, PALM
    a, b = spin(x + 1.7, z - 3.2, 14)
    yield np.maximum(np.maximum(np.abs(a) - 0.95, np.abs(b) - 0.48), np.abs(y - ground_(x, z) - 0.02) - 0.02), TOWEL
    A, B = spin(x - 2.55, y - 0.0, -10)
    r = np.hypot(A, z - 1.4)
    yield np.maximum(np.abs(np.hypot(r, (B - 1.15) * 1.25) - 1.25) - 0.03, 1.72 - B + 0.05 * np.cos(np.arctan2(z - 1.4, A) * 8)) * 0.8, PARA
    yield np.maximum(r - 0.045, np.abs(B - 1.05) - 1.15), STICKM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F0D8A0", "#E8505A", "#3A4458", "#FFFFFF", "#A8784A", "#4E9A3E", "#F0705A", "#F0705A", "#F8F4EC", "#FFFFFF")])[m].copy()
    s = m == SAND
    wet = np.clip((-z - 7.0) / 2.0, 0, 1)
    c = mix(rgb("#F4DCA8"), rgb("#D8B878"), np.clip(rough(x * 1.4, z * 1.4, 0.0, 4) * 1.5 - 0.25, 0, 1)) * (0.90 + 0.16 * chance(np.floor(x * 40), np.floor(z * 26)))[:, None] * (1 - 0.32 * wet)[:, None]
    ln = (np.abs(np.abs(x) - 2.9) < 0.05) & (z > -5.2) & (z < 4.0) | (np.abs(z - 4.0) < 0.07) & (np.abs(x) < 2.95) | (np.abs(z + 5.2) < 0.10) & (np.abs(x) < 2.95)
    c = np.where(ln[:, None], rgb("#3A7AD0"), c)
    base = np.where(s[:, None], c, base)
    t = m == NETM
    hole = (np.abs(np.modf(np.abs(x * 5 + 60))[0] - 0.5) < 0.37) & (np.abs(np.modf(np.abs(y * 5 + 60))[0] - 0.5) < 0.37)
    see = np.where((y > 2.42)[:, None], rgb("#A8D4EC") if DAY else rgb("#4A4A8A"), rgb("#4AA8D0") if DAY else rgb("#2A4A8A"))
    base = np.where((t & hole)[:, None], see, base)
    k = m == TRUNK
    base = np.where(k[:, None], base * (0.65 + 0.5 * np.modf(np.abs(y * 3.4))[0])[:, None], base)
    l = m == PALM
    base = np.where(l[:, None], base * (0.68 + 0.6 * rough(x * 6, y * 6, z * 6, 2))[:, None], base)
    w = m == TOWEL
    a, b = spin(x + 1.7, z - 3.2, 14)
    base = np.where((w & (np.modf(np.abs(a * 3 + 40))[0] < 0.5))[:, None], rgb("#FFF4E4"), base)
    q = m == PARA
    A, _ = spin(x - 2.55, y, -10)
    base = np.where((q & (np.floor(np.arctan2(z - 1.4, A) * 8 / 6.28319 + 20) % 2 == 0))[:, None], rgb("#FFF4E4"), base)
    return dict(base=base, gloss=np.where(m == POLE, 0.3, 0.03), thin=(q * 0.4))


SEA = -math.degrees(math.atan(2.4 / 24))
def back(o, d):
    x, y, ok = far_away(d)
    t = np.clip((-0.2 - y) / 24, 0, 1)
    c = mix(rgb("#2E86C8"), rgb("#6AD0D8"), t ** 0.7) if DAY else mix(rgb("#2A3A88"), rgb("#3A5AA8"), t ** 0.7)
    w = rough(x * 0.35 / (0.2 + t), y * 2.6 / (0.1 + t), 0.0, 3)
    c = np.where((w > 0.62)[:, None], c * 1.35 + 0.02, np.where((w < 0.36)[:, None], c * 0.80, c))
    a, b = ("#6A9A8A", "#9AC0A0") if DAY else ("#26305E", "#34407A")
    isle = ok & (y < 5.5 * np.exp(-((x + 14) / 9) ** 2) + 1.6 * np.exp(-((x - 20) / 12) ** 2) + 1.6 * (rough(x / 4, 2.0, 0.0, 3) - 0.5) - 0.4) & (y > -0.4)
    return layer([(far(c), ok & (y < -0.2)), (far(mix(rgb(a), rgb(b), rough(x * 0.7, y * 0.7, 0.0, 3))), isle)])


pic, cover, _ = shot.take(Scene(parts, surface, [((-9, -1.6, -11.5), (9, 6.0, 6.2))], SKY_, **LIGHT), back)
mask = cover > 0.5
BALLS = orb(14, volley, 6, (0.5, 1, 0.3), warm=LIGHT["warm"], bright=1.2)
sheet = Sheet([(pic, mask)], 88)
bs = Sheet(BALLS, 30)
kit.OWN.update([*sheet.ink.values(), *bs.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(9, -300)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
E = 8
def way(t):
    k = t * 2 if t < 0.5 else t * 2 - 1
    e = k if t < 0.5 else 1 - k                                   # from our side over the net and back again
    return -1.5 + 2.9 * e, 1.5 + 1.75 * e + 1.75 * 4 * k * (1 - k), 2.4 - 6.0 * e
go = fly(shot, E, way, 64)
kit.OWN.add("#A8844E" if DAY else "#3A3458")
layers.append(pixels(["...xxxxxx...", ".xxxxxxxxxx.", "xxxxxxxxxxxx", ".xxxxxxxxxx.", "...xxxxxx..."], {"x": "#A8844E" if DAY else "#3A3458"}, C * 1.1, 0.4, shot.at, (0, 0), alpha=0.7, moves=fly(shot, E, lambda t: (way(t)[0] + 0.5, 0.02, way(t)[2] - 0.1), 32)))
layers += turning(bs, BALLS, C * 0.95, 0.6, shot.at, (0, 0), 2, go)
# foam comes in, and glitter on the sea
FO = ["..xxxx....xxxxxxx.....xxxx...", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "...xxx......xxxx.....xxxxxx.."]
kit.OWN.update(["#F4FCFF", "#B8C4F0"])
fc = "#F4FCFF" if DAY else "#B8C4F0"
sx = shot.spot(0, 3.0 - 2.4 * 24.5 / 24, -11.5)[1]
for i in range(7):
    layers.append(pixels(FO, {"x": fc}, C, 0.31, shot.at, (-240 + 80 * i, round(sx + 2, 1)), alpha=0.9, moves=[move("y", 8, -5, 3, -5, phase=(i % 3) * 0.12), move("x", 8, -4, 4, -4, phase=i * 0.3 % 1), move("alpha", 8, 0.5, 0.95, 0.5, phase=(i % 3) * 0.12)]))
hz = shot.spot(0, 3.0, 0)[1]
for i in range(12):
    layers.append(pixels(["xxx"] if i % 2 else ["xx"], {"x": fc}, C, 0.31, shot.at, (round(-190 + 380 * ((i * 0.618) % 1), 1), round(hz + 6 + (sx - hz - 14) * ((i * 0.382) % 1), 1)), moves=[move("alpha", (3, 4)[i % 2], 0.1, 0.9, 0.1, phase=i * 0.27 % 1)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=1.4)
