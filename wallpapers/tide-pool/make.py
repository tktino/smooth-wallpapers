"""Writes live.json: A tide pool from above: a crab walks sideways under the ripples, between starfish, shells, urchins and anemones. Run it after changing anything here, then tools/build.py."""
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
LIGHT = dict(sun=(-0.52, 0.50, 0.62), warm="#FFF0D0" if DAY else "#A8B0F0", bright=1.10 if DAY else 0.62, cool="#90B0E0" if DAY else "#5058B0", dim=0.62)
SKY_ = fade([(0, "#A8C8E8"), (1, "#A8C8E8")])
LIGHT.update(bright=1.45 if DAY else 0.66, dim=0.95)
L = 24
def moonlit(sh, by=(0.70, 0.76, 1.0)):
    """The colors of a small picture by night."""
    if not DAY:
        sh.ink = {k: "#%02X%02X%02X" % tuple(int(int(v[i:i + 2], 16) * f) for i, f in zip((1, 3, 5), by)) for k, v in sh.ink.items()}
    return sh
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")

shot = Shot((0.5, 0.62), (0, 0, 60), 0, 30, 210, 182, wide=400)
SAND, ROCK, STARF, URCH, ANEM, SHELL, WEED, PEB = range(8)
EDGE = lambda x, y: np.hypot((x + 0.1) / 3.9, (y + 0.8) / 5.0) + 0.42 * (rough(x * 0.45 + 2, y * 0.45, 0.0, 3) - 0.5)
STARS = [(-1.7, 1.5, 0.95, 12, 0), (1.95, -3.6, 0.72, 40, 1), (2.6, 2.7, 0.55, 70, 2)]
URCHS = [(-2.5, -2.7, 0.34), (-1.95, -3.35, 0.27), (2.75, 0.4, 0.33), (1.3, 3.0, 0.28)]
ANEMS = [(-3.0, -0.5, 0.52), (3.0, -1.6, 0.46), (0.2, 3.7, 0.5)]
SHELLS = [(-0.75, -4.4, 0.42, 30, 0), (1.05, 0.95, 0.30, -40, 1), (0.6, -5.3, 0.26, 100, 1), (-1.25, -0.9, 0.24, 160, 0)]


def bed(x, y):
    e = EDGE(x, y)
    return -0.9 * step(1.12, 0.72, e), e


