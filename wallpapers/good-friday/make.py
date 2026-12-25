"""Writes live.json: three empty crosses on a rocky hill at dusk, with red anemones. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.745), (0, 1.25, 16), 0, 33, 200, 160)
EARTH, WOOD, CLOTH, STEM, PETAL = range(5)
CROSSES = [(0.0, -0.6, 5.0, 0, 1.0), (-2.85, -4.2, 3.9, -3, 0.74), (2.85, -4.4, 3.9, 4, 0.74)]
FLOWERS = [(-1.55, 4.6, 0.60), (-1.15, 5.2, 0.46), (-1.85, 5.4, 0.42), (1.45, 4.9, 0.54), (1.80, 5.5, 0.44), (-0.75, 5.9, 0.36), (-4.6, 4.4, 0.5), (4.8, 4.8, 0.5), (1.05, 5.8, 0.34), (-5.3, 5.2, 0.45), (5.6, 5.4, 0.42)]


def top(x, z):
    r = np.hypot(x * 0.62, z + 1.6)
    hill = 1.35 - 0.055 * np.clip(r - 1.2, 0, 40) ** 1.62
    c = rough(x * 0.9, z * 0.9, 3.0) * 5
    ledge = (np.floor(c) + step(0.55, 1.0, c - np.floor(c))) / 5     # broken limestone, in ledges
    return hill - 1.35 + 0.62 * (ledge - 0.5) + 0.10 * (rough(x * 3.2, z * 3.2, 5.0, 3) - 0.5)


def parts(x, y, z):
    yield (y - top(x, z)) * 0.42, EARTH
    for a, b, h, lean, s in CROSSES:
        X, Y = spin(x - a, y, lean)
        w = 0.13 * s + 0.012 * (rough(X * 3, Y * 3, z * 3, 2) - 0.5)
        yield np.minimum(box(X, Y - h * 0.5 + 0.3, z - b, w, h * 0.5 + 0.3, 0.11 * s, 0.02), box(X, Y - h * 0.765, z - b - 0.06, 1.28 * s, w, 0.10 * s, 0.02)) * 0.95, WOOD
    # a length of linen over the arms of the one in the middle
    s = np.abs(x)
    arm = 5.0 * 0.765 + 0.14
    front = np.where(s < 0.72, arm + 0.02 - 0.34 * (1 - (s / 0.72) ** 2), arm + 0.03)
    q = np.abs(z + 0.54 - 0.16 - 0.03 * np.sin(x * 14)) - 0.025
    swag = np.maximum(q, np.maximum(np.abs(y - front) - 0.17, s - 0.80))
    k = np.clip((arm - y) / 1.9, 0, 1)
    fall_ = np.maximum(np.abs(z + 0.54 - 0.20 - 0.035 * np.sin(x * 24)) - 0.025, np.maximum(np.abs(s - 0.86 - 0.05 * np.sin(y * 2.2)) - 0.15 - 0.05 * k, np.maximum(y - arm - 0.05, arm - np.where(x > 0, 1.9, 1.45) - y)))
    over = np.maximum(box(s - 0.86, y - arm, z + 0.54, 0.16, 0.035, 0.20, 0.01), -9)
    yield np.minimum(np.minimum(swag, fall_), over) * 0.6, CLOTH
    d, e = None, None
    for i, (a, b, h) in enumerate(FLOWERS):
        g = float(top(np.array([a]), np.array([b]))[0])
        v = stick(x, y, z, (a, g - 0.05, b), (a + 0.05 * (-1) ** i, g + h, b), 0.018, 0.013)
        for j in range(4):
            v = np.minimum(v, stick(x, y, z, (a, g, b), (a + 0.22 * math.cos(j * 1.7 + i), g + 0.14, b + 0.16 * math.sin(j * 1.7 + i)), 0.02, 0.006))
        d = v if d is None else np.minimum(d, v)
        X, Y, Z = x - a - 0.05 * (-1) ** i, y - g - h, z - b
        Y, Z = spin(Y, Z, 48)
        t = np.arctan2(Z, X)
        r = np.hypot(X, Z)
        v = np.maximum(np.abs(Y - 0.9 * r * r) - 0.012, r - 0.17 * (0.80 + 0.20 * np.abs(np.cos(t * 3)))) * 0.7
        e = v if e is None else np.minimum(e, v)
    yield d, STEM
    yield e, PETAL


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A5462", "#6E4A38", "#E8E0E4", "#4E6A46", "#D8283A")])[m].copy()
    e = m == EARTH
    rock = rough(x * 1.4, z * 1.4, y * 2.0)
    base = np.where(e[:, None], mix(rgb("#5A4654"), rgb("#9A8088"), step(0.42, 0.68, rock)) * (0.72 + 0.5 * rough(x * 6, z * 6, y * 6))[:, None], base)
    crack = e & (np.abs(rough(x * 1.7, z * 1.7, 7.0, 3) - 0.5) < 0.012)
    base = np.where(crack[:, None], base * 0.45, base)
    tuft = e & (rough(x * 1.6, z * 1.6, 9.0) > 0.60) & (n[:, 1] > 0.8) & (chance(np.floor(x * 24), np.floor(z * 12)) < 0.55)
    base = np.where(tuft[:, None], rgb("#6A7050") * (0.7 + 0.5 * chance(np.floor(x * 24), np.floor(z * 12), 2.0))[:, None], base)
    w = m == WOOD
    base = np.where(w[:, None], base * (0.55 + 0.9 * rough(x * 7, y * 1.6, z * 7, 3))[:, None], base)
    for i, (a, b, h) in enumerate(FLOWERS):
        g = float(top(np.array([a]), np.array([b]))[0])
        r = np.sqrt((x - a - 0.05 * (-1) ** i) ** 2 + (y - g - h) ** 2 + (z - b) ** 2)
        base = np.where(((m == PETAL) & (r < 0.045))[:, None], rgb("#241820"), np.where(((m == PETAL) & (r >= 0.045) & (r < 0.065))[:, None], rgb("#F0D8D8"), base))
    return dict(base=base, thin=(m == CLOTH) * 0.7 + (m == PETAL) * 0.6)


sky = fade([(0, "#F0A878"), (0.10, "#C87A7E"), (0.3, "#74587E"), (1, "#2A2444")])
scene = Scene(parts, surface, [((-15, -5, -9), (15, 1.0, 9.5)), ((-5, -1.5, -5), (5, 5.3, 0))], sky, sun=(0.35, 0.34, -0.60), warm="#FFB888", bright=1.35, cool="#7A6CA8", dim=0.75, lamps=[((-3, 5, 9), "#A890C8", 5.0)], steps=170)


def back(o, d):
    x, y, ok = far_away(d)
    c = [(mix(rgb("#8A5A70"), rgb("#C8807C"), step(1, -14, y)), ok & (y < 1.0 + 2.6 * rough(x * 0.10, 4.0) - 1.3)), (rgb("#5E4460"), ok & (y < -4 + 3.4 * rough(x * 0.13, 8.0)))]
    return layer(c)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
# ---- long clouds in scattered pixels, lit from below, that drift very slowly; a gap where the light comes through
clouds_ = []
W, H = 216, 74
xx, yy = np.meshgrid(np.arange(W), np.arange(H))
f = xx / W * 2 * np.pi
for j, (c, seed, thick, y0, alpha, way) in enumerate((("#3A2C4C", 2.0, 0.50, -300, 0.75, 1), ("#5A4060", 5.0, 0.53, -215, 0.75, -1), ("#B06A72", 8.0, 0.60, -150, 0.6, 1))):
    v = rough(np.cos(f) * 1.6 + 5, np.sin(f) * 1.6 + yy / 9.0 + seed, seed, 5)
    v = v - 0.30 * (np.abs(yy - H / 2) / (H / 2)) ** 2 + np.tile(BAYER, (H // 4 + 1, W // 4 + 1))[:H, :W] * 0.05
    clouds_.append(pixels(["".join("x" if q else "." for q in r) for r in v > thick], {"x": c}, 5 / 3, 0.12, shot.at, (0.21, y0 + 0.21), tile=True, alpha=alpha, moves=[move("x", 24, 0, 360 * way / 1, ease="line")]))
rays = [path(poly([(-10 + a, -330), (10 + a, -330), (b + 34, 20), (b - 34, 20)]), "#FFD8B0", 0.14, shot.at, alpha=0.055, moves=[move("alpha", 12, 1, 0.45, 1, phase=i * 0.21)]) for i, (a, b) in enumerate(((20, -150), (26, -60), (34, 30), (42, 120)))]
ash = [pixels(["x"], {"x": "#FFD0B0"}, shot.cell, 0.6, shot.at, (round(-170 + 340 * float(chance(i, 2.0)), 1), 60), moves=[move("y", 24, 0, -260, phase=i / 9, ease="line"), move("alpha", 24, 0, 0.7, 0.4, 0, phase=i / 9), move("x", 8, -6, 6, -6, phase=i * 0.3 % 1)]) for i in range(9)]
write(__file__, [*stars(60, 9, 0.30), *clouds_, *halo(shot.at, [(40, -30, 250)], "#FFC090", 0.42, every=12, depth=0.13), *rays, *layers, *ash, shot.under("#4A3A48")], ["#1E1A36", "#3E3158", "#8A5C78", "#D88A7C", "#F0A878"], [0, 0.28, 0.50, 0.66, 0.78], L, still=3)
