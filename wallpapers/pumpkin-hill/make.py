"""Writes live.json: Three carved pumpkins on a hill, a crooked house, a bare tree before a big moon, bats and a shy ghost. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.75), (0, 2.6, 12), 0, 46, 212, 112)
GRASS_, PUMP, STEM, BARK, WALLS, ROOF_, WIN, STONE, LEAF = range(9)
PS = [(-0.10, 2.35, 0.78, 0, 0), (-1.52, 1.35, 0.60, 16, 1), (1.42, 1.55, 0.66, -14, 2)]


def hill(x, z):
    return 0.02 - 0.05 * (z - 2) * (z > 2) - 0.10 * np.clip(-z - 1, 0, 3) + 0.10 * (rough(x * 0.9, z * 0.9) - 0.5)


def face(X, Y, k):
    """Where a pumpkin is cut open (below 0): eyes, nose, mouth. X, Y in its own size."""
    ax = np.abs(X)
    if k == 0:
        e = np.maximum(np.maximum(-(Y - 0.10), (Y - 0.10) * 0.5 + np.abs(ax - 0.36) * 0.95 - 0.17), -9)
        no = np.maximum(-(Y + 0.10), (Y + 0.10) * 0.6 + ax * 0.9 - 0.085)
        mo = np.maximum(np.hypot(X, (Y - 0.02) * 1.0) - 0.58, 0.36 - np.hypot(X, (Y - 0.14) * 1.0))
        mo = np.maximum(mo, Y + 0.16)
        teeth = np.minimum(np.maximum(np.abs(ax - 0.17) - 0.060, Y - 0.0) * 1.0 + 0 * X, 9)
        mo = np.maximum(mo, -np.maximum(teeth, -(Y + 0.36)))
    elif k == 1:
        e = np.hypot(ax - 0.33, (Y - 0.16) * 0.85) - 0.145
        no = np.hypot(X, Y + 0.02) - 0.055
        mo = np.maximum(np.hypot(X, (Y + 0.28) * 1.15) - 0.17, -np.maximum(np.abs(X - 0.03) - 0.05, -(Y + 0.27)))
    else:
        e = np.maximum(np.abs(Y - 0.15 - 0.55 * (ax - 0.34) * -1) - 0.075, np.abs(ax - 0.34) - 0.17)
        no = np.maximum(-(Y + 0.06), (Y + 0.06) * 0.6 + ax * 0.9 - 0.075)
        t = np.abs(np.modf(np.abs(X * 3.4 + 20))[0] - 0.5) * 2
        mo = np.maximum(np.abs(Y + 0.26 - 0.55 * X * X + 0.05 * (t - 0.5)) - 0.055, ax - 0.56)
    return np.minimum(np.minimum(e, no), mo)


def pumpkin(x, y, z, q):
    u, w, s, t, k = q
    X, Z = spin((x - u) / s, (z - w) / s, t)
    Y = (y - hill(np.float32(u), np.float32(w)) - 0.72 * s) / s
    a = np.arctan2(Z, X)
    rib = np.abs(np.cos(a * 5)) ** 0.6
    r_ = np.hypot(X, Z)
    d = (np.hypot(r_, Y * 1.22) - 0.92 - 0.10 * rib + 0.22 * np.exp(-(r_ / 0.22) ** 2) * (Y > 0)) * 0.72
    f = face(X, Y, k)
    cut = np.where(Z > 0, f, 9.0)
    d2 = np.maximum(d, -np.maximum(cut, -(d + 0.16)))
    st = np.minimum(stick(X, Y, Z, (0, 0.60, 0), (0.05, 0.90, 0.02), 0.12, 0.085), stick(X, Y, Z, (0.05, 0.90, 0.02), (0.20, 1.04, 0.05), 0.085, 0.07))
    return d2 * s, st * s, d * s, cut * s


def parts(x, y, z):
    yield (y - hill(x, z) - 0.03 * chance(np.floor(x * 24), np.floor(z * 14)) * (z > -1)) * 0.8, GRASS_
    a = b = None
    for q in PS:
        d, s, _, _ = pumpkin(x, y, z, q)
        a, b = (d, s) if a is None else (np.minimum(a, d), np.minimum(b, s))
    yield a, PUMP
    yield b, STEM
    # a bare tree
    T = [((2.35, -0.2, -1.8), (2.20, 1.1, -1.8), 0.24, 0.17), ((2.20, 1.1, -1.8), (2.45, 2.2, -1.75), 0.17, 0.11), ((2.45, 2.2, -1.75), (2.05, 3.1, -1.7), 0.11, 0.05), ((2.05, 3.1, -1.7), (2.25, 3.75, -1.7), 0.05, 0.015), ((2.24, 1.35, -1.8), (1.45, 2.05, -1.6), 0.10, 0.06), ((1.45, 2.05, -1.6), (1.15, 2.80, -1.6), 0.06, 0.02), ((1.45, 2.05, -1.6), (0.85, 2.15, -1.5), 0.05, 0.015), ((2.40, 1.9, -1.75), (3.15, 2.55, -1.7), 0.09, 0.05), ((3.15, 2.55, -1.7), (3.25, 3.25, -1.7), 0.05, 0.015), ((3.15, 2.55, -1.7), (3.75, 2.70, -1.6), 0.045, 0.015), ((2.10, 3.0, -1.7), (1.55, 3.35, -1.65), 0.045, 0.012), ((1.22, 2.6, -1.6), (0.90, 2.95, -1.6), 0.03, 0.01), ((2.3, 0.1, -1.7), (1.75, -0.25, -1.3), 0.12, 0.03), ((2.4, 0.1, -1.7), (3.0, -0.25, -1.2), 0.12, 0.03)]
    yield (np.min([stick(x, y, z, p, q, r0, r1) for p, q, r0, r1 in T], 0) + 0.03 * (rough(x * 9, y * 3, z * 9, 2) - 0.5)) * 0.85, BARK
    # the house: crooked, with a small tower
    X, Z = spin(x + 2.05, z + 4.2, 14)
    X = X + 0.10 * np.sin(y * 1.1)
    h = np.minimum(box(X, y - 0.85, Z, 0.95, 1.05, 0.8, 0.02), box(X - 0.50, y - 1.6, Z + 0.1, 0.42, 1.7, 0.42, 0.02))
    yield h, WALLS
    r = np.maximum(np.abs(X + 0.25) * 0.95 + (y - 1.9) * 0.80 - 0.80, np.maximum(np.abs(Z) - 0.95, 1.84 - y)) * 0.8
    q = np.maximum(np.maximum(np.abs(X - 0.50), np.abs(Z + 0.1)) - 0.60 * np.clip((4.55 - y) / 1.30, 0, 1) ** 1.35, np.maximum(3.22 - y, y - 4.55)) * 0.6
    r = np.minimum(np.minimum(r, q), box(X + 0.62, y - 2.5, Z, 0.13, 0.48, 0.13, 0.01))
    yield r, ROOF_
    w = np.min([box(X - u, y - v, Z - d, a_, b_, 0.04) for u, v, d, a_, b_ in ((-0.52, 1.25, 0.8, 0.15, 0.22), (-0.52, 0.45, 0.8, 0.15, 0.22), (0.50, 2.65, 0.32, 0.14, 0.22), (0.50, 1.55, 0.8, 0.0, 0.0), (-0.0, 2.05, 0.8, 0.0, 0.0))], 0)
    yield np.minimum(w, box(X - 0.12, y - 0.28, Z - 0.8, 0.19, 0.42, 0.04)), WIN
    # gravestones without names, dry leaves
    g = None
    for u, w_, s, t in ((-3.05, 0.35, 0.62, 10), (-2.35, -0.75, 0.50, -8), (3.15, 0.35, 0.60, -12)):
        A, B = spin(x - u, y - hill(np.float32(u), np.float32(w_)), t * 0.6)
        d = np.maximum(np.minimum(np.maximum(np.abs(A) - 0.46 * s, B - s), np.hypot(A, B - s) - 0.46 * s), np.maximum(np.abs(z - w_) - 0.10, -B - 0.2))
        g = d if g is None else np.minimum(g, d)
    yield g + 0.03 * (rough(x * 6, y * 6, z * 6, 2) - 0.5), STONE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A6A3A", "#F07A1E", "#6A7A3A", "#5A4650", "#5A4A6A", "#3A3050", "#FFC060", "#8A88A0", "#C8602A")])[m].copy()
    emit = np.zeros_like(base)
    g = m == GRASS_
    c = mix(rgb("#3E5434"), rgb("#8A9448"), rough(x * 1.8, z * 1.8, 0.0, 4)) * (0.80 + 0.30 * chance(np.floor(x * 24), np.floor(z * 14)))[:, None]
    lf = chance(np.floor(x * 11), np.floor(z * 6.5), 4.0)
    c = np.where((lf < 0.055)[:, None], np.where((lf < 0.028)[:, None], rgb("#D86A28"), rgb("#C8402A")), c)
    base = np.where(g[:, None], c, base)
    q = m == PUMP
    if q.any():
        P = [pumpkin(x[q], y[q], z[q], k) for k in PS]
        i = np.stack([np.abs(v[0]) for v in P], 0).argmin(0)
        skin = np.stack([v[2] for v in P], 0)[i, np.arange(q.sum())]
        cut = np.stack([v[3] for v in P], 0)[i, np.arange(q.sum())]
        inside = skin < -0.022
        a = np.arctan2(z[q] - np.array([k[1] for k in PS], F)[i], x[q] - np.array([k[0] for k in PS], F)[i])
        c = mix(rgb("#D85A12"), rgb("#FF9A32"), np.clip(rough(x[q] * 5, y[q] * 2, z[q] * 5, 3) * 1.2, 0, 1)) * (0.74 + 0.30 * np.abs(np.cos(a * 5)) ** 0.6)[:, None]
        c = np.where(((cut < 0.045) & ~inside)[:, None], rgb("#FFC45A"), c)
        base[q] = np.where(inside[:, None], rgb("#F8B040"), c)
        deep = np.clip(-skin * 6.5, 0, 1)
        emit[q] = np.where(inside[:, None], mix(rgb("#FFE07A"), rgb("#FF8A20"), deep) * (1.25 if not DAY else 0.45), 0)
    w = (m == WALLS)
    base = np.where(w[:, None], base * planks(y, x + z, 0.16, 1.6)[:, None], base)
    r = m == ROOF_
    base = np.where(r[:, None], base * (0.70 + 0.5 * chance(np.floor(x * 7 + 0.5 * (np.floor(y * 9) % 2)), np.floor(y * 9)))[:, None], base)
    l = m == WIN
    X, _ = spin(x + 2.05, z + 4.2, 14)
    bar = l & (np.abs(np.modf(np.abs(y * 4.4 + 0.3))[0] - 0.5) > 0.44)
    emit = np.where((l & ~bar)[:, None], rgb("#FFB850") * (1.15 if not DAY else 0.25), emit)
    base = np.where(bar[:, None], rgb("#3A2A40"), base)
    s = m == STONE
    base = np.where(s[:, None], base * (0.75 + 0.4 * rough(x * 5, y * 5, z * 5))[:, None], base)
    base = np.where((s & (rough(x * 4 + 3, y * 4, z * 4, 3) > 0.60))[:, None], rgb("#7A8A5A"), base)
    b = m == BARK
    base = np.where(b[:, None], base * (0.65 + 0.6 * rough(x * 14, y * 3, z * 14, 2))[:, None], base)
    return dict(base=base, emit=emit, gloss=np.where(q, 0.30, 0.03))


LA = [((-0.1, 0.6, 3.35), "#FF9A32", 1.25), ((-1.5, 0.5, 2.25), "#FF9A32", 1.0), ((1.4, 0.5, 2.5), "#FF9A32", 1.0)]
scene = Scene(parts, surface, [((-6.8, -0.6, -6.5), (6.8, 4.7, 3.4)), ((-6.8, -0.6, 3.3), (6.8, 0.15, 8.5))], fade([(0, "#C86A5A"), (0.25, "#6A3E86"), (1, "#1A1644")]), sun=(0.10, 0.62, 0.50) if not DAY else (-0.45, 0.6, 0.6), warm="#B8B0FF" if not DAY else "#FFF0D8", bright=0.72 if not DAY else 1.15, cool="#6A50B8", dim=0.62, lamps=LA if not DAY else [])


def back(o, d):
    x, y, ok = far_away(d)
    t = 1.0 + 6 * (rough(x / 15 + 3, 2.0, 0.0, 4) - 0.36) * 2 + 1.6 * np.abs(np.sin(x * 1.5)) * chance(np.floor(x * 0.48), 1.0)
    a, b = ("#2E2460", "#5A3E7A") if not DAY else ("#A86A3A", "#D8A05A")
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.8, y * 0.8, 0.0, 4))), ok & (y < t))])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(70, 12, 0.42)] if not DAY else []
MOON = (52, -274)                                                # the moon, with seas and craters
w = 84
yy, xx = (np.mgrid[0:w * 3, 0:w * 3].astype(F) + 0.5) / 3 - w / 2
q = np.hypot(xx, yy)
sea = np.clip((rough(xx / 11 + 3, yy / 11 + 7, 0.0, 4) - 0.50) * 5, 0, 1)
c = mix(rgb("#FFF2CC"), rgb("#E0B880"), (sea * 0.65 + 0.25 * np.clip(q / 40, 0, 1) ** 4).ravel()).reshape(*xx.shape, 3) * (0.94 + 0.12 * rough(xx / 3, yy / 3, 0.0, 2))[..., None]
on = q < 39
mm = on.reshape(w, 3, w, 3).mean((1, 3))
moon = (np.clip((c * on[..., None]).reshape(w, 3, w, 3, 3).mean((1, 3)) / np.maximum(mm, 1e-3)[..., None], 0, 1) ** (1 / 2.2), mm > 0.5)
ms = Sheet([moon], 30)
if DAY:
    ms.ink = {k: "#%02X%02X%02X" % tuple(int(0.45 * int(v[i:i + 2], 16) + 0.55 * t) for i, t in ((1, 225), (3, 238), (5, 252))) for k, v in ms.ink.items()}
kit.OWN.update(ms.ink.values())
if not DAY:
    layers += halo(shot.at, [(*MOON, 130)], "#FFD8A0", 0.34, every=12, depth=0.06, levels=5, alpha=(0.8, 1, 0.8))
layers += ms.cut(ms.rows(*moon), C, 0.08, shot.at, MOON)
BAT = [["b.....b", "bb.b.bb", ".bbbbb.", "...b..."], [".......", ".b.b.b.", "bbbbbbb", "b..b..b"]]
kit.OWN.update(["#1E1638", "#F4F0FF", "#D8D0F0", "#B8A8E0"])
for i, (x0, y0, t, s) in enumerate(((20, -262, 8, 1.0), (70, -215, 12, 1.2), (-90, -205, 8, 0.85), (-30, -170, 12, 1.1), (120, -270, 24, 0.7))):
    p = lambda k, x0=x0, y0=y0, i=i: (x0 + (56 + 10 * i) * math.sin(6.28319 * k), y0 + 18 * math.sin(12.56637 * k + i))
    layers += frames(BAT, {"b": "#1E1638"}, C * s, 0.4, 0.2, shot.at, moves=along(t, p, 24, phase=i * 0.3, turn=False))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
for i, (u, w_, s, t, k) in enumerate(PS):                        # their light trembles
    a, b = shot.spot(u, 0.6 * s, w_ + 0.6)
    if not DAY:
        layers += halo(shot.at, [(round(a, 1), round(b, 1), 80 * s)], "#FF9A32", 0.30, every=(3, 2, 4)[i], levels=3)
# the shy ghost: looks out from behind the stone, goes back, comes out on the other side
GH = ["....wwwww....", "...wwwwwwww..", "..wwwwwwwwww.", "..wwkwwkwwww.", ".wwwkwwkwwwws", ".wwwwwwwwwwws", ".wpwwkkwwpwws", "wwwwwwwwwwwws", "wwwwwwwwwwwss", ".wwwwwwwwwwss", ".wwwwwwwwwsss", ".wwwwwwwwwss.", ".wwwwwwwwsss.", "..wwwwwwsss..", "...wwwwss....", ".....wws....."]
a, b = shot.spot(-3.05, 0.35, 0.2)
layers.insert(len(layers) - 0, pixels(GH, {"w": "#F4F0FF", "s": "#B8A8E0", "k": "#2A2048", "p": "#F0A8C8"}, C * 1.35, 0.35, shot.at, (round(a + 34, 1), round(b - 30, 1)), alpha=0.92, moves=[move("x", 12, (0, -24), (0.2, 0), (0.55, 6), (0.75, -24), (1, -24)), move("y", 4, 0, -7, 0), move("turn", 6, -4, 4, -4), move("alpha", 12, (0, 0), (0.14, 0.92), (0.62, 0.92), (0.78, 0), (1, 0))]))
kit.OWN.update(["#2A2048", "#F0A8C8"])
for i in range(12):
    ph, t = i * 0.618 % 1, (12, 8)[i % 2]
    layers.append(pixels(["xx", ".x"] if i % 2 else ["xx"], {"x": ("#E8803A", "#C8402A", "#F0B040")[i % 3]}, C, 0.6, shot.at, (round(-200 + 380 * ((i * i * 0.382 + 0.1) % 1), 1), -150), moves=[move("y", t, 0, 270, phase=ph, ease="line"), move("x", t, 0, 40, 16, 62, phase=ph), move("turn", t, 0, 360, phase=ph, ease="line"), move("alpha", t, (0, 0), (0.1, 1), (0.88, 1), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#141040", "#33246A", "#6A3E86", "#C86A5A"], [0, 0.35, 0.56, 0.72], L, still=3)
