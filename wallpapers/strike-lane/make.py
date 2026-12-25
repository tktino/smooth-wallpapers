"""Writes live.json: A shining lane with neon stripes: the ball rolls straight on, all ten pins fly, and a moment later they stand again. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#3A2A6A"), (1, "#141030")])
LIGHT = dict(sun=(-0.35, 0.70, 0.62), warm="#C8B0FF" if not DAY else "#FFF0D8", bright=0.42 if not DAY else 0.95, cool="#5A3AA0" if not DAY else "#A8A0D0", dim=0.62)

shot = Shot((0.5, 0.80), (0, 3.0, 13), 0, 44, 236, 92)
LANE, GUTTER, SIDE, BACKW, MASK, NEONA, NEONB, BALLS_, RACK, PIT, FLOORM = range(11)
ZP = -7.2                                                        # the first pin


def parts(x, y, z):
    ax = np.abs(x)
    yield np.maximum(y, ax - 1.45), LANE
    yield np.maximum(np.maximum(-(np.hypot(ax - 1.72, y - 0.02) - 0.24), y - 0.02), np.abs(ax - 1.72) - 0.27), GUTTER
    yield np.maximum(np.abs(ax - 2.35) - 0.36, y - 0.20), SIDE
    yield np.maximum(y + 0.02, 2.7 - ax), FLOORM
    # the end: a dark pit, and a painted panel over it
    yield np.maximum(np.abs(z + 10.6) - 0.1, y - 2.2), PIT
    yield np.maximum(np.maximum(np.abs(z + 8.9) - 0.10, 1.62 - y), y - 3.55), MASK
    yield np.maximum(np.maximum(np.abs(z + 11.2) - 0.1, -y), y - 9.0), BACKW
    yield np.min([np.hypot(ax - 2.35, y - 0.245) - 0.045], 0) + 9 * (z > 5.8), NEONA
    yield np.minimum(np.hypot(y - 3.62, z + 8.80) - 0.055, np.hypot(y - 1.56, z + 8.80) - 0.045), NEONB


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8A060", "#3A3A4A", "#4A3A6A", "#2A2050", "#3A2A6A", "#FF4AA8", "#3AD8F0", "#F0484E", "#8A90A0", "#14101E", "#4A3A5A")])[m].copy()
    emit = np.zeros_like(base)
    l = m == LANE
    if l.any():
        X, Z = x[l], z[l]
        b = np.floor((X + 1.45) / 0.1318)
        c = np.stack([rgb(v) for v in ("#E0AC6C", "#D49C5A", "#C88E4E", "#DCA464")])[(chance(b, np.floor(Z / 5.0 + b * 0.37)) * 3.99).astype(int)] * (0.92 + 0.12 * rough(X * 9, Z * 1.2, 0.0, 3))[:, None]
        for k in range(7):                                       # arrows
            u, w = (k - 3) * 0.395, -0.2 - abs(k - 3) * -0.32 * -1
            q = np.abs(X - u) + np.clip(w - Z, -9, 9) * 0.0
            tri = (np.abs(X - u) < 0.085 * np.clip((Z - (w - 0.42)) / 0.42, 0, 1)) & (Z < w) & (Z > w - 0.42)
            c = np.where(tri[:, None], rgb("#5A2A2A"), c)
        for k in range(-5, 6):
            c = np.where((np.hypot(X - k * 0.24, (Z - 3.4) * 1.0) < 0.045)[:, None], rgb("#5A2A2A"), c)
        c = np.where((np.abs(Z - 4.6) < 0.05)[:, None], rgb("#2A1A2A"), c)
        base[l] = c
    q = m == MASK
    if q.any():                                                  # a night with planets over the pins
        X, Y = x[q], y[q] - 2.58
        c = mix(rgb("#4A2A90"), rgb("#1A1450"), np.clip(Y + 0.5 + 0.35 * np.sin(X * 1.4), 0, 1))
        c = np.where((chance(np.floor(X * 26), np.floor(Y * 26)) > 0.985)[:, None], rgb("#FFF8E0"), c)
        for u, v, r, col, co2, ring in ((-2.0, 0.15, 0.50, "#F08A4A", "#F8C070", 1), (1.75, 0.22, 0.42, "#3AB8C8", "#8AE8E0", 0), (0.1, -0.25, 0.30, "#F06AA0", "#F8A8C8", 0), (3.4, -0.1, 0.36, "#F8D040", "#FFF0A0", 1), (-3.8, 0.0, 0.4, "#8A6AF0", "#C0A8FF", 0)):
            d = np.hypot(X - u, Y - v)
            c = np.where((d < r)[:, None], np.where((np.sin((Y - v) * 22 + 2 * np.sin((X - u) * 4)) > 0.1)[:, None], rgb(col), rgb(co2)) * (1.0 - 0.4 * np.clip((X - u) / r * 0.6 - (Y - v) / r * 0.5, 0, 1))[:, None], c)
            if ring:
                a, b = spin(X - u, Y - v, -18)
                e = np.hypot(a, b * 3.6)
                c = np.where(((np.abs(e - r * 1.7) < r * 0.16) & ((b < 0) | (d > r)))[:, None], rgb("#FFF0D0"), c)
        base[q] = c
        emit[q] = c * (0.55 if not DAY else 0.20)
    f = m == FLOORM
    base = np.where(f[:, None], base * (0.8 + 0.3 * rough(x * 6, z * 6, 0.0, 2))[:, None], base)
    for k, col in ((NEONA, "#FF4AA8"), (NEONB, "#3AD8F0")):
        emit = np.where((m == k)[:, None], rgb(col) * (1.5 if not DAY else 0.9), emit)
    w = m == BACKW
    base = np.where(w[:, None], base * (0.9 + 0.2 * (np.modf(np.abs(x * 0.9 + 40))[0] < 0.5))[:, None], base)
    return dict(base=base, emit=emit, gloss=np.where(l, 0.55, np.where(m == GUTTER, 0.3, 0.05)))


li = dict(LIGHT)
g_ = 1.0 if not DAY else 0.35
li["lamps"] = [((-2.1, 0.7, w), "#FF5AB0", 1.5 * g_) for w in (3.0, -1.0, -5.0)] + [((2.1, 0.7, w), "#FF5AB0", 1.5 * g_) for w in (3.0, -1.0, -5.0)] + [((0, 1.45, -7.2), "#FFF4E0", 2.6)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-7, -0.25, -11.4), (7, 6.8, 5.8))], SKY_, **li))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 4, 56, "#1E1640" if not DAY else "#4A3E70")
# ---- pin and ball
def pin():
    def q(x, y, z):
        r = np.interp(y, [0, 0.10, 0.34, 0.52, 0.70, 0.80, 0.92, 1.0, 1.06], [0.085, 0.12, 0.168, 0.155, 0.095, 0.072, 0.092, 0.088, 0.0])
        yield np.maximum(np.hypot(x, z) - r, np.maximum(-y, y - 1.06)) * 0.7, 0
    def f(p, n, m):
        y = p[:, 1]
        base = np.where(((np.abs(y - 0.76) < 0.022) | (np.abs(y - 0.685) < 0.022))[:, None], rgb("#E8303A"), rgb("#FFFAF0"))
        return dict(base=base, gloss=np.full(len(p), 0.35))
    return Scene(q, f, [((-0.2, 0, -0.2), (0.2, 1.08, 0.2))], SKY_, sun=(-0.3, 0.6, 0.7), warm="#FFFFFF", bright=1.05, cool="#8A7AC8", dim=0.62)
KP = 13 / (13 - ZP)
ps = Shot(shot.at, (0, 0.5, 14), 0, 44 * KP * 1.30, 46, 3, wide=20)
PP, pc, _ = ps.take(pin(), None, 4)
def swirl(x, y, z):
    v = rough(x * 1.5 + 3, y * 1.5, z * 1.5, 4)
    c = np.where((v > 0.56)[:, None], rgb("#3AC8E8"), np.where((v > 0.46)[:, None], rgb("#2A6AE0"), rgb("#3A2AA8")))
    for a, b in ((0.0, 0.92), (0.26, 0.90), (0.13, 0.70)):
        q = np.array((a, b, 0.35))
        q = q / np.linalg.norm(q)
        c = np.where((x * q[0] + y * q[1] + z * q[2] > 0.992)[:, None], rgb("#0A0A1E"), c)
    return c
BP = orb(19, swirl, 8, (-1, 0.0, 0.08), warm="#FFFFFF", bright=1.15, cool="#8A6AD8", gloss=0.6)
sheet = Sheet([(pic, mask)], 88, (wall_,))
toys = Sheet([(PP, pc > 0.5), (PP, pc > 0.5), *BP], 60)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
E = 8
T0, T1 = 0.10, 0.42                                              # it is let go; it hits
PINS = [(0, 0)] + [(-0.5, 1), (0.5, 1)] + [(-1, 2), (0, 2), (1, 2)] + [(-1.5, 3), (-0.5, 3), (0.5, 3), (1.5, 3)]
prow = toys.rows(PP, pc > 0.5)
for i, (u, r) in sorted(enumerate(PINS), key=lambda q: -q[1][1]):
    z = ZP - 0.62 * r
    x = u * 0.60
    a, b = shot.spot(x, 0.0, z)
    k = (13 / (13 - z)) / KP
    hit = T1 + 0.008 * r
    far_ = 70 * (u if abs(u) > 0.1 else (0.5 if i % 2 else -0.6)) + 12 * math.sin(i * 2.4)
    up = -58 - 34 * ((i * 0.618) % 1)
    side = 1 if far_ > 0 else -1
    # thrown up and aside, gone in the pit; at the end they are let down again from above, side by side
    mv = [move("x", E, (0, 0), (hit, 0), (hit + 0.10, round(far_, 1)), (hit + 0.11, 0), (1, 0), ease="line"),
          move("y", E, (0, 0), (hit, 0), (hit + 0.045, up), (hit + 0.10, up * 0.30), (hit + 0.11, -70), (0.84, -70), (0.93, 0), (1, 0)),
          move("turn", E, (0, 0), (hit, 0), (hit + 0.10, side * (260 + 60 * (i % 3))), (hit + 0.11, 0), (1, 0), ease="line"),
          move("alpha", E, (0, 1), (hit + 0.075, 1), (hit + 0.10, 0), (0.82, 0), (0.85, 1), (1, 1))]
    c = round(C * 0.77 * k, 3)
    layers.append(lone(prow, toys.ink, c, 0.4, shot.at, (round(a, 1), round(b - 0.53 * 44 * KP * k * C, 1)), (0.5, 1 - (3 + 0.53 * ps.scale) / 49), moves=mv))
# the panel over the pins hides them when they are let down
sel = np.zeros_like(mask)
y0, y1 = (round(shot.top + 0 + shot.spot(0, h, -8.8)[1] / C) if hasattr(shot, "top") else 0 for h in (3.7, 1.5))
way = lambda t: (0.55 * math.sin(math.pi * (0.15 + 0.85 * t)) * (1 - t) * 1.1 + 0.05 * t, 0.42, 3.6 + (ZP - 0.4 - 3.6) * (t ** 0.94))
go = fly(shot, E, way, 24, T0, T1 + 0.02)
vis = move("alpha", E, (0, 0), (0.01, 0), (0.06, 1), (T1 + 0.015, 1), (T1 + 0.035, 0), (1, 0))
kit.OWN.add("#1A1028")
layers.append(pixels(["....xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx....", ".xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx.", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", ".xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx.", "....xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx...."], {"x": "#1A1028"}, C * 0.88, 0.45, shot.at, (0, 28), alpha=0.55, moves=[*go, vis]))
layers += turning(toys, BP, C * 0.97, 0.5, shot.at, (0, 0), 0.8, [*go, vis])
# stars fly when it hits, the neon breathes
kit.OWN.update(["#FFF0A0", "#FF8AD0", "#8AF0FF"])
a, b = shot.spot(0, 0.7, ZP)
ST_ = ["..x..", "..x..", "xxxxx", ".xxx.", ".x.x."]
for i in range(12):
    t = 6.28319 * i / 12 + 0.2
    r = 62 + 34 * ((i * 0.618) % 1)
    layers.append(dict(pixels(ST_ if i % 2 else ["x"], {"x": ("#FFF0A0", "#FF8AD0", "#8AF0FF")[i % 3]}, C, 0.6, shot.at, (round(a, 1), round(b, 1)), moves=[move("x", E, (0, 0), (T1, 0), (T1 + 0.10, round(r * math.cos(t), 1)), (1, round(r * math.cos(t), 1))), move("y", E, (0, 0), (T1, 0), (T1 + 0.10, round(r * 0.7 * math.sin(t), 1)), (1, round(r * 0.7 * math.sin(t), 1))), move("alpha", E, (0, 0), (T1, 0), (T1 + 0.004, 1), (T1 + 0.06, 1), (T1 + 0.11, 0), (1, 0))]), _glow="fire"))
for s in (-1, 1):
    for i, w in enumerate((3.2, 0.4, -2.6, -5.4)):
        a, b = shot.spot(s * 2.35, 0.25, w)
        layers += halo(shot.at, [(round(a, 1), round(b, 1), round(74 * 13 / (13 - w)))], "#FF4AA8", 0.42 if not DAY else 0.16, every=4, depth=0.3, levels=3, alpha=(1, 0.55, 1), phase=i * 0.25) if False else halo(shot.at, [(round(a, 1), round(b, 1), round(74 * 13 / (13 - w)))], "#FF4AA8", 0.42 if not DAY else 0.16, every=4, depth=0.3, levels=2, alpha=(1, 0.6, 1))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=3.75)
