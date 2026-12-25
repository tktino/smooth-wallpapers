"""Writes live.json: A garden full of flowers: coneflowers, daisies, lavender, poppies; two butterflies go from one to the next. Run it after changing anything here, then tools/build.py."""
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
def moonlit(sh, by=(0.52, 0.58, 0.86)):
    """The colors of a small picture by night."""
    if not DAY:
        sh.ink = {k: "#%02X%02X%02X" % tuple(int(int(v[i:i + 2], 16) * f) for i, f in zip((1, 3, 5), by)) for k, v in sh.ink.items()}
    return sh
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")

shot = Shot((0.5, 0.80), (0, 2.0, 12), 0, 46, 214, 92)
GRASS, STEM, LEAFM, PINK, DAISY, POPPY, LAV, HEART, FENCE, BUSH = range(10)
r_ = np.random.RandomState(14)
PL = []                                                          # x, z, height, kind, size, lean
for i in range(900):
    x, z = r_.uniform(-5.2, 5.2), r_.uniform(-4.5, 3.9)
    if len(PL) > 105 or any(np.hypot(x - a[0], (z - a[1]) * 0.8) < 0.46 for a in PL):
        continue
    k = r_.randint(4)
    h = (1.35, 1.0, 1.15, 1.2)[k] * r_.uniform(0.75, 1.25) + 0.12 * max(0, -z) + 0.3 * (abs(x) > 1.6) 
    h *= max(0.45, min(1, 1 - 0.17 * (z + 0.6)))
    PL.append((x, z, h, k, r_.uniform(0.85, 1.15), r_.uniform(-0.16, 0.16)))


