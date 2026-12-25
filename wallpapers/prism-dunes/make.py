"""Writes live.json: the stone stands in rippled sand at sunrise and throws its colors toward us. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
shot = Shot((0.5, 0.80), (0, 2.5, 13), 0, 40, 196, 122)
SAND, GLASS = range(2)
SUN = (0.42, 0.50, -0.86)
stone = Stone((0.0, 1.50, 0.0), 3.7, 14, 4, 0.17)


def ground(x, z):
    far = 0.55 * np.sin(x * 0.23 + 1.0) * np.clip(-z / 8, 0, 1.6) + 1.3 * np.clip((-z - 9) / 10, 0, 2) * (0.6 + 0.5 * np.sin(x * 0.16 + z * 0.10))
    wind = np.sin(z * 5.2 + x * 1.5 + 3.0 * rough(x * 0.35, z * 0.35, 1.0)) * 0.035
    foot = 0.30 * np.exp(-(x * x * 0.5 + (z + 0.1) ** 2 * 1.4))
    return far + wind + foot


def parts(x, y, z):
    yield (y - ground(x, z)) * 0.72, SAND
    yield stone.dist(x, y, z), GLASS


def surface(p, n, m):
    x, y, z = p.T
    base = mix(np.broadcast_to(rgb("#D98A5E"), p.shape), rgb("#F2B98A"), rough(x * 2, z * 2)) * (0.86 + 0.24 * chance(np.floor(x * 34), np.floor(z * 34)))[:, None]
    c, k = stone.cast(p, SUN, 0.04)
    s = (m == SAND) & (z > -0.3)
    base = np.where(s[:, None], mix(base, c * (base.sum(1) * 0.85)[:, None], k * 0.85), base)
    glow = np.where(s[:, None], c * (k * 0.10)[:, None], 0)
    lit = base * (0.42 + 0.55 * np.clip(n[:, 1], 0, 1))[:, None] + glow
    emit = np.where((m == GLASS)[:, None], stone.look(p, n, 1.12, dark="#C8A8C8"), np.where((s & (k > 0.05))[:, None], lit, 0))
    return dict(base=base, emit=emit)


sky = fade([(0, "#FFC59A"), (0.15, "#F6A0A0"), (0.5, "#9A86CC"), (1, "#4A5AA8")])
scene = Scene(parts, surface, [((-30, -0.6, -34), (30, 5, 9)), ((-2.2, -0.5, -1.4), (2.2, 3.9, 1.4))], sky, sun=SUN, warm="#FFC890", bright=1.25, cool="#A070B8", dim=0.72, airy=(GLASS,))


def back(o, d):
    x, y, ok = far_away(d)
    r = np.hypot(x - 15, y - 9.5)
    return layer([(rgb("#FFF6DC") * 1.4, ok & (r < 5.0))])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = palette(pic, mask, (165, 34, 160, 260), 90, ("#FFFFFF",))
layers = shot.cut(sheet, sheet.rows(pic, mask, 0.03), 0.4)
more = living(shot, scene, back, sheet, pic, mask, (165, 34, 160, 260), 0.41, 14, 12, 0.07)
sun_ = shot.spot(15 / 100 * 13, 2.5 + 9.5 / 100 * 13, 0)
air = motes(shot.at, shot.cell, 12, 340, -190, 150, ("#FFE9C0", "#FFFFFF"), 0.6, 24, 5, 0.7)
write(__file__, [*halo(shot.at, [(sun_[0], sun_[1], 130)], "#FFE2B0", 0.5, every=12, depth=0.1), *layers, *more, *air, *glints(shot.at, [(-46, -170, 4), (6, -236, 3), (62, -60, 3)], shot.cell), shot.under("#A8604A")], ["#3E4C9C", "#7A6CBC", "#D890A8", "#FFC59A"], [0, 0.32, 0.54, 0.68], L, still=1)
