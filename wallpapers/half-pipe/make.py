"""Writes live.json: A board swings from edge to edge in a concrete bowl; a very large sun goes down behind palm trees. Run it after changing anything here, then tools/build.py."""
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

SUNSET = DAY
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#FFC890"), (1, "#8A5AB0")])
LIGHT = dict(sun=(-0.30, 0.42, 0.75), warm="#A8B4F8" if not DAY else "#FFD0A0", bright=0.80 if not DAY else 1.10, cool="#5A5AB0" if not DAY else "#B078B8", dim=0.60)
shot = Shot((0.5, 0.80), (0, 3.4, 14), 0, 42, 236, 92)
PIPE, COPING, DECK, PALMT, PALM, RAIL, WALLM, LAMPP, LAMPL = range(9)
R_, FL = 2.15, 0.30                                              # the curve, half of the flat part


def bowl(x):
    """How high the ground is: flat in the middle, a quarter circle on both sides."""
    a = np.clip(np.abs(x) - FL, 0, R_ * 0.985)
    return R_ - np.sqrt(np.clip(R_ * R_ - a * a, 0, None))


TOP = float(bowl(np.array([9.0]))[0])
Z0, Z1 = -5.0, 2.4
PALMS = [(-3.9, -9.5, 5.6, 0.5), (-2.1, -11.0, 4.6, -0.4), (3.0, -10.0, 5.2, 0.6), (4.6, -9.0, 6.0, -0.5)]


