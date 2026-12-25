"""Writes live.json: the stone floats in a cave among crystals of every color. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
shot = Shot((0.5, 0.77), (0, 2.6, 13), 0, 40, 210, 126)
GLASS, ROCK, CRYSTAL = range(3)
stone = Stone((0.0, 2.75, 0.0), 2.9, 10, 0, 0.18)
SHARDS = []
for i in range(64):
    r = [float(chance(i, k, 2.0)) for k in range(6)]
    side = -1 if i % 2 else 1
    a = side * (0.7 + 5.6 * r[0])
    SHARDS.append((a, -0.1 + 0.10 * abs(a), 1.6 - 3.8 * r[1] - 0.12 * abs(a), side * (4 + 26 * r[2]) * -1, -18 + 30 * r[3], (0.6 + 1.9 * r[4] ** 1.6) * (1.15 if abs(a) > 1.9 else 0.42), 0.14 + 0.18 * r[5]))


def parts(x, y, z):
    yield stone.dist(x, y, z), GLASS
    e = 0.75 * (rough(x * 0.7, y * 0.7, z * 0.7) - 0.5) + 0.16 * np.abs(rough(x * 2.6, y * 2.6, z * 2.6, 3) - 0.5)
    low = y + 0.10 - 0.09 * np.abs(x) ** 1.35 + e * 0.6
    hall = 5.3 - np.hypot(x * 0.92, (y - 0.4) * 1.08) + e * 1.4
    yield np.minimum(low, np.maximum(np.minimum(hall, z + 5.5 + e * 2), -9)) * 0.55, ROCK
    d = None
    for a, b, c, lean, tip, long, wide in SHARDS:
        e = shard(x, y, z, a, b, c, lean, tip, long, wide)
        d = e if d is None else np.minimum(d, e)
    yield d, CRYSTAL


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#FFFFFF", "#8A7CB4", "#FFFFFF")])[m] * (0.55 + 0.8 * rough(x * 2.5, y * 2.5, z * 2.5))[:, None]
    hue = np.clip((3.0 - x) / 6.0 + 0.10 * np.sin(z * 2.2 + x), 0, 1)
    c = m == CRYSTAL
    face = np.abs(n @ V(0.45, 0.55, 0.7))
    near = np.exp(-np.hypot(x, y - 2.7) * 0.20)
    tint = rainbow(hue)
    body = tint * (0.10 + 0.95 * face ** 2 * near * 1.7)[:, None] + (np.clip(n @ V(-0.4, 0.7, 0.59), 0, 1) ** 10 * 0.9)[:, None]
    body = body * (0.55 + 0.5 * step(-0.2, 1.8, y))[:, None]
    emit = np.where((m == GLASS)[:, None], stone.look(p, n, 1.2, dark="#3A3A70"), np.where(c[:, None], body, 0))
    return dict(base=mix(base, tint, near * 0.30 * (m == ROCK)), emit=emit)


sky = fade([(0, "#2A2458"), (1, "#0C0A24")])
scene = Scene(parts, surface, [((-9, -0.8, -7), (9, 6.2, 4.5))], sky, sun=(0.1, 0.8, 0.5), warm="#8A90E0", bright=0.40, cool="#4A48A0", dim=0.60, lamps=[((0, 2.9, 1.6), "#E8E0FF", 2.2), ((1.9, 3.3, 0.6), "#FF9A50", 1.6), ((1.6, 1.4, 0.8), "#38C8FF", 1.6), ((-1.7, 1.5, 0.6), "#A060FF", 1.8)], airy=(GLASS,), steps=130)
back = None
pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
DARK = "#0B0920"
flat = np.array([int(DARK[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5 - 2) / 50, 0, 1)[:, None, None]
k = k * np.clip((H - np.arange(H) - 0.5) / 45, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
mask = mask & (pic.max(-1) > 0.135)
sheet = palette(pic, mask, (175, 55, 140, 125), 90, ("#FFFFFF", DARK))
layers = shot.cut(sheet, sheet.rows(pic, mask, 0.03), 0.4)
more = living(shot, scene, back, sheet, pic, mask, (175, 55, 140, 125), 0.41, 14, 12, 0.08)
c = shot.spot(*stone.at)
air = motes(shot.at, shot.cell, 16, 320, -320, 60, ("#FFD0A0", "#A0E8FF", "#E0B0FF", "#FFFFFF"), 0.7, 24, 7, 0.9)
write(__file__, [*layers, *more, *halo(shot.at, [(c[0] + 34, c[1] - 6, 120)], "#C8B0FF", 0.22, every=6, depth=0.42), *air, *glints(shot.at, [(c[0] - 44, c[1] - 30, 4), (c[0] + 4, c[1] - 76, 3), (-120, -60, 3), (128, -80, 3), (92, 10, 2)], shot.cell), shot.under(DARK)], [DARK, DARK], [0, 1], L, still=1)
