"""Writes live.json: Easter: white lilies and painted eggs in the grass, a village church as the sun rises. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.93), (0, 1.25, 5), 0, 130, 300, 62)
GRASS, WALL, ROOF, STONE, PETAL, HEART, GOLD, STEM, EGG, GLASS, BUSH = range(11)          # metres
# where the lilies stand: foot, height, flowers (sideways, up, size)
PLANTS = [(-0.62, -0.35, 0.86, ((-0.35, 0.05, 1.0), (0.75, -0.05, 0.95), (0.1, 0.55, 0.85))), (0.66, -0.15, 0.78, ((-0.7, 0.0, 1.0), (0.4, 0.10, 1.0))), (0.42, -1.2, 0.80, ((0.5, 0.1, 0.95), (-0.5, 0.2, 0.9))), (-1.35, -0.6, 0.80, ((0.4, 0.0, 1.0), (-0.6, 0.1, 0.9))), (1.45, -0.7, 0.88, ((-0.4, 0.05, 1.0), (0.6, 0.1, 0.9)))]
EGGS = [(-0.24, -1.25, 0.115, 14, 0), (0.02, -1.05, 0.12, -10, 1), (0.22, -1.42, 0.11, 24, 2), (-0.05, -1.62, 0.105, 70, 3), (-0.92, -1.5, 0.11, -20, 4), (1.02, -1.6, 0.11, 12, 1)]
CZ, CX = -29.0, 1.0


def land(x, z):
    return 0.10 * np.sin(x * 0.5 + 1) * np.clip(-z / 6, 0, 1) + 0.055 * np.clip(-z - 3, 0, 40) * (1 - np.clip(-z - 3, 0, 40) / 90)


def parts(x, y, z):
    yield (y - land(x, z) - 0.05 * (rough(x * 3, z * 3, 1.0, 2) - 0.5)) * 0.7, GRASS
    far = z < -12
    if far.any():
        # the church: a nave, a tower with a pointed roof, a small choir
        X, Z = x - CX, z - CZ
        Y = y - land(np.float32(CX), np.float32(CZ))
        big = np.where(far, 0, 9.0)
        yield box(X - 1.5, Y - 0.9, Z, 1.9, 1.3, 1.15) + big, WALL
        slope = np.maximum(np.abs(Z) * 0.72 + (Y - 3.35) * 0.72, np.maximum(np.abs(X - 1.5) - 2.02, 2.08 - Y))
        yield slope + big, ROOF
        yield box(X + 0.95, Y - 1.8, Z, 0.80, 2.4, 0.80) + big, WALL
        yield box(X + 0.95, Y - 4.2, Z, 0.90, 0.07, 0.90) + big, STONE
        q = np.maximum(np.abs(X + 0.95), np.abs(Z))
        yield np.maximum((q - (6.25 - Y) * 0.44) * 0.90, 4.25 - Y) + big, ROOF
        yield np.minimum(box(X + 0.95, Y - 6.62, Z, 0.05, 0.50, 0.05), box(X + 0.95, Y - 6.80, Z, 0.27, 0.05, 0.05)) + big, GOLD
        k = np.clip(np.round((X - 1.6) / 1.0), -1, 1)
        yield np.maximum(np.maximum(np.abs(X - 1.6 - k) - 0.2, np.abs(Y - 1.25) - 0.5), np.abs(Z - 1.15) - 0.03) + big, GLASS
        yield np.maximum(np.maximum(np.abs(X + 0.95) - 0.30, np.abs(Y - 0.2) - 0.75), np.abs(Z - 0.80) - 0.03) + big, STONE
        yield np.maximum(np.hypot(X + 0.95, Y - 2.2) - 0.24, np.abs(Z - 0.80) - 0.03) + big, GLASS
        yield np.maximum(np.maximum(np.abs(X + 0.95) - 0.24, np.abs(Y - 3.45) - 0.38), np.abs(Z - 0.80) - 0.03) + big, STONE
        # round trees beside it
        for bx, bz, r in ((-4.2, 0.5, 1.5), (5.4, 0.4, 1.7), (-7.8, -1, 1.9), (9.0, -1, 1.6), (-11.5, 0, 1.6), (13, 0, 2.0)):
            yield (ball(X - bx, Y - r * 0.85, Z - bz, r, r * 1.1, r) + 0.5 * (rough(x * 1.7, y * 1.7, z * 1.7, 3) - 0.5)) * 0.6 + big, BUSH
    near = np.where(z > -3, 0, 5.0)
    d = g = h = s = None
    for px, pz, tall, flowers in PLANTS:
        foot = land(np.float32(px), np.float32(pz))
        far_ = np.maximum(np.maximum(np.abs(x - px) - 0.42, np.abs(z - pz) - 0.42), np.maximum(y - foot - tall - 0.34, -0.1))
        at_ = np.where(far_ < 0.06)[0]
        gap = np.maximum(far_, 0.05)                             # from farther away, the room it stands in will do
        d, g, h, s = (np.full_like(x, 9) if q is None else q for q in (d, g, h, s))
        s = np.minimum(s, np.where(far_ < 0.06, 9, gap))
        if not len(at_):
            continue
        all_, (u, y_, w) = (d, g, h, s), (x[at_] - px, y[at_], z[at_] - pz)
        d = g = h = None
        whole, y = y, y_
        v = stick(u, y, w, (0, foot, 0), (0.0, foot + tall * 0.86, 0), 0.013, 0.010)
        for k in range(15):                                      # leaves all the way up, bent outward
            a = k * 2.4
            up = foot + 0.06 + tall * 0.75 * k / 15
            long = 0.20 - 0.006 * k
            c, e = math.cos(a), math.sin(a)
            m = (c * long * 0.6, up + 0.09, e * long * 0.6)
            v = np.minimum(v, np.minimum(stick(u, y, w, (0, up, 0), m, 0.009, 0.017), stick(u, y, w, m, (c * long * 1.15, up + 0.085, e * long * 1.15), 0.017, 0.002)))
        for yaw, pitch, size in flowers:
            f = 0.21 * size
            ax = V(math.sin(yaw), math.sin(pitch) * 0.7 + 0.05, math.cos(yaw))
            ax /= np.linalg.norm(ax)
            root = (float(ax[0]) * 0.05, foot + tall * 0.90 + pitch * 0.12, float(ax[2]) * 0.05)
            v = np.minimum(v, stick(u, y, w, (0, foot + tall * 0.82, 0), root, 0.010, 0.012))
            q = np.stack([u - root[0], y - root[1], w - root[2]], -1)
            t = q @ ax
            sx = np.cross(V(0, 1, 0), ax)
            sx /= np.linalg.norm(sx)
            sy = np.cross(ax, sx)
            a_, b_ = q @ sx, q @ sy
            r, ang = np.hypot(a_, b_) / f, np.arctan2(b_, a_) + 0.3
            t = t / f
            w6 = 6.28319 / 6
            i = np.round(ang / w6)
            off = np.abs(ang - i * w6) * r
            shape = 1.05 * np.sqrt(np.clip((r - 0.06) / 0.34, 0, 1)) - 1.5 * np.clip(r - 0.40, 0, 1) ** 2 - 0.04 * (i % 2) + 1.2 * off * off
            half = np.where(r < 0.30, 9, 0.21 * np.sqrt(np.clip(1 - ((r - 0.38) / 0.42) ** 2, 0, 1)))
            e = np.maximum(np.maximum(np.abs(t - shape) * np.where(r < 0.36, 0.30, 0.65) - 0.016, (off - half) * 0.7), np.maximum(r - 0.80, 0.05 - r)) * f * 0.75
            d = e if d is None else np.minimum(d, e)
            e = stick(a_ / f, b_ / f, t, (0, 0, 0.2), (0.02, -0.04, 1.12), 0.022, 0.03) * f
            g = e if g is None else np.minimum(g, e)
            c, n_ = np.cos(i * w6 - 0.3 + 0.5), np.sin(i * w6 - 0.3 + 0.5)
            e = ball(a_ / f - 0.14 * c, b_ / f - 0.14 * n_, t - 0.96, 0.05, 0.05, 0.035) * f
            h = e if h is None else np.minimum(h, e)
        y = whole
        for full, one in zip(all_, (d, g, h, v)):
            full[at_] = np.minimum(full[at_], one)
        d, g, h, s = all_
    if d is not None:
        yield d + near, PETAL
        yield np.minimum(g, 9) + near, STEM
        yield h + near, HEART
        yield s * 0.9 + near, STEM
    for ex, ez, r, tilt, _ in EGGS:
        u, v = spin(x - ex, y - land(np.float32(ex), np.float32(ez)) - r * 1.0, tilt)
        yield ball(u, v / (1.28 + 0.12 * np.clip(v / r, -1, 1)), z - ez, r) * 0.8, EGG


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5FA83E", "#FBF4E8", "#A8503A", "#B8A490", "#FFFFFF", "#F2B02A", "#F0C24A", "#5C9A3A", "#FFFFFF", "#38507A", "#4E8A3C")])[m].copy()
    g = m == GRASS
    depth = np.clip(-z, 0.3, 40)
    fine = chance(np.floor(x * 46 / depth ** 0.55), np.floor(z * 9 / depth ** 0.55))
    c = mix(rgb("#2F6E2A"), rgb("#A6CF58"), np.clip(rough(x * 1.4, z * 0.9, 2.0) * 0.9 + (fine - 0.5) * 0.45, 0, 1))
    way = np.abs(x - 0.10 - CX * np.clip(-z / 24, 0, 1) - 0.55 * np.sin(z * 0.33)) < 0.42
    path_ = way & (z < -3.0 - 2.2 * rough(x * 5, z * 3, 4.0))
    c = np.where(path_[:, None], mix(rgb("#C8A878"), rgb("#F0DCB4"), rough(x * 6, z * 6)), c)
    i, j = np.floor(x * 7), np.floor(z * 4)
    fx, fz = x * 7 - i - 0.5, z * 4 - j - 0.5
    flower = g & ~path_ & (z < -1.9) & (chance(i, j) > 0.82) & (np.hypot(fx, fz) < 0.26)
    c = np.where(flower[:, None], np.stack([rgb(v) for v in ("#FFFFFF", "#FFD84A", "#FFB6D0", "#C8A8F0")])[(chance(i, j, 3) * 4).astype(int) % 4], c)
    base = np.where(g[:, None], c, base)
    base = np.where((m == ROOF)[:, None], base * (0.75 + 0.35 * (np.modf(np.abs(y) * 5.5)[0] > 0.3))[:, None], base)
    base = np.where((m == WALL)[:, None], base * (0.90 + 0.14 * rough(x * 3, y * 3, z))[:, None], base)
    base = np.where((m == BUSH)[:, None], base * (0.45 + 1.1 * rough(x * 4, y * 4, z * 4))[:, None], base)
    e = m == EGG
    for ex, ez, r, tilt, k in EGGS:
        on = e & (np.hypot(x - ex, z - ez) < r * 1.7)
        u, v = spin(x - ex, y - land(np.float32(ex), np.float32(ez)) - r, tilt)
        v, a = v / r, np.arctan2(z - ez, u)
        lo, hi = (("#E8486A", "#FFF2DC"), ("#3E8AD0", "#FFE27A"), ("#F2A82E", "#FFFFFF"), ("#7A5AC0", "#FFD0E4"), ("#3EA07A", "#FFF2DC"))[k]
        band = (np.abs(np.abs(v) - 0.42) < 0.06) | (np.abs(v - 0.16 * np.sign(np.sin(a * 9)) * np.abs(np.modf(np.abs(a) * 9 / 3.14159)[0] - 0.5)) < 0.07) | (np.hypot(np.abs(np.modf(np.abs(a) * 1.6)[0] - 0.5) * 0.7, np.abs(v) - 0.72) < 0.10)
        base = np.where(on[:, None], np.where(band[:, None], rgb(hi), rgb(lo)), base)
    q = m == PETAL
    return dict(base=base, metal=(m == GOLD) * 0.8, gloss=e * 0.7 + (m == GLASS) * 0.8, thin=np.isin(m, (PETAL, STEM, GRASS)) * np.where(q, 1.0, 0.5), size=np.where(z < -12, 1.0, 0.35).mean())


sky = fade([(0, "#FFE0A0"), (0.10, "#FFC49A"), (0.26, "#C8B4DC"), (0.55, "#7FA8E0"), (1, "#4A7AC8")])


def view(o, d):
    x, y, ok = far_away(d)
    sun_ = ok & (np.hypot(x + 9, y - 10.5) < 3.0)
    out_ = [(rgb("#FFF8D8") * 1.8, sun_)]
    for k, (h, s, c) in enumerate(((11, 0.04, "#A8A8D0"), (8.6, 0.05, "#8FB0A8"), (6.6, 0.07, "#86B070"))):
        top = h * (0.62 + 0.5 * rough(x * s + k * 7, k * 3.0, times=3))
        out_.append((mix(rgb(c) * 0.75, rgb(c) * 1.05, rough(x * 0.6, y * 1.8, k)), ok & (y > -40) & (y < top)))
    return layer(out_)


scene = Scene(parts, surface, [((-9, -0.2, -9), (9, 1.25, 1.2)), ((-28, 0, -37), (28, 2.5, -8.9)), ((-16, 0.5, -32), (18, 9.6, -26))], sky, sun=(-0.40, 0.42, 0.45), warm="#FFE4B0", bright=1.25, cool="#A8B8F0", dim=0.62)
pic, cover, _ = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#FFF8D8", "#F2B02A", "#E8486A", "#3E8AD0"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
u, v = shot.spot(-0.09 * 60, 1.25 + 0.105 * 60, -55)
light = halo(shot.at, [(-9 / 100 * 5 * 130 * 5 / 3, -(1.25 + 10.5 / 100 * 5) * 130 * 5 / 3, 150)], "#FFE9A8", 0.34, every=12, depth=0.31, levels=5)
# ---- two butterflies
WING = [["ww...ww", "www.www", ".wwbww.", "..wbw..", ".ww.ww."], [".......", ".ww.ww.", ".wwbww.", "..wbw..", "..w.w.."], [".......", "..w.w..", "..wbw..", "..wbw..", "..w.w.."], [".......", ".ww.ww.", ".wwbww.", "..wbw..", "..w.w.."]]
flies = []
for c, x0, y0, p in (("#FFD84A", 20, -190, 0.0), ("#8AC0FF", -70, -250, 0.45)):
    flies += frames(WING, {"w": c, "b": "#4A3A2E"}, shot.cell, 0.5, 0.5, shot.at, (x0, y0), phase=p, moves=[move("x", 12, 0, 34, 10, -30, 0, phase=p), move("y", 8, 0, -16, 6, 14, 0, phase=p)])
write(__file__, [*layers, *light, *flies, shot.under("#2F6E2A", 0.3)], ["#4A7AC8", "#7FA8E0", "#C8B4DC", "#FFC49A", "#FFE0A0"], [0, 0.22, 0.40, 0.52, 0.62], L, still=2)
