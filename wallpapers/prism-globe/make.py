"""Writes live.json: a snow globe on a wooden table, with the stone among small snowy pines. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
shot = Shot((0.5, 0.80), (0, 2.9, 14), 0, 42, 206, 118)
TABLE, BASE, BRASS, SNOW, PINE, GLASS, TRUNK, CONE, CLOTH = range(9)
MID, R = 2.72, 1.98
stone = Stone((0.0, 2.66, -0.15), 2.05, 8, 0, 0.18)
PINES = [(-1.02, -0.30, 1.25), (1.04, -0.40, 1.10), (-0.62, -0.95, 1.5), (0.70, -1.00, 1.4), (-1.12, 0.45, 0.66), (1.14, 0.45, 0.60)]
FLOORY = 1.62


def parts(x, y, z):
    yield y + 0.0, TABLE
    r = np.hypot(x, z)
    a = np.arctan2(z, x)
    yield turned(r, y, [(0, 1.62), (0.10, 1.72), (0.24, 1.70), (0.34, 1.50), (0.62, 1.42), (0.86, 1.50), (0.98, 1.56), (1.06, 1.50)]), BASE
    yield np.minimum(np.hypot(r - 1.50, y - 1.06) - 0.075, np.hypot(r - 1.68, y - 0.17) - 0.045), BRASS
    # inside: a hill of snow, small pines, the stone
    q = ball(x, y - MID, z, R - 0.05)
    yield np.maximum(q, y - FLOORY + 0.16 * r * r * 0.3 - 0.06 * np.sin(x * 3 + 1) * np.cos(z * 2.6)) * 0.8, SNOW
    d, t = None, None
    for a_, b, h in PINES:
        k = np.clip((y - FLOORY - 0.02) / h, 0, 1)
        ring = np.modf(k * 4.0)[0]
        w = 0.40 * h * (1 - k) * (0.72 + 0.42 * (1 - ring)) + 0.01
        c = np.arctan2(z - b, x - a_)
        e = np.maximum(np.hypot(x - a_, z - b) - w * (1 + 0.10 * np.sin(c * 9)), np.maximum(FLOORY + 0.02 - y, y - FLOORY - h)) * 0.55
        d = e if d is None else np.minimum(d, e)
        e = np.maximum(np.hypot(x - a_, z - b) - 0.05, np.abs(y - FLOORY) - 0.2)
        t = e if t is None else np.minimum(t, e)
    yield d, PINE
    yield t, TRUNK
    yield stone.dist(x, y, z), GLASS
    # on the table: two pine cones and a folded cloth
    for a_, b, s, lean in ((-2.45, 1.0, 1.0, 62), (2.35, 1.35, 0.85, -70)):
        X, Y = spin(x - a_, y - 0.34 * s, lean)
        Z = z - b
        v = np.clip(Y / s / 0.95 + 0.5, 0, 1)
        g = np.arctan2(Z, X)
        scale = np.modf(v * 6 + 0.5 * (np.floor((g + 3.1416) / 0.7854 + v * 0) % 2))[0]
        yield np.maximum(np.hypot(X, Z) - s * 0.36 * np.sin(np.pi * np.clip(0.12 + 0.86 * v, 0, 1)) ** 0.8 * (0.72 + 0.36 * scale), np.abs(Y) - 0.48 * s) * 0.5, CONE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A5236", "#6A3424", "#EDB548", "#F0F4FF", "#2E6E50", "#FFFFFF", "#5A3A28", "#8A5A3A", "#B8344A")])[m].copy()
    f = m == TABLE
    i = np.floor((z + 40) / 1.15)
    seam = np.abs(np.modf((z + 40) / 1.15)[0] - 0.5) > 0.482
    grain = rough(x * 0.9 + i * 7, z * 9.0, i * 3.0)
    base = np.where(f[:, None], base * (0.62 + 0.75 * grain)[:, None] * np.where(seam, 0.45, 1)[:, None], base)
    w = m == BASE
    base = np.where(w[:, None], base * (0.75 + 0.6 * rough(np.arctan2(z, x) * 2, y * 9, 4.0))[:, None], base)
    snow = (m == PINE) & ((rough(x * 7, y * 7, z * 7) + n[:, 1] * 0.25 > 0.66))
    base = np.where(snow[:, None], rgb("#EAF2FF"), base)
    base = np.where(((m == CONE) & (chance(np.floor(x * 20), np.floor(y * 20), np.floor(z * 20)) > 0.86))[:, None], rgb("#F0F4FF"), base)
    near = np.exp(-np.hypot(x - 0.1, z) * 0.7)
    c = rainbow(np.clip((1.3 - x) / 2.6, 0, 1))
    base = np.where((m == SNOW)[:, None], mix(base, c * 0.95 + 0.12, near * 0.75), base)
    # what the globe throws on the table: a bright, colored spot
    g = np.hypot((x - 1.9) / 1.7, (z - 1.7) / 0.85)
    base = np.where(f[:, None], base + rainbow((x - 0.4) / 3.2) * (0.42 * np.exp(-g * g * 1.6) * (0.5 + 0.9 * rough(x * 3, z * 3)))[:, None], base)
    # a name plate without a name: only the stone, engraved
    u, v = x / 0.36, (y - 0.60) / 0.36
    plate = w & (z > 0) & (np.abs(x) < 0.46) & (np.abs(y - 0.60) < 0.19)
    base = np.where(plate[:, None], rgb("#EDB548"), base)
    k = tri(x / 0.26, (y - 0.59) / 0.26)
    base = np.where((plate & (np.abs(k) < 0.10))[:, None], rgb("#7A4A1E"), base)
    return dict(base=base, metal=((m == BRASS) | plate) * 0.9, gloss=w * 0.8 + f * 0.35, thin=(m == SNOW) * 0.2, emit=np.where((m == GLASS)[:, None], stone.look(p, n, 1.12, dark="#6A78A8"), 0))


sky = fade([(0, "#FFC890"), (0.4, "#A87090"), (1, "#3A3468")])
scene = Scene(parts, surface, [((-14, -0.08, -4), (14, 0.02, 6)), ((-3.3, 0, -2.1), (3.2, 1.2, 2.1)), ((-2, 1.0, -2), (2, 3.95, 2))], sky, sun=(-0.6, 0.62, 0.52), warm="#FFD8A8", bright=1.0, cool="#7C78C0", dim=0.72, lamps=[((-3.4, 3.4, 2.6), "#FFB060", 2.0), ((0.4, 2.8, 1.4), "#F0F0FF", 0.8)], airy=(GLASS,))


def back(o, d):
    """A dim room: lights out of focus, and the edge of the globe."""
    x, y, ok = far_away(d)
    c, a = np.zeros((len(o), 3), F), np.zeros(len(o), bool)
    c[:] = mix(np.broadcast_to(rgb("#2C2450"), c.shape), rgb("#6A4060"), step(24, -8, y))
    for i in range(24):
        p, q, r = -62 + 124 * chance(i, 1.0), 1 + 15 * chance(i, 2.0), 1.3 + 1.7 * chance(i, 3.0)
        e = np.hypot(x - p, y - q) / r
        c += rainbow(chance(i, 4.0) * 0.45)* (step(1, 0.86, e) * (0.20 + 0.16 * step(0.6, 1, e)))[:, None]
    return c, ok & (y > -22)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
# ---- the glass of the globe itself, painted over everything: rim, window light, a second shine
mx, my = shot.spot(0, MID, 0)
x, y = np.meshgrid(np.arange(W) + 0.5 - W / 2, shot.up - np.arange(H) - 0.5)
q, w = (x - mx / shot.cell) / (R * shot.scale), (y + my / shot.cell) / (R * shot.scale)
r = np.hypot(q, w)
over_ = np.clip(np.exp(-((r - 0.985) / 0.022) ** 2) * (0.35 + 0.65 * np.clip(-q * 0.6 + w * 0.8, 0, 1)) + 0.30 * step(0.72, 1.0, r) * (r < 1), 0, 1) * (w > -0.86)
win = (np.abs(r - 0.80) < 0.075) & (np.abs(np.degrees(np.arctan2(w, q)) - 140) < 22) & (np.abs(np.degrees(np.arctan2(w, q)) - 140) > 1.6)
low = (np.abs(r - 0.88) < 0.03) & (np.abs(np.degrees(np.arctan2(w, q)) + 28) < 16)
over_ = np.maximum(over_, win * 0.62 + low * 0.4)
pic = pic + (np.array([0.93, 0.96, 1.0]) - pic) * over_[..., None]
WALL = "#241E44"
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 46, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
AREA = (190, 72, 106, 88)
sheet = palette(pic, mask, AREA, 90, ("#FFFFFF", WALL))
rows = sheet.rows(pic, mask, 0.03)
rows[0] = SIGNS[len(sheet.pal) - 1] * W
layers = shot.cut(sheet, rows, 0.4)
inner = mask & (r < 0.72)
SWINGS = living(shot, scene, back, sheet, pic, inner, AREA, 0.41, 15, 12, 0.08)
# ---- snow that falls inside only: each flake keeps to its own upright line through the globe
snow = []
rad = R * shot.scale * shot.cell
for i in range(26):
    a = (chance(i, 1.0) * 2 - 1) * 0.80
    top, bottom = my - rad * math.sqrt(1 - a * a) * 0.90, my + rad * 0.50
    every = (8, 12, 6)[i % 3]
    snow.append(pixels(["x"] if i % 3 else ["xx", "xx"], {"x": ("#FFFFFF", "#DCEBFF", "#FFF0E0", "#E8DCFF")[i % 4]}, shot.cell if i % 3 else shot.cell * 0.8, 0.6, shot.at, (round(mx + float(a) * rad * 0.94, 1), round(float(top), 1)), moves=[move("y", every, 0, round(float(bottom - top), 1), phase=chance(i, 2.0), ease="line"), move("x", every / 2, -3, 3, -3, phase=chance(i, 3.0)), move("alpha", every, (0, 0), (0.12, 0.95), (0.88, 0.95), (1, 0), phase=chance(i, 2.0))]))
write(__file__, [path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.4, shot.at), *layers, *SWINGS, *snow, *glints(shot.at, [(-30, my - 26, 3), (28, my + 14, 2), (0, my - 48, 2)], shot.cell), shot.under("#4A2C28")], [WALL, WALL], [0, 1], L, still=1)
