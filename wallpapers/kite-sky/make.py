"""Writes live.json: Makar Sankranti: paper kites over the roofs of an old pink city, a spool of thread and sesame sweets on the parapet. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.79), (0, 2.5, 13), 0, 44, 140, 115)
HOUSE, ROOF, DOME, WALLS, SPOOL, THREAD, DISH, SWEET, GOLD = range(9)
HOMES = [(-1.5, -3.2, 1.15, 2.0, 1.1, 0), (0.95, -3.8, 1.10, 1.45, 1.2, 1), (3.4, -3.2, 1.10, 2.2, 1.1, 2), (-3.9, -3.6, 1.1, 1.5, 1.2, 3), (-0.4, -7.2, 1.3, 2.3, 1.2, 2), (2.5, -7.6, 1.25, 1.75, 1.2, 3), (-3.2, -7.4, 1.35, 2.65, 1.2, 1), (5.2, -7.2, 1.3, 2.5, 1.2, 0), (-6.2, -7.0, 1.4, 1.9, 1.2, 0), (0.9, -11.5, 1.4, 2.75, 1.2, 0), (-2.0, -11.8, 1.4, 2.1, 1.2, 3), (3.9, -11.6, 1.4, 2.3, 1.2, 1), (-5.0, -11.8, 1.4, 2.5, 1.2, 2), (6.0, -3.6, 1.2, 1.6, 1.2, 1), (-6.4, -3.4, 1.2, 2.1, 1.1, 2), (8.4, -5, 1.2, 2.0, 1.2, 3), (-8.8, -5, 1.2, 1.7, 1.2, 1), (7.4, -11, 1.5, 2.0, 1.2, 2), (-8, -11, 1.5, 2.6, 1.2, 0)]


def parts(x, y, z):
    h_, d_ = None, None
    for i, (a, b, w, h, c, k) in enumerate(HOMES):
        X, Z = np.abs(x - a), z - b
        e = np.maximum(box(X, y - h * 0.5 + 1.5, Z, w, h * 0.5 + 1.5, c, 0.02), -box(X, y - h - 0.02, Z, w - 0.09, 0.17, c - 0.09))
        e = np.minimum(e, box(X, y - h + 0.30, Z, w + 0.06, 0.035, c + 0.06, 0.01))
        # a bay window with a curved roof
        by = h - 1.05
        e = np.minimum(e, box(x - a, y - by, Z - c - 0.12, 0.34, 0.36, 0.16, 0.02))
        e = np.minimum(e, box(x - a, y - by + 0.42, Z - c - 0.12, 0.28, 0.06, 0.12, 0.04))
        h_ = e if h_ is None else np.minimum(h_, e)
        q = np.maximum(np.hypot((x - a) / 0.42, (y - by - 0.34) / 0.22) - 1, by + 0.34 - y) * 0.2
        d = np.maximum(q, np.abs(Z - c - 0.12) - 0.22)
        if k in (0, 2):                                           # a small domed pavilion on the roof
            px, pz = a - 0.45 * (1 if i % 2 else -1), b - 0.2
            U, W = x - px, z - pz
            h_ = np.minimum(h_, np.minimum(np.maximum(np.maximum(np.abs(np.abs(U) - 0.24) - 0.035, np.abs(np.abs(W) - 0.24) - 0.035), np.abs(y - h - 0.20) - 0.28), box(U, y - h - 0.50, W, 0.38, 0.03, 0.38, 0.01)))
            d = np.minimum(d, turned(np.hypot(U, W), y - h - 0.52, [(0, 0.30), (0.10, 0.31), (0.22, 0.24), (0.31, 0.10), (0.36, 0.03), (0.46, 0.012)]))
        d_ = d if d_ is None else np.minimum(d_, d)
    yield h_ * 0.9, HOUSE
    yield d_, DOME
    # our own parapet in front, with a pierced screen
    X, Y = np.abs(np.modf(np.abs(x + 20.4) / 0.80)[0] - 0.5) * 0.80, y - 0.30
    star = np.abs(X) + np.abs(Y) - 0.235
    cross = np.maximum(np.abs(X), np.abs(Y)) - 0.170
    hole = np.maximum(np.minimum(star, cross), -(np.minimum(np.abs(np.abs(X) - np.abs(Y)) * 0.7, np.minimum(np.abs(X), np.abs(Y))) - 0.022))
    w = np.maximum(box(x, y - 0.30, z - 4.6, 20, 0.36, 0.13, 0.01), -hole)
    w = np.minimum(w, np.minimum(box(x, y - 0.70, z - 4.6, 20, 0.055, 0.26, 0.02), box(x, y + 0.6, z - 4.75, 20, 0.58, 0.30, 0.02)))
    yield w * 0.9, WALLS
    # the spool with its two handles, full of pink thread
    X, Z = spin(x + 0.95, z - 4.6, 16)
    q = np.hypot(y - 0.96, Z)
    yield np.minimum(np.maximum(q - 0.205, np.abs(np.abs(X) - 0.30) - 0.022), np.maximum(q - 0.030 - 0.012 * (np.abs(X) > 0.42), np.abs(X) - 0.62)), SPOOL
    yield np.maximum(q - 0.155 + 0.02 * np.abs(X) - 0.004 * np.sin(X * 160), np.abs(X) - 0.285), THREAD
    q = np.hypot(x - 0.80, z - 4.6)
    yield turned(q, y - 0.755, [(0, 0.24), (0.015, 0.30), (0.03, 0.40), (0.055, 0.42), (0.06, 0.41)]), DISH
    d = None
    for i, (a, b, c) in enumerate(((-0.20, 0, 0.05), (0, 0, 0.12), (0.20, 0, 0.05), (-0.10, 0, -0.12), (0.12, 0, -0.12), (-0.10, 0.155, 0.02), (0.10, 0.155, 0.02), (0.0, 0.30, 0.0))):
        e = ball(x - 0.80 - a, y - 0.885 - b, z - 4.6 - c, 0.108)
        d = e if d is None else np.minimum(d, e)
    yield d, SWEET


TINT = ["#E89A84", "#F0B08C", "#D8788A", "#F4C8A0"]


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#E89A84", "#D8A088", "#FBE8D0", "#F2C8A4", "#B86A3A", "#F02A7A", "#E0B050", "#E8C888", "#F0B848")])[m].copy()
    h_ = m == HOUSE
    dark = np.zeros(len(x), bool)
    for a, b, w, h, c, k in HOMES:
        on = h_ & (np.abs(x - a) < w + 0.08) & (np.abs(z - b) < c + 0.32)
        base = np.where(on[:, None], rgb(TINT[k]), base)
        front = on & (n[:, 2] > 0.7)
        u, v = np.abs(np.abs(x - a) - 0.74), y - h + 1.10
        arch = np.where(v > 0.12, np.hypot(u, v - 0.12) - 0.13, np.maximum(u - 0.13, -0.22 - v))
        bay = np.where(y - h + 1.05 > 0.10, np.hypot(np.abs(np.abs(x - a) - 0.15), y - h + 0.95) - 0.10, np.maximum(np.abs(np.abs(x - a) - 0.15) - 0.10, h - 1.30 - y))
        lines = (np.abs(arch - 0.045) < 0.016) | (np.abs(bay - 0.030) < 0.012) & (z > b + c + 0.2) | (np.abs(y - h + 0.20) < 0.015) | (np.abs(y - h + 0.42) < 0.05) & (np.abs(np.modf(np.abs(x + 30) / 0.16)[0] - 0.5) < 0.22)
        base = np.where((front & lines)[:, None], rgb("#FFF0DC"), base)
        dark |= front & ((arch < 0) | (bay < 0) & (z > b + c + 0.2))
    base = np.where(dark[:, None], rgb("#6A3A4A"), base)
    base = np.where((h_ | (m == WALLS))[:, None], base * (0.84 + 0.28 * rough(x * 2.4, y * 2.4, z * 2.4))[:, None], base)
    s = m == SPOOL
    base = np.where((s & (np.abs(np.hypot(y - 0.96, z - 4.6) - 0.16) < 0.018))[:, None], rgb("#F4D070"), base)
    t = m == THREAD
    base = np.where(t[:, None], base * (0.75 + 0.4 * (np.modf(np.abs(x * 34 + 90))[0] < 0.6))[:, None], base)
    q = m == SWEET
    seed = chance(np.floor(x * 34), np.floor(y * 34), np.floor(z * 34))
    base = np.where(q[:, None], np.where((seed < 0.30)[:, None], rgb("#FFF4D8"), np.where((seed > 0.85)[:, None], rgb("#A87838"), base)), base)
    return dict(base=base, metal=(m == DISH) * 0.9, gloss=q * 0.3 + t * 0.4)


sky = fade([(0, "#FFE8B8"), (0.15, "#FCD8B8"), (0.4, "#94CCEC"), (1, "#3E94D8")])
scene = Scene(parts, surface, [((-11, -3, -13.2), (11, 3.8, -1.6)), ((-20, -1.2, 4.2), (20, 0.78, 5.1)), ((-1.8, 0.7, 4.0), (1.4, 1.45, 5.1))], sky, sun=(-0.55, 0.55, 0.52), warm="#FFE0B0", bright=1.3, cool="#94A8E8", dim=0.66)


def back(o, d):
    x, y, ok = far_away(d)
    i = np.floor(x / 1.9)
    f = (np.modf(np.abs(x / 1.9 + 60))[0] - 0.5) * 1.9
    top = -1.2 + 1.9 * chance(i, 2.0)
    dome = (chance(i, 7.0) < 0.35) & (np.hypot(f, (y - top) * 0.9) < 0.62)
    fort = ok & (y < 2.2 + 1.8 * np.exp(-((x + 6) / 9) ** 2) + 0.35 * (np.modf(np.abs(x + 90) / 0.9)[0] < 0.5) - 1.0)
    return layer([(rgb("#D8B0B0"), fort), (rgb("#E0A08C"), ok & dome), (rgb("#E4A890") * (0.85 + 0.2 * chance(i, 3.0))[:, None], ok & (y < top)), (rgb("#8A5460"), ok & (np.abs(np.abs(f) - 0.4) < 0.13) & (np.abs(y - top + 0.7) < 0.24))])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)

# ---- the kites: paper diamonds with two sticks and a small fin, each on its thread
def kite(n_, a, b, c):
    """a on the left, b on the right, c for the spot and the fin."""
    h = n_ + 6
    X, Y = np.meshgrid(np.arange(n_) - (n_ - 1) / 2, np.arange(h) - (n_ - 1) / 2)
    R = n_ / 2
    k = np.abs(X) + np.abs(Y)
    out = np.full((h, n_), ".")
    out[k <= R] = "a"
    out[(k <= R) & (X > 0)] = "b"
    out[(k <= R) & (np.hypot(X, Y + R * 0.10) < R * 0.27)] = "c"
    out[(k <= R) & (k > R - 1.4) & (Y < 0)] = "l"
    out[(k <= R) & (k > R - 1.4) & (Y >= 0)] = "d"
    out[(k <= R) & (np.abs(X) < 0.6)] = "s"
    out[(k <= R) & (np.abs(Y + R * 0.42 - (X / R) ** 2 * R * 0.42) < 0.6)] = "s"
    out[(Y > R - 1) & (Y < R + 5) & (np.abs(X) < (Y - R + 3) * 0.7)] = "c"
    return ["".join(r) for r in out]


flock = []
for i, (px, py, size, a, b, c, far) in enumerate(((-72, -330, 27, "#E83A5A", "#F0604A", "#FFD84A", 0), (28, -352, 23, "#2A9AD8", "#4AB8E8", "#FFFFFF", 0), (84, -262, 31, "#FFB02A", "#FFC84A", "#D8306A", 0), (-18, -232, 21, "#3AB07A", "#5AC890", "#FFE070", 1), (-104, -218, 17, "#9A5AD0", "#B47AE4", "#FFD84A", 1), (58, -188, 15, "#F05A8A", "#F47AA0", "#FFFFFF", 1), (-52, -168, 13, "#F08A2A", "#F4A04A", "#2A6AC8", 1), (112, -340, 15, "#4A6AD8", "#6A8AE8", "#FFFFFF", 1), (150, -210, 25, "#E83A5A", "#F0604A", "#FFFFFF", 0), (-160, -280, 25, "#2AA8A0", "#4AC0B8", "#FFD84A", 0))):
    ink = lambda c_, k: "#" + "".join("%02X" % int(min(255, int(c_[j:j + 2], 16) * k)) for j in (1, 3, 5))
    way = [move("x", 12, 0, 13, -4, -12, 0, phase=i * 0.23 % 1), move("y", 8, 0, -8, 3, 7, 0, phase=i * 0.37 % 1)]
    foot = (px * 0.25 + (-30, 40, 10, -60)[i % 4], -70)
    n_ = 20
    pts = [(foot[0] + (px - foot[0]) * t + 10 * math.sin(t * math.pi) * (1 if i % 2 else -1), foot[1] + (py - foot[1]) * t + 26 * math.sin(t * math.pi)) for t in [j / n_ for j in range(n_ + 1)]]
    line = "".join(rect(round(u, 1), round(v, 1), 1.0, round(abs(pts[j + 1][1] - v) + 0.6, 1)) for j, (u, v) in enumerate([(p[0], min(p[1], q[1])) for p, q in zip(pts, pts[1:])]) if j + 1 < len(pts))
    flock.append(pixels(kite(size, a, b, c), {"a": a, "b": b, "c": c, "l": ink(a, 1.25), "d": ink(a, 0.72), "s": "#8A5A3A"}, shot.cell, 0.2 + 0.12 * (1 - far), shot.at, (px, py), moves=way))
    tail = [(0, 0)]
    if not far:
        flock.append(path("".join(rect(round((foot[0] - px) * t * 0.55 - 0.5 + 6 * math.sin(t * 3), 1), round(size * 0.9 + 95 * t, 1), 1.0, 5.4) for t in [j / 18 for j in range(18)]), "#FFFFFF", 0.2 + 0.12, shot.at, (px, py), alpha=0.45, moves=way))
xx, yy = np.meshgrid(np.arange(216), np.arange(40))
f = xx / 216 * 2 * np.pi
v = rough(np.cos(f) * 1.3 + 3, np.sin(f) * 1.3 + yy / 12.0, 6.0, 5) - 0.30 * (np.abs(yy - 22) / 20.0) ** 2 + np.tile(BAYER, (11, 55))[:40, :216] * 0.05
cloud = [pixels(["".join("#" if q > 0.58 else "x" if q > 0.52 else "." for q in r) for r in v], {"x": "#E4EEF4", "#": "#FFFFFF"}, 5 / 3, 0.12, shot.at, (0.21, -190.2), tile=True, alpha=0.7, moves=[move("x", 24, 0, 360, ease="line")])]
write(__file__, [*halo(shot.at, [(-120, -110, 170)], "#FFF4D0", 0.5, every=12, depth=0.1), *cloud, *flock, *layers, shot.under("#E8B898")], ["#3688D0", "#7CC0E8", "#F4DCC0", "#FFE8B8"], [0, 0.40, 0.64, 0.76], L, still=3)
