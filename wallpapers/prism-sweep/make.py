"""Writes live.json: a gray valley at night; the stone on its hill sends out a beam that turns and paints everything it touches. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 12
CELL, AT = 2.4, (0.5, 0.70)
WIDE, UP, DOWN, SCALE = 338, 116, 98, 17.0
EYE = (0, 5.2, 24)
GRASS, TRUNK, LEAF, WALL_, ROOF, STONE, PATH_, FLOWER = range(8)
stone = Stone((0.0, 4.55, 0.0), 3.1, 0, 0, 0.17)
TREES = [(-7.5, -4, 1.5, 0), (-9.6, -2, 1.7, 1), (-5.6, -8, 1.4, 2), (6.4, -6, 1.5, 1), (8.6, -3, 1.8, 0), (11.5, -7, 1.7, 2), (-12.5, -6, 1.8, 1), (-3.4, -12, 1.4, 0), (4.0, -13, 1.5, 2), (14.6, -3, 1.7, 1), (-15.6, -2, 1.8, 0), (9.2, 5.5, 1.2, 2), (-9.4, 6.0, 1.25, 0), (17.5, -8, 1.8, 0), (-18, -8, 1.7, 2)]
HOMES = [(-4.7, 1.6, 0), (5.2, 0.6, 1), (3.6, 5.2, 2), (-12.0, 2.5, 1), (12.4, 1.5, 0)]


def land(x, z):
    hill = 2.75 * np.exp(-(x * x + z * z * 0.8) / 9.0)
    return hill + 1.1 * np.sin(x * 0.33 + 1) * np.cos(z * 0.24) * np.clip((-z + 6) / 10, 0.15, 1.5) + 2.6 * np.clip((-z - 9) / 12, 0, 1) * (0.7 + 0.5 * np.sin(x * 0.21 + 0.5)) + 0.10 * rough(x * 1.6, z * 1.6)


def parts(x, y, z):
    yield (y - land(x, z)) * 0.68, GRASS
    t, l = None, None
    for i, (a, b, s, _) in enumerate(TREES):
        g = float(land(np.array(a), np.array(b)))
        e = np.maximum(np.hypot(x - a, z - b) - 0.16 * s, np.abs(y - g - 0.6 * s) - 0.8 * s)
        t = e if t is None else np.minimum(t, e)
        near_ = np.maximum(np.sqrt((x - a) ** 2 + (y - g - 1.9 * s) ** 2 + (z - b) ** 2) - 1.55 * s, 0.25)
        w = near_ < 0.5
        e = near_.copy()
        if w.any():
            v = None
            for j in range(5):
                q = j * 1.2566 + i
                f = ball(x[w] - a - 0.55 * s * math.cos(q), y[w] - g - (1.7 + 0.25 * (j % 2)) * s, z[w] - b - 0.55 * s * math.sin(q), 0.68 * s)
                v = f if v is None else np.minimum(v, f)
            v = np.minimum(v, ball(x[w] - a, y[w] - g - 2.35 * s, z[w] - b, 0.72 * s))
            e[w] = v + 0.16 * (rough(x[w] * 3, y[w] * 3, z[w] * 3, 3) - 0.5)
        l = e if l is None else np.minimum(l, e)
    yield t, TRUNK
    yield l * 0.85, LEAF
    w, r = None, None
    for a, b, k in HOMES:
        g = float(land(np.array(a), np.array(b)))
        X, Y, Z = x - a, y - g, z - b
        X, Z = spin(X, Z, (18, -20, 8)[k])
        e = np.minimum(box(X, Y - 0.6, Z, 0.95, 0.75, 0.75), box(X - 0.55, Y - 2.1, Z, 0.16, 0.6, 0.16))
        w = e if w is None else np.minimum(w, e)
        e = np.maximum(np.maximum((Y - 2.15) * 0.75 + np.abs(Z) * 0.66, 1.25 - Y), np.abs(X) - 1.10)
        r = e if r is None else np.minimum(r, e)
    yield w, WALL_
    yield r, ROOF
    yield stone.dist(x, y, z), STONE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5CC048", "#8A5A38", "#3EA84A", "#FFE8C8", "#E8503A", "#FFFFFF", "#E8C890", "#FF6AA0")])[m].copy()
    g = m == GRASS
    field = np.floor(x / 4.5 + 0.35 * np.sin(z * 0.3)) + 3 * np.floor(z / 5.0)
    pal = np.stack([rgb(c) for c in ("#6CCB4A", "#F4D040", "#4EB85A", "#B86AE0", "#8AD850")])
    c = pal[(chance(field, 1.0) * 5).astype(int) % 5]
    rowed = 0.82 + 0.26 * (np.modf(np.abs(x * 1.7 + 0.4 * np.sin(z) + 90))[0] < 0.55)
    flat = (z < -3) | (np.abs(x) > 6)
    base = np.where((g & flat)[:, None], c * rowed[:, None], base)
    base = np.where(g[:, None], base * (0.72 + 0.5 * rough(x * 3, z * 3, 1.0) + 0.12 * chance(np.floor(x * 9), np.floor(z * 6)))[:, None], base)
    way = g & (np.abs(x - 1.2 * np.sin(z * 0.5) - 0.2 * z * 0.3) < 0.42 + 0.03 * np.clip(z, 0, 9)) & (z > -1)
    base = np.where(way[:, None], rgb("#F0CC90") * (0.8 + 0.3 * rough(x * 5, z * 5))[:, None], base)
    bloom = g & ~way & (z > 3) & (chance(np.floor(x * 4.5), np.floor(z * 3)) < 0.16)
    base = np.where(bloom[:, None], np.stack([rgb("#FF5A8A"), rgb("#FFE040"), rgb("#FFFFFF"), rgb("#7A6AFF")])[(chance(np.floor(x * 4.5), np.floor(z * 3), 7.0) * 4).astype(int) % 4], base)
    l = m == LEAF
    kind = np.zeros(len(x), int)
    for a, b, s, k in TREES:
        kind = np.where(np.hypot(x - a, z - b) < 1.7 * s, k, kind)
    base = np.where(l[:, None], np.stack([rgb("#3EAA4C"), rgb("#FF8A2A"), rgb("#FF7AB0")])[kind] * (0.7 + 0.6 * rough(x * 5, y * 5, z * 5, 2))[:, None], base)
    h = m == WALL_
    lit = np.zeros(len(x), bool)
    for a, b, k in HOMES:
        gy = float(land(np.array(a), np.array(b)))
        X, Z = spin(x - a, z - b, (18, -20, 8)[k])
        lit |= h & (np.abs(np.abs(X) - 0.45) < 0.17) & (np.abs(y - gy - 0.85) < 0.20) & (Z > 0.70)
    base = np.where(lit[:, None], rgb("#FFD870"), base)
    r = m == ROOF
    base = np.where(r[:, None], np.where((np.floor(x / 6) % 2 == 0)[:, None], rgb("#E8503A"), rgb("#3A78E0")) * (0.75 + 0.35 * (np.modf(np.abs(y * 5))[0] < 0.6))[:, None], base)
    emit = np.where((m == STONE)[:, None], stone.look(p, n, 1.1), np.where(lit[:, None], rgb("#FFD870") * 1.2, 0))
    return dict(base=base, emit=emit, thin=l * 0.35)


sky = fade([(0, "#BEE4FF"), (0.5, "#5AA8F0"), (1, "#3A78D8")])
scene = Scene(parts, surface, [((-26, -1.6, -24), (26, 7.2, 14))], sky, sun=(-0.45, 0.62, 0.55), warm="#FFEBC0", bright=1.3, cool="#90B0F0", dim=0.75, airy=(STONE,))


def back(o, d):
    x, y, ok = far_away(d)
    a = ok & (y < 7 + 9 * rough(x * 0.05, 2.0, times=5))
    return layer([(rgb("#8A9AE0") * (0.8 + 0.4 * rough(x * 0.25, y * 0.4))[:, None], a), (rgb("#6AB8A0") * (0.8 + 0.4 * rough(x * 0.5, y * 0.8))[:, None], ok & (y < 2 + 7 * rough(x * 0.09, 6.0)))])


hold = (0.5, UP / (UP + DOWN))
pic, cover, _ = scene.picture(WIDE, UP + DOWN, EYE, (0, 4.55, 0), SCALE, hold, 3, back)
mask = cover > 0.5
gray = (pic * np.array([0.3, 0.55, 0.15])).sum(-1, keepdims=True)
night = np.clip(gray * 0.62, 0, 1) * np.array([0.66, 0.74, 1.0]) + np.array([0.015, 0.02, 0.05])
X, Y = np.meshgrid(np.arange(WIDE) + 0.5 - WIDE / 2, UP - np.arange(UP + DOWN) - 0.5)
own = tri(X / SCALE / (3.1 / 1.2), Y / SCALE / (3.1 / 1.2)) < 0.03
night = np.where(own[..., None], pic, night)
sheet = Sheet([(pic, mask), (night, mask)], 90, keep=("#FFFFFF",))
dark = sheet.cut(sheet.rows(night, mask, 0.03), CELL, 0.3, AT, (0, 0), hold)
# ---- the colored valley in slices, like a cake around the stone: each comes when the beam does and pales behind it
CUTS = 18
angle = np.degrees(np.arctan2(Y, X)) % 360
rows_ = sheet.rows(pic, mask & ~own, 0.03)
painted = []
for i in range(CUTS):
    a = i * 360 / CUTS
    on = (angle >= a) & (angle < a + 360 / CUTS)
    part = ["".join(c if k else "." for c, k in zip(r, q)) for r, q in zip(rows_, wider(on))]
    at_ = ((90 - a - 180 / CUTS) % 360) / 360                    # the beam starts at the top and goes to the right
    painted += sheet.cut(part, CELL, 0.31, AT, (0, 0), hold, most=400, lap=0, moves=[move("alpha", L, (0, 0), (0.035, 1), (0.52, 1), (0.93, 0), (1, 0), phase=(-at_ + 0.022) % 1)])
# ---- the beam: seven thin rays and a white one
beam = []
turn = move("turn", L, 0, 360, ease="line")
for i, c in enumerate(("#FF3A4C", "#FF8420", "#FFE02A", "#2FDB62", "#1FC6FF", "#2C66FF", "#9C3CFF")):
    for long, al in ((250, 0.24), (185, 0.20)):
        beam.append(path(ray(90 + 9.6 - i * 3.2, long, long * 0.068, 34), c, 0.6, AT, alpha=al, moves=[turn]))
beam.append(path(ray(90, 225, 12, 30), "#FFFFFF", 0.6, AT, alpha=0.42, moves=[turn]))
fairy = []
for i in range(8):
    t = i / 8
    r = 120 + 50 * float(chance(i, 2.0))
    fairy.append(pixels([".x.", "xxx", ".x."], {"x": "#FFFFFF"}, CELL * 0.7, 0.7, AT, (round(r * math.cos(math.radians(90 - t * 360)), 1), round(-r * math.sin(math.radians(90 - t * 360)) * 0.85, 1)), moves=[move("alpha", L, (0, 0), (0.02, 1), (0.10, 0), (0.13, 0.7), (0.2, 0), (1, 0), phase=(-t) % 1)]))
write(__file__, [*stars(80, 4, 0.5), *dark, *painted, *beam, *fairy, path(rect(-2000, DOWN * CELL - 2, 4000, 2000), "#1C2434", 0.3, AT)], ["#0A0E22", "#141C3C", "#26305A", "#26305A"], [0, 0.36, 0.55, 1], L, still=5)
