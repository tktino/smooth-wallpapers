"""Writes live.json: the stone as tall as a hill, in a still lake with ice, under northern lights. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
shot = Shot((0.5, 0.735), (0, 1.8, 15), 0, 36, 190, 136)
GLASS, ICE, SNOW = range(3)
stone = Stone((0.0, 1.95, -1.0), 4.7, -10, 0, 0.18)
FLOES = [(-5.2, 2.6, 1.5), (3.8, 3.8, 1.2), (-1.7, 5.0, 0.95), (6.8, 1.4, 1.7), (-8.6, 0.3, 1.9), (1.3, 6.6, 0.75), (-3.7, 7.2, 0.8), (9.8, 3.8, 1.3), (-10.4, 4.5, 1.3), (4.4, 7.3, 0.8)]


def parts(x, y, z):
    yield stone.dist(x, y, z), GLASS
    d = None
    for i, (a, b, r) in enumerate(FLOES):
        t = np.arctan2(z - b, x - a)
        e = np.maximum(np.hypot(x - a, (z - b) * 1.15) - r * (0.82 + 0.16 * np.sin(t * 3 + i) + 0.08 * np.sin(t * 7 + i * 2)), np.abs(y - 0.03) - 0.10) * 0.6
        d = e if d is None else np.minimum(d, e)
    yield d, ICE
    # broken ice pushed up around its foot
    d = None
    for i in range(19):
        a = -2.9 + i * 0.32
        e = shard(x, y, z, a, -0.1, -0.35 + 0.9 * chance(i, 2.0), -a * 9 + 24 * (chance(i, 1.0) - 0.5), -14 * chance(i, 5.0), (0.35 + 0.95 * chance(i, 3.0) ** 2) * (0.7 + 0.12 * abs(a)), 0.15 + 0.10 * chance(i, 4.0))
        d = e if d is None else np.minimum(d, e)
    yield d, SNOW


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#FFFFFF", "#B8D4F0", "#8CC4E8")])[m] * (0.75 + 0.45 * rough(x * 2, y * 2 + z * 2, 3.0))[:, None]
    c, k = spill((x - stone.at[0]) / stone.s, np.zeros_like(x) - 0.1, 0.9)
    near = np.exp(-np.hypot(x * 0.55, z + 1) * 0.32)
    emit = np.where((m == GLASS)[:, None], stone.look(p, n, 1.1, dark="#3A5080"), 0)
    base = base + rainbow((x + 3.2) / -6.4 + 1) * (near * 0.55 * (m != GLASS))[:, None]
    return dict(base=base, gloss=(m == ICE) * 0.4, emit=emit)


sky = fade([(0, "#2C6A88"), (0.2, "#204A80"), (0.5, "#16285E"), (1, "#0A1238")])
scene = Scene(parts, surface, [((-13, 0, -3.2), (13, 1.3, 9)), ((-3.4, 0, -2.6), (3.4, 5.6, 0.6))], sky, sun=(-0.4, 0.6, 0.5), warm="#A8F0D8", bright=0.75, cool="#5A6AC8", dim=0.75, water=0.0, deep="#0A1C40", ripple=0.6)


def back(o, d):
    x, y, ok = far_away(d)
    a, on1 = mountains(x, y, 19, 14, 17, 2.0, "#9CC8E0", "#38508C", "#24346C", "#2E5A84", 0.5)
    b, on2 = mountains(x, y, 11, 9, 11, 5.0, "#C8E8F0", "#40609C", "#1E2E62", "#2C5078", 0.45)
    return layer([(a * 0.75, ok & on1 & (y > 0)), (b * 0.8, ok & on2 & (y > 0)), (rgb("#1A2C58"), ok & (y > 0) & (y < 0.4 + 0.7 * rough(x, 3.0)))])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = palette(pic, mask, (168, 20, 150, 172), 90, ("#FFFFFF",))
rows = sheet.rows(pic, mask, 0.03)
layers = shot.cut(sheet, rows, 0.4)
more = living(shot, scene, back, sheet, pic, mask, (168, 20, 150, 172), 0.41, 14, 12, 0.09)
# ---- curtains of light: bands that fade upward, in scattered pixels, and drift against each other
curtains = []
for j, (color, y0, tall, a, w) in enumerate((("#3CF0A0", 82, 54, 1.0, 0.9), ("#A070F0", 62, 46, 2.6, 1.3))):
    W, H = 144, 96
    xx, yy = np.meshgrid(np.arange(W), np.arange(H))
    f = xx / W * 2 * np.pi
    edge = y0 + 5 * np.sin(f + a) + 3 * np.sin(2 * f + a * 2)
    ray = 0.55 + 0.45 * np.sin(f * 9 + 2 * np.sin(f * 2 + a)) * np.sin(f * 4 + a)
    k = np.where(yy < edge, np.exp(-(edge - yy) / (tall * 0.42 * (0.6 + ray))), np.exp(-(yy - edge) / 3.0)) * ray * step(0, 20, yy)
    for level in range(2):
        on = k * 2.4 + np.tile(BAYER, (24, 36)) > level + 0.55
        curtains.append(pixels(["".join("x" if c else "." for c in r) for r in on], {"x": color}, 2.5, 0.12, (0.5, 0.40), (0, 0), tile=True, alpha=0.34, moves=[move("x", 24, 0, 360 * (1 if j % 2 else -1), ease="line"), move("alpha", (8, 12, 6, 24)[j], 1, 0.45, 1, phase=j * 0.3)]))
write(__file__, [*stars(130, 8, 0.6), *curtains, *layers, *more, *glints(shot.at, [(-58, -262, 4), (70, -90, 3), (0, -330, 3)], shot.cell), shot.under("#0C1C40")], ["#070C28", "#0E1C50", "#1C4A78", "#2C6A88"], [0, 0.34, 0.56, 0.72], L, still=1)
