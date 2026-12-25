"""Writes live.json: Maha Shivaratri: a trident with its small drum on the steps by the Ganges, lamps on leaves, the snow mountain and a thin moon. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.74), (0, 2.0, 14), 0, 42, 204, 145)
STEP, IRON, DRUM, SKIN, CLOTH, LEAFY, FLAME, BEAD, BOWL, BRASS = range(10)
FLOATS = [(-1.55, 2.4), (1.35, 1.7), (-0.5, 0.9), (1.75, 4.0), (-2.3, 0.2), (0.6, -0.9), (2.7, -0.4), (-1.6, -2.2), (1.7, -2.8), (-3.6, 2.6), (4.1, 2.2), (-0.3, -4.2)]
TX, TZ = 0.0, 5.0
HIGH = 2.95


def parts(x, y, z):
    # steps that go down into the river
    d = None
    for k in range(4):
        e = box(x, y - 0.24 + k * 0.16 + 0.35, z - 6.4 + k * 0.42 - 0.1, 30, 0.35, 1.30, 0.015)
        d = e if d is None else np.minimum(d, e)
    yield np.minimum(d, box(x, y + 0.11, z - 9.45, 30, 0.35, 3.2, 0.015)), STEP
    X, Z = x - TX, z - TZ
    g = 0.10
    s = np.abs(X)
    Y = y - HIGH + 0.95
    q = np.hypot(X, Z)
    e = np.maximum(q - 0.036, np.abs(y - HIGH * 0.5 + 0.2) - HIGH * 0.5 + 0.1)
    e = np.minimum(e, turned(q, y - g, [(0, 0.30), (0.06, 0.31), (0.10, 0.20), (0.20, 0.10), (0.30, 0.05)]))
    e = np.minimum(e, turned(q, Y, [(-0.08, 0.04), (-0.04, 0.075), (0.02, 0.05), (0.06, 0.08), (0.10, 0.045)]))
    # three blades: the outer ones curve out and up
    flat = np.abs(Z) - 0.030
    blade = lambda u, v, w, h: np.maximum(np.maximum(np.abs(u) - w * np.clip(np.minimum((h - v) / (h * 0.42), 0.45 + 0.55 * v / h), 0, 1), -v), v - h)
    e = np.minimum(e, np.maximum(blade(X, Y - 0.08, 0.105, 0.92), flat + 0.10 * s) * 0.6)
    way = 0.08 + 0.32 * np.sin(np.clip((Y - 0.06) / 0.34, 0, 1) * 1.5708)
    t = np.clip((Y - 0.06) / 0.34, 0, 1)
    curve = np.maximum(np.abs(np.hypot(s - 0.06, (Y - 0.40)) - 0.34) - 0.036, np.maximum(Y - 0.40, 0.02 - s))
    e = np.minimum(e, np.maximum(curve, flat) * 0.8)
    e = np.minimum(e, np.maximum(blade(s - 0.40 + 0.05 * np.clip(Y - 0.40, 0, 1), Y - 0.36, 0.085, 0.56), flat + 0.10 * np.abs(s - 0.4)) * 0.6)
    yield e, IRON
    # the small two-headed drum, tied to the shaft
    U, V_, W_ = X - 0.13, y - HIGH + 1.30, Z - 0.08
    U, V_ = spin(U, V_, 70)
    r = np.hypot(U, W_)
    yield np.maximum(r - 0.052 - 0.115 * np.clip(np.abs(V_) / 0.17, 0, 1) ** 0.9, np.abs(V_) - 0.17), DRUM
    e = np.maximum(np.abs(r - 0.160) - 0.016, np.abs(np.abs(V_) - 0.17) - 0.018)
    e = np.minimum(e, np.maximum(r - 0.155, np.abs(np.abs(V_) - 0.172) - 0.010))
    yield e, SKIN
    # saffron cloth, knotted under the drum; prayer beads
    a = HIGH - 1.56
    wave = 0.05 * np.sin(y * 7 + X * 3)
    e = ball(X, y - a, Z, 0.085, 0.065, 0.085)
    e = np.minimum(e, np.maximum(np.maximum(np.abs(X - 0.10 - (a - y) * 0.30 - wave) - 0.045 - 0.10 * np.clip(a - y, 0, 1), np.abs(Z - 0.05 - 0.03 * np.sin(X * 28)) - 0.014), np.maximum(y - a, a - 0.72 - y)) * 0.6)
    e = np.minimum(e, np.maximum(np.maximum(np.abs(X + 0.07 + (a - y) * 0.22 + wave) - 0.040 - 0.08 * np.clip(a - y, 0, 1), np.abs(Z - 0.03 - 0.03 * np.sin(X * 28)) - 0.014), np.maximum(y - a, a - 0.55 - y)) * 0.6)
    yield e, CLOTH
    # on the step: a brass pot of river water, a dish of bilva leaves
    q = np.hypot(x + 0.95, z - 5.3)
    yield turned(q, y - 0.24, [(0, 0.12), (0.04, 0.14), (0.12, 0.23), (0.24, 0.22), (0.31, 0.11), (0.37, 0.10), (0.41, 0.16), (0.43, 0.165)]), BRASS
    q = np.hypot(x - 0.95, z - 5.4)
    yield np.maximum(turned(q, y - 0.24, [(0, 0.20), (0.02, 0.24), (0.05, 0.30), (0.06, 0.30)]), -np.maximum(q - 0.27, 0.27 - y)), BRASS
    d = None
    for i in range(6):
        ax, az, turn = 0.95 + 0.14 * math.cos(i * 2.4), 5.4 + 0.13 * math.sin(i * 2.4), i * 67
        for k in (-58, 0, 58):
            A, B = spin(x - ax, z - az, turn + k)
            e = ball(A - 0.075, y - 0.315 - 0.012 * i, B, 0.085, 0.012, 0.040)
            d = e if d is None else np.minimum(d, e)
    # lamps on leaf boats
    c, l = None, d
    for i, (a, b) in enumerate(FLOATS):
        q, t = np.hypot(x - a, z - b), np.arctan2(z - b, x - a)
        e = np.maximum(np.abs(y - 0.035 - 0.5 * q * q) - 0.016, q - 0.33 * (0.86 + 0.14 * np.cos(t * 7))) * 0.7
        l = np.minimum(l, e)
        e = np.maximum(turned(q, y - 0.03, [(0, 0.07), (0.03, 0.11), (0.08, 0.125), (0.09, 0.125)]), -np.maximum(q - 0.10, 0.09 - y))
        c = e if c is None else np.minimum(c, e)
        f = None
    yield l, LEAFY
    yield c, BOWL
    d = None
    for i, (a, b) in enumerate(FLOATS):
        for k in range(4):
            g = k * 1.57 + i
            e = ball(x - a - 0.20 * math.cos(g), y - 0.085, z - b - 0.20 * math.sin(g), 0.060, 0.045, 0.060) - 0.012 * np.sin(x * 60) * np.sin(z * 60)
            d = e if d is None else np.minimum(d, e)
    yield d, BEAD


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A88A86", "#FFD070", "#A84A2A", "#F4E8D0", "#FF8A20", "#4E9A4A", "#FFC060", "#FF9A20", "#C8683C", "#E8B048")])[m].copy()
    s = m == STEP
    a = x / 1.25 + 0.5 * (np.floor(z / 0.42) % 2)
    joint = np.abs(np.modf(np.abs(a + 40))[0] - 0.5) > 0.485
    base = np.where(s[:, None], base * (0.74 + 0.30 * chance(np.floor(a), np.floor(z / 0.42)) + 0.22 * rough(x * 4, z * 4, y * 4))[:, None] * np.where(joint, 0.6, 1)[:, None], base)
    base = np.where((s & (y < 0.06))[:, None], base * np.array([0.62, 0.74, 0.66]), base)
    fallen = s & (n[:, 1] > 0.6) & (chance(np.floor(x * 11), np.floor(z * 9), 6.0) < 0.05)
    base = np.where(fallen[:, None], np.where((chance(np.floor(x * 11), np.floor(z * 9), 2.0) < 0.6)[:, None], rgb("#FF9A20"), rgb("#FFF4E8")), base)
    # three pale lines on the foot of the trident, a dot between them
    d = m == DRUM
    base = np.where(d[:, None], base * (0.8 + 0.4 * (np.modf(np.abs(np.arctan2(z - TZ, x - TX) * 3 + 20))[0] < 0.5))[:, None], base)
    base = np.where((m == BRASS)[:, None] & ((np.abs(y - 0.42) < 0.012) | (np.abs(y - 0.36) < 0.010))[:, None], rgb("#A86A28"), base)
    return dict(base=base, metal=(m == IRON) * 0.7 + (m == BRASS) * 0.9, gloss=s * 0.25 + (m == LEAFY) * 0.3, thin=(m == CLOTH) * 0.5 + (m == BEAD) * 0.4)


night = fade([(0, "#7A88D0"), (0.2, "#4452A4"), (0.6, "#1E2868"), (1, "#0E1440")])
scene = Scene(parts, surface, [((-16, -0.6, 3.6), (16, 0.75, 12.5)), ((-0.75, 0, 4.4), (0.9, 3.1, 5.5)), ((-4.2, 0, -4.8), (4.8, 0.30, 4.6))], night, sun=(0.50, 0.60, 0.45), warm="#C4D0FF", bright=0.72, cool="#6878D0", dim=0.68, lamps=[((-0.9, 0.9, 6.6), "#FFB060", 0.9), ((1.2, 0.8, 6.4), "#FFB060", 0.8)] + [((a, 0.4, b), "#FFA848", 0.35) for a, b in FLOATS[:7]], water=0.0, deep="#16285E", ripple=0.7, steps=120)


def back(o, d):
    x, y, ok = far_away(d)
    ok = ok & (y > 0)
    near = y < 1.7 + 1.6 * rough(x * 0.13, 6.0)
    x, y = x * 2.8, y * 2.8
    # the holy mountain: a dome of snow with dark bands of rock and a deep furrow
    line = 30.5 - 0.031 * np.abs(x + 1) ** 2.05 - 3.2 * np.abs(rough(x * 0.10, 5.0, times=4) - 0.5) - 2.0 * step(9, 16, np.abs(x + 1))
    fold = rough(x * 0.16 + y * 0.05, y * 0.10, 3.0, 5)
    lit = np.clip(0.42 + (rough((x + 0.5) * 0.16 + y * 0.05, y * 0.10, 3.0, 5) - rough((x - 0.5) * 0.16 + y * 0.05, y * 0.10, 3.0, 5)) * 9 + 0.018 * x, 0, 1)
    snow = mix(rgb("#6A7CC4"), rgb("#F0F4FF"), lit)
    layer_ = np.abs(np.modf(np.abs(y * 0.62 + 1.4 * rough(x * 0.10, y * 0.05, 8.0) + 40))[0] - 0.5)
    rock = step(0.46, 0.60, fold + 0.16 * (layer_ < 0.15) + 0.010 * (22 - y))
    furrow = np.exp(-((x + 1.0 + 0.4 * np.sin(y)) / 0.55) ** 2) * step(8, 14, y) * step(31, 26, y)
    kai = mix(mix(snow, rgb("#3A4684") * (0.7 + 0.6 * lit)[:, None], rock * 0.80), rgb("#28326C"), furrow * 0.7)
    kai = mix(kai, np.broadcast_to(rgb("#5A6AB8"), kai.shape), step(9, 2, y) * 0.75)
    c1, k1 = mountains(x, y, 14.5, 12, 15, 3.0, light="#A8B4EC", shade="#4A5AA8", rock="#36427E", mist="#5A6AB8", snow=0.55)
    return layer([(kai, ok & (y < line)), (c1, ok & k1), (rgb("#28346E") * (0.8 + 0.4 * rough(x * 0.9, y * 1.2))[:, None], ok & near)])


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
fire = []
for i, (a, b) in enumerate(FLOATS[:7]):
    x, y = shot.spot(a, 0.11, b)
    fire += burning(shot.at, (round(x, 1), round(y, 1)), shot.cell * 0.6, 0.62, i * 0.29 % 1, 0.6, 1.0)
glitter = []
pool = np.argwhere((wet > 0.9) & (np.abs(np.arange(shot.wide) - shot.wide / 2)[None] < 170))
for i in range(12):
    b, a = pool[int(chance(i, 7.0) * len(pool))]
    glitter.append(pixels(["xxx"] if i % 3 else ["x"], {"x": "#DCE8FF"}, shot.cell, 0.45, shot.at, (round((a - shot.wide / 2) * shot.cell, 1), round((b - shot.up) * shot.cell, 1)), moves=[move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.12, 0.9), (0.3, 0), (1, 0), phase=i * 0.381 % 1)]))
# the thin old moon of the last night before the new moon: lit on the side of the coming dawn
n_ = 30
x, y = np.meshgrid((np.arange(n_ * 4) + 0.5) / n_ / 2 - 1, 1 - (np.arange(n_ * 4) + 0.5) / n_ / 2)
part = lambda v: v.reshape(n_, 4, n_, 4).mean((1, 3))
bow = part(((np.hypot(x, y) < 0.97) & (np.hypot(x - 0.14, y - 0.20) > 0.92)) * 1.0)
moon = pixels(["".join("#" if b > 0.55 else "o" if b > 0.18 else "." for b in r) for r in bow], {"#": "#FFF8E0", "o": "#A8B0D8"}, shot.cell, 0.2, shot.at, (88, -296))
sx, sy = shot.spot(TX, HIGH - 0.05, TZ)
shine = [pixels(["..x..", "..x..", "xxwxx", "..x..", "..x.."], {"x": "#DCE8FF", "w": "#FFFFFF"}, shot.cell, 0.7, shot.at, (round(sx + dx, 1), round(sy + dy, 1)), moves=[move("alpha", 8, (0, 0), (0.08, 1), (0.2, 0), (1, 0), phase=i * 0.33)]) for i, (dx, dy) in enumerate(((0, 4), (-42, 14), (42, 14)))]
write(__file__, [*stars(120, 8, 0.45), *halo(shot.at, [(88, -296, 56)], "#E0E8FF", 0.22, every=12, depth=0.1), moon, *layers, *halo(shot.at, [(*shot.spot(a, 0.3, b), 34) for a, b in FLOATS[:7]], "#FFB050", 0.34, every=3, depth=0.55, levels=3), *fire, *glitter, *shine, shot.under("#6A5866")], ["#0C1238", "#1C2664", "#4452A4", "#7A88D0"], [0, 0.36, 0.58, 0.72], L, still=3)
