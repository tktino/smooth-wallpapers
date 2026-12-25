"""Writes live.json: Lag BaOmer: a tall bonfire in a clearing, log seats, a guitar and potatoes in foil. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

def big_fire(at, off, cell, w=64, h=92, many=12, every=1.2, depth=0.6, seed=1.0):
    """A tall fire: many pictures, drawn from noise that climbs and comes back to its start."""
    X, Y = np.meshgrid((np.arange(w) + 0.5) / w * 2 - 1, 1 - (np.arange(h) + 0.5) / h)
    out = []
    for i in range(many):
        t = i / many
        a = 2 * np.pi * t
        # two copies of climbing noise, crossfaded, so that the last picture leads into the first
        def field(u):
            return rough(X * 2.6 + seed, Y * 3.0 - u * 3.2 + 9, seed + 2, 4)
        v = field(t) * (1 - t) + field(t - 1) * t
        v = 0.5 + (v - 0.5) / math.sqrt((1 - t) ** 2 + t ** 2)
        sway = 0.10 * np.sin(Y * 5 - a) * Y
        k = np.abs(X - sway) / (0.92 * (1 - Y) ** 0.62 * (0.55 + 0.45 * np.clip(Y * 6, 0, 1)) + 0.02)
        heat = 1.18 - k ** 1.6 * 0.85 - Y * 0.62 + (v - 0.5) * (1.5 + 1.6 * Y)
        heat = heat + (np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w] - 0.5) * 0.10
        out.append(["".join("." if q < 0.34 else "d" if q < 0.42 else "r" if q < 0.56 else "o" if q < 0.72 else "y" if q < 0.92 else "w" for q in r) for r in heat])
    return frames(out, {"d": "#A83220", "r": "#E8552A", "o": "#FF9230", "y": "#FFCE52", "w": "#FFF4C8"}, cell, every, depth, at, off, (0.5, 1))


L = 24
shot = Shot((0.5, 0.735), (0, 2.6, 15), 0, 38, 190, 160)
EARTH, LOG, STONE, SEAT, BODY, NECK, FOIL, NEEDLE, TRUNK, BLANKET = range(10)
PINES = [(-3.9, -5.0, 5.6), (4.2, -5.4, 6.0), (-6.4, -6.5, 6.4), (6.9, -6.2, 6.2), (-2.0, -8.5, 6.0), (2.3, -8.8, 6.2), (-9.5, -6, 6.2), (10, -6.4, 6.4), (0.1, -10.5, 6.2), (-4.8, -10.5, 6.6), (5.0, -10.5, 6.8)]


def lie(x, z):
    return 0.14 * rough(x * 0.6, z * 0.6, 2.0) + 0.04 * rough(x * 3, z * 3, 5.0) - 0.05


def parts(x, y, z):
    yield (y - lie(x, z)) * 0.8, EARTH
    # logs leaned together, and a ring of stones
    d = None
    for i in range(9):
        a = i * 0.698 + 0.2
        e = stick(x, y, z, (1.18 * math.cos(a), 0.0, 1.0 * math.sin(a)), (-0.16 * math.cos(a), 1.95 + 0.25 * math.sin(i * 2.3), -0.14 * math.sin(a)), 0.13, 0.085)
        d = e if d is None else np.minimum(d, e)
    yield d + 0.03 * (rough(x * 6, y * 6, z * 6, 2) - 0.5), LOG
    a = np.arctan2(z, x)
    w = 6.28319 / 18
    k = np.round(a / w)
    q = k * w
    r = 1.62
    yield ball(x - r * np.cos(q), y - 0.10, z - r * np.sin(q), 0.25, 0.19, 0.22) + 0.10 * (rough(x * 3, y * 3, z * 3, 2) - 0.5), STONE
    # log seats around it
    s = None
    for a_, b, c, e_ in ((-2.75, 1.6, -1.65, 3.3), (2.75, 1.6, 1.65, 3.3), (-3.1, -1.2, -2.2, -2.4), (3.1, -1.2, 2.2, -2.4)):
        e = stick(x, y, z, (a_, 0.24, b), (c, 0.24, e_), 0.27)
        s = e if s is None else np.minimum(s, e)
    yield np.maximum(s + 0.03 * (rough(x * 4, y * 4, z * 4, 2) - 0.5), -y - 0.02), SEAT
    # a guitar that leans on the seat
    X, Y, Z = x - 1.36, y - 0.10, z - 4.05
    Y, Z = Y * 0.93 + Z * -0.36 * -1, Z * 0.93 - Y * 0.36 * -1
    X, Y = spin(X, Y, -8)
    wst = np.minimum(np.hypot(X, Y - 0.30) - 0.30, np.hypot(X, Y - 0.72) - 0.225)
    wst = melt(np.hypot(X, Y - 0.30) - 0.30, np.hypot(X, Y - 0.72) - 0.225, 0.14)
    yield np.maximum(wst, np.abs(Z) - 0.075) * 0.85, BODY
    yield np.minimum(box(X, Y - 1.20, Z - 0.07, 0.042, 0.42, 0.028, 0.008), np.minimum(box(X, Y - 1.72, Z - 0.05, 0.075, 0.12, 0.022, 0.01), box(X, Y - 0.27, Z - 0.085, 0.12, 0.022, 0.018, 0.004))), NECK
    d = None
    for a, b, r in ((-0.75, 2.35, 0.15), (-0.42, 2.55, 0.13), (-0.62, 2.72, 0.12), (0.15, 2.45, 0.13)):
        e = ball(x - a, y - 0.12, z - b, r * 1.25, r * 0.85, r) + 0.035 * (rough(x * 14, y * 14, z * 14, 2) - 0.5)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.8, FOIL
    fold = 0.02 * np.sin(x * 14 + z * 5)
    yield np.maximum(np.maximum(np.abs(np.hypot((z - 2.45 - (x + 2.2) * 1.55) * 0.55, y - 0.24) - 0.31 - fold) - 0.02, np.abs(x + 2.2) - 0.36), 0.08 - y) * 0.6, BLANKET
    d, t = None, None
    for i, (a, b, h) in enumerate(PINES):
        X, Z = x - a, z - b
        k = np.clip((y - 0.7) / (h - 0.7), 0, 1)
        g = np.arctan2(Z, X)
        row = k * 8 + 0.3 * np.sin(g * 5 + i)
        f = np.modf(np.abs(row) + 1)[0]
        edge = 1.45 * (1 - k) ** 0.9 * (0.62 + 0.45 * (1 - f)) + 0.03
        e = np.maximum(np.hypot(X, Z) - edge - 0.16 * (rough(x * 5, y * 5, z * 5, 2) - 0.5), np.maximum(0.7 - y, y - h)) * 0.45
        d = e if d is None else np.minimum(d, e)
        e = np.maximum(np.hypot(X, Z) - 0.17, y - 2)
        t = e if t is None else np.minimum(t, e)
    yield d, NEEDLE
    yield t, TRUNK


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#7A6248", "#4A3226", "#9A8E88", "#8A6444", "#D88A3A", "#5A3422", "#E4E8F0", "#3E6A50", "#5A4034", "#B83A4A")])[m].copy()
    e = m == EARTH
    r = np.hypot(x, z)
    ash = step(2.4, 1.0, r)
    grass = e & (rough(x * 0.8, z * 0.8, 4.0) + (r - 3.4) * 0.12 > 0.52)
    base = np.where(e[:, None], mix(rgb("#8A6E50"), rgb("#4A4040"), ash) * (0.75 + 0.45 * rough(x * 7, z * 7))[:, None], base)
    base = np.where(grass[:, None], rgb("#6A8448") * (0.55 + 0.8 * chance(np.floor(x * 24), np.floor(z * 11)))[:, None], base)
    w = (m == LOG) | (m == SEAT) | (m == TRUNK)
    base = np.where(w[:, None], base * (0.6 + 0.8 * rough(x * 8, y * 8, z * 8, 3))[:, None], base)
    end = (m == SEAT) & (n[:, 2] > 0.75) & (np.abs(z - 3.3) < 0.35)
    ring = 0.75 + 0.25 * np.sin(np.hypot(np.abs(x) - 1.65, y - 0.24) * 70)
    base = np.where(end[:, None], rgb("#D8A870") * ring[:, None], base)
    base = np.where((m == NEEDLE)[:, None], base * (0.5 + 1.0 * rough(x * 5, y * 6, z * 5))[:, None], base)
    # guitar: sound hole, edge, strings
    X, Y = x - 1.36, (y - 0.10) * 0.93 + (z - 4.05) * 0.36
    X, Y = spin(X, Y, -8)
    b = m == BODY
    hole = np.hypot(X, Y - 0.56)
    base = np.where((b & (hole < 0.085) & (n[:, 2] > 0.3))[:, None], rgb("#241410"), np.where((b & (np.abs(hole - 0.105) < 0.012))[:, None], rgb("#5A2A1A"), base * np.where(b, 0.85 + 0.3 * rough(X * 16, Y * 2), 1)[:, None]))
    base = np.where((b & (n[:, 2] < 0.3))[:, None], rgb("#7A3A1E"), base)
    base = np.where(((b | (m == NECK)) & (np.abs(X) < 0.011) & (Y > 0.27) & (Y < 1.62) & (n[:, 2] > 0.3))[:, None], rgb("#F4E8D0"), base)
    k = m == BLANKET
    s = np.modf(np.abs(x + 9) / 0.16)[0]
    base = np.where(k[:, None], np.where((s < 0.25)[:, None], rgb("#F0D8A0"), np.where((s < 0.5)[:, None], rgb("#2E6A8A"), base)), base)
    coal = (m == LOG) & (rough(x * 7, y * 7, z * 7, 2) > 0.60) & (y < 1.4)
    return dict(base=base, metal=(m == FOIL) * 0.7, gloss=b * 0.5, thin=(m == NEEDLE) * 0.15, emit=np.where(coal[:, None], rgb("#FF6A20") * 1.1, 0))


sky = fade([(0, "#4A4A8A"), (0.2, "#2C2E6A"), (1, "#0E1034")])
scene = Scene(parts, surface, [((-16, -0.1, -13), (16, 0.25, 9)), ((-3.6, 0, -2.2), (3.6, 2.6, 4.8)), ((-12, 0, -12.5), (12.5, 7.0, -3.4))], sky, sun=(0.35, 0.65, 0.35), warm="#8A9AE0", bright=0.28, cool="#5A62B0", dim=0.45, lamps=[((0, 1.7, 0.4), "#FF9A48", 4.2), ((0, 0.9, 1.7), "#FF8A3A", 1.6), ((-0.6, 2.2, 6.5), "#FFA860", 1.1)], steps=130)


def back(o, d):
    x, y, ok = far_away(d)
    return layer([(rgb("#1E2452"), ok & (y > -2) & (y < 7 + 7 * rough(x * 0.06, 2.0) + 2.5 * np.abs(np.modf(np.abs(x + 90) / 1.7)[0] - 0.5))), (rgb("#26283A"), ok & (y < 0.4))])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)

fx, fy = shot.spot(0, 0.22, 0.9)
fire = big_fire(shot.at, (round(fx, 1), round(fy, 1)), shot.cell, 58, 92, 9)
sparks = []
for i in range(20):
    a = float(chance(i, 2.0))
    t = (4, 6, 8)[i % 3]
    sparks.append(pixels(["x"], {"x": ("#FFD070", "#FF9A40", "#FFF0B0")[i % 3]}, shot.cell, 0.65, shot.at, (round(fx - 34 + 68 * a, 1), round(fy - 70, 1)), moves=[move("y", t, 0, -150 - 60 * a, phase=i / 20, ease="line"), move("x", t, 0, 14, -10, 18, phase=i / 20), move("alpha", t, 0, 1, 0.8, 0, phase=i / 20)]))
light = halo(shot.at, [(fx, fy - 60, 180)], "#FF9A48", 0.42, every=3, depth=0.55, levels=4)
write(__file__, [*stars(130, 8, 0.6), *layers, *light, *fire, *sparks, shot.under("#4A3A30")], ["#0C0E30", "#1E2058", "#3A3C7C", "#4A4A8A"], [0, 0.35, 0.60, 0.72], L, still=3)