def parts(x, y, z):
    b, e = bed(x, y)
    yield (z - b - 0.05 * np.sin(y * 5 + 1.4 * np.sin(x * 1.3)) * (e < 0.9)) * 0.7, SAND
    r = 0.95 * step(0.80, 1.25, e) + 0.9 * (rough(x * 1.0, y * 1.0, 2.0, 5) - 0.5) * step(0.75, 1.0, e)
    yield (z - b + 0.40 - r * 1.4) * 0.45, ROCK
    d = None
    for u, v, s, t, _ in STARS:
        X, Y = x - u, y - v
        a = np.arctan2(Y, X) - math.radians(t)
        q = np.hypot(X, Y)
        c = np.cos((a + math.pi / 5) % (2 * math.pi / 5) - math.pi / 5)
        s_ = np.sin(np.abs((a + math.pi / 5) % (2 * math.pi / 5) - math.pi / 5))
        w = np.clip(1 - q * c / s, 0, 1)
        k = np.maximum(q * s_ - s * (0.05 + 0.20 * w), q * c - s)
        k = np.maximum(k, np.abs(z - bed(np.array([u], F), np.array([v], F))[0][0] - 0.05) - s * (0.06 + 0.10 * w)) - 0.02 - 0.012 * (chance(np.floor(X * 20), np.floor(Y * 20)) > 0.7)
        d = k if d is None else np.minimum(d, k)
    yield d * 0.7, STARF
    d = None
    for u, v, s in URCHS:
        X, Y, Z = x - u, y - v, z - bed(np.array([u], F), np.array([v], F))[0][0] - 0.12
        q = np.sqrt(X * X + Y * Y + Z * Z)
        a, b2 = np.arctan2(Y, X), np.arcsin(np.clip(Z / np.maximum(q, 1e-3), -1, 1))
        n1 = np.round(b2 / 0.38)
        m1 = np.maximum(np.round(15 * np.cos(n1 * 0.38)), 1)
        da = (a / 6.28319 * m1 + n1 * 0.5)
        da = (da - np.round(da)) * 6.28319 / m1 * np.cos(b2)
        sp_ = np.maximum(np.hypot(da, b2 - n1 * 0.38) * q - 0.026, q - s * 1.75)
        k = np.minimum(q - s * 0.62, sp_ * 0.7)
        d = k if d is None else np.minimum(d, k)
    yield d * 0.7, URCH
    d = None
    for u, v, s in ANEMS:
        X, Y, Z = x - u, y - v, z - bed(np.array([u], F), np.array([v], F))[0][0] - 0.1
        q = np.hypot(X, Y)
        k = np.maximum(q - s * 0.42, np.abs(Z) - 0.22)
        for ring, n in ((0.45, 11), (0.72, 17), (0.98, 23)):
            a = np.arctan2(Y, X) / 6.28319 * n + ring * 5
            a = (a - np.round(a)) * 6.28319 / n
            A, B = q * np.cos(a), q * np.sin(a)
            f = np.clip((A - 0.2 * s) / (ring * s - 0.2 * s), 0, 1)
            k = np.minimum(k, np.sqrt((A - np.clip(A, 0.2 * s, ring * s)) ** 2 + B ** 2 + (Z - 0.34 + 0.30 * f * ring) ** 2) - 0.042 - 0.014 * (f > 0.9))
        d = k if d is None else np.minimum(d, k)
    yield d * 0.8, ANEM
    d = None
    for u, v, s, t, kind in SHELLS:
        X, Y = spin(x - u, y - v, -t)
        Z = z - bed(np.array([u], F), np.array([v], F))[0][0]
        if kind == 0:                                            # a fan
            a = np.arctan2(X, Y + s * 0.8)
            q = np.hypot(X, Y + s * 0.8)
            k = np.maximum(np.maximum(q - s * 1.75, np.abs(a) - 0.72), np.abs(Z - 0.06 - 0.10 * np.sin(np.clip(q / s / 1.75, 0, 1) * 3)) - 0.03 - 0.012 * np.cos(a * 26))
        else:                                                    # a small tower that winds
            w = np.clip((s * 1.2 - Y) / (s * 2.2), 0, 1)
            k = np.maximum(np.hypot(X, Z - 0.12) - s * 0.52 * w - 0.025 * np.sin(Y / s * 13 + np.arctan2(Z, X)), np.abs(Y) - s * 1.1)
        d = k if d is None else np.minimum(d, k)
    yield d * 0.7, SHELL
    a, c = np.floor(x / 0.34), np.floor(y / 0.34)
    u, v, r = (a + 0.3 + 0.4 * chance(a, c)) * 0.34, (c + 0.3 + 0.4 * chance(a, c, 2.0)) * 0.34, 0.04 + 0.07 * chance(a, c, 3.0)
    yield np.where((chance(a, c, 5.0) < 0.20) & (e < 0.95), ball(x - u, y - v, z - b - 0.03, r, r * 0.8, r * 0.7), 0.12), PEB


