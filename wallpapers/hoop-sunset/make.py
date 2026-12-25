"""Writes live.json: A hoop on a court by the water at sunset: the ball drops through the net, bounces and comes again. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#FFC070"), (0.3, "#E8708A"), (1, "#4A3A8A")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(0.50, 0.42, -0.10) if not DAY else (-0.42, 0.66, 0.60), warm="#FFB878" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#8A6AB8" if not DAY else "#90B0E0", dim=0.75 if not DAY else 0.6)
L = 24
shot = Shot((0.5, 0.84), (0, 2.2, 12), 0, 47, 236, 74)
COURT, POLE, BOARD, RIM, WATER, FENCE, BENCH, NET_ = range(8)
HX, HY, HZ, RR = 0.0, 4.35, 0.35, 0.56                            # the ring


def parts(x, y, z):
    yield np.maximum(y, -z - 7.5), COURT
    p = np.minimum(stick(x, y, z, (HX, 0, -2.0), (HX, 4.2, -2.0), 0.13, 0.11), stick(x, y, z, (HX, 4.1, -2.0), (HX, 4.75, -0.45), 0.09, 0.08))
    yield np.minimum(p, stick(x, y, z, (HX, 3.2, -2.0), (HX, 4.5, -0.45), 0.05)), POLE
    yield box(x - HX, y - 5.05, z + 0.42, 1.38, 0.92, 0.055, 0.02), BOARD
    r = np.hypot(np.hypot(x - HX, z - HZ) - RR, y - HY) - 0.038
    yield np.minimum(r, box(x - HX, y - HY, z + 0.28, 0.14, 0.06, 0.10)), RIM
    yield np.maximum(np.maximum(np.abs(z + 7.6) - 0.04, np.abs(y - 0.55) - 0.55), 0.03 - np.abs(np.modf(np.abs(x * 0.5 + 40))[0] - 0.5) if False else -9), FENCE
    b = np.min([box(x + 3.6, y - 0.55, z + 3.2, 1.1, 0.05, 0.28, 0.01), box(np.abs(x + 3.6) - 0.85, y - 0.27, z + 3.2, 0.05, 0.27, 0.22, 0.01)], 0)
    yield b, BENCH


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#4A6A9A", "#5A5A70", "#F4F0F0", "#F0602A", "#4A6AA0", "#3A3448", "#C88A50", "#FFFFFF")])[m].copy()
    c = m == COURT
    if c.any():
        X, Z = x[c], z[c]
        q = np.where((np.abs(X) < 1.75)[:, None], rgb("#C85A5A"), rgb("#3E6A9A")) * (0.84 + 0.26 * rough(X * 7, Z * 7, 0.0, 3))[:, None]
        rr = np.hypot(X, Z - 4.4)
        three = np.hypot(X, Z - 0.35)
        ln = (np.abs(np.abs(X) - 1.75) < 0.05) & (Z < 4.4) | (np.abs(Z - 4.4) < 0.05) & (np.abs(X) < 1.75) | (np.abs(rr - 1.75) < 0.05) & ((Z > 4.4) | (np.modf(np.abs(np.arctan2(Z - 4.4, X) * 4 + 20))[0] < 0.5)) | (np.abs(three - 6.4) < 0.05) & (Z > 0)
        cr = rough(X * 2.2 + 5, Z * 2.2, 3.0, 4)
        q = np.where((np.abs(cr - 0.5) < 0.006)[:, None], q * 0.6, q)
        base[c] = np.where(ln[:, None], rgb("#FFF4E8"), q)
    b = m == BOARD
    X, Y = np.abs(x - HX), y - 5.05
    e = b & ((X > 1.28) | (np.abs(Y) > 0.83) | (np.abs(np.maximum(X / 0.42, np.abs(Y + 0.30) / 0.33) - 1) < 0.10))
    base = np.where(e[:, None], rgb("#E8505A"), base)
    f = m == FENCE
    hole = np.maximum(np.abs(np.modf(np.abs((x + y) * 3.2 + 60))[0] - 0.5), np.abs(np.modf(np.abs((x - y) * 3.2 + 60))[0] - 0.5)) < 0.42
    base = np.where((f & hole)[:, None], rgb("#E89A80") if not DAY else rgb("#8ABAD8"), base)
    w = m == BENCH
    base = np.where(w[:, None], base * grain(p, 0.5)[:, None], base)
    return dict(base=base, gloss=np.where((m == POLE) | (m == RIM) | b, 0.35, np.where(c, 0.10, 0.03)))


def back(o, d):
    x, y, ok = far_away(d)
    k = town(far=60, tall=(1.0, 6.5), wide=4.2, wall="#5A3A72" if not DAY else "#8A9AB8", lit="#FFD080" if not DAY else "#C8D8E8", share=0.24, dome=0.06, mist="#A8587A" if not DAY else "#B8C8DC")
    c, a = k(o + V(0, 0.6, 0), d)
    if not DAY:                                                  # the sun, half behind the houses
        q = np.hypot(x + 9.5, y - 10.5)
        s = ok & (q < 7.6) & (a < 0.5)
        c[s], a[s] = far(mix(rgb("#FFF0B0"), rgb("#FFB060"), np.clip((10.5 - y[s]) / 8, 0, 1))), 1
    return c, a


pic, cover, _ = shot.take(Scene(parts, surface, [((-11, -0.02, -7.8), (11, 6.2, 5.6))], SKY_, **LIGHT), back)
mask = cover > 0.5
_, front, _ = shot.take(Scene(lambda x, y, z: [(np.maximum(np.hypot(np.hypot(x - HX, z - HZ) - RR, y - HY) - 0.038, HZ - z), RIM)], surface, [((-0.7, HY - 0.1, HZ), (0.7, HY + 0.1, HZ + 0.7))], SKY_, **LIGHT))
BALLS = orb(15.5, basket, 6, (1, 0.25, 0.1), sun=(0.55, 0.45, 0.45) if not DAY else (-0.45, 0.7, 0.55), warm=LIGHT["warm"], bright=1.25)
sheet = Sheet([(pic, mask), *BALLS, *BALLS], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(30, 12, 0.30)] if not DAY else []
if DAY:
    clo, cm = puffs(300, 84, 4, "#FFFFFF", "#E8F2FA", "#B8D0E8", many=3)
    cs = Sheet([(clo, cm)], 14)
    kit.OWN.update(cs.ink.values())
    layers += [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), C * 1.5, 0.08, shot.at, (0, -300))]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
E = 6
T0, T1, T2 = 0.06, 0.30, 0.44                                    # thrown, at the ring, on the ground
def way(t):
    """Up and over from our side, through the ring, down, three bounces away."""
    s = t * 0.94 + T0
    if s < T1:
        k = (s - T0) / (T1 - T0)
        return (2.6 * (1 - k) ** 1.2, 1.2 + (HY + 0.35 - 1.2) * k + 6.4 * k * (1 - k), 5.4 + (HZ - 5.4) * k)
    k = (s - T1) / (T2 - T1)
    if k < 1:
        return (0, HY + 0.35 - (HY + 0.02) * (0.35 * k + 0.65 * k * k), HZ)
    f, x, h = (s - T2) / (1 - T2), 0.0, 2.1
    a = [(0, 0.34, 1.9), (0.34, 0.62, 1.15), (0.62, 0.84, 0.6), (0.84, 1.0001, 0.25)]
    for u, v, h in a:
        if f <= v:
            q = (f - u) / (v - u)
            return (-3.9 * f, 0.33 + h * 4 * q * (1 - q), HZ + 1.6 * f)
go = fly(shot, E, way, 60, T0, 1.0)
go = [{**m, "keys": m["keys"][:-1] + [[1, m["keys"][-1][1]]]} for m in go]
vis = move("alpha", E, (0, 0), (T0, 0), (T0 + 0.02, 1), (0.93, 1), (0.99, 0), (1, 0))
layers += turning(sheet, BALLS, C, 0.5, shot.at, (0, 0), 0.75, [*go, vis])
# the net, quiet and when the ball goes through; and the front of the ring over the ball
def net(k):
    w, h = 64, 50
    g = [["."] * w for _ in range(h)]
    for s in range(12):
        for sgn in (-1, 1):
            for j in range(h * 3):
                t = j / (h * 3)
                a = 6.28319 * s / 12 + sgn * t * 2.1
                bulge = 0.16 * k * math.exp(-((t - 0.55) / 0.22) ** 2)
                r = RR * (1 - 0.42 * t ** 0.7 + bulge) * 47 * 12 / (12 - HZ)
                i = round(w / 2 + r * math.cos(a) - 0.5)
                if 0 <= i < w:
                    g[min(h - 1, round(t * (h - 1 - 5 * (1 - k)) + 0.05 * r * math.sin(a) + 0.5))][i] = "x" if math.sin(a) > 0 else "y"
    return ["".join(v) for v in g]
a, b = shot.spot(HX, HY, HZ)
ink = {"x": "#FFF6EC" if not DAY else "#FFFFFF", "y": "#C89AA8" if not DAY else "#B8C4D4"}
kit.OWN.update(ink.values())
layers.append(pixels(net(0), ink, C, 0.55, shot.at, (round(a, 1), round(b, 1)), (0.5, 0), moves=[move("alpha", E, (0, 1), (T1, 0), (T1 + 0.09, 1), (1, 1), ease="step")]))
layers.append(pixels(net(1), ink, C, 0.55, shot.at, (round(a, 1), round(b, 1)), (0.5, 0), moves=[move("alpha", E, (0, 0), (T1, 1), (T1 + 0.09, 0), (1, 0), ease="step")]))
layers += shot.cut(sheet, sheet.rows(pic, front > 0.5), 0.56)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#2E2A6A", "#5A3E8A", "#C8587E", "#FFB070"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.34, 0.54, 0.70], L, still=1.6)
