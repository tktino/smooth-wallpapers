"""Writes live.json: Chhath: a canopy of sugarcane over clay lamps on the river step, woven baskets of fruit, and the rising sun. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.75), (0, 1.9, 12), 0, 46, 203, 145)
STEP, CANE, LEAF, CLOTH, CLAY, BASKET, BANANA, NUT, FRUIT, COOKIE, FLAME, BRASS = range(12)
CZ = 3.2
CANES = [(math.cos(a) * 0.78, math.sin(a) * 0.55) for a in [0.55 + i * 1.2566 for i in range(5)]]
TRAYS = [(-1.22, 4.75, -14), (1.22, 4.75, 14), (-3.3, 4.2, 5), (3.3, 4.2, -5)]
LAMPS = [(-0.48, 4.75), (0.0, 4.95), (0.48, 4.75), (-0.30, 3.45), (0.30, 3.45), (-2.2, 5.3), (2.2, 5.3)]


def parts(x, y, z):
    d = box(x, y + 0.25, z - 6.2, 30, 0.35, 3.8, 0.02)
    d = np.minimum(d, box(x, y + 0.42, z - 2.2, 30, 0.35, 0.45, 0.02))
    yield d, STEP
    # five canes, tied together at the top
    c, l = None, None
    for i, (a, b) in enumerate(CANES):
        top = (a * 0.10, 2.75, CZ + b * 0.10)
        end = (-a * 0.42, 3.35, CZ - b * 0.42)
        q = np.minimum(stick(x, y, z, (a, 0.08, CZ + b), top, 0.047, 0.040), stick(x, y, z, top, end, 0.040, 0.026))
        c = q if c is None else np.minimum(c, q)
        for j in range(5):
            g = i * 1.2566 + j * 1.3
            X, Z = spin(x - end[0], z - end[2], math.degrees(g))
            u = np.clip(X / 1.0, 0, 1)
            e = np.maximum(np.maximum(np.abs(y - end[1] - 0.62 * u + 1.35 * u * u) - 0.012, np.abs(Z) - 0.055 * (1 - u) ** 0.6), np.maximum(-X, X - 1.0)) * 0.55
            l = e if l is None else np.minimum(l, e)
    yield c - 0.008 * (np.abs(np.modf(np.abs(y) / 0.27)[0] - 0.5) > 0.44), CANE
    yield l, LEAF
    # the yellow cloth at the knot
    q = np.hypot(x, z - CZ)
    k = ball(x, y - 2.74, z - CZ, 0.17, 0.14, 0.17) - 0.015 * np.sin(np.arctan2(z - CZ, x) * 9)
    k = np.minimum(k, np.maximum(np.maximum(np.abs(np.abs(x) - 0.09 - (2.7 - y) * 0.20) - 0.04 - 0.05 * np.clip(2.7 - y, 0, 1), np.abs(z - CZ - 0.18 - 0.02 * np.sin(x * 40)) - 0.014), np.maximum(y - 2.72, 2.28 - y)) * 0.6)
    yield k, CLOTH
    # a clay elephant is hard to make well, a tall pot with lamps on its rim is just as right
    e = turned(q, y - 0.10, [(0, 0.17), (0.06, 0.24), (0.24, 0.35), (0.42, 0.31), (0.54, 0.19), (0.60, 0.17), (0.66, 0.24), (0.69, 0.25)])
    for j in range(5):
        a = j * 1.2566 + 0.3
        s = np.hypot(x - 0.25 * math.cos(a), z - CZ - 0.25 * math.sin(a))
        e = np.minimum(e, np.maximum(turned(s, y - 0.79, [(0, 0.05), (0.03, 0.085), (0.07, 0.10)]), -np.maximum(s - 0.08, 0.83 - y)))
    for a, b in LAMPS:
        s = np.hypot(x - a, z - b)
        e = np.minimum(e, np.maximum(turned(s, y - 0.10, [(0, 0.07), (0.03, 0.12), (0.08, 0.145), (0.09, 0.145)]), -np.maximum(s - 0.12, 0.155 - y)))
    yield e, CLAY
    # the woven trays: flat scoops with a high back, heaped with fruit
    b, ba, nu, fr, co, lf = None, None, None, None, None, None
    for i, (a, c_, turn) in enumerate(TRAYS):
        X, Z = spin(x - a, z - c_, turn)
        Y = y - 0.10
        r = np.maximum(np.hypot(X * 0.92, np.maximum(-Z - 0.05, 0) * 1.05), np.abs(X))
        out = np.maximum(np.maximum(np.where(Z < 0, np.hypot(X, Z * 1.25), np.abs(X)) - 0.62 - 0.20 * Y, Z - 0.52), np.maximum(-Y, Y - 0.13 - 0.16 * np.clip(0.2 - Z, 0, 1)))
        inn = np.maximum(np.maximum(np.where(Z < 0, np.hypot(X, Z * 1.25), np.abs(X)) - 0.575 - 0.20 * Y, Z - 0.70), 0.045 - Y)
        e = np.maximum(out, -inn) * 0.75
        b = e if b is None else np.minimum(b, e)
        # bananas in a hand
        for j in range(6):
            A, B = spin(X + 0.10, Z + 0.10, -36 + j * 13)
            t = np.clip((A + 0.46) / 0.46, 0, 1)
            e = np.maximum(np.hypot(B, Y - 0.17 - 0.05 * (j % 2) - 0.20 * (t - 0.4) ** 2) - 0.058 * np.sin(np.pi * np.clip(0.12 + 0.76 * t, 0, 1)) ** 0.5, np.maximum(-A - 0.46, A)) * 0.8
            ba = e if ba is None else np.minimum(ba, e)
        e = melt(ball(X - 0.18, Y - 0.24, Z + 0.20, 0.185, 0.20, 0.185) - 0.008 * np.sin(np.arctan2(Z + 0.2, X - 0.18) * 30), stick(X, Y, Z, (0.18, 0.38, -0.20), (0.19, 0.52, -0.20), 0.05, 0.012), 0.05)
        nu = e if nu is None else np.minimum(nu, e)
        for u, v, s in ((0.40, 0.10, 0.115), (0.22, 0.17, 0.105), (0.42, -0.16, 0.11)):
            e = ball(X - u, Y - 0.045 - s, Z - v, s)
            fr = e if fr is None else np.minimum(fr, e)
        for u, v, h, t in ((-0.10, 0.30, 0.0, 10), (0.10, 0.36, 0.0, 50), (-0.30, 0.28, 0.0, 80), (0.0, 0.31, 0.055, 30), (0.34, 0.36, 0, 20)):
            A, B = spin(X - u, Z - v, t)
            e = ball(A, Y - 0.075 - h, B, 0.115, 0.034, 0.090) - 0.006 * np.sin(A * 90)
            co = e if co is None else np.minimum(co, e)
        for j in range(4):
            A, B = spin(X - 0.18, Z + 0.32, -110 + j * 24)
            u = np.clip(A / 0.75, 0, 1)
            e = np.maximum(np.maximum(np.abs(Y - 0.22 - 0.75 * u + 0.45 * u * u) - 0.010, np.abs(B) - 0.10 * np.sin(np.pi * np.clip(0.15 + 0.85 * u, 0, 1))), np.maximum(-A, A - 0.75)) * 0.55
            lf = e if lf is None else np.minimum(lf, e)
    yield b, BASKET
    yield ba, BANANA
    yield nu, NUT
    yield fr, FRUIT
    yield co, COOKIE
    yield lf, LEAF


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B08A80", "#8A6A9A", "#5E9A3E", "#FFC420", "#C8643A", "#D8A860", "#F8D030", "#8A6238", "#E8442E", "#B8702E", "#FFFFFF", "#F0BC50")])[m].copy()
    s = m == STEP
    a = x / 1.4 + 0.5 * (np.floor(z / 0.5) % 2)
    joint = (np.abs(np.modf(np.abs(a + 40))[0] - 0.5) > 0.487) | (np.abs(np.modf(np.abs(z / 0.5 + 40))[0] - 0.5) > 0.475)
    base = np.where(s[:, None], base * (0.75 + 0.28 * chance(np.floor(a), np.floor(z / 0.5)) + 0.22 * rough(x * 4, z * 4, y * 4))[:, None] * np.where(joint, 0.62, 1)[:, None], base)
    # rice paste patterns in front of the canopy
    r, t = np.hypot(x, (z - 5.9) * 1.0), np.arctan2(z - 5.9, x)
    k = np.abs(np.modf(np.abs(t / 6.28319 * 8 + 16))[0] - 0.5) * 2
    draw = (np.abs(r - 0.26 - 0.22 * np.sqrt(np.clip(1 - k * k, 0, 1))) < 0.020) | (np.abs(r - 0.20) < 0.016) | (r < 0.06) | (np.abs(r - 0.60) < 0.018)
    base = np.where((s & draw & (n[:, 1] > 0.6))[:, None], rgb("#FFF2E0"), base)
    c = m == CANE
    ring = np.abs(np.modf(np.abs(y) / 0.27)[0] - 0.5) > 0.44
    base = np.where(c[:, None], np.where(ring[:, None], rgb("#E8D8A8"), mix(rgb("#7A5A9A"), rgb("#A8B84A"), step(0.6, 2.4, y)) * (0.8 + 0.4 * rough(x * 9, y * 3, z * 9, 2))[:, None]), base)
    b = m == BASKET
    weave = (np.floor(x * 17) + np.floor((z + y) * 17)) % 2 == 0
    base = np.where(b[:, None], np.where(weave[:, None], rgb("#E8BC74"), rgb("#B07E3E")), base)
    rim = b & (n[:, 1] > 0.5) & (y > 0.2)
    base = np.where(rim[:, None], rgb("#D8303A"), base)
    f = m == FRUIT
    kind = (chance(np.floor(x * 2.7 + 0.3), np.floor(z * 3.1)) * 3).astype(int) % 3
    base = np.where(f[:, None], np.stack([rgb("#E03A2E"), rgb("#FF9A20"), rgb("#A8C83A")])[kind], base)
    g = m == BANANA
    base = np.where(g[:, None], mix(base, rgb("#7A9A2A"), step(0.55, 0.70, rough(x * 5, z * 5, 2.0)) * 0.6), base)
    pot = (m == CLAY) & (np.hypot(x, z - CZ) < 0.4)
    t = np.arctan2(z - CZ, x)
    zig = np.abs(np.modf(np.abs(t / 6.28319 * 12 + 24))[0] - 0.5) * 2
    white = (np.abs(y - 0.36 - 0.07 * zig) < 0.013) | (np.abs(y - 0.28) < 0.010) | (np.abs(y - 0.50) < 0.010)
    base = np.where((pot & white)[:, None], rgb("#FFF0DC"), base)
    mark = pot & (np.abs(y - 0.405) < 0.05) & (np.abs(x) < 0.016) | pot & (np.abs(y - 0.405) < 0.012) & (np.abs(x) < 0.05)
    base = np.where((m == COOKIE)[:, None], base * (0.75 + 0.5 * rough(x * 16, z * 16, y * 16, 2))[:, None], base)
    return dict(base=base, gloss=f * 0.6 + s * 0.2 + g * 0.2, thin=(m == LEAF) * 0.6 + (m == CLOTH) * 0.5)


sky = fade([(0, "#FFD890"), (0.10, "#FFB070"), (0.28, "#E8788A"), (0.55, "#8A5AA0"), (1, "#3A3A80")])
scene = Scene(parts, surface, [((-16, -0.9, 1.6), (16, 0.12, 10.2)), ((-1.3, 0, 2.1), (1.3, 4.0, 4.4)), ((-4.3, 0, 3.4), (4.3, 1.05, 5.6))], sky, sun=(0.34, 0.42, -0.58), warm="#FFC888", bright=1.25, cool="#A088D0", dim=0.95, lamps=[((0, 1.6, 7.6), "#FFC0A0", 1.9), ((0, 0.75, 4.9), "#FFA848", 0.6), ((-1.6, 1.5, 7.0), "#FFC8A8", 0.9), ((1.6, 1.5, 7.0), "#FFC8A8", 0.9)], water=-0.30, deep="#5A4A7A", ripple=1.0, steps=125)


def back(o, d):
    x, y, ok = far_away(d)
    ok = ok & (y > 0)
    r = np.hypot(x - 6.4, y - 4.4)
    boat = (np.abs(x + 7.0) < 1.7 * np.clip((y - 0.1) / 0.6, 0, 1) ** 0.4) & (y < 0.7) & (y > 0.05) | (np.abs(x + 5.9) < 0.10) & (y < 2.0) & (y > 0.6)
    return layer([(rgb("#FFF4D0") * 1.6, ok & (r < 2.6)), (rgb("#B06A8A"), ok & (y < 1.0 + 1.3 * rough(x * 0.10, 2.0) + 0.5 * rough(x * 0.7, 5.0) - 0.3)), (rgb("#5A3A5E"), ok & boat)])


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
fire = []
for i, (a, h, b) in enumerate([(a, 0.17, b) for a, b in LAMPS[:3]] + [(0.25 * math.cos(j * 1.2566 + 0.3), 0.85, CZ + 0.25 * math.sin(j * 1.2566 + 0.3)) for j in range(5)]):
    x, y = shot.spot(a, h, b)
    fire += burning(shot.at, (round(x, 1), round(y, 1)), shot.cell * 0.6, 0.70, i * 0.29 % 1, 0.6, 1.0)
glitter = []
pool = np.argwhere((wet > 0.9) & (np.abs(np.arange(shot.wide) - shot.wide / 2)[None] < 60))
for i in range(12):
    b, a = pool[int(chance(i, 7.0) * len(pool))]
    glitter.append(pixels(["xxxx"] if i % 3 else ["xx"], {"x": "#FFF0C0"}, shot.cell, 0.45, shot.at, (round((a - shot.wide / 2) * shot.cell, 1), round((b - shot.up) * shot.cell, 1)), moves=[move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.12, 0.9), (0.3, 0), (1, 0), phase=i * 0.381 % 1), move("x", 8, -4, 4, -4, phase=i * 0.2 % 1)]))
sx, sy = shot.spot(0, 1.9 + 2.4, -20)
write(__file__, [*stars(40, 8, 0.22), *halo(shot.at, [(66, -170, 150)], "#FFE8B0", 0.45, every=12, depth=0.1), *layers, *glitter, *fire, shot.under("#8A6A66")], ["#34367A", "#80569C", "#E0748A", "#FFB070", "#FFD890"], [0, 0.32, 0.50, 0.63, 0.72], L, still=3)
