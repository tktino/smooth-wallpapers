"""Writes live.json: Hot-air balloons in many colors rise over a valley full of morning mist, with a river, fields and a village. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#FFE0B8"), (1, "#6AA0D8")]) if DAY else fade([(0, "#5A4A90"), (1, "#141C50")])
LIGHT = dict(sun=(-0.68, 0.36, 0.55), warm="#FFE4B0" if DAY else "#A8B4FF", bright=1.15 if DAY else 0.75, cool="#A0A8E0" if DAY else "#4A50A8", dim=0.72)

shot = Shot((0.5, 0.74), (0, 9.0, 40), 4, 14, 176, 126, wide=460)
LAND, WATER_, WOODS, HOUSE, ROOF = range(5)
r_ = np.random.RandomState(8)
RIV = lambda z: 5.5 * np.sin(z * 0.085 + 0.6) + 0.10 * z
high = lambda x, z: 5.5 * np.clip((np.abs(x - RIV(z)) - 9) / 16, 0, 1.4) ** 1.4 * (0.6 + 0.8 * rough(x * 0.07, z * 0.07, 0.0, 3)) + 1.2 * rough(x * 0.10, z * 0.10, 2.0, 3)
TREES = []
for i in range(500):
    x, z = r_.uniform(-30, 30), r_.uniform(-50, 16)
    if abs(x - RIV(z)) > 2.6 and rough(np.array([x * 0.10]), np.array([z * 0.10]), 5.0)[0] > 0.50:
        TREES.append((x, z, r_.uniform(0.5, 1.0)))
HOUSES = [(-4.5, -4, 20), (-6.3, -5.4, -15), (-5.0, -7.2, 40), (-7.2, -8.0, 5), (-3.6, -6.0, 70), (-8.4, -5.8, 30), (9.5, 2.0, 10), (11.2, 0.6, 50)]
TA = np.array([(x, float(high(np.array([x], F), np.array([z], F))[0]), z, s) for x, z, s in TREES], F)


def parts(x, y, z):
    h = high(x, z)
    r = np.abs(x - RIV(z)) - 1.5
    yield (y - h + 0.5 * step(0.4, -0.3, r)) * 0.6, LAND
    yield np.maximum(y - 0.62, r - 0.6) * 0.8, WATER_
    d = np.full(x.shape, 1.5, F)
    sh = x.shape
    X, Y, Z, D = x.ravel(), y.ravel(), z.ravel(), d.ravel()
    i = np.where(Y - h.ravel() < 3.0)[0]
    for a in range(0, len(i), 40000):
        j = i[a:a + 40000]
        q = np.sqrt((X[j][:, None] - TA[:, 0]) ** 2 + ((Y[j][:, None] - TA[:, 1] - TA[:, 3] * 0.9) * 0.85) ** 2 + (Z[j][:, None] - TA[:, 2]) ** 2) - TA[:, 3]
        D[j] = q.min(1)
    d = D.reshape(sh)
    yield (d + 0.25 * (rough(x * 2.2, y * 2.2, z * 2.2, 3) - 0.5)) * 0.7, WOODS
    w, t = None, None
    for u, v, a in HOUSES:
        g = float(high(np.array([u], F), np.array([v], F))[0])
        A, B = spin(x - u, z - v, a)
        e = box(A, y - g - 0.5, B, 0.85, 0.75, 0.55)
        q = np.maximum(np.maximum((np.abs(B) * 0.75 + (y - g - 1.95) * 0.80), np.abs(A) - 0.95), g + 1.2 - y)
        w = e if w is None else np.minimum(w, e)
        t = q if t is None else np.minimum(t, q)
    yield w, HOUSE
    yield t * 0.8, ROOF


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#7AAE4E", "#6AB0D8", "#3E7A3E", "#FFF0DC", "#D0603E")])[m].copy()
    l = m == LAND
    a, b = spin(x, z, 28)
    i, j = np.floor(a / 5.2), np.floor(b / 3.6 + 0.3 * np.floor(a / 5.2))
    k = (chance(i, j) * 5.99).astype(int)
    f = np.stack([rgb(c) for c in ("#8ABC54", "#E8C85A", "#6AA048", "#B8CC60", "#C89A5A", "#9ACC6A")])[k]
    row = np.where(chance(i, j, 3.0) > 0.5, np.modf(np.abs(a * 1.6 + 60))[0], np.modf(np.abs(b * 1.6 + 60))[0]) < 0.4
    f = f * np.where(row & (k % 2 == 1), 0.84, 1.0)[:, None] * (0.86 + 0.24 * rough(x * 1.2, z * 1.2, 0.0, 3))[:, None]
    e = np.minimum(np.abs(np.modf(np.abs(a / 5.2 + 60))[0] - 0.5) * 5.2, 9)
    hedge = (np.abs(np.modf(np.abs(a / 5.2 + 60))[0] - 0.0) < 0.05)
    f = np.where(hedge[:, None], rgb("#4A7A38"), f)
    f = np.where((n[:, 1] < 0.86)[:, None], mix(rgb("#5E9A48"), rgb("#88B45A"), rough(x * 0.6, z * 0.6, 0.0, 3)), f)
    base = np.where(l[:, None], f, base)
    t = m == WOODS
    base = np.where(t[:, None], base * (0.65 + 0.7 * chance(np.floor(x), np.floor(z)))[:, None], base)
    w = m == WATER_
    base = np.where((w & (rough(x * 0.8, z * 2.2, 0.0, 2) > 0.58))[:, None], rgb("#D0ECF8"), base)
    # mist: thicker in the low parts and far away
    ms = np.clip((3.2 - y) / 3.2, 0, 1) * np.clip(rough(x * 0.13, z * 0.10, 4.0, 4) * 2.3 - 0.72, 0, 1) * 0.92
    far_ = np.clip((-z - 2) / 50, 0, 0.80)
    c = rgb("#FFF0E0" if DAY else "#6A6AB0")
    base = mix(base, np.broadcast_to(c, base.shape), np.maximum(ms, far_))
    lamp = (m == HOUSE) & (np.abs(np.modf(np.abs(x * 1.9 + z * 1.9))[0] - 0.5) < 0.2) & (np.abs(y - np.floor(y / 1.0) * 1.0 - 0.5) < 0.25)
    return dict(base=np.where((lamp & DAY)[:, None], rgb("#4A5A7A"), base), gloss=np.where(w, 0.4, 0.02), emit=np.where((lamp & (not DAY))[:, None], rgb("#FFB850"), 0.0))


def back(o, d):
    x, y, ok = far_away(d)
    A = ("#A8B0D8", "#C8C4E0", "#D8CCE0", "#F0DCDC") if DAY else ("#343C7E", "#3E468A", "#484E96", "#5A5AA4")
    t1 = -7 + 9.5 * rough(x / 13 + 3, 2.0, 0.0, 5)
    t2 = -10 + 11 * rough(x / 9 + 7, 5.0, 0.0, 5)
    u = np.clip((y + 9) / 8, 0, 1)
    return layer([(far(mix(rgb(A[3]), rgb(A[2]), u)), ok & (y < t1)), (far(mix(rgb(A[3]), rgb(A[0]), u)), ok & (y < t2))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-34, -0.5, -58), (34, 12, 22))], SKY_, **LIGHT), back)
mask = cover > 0.5
# ---- the balloons: striped envelopes of silk with a basket on ropes
KINDS = [(("#F0483E", "#F8C838", "#FFF4E0"), 0), (("#2A8AD0", "#FFFFFF", "#F8A8C0"), 1), (("#8A4AC8", "#F8A040", "#FFE8B0"), 2), (("#28A890", "#F8E070", "#F0705A"), 3)]


def balloon(cols, kind):
    def q(x, y, z):
        r = np.hypot(x, z)
        a = np.arctan2(z, x)
        w = turned(r / (1 + 0.012 * np.cos(a * 24)), y, [(-1.62, 0.30), (-1.30, 0.44), (-0.85, 0.74), (-0.30, 1.04), (0.20, 1.18), (0.70, 1.10), (1.08, 0.80), (1.30, 0.38), (1.36, 0.0)])
        yield np.maximum(w, -(turned(r, y, [(-1.9, 0.22), (-1.60, 0.24), (-1.30, 0.38), (-0.85, 0.66), (-0.3, 0.9), (0, 0.2)]))), 0
        yield np.maximum(np.maximum(np.maximum(np.abs(x), np.abs(z)) - 0.20, np.abs(y + 2.28) - 0.17), -np.maximum(np.maximum(np.abs(x), np.abs(z)) - 0.165, -2.40 - y)), 1
        yield np.min([stick(np.abs(x), y, np.abs(z), (0.17, -2.12, 0.17), (0.20, -1.60, 0.20), 0.016), np.maximum(np.abs(np.maximum(np.abs(x), np.abs(z)) - 0.19) - 0.03, np.abs(y + 2.11) - 0.03)], 0), 2
        yield np.min([stick(x, y, z, (-0.07, -2.3, 0), (-0.07, -2.02, 0), 0.055), ball(x + 0.07, y + 1.94, z, 0.052), stick(x, y, z, (0.08, -2.3, 0.02), (0.08, -2.04, 0.02), 0.055), ball(x - 0.08, y + 1.965, z - 0.02, 0.050)], 0), 3
    def f(p, n, m):
        x, y, z = p.T
        a = np.arctan2(z, x) / 6.28319
        g = np.floor(np.abs(a * 24 + 48)).astype(int)
        c = np.stack([rgb(v) for v in cols])
        if kind == 0:
            i = g % 3
        elif kind == 1:
            i = ((np.floor(y * 3.2 + 20) + g) % 2).astype(int)
            i = np.where(np.abs(y - 0.2) < 0.16, 2, i)
        elif kind == 2:
            i = (np.floor(y * 2.4 + np.abs((a * 12 + 24) % 1 * 2 - 1) * 1.5 + 20) % 3).astype(int)
        else:
            i = np.where(np.abs(y - 0.15) < 0.42, np.where(np.hypot(((a * 8 + 16) % 1 - 0.5) * 0.9, y - 0.15) < 0.27, 2, 1), (g % 2) * 0)
        b = c[i]
        seam = np.abs(np.modf(np.abs(a * 24 + 48.5))[0] - 0.5) < 0.05
        b = np.where(seam[:, None], b * 0.86, b)
        wk = np.where(((np.floor(y * 16) + np.floor((x + z) * 16)) % 2 == 0), 0.72, 1.0)
        base = np.stack([rgb(v) for v in ("#FFFFFF", "#B8804A", "#5A4030", "#3A4A7A")])[m].copy()
        base = np.where((m == 0)[:, None], b, base)
        base = np.where((m == 1)[:, None], base * wk[:, None], base)
        hd = (m == 3) & (y > -1.99)
        base = np.where(hd[:, None], np.where((y > -1.945)[:, None], rgb("#4A3020"), rgb("#E8B48C")), base)
        base = np.where(((m == 3) & ~hd & (x > 0))[:, None], rgb("#D8483E"), base)
        gl = (0.16 + 1.1 * np.clip((0.9 - y) / 2.4, 0, 1) ** 1.6) * (0.75 + 0.35 * n[:, 2]) * (m == 0) * (0.0 if DAY else 1.0)
        return dict(base=base, gloss=np.where(m == 0, 0.10, 0.03), thin=np.where(m == 0, 0.35, 0), emit=b * gl[:, None])
    return Scene(q, f, [((-1.25, -2.5, -1.25), (1.25, 1.42, 1.25))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.08})


bs = Shot(shot.at, (0, 1.0, 16), 0, 27, 42, 70, wide=68)
BA = [bs.take(balloon(*k), None, 4)[:2] for k in KINDS]
BA = [(a, b > 0.45) for a, b in BA]
sheet = Sheet([(pic, mask)], 89)
toys = Sheet(BA, 70)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
R4 = [toys.rows(*q) for q in BA]
kit.OWN.update(["#FFE48A", "#FFFFFF"])
FIRE = ["..a..", ".aba.", ".aba.", ".abba", "aabaa", ".aaa."]
# near ones large, far ones small; all drift with the same slow wind and come back
for i, (x, y, s, k, w) in enumerate(((-150, -170, 0.34, 1, 1), (138, -190, 0.42, 0, 1), (30, -160, 0.30, 2, 1), (-190, -80, 0.50, 3, 2), (96, -84, 1.02, 2, 3), (-76, -112, 1.36, 0, 4), (176, 40, 0.62, 1, 2))):
    go = [move("x", 24, 0, 7 * w, 0, -7 * w, 0, phase=i * 0.23 % 1), move("y", 12, 0, -5 * w, 0, 3 * w, 0, phase=i * 0.37 % 1), move("turn", 6, -1.2, 1.2, -1.2, phase=i * 0.3 % 1)]
    c = round(C * s, 3)
    if s < 0.6:                                                  # small ones get their own picture, so that no pixel is lost
        q = Shot(shot.at, (0, 1.0, 16), 0, 27 * s, round(42 * s) + 1, round(70 * s) + 1, wide=2 * round(34 * s) + 2)
        a, b, _ = q.take(balloon(*KINDS[k]), None, 5)
        layers.append(lone(toys.rows(a, b > 0.5), toys.ink, C, 0.32 + 0.01 * i, shot.at, (x, y), q.hold, moves=go))
        continue
    if s > 1:
        q = Shot(shot.at, (0, 1.0, 16), 0, 27 * s, round(42 * s) + 1, round(70 * s) + 1, wide=2 * round(34 * s) + 2)
        a, b, _ = q.take(balloon(*KINDS[k]), None, 4)
        r, h, c = toys.rows(a, b > 0.45), q.hold, C
    else:
        r, h = R4[k], bs.hold
    layers.append(lone(r, toys.ink, c, 0.40 + 0.01 * i, shot.at, (x, y), h, moves=go))
    layers.append(dict(lone(FIRE, {"a": "#FFE48A", "b": "#FFFFFF"}, max(1.0, round(c * 0.9, 3)), 0.5, shot.at, (x, round(y + 27 * 1.72 * C * s, 1)), (0.5, 0.8), moves=[*go, move("alpha", 6, (0, 0), (0.30, 0), (0.32, 1), (0.44, 1), (0.46, 0), (1, 0), phase=i * 0.41 % 1)]), _glow="fire"))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
GR = ["#4A88CC", "#90B8E0", "#F0D8D0", "#FFE4C0"] if DAY else ["#0E1440", "#1E2A68", "#4A4488", "#6A5AA4"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.28, 0.48, 0.58], L, still=2.0)
