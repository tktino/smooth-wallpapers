"""Writes live.json: A pinball table with a sky full of planets: the ball runs from bumper to bumper and always comes back. Run it after changing anything here, then tools/build.py."""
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
from rooms import *
from rooms import changed, showing
L = 24
SKY_ = fade([(0, "#E8D8F8"), (1, "#B0A8E0")]) if DAY else fade([(0, "#5A48A8"), (1, "#201A58")])
LIGHT = dict(sun=(-0.40, 0.80, 0.42), warm="#FFF4E0" if DAY else "#F4E8FF", bright=1.05 if DAY else 0.86, cool="#B8B8F0" if DAY else "#6A5AC8", dim=0.74)
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]

AT = (0.5, 0.655)
shot = Shot(AT, (0, 88, 96), 0, 25.0, 166, 176, 236)
C = shot.cell
W_, TOPZ, LOWZ = 4.05, -6.6, 7.4                                 # half as wide; where the arch begins; where it ends
FIELD, RAIL, WOODF, BUMP, CAP, RING, SLING, RUBBER, FLIP, POSTM, TARGET, TUBE, LANE, PLUNGE, GLASSM, SPIN = range(16)
BUMPERS = [(-1.75, -3.05, 0.80), (1.35, -3.45, 0.80), (-0.10, -1.05, 0.80)]
HUES = ("#FF4A8A", "#FFA030", "#30C8F0")
FLIPS = [(-1.62, 5.15, 1), (1.02, 5.15, -1)]
LX = -0.30                                                       # the middle between the flippers
TARG = [(-3.62, z) for z in (-0.4, 0.35, 1.1)]
LANES = [-1.9, -0.75, 0.4, 1.55]


