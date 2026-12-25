"""Writes live.json: a chapel window of leaded glass: a white dove, rays, and twelve small flames; its light falls on the altar and the floor. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.79), (0, 3.0, 15), 0, 37, 226, 122)
FLOOR, CLOTH, GOLD, WAX, STONE, PEW, TRIM = range(7)
WALLZ, MID, R = -3.0, 3.95, 1.95
CANDLES = [(-1.05, 0.62), (-0.72, 0.46), (0.72, 0.46), (1.05, 0.62)]


def dove(u, v):
    """The distance to a white dove that comes down with open wings, and its feathers. About 2 wide."""
    s = np.abs(u)
    body = np.hypot(u / 0.155, (v + 0.02) / 0.34) - 1
    head = np.hypot(u, v + 0.40) - 0.105
    beak = np.maximum(s - 0.035 * np.clip((v + 0.58) / 0.09, 0, 1), np.abs(v + 0.53) - 0.05)
    k = np.clip(s / 0.98, 0, 1)
    top_ = 0.12 + 0.42 * np.sin(k * 2.5) - 0.10 * k
    low = top_ - (0.36 - 0.10 * k) - 0.10 * np.abs(np.sin(k * 17)) * k
    wing = np.maximum(np.maximum(v - top_, low - v), s - 0.98)
    tail = np.maximum(np.maximum(s - 0.07 - 0.36 * np.clip(v - 0.22, 0, 1), 0.22 - v), v - 0.60 + 0.35 * s + 0.03 * np.cos(s * 40))
    d = np.minimum(np.minimum(np.minimum(body * 0.15, head), beak), np.minimum(wing, tail))
    line = np.minimum(np.abs(np.abs(v - top_ + 0.14)) - 0.008, np.where(wing < 0, np.abs(np.modf(k * 7.5)[0] - 0.5) * 0.13 - 0.008 + 0.06 * (v > top_ - 0.14), 9))
    line = np.where((body > 0) & (head > 0), line, 9)
    line = np.minimum(line, np.where((tail < 0) & (v > 0.30), np.abs(np.modf(s / 0.075 + 0.5)[0] - 0.5) * 0.075 - 0.006, 9))
    return d, line


def window(x, y):
    """Color, lead and distance from the middle of the round window."""
    X, Y = x, y - MID
    r, a = np.hypot(X, Y), np.arctan2(Y, X)
    u, v = X / 1.02, (Y - 0.05) / 1.02
    d, feather = dove(u, -v * -1)
    n_ = 24
    k = a / (2 * np.pi) * n_
    seg = np.floor(k)
    f = np.abs(np.modf(np.abs(k + 48))[0] - 0.5)
    ringed = np.floor((r + 0.14 * np.where(seg % 2 == 0, 1, -1)) / 0.42)
    col = np.where((r < 0.95)[:, None], mix(rgb("#FFF2B0"), rgb("#FFB43A"), r / 0.95), np.where((seg % 2 == 0)[:, None], rgb("#E8442E"), rgb("#F08A2A")))
    col = np.where(((r > 1.30))[:, None], np.where((seg % 2 == 0)[:, None], rgb("#A81E3C"), rgb("#C8302E")), col)
    line = np.minimum((0.5 - f) * 2 * np.pi / n_ * r - 0.016, np.minimum(np.abs(r - 0.95) - 0.02, np.abs(r - 1.30) - 0.022))
    # twelve flames in the outer ring
    w = 2 * np.pi / 12
    b = a - np.pi / 12 - np.round((a - np.pi / 12) / w) * w
    p, q = r * np.sin(b), r * np.cos(b) - 1.60
    fl = np.hypot(p / (0.125 * np.clip(1 - (q - 0.0) / 0.26, 0.05, 1.0) ** 0.8), np.where(q > 0, 0, q / 0.155)) - 1
    fl = np.maximum(fl * 0.10, q - 0.25)
    col = np.where((fl < 0)[:, None], mix(rgb("#FFF0A0"), rgb("#FFA024"), np.clip((q + 0.1) / 0.3, 0, 1)), col)
    line = np.where(fl < 0, 9, line)
    line = np.minimum(line, np.abs(fl) - 0.016)
    white = rgb("#F6F4FF") * (0.86 + 0.20 * rough(u * 5, v * 5, 1.0))[:, None]
    col = np.where((d < 0)[:, None], white, col * (0.70 + 0.55 * rough(x * 2.6, y * 2.6, 3.0))[:, None])
    line = np.where(d < 0, feather, line)
    line = np.minimum(line, np.abs(d) - 0.020)
    line = np.minimum(line, np.abs(r - R) - 0.05)
    eye = np.hypot(np.abs(u) - 0.05, v + 0.42) < 0.018
    return np.where(eye[:, None], rgb("#2A2028"), col), line, r


SUN = (0.0, 0.62, -0.70)


def cast(p):
    s = np.array(SUN) / np.linalg.norm(SUN)
    t = (WALLZ - p[:, 2]) / s[2]
    col, line, r = window(p[:, 0] + s[0] * t, p[:, 1] + s[1] * t)
    return col, step(-0.02, 0.05, line) * step(R, R - 0.08, r) * (t > 0)


def parts(x, y, z):
    s = np.abs(x)
    yield y, FLOOR
    yield np.minimum(box(x, y - 0.08, z + 2.0, 2.7, 0.08, 1.0, 0.01), box(x, y - 0.24, z + 2.2, 2.3, 0.08, 0.75, 0.01)), STONE
    # the altar under a red cloth with a gold hem
    fold = 0.018 * np.sin(x * 17) * np.clip((1.18 - y) / 0.5, 0, 1)
    yield np.maximum(box(x, y - 0.78, z + 2.35 - fold, 1.48, 0.47, 0.40, 0.03), -9), CLOTH
    yield box(x, y - 1.262, z + 2.35, 1.52, 0.022, 0.44, 0.01), TRIM
    d, w = None, None
    for a, h in CANDLES:
        q = np.hypot(x - a, z + 2.4)
        e = turned(q, y - 1.28, [(0, 0.11), (0.03, 0.11), (0.06, 0.04), (0.14, 0.055), (0.20, 0.03), (0.26, 0.07), (0.28, 0.07)])
        d = e if d is None else np.minimum(d, e)
        e = tube(q, y - 1.54 - h / 2, 0.042, h / 2, 0.01)
        w = e if w is None else np.minimum(w, e)
    # a plain cross between them
    c = np.minimum(np.minimum(box(x, y - 1.72, z + 2.4, 0.030, 0.42, 0.022, 0.008), box(x, y - 1.90, z + 2.4, 0.19, 0.030, 0.022, 0.008)), turned(np.hypot(x, z + 2.4), y - 1.28, [(0, 0.15), (0.03, 0.15), (0.07, 0.05), (0.11, 0.03)]))
    yield np.minimum(d, c), GOLD
    yield w, WAX
    # the ends of the benches on both sides of the aisle
    for b in (1.2, 3.2, 5.2):
        e = np.maximum(box(s - 3.05, y - 0.52, z - b, 0.07, 0.62, 0.42, 0.05), -9)
        e = np.minimum(e, np.minimum(box(s - 5.6, y - 0.48, z - b + 0.05, 2.5, 0.035, 0.32, 0.01), box(s - 5.6, y - 0.86, z - b - 0.30, 2.5, 0.28, 0.035, 0.01)))
        yield e, PEW


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B89C8A", "#C0202E", "#EDB548", "#FBF2DC", "#C8B4A8", "#7A4A30", "#F6EEDC")])[m].copy()
    f = m == FLOOR
    a, b = (x + z) * 0.7071 / 0.62, (x - z) * 0.7071 / 0.62
    u, v = np.modf(np.abs(a + 40))[0], np.modf(np.abs(b + 40))[0]
    dark = (np.floor(a) + np.floor(b)) % 2 == 0
    tile_ = np.where(dark[:, None], rgb("#8A6A6A"), rgb("#D8C4B0")) * (0.8 + 0.3 * rough(x * 3, z * 3))[:, None]
    base = np.where(f[:, None], np.where((np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) < 0.035)[:, None], rgb("#5A4448"), tile_), base)
    c = m == CLOTH
    hem = c & ((np.abs(y - 0.42) < 0.03) | (y < 0.37) & (np.modf(np.abs(x + 9) * 14)[0] < 0.6) | (np.abs(y - 0.50) < 0.010))
    base = np.where(hem[:, None], rgb("#F0C050"), base)
    # a small flame in gold on the cloth
    q, p_ = y - 0.80, np.abs(x)
    fl = (np.hypot(p_ / (0.13 * np.clip(1 - q / 0.26, 0.05, 1) ** 0.8), np.where(q > 0, 0, q / 0.15)) < 1) & (q < 0.25)
    fi = (np.hypot(p_ / (0.075 * np.clip(1 - (q + 0.03) / 0.16, 0.05, 1) ** 0.8), np.where(q > -0.03, 0, (q + 0.03) / 0.09)) < 1) & (q < 0.13)
    base = np.where((c & fl & ~fi & (z > -2.1))[:, None], rgb("#F4C858"), base)
    w = m == PEW
    base = np.where(w[:, None], base * (0.6 + 0.8 * rough(x * 2, y * 14, z * 2, 3))[:, None], base)
    col, k = cast(p)
    k = k * np.clip(n @ (np.array(SUN) / np.linalg.norm(SUN)) * 1.4, 0, 1) * (z > -1.6)
    lit = base * (np.array([0.44, 0.34, 0.44]) * (0.5 + 0.5 * np.clip(n[:, 1], 0, 1))[:, None]) + (base * 1.3 + 0.08) * col * (k * 1.1)[:, None]
    return dict(base=base, metal=(m == GOLD) * 0.95, gloss=f * 0.4 + w * 0.3, thin=(m == WAX) * 0.5, emit=np.where((k > 0.04)[:, None], lit, 0))


sky = fade([(0, "#8A5060"), (1, "#3A2440")])
scene = Scene(parts, surface, [((-14, -0.08, -3), (14, 0.34, 9)), ((-1.7, 0.2, -3), (1.7, 2.7, -1.8)), ((-9, 0, 0.6), (9, 1.3, 5.8))], sky, sun=SUN, warm="#FFD8A8", bright=0.40, cool="#A07898", dim=0.72, lamps=[((x, 1.75 + h, -2.2), "#FFB860", 0.9) for x, h in CANDLES] + [((0, 3.4, 1.0), "#FFB080", 1.8)])
WALL = "#3A1C34"


def back(o, d):
    with np.errstate(divide="ignore", invalid="ignore"):
        t = (WALLZ - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * t, o[:, 1] + d[:, 1] * t
    col, line, r = window(x, y)
    glow = np.exp(-np.clip(r - R, 0, 9) / 1.3)
    i = np.floor(y / 0.55)
    a = x / 1.15 + 0.5 * (i % 2)
    joint = (np.abs(np.modf(np.abs(a + 40))[0] - 0.5) > 0.475) | (np.abs(np.modf(np.abs(y + 55) / 0.55)[0] - 0.5) > 0.455)
    b = rgb("#7A4A58") * (0.76 + 0.34 * chance(np.floor(a), i) + 0.3 * rough(x * 4, y * 4))[:, None] * np.where(joint, 0.62, 1)[:, None] * (0.55 + 0.95 * glow)[:, None]
    # slim columns that carry an arch around the window
    s = np.abs(x)
    col_ = (np.abs(s - 2.75) < 0.17) & (y < MID) | (np.abs(r - 2.75) < 0.17) & (y >= MID)
    q = np.where(y < MID, (s - 2.75) / 0.17, (r - 2.75) / 0.17)
    b = np.where(col_[:, None], rgb("#C89A90") * (0.40 + 0.42 * np.sqrt(np.clip(1 - q * q, 0, 1)) + 0.3 * glow)[:, None], b)
    b = np.where(((np.abs(s - 2.75) < 0.26) & (np.abs(y - MID + 0.1) < 0.12))[:, None], rgb("#E0B8A4") * 0.8, b)
    b = mix(b, np.broadcast_to(rgb(WALL), b.shape), step(5.4, 6.9, y))
    ring = (r > R) & (r < R + 0.30)
    v = np.modf(np.abs(np.arctan2(y - MID, x) + 9) / (np.pi / 12))[0]
    rim = rgb("#D8B8AC") * (0.62 + 0.35 * step(R + 0.30, R, r))[:, None] * np.where((v < 0.05) | (v > 0.95), 0.6, 1)[:, None]
    pane = mix(col * 1.2 + 0.02, np.broadcast_to(rgb("#241420"), col.shape), step(0.015, -0.015, line))
    return np.where(ring[:, None], rim, np.where((r <= R)[:, None], pane, b)), np.ones(len(x), bool)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 26, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = Sheet([(pic, mask), (pic[10:160, 160:326], mask[10:160, 160:326])], 90, keep=("#F6F4FF", WALL))
rows = sheet.rows(pic, mask)
rows[0] = SIGNS[len(sheet.pal) - 1] * W
layers = shot.cut(sheet, rows, 0.4)
fire = []
for i, (a, h) in enumerate(CANDLES):
    x, y = shot.spot(a, 1.56 + h, -2.4)
    fire += burning(shot.at, (x, y), shot.cell * 0.6, 0.9, i * 0.29 % 1, 0.7, 1.0)
c = shot.spot(0, MID, WALLZ)
rays = []
for i in range(5):
    a = -1.5 + 0.75 * i
    p0, p1 = shot.spot(a - 0.30, MID, WALLZ), shot.spot(a + 0.30, MID, WALLZ)
    g0, g1 = shot.spot(a - 0.42, 0.3, 0.9), shot.spot(a + 0.42, 0.3, 0.9)
    rays.append(path(poly([p0, p1, g1, g0]), ("#FF9A50", "#FFC860", "#FFF4C8", "#FFC860", "#FF9A50")[i], 0.5, shot.at, alpha=0.09, moves=[move("alpha", 12, 1, 0.35, 1, phase=i * 0.17)]))
air = []
for i in range(16):
    air.append(pixels(["x"], {"x": ("#FFE0A0", "#FFFFFF")[i % 2]}, shot.cell, 0.7, shot.at, (round(-95 + 190 * float(chance(i, 4.0)), 1), round(c[1] + 60, 1)), moves=[move("y", 24, 0, 190, phase=i / 16, ease="line"), move("alpha", 24, 0, 0.9, 0.4, 0.9, 0, phase=i / 16), move("x", 8, -5, 5, -5, phase=i * 0.37 % 1)]))
write(__file__, [path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.4, shot.at), *layers, *rays, *halo(shot.at, [(c[0], c[1], 175)], "#FFC070", 0.22, every=6, depth=0.45), *fire, *halo(shot.at, [(*shot.spot(a, 1.7 + h, -2.4), 40) for a, h in CANDLES], "#FFB45A", 0.30, every=3, depth=0.6, levels=3), *air, shot.under("#6A4A4C")], [WALL, WALL], [0, 1], L, still=2)