def parts(x, y, z):
    b = 0.32 * chance(np.floor(x * 14), np.floor(z * 9)) * (0.6 + 0.8 * rough(x * 0.7, z * 0.7))
    yield (y - b) * 0.45, GRASS
    out = {k: np.full(x.shape, 0.45, F) for k in (STEM, LEAFM, PINK, DAISY, POPPY, LAV, HEART)}
    for u, w, h, k, s, l in PL:
        i = np.where((np.abs(x - u - l * y) < 0.62) & (np.abs(z - w) < 0.62) & (y < h + 0.6))
        if not len(i[0]):
            continue
        X, Y, Z = x[i] - u - l * y[i], y[i], z[i] - w
        def put(m, d):
            out[m][i] = np.minimum(out[m][i], d)
        put(STEM, np.maximum(np.hypot(X, Z) - 0.026, Y - h))
        for a, g in ((0.7 + u, 0.35), (3.6 + u, 0.55), (2.2 + u, 0.2)):
            A, B = X * math.cos(a) + Z * math.sin(a), -X * math.sin(a) + Z * math.cos(a)
            t = np.clip(A / 0.42, 0.02, 0.98)
            put(LEAFM, np.maximum(np.maximum(np.abs(B) - 0.095 * np.sin(np.pi * t), np.abs(Y - h * g - 0.34 * t + 0.20 * t * t) - 0.014), np.maximum(-A, A - 0.42)) * 0.6)
        r, a = np.hypot(X, Z), np.arctan2(Z, X)
        yy = Y - h
        if k == 0:                                               # coneflower: petals hang, a spiny cone
            e = (a / 6.28319 * 13)
            e = np.abs(e - np.round(e)) / 13 * 6.28319
            y1 = 0.02 - 0.55 * np.clip(r - 0.10, 0, 1) ** 1.3 - 0.12 * np.clip(r, 0, 1)
            put(PINK, np.maximum(np.maximum(r * np.sin(e) - 0.064 * s, r - 0.40 * s), np.maximum(np.abs(yy - y1) - 0.017, 0.08 - r)) * 0.6)
            put(HEART, ball(X, yy - 0.02, Z, 0.15 * s, 0.15 * s, 0.15 * s) + 0.018 * np.sin(a * 12) * np.sin(yy * 60))
        elif k == 1:                                             # daisy, turned to us
            Yb, Zb = spin(yy, Z, 52)
            r2, a2 = np.hypot(X, Zb), np.arctan2(Zb, X)
            e = a2 / 6.28319 * 17
            e = np.abs(e - np.round(e)) / 17 * 6.28319
            put(DAISY, np.maximum(np.maximum(r2 * np.sin(e) - 0.042 * s, r2 - 0.36 * s), np.abs(Yb - 0.05 * r2) - 0.014) * 0.6)
            put(HEART, ball(X, Yb - 0.02, Zb, 0.11 * s, 0.065, 0.11 * s))
        elif k == 2:                                             # poppy: a bowl with waves
            q = np.sqrt(X * X + (yy - 0.20) ** 2 + Z * Z)
            put(POPPY, np.maximum(np.abs(q - 0.24 * s - 0.02 * np.sin(a * 4 + u * 3)) - 0.014, yy - 0.22 - 0.05 * np.sin(a * 4 + u)) * 0.7)
            put(HEART, ball(X, yy - 0.10, Z, 0.075))
        else:                                                    # lavender: a spike of small blooms
            t = np.clip((yy + 0.35) / 0.75, 0, 1)
            put(LAV, np.maximum(r - (0.105 - 0.065 * t) * s * (0.72 + 0.35 * np.abs(np.sin((yy + 0.35) * 26 + np.sin(a * 5)))), np.abs(yy - 0.03) - 0.40) * 0.6)
    for m, d in out.items():
        yield d, m
    u = np.abs(np.modf(np.abs(x / 0.62 + 40.5))[0] - 0.5) * 0.62
    f = np.maximum(np.maximum(u - 0.20, np.abs(z + 5.4) - 0.045), y - 2.05 - 0.22 * np.clip(1 - u / 0.20, 0, 1))
    yield np.minimum(f, np.maximum(np.abs(np.abs(y - 1.15) - 0.55) - 0.07, np.abs(z + 5.5) - 0.05)), FENCE
    c = np.min([ball(x - q, y - v, z - w, s) for q, v, w, s in ((-3.6, 2.0, -7.4, 1.5), (-1.6, 1.7, -7.8, 1.3), (3.4, 2.1, -7.4, 1.6), (1.4, 1.5, -8.0, 1.2), (5.4, 1.8, -7.5, 1.4), (-5.6, 1.8, -7.6, 1.4))], 0)
    yield (c + 0.35 * (rough(x * 2.6, y * 2.6, z * 2.6, 4) - 0.5)) * 0.65, BUSH


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5AA046", "#4A8A3A", "#5AA048", "#F070A8", "#FFFFFF", "#F0402E", "#9A78E8", "#F8B828", "#FFF8EC", "#4A8A42")])[m].copy()
    g = m == GRASS
    base = np.where(g[:, None], mix(rgb("#3A7A34"), rgb("#86BC4A"), np.clip(y * 3.0, 0, 1)) * (0.8 + 0.3 * chance(np.floor(x * 14), np.floor(z * 9), 2.0))[:, None], base)
    q = np.array([[a[0], a[1], a[2], a[3], a[5]] for a in PL], F)
    fl = np.where((m >= PINK) & (m <= HEART))[0]
    if len(fl):
        k = np.hypot(x[fl][:, None] - q[:, 0] - q[:, 4] * y[fl][:, None], z[fl][:, None] - q[:, 1]).argmin(1)
        w = q[k]
        r = np.hypot(x[fl] - w[:, 0] - w[:, 4] * y[fl], z[fl] - w[:, 1])
        c, mm = base[fl].copy(), m[fl]
        c = np.where((mm == PINK)[:, None], mix(rgb("#D84A8E"), rgb("#FFA8D0"), np.clip(r * 2.8 - 0.1, 0, 1)), c)
        c = np.where(((mm == PINK) & (chance(k * 1.0) < 0.3))[:, None], c * V(1.0, 1.25, 0.35), c)
        c = np.where(((mm == HEART) & (w[:, 3] == 0))[:, None], np.where((np.sin(y[fl] * 60) > 0)[:, None], rgb("#E87A28"), rgb("#8A3A20")), c)
        c = np.where(((mm == HEART) & (w[:, 3] == 2))[:, None], rgb("#2A2030"), c)
        yy = y[fl] - w[:, 2]
        c = np.where(((mm == POPPY) & (yy < 0.05))[:, None], rgb("#3A1420"), c)
        c = np.where(((mm == POPPY) & (chance(k * 1.0, 3.0) < 0.35))[:, None], c * V(1.05, 2.8, 0.9), c)
        c = np.where((mm == LAV)[:, None], c * (0.72 + 0.55 * chance(np.floor(x[fl] * 26), np.floor(y[fl] * 26), np.floor(z[fl] * 26)))[:, None], c)
        base[fl] = c
    b = m == BUSH
    base = np.where(b[:, None], base * (0.66 + 0.6 * rough(x * 6, y * 6, z * 6, 3))[:, None], base)
    ro = b & (chance(np.floor(x * 5), np.floor(y * 5), np.floor(z * 5)) < 0.10)
    base = np.where(ro[:, None], rgb("#F8A0B8"), base)
    f = m == FENCE
    base = np.where(f[:, None], base * (0.86 + 0.16 * rough(x * 9, y * 2, 0.0, 3))[:, None], base)
    return dict(base=np.clip(base, 0, 1), gloss=np.full(len(x), 0.04), thin=np.where((m >= LEAFM) & (m <= LAV), 0.5, np.where(g, 0.2, 0)))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#7AA08A", "#A8C8A8") if DAY else ("#26305E", "#3A4A7E")
    t = 3.0 + 10 * (rough(x / 17 + 3, 2.0, 0.0, 4) - 0.36) * 2
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.5, y * 0.5, 0.0, 4))), ok & (y < t))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-6.5, -0.02, -9.6), (6.5, 4.4, 7.4))], SKY_, **LIGHT), back)
mask = cover > 0.5


