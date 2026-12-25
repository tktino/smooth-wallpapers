"""Writes live.json: Tu BiShvat: an old almond tree in full blossom on stone terraces, red anemones, and a sapling just planted. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.745), (0, 2.2, 16), 0, 36, 196, 150)
EARTH, STONE, BARK, BLOOM, STEM, PETAL, LEAF, CAN = range(8)
# branches: from, to, thick, thin
BRANCH = [((0.55, -0.2, 0), (0.30, 1.1, 0), 0.30, 0.22), ((0.30, 1.1, 0), (-0.25, 2.1, 0.1), 0.21, 0.14), ((0.30, 1.1, 0), (1.20, 2.2, -0.1), 0.19, 0.12), ((-0.25, 2.1, 0.1), (-1.25, 2.9, 0.3), 0.13, 0.06), ((-0.25, 2.1, 0.1), (0.05, 3.5, 0.0), 0.12, 0.05), ((1.20, 2.2, -0.1), (2.10, 2.9, 0.2), 0.11, 0.05), ((1.20, 2.2, -0.1), (1.05, 3.4, -0.2), 0.10, 0.05), ((-0.70, 2.45, 0.2), (-1.75, 2.35, 0.7), 0.08, 0.04), ((1.55, 2.45, 0), (2.35, 2.25, 0.6), 0.07, 0.04)]
CLUMP = [(-1.35, 2.95, 0.3, 0.72), (-1.85, 2.35, 0.7, 0.50), (-0.65, 3.35, 0.1, 0.72), (0.10, 3.75, 0.0, 0.75), (0.85, 3.60, -0.2, 0.70), (1.55, 3.25, 0.0, 0.68), (2.15, 2.85, 0.2, 0.62), (2.45, 2.25, 0.6, 0.45), (0.35, 2.95, -0.5, 0.60), (-0.35, 2.75, 0.7, 0.42), (1.45, 2.50, 0.7, 0.40), (-1.05, 2.25, 0.9, 0.34)]
FLOWERS = [(-1.9, 5.0, 0.42), (-1.45, 5.6, 0.34), (-2.3, 5.9, 0.36), (1.7, 5.4, 0.40), (2.2, 5.0, 0.34), (1.25, 6.1, 0.30), (-0.6, 6.3, 0.30), (-3.6, 4.6, 0.4), (3.8, 5.0, 0.4), (-5.0, 5.2, 0.36), (5.2, 4.4, 0.4), (2.75, 6.2, 0.33), (-3.0, 3.2, 0.36), (6.6, 5.4, 0.4), (-6.8, 4.8, 0.4)]


def lie(x, z):
    k = np.clip(-(z + 3.2) / 0.12, 0, 1) * 0.75 + np.clip(-(z + 6.4) / 0.12, 0, 1) * 0.85 + np.clip(-(z + 9.8) / 0.12, 0, 1) * 0.95
    return k + 0.10 * rough(x * 0.7, z * 0.7, 2.0)


def parts(x, y, z):
    yield (y - lie(x, z)) * 0.6, EARTH
    w = box(x, y - 0.40, z + 3.1, 30, 0.46, 0.20, 0.05)
    w = np.minimum(w, np.minimum(box(x, y - 1.20, z + 6.3, 30, 0.50, 0.20, 0.05), box(x, y - 2.08, z + 9.7, 30, 0.55, 0.20, 0.05)))
    yield w + 0.05 * (rough(x * 4, y * 4, z * 4, 2) - 0.5), STONE
    d = None
    for a, b, r0, r1 in BRANCH:
        e = stick(x, y, z, a, b, r0, r1)
        d = e if d is None else melt(d, e, 0.08)
    yield (d + 0.05 * (rough(x * 5, y * 2, z * 5, 3) - 0.5)) * 0.8, BARK
    d = None
    for a, b, c, r in CLUMP:
        e = ball(x - a, y - b, z - c, r, r * 0.80, r * 0.9)
        d = e if d is None else np.minimum(d, e)
    d = d - 0.85 * (rough(x * 2.4, y * 2.4, z * 2.4, 3) - 0.46)
    for i, (a, b, c, r) in enumerate(((-3.6, 2.3, -4.6, 0.95), (3.9, 2.4, -4.8, 1.0), (-1.2, 3.1, -8.0, 0.9), (1.9, 3.2, -8.2, 0.95), (-5.6, 3.1, -8, 1.0), (6.0, 3.2, -8, 1.0), (-7.4, 2.3, -4.6, 1.0), (8.0, 2.3, -4.8, 1.0))):
        d = np.minimum(d, ball(x - a, y - b, z - c, r, r * 0.72, r) - 0.6 * (rough(x * 2 + i, y * 2, z * 2, 3) - 0.46))
    yield d * 0.55, BLOOM
    yield np.maximum(np.minimum(np.abs(np.hypot(x + 3.6, z + 4.6)), np.minimum(np.hypot(x - 3.9, z + 4.8), np.minimum(np.hypot(x + 1.2, z + 8), np.hypot(x - 1.9, z + 8.2)))) - 0.10, y - 3.0), BARK
    v, e = None, None
    for i, (a, b, h) in enumerate(FLOWERS):
        g = float(lie(np.array([a]), np.array([b]))[0])
        q = stick(x, y, z, (a, g - 0.05, b), (a, g + h, b), 0.015, 0.011)
        for j in range(3):
            q = np.minimum(q, stick(x, y, z, (a, g, b), (a + 0.18 * math.cos(j * 2.1 + i), g + 0.12, b + 0.14 * math.sin(j * 2.1 + i)), 0.016, 0.005))
        v = q if v is None else np.minimum(v, q)
        X, Y, Z = x - a, y - g - h, z - b
        Y, Z = spin(Y, Z, 45)
        r = np.hypot(X, Z)
        q = np.maximum(np.abs(Y - 0.9 * r * r) - 0.012, r - 0.14 * (0.80 + 0.20 * np.abs(np.cos(np.arctan2(Z, X) * 3)))) * 0.7
        e = q if e is None else np.minimum(e, q)
    yield v, STEM
    yield e, PETAL
    # the sapling in fresh earth, tied to a stake, and a watering can
    X, Z = x + 1.35, z - 3.6
    yield ball(X, y - 0.02, Z, 0.42, 0.14, 0.34) + 0.03 * (rough(x * 9, z * 9) - 0.5), CAN
    yield np.minimum(stick(X, y, Z, (0, 0, 0), (0.03, 0.85, 0), 0.025, 0.012), stick(X, y, Z, (0.16, 0, 0.02), (0.16, 0.72, 0.02), 0.022)), BARK
    d = None
    for j in range(9):
        a, h = j * 2.4, 0.34 + 0.062 * j
        e = ball(X - 0.02 - 0.12 * math.cos(a), y - h - 0.04, Z - 0.12 * math.sin(a), 0.105, 0.030, 0.055)
        d = e if d is None else np.minimum(d, e)
    yield d, LEAF
    X, Z = x + 0.52, z - 4.1
    can = np.maximum(tube(np.hypot(X, Z), y - 0.26, 0.17, 0.17, 0.01), -tube(np.hypot(X, Z), y - 0.40, 0.15, 0.10))
    can = np.minimum(can, np.minimum(stick(X, y, Z, (-0.15, 0.18, 0), (-0.42, 0.50, 0), 0.032, 0.022), stick(X, y, Z, (-0.42, 0.50, 0), (-0.47, 0.54, 0), 0.05, 0.065)))
    can = np.minimum(can, np.maximum(np.hypot(np.hypot(X - 0.08, y - 0.42) - 0.17, Z) - 0.016, 0.28 - y))
    yield can, 8


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#7A9A4A", "#D8C8A8", "#6A4E40", "#FFF4F4", "#5E8A40", "#E0283A", "#7ABA50", "#7A5236", "#4E8AA0")])[m].copy()
    e = m == EARTH
    g = rough(x * 1.1, z * 1.1, 6.0)
    blade = 0.70 + 0.55 * chance(np.floor(x * 26), np.floor(z * 11))
    base = np.where(e[:, None], mix(rgb("#6E9A44"), rgb("#A8B85A"), step(0.42, 0.66, g)) * blade[:, None], base)
    fallen = e & (chance(np.floor(x * 15), np.floor(z * 9), 3.0) < 0.20 * np.exp(-((x - 0.4) / 2.6) ** 2 - ((z - 0.3) / 2.4) ** 2) * 2)
    base = np.where(fallen[:, None], rgb("#FFE4EC"), base)
    small = e & (chance(np.floor(x * 12), np.floor(z * 8), 5.0) < 0.018)
    base = np.where(small[:, None], np.where((chance(np.floor(x * 12), np.floor(z * 8), 8.0) < 0.5)[:, None], rgb("#F4D84A"), rgb("#FFFFFF")), base)
    s = m == STONE
    i = np.floor(y / 0.20 + 0.3 * rough(x * 1.5, y * 2))
    a = x / 0.46 + 0.5 * (i % 2) + 0.7 * chance(i, 1.0)
    joint = np.abs(np.modf(np.abs(a + 90))[0] - 0.5) > 0.44
    base = np.where(s[:, None], base * (0.66 + 0.45 * chance(np.floor(a), i))[:, None] * np.where(joint, 0.6, 1)[:, None], base)
    base = np.where((m == BARK)[:, None], base * (0.55 + 0.9 * rough(x * 14, y * 3, z * 14, 3))[:, None], base)
    b = m == BLOOM
    c = chance(np.floor(x * 13), np.floor(y * 13), np.floor(z * 13))
    col = np.where((c < 0.42)[:, None], rgb("#FFFAFA"), np.where((c < 0.84)[:, None], rgb("#FFDCE8"), np.where((c < 0.95)[:, None], rgb("#F8A8C4"), rgb("#D8487A"))))
    base = np.where(b[:, None], col, base)
    for a, c_, h in FLOWERS:
        g = float(lie(np.array([a]), np.array([c_]))[0])
        r = np.sqrt((x - a) ** 2 + (y - g - h) ** 2 + (z - c_) ** 2)
        base = np.where(((m == PETAL) & (r < 0.040))[:, None], rgb("#241820"), np.where(((m == PETAL) & (r >= 0.040) & (r < 0.060))[:, None], rgb("#F8E0E0"), base))
    return dict(base=base, thin=b * 0.5 + (m == PETAL) * 0.5 + (m == LEAF) * 0.4, metal=(m == 8) * 0.4)


sky = fade([(0, "#FFF2E0"), (0.15, "#D4ECF4"), (0.45, "#86C4E8"), (1, "#4C9AD4")])
scene = Scene(parts, surface, [((-24, -0.1, -12), (24, 3.0, 13)), ((-2.9, 0, -1.4), (3.2, 4.8, 1.8)), ((-9, 1.0, -9.6), (9.4, 4.4, -3.4))], sky, sun=(-0.52, 0.60, 0.55), warm="#FFE8C4", bright=1.25, cool="#94B4E8", dim=0.68)


def back(o, d):
    x, y, ok = far_away(d)
    a = ok & (y < 9 + 6 * rough(x * 0.05, 3.0))
    b = ok & (y < 6 + 5 * rough(x * 0.07, 7.0))
    f = np.floor(y / 1.1)
    return layer([(rgb("#A8C4C8"), a), (mix(rgb("#8AAE86"), rgb("#B8C08A"), (f % 2) * 0.6) * (0.85 + 0.3 * rough(x * 0.6, y * 0.9))[:, None], b)])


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

cloud = []
xx, yy = np.meshgrid(np.arange(216), np.arange(40))
f = xx / 216 * 2 * np.pi
v = rough(np.cos(f) * 1.3 + 5, np.sin(f) * 1.3 + yy / 12.0, 4.0, 5) - 0.30 * (np.abs(yy - 22) / 20.0) ** 2 + np.tile(BAYER, (11, 55))[:40, :216] * 0.05
cloud.append(pixels(["".join("#" if q > 0.58 else "x" if q > 0.52 else "." for q in r) for r in v], {"x": "#D8ECF6", "#": "#FFFFFF"}, 5 / 3, 0.12, shot.at, (0.21, -300.2), tile=True, alpha=0.8, moves=[move("x", 24, 0, 360, ease="line")]))
write(__file__, [*cloud, *layers, *blow(16, ("#FFFFFF", "#FFD0E0", "#FFE8F0"), -230, 60, fall_=70), shot.under("#7A9A4A")], ["#4490CC", "#80C0E6", "#CCE8F2", "#FFF2E0"], [0, 0.34, 0.56, 0.68], L, still=3)
