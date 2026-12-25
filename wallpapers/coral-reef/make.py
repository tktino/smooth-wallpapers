"""Writes live.json: A sea turtle glides over a bright reef: branching corals, brain corals, sponges, fans; small fish come by. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#2A7AA8"), (1, "#8ADCF0")]) if DAY else fade([(0, "#1A3A78"), (1, "#2A4A98")])
LIGHT = dict(sun=(-0.25, 0.85, 0.50), warm="#E8FFF4" if DAY else "#7A9AF0", bright=1.05 if DAY else 0.55, cool="#5AB0E0" if DAY else "#3A58B0", dim=0.72)
def moonlit(sh, by=(0.52, 0.58, 0.86)):
    """The colors of a small picture by night."""
    if not DAY:
        sh.ink = {k: "#%02X%02X%02X" % tuple(int(int(v[i:i + 2], 16) * f) for i, f in zip((1, 3, 5), by)) for k, v in sh.ink.items()}
    return sh

shot = Shot((0.5, 0.80), (0, 2.6, 13), 0, 42, 220, 96)
SAND, ROCK, STAG, BRAIN, TUBE, FAN, ANEM, STAR_, PLATE = range(9)
r_ = np.random.RandomState(11)


def branch(seed, x0, z0, s, spread=0.6):
    """A coral like a small tree: arms that fork twice."""
    r = np.random.RandomState(seed)
    out = []
    def grow(p, a, b, l, w, d):
        q = p + l * np.array([math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b)])
        out.append((p, q, w, w * 0.8))
        if d:
            for k in range(3 if d > 1 else 2):
                grow(q, a * 0.6 + spread * (0.6 + 0.5 * r.rand()) * (1 if k % 2 else -1) * (0.4 if k == 2 else 1), b + r.uniform(-1.2, 1.2), l * (0.70 + 0.2 * r.rand()), w * 0.78, d - 1)
    for k in range(5):
        grow(np.array([x0, 0.1, z0]), 0.25 + 0.75 * (k / 4), k * 2.4, 0.55 * s, 0.11 * s, 2)
    return out


STAGS = [branch(3, -2.0, -0.6, 1.25), branch(5, 1.9, -3.0, 1.5), branch(8, -3.9, -4.5, 1.5)]
def mound(x, z):
    return 0.55 * np.exp(-((x + 2.6) / 1.6) ** 2 - ((z + 1.4) / 1.5) ** 2) + 1.25 * np.exp(-((x - 3.0) / 1.8) ** 2 - ((z + 2.6) / 1.6) ** 2) + 1.7 * np.exp(-((x + 3.6) / 2.0) ** 2 - ((z + 6.0) / 1.8) ** 2) + 1.0 * np.exp(-((x - 0.6) / 1.6) ** 2 - ((z + 7.5) / 1.8) ** 2)


BRAINS = [(0.85, 0.42, 0.9, 0.62), (-2.9, 0.75, 1.6, 0.42), (2.35, 1.15, -1.0, 0.55), (-0.4, 0.55, -5.4, 0.8)]
TUBES = [(3.1, 1.4, -1.6, 1.3, 0.21), (3.5, 1.35, -1.9, 1.7, 0.24), (2.75, 1.2, -2.0, 1.0, 0.19), (-1.2, 0.0, -2.9, 1.1, 0.20), (-0.85, 0.0, -3.2, 1.5, 0.23), (-1.6, 0.0, -3.3, 0.8, 0.18)]
FANS = [(-3.1, 1.2, -4.6, 1.35, 15), (1.35, 0.1, -4.6, 1.5, -20)]


def parts(x, y, z):
    h = mound(x, z)
    yield (y - 0.06 * np.sin(z * 4 + 1.5 * np.sin(x)) - 0.10 * rough(x, z, 0.0, 2)) * 0.8, SAND
    yield (y - h * 1.25 + 0.35 - 0.55 * (rough(x * 1.3, y * 1.3, z * 1.3, 4) - 0.5)) * 0.5, ROCK
    d = None
    for g, i in zip(STAGS, range(9)):
        base_ = float(mound(np.array([g[0][0][0]]), np.array([g[0][0][2]]))[0]) * 1.1 - 0.2
        b = np.hypot(x - g[0][0][0], z - g[0][0][2])
        e = np.maximum(b - 2.4, 0.4)
        k = np.where(b < 2.6)
        if len(k[0]):
            X, Y, Z = x[k], y[k] - base_, z[k]
            q = None
            for p1, p2, w1, w2 in g:
                c = stick(X, Y, Z, p1, p2, w1, w2)
                q = c if q is None else np.minimum(q, c)
            e[k] = q + 0.007 * np.sin(X * 34) * np.sin(Y * 34) * np.sin(Z * 34)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.85, STAG
    b = np.min([ball(x - u, y - v, z - w, s, s * 0.8, s) for u, v, w, s in BRAINS], 0)
    yield (b + 0.035 * np.sin(rough(x * 2.2, y * 2.2, z * 2.2, 2) * 46)) * 0.7, BRAIN
    t = np.min([np.maximum(np.maximum(np.hypot(x - u - 0.10 * (y - v), z - w) - r * (0.72 + 0.30 * np.clip((y - v) / h_, 0, 1.1)) - 0.05 * np.exp(-((y - v - h_ + 0.05) / 0.07) ** 2) - 0.022 * np.sin(np.arctan2(z - w, x - u - 0.10 * (y - v)) * 9), np.abs(y - v - h_ / 2) - h_ / 2), np.where(y > v + h_ * 0.5, 0.62 * r - np.hypot(x - u - 0.10 * (y - v), z - w), -9)) for u, v, w, h_, r in TUBES], 0)
    yield t * 0.8, TUBE
    f = None
    for u, v, w, s, a in FANS:
        X, Z = spin(x - u, z - w, a)
        Y = y - v
        e = np.maximum(np.maximum(np.hypot(X / 0.95, (Y - s * 0.62) / 1.0) - s * 0.66, np.abs(Z - 0.08 * np.sin(X * 3)) - 0.022), -9)
        f = e if f is None else np.minimum(f, e)
    yield f * 0.8, FAN
    a = None
    for u, v, w in ((-0.55, 0.05, 2.6), (1.95, 0.05, 2.4)):
        for i in range(17):
            t_ = i * 2.4
            r = 0.09 * math.sqrt(i)
            c = stick(x, y, z, (u + r * math.cos(t_) * 0.7, v, w + r * math.sin(t_) * 0.7), (u + r * 1.6 * math.cos(t_), v + 0.52 - 0.35 * r, w + r * 1.6 * math.sin(t_)), 0.045, 0.05)
            a = c if a is None else np.minimum(a, c)
    yield a, ANEM
    q = np.hypot(x - 0.2, z - 3.5)
    g = np.arctan2(z - 3.5, x - 0.2)
    yield np.maximum(q - 0.17 - 0.19 * np.cos(g * 2.5) ** 6, np.abs(y - 0.06) - 0.07 + 0.12 * q) * 0.6, STAR_
    p = np.min([np.maximum(np.hypot(x - u, (z - w) * 1.2) - s, np.abs(y - v - 0.16 * np.hypot(x - u, z - w) ** 2 - 0.05 * np.sin(np.arctan2(z - w, x - u) * 7)) - 0.045) for u, v, w, s in ((3.2, 0.95, 0.5, 0.75), (2.9, 0.65, 0.8, 0.55), (-3.4, 1.35, -1.6, 0.8))], 0)
    yield p * 0.7, PLATE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F0DCA8", "#8A7A8A", "#F0704A", "#78B848", "#A85AD0", "#E8488A", "#F8A8C8", "#F08028", "#38A8A0")])[m].copy()
    s = m == SAND
    v = np.abs(rough(x * 1.5 + 0.6 * np.sin(z), z * 1.5, 3.0, 3) - 0.5)
    base = np.where(s[:, None], base * (0.86 + 0.2 * chance(np.floor(x * 30), np.floor(z * 22)))[:, None] * np.where(v < 0.03, 1.22, 1.0)[:, None], base)
    r = m == ROCK
    alga = np.clip(rough(x * 2.4, y * 2.4, z * 2.4, 4) * 2.2 - 0.7, 0, 1)
    base = np.where(r[:, None], mix(rgb("#7A6A80"), rgb("#B07A9A"), alga) * (0.8 + 0.4 * rough(x * 8, y * 8, z * 8, 2))[:, None], base)
    g = m == STAG
    base = np.where(g[:, None], np.where((x < -3)[:, None], rgb("#5A8AF0"), np.where((x > 0)[:, None], rgb("#F8B040"), rgb("#F0605A"))), base)
    tip = g & (rough(x * 9, y * 9, z * 9, 2) > 0.60)
    base = np.where(tip[:, None], base * 0.5 + 0.5, base)
    b = m == BRAIN
    k = np.sin(rough(x * 2.2, y * 2.2, z * 2.2, 2) * 46)
    base = np.where(b[:, None], np.where((k > 0.2)[:, None], rgb("#4E9A5A"), np.where((x > 1.5)[:, None], rgb("#E8C858"), rgb("#A8D868"))), base)
    f = m == FAN
    if f.any():
        q = np.zeros(int(f.sum()))
        X, Y = x[f] - np.where(x[f] < -1, -3.1, 1.35), y[f] - np.where(x[f] < -1, 1.2, 0.1)
        a, R = np.arctan2(X, Y + 0.1), np.hypot(X, Y + 0.1)
        net = (np.abs(np.modf(np.abs(a * 9 + 40 + 0.4 * np.sin(R * 9)))[0] - 0.5) < 0.17) | (np.abs(np.modf(np.abs(R * 8 + 40 + 0.3 * np.sin(a * 13)))[0] - 0.5) < 0.12)
        base[f] = np.where(net[:, None], np.where((x[f] < -1)[:, None], rgb("#F8D050"), rgb("#F0589A")), np.where((x[f] < -1)[:, None], rgb("#B87A2A"), rgb("#8A2A68")))
    t = m == TUBE
    base = np.where(t[:, None], np.where((x < 0)[:, None], rgb("#F8C838"), rgb("#B070F0")) * (0.72 + 0.5 * rough(x * 14, y * 9, z * 14, 2))[:, None], base)
    a = m == ANEM
    base = np.where((a & (y > 0.44))[:, None], rgb("#FFE8F0"), np.where((a & (x > 1))[:, None], rgb("#98E0C0"), base))
    l = m == PLATE
    base = np.where(l[:, None], base * (0.8 + 0.35 * (np.modf(np.abs(np.arctan2(z, x) * 14 + 40))[0] < 0.5))[:, None], base)
    # what is far away takes the color of the water
    d = np.clip((-z - 0.5) / 11, 0, 0.72)
    base = mix(base, np.broadcast_to(rgb("#2A9AC8" if DAY else "#22408E"), base.shape), d)
    return dict(base=base, gloss=np.full(len(x), 0.05), thin=np.where(f | a, 0.4, 0.08))


WAT = ["#0E4A8A", "#1A78B8", "#38A8D8", "#6AD0E8"] if DAY else ["#08123E", "#0E2058", "#1A3478", "#2A4A98"]
kit.OWN.update(WAT)


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#2A8ABE", "#3A9CCC") if DAY else ("#162C6E", "#1C347A")
    a2, b2 = ("#1E78AC", "#2A88BA") if DAY else ("#122460", "#182C6C")
    t = 0.5 + 9 * (rough(x / 9 + 3, 2.0, 0.0, 5) - 0.30)
    t2 = -2.5 + 11 * (rough(x / 7 + 13, 5.0, 0.0, 5) - 0.34)
    return layer([(far(mix(rgb(a), rgb(b), rough(x, y, 0.0, 3))), ok & (y < t)), (far(mix(rgb(a2), rgb(b2), rough(x, y, 3.0, 3))), ok & (y < t2))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-8, -0.3, -10.5), (8, 4.2, 7.2))], SKY_, **LIGHT), back)
mask = cover > 0.5
# ---- the turtle: from the side and a little from above; the flippers beat in eight pictures
def turtle(k):
    a = math.sin(6.28319 * k / 8)
    b = math.sin(6.28319 * k / 8 - 0.9)
    def q(x, y, z):
        sh = np.maximum(ball(x, y, z, 1.0, 0.50, 0.78), -(y + 0.10 + 0.03 * x))
        yield sh * 0.8, 0
        yield np.maximum(ball(x, y + 0.02, z, 0.94, 0.27, 0.70), y + 0.02) * 0.8, 1
        yield melt(ball(x - 1.32, y - 0.10 - 0.05 * b, z, 0.27, 0.20, 0.19), stick(x, y, z, (0.80, -0.02, 0), (1.25, 0.07, 0), 0.17, 0.14), 0.06), 2
        for s in (-1, 1):
            Z = z * s
            # front flipper: long, bent back, up and down
            u = np.clip((Z - 0.45) / 1.35, 0, 1)
            cx = 0.52 - 0.75 * u ** 1.5
            cy = -0.08 + 0.80 * a * u + 0.10 * np.sin(u * 3)
            w = 0.27 * np.sqrt(np.clip(1.02 - u ** 2.2, 0, 1)) + 0.03
            yield np.maximum(np.maximum(np.abs(x - cx) - w, np.abs(y - cy) - 0.055), np.maximum(0.40 - Z, Z - 1.82)) * 0.55, 3
            v = np.clip((Z - 0.30) / 0.62, 0, 1)
            yield np.maximum(np.maximum(np.abs(x + 0.86 + 0.42 * v) - 0.17 * np.sqrt(np.clip(1.05 - v * v, 0, 1)), np.abs(y + 0.06 + 0.22 * b * v) - 0.045), np.maximum(0.22 - Z, Z - 0.95)) * 0.6, 3
            yield ball(x - 1.42, y - 0.15 - 0.05 * b, Z - 0.155, 0.045), 4
        yield stick(x, y, z, (-0.92, -0.05, 0), (-1.18, -0.08, 0), 0.07, 0.02), 2
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#6A7A34", "#E8D898", "#7A9A5A", "#7A9A5A", "#14141C")])[m].copy()
        s = m == 0
        # plates of the shell: five down the middle, four on each side, small ones around
        i = np.floor((x + 0.86) / 0.345)
        mid = np.abs(z) < 0.25 - 0.03 * np.cos((x + 0.86) / 0.345 * 6.28319)
        j = np.floor((x + 0.68) / 0.44)
        e1 = np.abs(np.modf(np.abs((x + 0.86) / 0.345 + 20 + 0.0))[0] - 0.5) > 0.455
        e2 = np.abs(np.modf(np.abs((x + 0.68) / 0.44 + 20 - 0.5 * np.clip(np.abs(z) - 0.25, 0, 1)))[0] - 0.5) > 0.46
        r = np.hypot(x / 1.0, z / 0.78)
        line_ = np.where(mid, e1, e2) | (np.abs(np.abs(z) - 0.25 + 0.03 * np.cos((x + 0.86) / 0.345 * 6.28319)) < 0.022) | (np.abs(r - 0.88) < 0.022)
        ray = 0.5 + 0.5 * np.sin(np.arctan2(z - np.where(mid, 0, np.sign(z) * 0.45), x - np.where(mid, (i + 0.5) * 0.345 - 0.86, (j + 0.5) * 0.44 - 0.68)) * 9)
        c = mix(rgb("#8A5A2A"), rgb("#C89A48"), ray * 0.7 + 0.3 * rough(x * 9, y * 9, z * 9, 2))
        c = np.where(line_[:, None], rgb("#F0D890"), c)
        base = np.where(s[:, None], c, base)
        k_ = (m == 2) | (m == 3)
        sp_ = rough(x * 12, y * 12, z * 12, 1)
        base = np.where(k_[:, None], np.where((sp_ > 0.42)[:, None], rgb("#4E6E3E"), rgb("#D8DCA0")), base)
        return dict(base=base, gloss=np.where(s, 0.25, 0.08))
    return Scene(q, f, [((-1.45, -0.95, -1.95), (1.7, 1.0, 1.95))], SKY_, sun=(-0.2, 0.9, 0.4), warm="#F0FFF4", bright=1.05, cool="#6AB8E0", dim=0.75)
ts = Shot(shot.at, (0, 5.0, 14), 0.1, 38, 46, 40, wide=126)
TU = [ts.take(turtle(k), None, 3)[:2] for k in range(8)]
TU = [(a, b > 0.45) for a, b in TU]
# small fish: painted, three kinds
F1 = ["....yyyy....y", "..yyyyyyyy.yy", ".yywyyyyyyyyy", "yykwyyoyyoyyy", ".yywyyoyyoyyy", "..yyyyyyyy.yy", "....yyyy....y"]
F2 = ["...bbbbb...bb", ".bbbbbbbbbbb.", "bkbbcccccbbb.", ".bbbbbbbbbbb.", "...bbbbb...bb"]
F3 = ["....w......", "..oowwoo.oo", "okowwoowwoo", "oooowwoowoo", "..oowwoo.oo", "....w......"]
INK = {"y": "#F8D83A", "w": "#FFFFFF", "k": "#1A1A2A", "o": "#F07A28", "b": "#3A62E0", "c": "#8AE0F8"}
if not DAY:
    INK = {k: "#%02X%02X%02X" % tuple(int(int(v[i:i + 2], 16) * f) for i, f in zip((1, 3, 5), (0.52, 0.58, 0.86))) for k, v in INK.items()}
kit.OWN.update(INK.values())
sheet = Sheet([(pic, mask)], 89)
toys = moonlit(Sheet(TU, 56))
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = []
# light falls in from above in slanting beams
ray = "#BFF0FF" if DAY else "#5A78D0"
kit.OWN.add(ray)
for i in range(5):
    w, h = 26 + 8 * (i % 3), 150
    rows = ["".join("x" if BAYER[j % 4, k % 4] + 0.5 < 0.75 * min(1, j / 40) * (1 - j / h) * (1 - abs(2 * (k - 0.5 * w) / w)) else "." for k in range(w)) for j in range(h)]
    layers.append(dict(pixels(rows, {"x": ray}, 2.4, 0.05, shot.at, (-190 + 88 * i, -240), alpha=0.35, moves=[move("alpha", (8, 12, 6)[i % 3], 0.15, 0.42, 0.15, phase=i * 0.3 % 1), move("turn", 12, 14, 17, 14, phase=i * 0.2)]), _glow="fire"))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
rows8 = [toys.rows(*q) for q in TU]
for q, r in enumerate(rows8):
    s = [(0, 1), (0.125, 0), (1, 0)] if q == 0 else [(0, 0), (0.875, 1), (1, 1)] if q == 7 else [(0, 0), (q / 8, 1), ((q + 1) / 8, 0), (1, 0)]
    layers.append(lone(r, toys.ink, C * 1.05, 0.6, shot.at, (0, -205), ts.hold, moves=[move("x", 24, -530, 530, phase=0.46, ease="line"), move("y", 12, 6, -12, 6, phase=0.2), move("turn", 12, -5, 4, -5, phase=0.45), move("alpha", 3, *s, ease="step")]))
for i in range(13):
    g = i % 3
    rows = (F1, F2, F3)[g]
    way_ = -1 if g == 1 else 1
    if way_ > 0:
        rows = [r[::-1] for r in rows]
    y0 = (-150, -96, -52)[g] + 26 * ((i * 0.618) % 1) - (0 if i < 9 else 40)
    ph = ((0.10, 0.55, 0.30)[g] + 0.035 * (i // 3) + 0.012 * (i % 2)) % 1
    layers.append(pixels(rows, {k: v for k, v in INK.items() if any(k in r for r in rows)}, C * (1.0 + 0.1 * (i % 2)), 0.5, shot.at, (0, round(y0, 1)), moves=[move("x", 24, -440 * way_, 440 * way_, phase=ph, ease="line"), move("y", 4, 0, 5, 0, phase=i * 0.3 % 1), move("turn", 1, -4, 4, -4, phase=i * 0.3 % 1)]))
layers += rise(shot.at, (-60, 60), C, 6, 40, 360, ("#D8F8FF",) if DAY else ("#7A98E0",), every=12, seed=4, shape=(".xx.", "x..x", "x..x", ".xx."), size=(0.7, 1.1))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), WAT, [0, 0.35, 0.60, 0.80], L, still=1.5)