def seg(x, z, a, b, r):
    """How far from a line on the table."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    t = np.clip(((x - a[0]) * dx + (z - a[1]) * dz) / (dx * dx + dz * dz), 0, 1)
    return np.hypot(x - a[0] - t * dx, z - a[1] - t * dz) - r


def outline(x, z):
    """Inside of the table: below 0. Its upper end is round."""
    return np.where(z > TOPZ + 3.6, np.abs(x) - W_, np.hypot(x / W_, (z - TOPZ - 3.6) / 3.6) * 3.8 - 3.8)


def tri(x, z, p):
    """A triangle with round corners."""
    (ax, az), (bx, bz), (cx, cz) = p
    e = [((qx - px) * (z - pz) - (qz - pz) * (x - px)) / math.hypot(qx - px, qz - pz) for (px, pz), (qx, qz) in (((ax, az), (bx, bz)), ((bx, bz), (cx, cz)), ((cx, cz), (ax, az)))]
    d = np.maximum(np.maximum(e[0], e[1]), e[2])
    return d


def build(s):
    lit, kick = s.get("lit"), s.get("kick")
    def parts(x, y, z):
        o = outline(x, z)
        yield np.maximum(y, o - 0.2), FIELD
        yield np.maximum(np.maximum(-o, o - 0.42), np.abs(y - 0.30) - 0.42) - 0.02, WOODF
        yield np.hypot(np.maximum(np.abs(o - 0.08) - 0.03, 0), y - 0.74) - 0.06, RAIL
        q = None
        for k, (u, v, r) in enumerate(BUMPERS):
            d = np.hypot(x - u, z - v)
            up = 0.05 if lit == k else 0
            yield np.maximum(d - r * 0.66, np.abs(y - 0.30) - 0.30), BUMP
            yield np.hypot(np.maximum(d - r * 1.0, 0), (y - 0.20 + up * 2) * 1.6) - 0.10, RING
            yield np.maximum(np.maximum(d - r * 0.98, y - 0.86 + 0.20 * (d / r) ** 2), 0.60 - y) - 0.02, CAP
        # kickers over the flippers
        for sd in (-1, 1):
            X = (x - LX) * sd
            p = [(1.75, 1.75), (2.42, 3.55), (1.62, 2.95)]
            t = tri(X, z, [(2.45, 1.7), (2.45, 3.55), (1.55, 4.0)] if False else [(1.95, 1.7), (2.62, 3.2), (1.35, 3.95)][::-1])
            t = np.minimum(t, -tri(X, z, [(1.95, 1.7), (2.62, 3.2), (1.35, 3.95)]) * 0 + 9) if False else np.maximum.reduce([seg(X, z, (1.95, 1.7), (2.62, 3.3), 0) * 0 - 9, t])
            yield np.maximum(t, np.abs(y - 0.30) - 0.26) - 0.03, SLING
            e = np.min([seg(X, z, (1.95, 1.7), (1.35, 3.95), 0.09), seg(X, z, (1.35, 3.95), (2.62, 3.3), 0.07), seg(X, z, (2.62, 3.3), (1.95, 1.7), 0.07)], 0)
            yield np.maximum(e, np.abs(y - 0.30) - 0.08) - 0.02, RUBBER
            # the way down to the flipper
            yield np.maximum(np.minimum(seg(X, z, (3.05, 2.2), (3.05, 4.05), 0.06), seg(X, z, (3.05, 4.05), (1.52, 5.02), 0.06)), np.abs(y - 0.30) - 0.22) - 0.01, LANE
        for k, (u, v, sd) in enumerate(FLIPS):
            a = math.radians(-24 if kick == k else 27)
            t = (u + sd * 1.12 * math.cos(a), v + 1.12 * math.sin(a))
            dx, dz = t[0] - u, t[1] - v
            h = np.clip(((x - u) * dx + (z - v) * dz) / (dx * dx + dz * dz), 0, 1)
            e = np.hypot(x - u - h * dx, z - v - h * dz) - 0.20 + 0.09 * h
            yield np.maximum(e, np.abs(y - 0.32) - 0.16) - 0.02, FLIP
            yield np.maximum(e - 0.055, np.abs(y - 0.30) - 0.07), RUBBER
        # lanes at the top, targets on the left, posts
        yield np.min([np.maximum(seg(x, z, (u, -5.35), (u, -4.75), 0.07), np.abs(y - 0.26) - 0.26) for u in LANES], 0) - 0.02, LANE
        yield np.min([box(x - u, y - 0.32, z - v, 0.07, 0.28, 0.27, 0.02) for u, v in TARG], 0), TARGET
        yield np.min([np.maximum(np.hypot(x - u, z - v) - 0.10, np.abs(y - 0.35) - 0.35) for u, v in ((-3.2, -1.2), (-3.2, 1.75), (2.62, -0.2), (2.4, 0.9), (LX, 6.35))], 0) - 0.01, POSTM
        # the lane of the plunger on the right
        yield np.maximum(seg(x, z, (3.30, -1.9), (3.30, 7.2), 0.05), np.abs(y - 0.30) - 0.30) - 0.01, LANE
        yield np.minimum(np.maximum(np.hypot(x - 3.68, y - 0.28) - 0.10, np.abs(z - 6.7) - 0.75), np.maximum(np.hypot(x - 3.68, y - 0.28) - 0.24, np.abs(z - 5.9) - 0.10)), PLUNGE
        # a ramp of clear blue plastic that swings around the back
        an = np.linspace(0.05, 1.0, 9)
        pts = [(2.62 - 0.35 * math.sin(math.pi * t) - 0.1 * t, 2.1 - 4.4 * t, 0.10 + 0.95 * t) for t in an]
        d = None
        for (p, q_) in zip(pts, pts[1:]):
            e = seg(x, z, (p[0], p[1]), (q_[0], q_[1]), 0.0)
            f = np.clip((p[1] - z) / (p[1] - q_[1]), 0, 1)
            hy = p[2] + (q_[2] - p[2]) * f
            w = np.maximum(np.minimum(np.maximum(e - 0.40, np.abs(y - hy) - 0.03), np.maximum(np.abs(e - 0.38) - 0.045, np.abs(y - hy - 0.17) - 0.20)), np.maximum(z - p[1] - 0.02, q_[1] - z - 0.02))
            d = w if d is None else np.minimum(d, w)
        yield d * 0.8, TUBE

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#1A1450", "#E8ECF8", "#5A2E48", "#F4F0FF", "#FFFFFF", "#F8F4FF", "#FF5AA0", "#FFF8F0", "#FFC838", "#D8DCF0", "#40E0C0", "#58C8FF", "#C8D0E8", "#C0C4D8", "#FFFFFF", "#FFFFFF")])[m].copy()
        emit = np.zeros_like(base)
        gloss = np.stack([0.35, 0.9, 0.25, 0.4, 0.5, 0.3, 0.6, 0.15, 0.4, 0.8, 0.4, 0.9, 0.9, 0.9, 0.5, 0.5])[m]
        f = m == FIELD
        # the painted sky: clouds of gas, a planet with rings, comets, small stars
        nb = np.clip(rough(x * 0.45 + 3, z * 0.45, 0.0, 5) * 2.4 - 0.75, 0, 1)
        n2 = np.clip(rough(x * 0.6 + 9, z * 0.6, 4.0, 5) * 2.4 - 0.9, 0, 1)
        c = mix(rgb("#160F48"), rgb("#6A2A98"), nb)
        c = mix(c, np.broadcast_to(rgb("#2A7AC8"), c.shape), n2 * 0.75)
        c = mix(c, np.broadcast_to(rgb("#F078C0"), c.shape), np.clip(nb * n2 * 1.6 - 0.35, 0, 1))
        i, j = np.floor(x * 5), np.floor(z * 5)
        st = (chance(i, j) < 0.09) & (np.hypot(x * 5 - i - 0.5, z * 5 - j - 0.5) < 0.22 + 0.2 * chance(i, j, 2.0))
        c = np.where(st[:, None], rgb("#FFF8E0"), c)
        X, Z = x - LX, z - 1.55
        q = np.hypot(X, Z)
        li = np.clip(0.75 - 0.5 * (X + Z), 0.25, 1.2)
        pl = mix(rgb("#C83A78"), rgb("#FFB070"), np.clip(0.5 + 0.5 * np.sin(Z * 6 + X * 1.8 + 1.5 * rough(X * 2, Z * 2, 0.0, 3)), 0, 1)) * li[:, None]
        rx, rz = spin(X, Z, 24)
        rg = np.hypot(rx, rz * 3.1)
        ring_ = (rg > 1.42) & (rg < 2.05)
        rc = mix(rgb("#FFE8A8"), rgb("#D89050"), 0.5 + 0.5 * np.sin(rg * 34))
        c = np.where((ring_ & ((q > 1.12) | (rz > 0)))[:, None], rc, np.where((q < 1.12)[:, None], pl, c))
        for k, (u, v, r, a, b) in enumerate(((-2.6, -5.4, 0.62, "#58D0C0", "#2A6A98"), (2.75, -4.9, 0.36, "#FFD070", "#D86A48"))):
            q = np.hypot(x - u, z - v)
            c = np.where((q < r)[:, None], mix(rgb(a), rgb(b), np.clip(0.4 + (x - u + z - v) / r * 0.6 + 0.3 * rough(x * 5, z * 5, k, 3), 0, 1)), c)
        # rings around the bumpers, and little windows with lamps behind them
        for k, (u, v, r) in enumerate(BUMPERS):
            q = np.hypot(x - u, z - v)
            c = np.where((np.abs(q - r * 1.42) < 0.05)[:, None], rgb(HUES[k]) * 1.0, c)
        base = np.where(f[:, None], c, base)
        on = s.get("lamps", 0)
        for k, (u, v, h) in enumerate(INSERTS):
            q = np.hypot(x - u, z - v)
            w = f & (q < 0.17)
            l_ = (k % 3) == on
            base[w] = rgb(h) * (0.9 if l_ else 0.35)
            if l_:
                emit[w] = rgb(h) * 0.75
            base[f & (np.abs(q - 0.20) < 0.035)] = rgb("#FFF4D8")
        for k, (u, v, r) in enumerate(BUMPERS):
            X, Z = x - u, z - v
            q, a = np.hypot(X, Z), np.arctan2(Z, X) + 0.31
            w = q < r + 0.2
            hot = lit == k
            sr = r * 0.62 * (0.42 + 0.58 * np.abs((np.abs(a) / (math.pi / 5)) % 2 - 1) ** 1.2)
            t = (m == CAP) & w
            cc = np.where((q < sr)[:, None], rgb("#FFF8E0"), np.where((q > r * 0.82)[:, None], rgb("#FFF8E0"), rgb(HUES[k])))
            base[t] = cc[t]
            emit[t] = cc[t] * (0.75 if hot else 0 if DAY else 0.40)
            t = (m == BUMP) & w
            emit[t] = rgb(HUES[k]) * (1.0 if hot else 0.35)
            t = f & (q < r * 1.9)
            emit[t] += (rgb(HUES[k]) * np.exp(-((q[t] - r) / 0.45) ** 2)[:, None]) * (0.85 if hot else 0.22)
        t = m == SLING
        base[t] = np.where((np.modf(np.abs(z * 2.2 + x))[0] < 0.5)[:, None], rgb("#FF5AA0"), rgb("#FF9AC8"))[t]
        emit[t] = base[t] * 0.18
        t = m == WOODF
        base[t] = np.where((np.abs(np.modf(np.abs(z * 0.7) + 0.5)[0] - 0.5) < 0.07)[:, None], rgb("#F8C850"), wood("#5A2450", "#8A3A68", x, z))[t]
        t = m == TUBE
        base[t] = np.where((np.modf(np.abs(z * 1.7))[0] < 0.25)[:, None], rgb("#E8FAFF"), rgb("#48B8F8"))[t]
        emit[t] = base[t] * 0.25
        t = m == TARGET
        emit[t] = base[t] * 0.35
        t = m == FLIP
        emit[t] = base[t] * 0.30
        return dict(base=base, emit=emit, gloss=gloss)
    return Scene(parts, surface, [((-4.6, -0.15, -7.2), (4.6, 1.4, 7.9))], SKY_, **LIGHT)


INSERTS = [(LX + 2.55 * math.cos(math.radians(a)) * 0.92, 1.55 + 2.35 * math.sin(math.radians(a)) * 0.86, ("#FFE060", "#FF6AA0", "#50E8D0")[i % 3]) for i, a in enumerate(range(200, 341, 28))] + [(LX, 3.6 + 0.62 * k, "#FFE060") for k in range(3)] + [(-1.32, -4.35, "#50E8D0"), (-0.17, -4.35, "#FFE060"), (0.98, -4.35, "#FF6AA0")] + [(-3.10, z, "#FFE060") for z in (-0.4, 0.35, 1.1)]
pic, cover, _ = shot.take(build({}), None)
mask = cover > 0.5
LAMP1, LAMP2 = (changed(shot, build(dict(lamps=k)), pic, mask) for k in (1, 2))
HOT = [changed(shot, build(dict(lit=k)), pic, mask) for k in range(3)]
KICK = [changed(shot, build(dict(kick=k)), pic, mask) for k in range(2)]
yy, xx = np.mgrid[0:14, 0:14].astype(F) - 6.5                    # the ball: steel that mirrors the lamps above and the table below
q = np.hypot(xx, yy) / 7.0
h_ = (yy * 0.92 + xx * 0.25) / 7.0
bp = mix(rgb("#F4F4FF"), rgb("#8088C0"), np.clip(h_ * 1.4 + 0.55, 0, 1))
bp = np.where((np.abs(h_ - 0.28 - 0.25 * q * q) < 0.10)[..., None], rgb("#2A2258"), bp)
bp = np.where((h_ > 0.42 + 0.25 * q * q)[..., None], rgb("#B870C8"), bp)
bp = np.where((np.hypot(xx + 2.2, yy + 2.6) < 1.7)[..., None], 1.0, bp)
bp = np.where((q > 0.88)[..., None], bp * 0.45, bp) ** (1 / 2.2)
bc = (q < 1).astype(F)
sheet = Sheet([(pic, mask), LAMP1, LAMP2, *HOT, *KICK], 88)
bs = Sheet([(bp, bc > 0.5)], 10)
kit.OWN.update([*sheet.ink.values(), *bs.ink.values()])
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
layers += showing(shot, sheet, LAMP1, 1.5, (0, 0), (0.333, 1), (0.667, 0), (1, 0))
layers += showing(shot, sheet, LAMP2, 1.5, (0, 0), (0.667, 1), (1, 1))
# ---- the way of the ball: from touch to touch; between them it rolls uphill and falls back
R = 0.27
def at_b(k, deg):
    """The place of the ball when it touches bumper k from a side."""
    u, v, r = BUMPERS[k]
    a = math.radians(deg)
    return (u + (r + 0.12 + R) * math.cos(a), v + (r + 0.12 + R) * math.sin(a))
def tip(k, t):
    u, v, sd = FLIPS[k]
    a = math.radians(27)
    return (u + sd * t * math.cos(a) + 0.20 * math.sin(a) * sd * 0 , v + t * math.sin(a) - 0.42)
WAY = [  # how long the way there takes, where it ends, what happens there
    (0.0, tip(0, 0.80), "f0"),
    (0.95, at_b(1, 118), "b1"), (0.42, at_b(2, -38), "b2"), (0.46, at_b(1, 165), "b1"), (0.40, at_b(0, -5), "b0"), (0.62, at_b(2, -120), "b2"),
    (0.50, (-3.28, 0.35), "t"), (1.15, tip(0, 0.95), "f0"),
    (1.05, at_b(0, 70), "b0"), (0.70, (-0.17, -5.05), ""), (0.75, at_b(1, 205), "b1"), (0.38, at_b(0, 20), "b0"), (0.42, at_b(2, 215), "b2"), (1.30, tip(1, 0.85), "f1"),
    (0.95, at_b(2, 60), "b2"), (0.80, (2.02, 1.35), ""), (0.75, tip(1, 0.98), "f1"),
    (1.10, at_b(0, 120), "b0"), (0.85, (-3.28, 1.1), "t"), (1.0, tip(0, 0.80), "f0")]
T = sum(w[0] for w in WAY)
f_ = 24 / 2 / T                                                  # everything twice in 24 seconds
g = 9.0
KX, KY, hits, t = [], [], [], 0.0
for (d0, p, _), (d, q, what) in zip(WAY, WAY[1:]):
    n = max(3, round(d / 0.13))
    for i in range(n):
        u = i / n
        s0 = u * d
        X = p[0] + (q[0] - p[0]) * u
        Z = p[1] + (q[1] - p[1]) * u + 0.5 * g * s0 * (s0 - d)
        Z = max(Z, -6.0 + 0.10 * X * X)
        sx, sy = shot.spot(X, R, Z)
        KX.append((round((t + s0) / T, 5), round(sx, 1))); KY.append((round((t + s0) / T, 5), round(sy, 1)))
    t += d
    hits.append((t / T, what))
KX.append((1, KX[0][1])); KY.append((1, KY[0][1]))
def on_(name, long):
    """Times at which something is lit."""
    ks = [(0, 0)]
    hs = sorted((h % 1) for h, w in hits if w == name)
    for h in hs:
        if h < 1e-6:
            ks[0] = (0, 1)
            ks.append((round(long, 5), 0))
            continue
        ks += [(round(h, 5), 1), (round(h + long, 5), 0)]
    return ks + [(1, ks[0][1])]
for k in range(3):
    layers += showing(shot, sheet, HOT[k], 12, *on_("b%d" % k, 0.018), depth=0.45)
for k in range(2):
    layers += showing(shot, sheet, KICK[k], 12, *on_("f%d" % k, 0.014), depth=0.46)
kit.OWN.add("#0A0628")
layers.append(pixels([".xxxxxxx.", "xxxxxxxxx", "xxxxxxxxx", "xxxxxxxxx", ".xxxxxxx."], {"x": "#0A0628"}, C * 1.2, 0.5, AT, (5, 9), alpha=0.45, moves=[move("x", 12, *KX, ease="line"), move("y", 12, *KY, ease="line")]))
layers.append(lone(bs.rows(bp, bc > 0.5), bs.ink, C, 0.52, AT, (0, 0), (0.5, 0.5), moves=[move("x", 12, *KX, ease="line"), move("y", 12, *KY, ease="line")]))
low = "#120C38" if not DAY else "#8A7AC0"
GR = ["#B8A8E8", "#A898E0", "#8A7AC8"] if DAY else ["#0A0828", "#140E40", "#1E1450"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.4, 1], L, still=1.45)