def parts(x, y, z):
    ax = np.abs(x)
    lip = FL + R_ * 0.985
    air = np.where(ax <= FL, y, np.where(y < TOP, R_ - np.hypot(ax - FL, y - R_), np.maximum(0.02, np.hypot(ax - lip, y - TOP))))
    d = np.where(ax >= lip, y - TOP, air)
    yield np.maximum(d, np.abs(z - (Z0 + Z1) / 2) - (Z1 - Z0) / 2) * 0.8, PIPE
    yield y + 0.02, DECK
    yield np.maximum(np.hypot(ax - FL - R_ * 0.985, y - TOP - 0.01) - 0.065, np.abs(z - (Z0 + Z1) / 2) - (Z1 - Z0) / 2), COPING
    t = l = None
    for u, w, h, b in PALMS:
        s = np.clip(y / h, 0, 1)
        q = np.maximum(np.hypot(x - u - b * s * s, z - w) - 0.17 + 0.05 * s - 0.025 * np.modf(np.abs(y * 3.4))[0], y - h)
        t = q if t is None else np.minimum(t, q)
        for i in range(9):
            a = i * 0.698 + u
            X, Z = x - u - b, z - w
            A, B = X * math.cos(a) + Z * math.sin(a), -X * math.sin(a) + Z * math.cos(a)
            drop = h + 0.42 * np.clip(A, 0, 3) - 0.40 * np.clip(A, 0, 3) ** 2
            wide = 0.34 * np.sqrt(np.clip(1 - ((A - 0.95) / 1.0) ** 2, 0, 1)) * (0.62 + 0.38 * (np.modf(np.abs(A * 7 - np.abs(B) * 3 + 20))[0] < 0.7))
            f = np.maximum(np.maximum(np.abs(B) - wide, np.abs(y - drop + 0.55 * np.abs(B)) - 0.035), np.maximum(-A, A - 1.95)) * 0.6
            l = f if l is None else np.minimum(l, f)
    yield t * 0.8, PALMT
    yield l, PALM
    yield np.maximum(np.maximum(np.abs(z + 7.0) - 0.10, y - 1.25 - 0.1 * (np.abs(np.modf(np.abs(x / 2.2 + 40))[0] - 0.5) > 0.46)), -9), WALLM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8D0DC", "#F0F0F8", "#A890A8", "#9A6A58", "#4A9A5A", "#5A6078", "#F0A080", "#4A4A5A", "#FFFFFF")])[m].copy()
    emit = np.zeros_like(base)
    q = m == PIPE
    if q.any():
        X, Y, Z = x[q], y[q], z[q]
        c = rgb("#D4CCDC") * (0.90 + 0.14 * rough(X * 1.5, Y * 1.5, Z * 1.5, 4))[:, None]
        a = np.where(np.abs(X) < FL, 0, np.arctan2(np.clip(np.abs(X) - FL, 0, 9), np.clip(R_ - Y, 1e-3, 9))) * np.sign(X)
        sm = (np.abs(np.modf(np.abs((Z - 2.4) / 2.45 + 40.5))[0] - 0.5) * 2.45 < 0.022) & (np.abs(X) < FL + R_)
        sm |= np.min([np.abs(np.abs(a) - v) for v in (0.42, 0.95)], 0) * R_ < 0.018
        # scuffs of wheels
        sc = rough(X * 0.8 + 9, Z * 9, Y, 3) > 0.66
        c = np.where(sc[:, None], c * 0.88, c)
        # painted: waves of color on the walls
        w = np.abs(X) - FL - 0.25 * np.sin(Z * 1.2 + np.sign(X)) 
        for lo, hi, col in ((0.95, 1.15, "#F8C040"), (1.15, 1.35, "#F08050"), (1.35, 1.55, "#E05A8A"), (1.55, 1.70, "#6A5AC8")):
            c = np.where(((w > lo) & (w < hi) & (Z > Z0 + 0.1))[:, None], rgb(col) * (0.92 + 0.12 * rough(X * 4, Z * 4, 0.0, 2))[:, None], c)
        c = np.where(sm[:, None], c * 0.62, c)
        front = (Z > Z1 - 0.02) & (n[q][:, 2] > 0.6)
        c = np.where(front[:, None], rgb("#8A7A9A"), c)
        base[q] = c
    k = m == PALMT
    base = np.where(k[:, None], base * (0.65 + 0.5 * np.modf(np.abs(y * 3.4))[0])[:, None], base)
    w = m == WALLM
    if w.any():
        X, Y = x[w], y[w]
        c = rgb("#E8B498") * (0.9 + 0.14 * rough(X * 3, Y * 3))[:, None]
        for i, col in enumerate(("#F0605A", "#3AA0B8", "#F8C840", "#8A5AC8")):
            for j in range(5):
                u, v = -8.6 + 4 * j + i * 1.03, 0.62 + 0.10 * math.sin(i * 2.0 + j)
                r = np.hypot(X - u, Y - v)
                a = np.arctan2(Y - v, X - u)
                sh = r < 0.36 * (1 + (0.28 * np.cos(5 * a) if i % 2 else 0))
                c = np.where(sh[:, None], np.where((np.modf(r * 5)[0] < 0.5)[:, None], rgb(col), rgb("#FFF0E0")), c)
        base[w] = c
    g = m == DECK
    base = np.where(g[:, None], base * (0.86 + 0.2 * rough(x * 3, z * 3, 0.0, 3))[:, None], base)
    return dict(base=base, emit=emit, gloss=np.where(m == COPING, 0.6, 0.06))


def back(o, d):
    x, y, ok = far_away(d)
    r = np.hypot(x - 0.0, y - 7.5)
    a = ("#FFF0A0", "#FF9A5A") if DAY else ("#FFF8E4", "#D8D0F0")
    c = mix(rgb(a[1]), rgb(a[0]), np.clip((y - 0.0) / 15, 0, 1))
    if not DAY:
        c = np.where((rough(x / 3.4 + 4, y / 3.4, 0.0, 3) > 0.55)[:, None], c * 0.86, c)
    gap = np.zeros(len(x), bool)
    if DAY:
        for v, w in ((7.6, 0.28), (5.4, 0.45), (3.2, 0.62), (1.0, 0.8)):
            gap |= np.abs(y - v) < w / 2
    b = ("#C8709A", "#E08A98") if DAY else ("#2A2E68", "#3A3E7E")
    t = 1.0 + 6 * (rough(x / 11 + 3, 2.0, 0.0, 4) - 0.36) * 2
    return layer([(far(c if DAY else c * 2.6), ok & (r < (8.6 if DAY else 5.6)) & ~gap), (far(mix(rgb(b[0]), rgb(b[1]), rough(x * 0.7, y * 0.7, 0.0, 3))), ok & (y < t))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-9, -0.1, -13.2), (9, 7.4, 5.6))], SKY_, **LIGHT), back)
