"""Writes live.json: Rath Yatra: the three wooden chariots of the festival, with 16, 14 and 12 wheels and their own colors of cloth, before the temple. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.765), (0, 2.4, 26), 0, 20.6, 204, 128)
ROAD, WHEEL, WOOD, CLOTH, GOLD, HORSE, FLAG, ROPE, TREE = range(9)
# place, size, turn, how many axles, the color beside red
CARS = [(0.15, 2.2, 1.0, -26, 4, "#F8C41E"), (-4.9, -7.5, 0.98, -20, 3.5, "#1E8A5A"), (5.0, -8.0, 0.96, -30, 3, "#241C28")]


def local(x, z, c):
    a, b, s, turn, _, _ = c
    X, Z = spin(x - a, z - b, turn)
    return X / s, Z / s


def side(X, Z, y, wide):
    """A square tower whose sides bend in: its half width at y."""
    return np.maximum(np.abs(X), np.abs(Z)) - wide


def tower(y):
    k = np.clip((y - 4.0) / 3.7, 0, 1)
    return 1.62 * (1 - k) ** 0.72 * (1 - 0.10 * np.sin(k * 3.14)) + 0.24


def parts(x, y, z):
    yield y - 0.03 * rough(x * 1.4, z * 1.4), ROAD
    wh, wo, cl, go, ho, fl = None, None, None, None, None, None
    low = lambda a, b: b if a is None else np.minimum(a, b)
    for c in CARS:
        s, axles = c[2], c[4]
        X, Z = local(x, z, c)
        Y = y / s
        A = np.abs(X)
        # wheels in rows; the wheel stands along the way the chariot goes
        n_ = int(math.ceil(axles))
        gap = 3.6 / (n_ - 0.5)
        k = np.clip(np.round(Z / gap + (n_ - 1) / 2), 0, n_ - 1)
        W = Z - (k - (n_ - 1) / 2) * gap
        r = np.hypot(W, Y - 0.62)
        t = np.arctan2(Y - 0.62, W)
        spoke = np.minimum(np.abs(r - 0.54) - 0.085, np.maximum(np.abs(np.modf(np.abs(t / 6.28319 * 16 + 32))[0] - 0.5) * 6.28319 / 16 * r - 0.026, r - 0.56))
        spoke = np.minimum(spoke, r - 0.15)
        rows = np.minimum(np.abs(A - 1.72), np.abs(A - 1.12))
        wh = low(wh, np.maximum(spoke, rows - 0.065) * s * 0.9)
        # frame, floor, railing, pillars
        f = np.minimum(box(X, Y - 1.24, Z, 1.95, 0.10, 2.05, 0.02), box(X, Y - 1.62, Z, 1.72, 0.30, 1.78, 0.02))
        f = np.minimum(f, box(X, Y - 0.62, Z, 1.9, 0.05, 1.9))
        pil = np.maximum(np.maximum(np.abs(np.abs(A - 0.0) - 1.42) - 0.075, np.abs(np.abs(np.abs(Z) - 0.72) - 0.70) - 0.075), np.abs(Y - 2.7) - 0.85)
        pil = np.minimum(pil, np.maximum(np.maximum(np.abs(np.abs(Z) - 1.42) - 0.075, np.abs(np.abs(A - 0.72) - 0.70) - 0.075), np.abs(Y - 2.7) - 0.85))
        f = np.minimum(f, pil)
        wo = low(wo, f * s)
        q = np.maximum(A, np.abs(Z))
        # the cloth: a skirt over the pillars, then the tall tower
        eave = np.maximum(q - 1.80 + 0.55 * np.clip(Y - 3.5, 0, 0.6), np.abs(Y - 3.72) - 0.30)
        eave = np.minimum(eave, np.maximum(np.abs(q - 1.80) - 0.03, np.abs(Y - 3.38 + 0.07 * np.abs(np.sin((X + Z) * 7))) - 0.14))
        tw = np.maximum(q - tower(Y), np.abs(Y - 5.75) - 1.90) * 0.75
        inner = box(X, Y - 2.6, Z, 0.85, 0.75, 0.85)
        cl = low(cl, np.minimum(np.minimum(eave, tw), inner) * s)
        # gold: bands, the pot on top
        R = np.hypot(X, Z)
        g = turned(R, Y - 7.62, [(0, 0.34), (0.08, 0.46), (0.18, 0.46), (0.26, 0.22), (0.34, 0.20), (0.46, 0.30), (0.56, 0.20), (0.62, 0.09), (0.74, 0.05), (0.90, 0.015)])
        g = np.minimum(g, box(X, Y - 1.95, Z, 1.80, 0.045, 1.86, 0.01))
        g = np.minimum(g, box(X, Y - 4.05, Z, 1.52, 0.05, 1.52, 0.01))
        go = low(go, g * s)
        fl = low(fl, np.maximum(np.hypot(X, Z) - 0.018, np.abs(Y - 8.85) - 0.6) * s * 0.7)
        # four wooden horses in front
        for i in (-1.05, -0.35, 0.35, 1.05):
            U, V_ = X - i, Z - 2.55
            h = melt(ball(U, Y - 1.62, V_, 0.20, 0.24, 0.42), stick(U, Y, V_, (0, 1.72, 0.30), (0, 2.18, 0.52), 0.14, 0.10), 0.08)
            h = melt(h, stick(U, Y, V_, (0, 2.20, 0.50), (0, 2.06, 0.78), 0.11, 0.07), 0.04)
            h = np.minimum(h, stick(np.abs(U), Y, V_, (0.09, 1.50, 0.30), (0.09, 1.28, 0.62), 0.06, 0.045))
            h = np.minimum(h, stick(np.abs(U), Y, V_, (0.05, 2.28, 0.48), (0.06, 2.42, 0.46), 0.035, 0.01))
            ho = low(ho, h * s)
    yield wh, WHEEL
    yield wo, WOOD
    yield cl, CLOTH
    yield go, GOLD
    yield ho, HORSE
    yield fl, FLAG
    # long ropes that lie ready on the road
    d = None
    for a, b in ((-0.75, 1.0), (0.65, 2.2)):
        cx = a + 0.55 * np.sin((z - 5) * 0.55 + b) + (z - 5) * 0.05 * (1 if a > 0 else -1)
        e = np.maximum(np.hypot((x - cx) * 0.9, y - 0.10) - 0.095 - 0.012 * np.sin(z * 22 + x * 12), 4.6 - z)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.8, ROPE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8B888", "#C8323A", "#B8703A", "#D8202E", "#F4C040", "#F8F2EA", "#E02A34", "#E0C898", "#4E8A44")])[m].copy()
    r = m == ROAD
    base = np.where(r[:, None], base * (0.80 + 0.28 * rough(x * 2, z * 2) + 0.10 * chance(np.floor(x * 14), np.floor(z * 9)))[:, None], base)
    track = r & (np.abs(np.modf(np.abs(x + 30) / 1.9)[0] - 0.5) < 0.05)
    petal = r & (chance(np.floor(x * 9), np.floor(z * 5), 3.0) < 0.07 * np.exp(-(x / 5) ** 2))
    base = np.where(petal[:, None], np.where((chance(np.floor(x * 9), np.floor(z * 5), 6.0) < 0.6)[:, None], rgb("#FF9A20"), rgb("#FFF4E0")), base)
    for c in CARS:
        s = c[2]
        X, Z = local(x, z, c)
        Y = y / s
        near = np.maximum(np.abs(X), np.abs(Z)) < 3.6
        q = np.maximum(np.abs(X), np.abs(Z))
        U = np.where(np.abs(X) > np.abs(Z), Z, X)
        on = near & (m == CLOTH)
        second = rgb(c[5])
        wide = np.where(Y > 4.08, tower(Y), 1.7)
        stripe = np.floor((U / wide + 1) * 4.5) % 2 == 0
        col = np.where(stripe[:, None], rgb("#D8202E"), second)
        # sewn figures: a band of triangles, round flowers, a white hem
        tri = np.abs(np.modf(np.abs(U + 9) / 0.34)[0] - 0.5) * 2
        band = (Y > 4.12) & (np.abs(np.modf(np.abs(Y - 4.12) / 0.92)[0] - 0.12) < 0.075) | (Y < 4.0) & (Y > 3.42) & (np.abs(Y - 3.55) < 0.05)
        zig = (Y > 3.62) & (Y < 3.62 + 0.26 * tri) & (Y < 4.0)
        dot = (Y > 4.1) & (np.hypot((np.modf((U / wide + 1) * 4.5)[0] - 0.5) * wide / 4.5, (np.modf(np.abs(Y - 4.12) / 0.92)[0] - 0.60) * 0.92) < 0.10)
        col = np.where(band[:, None], rgb("#FFF0D0"), np.where(dot[:, None], rgb("#FFF0D0") if c[5] != "#F8C41E" else rgb("#FFFFFF"), col))
        col = np.where(zig[:, None], rgb("#FFF0D0"), col)
        hem = (Y < 3.42) & (q > 1.6)
        col = np.where(hem[:, None], np.where((np.modf(np.abs(U * 5 + 40))[0] < 0.5)[:, None], rgb("#FFC838"), rgb("#D8202E")), col)
        col = np.where((Y < 3.36) & (q < 1.0), 1, 0)[:, None] * rgb("#7A1E2A") + np.where((Y < 3.36) & (q < 1.0), 0, 1)[:, None] * col
        base = np.where(on[:, None], col, base)
        w = near & (m == WOOD)
        pan = np.abs(np.modf(np.abs(U + 9) / 0.46)[0] - 0.5)
        pv = np.abs(Y - 1.62)
        paint_ = (Y > 1.35) & (Y < 1.92) & (q > 1.6)
        lot = np.hypot((np.modf(np.abs(U + 9) / 0.46)[0] - 0.5) * 0.46, Y - 1.62)
        wcol = np.where((pan > 0.45)[:, None], rgb("#F8D060"), np.where((lot < 0.14)[:, None], np.where((lot < 0.06)[:, None], rgb("#F8D060"), rgb("#FFF0E0")), np.where((np.floor(np.abs(U + 9) / 0.46) % 2 == 0)[:, None], rgb("#2A7AA8"), rgb("#D8303A"))))
        base = np.where((w & paint_)[:, None], wcol, base)
        pill = w & (Y > 1.95)
        base = np.where(pill[:, None], np.where((np.modf(np.abs(Y * 3 + X + Z + 40))[0] < 0.5)[:, None], rgb("#F8C840"), rgb("#D8303A")), base)
        v = near & (m == WHEEL)
        n_ = int(math.ceil(c[4]))
        gap = 3.6 / (n_ - 0.5)
        k = np.clip(np.round(Z / gap + (n_ - 1) / 2), 0, n_ - 1)
        rr = np.hypot(Z - (k - (n_ - 1) / 2) * gap, Y - 0.62)
        base = np.where(v[:, None], np.where((rr > 0.56)[:, None], rgb("#3A2A28"), np.where((rr > 0.46)[:, None], rgb("#D83038"), np.where((rr < 0.15)[:, None], rgb("#F8C840"), rgb("#F4E0C0")))), base)
        h = near & (m == HORSE)
        coat = "#F8F2EA" if c[5] == "#F8C41E" else "#3A2E34" if c[5] == "#1E8A5A" else "#C83A2E"
        base = np.where(h[:, None], rgb(coat), base)
        base = np.where((h & (np.abs(Y - 1.66) < 0.05))[:, None], rgb("#F8C840"), base)
    base = np.where((m == ROPE)[:, None], base * (0.72 + 0.45 * (np.modf(np.abs(z * 3.4 + x * 3))[0] < 0.55))[:, None], base)
    return dict(base=base, metal=(m == GOLD) * 0.9, thin=(m == CLOTH) * 0.25 + (m == FLAG) * 0.4, gloss=(m == HORSE) * 0.3)


sky = fade([(0, "#FFF0D0"), (0.15, "#D8ECF0"), (0.45, "#80C4EA"), (1, "#3A90D4")])
boxes = [((-26, -0.02, -24), (26, 0.24, 23))]
for a, b, s, _, _, _ in CARS:
    boxes += [((a - 3.1 * s, 0, b - 3.1 * s), (a + 3.1 * s, 4.2 * s, b + 3.7 * s)), ((a - 2.4 * s, 4.0 * s, b - 2.4 * s), (a + 2.4 * s, 9.6 * s, b + 2.4 * s))]
scene = Scene(parts, surface, boxes, sky, sun=(-0.52, 0.60, 0.54), warm="#FFE8C0", bright=1.3, cool="#90ACE4", dim=0.66, steps=130)


def back(o, d):
    x, y, ok = far_away(d)
    # the temple: a tall curved tower with its wheel, and a stepped hall in front of it
    def deul(cx, top, wide):
        k = np.clip(y / top, 0, 1)
        return ok & (np.abs(x - cx) < wide * (1 - 0.55 * k ** 2.6)) & (y < top) | ok & (np.hypot((x - cx) / (wide * 0.52), (y - top - 0.25) / 0.42) < 1) | ok & (np.abs(x - cx) < 0.07) & (y < top + 1.5) & (y > top)
    rib = lambda cx, wide: (0.78 + 0.30 * np.abs(np.sin((x - cx) / wide * 9)) + 0.10 * (np.modf(np.abs(y) / 0.45)[0] < 0.4))[:, None]
    hall = ok & (np.abs(x - 3.4) < 1.9 - 0.42 * np.floor(np.clip(y - 1.6, 0, 9) / 0.38) * 0.5) & (y < 3.6)
    wall = ok & (y < 0.9 + 0.16 * (np.modf(np.abs(x + 80) / 0.5)[0] < 0.5))
    trees = ok & (y < 1.0 + 1.5 * rough(x * 0.3, 2.0) + 0.7 * rough(x * 1.4, 7.0))
    wheel = ok & (np.abs(np.hypot(x - 1.5, y - 8.35) - 0.30) < 0.08)
    return layer([(rgb("#8AAA7A") * (0.75 + 0.5 * rough(x, y))[:, None], trees), (rgb("#E8DCC8") * rib(1.5, 1.5), deul(1.5, 7.0, 1.5)), (rgb("#5A7AA8"), wheel), (rgb("#E4D4BC") * rib(3.4, 1.9), hall), (rgb("#E0D0B8"), wall)])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)

def blow(n_, colors, top, low, way=1, seed=2.0, fall_=0):
    """Small petals that the wind carries across; each comes back after the loop."""
    out = []
    for i in range(n_):
        a = float(chance(i, seed))
        t = (12, 24, 24)[i % 3]
        out.append(pixels(["xx.", ".xx"] if i % 2 else [".x", "xx"], {"x": colors[i % len(colors)]}, shot.cell, 0.7, shot.at, (0, round(top + (low - top) * a, 1)), moves=[move("x", t, -235 * way, 235 * way, phase=i / n_, ease="line"), move("y", t, 0, fall_, phase=i / n_, ease="line"), move("y", 6, 0, -9, 0, phase=a), move("turn", 6, 0, 360, ease="line")]))
    return out

petals = blow(20, ("#FF9A20", "#FFD040", "#FF6A7A", "#FFFFFF"), -250, 70, seed=6.0, fall_=60)


def flag(car, phase):
    """A long pennant in the wind: four pictures of one wave that runs from the pole to the tip."""
    a, b, s = car[:3]
    x, y = shot.spot(a, 9.40 * s, b)
    long_, high = int(round(shot.spot(a + 1.7 * s, 9.40 * s, b)[0] - x) / shot.cell), int(round(30 * s * s) / shot.cell)
    pics, amp = [], max(2.0, high * 0.28)
    for f in range(4):
        g = Grid(long_, high + int(amp) * 2 + 2)
        for u in range(long_):
            k = u / long_
            mid = high / 2 + amp + amp * k * math.sin(6.28319 * (k * 1.3 - f / 4))
            half = high / 2 * (1 - 0.86 * k)
            slope = math.cos(6.28319 * (k * 1.3 - f / 4))
            for v in range(int(round(mid - half)), int(round(mid + half)) + 1):
                g.dot(u, v, "g" if abs(v - mid) > half - 1 and u % 3 < 2 else "d" if slope < -0.35 else "r")
        pics.append(g.rows)
    return frames(pics, {"r": "#E02A34", "d": "#B01828", "g": "#F8C840"}, shot.cell, 1.2, 0.72, shot.at, (x, y), (0, (amp + 0.5) / (high + int(amp) * 2 + 2)), phase=phase)


def cloud(off_y, puffs, seed, alpha):
    """One cloud of uneven heaps to every repeat of the sky; it drifts by one repeat in a loop."""
    g = Grid(232, 30)
    for i, (cx, up, r) in enumerate(puffs):
        g.disc(cx, up, r * 1.5, r, "a")
    lo, hi = min(c - r for c, _, r in puffs), max(c + r for c, _, r in puffs)
    g.box(lo, 21, hi - lo, 3, "a")
    rows = ["".join("." if y > 23 else "b" if c == "a" and (y > 20 or y > 17 and (x + y) % 2 == 0) else c for x, c in enumerate(r)) for y, r in enumerate(g.rows)]
    return pixels(rows, {"a": "#F4FAFF", "b": "#C4DEF2"}, shot.cell, 0.05, (0.5, shot.at[1]), (0, off_y), (0.5, 0.5), alpha=alpha, tile=True, moves=[move("x", 24, 0, 232 * shot.cell, ease="line", phase=seed)])


def flock(off_y, places, seconds, phase, way):
    pics = []
    for up in (True, False):
        g = Grid(52, 26)
        for x, y in places:
            for i in range(1, 5):
                h = y + (-((i + 1) // 2) if up else (i + 1) // 2) + (1 if i == 4 and up else 0)
                g.dot(x - i, h, "a"); g.dot(x + i, h, "a")
            g.dot(x, y, "a"); g.dot(x, y + 1, "a")
        pics.append(g.rows)
    return frames(pics, {"a": "#2A3048"}, shot.cell, 0.8, 0.3, shot.at, (0, off_y), moves=[move("x", seconds, -520 * way, 520 * way, phase=phase, ease="line"), move("y", 8, 0, -8, 0, phase=phase)])


def dust(i):
    """Dust that the wind lifts off the road and lays down again."""
    a, b = float(chance(i, 11.0)), float(chance(i, 12.0))
    rows = ([".aa.", "aaaa", ".aa."], ["aa.", ".aa"], [".a.", "aaa"])[i % 3]
    t = (6, 8, 12)[i % 3]
    return pixels(rows, {"a": ("#F0DCB4", "#FFF0D4")[i % 2]}, shot.cell, 0.8, shot.at, (-170 + 340 * a, 4 + 100 * b), moves=[move("x", t, 0, 70, phase=a, ease="line"), move("y", t, 0, -16, 0, phase=a), move("alpha", t, 0, 0.95, 0, phase=a)])


clouds = [cloud(-318, [(30, 20, 4), (42, 15, 7), (55, 12, 9), (70, 17, 6), (82, 20, 4)], 0.05, 0.85), cloud(-168, [(150, 20, 4), (163, 16, 6), (176, 19, 5), (196, 21, 3)], 0.40, 0.7)]
birds = [] if MOOD == "night" else flock(-352, [(8, 9), (22, 5), (34, 13), (46, 8)], 24, 0.25, 1) + flock(-258, [(14, 8), (30, 14)], 24, 0.75, -1)
flags = [l for car, ph in zip(CARS, (0.0, 0.35, 0.65)) for l in flag(car, ph)]
write(__file__, [*clouds, *birds, *layers, *flags, *[dust(i) for i in range(12)], *petals, shot.under("#C8A878")], ["#328AD0", "#78C0E8", "#CCE6EE", "#FFF0D0"], [0, 0.36, 0.60, 0.72], L, still=3)
