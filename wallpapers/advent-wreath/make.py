"""Writes live.json: the fourth Sunday of Advent: a wreath of fir with three violet candles and a rose one. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L, A, C, W, UP, DOWN = 12, (0.5, 0.60), 1.5, 540, 150, 220
R = 1.75                                                        # decimetres
CANDLES = [(-1.24, -1.24, 1.55), (1.24, -1.24, 1.7), (-1.24, 1.24, 1.2), (1.24, 1.24, 1.35)]   # x, z, height; the third is the rose one
FIR, NEEDLE, WAX, BERRY, CONE, WOOD, RIBBON, GOLD = range(8)
BERRIES = [(R * math.cos(a) + dx, 0.62 + dy, R * math.sin(a) + dz) for a in (0.15, 1.2, 1.95, 2.9, 3.75, 4.75, 5.6) for dx, dy, dz in ((0, 0, 0.12), (0.17, -0.03, 0.05), (0.07, 0.09, -0.08))]
CONES = [((R + 0.15) * math.cos(a), 0.5, (R + 0.15) * math.sin(a), a) for a in (0.55 + 1.05, 2.4, 4.2, 5.1, 6.1 + 0.42)]


def parts(x, y, z):
    yield box(x, y + 0.15, z - 0.6, 14, 0.14, 4.0, 0.03), WOOD
    r, a = np.hypot(x, z), np.arctan2(z, x)
    q = np.hypot(r - R, y - 0.32) - 0.30
    yield q + 0.09 * (rough(a * 16, y * 9, r * 9, 2) - 0.4), FIR
    # needles: twigs that repeat around the ring, in several leaning layers
    for k, (many, lean, up, long) in enumerate(((60, 0.55, 0.15, 0.62), (64, -0.6, 0.45, 0.58), (58, 0.5, 0.95, 0.56), (62, -0.5, 1.35, 0.52), (58, 0.6, 1.9, 0.54), (62, -0.55, 2.4, 0.56), (58, 0.5, 2.85, 0.6))):
        w = 6.28319 / many
        mid, u, v, d0 = np.round((a + k * 0.05) / w), r - R, y - 0.32, None
        for near in (-1, 0, 1):
            i = mid + near
            b = (a + k * 0.05 - i * w) * r
            i = i % many
            g = up + (chance(i, k) - 0.5) * 0.7
            s = long * (0.8 + 0.5 * chance(i, k, 5))
            dx, dy, dz = math.cos(lean) * np.cos(g), np.sin(g) * math.cos(lean), math.sin(lean)
            t = np.clip(u * dx + v * dy + b * dz, 0.1, s)
            d = np.sqrt((u - dx * t) ** 2 + (v - dy * t) ** 2 + (b - dz * t) ** 2) - 0.040 * (1 - t / s * 0.6)
            d0 = d if d0 is None else np.minimum(d0, d)
        yield d0 * 0.85, NEEDLE
    for i, (cx, cz, h) in enumerate(CANDLES):
        r = np.hypot(x - cx, z - cz)
        yield turned(r, y, [(0.5, 0.27), (0.56, 0.27), (0.62 + h - 0.05, 0.265), (0.62 + h, 0.2)]), WAX
        yield turned(r, y - 0.60, [(-0.08, 0.3), (0, 0.42), (0.05, 0.43), (0.08, 0.3)]), GOLD
        yield ball(x - cx - 0.255, y - 0.5 - h * 0.86, z - cz - 0.08, 0.04, 0.16), WAX
    d = None
    for b in BERRIES:
        v = ball(x - b[0], y - b[1], z - b[2], 0.105)
        d = v if d is None else np.minimum(d, v)
    yield d, BERRY
    for cx, cy, cz, t in CONES:
        u, w = spin(x - cx, z - cz, math.degrees(t) + 70)
        r, f = np.hypot(y - cy, w), np.arctan2(y - cy, w)
        k = (u + 0.42) / 0.84
        fat = 0.27 * np.sqrt(np.clip(1 - np.clip(k * 1.15 - 0.3, -0.5, 1) ** 2, 0, 1))
        yield (np.maximum(r - fat + 0.045 * np.abs(np.sin(f * 4 + np.floor(k * 7) * 0.8)) + 0.05 * (np.modf(np.abs(k) * 7)[0]), np.abs(u) - 0.42)) * 0.55, CONE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#17351F", "#3F7A42", "#4A1FB4", "#D01E2C", "#8A5A34", "#7A4A2C", "#C81E3A", "#E0A83A")])[m].copy()
    g = rough(x * 5, y * 5, z * 5)
    green = m == NEEDLE
    base = np.where(green[:, None], mix(rgb("#1E5A34"), rgb("#B4DC86"), np.clip((np.hypot(np.hypot(x, z) - R, y - 0.32) - 0.34) / 0.42 + (g - 0.5) * 0.5, 0, 1)), base)
    rose = (m == WAX) & (np.hypot(x - CANDLES[2][0], z - CANDLES[2][1]) < 0.4)
    base = np.where(rose[:, None], rgb("#F08AA8"), base)
    plank = z / 0.78 + 40
    j = np.floor(plank)
    grain = rough(x * 0.45 + j * 7, z * 6, j)
    ring = 0.5 + 0.5 * np.sin(grain * 26)
    seam = np.abs(np.modf(plank)[0] - 0.5) > 0.475
    wood = mix(rgb("#4E2A18"), rgb("#A8683A"), grain * 0.75 + ring * 0.22) * (0.8 + 0.35 * chance(j))[:, None]
    base = np.where((m == WOOD)[:, None], np.where(seam[:, None], rgb("#24120A"), wood), base)
    base = np.where((m == CONE)[:, None], base * (0.5 + 0.9 * np.clip(n[:, 1], 0, 1) + 0.3 * g)[:, None], base)
    top = np.zeros(len(p), F)
    for cx, cz, h in CANDLES:
        top = np.maximum(top, np.where(np.hypot(x - cx, z - cz) < 0.4, np.clip((y - 0.62 - h * 0.45) / (h * 0.55), 0, 1), 0))
    base = base * (1 + top ** 2 * 1.2 * (m == WAX))[:, None] + np.where(rose[:, None], rgb("#FF9A8A"), rgb("#8A50FF")) * (top ** 3 * 0.35 * (m == WAX))[:, None]
    return dict(base=base, metal=(m == GOLD) * 0.95, gloss=(m == BERRY) * 1.0 + (m == WAX) * 0.35 + (m == WOOD) * 0.35, thin=(m == WAX) * 0.6)


room = fade([(0, "#6A4A50"), (0.3, "#343A5E"), (1, "#1A2240")])
scene = Scene(parts, surface, [((-14, -0.4, -3.5), (14, 0.02, 4.7)), ((-2.7, -0.05, -2.7), (2.7, 2.6, 2.7))], room, sun=(-0.4, 0.62, 0.65), warm="#FFCB94", bright=0.45, cool="#6A7AC0", dim=0.42, lamps=[((x, 0.95 + h, z), "#FFA24A", 1.5) for x, z, h in CANDLES])
K = 50


def window(o, d):
    """A wall with a frosty window; outside it is night and it snows on the firs."""
    b = (-9 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    c = mix(rgb("#3A3A5E"), rgb("#6A5058"), np.clip(1 - np.abs(y + 1) / 5, 0, 1)) * (0.94 + 0.06 * np.sign(np.sin(x * 4.2)))[:, None]
    return c, (y < 30) & (y < -0.6)


pic, cover, _ = scene.picture(W, UP + DOWN, (0, 8.2, 13.5), (0, 0.7, 0), K, (0.5, UP / (UP + DOWN)))
sheet = Sheet([(pic, cover > 0.5)], keep=("#E02838", "#F08AA8", "#7A48B8", "#FFE9A8"))
layers = sheet.cut(sheet.rows(pic, cover > 0.5), C, 0.3, A, (0, 0), (0.5, UP / (UP + DOWN)))
spot = lambda x, y, z: (x * 13.5 / (13.5 - z) * K * C, -((y - 8.2) * 13.5 / (13.5 - z) + 7.5) * K * C)
flames, shine = [], []
for i, (x, z, h) in enumerate(CANDLES):
    u, v = spot(x, 0.66 + h, z)
    shine.append((u, v - 14, 120))
    flames += burning(A, (u, v + 4), C, 0.95 + 0.1 * (z > 0), i * 0.29)
layers = [*layers, *halo(A, shine), *flames, path(rect(-2000, DOWN * C - 2, 4000, 900), "#3A2014", 0.3, A)]
write(__file__, layers, ["#141A38", "#222A50", "#3E3A5E", "#6A4A50"], [0, 0.26, 0.42, 0.52], L, still=1)