def surface(p, n, m):
    x, y, z = p.T
    b, e = bed(x, y)
    base = np.stack([rgb(c) for c in ("#F4DCA8", "#7A7480", "#F07A38", "#4A2A5A", "#68C890", "#F8E8D8", "#5A8A3A", "#A89A98")])[m].copy()
    s = m == SAND
    base = np.where(s[:, None], base * (0.86 + 0.22 * chance(np.floor(x * 34), np.floor(y * 34)))[:, None], base)
    r = m == ROCK
    v = rough(x * 4, y * 4, z * 4, 4)
    c = mix(rgb("#5A5464"), rgb("#A8A0A4"), np.clip(v * 1.6 - 0.3, 0, 1))
    al = rough(x * 1.3 + 5, y * 1.3, 1.0, 4)
    c = np.where((al > 0.54)[:, None], mix(rgb("#4E7A34"), rgb("#9AB84A"), v), c)
    c = np.where((al < 0.36)[:, None], mix(rgb("#8A4A62"), rgb("#D08A9A"), v), c)
    i, j = np.floor(x / 0.26), np.floor(y / 0.26)               # barnacles
    q = np.hypot(x / 0.26 - i - 0.5, y / 0.26 - j - 0.5)
    bar = (chance(i, j, 4.0) < 0.20) & (q < 0.42) & (e > 1.0)
    c = np.where(bar[:, None], np.where((q < 0.13)[:, None], rgb("#4A4450"), rgb("#F0E8E0") * (0.75 + 0.3 * (q > 0.25))[:, None]), c)
    base = np.where(r[:, None], c, base)
    k = m == STARF
    if k.any():
        w = np.argmin([np.hypot(x[k] - a, y[k] - b_) for a, b_, *_ in STARS], 0)
        c = np.stack([rgb("#F07038"), rgb("#A858C8"), rgb("#E8404E")])[w]
        dots = chance(np.floor(x[k] * 20), np.floor(y[k] * 20)) > 0.72
        base[k] = np.where(dots[:, None], c * 0.45 + 0.52, c)
    u = m == URCH
    base = np.where(u[:, None], np.where((x > 0)[:, None], rgb("#3A3A7A"), base), base)
    a = m == ANEM
    if a.any():
        w = np.argmin([np.hypot(x[a] - q_[0], y[a] - q_[1]) for q_ in ANEMS], 0)
        A = np.array(ANEMS)[w]
        q = np.hypot(x[a] - A[:, 0], y[a] - A[:, 1]) / A[:, 2]
        c1, c2 = np.stack([rgb("#58B878"), rgb("#F078A0"), rgb("#58A8E0")])[w], np.stack([rgb("#E8A0F0"), rgb("#FFE0D0"), rgb("#F0F0A0")])[w]
        base[a] = np.where((q > 0.88)[:, None] | ((q > 0.38) & (q < 0.46))[:, None], c2, c1)
    h = m == SHELL
    if h.any():
        w = np.argmin([np.hypot(x[h] - q_[0], y[h] - q_[1]) for q_ in SHELLS], 0)
        A = np.array(SHELLS)[w]
        q = np.hypot(x[h] - A[:, 0], y[h] - A[:, 1]) / A[:, 2]
        band = np.modf(q * 2.3 + 0.2)[0] < 0.42
        base[h] = np.where(band[:, None], np.stack([rgb("#F0907A"), rgb("#C88A5A")])[(A[:, 4]).astype(int)], rgb("#FFF0E0"))
    # the water: green-blue where it is deep
    wet = np.clip((0.02 - z) * 1.6, 0, 1) * (e < 1.12)
    base = mix(base, np.broadcast_to(rgb("#48C8D0"), base.shape), np.clip(wet * 0.26, 0, 0.26))
    line_ = np.abs(z + 0.03 - 0.03 * np.sin(x * 5 + y * 4)) < 0.035
    base = np.where((line_ & (e < 1.2) & (e > 0.85))[:, None], rgb("#E8FCF8"), base)
    return dict(base=base, gloss=np.where(r, 0.15, 0.08), thin=np.where(a, 0.35, 0))


pic, cover, _ = shot.take(Scene(parts, surface, [((-7, -7.5, -1.3), (7, 8.5, 1.3))], SKY_, **LIGHT))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 46, 122, "#4A4452" if DAY else "#181C38")
# ---- the crab in four pictures of its walk
def crab(k):
    t = 6.28319 * k / 4
    def q(x, y, z):
        X = np.abs(x)
        yield np.maximum(ball(x, y - 0.02, z, 0.60 - 0.10 * (y < 0), 0.40, 0.26), -z - 0.05) - 0.012 * np.sin(x * 16) * np.sin(y * 16), 0
        d = None
        for s in (-1, 1):
            for j in range(4):
                a = t + j * 1.57 + (0.8 if s > 0 else 0)
                y0 = 0.16 - 0.15 * j
                kx, ky = s * (0.70 + 0.05 * math.cos(a)), y0 * 1.7 + 0.02 - 0.05 * j
                fx, fy = s * (1.02 - 0.05 * j) + 0.13 * math.cos(a), y0 * 2.5 - 0.10 * j
                e = np.minimum(stick(x, y, z, (s * 0.42, y0, 0.02), (kx, ky, 0.20), 0.060, 0.050), stick(x, y, z, (kx, ky, 0.20), (fx, fy, -0.06 + 0.05 * max(0, math.sin(a))), 0.048, 0.018))
                d = e if d is None else np.minimum(d, e)
        yield d, 1
        c = None
        for s in (-1, 1):
            w = 0.04 * math.sin(t + s)
            e = np.minimum(stick(x, y, z, (s * 0.42, 0.24, 0.06), (s * 0.80, 0.52 + w, 0.10), 0.085, 0.080), stick(x, y, z, (s * 0.80, 0.52 + w, 0.10), (s * 0.62, 0.82 + w, 0.10), 0.09, 0.10))
            A, B = x - s * 0.56, y - 0.98 - w
            claw = np.maximum(ball(A, B, z - 0.10, 0.17, 0.27, 0.12), 0.045 - np.hypot(np.abs(A + s * 0.03) * 1.2, np.clip(0.02 - B, 0, 9)) - 0 * B) 
            e = np.minimum(e, claw)
            c = e if c is None else np.minimum(c, e)
        yield c, 2
        yield np.minimum(stick(X, y, z, (0.14, 0.34, 0.12), (0.17, 0.50, 0.26), 0.035), 9), 1
        yield ball(X - 0.17, y - 0.52, z - 0.28, 0.065), 3
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#E8503A", "#F0785A", "#F0644A", "#181820")])[m].copy()
        b = m == 0
        sp_ = rough(x * 7, y * 7, 0.0, 2)
        base = np.where((b & (sp_ > 0.56))[:, None], rgb("#F8A070"), np.where((b & (np.hypot(x * 0.8, y) > 0.40))[:, None], rgb("#C83A2E"), base))
        tip = (m == 2) & (y > 1.05)
        base = np.where(tip[:, None], rgb("#FFF0E0"), base)
        return dict(base=base, gloss=np.where(b, 0.35, 0.15))
    return Scene(q, f, [((-1.25, -0.9, -0.12), (1.25, 1.35, 0.45))], SKY_, sun=(-0.4, 0.5, 0.75), warm="#FFF4E0", bright=1.05, cool="#8ABAC8", dim=0.7)


