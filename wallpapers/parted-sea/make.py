"""Writes live.json: Passover: two walls of water with foam on their crests, and a dry road over the sea floor to the light. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.755), (0, 1.7, 13), 0, 42, 206, 135)
SAND, SEA, ROCK, SHELL, WEED, STAR = range(6)
ROCKS = [(-1.75, 1.0, 0.30), (1.85, 2.4, 0.26), (-1.55, 4.6, 0.22), (1.65, 5.4, 0.28), (-2.0, -3.0, 0.4), (2.0, -5.0, 0.42), (-1.9, 6.6, 0.3), (1.95, -1.0, 0.22)]
SHELLS = [(-0.95, 5.6, 0.13, 20), (1.05, 4.1, 0.12, 70), (-1.15, 2.6, 0.11, 130), (0.55, 7.0, 0.13, 10)]
STARS = [(1.20, 6.4, 0.20, 12, "#F0703A"), (-0.75, 4.0, 0.17, 40, "#E85A7A"), (0.95, 1.6, 0.17, 5, "#F0A03A")]


def lie(x, z):
    return 0.10 * rough(x * 0.8, z * 0.8, 2.0) + 0.020 * np.sin(z * 9 + 3 * np.sin(x * 1.1)) + 0.30 * step(1.6, 3.0, np.abs(x))


def wall(x, y, z):
    """How far it is to the water: a face with slow swells, that leans out into a crest of foam."""
    s = np.abs(x)
    k = np.where(x > 0, 1.0, -1.0)
    high = 1.7 + 3.15 * np.clip((13 - np.maximum(z, -1)) / 14, 0.02, 1) + 0.30 * rough(z * 0.8, k * 3, 1.0)
    h = np.clip(y / high, 0, 1)
    line = 2.65 + 0.16 * np.sin(z * 0.9 + k) + 0.40 * np.sin(h * 2.6) - 0.50 * h ** 6 + 0.13 * (rough(z * 1.6, y * 1.3 + k * 7, 3.0) - 0.5) + 0.05 * np.sin(y * 7 + 5 * rough(z, y, k))
    return line - s, y - high - 0.10 * np.abs(np.sin(z * 2.3 + x)) - 0.07 * (rough(z * 5, x * 5, 2.0) - 0.5), h


def parts(x, y, z):
    yield (y - lie(x, z)) * 0.8, SAND
    a, t, _ = wall(x, y, z)
    yield np.maximum(a, t) * 0.55, SEA
    d = None
    for i, (a, b, r) in enumerate(ROCKS):
        e = ball(x - a, y - 0.05, z - b, r, r * 0.75, r) - 0.20 * (rough(x * 3 + i, y * 3, z * 3, 3) - 0.5)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.7, ROCK
    d = None
    for a, b, r, turn in SHELLS:
        X, Z = spin(x - a, z - b, turn)
        t = np.arctan2(X, Z + r)
        e = np.maximum(ball(X, y - 0.06 - float(lie(np.array([a]), np.array([b]))[0]), Z, r, r * 0.55, r) - 0.010 * np.cos(t * 22), -Z - r * 0.8)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.7, SHELL
    d = None
    for a, b, r, turn, _ in STARS:
        X, Z = spin(x - a, z - b, turn)
        q, t = np.hypot(X, Z), np.arctan2(X, Z)
        w = 6.28319 / 5
        f = np.abs(t - np.round(t / w) * w)
        e = np.maximum(q * (np.cos(f) + 1.5 * np.sin(f)) - r, np.abs(y - 0.075 - float(lie(np.array([a]), np.array([b]))[0])) - 0.055 + q * 0.20) * 0.5
        d = e if d is None else np.minimum(d, e)
    yield d, STAR
    d = None
    for i, (a, b) in enumerate(((-1.95, 1.7), (1.95, 3.4), (-1.85, 5.3), (2.05, -2.0), (-2.05, -0.8))):
        for j in range(5):
            g = 0.09 * (j - 2)
            X = x - a - g - 0.07 * np.sin(y * 7 + j + i)
            e = np.maximum(np.hypot(X, (z - b - 0.05 * math.sin(j * 2.0)) * 1.6) - 0.045 + 0.03 * y, y - 0.55 - 0.18 * math.sin(j * 1.7 + i)) * 0.8
            d = e if d is None else np.minimum(d, e)
    yield d, WEED


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8B488", "#2A86A8", "#8A7C78", "#FBE8DC", "#3E8A5A", "#F0703A")])[m].copy()
    s = m == SAND
    wet = step(1.35, 2.2, np.abs(x))
    base = np.where(s[:, None], mix(rgb("#E4C296"), rgb("#8A7460"), wet) * (0.80 + 0.30 * rough(x * 5, z * 5) + 0.10 * chance(np.floor(x * 30), np.floor(z * 30)))[:, None], base)
    pebble = s & (chance(np.floor(x * 14), np.floor(z * 10), 5.0) < 0.035)
    base = np.where(pebble[:, None], np.where((chance(np.floor(x * 14), np.floor(z * 10), 7.0) < 0.5)[:, None], rgb("#F4E8DC"), rgb("#7A6A66")), base)
    w = m == SEA
    _, _, h = wall(x, y, z)
    net = np.abs(rough(z * 1.7 + 0.5 * y, y * 1.9, 5.0, 3) - 0.5)
    net2 = np.abs(rough(z * 3.4, y * 3.2 + 4, 8.0, 2) - 0.5)
    deep = mix(rgb("#0E3E6E"), rgb("#36B4C4"), np.clip(h * 0.95 + 0.25 * (rough(z * 0.7, y * 0.6, 2.0) - 0.5), 0, 1))
    deep = mix(deep, rgb("#A4F0EC"), np.clip(1 - net / 0.022, 0, 1) * 0.55 * (0.3 + 0.7 * h) + np.clip(1 - net2 / 0.018, 0, 1) * 0.22)
    foam = step(0.84, 0.95, h + 0.26 * (rough(z * 3, y * 4, x * 3, 4) - 0.5)) + step(0.09, 0.02, h + 0.05 * (rough(z * 5, 1.0) - 0.5))
    streak = step(0.60, 0.70, rough(z * 5, y * 0.7, 9.0, 3)) * step(0.42, 0.9, h) * 0.75
    deep = mix(deep, rgb("#F4FCFF"), np.clip(foam + streak, 0, 1))
    # fish, seen through the water
    i, j = np.floor(z / 3.4), np.floor(y / 0.95)
    c = chance(i, j, np.sign(x))
    u, v = (np.modf(np.abs(z / 3.4 + 40))[0] - 0.5) * 3.4 - (chance(i, j, 3.0) - 0.5) * 0.5, (np.modf(np.abs(y / 0.95))[0] - 0.5) * 0.95
    fish = (np.hypot(u / 0.42, v / 0.105) < 1) | (np.abs(u + 0.50) < 0.14) & (np.abs(v) < 0.02 - (u + 0.38) * 0.42)
    deep = np.where((fish & (c < 0.55) & (h < 0.72) & (h > 0.12))[:, None], np.where((np.abs(u - 0.06) < 0.05)[:, None], rgb("#F8E0A0"), rgb("#F09A4A") if False else mix(rgb("#F0A050"), rgb("#7AD0D8"), chance(i, j, 5.0))), deep)
    base = np.where(w[:, None], deep, base)
    for a, b, r, turn, col in STARS:
        on = (m == STAR) & (np.hypot(x - a, z - b) < r * 1.3)
        base = np.where(on[:, None], rgb(col) * (0.8 + 0.5 * chance(np.floor(x * 40), np.floor(z * 40)))[:, None], base)
    base = np.where((m == ROCK)[:, None], mix(base, rgb("#4E7A5A"), step(0.5, 0.65, rough(x * 3, y * 3, z * 3))) , base)
    emit = np.where(w[:, None], deep * (0.30 + 0.42 * h)[:, None] * mix(np.broadcast_to(rgb("#FFFFFF"), deep.shape), rgb("#FFE4DC"), np.clip(foam, 0, 1)) * (0.72 + 0.56 * rough(z * 3, y * 3, x * 3, 3))[:, None], np.where((m == STAR)[:, None], base * 0.7, 0))
    return dict(base=base, gloss=w * 0.7 + s * wet * 0.4 + (m == SHELL) * 0.4, emit=emit)


sky = fade([(0, "#FFE8B0"), (0.10, "#FFC08A"), (0.25, "#D88AA0"), (0.5, "#6A6AB0"), (1, "#2A3A80")])
scene = Scene(parts, surface, [((-9, -0.05, -34), (9, 0.6, 10)), ((-9, 0, -34), (-1.4, 5.8, 10)), ((1.4, 0, -34), (9, 5.8, 10)), ((-2.6, 0, -4), (2.6, 0.9, 7.6))], sky, sun=(0.10, 0.50, -0.42), warm="#FFD8A0", bright=1.05, cool="#8AA0E0", dim=0.95, lamps=[((0, 2.5, 8), "#C8D0F0", 3.6)], steps=150)


def back(o, d):
    x, y, ok = far_away(d)
    r = np.hypot(x, y - 3.2)
    far = ok & (y < 1.3 + 2.2 * rough(x * 0.16, 3.0))
    return layer([(rgb("#FFF8DC") * 1.4, ok & (r < 2.1)), (rgb("#B87A8A"), far)])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)

# ---- light on the water, spray over the crests, and long rays from the shore
glit = []
for i in range(24):
    side, z = (-1, 1)[i % 2], -14 + 14 * float(chance(i, 1.0))
    h = 0.4 + 3.4 * float(chance(i, 2.0))
    x, y = shot.spot(side * 2.85, h, z)
    glit.append(pixels(["xxx"] if i % 3 else ["x"], {"x": "#E8FFFC"}, shot.cell, 0.45, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.15, 0.85), (0.35, 0), (1, 0), phase=i * 0.381 % 1), move("y", 8, 4, -4, 4, phase=i * 0.21 % 1)]))
spray = []
for i in range(18):
    side, z = (-1, 1)[i % 2], -10 + 9 * float(chance(i, 4.0))
    x, y = shot.spot(side * (2.45 + 0.3 * float(chance(i, 6.0))), 4.75, z)
    spray.append(pixels(["x"] if i % 3 else ["xx"], {"x": "#FFFFFF"}, shot.cell, 0.5, shot.at, (round(x, 1), round(y, 1)), moves=[move("y", 4, (0, 0), (0.3, -12), (1, 46), phase=i / 18), move("x", 4, 0, -side * 13, phase=i / 18, ease="line"), move("alpha", 4, 0, 0.95, 0.7, 0, phase=i / 18)]))
sx, sy = shot.spot(0, 1.7, -30)
rays = [path(poly([(sx - 3, sy - 8), (sx + 3, sy - 8), (sx + b + 22, 90), (sx + b - 22, 90)]), "#FFE8B0", 0.5, shot.at, alpha=0.09, moves=[move("alpha", 12, 1, 0.4, 1, phase=i * 0.23)]) for i, b in enumerate((-110, -45, 25, 95))]
write(__file__, [*stars(40, 9, 0.25), *layers, *halo(shot.at, [(sx, sy - 10, 105)], "#FFE8B0", 0.42, every=12, depth=0.45), *rays, *glit, *spray, shot.under("#B8946E")], ["#26367A", "#5E62AC", "#D08AA2", "#FFC08A", "#FFE8B0"], [0, 0.32, 0.54, 0.66, 0.74], L, still=3)
