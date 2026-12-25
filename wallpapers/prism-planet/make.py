"""Writes live.json: the stone as a planet, with a ring of splinters and a small moon. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 48
shot = Shot((0.5, 0.60), (0, 4.1, 20), 0, 27, 110, 105)
GLASS, RING, MOON, ROCK = range(4)
stone = Stone((0.0, 0.42, 0.0), 4.2, 6, 8, 0.30)
TILT, LEAN = 14.0, 0.0
ROCKS = [(3.0 + 2.6 * float(chance(i, 1.0)), float(chance(i, 2.0)) * 6.283, 0.05 + 0.13 * float(chance(i, 3.0)) ** 2) for i in range(46)]


def flat(x, y, z):
    x, y = spin(x, y, TILT)
    return x, y, z


def parts(x, y, z):
    yield stone.dist(x, y, z), GLASS
    X, Y, Z = flat(x, y, z)
    r = np.hypot(X, Z)
    gap = np.minimum(np.abs(r - 4.05) - 0.07, np.abs(r - 5.0) - 0.05)
    yield np.maximum(np.maximum(np.abs(Y) - 0.012, np.abs(r - 4.35) - 1.35), -gap) * 0.8, RING
    d = None
    for a, t, s in ROCKS:
        e = ball(X - a * math.cos(t), Y, Z - a * math.sin(t), s, s * 0.8, s) - 0.02
        d = e if d is None else np.minimum(d, e)
    yield d, ROCK


def surface(p, n, m):
    x, y, z = p.T
    X, Y, Z = flat(x, y, z)
    r, t = np.hypot(X, Z), np.arctan2(Z, X)
    band = 0.35 + 0.75 * noise(r * 13, 2.0) * (0.75 + 0.5 * chance(np.floor(r * 40), np.floor(t * 60)))
    hue = rainbow((r - 3.0) / 2.7)
    # the stone keeps the sun off a part of the ring, and throws its colors on another
    c, k = stone.cast(p, scene.sun, 0.12)
    ring = mix(rgb("#E8DCF4"), hue, np.full(len(x), 0.45)) * band[:, None]
    ring = mix(ring, c * 1.1, k * 0.85)
    emit = np.where((m == GLASS)[:, None], stone.look(p, n, 1.1, dark="#3A3C70"), np.where((m == RING)[:, None], ring + 0.004, 0))
    return dict(base=np.broadcast_to(rgb("#C8B8D8"), p.shape), emit=emit)


sky = fade([(0, "#1C1848"), (1, "#0A0A28")])
scene = Scene(parts, surface, [((-6.2, -2.2, -6.2), (6.2, 2.9, 6.2))], sky, sun=(-0.75, 0.42, 0.30), warm="#FFE8D0", bright=1.5, cool="#5048A0", dim=0.35, airy=(GLASS,), steps=150)
back = None
pic, cover, _ = shot.take(scene, back)
mask = cover > 0.45
AREA = (170, 30, 150, 140)
sheet = palette(pic, mask, AREA)
layers = shot.cut(sheet, sheet.rows(pic, mask, 0.03), 0.4)
more = living(shot, scene, back, sheet, pic, mask, AREA, 0.41, 14, 12, 0.08)


# ---- splinters that go around in the ring: in front of the stone they are near, behind it they are hidden
def spot(r, t):
    X, Z = r * math.cos(t), r * math.sin(t)
    x, y = X * math.cos(math.radians(TILT)), X * math.sin(math.radians(TILT))
    return shot.spot(x, y, Z)


bits = []
for i in range(12):
    r, p = 3.15 + 2.4 * float(chance(i, 11.0)), i / 12
    way = [spot(r, 2 * math.pi * k / 48) for k in range(49)]
    shape = (["x"], [".x.", "xox", ".x."], [".x", "xo", "x."])[i % 3]
    hide = []
    for k in range(49):
        X, Y = way[k]
        a, b = X / (stone.s * shot.scale * shot.cell), -(Y / (shot.scale * shot.cell) + stone.at[1]) / stone.s
        behind = math.sin(2 * math.pi * k / 48) < 0 and float(tri(np.array([a]), np.array([b]))[0]) < 0.12
        hide.append((k / 48, 0 if behind else 1))
    bits.append(pixels(shape, {"x": ("#FFFFFF", "#FFE0B0", "#B8E8FF", "#E8C8FF")[i % 4], "o": "#FFFFFF"}, shot.cell, 0.6, shot.at, moves=[move("x", 48, *[round(w[0], 1) for w in way], phase=p, ease="line"), move("y", 48, *[round(w[1], 1) for w in way], phase=p, ease="line"), move("alpha", 48, *hide, phase=p, ease="line")]))
# ---- a cratered moon, high on the right, and clouds of far dust
n_ = 30
x, y = np.meshgrid((np.arange(n_ * 3) + 0.5) / n_ / 1.5 - 1, 1 - (np.arange(n_ * 3) + 0.5) / n_ / 1.5)
rr = np.hypot(x, y)
z = np.sqrt(np.clip(1 - rr * rr, 0, 1))
pit = sum(np.exp(-((np.hypot(x - a, y - b) - s) / 0.05) ** 2) * 0.35 - 0.30 * (np.hypot(x - a, y - b) < s) for a, b, s in ((-0.3, 0.3, 0.2), (0.2, -0.1, 0.27), (-0.35, -0.4, 0.15), (0.45, 0.45, 0.13), (0.0, 0.65, 0.1), (0.05, -0.65, 0.14)))
c = rgb("#D8CCE8") * (np.clip(-0.62 * x + 0.45 * y + 0.55 * z, 0.03, 1) * (0.85 + 0.35 * pit) * (0.8 + 0.4 * rough(x * 4, y * 4)))[..., None]
part = lambda v: v.reshape(n_, 3, n_, 3, -1).mean((1, 3))
ms = Sheet([(part(tone(c * 1.3)), part((rr < 1)[..., None])[..., 0] > 0.5)], 16)
moon = pixels(ms.rows(part(tone(c * 1.3)), part((rr < 1)[..., None])[..., 0] > 0.5, 0.05), ms.ink, shot.cell, 0.25, shot.at, (112, 178), moves=[move("y", 24, -5, 5, -5)])
dust = [*halo(shot.at, [(-120, 90, 190), (-30, 190, 150), (-230, -40, 160)], "#6A3CC0", 0.42, every=12, depth=0.05), *halo(shot.at, [(150, 40, 170), (260, 150, 170)], "#2C64C0", 0.34, every=24, depth=0.06, levels=4)]
write(__file__, [*stars(130, 8, 0.6), *[{**l, "seed": 31, "count": 230, "between": [0.38, 1.0]} for l in stars()], *dust, moon, *layers, *more, *bits, *glints(shot.at, [(-52, -58, 4), (6, -110, 3), (70, 40, 3)], shot.cell)], ["#050514", "#0C0A2C", "#120E3A", "#070618"], [0, 0.4, 0.68, 1], L, still=1)