def flyer(k, tone, spot_):
    """A butterfly from the side and above; its wings in one of six places between open and closed."""
    up = 0.5 + 0.5 * math.cos(6.28319 * k / 6)                    # 1 wings together above, 0 flat
    a = math.radians(-8 + 78 * up)
    def wing(x, y, z, s):
        Z = z * s
        u, v = Z * math.cos(a) + y * math.sin(a), -Z * math.sin(a) + y * math.cos(a)
        g, r = np.arctan2(u, x + 0.02), np.hypot(x + 0.02, u)
        fore = r - 0.98 * np.clip(np.cos((g - 0.95) * 1.35), 0, 1) ** 0.42 * (0.92 + 0.05 * np.cos(g * 9))
        hind = r - 0.72 * np.clip(np.cos((g - 2.10) * 1.25), 0, 1) ** 0.40 * (0.94 + 0.06 * np.cos(g * 13))
        e = np.minimum(fore, hind)
        return np.maximum(np.maximum(e * 0.5, np.abs(v) - 0.014), -u), u, r, g, e
    def q(x, y, z):
        yield np.minimum(wing(x, y, z, 1)[0], wing(x, y, z, -1)[0]) * 0.8, 0
        yield np.min([stick(x, y, z, (-0.42, -0.02, 0), (0.10, 0.02, 0), 0.05, 0.075), ball(x - 0.20, y - 0.03, z, 0.085)], 0), 1
        yield np.min([stick(x, y, z, (0.25, 0.06, s * 0.03), (0.52, 0.22, s * 0.14), 0.014) for s in (-1, 1)] + [ball(x - 0.52, y - 0.22, np.abs(z) - 0.14, 0.032)], 0), 1
    def f(p, n, m):
        x, y, z = p.T
        w = [wing(x, y, z, s) for s in (1, -1)]
        one_ = np.abs(w[0][0]) < np.abs(w[1][0])
        u, r, g, e = [np.where(one_, w[0][i], w[1][i]) for i in (1, 2, 3, 4)]
        c = mix(rgb(tone[0]), rgb(tone[1]), np.clip(r * 1.2, 0, 1))
        vein = np.abs(np.modf(np.abs(g * 3.4 + 20.5))[0] - 0.5) < 0.055
        rim = e > -0.13
        dot = rim & (e < -0.045) & (np.abs(np.modf(np.abs(g * 5.2 + 20))[0] - 0.5) < 0.22)
        c = np.where((vein | rim)[:, None], rgb("#1E1826"), c)
        c = np.where(dot[:, None], rgb("#FFFFFF"), c)
        if spot_:
            for G, R in ((0.95, 0.62), (2.15, 0.46)):
                d = np.hypot((g - G) * r, r - R)
                c = np.where((d < 0.13)[:, None], np.where((d < 0.055)[:, None], rgb("#FFFFFF"), np.where((d < 0.095)[:, None], rgb("#2A1A3A"), rgb("#F8E08A"))), c)
        return dict(base=np.where((m == 1)[:, None], rgb("#2A2028"), c), gloss=np.full(len(x), 0.06), thin=np.where(m == 0, 0.6, 0))
    return Scene(q, f, [((-0.8, -0.35, -1.1), (1.0, 1.1, 1.1))], SKY_, sun=(-0.2, 0.7, 0.7), warm="#FFFFFF", bright=1.1, cool="#A8B8E0", dim=0.8)


