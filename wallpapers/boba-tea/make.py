"""Writes live.json: Three cups of bubble tea on a counter; pearls sink and rise in them, and some go up the straw. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.80), (0, 3.4, 12), 0, 46, 232, 90)
TABLE, WALL, CUP, LID, STRAW, SHELF, JAR, POTTED, LEAF, NAPKIN, PEARL = range(11)
#       x     z     size  tea        cream      straw
CUPS = [(0.0, 1.15, 1.22, "#C08A5C", "#F6E2C4", "#F0708A"), (-1.85, 0.30, 1.0, "#A88AD0", "#F2E8FA", "#5AB8A8"), (1.85, 0.30, 1.0, "#8AB85A", "#F2F6DC", "#F0A040")]
RAD = lambda y: np.interp(y, [0, 0.08, 2.45], [0.55, 0.62, 0.86])


def near(x, z):
    return np.stack([np.hypot(x - q[0], z - q[1]) / q[2] for q in CUPS], 0).argmin(0)


def parts(x, y, z):
    yield y + 0.0 * x, TABLE
    yield z + 2.9, WALL
    c = l = s = None
    for u, w, k, *_ in CUPS:
        X, Y, Z = (x - u) / k, y / k, (z - w) / k
        r = np.hypot(X, Z)
        d = np.maximum(r - RAD(Y), np.abs(Y - 1.225) - 1.225) * 0.9
        e = np.minimum(np.maximum(np.abs(r - 0.885) - 0.045, np.abs(Y - 2.47) - 0.055), np.maximum(r - 0.86, np.abs(Y - 2.47 - 0.03 * np.cos(r * 3)) - 0.02))
        t = 1 if u >= 0 else -1
        f = np.maximum(stick(X, Y, Z, (0.10 * t, 2.3, 0.10), (0.42 * t, 3.45, 0.0), 0.125), -stick(X, Y, Z, (0.10 * t, 2.3, 0.10), (0.46 * t, 3.60, 0.0), 0.085))
        c, l, s = (d * k, e * k, f * k) if c is None else (np.minimum(c, d * k), np.minimum(l, e * k), np.minimum(s, f * k))
    yield c, CUP
    yield l, LID
    yield s, STRAW
    yield np.minimum(box(x, y - 2.55, z + 2.6, 9, 0.06, 0.42, 0.01), 9), SHELF
    j = None
    for u, h, a in ((-3.2, 0.42, 0.30), (-2.45, 0.34, 0.26), (2.1, 0.40, 0.30), (2.85, 0.48, 0.27), (3.6, 0.36, 0.30)):
        r = np.hypot(x - u, z + 2.55)
        d = np.maximum(r - a, np.abs(y - 2.61 - h) - h)
        j = d if j is None else np.minimum(j, d)
    yield j, JAR
    yield np.maximum(np.hypot(x + 3.05, z - 1.6) - np.interp(y, [0, 0.55], [0.26, 0.36]), np.abs(y - 0.28) - 0.28) * 0.8, POTTED
    yield np.min([stick(x, y, z, (-3.05, 0.5, 1.6), (-3.05 + 0.5 * math.cos(a), 1.05 + 0.25 * math.sin(a * 2), 1.6 + 0.4 * math.sin(a)), 0.10, 0.015) for a in np.arange(9) * 0.7], 0), LEAF
    yield np.min([ball(x - u, y - 0.09, z - w, 0.095) for u, w in ((1.45, 2.75), (1.72, 2.9), (1.55, 3.05), (-1.5, 2.8), (2.2, 2.6))], 0), PEARL


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F0D8C0", "#F8C8C8", "#FFFFFF", "#F8FAFF", "#F0708A", "#C89060", "#F0E0C8", "#F8F0E8", "#4E9A5A", "#FFFFFF", "#3A1E18")])[m].copy()
    emit = np.zeros_like(base)
    t = m == TABLE
    a, b = np.floor(x * 1.15 + 40), np.floor(z * 1.15 + 40)
    base = np.where(t[:, None], base * (0.93 + 0.10 * rough(x * 3, z * 3) + 0.05 * (rough(x * 18, z * 18, 0.0, 2) > 0.62))[:, None], base)
    w = m == WALL
    base = np.where(w[:, None], base * blocks(p, n, 0.62, 0.31, 0.035)[:, None] ** 0.6, base)
    if not DAY:
        base = np.where((m == WALL)[:, None], base * V(0.34, 0.24, 0.42), base)
    c = m == CUP
    if c.any():
        i = near(x[c], z[c])
        q = np.array([v[:3] for v in CUPS], F)[i]
        tea, cream = np.stack([rgb(v[3]) for v in CUPS])[i], np.stack([rgb(v[4]) for v in CUPS])[i]
        X, Y, Z = (x[c] - q[:, 0]) / q[:, 2], y[c] / q[:, 2], (z[c] - q[:, 1]) / q[:, 2]
        g = np.arctan2(X, Z)                                      # around the cup, 0 to the viewer
        flow = rough(g * 2.4 + 0.8 * np.sin(Y * 2.1 + i), Y * 0.75 - i, i * 5.0, 4)
        mixd = np.clip((Y - 1.05) * 0.75 + (flow - 0.5) * 3.2, 0, 1)
        col = mix(tea, cream, mixd)
        streak = (rough(g * 5 + 1.2 * np.sin(Y * 1.7), Y * 0.6, 3.0 + i, 3) > 0.57) & (Y > 0.5) & (i == 0)
        col = np.where(streak[:, None], col * V(0.66, 0.48, 0.36), col)
        # pearls at the bottom, seen through the wall
        v, k = Y / 0.155, None
        row = np.floor(v)
        u = g * 4.6 + 0.5 * (row % 2) + 0.25 * chance(row, 2.0, i)
        cu, cv = np.floor(u), row
        dx, dy = u - cu - 0.5 - 0.2 * (chance(cu, cv, 1.0) - 0.5), v - cv - 0.5 - 0.2 * (chance(cu, cv, 2.0) - 0.5)
        r = np.hypot(dx * 0.98, dy)
        there = (Y < 0.80) & (chance(cu, cv, i + 3.0) < np.interp(Y, [0, 0.45, 0.80], [1.0, 0.95, 0.30])) & (r < 0.45)
        dark = np.stack([rgb("#33180F"), rgb("#3A2030"), rgb("#33200F")])[i]
        col = np.where(there[:, None], dark + np.where((np.hypot(dx + 0.14, dy - 0.16) < 0.11)[:, None], 0.35, 0), col)
        ice = (np.abs(np.abs(np.modf(np.abs(g * 1.3 + 20.3 + 0.1 * i))[0] - 0.5) - 0.33) < 0.03) & (np.abs(Y - 2.08) < 0.24) | (np.abs(np.abs(Y - 2.08) - 0.24) < 0.018) & (np.abs(np.modf(np.abs(g * 1.3 + 20.3 + 0.1 * i))[0] - 0.5) < 0.34)
        col = np.where((ice & (chance(np.floor(g * 30), np.floor(Y * 30)) < 0.6))[:, None], col * 0.8 + 0.2, col)
        shine = (np.abs(g + 0.62) < 0.055) & (Y > 0.25) & (Y < 2.2) | (np.abs(g + 0.44) < 0.025) & (Y > 1.3) & (Y < 2.2)
        col = np.where(shine[:, None], col * 0.35 + 0.65, col)
        col = np.where((Y > 2.30)[:, None], col * 0.4 + 0.55, col)
        base[c] = col
    s = m == STRAW
    if s.any():
        i = near(x[s], z[s])
        st = np.modf(np.abs(y[s] * 2.6 + x[s] * 1.6 + 40))[0] < 0.5
        base[s] = np.where(st[:, None], np.stack([rgb(v[5]) for v in CUPS])[i], rgb("#FFF6F0"))
    l = m == LID
    if l.any():
        base[l] = mix(rgb("#FFFFFF"), np.stack([rgb(v[4]) for v in CUPS])[near(x[l], z[l])], 0.5)
    j = m == JAR
    if j.any():
        k = np.round((x[j] + 3.2) / 0.72).astype(int) % 5
        cc = np.stack([rgb(v) for v in ("#6A3A28", "#F0A0B0", "#8AB85A", "#F0C860", "#A88AD0")])[k]
        top = np.array([0.84, 0.68, 0.80, 0.96, 0.72], F)[np.stack([np.abs(x[j] - u) for u in (-3.2, -2.45, 2.1, 2.85, 3.6)], 0).argmin(0)]
        h = (y[j] - 2.61) / top
        base[j] = np.where((h > 0.84)[:, None], rgb("#D8A060"), np.where((h > 0.70)[:, None], rgb("#F4F8FA"), cc * (0.75 + 0.5 * rough(x[j] * 14, y[j] * 14, 0.0, 2))[:, None]))
    base = np.where((m == SHELF)[:, None], base * grain(p, 0.5)[:, None], base)
    q = m == LEAF
    base = np.where(q[:, None], base * (0.7 + 0.5 * rough(x * 6, y * 6, z * 6))[:, None], base)
    return dict(base=base, emit=emit, gloss=np.where(c | l | j | (m == PEARL), 0.45, np.where(t, 0.15, 0.04)), thin=c * 0.15)


scene = Scene(parts, surface, [((-6.2, -0.02, -2.95), (6.2, 6.0, 5.2))], fade([(0, "#F8D8D0"), (1, "#E8B8C0")]), sun=(-0.45, 0.62, 0.62), warm="#FFF2DC" if DAY else "#9A90E8", bright=0.95 if DAY else 0.45, cool="#A8A0D8" if DAY else "#6A4AA8", dim=0.60, lamps=[] if DAY else [((0.0, 4.2, 2.2), "#FFB878", 2.7), ((2.4, 3.6, -1.4), "#FF6AA8", 2.4), ((-2.4, 3.4, -1.4), "#6AA8FF", 2.0)])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 4, 66)
sheet = Sheet([(pic, mask)], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)


def pearl(d):
    out = []
    for j in range(d):
        s = ""
        for i in range(d):
            u, v = i - (d - 1) / 2, j - (d - 1) / 2
            q = math.hypot(u, v)
            s += "." if q > d / 2 else "h" if math.hypot(u + d * 0.2, v + d * 0.2) < d * 0.13 else "m" if u + v > d * 0.28 else "d"
        out.append(s)
    return out


P0 = {"d": "#3E1E14", "m": "#6A3A28", "h": "#F0D0B8"}
kit.OWN.update(P0.values())
for c, (u, w, k, *_ ) in enumerate(CUPS):                        # they dance in the tea
    n = 9 if c == 0 else 5
    for i in range(n):
        g = -0.95 + 1.9 * ((i + 0.5) / n)
        a, b = shot.spot(u + 0.66 * k * math.sin(g), 0.62 * k, w + 0.66 * k * math.cos(g))
        up, t = -(34 + 40 * ((i * 0.618) % 1)) * k, (6, 8, 12)[i % 3]
        ph = i * 0.382 % 1
        layers.append(pixels(pearl(7 if c else 9), P0, C, 0.32, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", t, (0, 0), (0.45, up), (0.62, up * 0.94), (1, 0), phase=ph), move("x", t, 0, 5 * math.cos(i), -4, 0, phase=ph)]))
    s = 1 if u >= 0 else -1                                      # and up the straw
    p0, p1 = shot.spot(u + 0.12 * s * k, 2.52 * k, w + 0.2 * k), shot.spot(u + 0.42 * s * k, 3.40 * k, w)
    for i in range(3 if c == 0 else 2):
        ph = i * 0.17 + c * 0.33
        layers.append(pixels(pearl(7 if c == 0 else 6), P0, C, 0.33, shot.at, (round(p0[0], 1), round(p0[1], 1)), moves=[move("y", 12, (0, 0), (0.12, round(p1[1] - p0[1], 1)), (1, round(p1[1] - p0[1], 1)), phase=ph % 1), move("x", 12, (0, 0), (0.12, round(p1[0] - p0[0], 1)), (1, round(p1[0] - p0[0], 1)), phase=ph % 1), move("alpha", 12, (0, 0), (0.012, 0.85), (0.108, 0.85), (0.12, 0), (1, 0), phase=ph % 1)]))
if not DAY:                                                      # a neon sign: a cup with a straw
    NE = ["........aa..", ".......aa...", ".......a....", "bbbbbbbbbbbb", ".b........b.", ".b........b.", ".b........b.", "..b......b..", "..b......b..", "..b.c..c.b..", "..b..cc..b..", "..bc....cb..", "...bbbbbb..."]
    a, b = shot.spot(0.0, 3.95, -2.8)
    layers += halo(shot.at, [(round(a, 1), round(b, 1), 74)], "#FF6AA8", 0.40, every=6, levels=3)
    layers.append(dict(pixels(NE, {"a": "#8AF0FF", "b": "#FF9AC8", "c": "#FFE890"}, C * 2.2, 0.31, shot.at, (round(a, 1), round(b, 1)), moves=[move("alpha", 6, (0, 1), (0.60, 1), (0.61, 0.35), (0.63, 1), (0.66, 0.5), (0.68, 1), (1, 1))]), _glow="fire"))
    kit.OWN.update(["#8AF0FF", "#FF9AC8", "#FFE890"])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], [wall_, wall_], [0, 1], L, still=3)