mask = cover > 0.5
def board():
    def q(x, y, z):
        lift = 0.55 * np.clip(np.abs(x) - 0.36, 0, 1) ** 1.3
        d = np.maximum(np.abs(y - 0.165 - lift) - 0.024, (np.hypot(np.maximum(np.abs(x) - 0.42, 0), z) - 0.155))
        yield d * 0.8, 0
        yield np.maximum(np.hypot(np.abs(x) - 0.30, y - 0.06) - 0.060, np.abs(np.abs(z) - 0.115) - 0.035), 1
        yield np.maximum(np.hypot(np.abs(x) - 0.30, y - 0.075) - 0.028, np.abs(z) - 0.10), 2
        yield box(np.abs(x) - 0.30, y - 0.115, z, 0.07, 0.03, 0.05), 2
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#E8505A", "#FFF4DC", "#A8B0C0")])[m].copy()
        base = np.where(((m == 0) & (n[:, 1] > 0.5))[:, None], rgb("#2E2A3E") * (0.9 + 0.3 * chance(np.floor(x * 60), np.floor(z * 60)))[:, None], base)
        base = np.where(((m == 0) & (n[:, 1] <= 0.5) & (np.abs(y - 0.16) < 0.006))[:, None], rgb("#F8C840"), base)
        hub = (m == 1) & (np.hypot(np.abs(x) - 0.30, y - 0.06) < 0.024)
        return dict(base=np.where(hub[:, None], rgb("#3A7AC8"), base), gloss=np.where(m == 0, 0.15, 0.3))
    return Scene(q, f, [((-0.62, -0.01, -0.17), (0.62, 0.32, 0.17))], SKY_, **{**LIGHT, "bright": 1.15, "sun": (-0.2, 0.7, 0.6)})
bs = Shot(shot.at, (0, 0.55, 14), 0.0, 62, 26, 10, wide=84)
B, bc, _ = bs.take(board(), None, 4)
sheet = Sheet([(pic, mask), (B, bc > 0.5)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# back and forth like a pendulum; at the edges it flies a little above the rim
ZB = 0.8
def way(t):
    s = math.cos(6.28319 * t)
    k = abs(s)
    a = min(math.pi / 2, 0.0 + 1.9 * math.asin(min(1, k)) / (math.pi / 2) * 0.9)
    sg = 1 if s > 0 else -1
    arc = 1.9 * 0.9 * math.asin(min(1, k)) / (math.pi / 2) * R_
    far_ = R_ * math.pi / 2 * 0.98
    if arc < FL:
        return sg * arc, 0.0, 0.0
    b = (arc - FL) / R_
    if b < 1.5:
        return sg * (FL + R_ * math.sin(b)), R_ - R_ * math.cos(b), sg * math.degrees(b)
    up = arc - FL - 1.5 * R_
    return sg * (FL + R_ * math.sin(1.5) - 0.1 * up), R_ - R_ * math.cos(1.5) + up, sg * math.degrees(1.5)
n_ = 96
E = 4
P = [way(i / n_) for i in range(n_ + 1)]
Q = [shot.spot(a, b, ZB) for a, b, _ in P]
ts = [i / n_ for i in range(n_ + 1)]
mv = [move("x", E, *[(round(t, 5), round(q[0], 2)) for t, q in zip(ts, Q)], ease="line"), move("y", E, *[(round(t, 5), round(q[1], 2)) for t, q in zip(ts, Q)], ease="line"), move("turn", E, *[(round(t, 5), round(-p[2], 2)) for t, p in zip(ts, P)], ease="line")]
rows = sheet.rows(B, bc > 0.5)
layers.append(lone(rows, sheet.ink, C, 0.5, shot.at, (0, 0), (0.5, 26 / 36), moves=mv))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
SK = ["#3A2A6E", "#8A4A98", "#E87A80", "#FFC890"] if DAY else ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"]
kit.OWN.update(SK)
write(__file__, fit([*layers, shot.under(low)]), SK, [0, 0.30, 0.50, 0.66], L, still=0.6)