bs = Shot(shot.at, (-1.5, 9.0, 9), 0.2, 30, 40, 34, wide=72)
KIND = [(("#F8A028", "#F06A18"), False), (("#48B8F0", "#2A62D8"), True)]
FLY = [[bs.take(flyer(k, *t), None, 4)[:2] for k in range(4)] for t in KIND]
FLY = [[(a, b > 0.42) for a, b in f] for f in FLY]
sheet = Sheet([(pic, mask)], 89)
toys = Sheet([q for f in FLY for q in f], 40)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(5, -292)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
top_of = lambda i: shot.spot(PL[i][0] + PL[i][5] * PL[i][2], PL[i][2] + 0.10, PL[i][1])
good = sorted((i for i in range(len(PL)) if PL[i][3] in (0, 1) and abs(top_of(i)[0]) < 140 and PL[i][1] > -2.5), key=lambda i: top_of(i)[0])
WAYS = [[good[len(good) * q // 7] for q in (1, 5, 3)], [good[len(good) * q // 7] for q in (6, 2, 4)]]
for b, way in enumerate(WAYS):
    pts = []
    n = len(way)
    for j in range(n):                                           # sits on a flower, rises, dances over to the next one
        (x0, y0), (x1, y1) = top_of(way[j]), top_of(way[(j + 1) % n])
        y0, y1 = y0 - 10, y1 - 10
        t0 = j / n
        pts += [(t0, x0, y0, 0), (t0 + 0.13, x0, y0, 0)]
        for k in range(1, 9):
            e = k / 9
            pts.append((t0 + 0.13 + e * (1 / n - 0.13), x0 + (x1 - x0) * (e * e * (3 - 2 * e)) + 13 * math.sin(e * 15 + b), y0 + (y1 - y0) * e - 105 * math.sin(math.pi * e) ** 0.8 + 11 * math.sin(e * 22), 0))
    pts.append((1, pts[0][1], pts[0][2], 0))
    go = [move("x", 24, *[(round(t, 4), round(x, 1)) for t, x, *_ in pts]), move("y", 24, *[(round(t, 4), round(y, 1)) for t, _, y, _ in pts]), move("turn", 24, -18, 14, -20, 12, -18, phase=b * 0.4)]
    # wings: four pictures there and back; slow while it sits
    seq, T = [], 0.0
    ks = {q: [] for q in range(4)}
    t, i = 0.0, 0
    order_ = [0, 1, 2, 3, 2, 1]
    while t < 0.9995:
        q = order_[i % 6]
        seq.append((t, q))
        sit = (t * n) % 1 < 0.13 * n
        t += (0.0125 if sit else 0.0033)
        i += 1
    for q in range(4):
        last = None
        for t, w in seq:
            on = 1 if w == q else 0
            if on != last:
                ks[q].append((round(t, 4), on))
                last = on
        ks[q].append((1, ks[q][0][1]))
        a, c = FLY[b][q]
        layers.append(lone(toys.rows(a, c), toys.ink, C * (1.0 if b == 0 else 0.9), 0.5 + 0.02 * b, shot.at, (0, 0), bs.hold, moves=[*go, move("alpha", 24, *ks[q], ease="step")]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=9.0)
