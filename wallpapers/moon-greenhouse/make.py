"""Writes live.json: a glass house at night with plants that shine and spores that float. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 2.8, 13), 0, 37, 205, 95)
FLOOR, IRON, BENCH, POT, LEAF, BELL, CAP, STEM, ORB, CAN, TILE = range(11)
# x, z, height, color: flowers like bells, mushrooms, round fruit
BELLS = [(-2.25, 0.35, 1.55, "#FF7AC8"), (1.05, 0.10, 1.95, "#7AE0FF"), (3.6, -0.2, 1.6, "#FFB04A"), (-4.6, -0.2, 1.9, "#7AE0FF"), (5.6, 0.2, 1.7, "#FF7AC8")]
CAPS = [(-0.95, 0.75, 0.62, 0.42, "#8E7AFF"), (-0.45, 1.25, 0.36, 0.26, "#5AF0C0"), (-1.35, 1.35, 0.30, 0.22, "#8E7AFF"), (2.35, 1.05, 0.56, 0.38, "#5AF0C0"), (2.85, 1.45, 0.30, 0.22, "#8E7AFF"), (-3.5, 1.1, 0.5, 0.36, "#5AF0C0")]


def bell_places(i):
    x0, z0, h, _ = BELLS[i]
    return [(x0 + (0.34 + 0.10 * (k % 2)) * math.cos(k * 1.9 + i), h * (0.98 - 0.13 * k), z0 + 0.32 * math.sin(k * 1.9 + i)) for k in range(5)]


def parts(x, y, z):
    yield y, FLOOR
    # iron ribs of the house: posts and arches in the back wall
    q = np.abs(np.modf(np.abs(x / 1.5 + 20))[0] - 0.5) * 1.5
    arch_ = 3.35 + 0.42 * np.sqrt(np.clip(1 - (q / 0.75) ** 2, 0, 1))
    iron = np.minimum(np.maximum(0.75 - q - 0.055, y - 3.4), np.maximum(np.abs(y - arch_) - 0.045, -9))
    iron = np.minimum(iron, np.minimum(np.abs(y - 1.75) - 0.03, np.maximum(q - 0.022, y - arch_)))
    iron = np.minimum(iron, np.abs(y - 3.88) - 0.07)
    iron = np.minimum(iron, np.maximum(q - 0.06 - (4.25 - y) * 0.25, np.maximum(3.9 - y, y - 4.2)))
    yield np.maximum(iron, np.abs(z + 1.8) - 0.06) * 0.8, IRON
    yield box(x, y - 0.32, z + 1.8, 9, 0.34, 0.14), TILE
    yield np.minimum(box(x, y - 0.62, z + 0.0, 9, 0.05, 0.62, 0.02), np.maximum(np.abs(np.modf(np.abs(x / 2.4 + 20.2))[0] - 0.5) * 2.4 - 0.06, np.maximum(np.abs(np.abs(z) - 0.5) - 0.05, y - 0.62))) * 0.9, BENCH
    d, l, s = None, None, None
    for i, (a, b, h, _) in enumerate(BELLS):
        r = np.hypot(x - a, z - b)
        e = turned(r, y - 0.67, [(0, 0.24), (0.34, 0.33), (0.36, 0.38), (0.44, 0.38)], False)
        d = e if d is None else np.minimum(d, e)
        Y = y - 0.67
        e = stick(x, Y, z, (a, 0.3, b), (a + 0.05, h, b), 0.045, 0.025)
        for c0, c1, c2 in bell_places(i):
            e = np.minimum(e, stick(x, Y, z, (a + 0.03, c1 - 0.22, b), (c0, c1 + 0.10, c2), 0.022))
            bell = np.maximum(np.abs(np.hypot(x - c0, z - c2) - np.interp(c1 + 0.08 - Y, [0, 0.05, 0.18, 0.30], [0.02, 0.10, 0.13, 0.20])) - 0.015, np.abs(Y - c1 + 0.06) - 0.15) * 0.6
            yield bell, 20 + i
        s = e if s is None else np.minimum(s, e)
        for k in range(6):                                       # long leaves
            g = k * 1.05 + i
            t = np.clip(((x - a) * math.cos(g) + (z - b) * math.sin(g)) / 0.62, 0, 1)
            w = np.abs(-(x - a) * math.sin(g) + (z - b) * math.cos(g))
            e = np.maximum(np.abs(Y - 0.40 - 0.42 * np.sin(t * 2.4)) - 0.018, w - 0.13 * np.sin(np.clip(t, 0.02, 1) * 3.1) ** 0.7) * 0.6
            e = np.maximum(e, np.abs((x - a) * math.cos(g) + (z - b) * math.sin(g) - 0.33) - 0.30)
            l = e if l is None else np.minimum(l, e)
    # the bed in front with mushrooms and ferns
    yield np.maximum(box(x, y - 0.16, z - 1.35, 9, 0.16, 0.66, 0.02), -box(x, y - 0.28, z - 1.35, 9, 0.12, 0.58)), TILE
    yield box(x, y - 0.12, z - 1.35, 9, 0.12, 0.58) + 0.03 * rough(x * 6, z * 6), 60
    for i, (a, b, h, w, _) in enumerate(CAPS):
        r = np.hypot(x - a, z - b - 0.25)
        yield turned(r, y - 0.2, [(0, w * 0.30), (h * 0.8, w * 0.20)], False), STEM
        yield np.maximum(ball(x - a, y - 0.2 - h * 0.78, z - b - 0.25, w, w * 0.72, w), h * 0.98 - y + 0.02), 30 + i
    for i in range(13):
        a, b = -6.1 + i * 1.02 + 0.3 * float(chance(i)), 1.0 + 0.55 * float(chance(i, 2.0))
        e = None
        for k in range(5):
            g = -1.2 + 0.6 * k
            c = stick(x, y, z, (a, 0.2, b), (a + 0.42 * math.sin(g), 0.32 + 0.42 * math.cos(g) * (0.6 + 0.4 * float(chance(i, k))), b + 0.10), 0.05, 0.015)
            e = c if e is None else np.minimum(e, c)
        l = np.minimum(l, e)
    yield d, POT
    yield s, STEM
    yield l, LEAF
    r = np.hypot(x - 2.35, z - 0.20)                              # a watering can on the bench
    can = np.minimum(turned(r, y - 0.67, [(0, 0.24), (0.40, 0.22), (0.42, 0.20)], False), stick(x, y - 0.67, z, (2.50, 0.10, 0.25), (2.95, 0.50, 0.35), 0.05, 0.035))
    yield np.minimum(can, np.maximum(np.hypot(np.hypot(x - 2.12, y - 0.95) - 0.20, z - 0.20) - 0.025, x - 2.18)), CAN


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#4A5A6A", "#5E8A80", "#7A5236", "#C06A44", "#3E9A5E", "#FFFFFF", "#FFFFFF", "#6AB87A", "#FFFFFF", "#C89A4A", "#6A7A8E"]
    base = np.stack([rgb(c) for c in tab + ["#101010"] * 60])[m].copy()
    emit = np.zeros_like(base)
    f = m == FLOOR
    i, j = np.floor(x / 0.6), np.floor(z / 0.6)
    gap = np.maximum(np.abs(x / 0.6 - i - 0.5), np.abs(z / 0.6 - j - 0.5)) > 0.46
    base = np.where(f[:, None], base * (0.75 + 0.35 * chance(i, j) + 0.25 * (rough(x * 5, z * 5) - 0.5))[:, None] * np.where(gap, 0.6, 1)[:, None], base)
    base = np.where((m == TILE)[:, None], base * blocks(p, n, 0.5, 0.17, 0.03)[:, None], base)
    base = np.where((m == BENCH)[:, None], base * grain(p, 0.7)[:, None], base)
    o = m == POT
    band = o & (np.abs(np.modf(np.abs(np.arctan2(z, x) * 0 + x * 9))[0] - 0.5) + np.abs(y - 0.88) * 7 < 0.42)
    base = np.where(o[:, None], np.where(band[:, None], rgb("#F4D8B0"), base * (0.8 + 0.35 * rough(x * 7, y * 7, z * 7))[:, None]), base)
    l = m == LEAF
    base = np.where(l[:, None], mix(rgb("#2A7A5A"), rgb("#8AD66A"), rough(x * 6, y * 6, z * 6)), base)
    base = np.where((m == 60)[:, None], mix(rgb("#3A2A2A"), rgb("#4E7A44"), np.clip(rough(x * 4, z * 4) * 3 - 1, 0, 1)), base)
    power = 1.0 if NIGHT else 0.42
    for i, b in enumerate(BELLS):
        g = m == 20 + i
        q = np.clip((n[:, 2] + 0.4) / 1.4, 0, 1)
        base = np.where(g[:, None], rgb(b[3]) * (0 if NIGHT else 0.7), base)
        emit = np.where(g[:, None], (rgb(b[3]) * (0.45 + 0.65 * q)[:, None] + 0.14 * (n[:, 1] < -0.1)[:, None]) * power, emit)
    for i, (a, b, h, w, c) in enumerate(CAPS):
        g = m == 30 + i
        u = np.arctan2(z - b - 0.25, x - a)
        spot_ = np.hypot(np.modf(np.abs(u * 1.6 + 20))[0] - 0.5, np.modf(np.abs((y - 0.2 - h * 0.78) / w * 2.4 + 20.3))[0] - 0.5) < 0.27
        base = np.where(g[:, None], rgb(c) * (0 if NIGHT else 0.7), base)
        emit = np.where(g[:, None], np.where(spot_[:, None], rgb(c) * 0.5 + 0.5, rgb(c) * (0.42 + 0.5 * np.clip(n[:, 2] * 0.6 + n[:, 1] * 0.5, 0, 1))[:, None]) * power, emit)
    return dict(base=base, emit=emit, thin=l * 0.4, gloss=f * 0.35 + (m == CAN) * 0.8)


glowing = [((a, h + 0.45, b + 0.7), c, 1.5) for a, b, h, c in BELLS] + [((a, 0.2 + h + 0.25, b + 0.75), c, 0.75) for a, b, h, w, c in CAPS]
scene = Scene(parts, surface, [((-8.6, -0.02, -1.98), (8.6, 4.3, 3.3)), ((-8.6, -0.05, 3.2), (8.6, 0.05, 6.5))], fade([(0, "#2E4A86"), (0.4, "#1A2A66"), (1, "#0A1238")]), sun=(0.40, 0.60, 0.62), warm="#B8C8FF", bright=0.60, cool="#4468B0", dim=0.50, lamps=glowing)


far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away


def back(o, d):                                                  # trees outside, far and dark
    x, y, ok = far_away(d)
    out = []
    for k, (t, c) in enumerate(((9.5, "#22407A" if NIGHT else "#9CC8C0"), (6.5, "#182E5E" if NIGHT else "#6EAE92"), (3.4, "#10204A" if NIGHT else "#4A8E6E"))):
        w = 5.0 - k
        i = np.floor(x / w + k * 0.4)
        f = np.abs(x / w + k * 0.4 - i - 0.5) * 2
        on = ok & (y < t * (0.65 + 0.35 * chance(i, k)) * (1 - 0.75 * f) + 0.5 * np.modf(np.abs(y * 1.1))[0] * (1 - f) + t * 0.25)
        out.append((np.broadcast_to(far(c), (len(x), 3)).copy(), on))
    return layer(out)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
layers = [*stars(100, 9, 0.6), *shot.cut(sheet, sheet.rows(pic, mask), 0.4)]
for i, (a, b, h, c) in enumerate(BELLS[:3]):
    x, y = shot.spot(a, 0.67 + h * 0.75, b)
    layers += halo(shot.at, [(round(x, 1), round(y, 1), 78)], c, 0.32, (0.55, 1, 0.55), (6, 8, 4)[i], levels=3)
for i, c in enumerate(("#8E7AFF", "#5AF0C0")):
    spots = [(*shot.spot(a, 0.2 + h, b + 0.3), 40 + 60 * w) for a, b, h, w, q in CAPS if q == c]
    layers += halo(shot.at, [(round(x, 1), round(y, 1), round(r, 1)) for x, y, r in spots], c, 0.30, (1, 0.55, 1), 6, levels=3)
for i in range(16):                                              # spores that drift up
    x, c = -165 + 330 * float(chance(i, 1.0)), ("#FFC0E8", "#A8F0FF", "#B8FFD8", "#FFE0A0")[i % 4]
    layers.append(pixels(["x"] if i % 3 else [".x.", "xxx", ".x."], {"x": c}, shot.cell, 0.4 + 0.3 * float(chance(i, 3.0)), shot.at, (round(x, 1), round(-10 - 60 * float(chance(i, 2.0)), 1)), moves=[move("y", 24, 0, -150 - 40 * float(chance(i, 4.0)), phase=i * 0.618 % 1, ease="line"), move("x", 24, 0, 16, -10, 14, 0, phase=i * 0.618 % 1), move("alpha", 24, (0, 0), (0.12, 0.9), (0.3, 0.35), (0.5, 0.9), (0.75, 0.4), (1, 0), phase=i * 0.618 % 1)], _glow="fire"))
write(__file__, layers + [shot.under("#1E2A40" if NIGHT else "#6A7A88")], ["#060C2A", "#14205A", "#2A3E86", "#3E5AA0"], [0, 0.35, 0.65, 1], L, still=1)
