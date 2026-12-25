"""Writes live.json: A cup of coffee on a wooden table; a leaf of milk is poured into the foam, stays for a while and melts away. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.75), (0, 7.4, 10), 0, 45, 222, 112)
TABLE, WALL, CUP, FOAM, SAUCER, BEAN, SPOON, COOKIE, CLOTH, POT, PLANT, SOIL = range(12)
r_ = np.random.RandomState(8)
BEANS = [(-2.9 + 0.95 * r_.rand(), 1.7 + 1.5 * r_.rand(), 180 * r_.rand()) for _ in range(12)] + [(-2.0 + 0.5 * r_.rand(), 3.3 + 0.5 * r_.rand(), 180 * r_.rand()) for _ in range(3)]
TOP = 1.36                                                       # how high the foam is


def make(leaf):
    def parts(x, y, z):
        yield y + 0.0 * x, TABLE
        yield z + 5.2, WALL
        r = np.hypot(x, z - 0.4)
        out = np.interp(y, [0.12, 0.22, 0.50, 0.95, 1.55], [0.72, 0.98, 1.36, 1.60, 1.72])
        c = np.maximum(np.abs(r - out + 0.05) - 0.055, np.abs(y - 0.86) - 0.70) * 0.75
        A, B = spin(x, z - 0.4, 28)
        h = np.maximum(np.abs(np.hypot((A - 1.88) * 0.95, y - 0.92) - 0.36) - 0.085, np.abs(B) - 0.11 - 0.02 * np.cos(y * 9))
        yield np.minimum(c, np.maximum(h, 1.52 - A)) * 0.9, CUP
        yield np.maximum(r - np.interp(y, [0.12, 0.22, 0.50, 0.95, 1.55], [0.72, 0.98, 1.36, 1.60, 1.72]) + 0.05, np.abs(y - TOP + 0.05 - 0.03 * step(1.35, 1.6, r)) - 0.05) * 0.8, FOAM
        s = np.maximum(np.abs(y - 0.07 - 0.20 * step(1.5, 2.55, r)) - 0.045, r - 2.55) * 0.8
        yield s, SAUCER
        b = None
        for u, w, t in BEANS:
            p, q = spin(x - u, z - w, t)
            d = np.maximum(ball(p, y - 0.09, q, 0.17, 0.10, 0.115), -box(p, y - 0.19, q - 0.015 * np.sin(p * 20), 0.15, 0.03, 0.010))
            b = d if b is None else np.minimum(b, d)
        yield b, BEAN
        p, q = spin(x - 1.55, z - 2.35, -22)
        sp = np.minimum(np.maximum(np.abs(ball(p + 0.62, y - 0.36, q, 0.32, 0.12, 0.20)) - 0.018, y - 0.37), stick(p, y, q, (-0.34, 0.33, 0), (1.25, 0.42, 0), 0.040, 0.055))
        yield sp, SPOON
        k = np.minimum(np.maximum(np.hypot(x - 2.55, z - 2.75) - 0.60, np.abs(y - 0.10) - 0.09) - 0.02, np.min([ball(x - 2.55 - 0.42 * math.cos(a) * f, y - 0.20, z - 2.75 - 0.42 * math.sin(a) * f, 0.095, 0.06, 0.085) for a, f in ((0, 1), (1.1, 0.8), (2.2, 1), (3.1, 0.6), (4.0, 1), (5.2, 0.9), (0.6, 0.2))], 0))
        yield k, COOKIE
        yield box(x + 2.7, y - 0.015, z + 0.7, 1.15, 0.02, 1.7, 0.01) + 0.008 * np.sin(x * 9 + z * 3), CLOTH
        r2 = np.hypot(x - 2.75, z + 2.4)
        yield np.maximum(r2 - np.interp(y, [0, 1.0], [0.50, 0.72]), np.abs(y - 0.5) - 0.5) * 0.8, POT
        d = None
        for i in range(11):
            a, e = i * 2.4, 0.55 + 0.5 * ((i * 0.382) % 1)
            q0 = (2.75 + 0.1 * math.cos(a), 0.95, -2.4 + 0.1 * math.sin(a))
            q1 = (2.75 + e * math.cos(a), 1.75 + 0.75 * ((i * 0.618) % 1), -2.4 + e * math.sin(a))
            st = stick(x, y, z, q0, q1, 0.025, 0.015)
            lf = ball(x - q1[0], y - q1[1], z - q1[2], 0.30, 0.24, 0.10)
            d = np.minimum(st, lf) if d is None else np.minimum(d, np.minimum(st, lf))
        yield d, PLANT

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#9A6238", "#C8A078", "#F4EEE4", "#A8602C", "#F4EEE4", "#4A2614", "#D8DCE4", "#D8A050", "#5A8AA0", "#C86A48", "#4E9A52", "#3A241A")])[m].copy()
        t = m == TABLE
        base = np.where(t[:, None], base * (planks(z, x, 1.25, 6.0) * (0.78 + 0.34 * rough(x * 1.1, z * 9)))[:, None], base)
        w = m == WALL
        base = np.where(w[:, None], base * (0.92 + 0.12 * rough(x * 2, y * 2))[:, None], base)
        f = m == FOAM
        if f.any():
            X, Z = x[f], (z[f] - 0.4)
            r = np.hypot(X, Z)
            crema = mix(rgb("#8A4418"), rgb("#C47A38"), np.clip(rough(X * 3, Z * 3) * 1.3 - 0.15, 0, 1)) * (1 - 0.42 * step(1.25, 1.62, r))[:, None]
            bub = chance(np.floor(X * 30), np.floor(Z * 30)) < 0.05 + 0.25 * step(1.35, 1.6, r)
            crema = np.where(bub[:, None], crema * 1.25, crema)
            if leaf:
                # a leaf of milk: a stem through the middle, layers that bend up at both sides, a heart at the top
                v = -(Z + 0.05)                                   # up in the cup: from -1.15 to 1.15
                wide = np.interp(v, [-1.12, -0.95, -0.55, 0.0, 0.5, 0.80, 1.05, 1.18], [0.0, 0.42, 0.80, 0.86, 0.66, 0.50, 0.30, 0.0])
                ax = np.abs(X)
                wave = np.modf(np.abs((v - 0.62 * ax ** 1.25 + 0.02 * np.sin(ax * 14)) * 4.6 + 20))[0]
                milk = (ax < wide) & (wave < 0.60) & (v < 0.72)
                heart = (np.hypot(ax - 0.155, v - 0.86) < 0.175) | ((ax * 1.05 + np.abs(v - 0.74) * 0.75 < 0.27) & (v < 0.86))
                stem = (ax < 0.030 + 0.012 * (v < -0.8)) & (v > -1.30) & (v < 0.70)
                on = (milk & (ax > 0.045)) | heart | (stem & (v < -1.0))
                soft = (0.94 + 0.10 * rough(X * 8, Z * 8))[:, None]
                crema = np.where(on[:, None], rgb("#FFF4E0") * soft, crema)
            base[f] = crema
        if not DAY:
            base = np.where((m == WALL)[:, None], base * V(0.30, 0.26, 0.34), base)
        c = (m == CUP)
        band = c & (np.abs(y - 1.42) < 0.028) & (n[:, 1] < 0.7)
        base = np.where(band[:, None], rgb("#4A7A92"), base)
        s = (m == SAUCER) & (np.abs(np.hypot(x, z - 0.4) - 2.38) < 0.035)
        base = np.where(s[:, None], rgb("#4A7A92"), base)
        b = m == BEAN
        base = np.where(b[:, None], base * (0.75 + 0.6 * rough(x * 7, z * 7))[:, None], base)
        k = m == COOKIE
        base = np.where(k[:, None], np.where((y > 0.205)[:, None], rgb("#4A2818"), base * (0.75 + 0.45 * rough(x * 9, y * 9, z * 9))[:, None]), base)
        q = m == CLOTH
        a, b2 = np.modf(np.abs(x * 3.2 + 40))[0] < 0.5, np.modf(np.abs(z * 3.2 + 40))[0] < 0.5
        base = np.where(q[:, None], np.where((a & b2)[:, None], rgb("#4A7A92"), np.where((a | b2)[:, None], rgb("#A8C4CC"), rgb("#F4F0E8"))) * (0.9 + 0.12 * chance(np.floor(x * 40), np.floor(z * 40)))[:, None], base)
        l = m == PLANT
        base = np.where(l[:, None], base * (0.70 + 0.55 * rough(x * 5, y * 5, z * 5))[:, None], base)
        return dict(base=base, gloss=np.where(c | (m == SAUCER) | (m == SPOON), 0.55, np.where(b, 0.35, np.where(f, 0.10, 0.06))), metal=(m == SPOON) * 0.6)

    return Scene(parts, surface, [((-6, -0.02, -5.25), (6, 6.8, 5.2))], fade([(0, "#8A6A50"), (1, "#5A4030")]), sun=(-0.52, 0.62, 0.40), warm="#FFE8C4" if DAY else "#9AA8E0", bright=1.0 if DAY else 0.40, cool="#8AA0C8" if DAY else "#5A58A0", dim=0.55, lamps=[] if DAY else [((2.0, 4.2, 1.6), "#FFB45C", 3.0), ((-2.6, 3.6, -2.6), "#FFA048", 2.6)])


pic, cover, _ = shot.take(make(True))
other_, _, _ = shot.take(make(False))
mask = cover > 0.5
diff = np.abs(pic - other_).sum(-1) > 0.05
wall_ = plain_wall(pic, mask, 4, 70)
sheet = Sheet([(pic, mask), (other_, diff)], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the pouring: the plain foam lies over the leaf in rows that go away one after the other, from the stem side up
ys = np.where(diff.any(1))[0]
y0, y1, N = ys.min(), ys.max() + 1, 14
for i in range(N):
    a, b = y0 + (y1 - y0) * i // N, y0 + (y1 - y0) * (i + 1) // N
    one = np.zeros_like(diff)
    one[a:b] = diff[a:b]
    if one.any():
        t = 0.060 + 0.16 * (i / N)
        layers += shot.cut(sheet, sheet.rows(other_, one), 0.31, moves=[move("alpha", L, (0, 1), (t, 1), (t + 0.012, 0), (0.90, 0), (0.97, 1), (1, 1))])
STEAM = ["..xxx...", ".xxxxxx.", "xxxxxxxx", "xxxxxxxx", ".xxxxxx.", "..xxx..."]
kit.OWN.add("#FFF6E8")
for k in range(7):
    a, b = shot.spot(-0.9 + 0.3 * k, TOP + 0.2, 0.1 + 0.3 * (k % 3))
    layers.append(pixels(STEAM, {"x": "#FFF6E8"}, C * 1.2, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", 8, 0, -120, phase=k * 0.382 % 1, ease="line"), move("x", 8, 0, 9, -7, 10, phase=k * 0.382 % 1), move("scale", 8, 0.7, 2.6, phase=k * 0.382 % 1), move("alpha", 8, (0, 0), (0.2, 0.16), (0.6, 0.09), (1, 0), phase=k * 0.382 % 1)]))
if DAY:
    layers += rise(shot.at, (40, -150), C, 12, 260, 120, ("#FFE8B8", "#FFF4D8"), every=12, seed=4)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], [wall_, wall_], [0, 1], L, still=12)