cs = Shot(shot.at, (0, 0.2, 60), 0.2, 27, 34, 34, wide=72)
CR = [cs.take(crab(k), None, 4)[:2] for k in range(4)]
CR = [(a, b > 0.45) for a, b in CR]
sheet = Sheet([(pic, mask)], 88, (wall_,))
toys = moonlit(Sheet(CR, 40))
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# it walks to one side, waits, looks, and walks back
P = [(0.0, -1.5, -1.9), (0.06, -1.5, -1.9), (0.34, 1.35, -1.55), (0.42, 1.35, -1.55), (0.50, 1.0, -0.4), (0.58, 1.0, -0.4), (0.88, -1.5, -1.9), (1.0, -1.5, -1.9)]
xs, ys = [(t, round(shot.spot(a, b, 0)[0], 1)) for t, a, b in P], [(t, round(shot.spot(a, b, 0)[1], 1)) for t, a, b in P]
go = [move("x", 24, *xs), move("y", 24, *ys), move("turn", 24, (0, 4), (0.06, 4), (0.12, -6), (0.34, -6), (0.42, -4), (0.50, 14), (0.58, 14), (0.64, 8), (0.88, 8), (1, 4))]
kit.OWN.add("#14383E")
rs = [toys.rows(*q) for q in CR]
layers.append(lone(["".join("x" if c != "." else "." for c in r) for r in rs[0]], {"x": "#14383E"}, C, 0.35, shot.at, (7, 9), (0.5, 0.5), alpha=0.40, moves=go))
walk = lambda t: 0.06 <= t < 0.34 or 0.42 <= t < 0.50 or 0.58 <= t < 0.88
STEPS = 96                                                       # its legs only move while it walks
for q, r in enumerate(rs):
    ks, last = [], None
    for i in range(STEPS):
        on = 1 if (i % 4 if walk(i / STEPS) else 0) == q else 0
        if on != last:
            ks.append((round(i / STEPS, 4), on))
            last = on
    layers.append(lone(r, toys.ink, C, 0.36, shot.at, (0, 0), (0.5, 0.5), moves=[*go, move("alpha", 24, *ks, (1, 1 if q == 0 else 0), ease="step")]))
# ripples: a net of light that wanders over all, and rings
net = "#D8FFF8" if DAY else "#7AA8E8"
kit.OWN.add(net)
yy, xx = np.mgrid[0:150, 0:180].astype(F)
for i in range(2):
    a = np.abs(rough(xx / 26 + 9 * i, yy / 26, 3.0 * i, 2) - 0.5)
    X, Y = (xx - 90) * C / 50, -(yy - 75) * C / 50 - 0.9
    on = (a < 0.011) & (EDGE(X.ravel(), Y.ravel()).reshape(X.shape) < 0.86)
    layers.append(pixels(["".join("x" if v else "." for v in r) for r in on], {"x": net}, C, 0.45, shot.at, (0, round(0.9 * 50, 1)), moves=[move("x", (12, 8)[i], -7, 7, -7, phase=i * 0.3), move("y", (8, 12)[i], 5, -5, 5, phase=i * 0.5), move("alpha", 6, 0.10, 0.38, 0.10, phase=i * 0.5)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=9.0)
