"""Writes live.json: a little room with one corner cut open; the stone on the window sill paints a rainbow on the wall. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
shot = Shot((0.5, 0.64), (30, 26.5, 30), 0, 21, 155, 128)
FLOOR, WALL, TRIM, GLASS, WOOD, QUILT, PILLOW, RUG, POT, LEAF, BOOK, LAMP, SHADE, PANE, BASE, DESK, SCREEN, SILL = range(18)
A = 3.4                                                          # half the width of the room; walls stand at x = -A and z = -A
stone = Stone((-3.22, 2.36, 0.2), 1.75, 90, 0, 0.16)
SUN = (-0.86, 0.36, 0.30)


def parts(x, y, z):
    yield box(x, y + 0.16, z, A + 0.18, 0.16, A + 0.18, 0.02), FLOOR
    yield box(x, y + 0.62, z, A + 0.18, 0.32, A + 0.18, 0.05), BASE
    left = box(x + A + 0.09, y - 2.3, z, 0.10, 2.62, A + 0.18, 0.02)
    hole = box(x + A, y - 2.75, z - 0.2, 0.5, 1.15, 1.35)
    yield np.maximum(left, -hole), WALL
    yield box(x, y - 2.3, z + A + 0.09, A + 0.18, 2.62, 0.10, 0.02), WALL
    yield np.minimum(box(x + A - 0.02, y - 0.14, z, 0.05, 0.14, A), box(x, y - 0.14, z + A - 0.02, A, 0.14, 0.05)), TRIM
    # window: frame, bar and a deep sill
    f = np.maximum(box(x + A, y - 2.75, z - 0.2, 0.15, 1.27, 1.47, 0.02), -box(x + A, y - 2.75, z - 0.2, 0.5, 1.12, 1.32))
    f = np.minimum(f, box(x + A + 0.08, y - 2.75, z - 0.2, 0.05, 1.15, 0.05))
    yield f, TRIM
    yield box(x + A - 0.18, y - 1.58, z - 0.2, 0.36, 0.07, 1.62, 0.02), SILL
    yield box(x + A + 0.16, y - 2.75, z - 0.2, 0.02, 1.14, 1.34), PANE
    yield stone.dist(x, y, z), GLASS
    # the bed along the back wall
    yield box(x - 1.25, y - 0.38, z + 2.35, 2.05, 0.30, 0.98, 0.04), WOOD
    yield box(x - 3.22, y - 0.85, z + 2.35, 0.10, 0.85, 1.02, 0.05), WOOD
    puff = 0.05 * np.sin(x * 5.2) * np.sin(z * 5.2)
    yield (box(x - 0.75, y - 0.78, z + 2.30, 1.60, 0.22, 1.04, 0.16) - puff) * 0.8, QUILT
    yield ball(x - 2.65, y - 1.05, z + 2.4, 0.42, 0.22, 0.72), PILLOW
    # a round rug, a desk with a small screen, a stool, books, a lamp, a plant
    yield np.maximum(np.hypot(x - 0.55, z - 0.75) - 1.55, np.abs(y - 0.03) - 0.035), RUG
    top = box(x + 2.35, y - 1.12, z - 2.45, 0.92, 0.06, 0.82, 0.02)
    legs = box(np.abs(x + 2.35) - 0.82, y - 0.55, np.abs(z - 2.45) - 0.72, 0.055, 0.55, 0.055)
    yield np.minimum(top, legs), DESK
    yield np.minimum(box(x + 2.75, y - 1.66, z - 2.45, 0.07, 0.36, 0.56, 0.03), box(x + 2.75, y - 1.24, z - 2.45, 0.05, 0.12, 0.10)), DESK
    yield box(x + 2.665, y - 1.66, z - 2.45, 0.02, 0.29, 0.49), SCREEN
    yield np.minimum(tube(np.hypot(x + 0.95, z - 2.45), y - 0.66, 0.36, 0.07, 0.04), tube(np.hypot(x + 0.95, z - 2.45), y - 0.3, 0.06, 0.3)), WOOD
    d = None
    for i in range(9):
        h = 0.26 + 0.12 * float(chance(i, 2.0))
        e = box(x + 1.55 - i * 0.145, y - 3.12 - h, z + 3.18, 0.062, h, 0.17, 0.01)
        d = e if d is None else np.minimum(d, e)
    yield d, BOOK
    yield box(x + 0.85, y - 3.06, z + 3.14, 0.95, 0.05, 0.26, 0.01), WOOD
    yield np.minimum(tube(np.hypot(x + 2.9, z + 2.9), y - 0.05, 0.28, 0.05), stick(x, y, z, (-2.9, 0, -2.9), (-2.9, 2.35, -2.9), 0.035)), LAMP
    yield np.maximum(np.abs(np.hypot(x + 2.9, z + 2.9) - 0.42 + (y - 2.4) * 0.35) - 0.03, np.abs(y - 2.45) - 0.27) * 0.8, SHADE
    q = np.hypot(x - 2.75, z - 2.7)
    yield turned(q, y, [(0, 0.26), (0.30, 0.36), (0.52, 0.40), (0.58, 0.38)]), POT
    d = None
    for i in range(13):
        g, s = i * 2.4, 0.45 + 0.4 * float(chance(i, 5.0))
        e = stick(x, y, z, (2.75, 0.5, 2.7), (2.75 + s * 0.5 * math.cos(g), 1.1 + 0.6 * float(chance(i, 6.0)), 2.7 + s * 0.5 * math.sin(g)), 0.03)
        e = np.minimum(e, ball(x - 2.75 - s * math.cos(g), y - 1.25 - 0.7 * float(chance(i, 6.0)), z - 2.7 - s * math.sin(g), 0.26, 0.12, 0.26))
        d = e if d is None else np.minimum(d, e)
    yield d * 0.8, LEAF


def cast(p):
    """The rainbow: sunlight through the stone, spread wide on what it meets."""
    s = np.array(SUN) / np.linalg.norm(SUN)
    x, y, z = p.T
    # it leaves the stone as a fan and lands on the back wall, over the bed
    b = (x - 1.0) * 0.62 + (y - 2.35) * 1.0
    r = np.hypot(x + 1.9, (y - 0.55) * 1.0)
    return rainbow(1 - (r - 2.25) / 1.15), step(2.15, 2.4, r) * step(3.5, 3.25, r) * (z < -3.0) * (y > 0.8) * step(4.2, 3.4, y + x * 0.25)


def surface(p, n, m):
    x, y, z = p.T
    tab = ("#C98F5E", "#8FA6C8", "#F6EFE4", "#FFFFFF", "#A8683C", "#E86A7A", "#FFF6EA", "#F2C35A", "#E87E4A", "#4FA05A", "#FFFFFF", "#5A5A78", "#FFE2A8", "#BFE8FF", "#6A4A5E", "#D9A46C", "#2A3A6A", "#FFFBF2")
    base = np.stack([rgb(c) for c in tab])[m].copy()
    f = m == FLOOR
    i = np.floor(z / 0.42)
    seam = (np.abs(np.modf(np.abs(z + 42) / 0.42)[0] - 0.5) > 0.45) | (np.abs(np.modf(np.abs(x / 1.9 + chance(i, 2.0)) + 9)[0] - 0.5) > 0.48)
    base = np.where(f[:, None], base * (0.80 + 0.32 * chance(i, np.floor(x / 1.9 + chance(i, 2.0))))[:, None] * np.where(seam, 0.68, 1)[:, None], base)
    w = m == WALL
    s = np.where(np.abs(n[:, 0]) > 0.6, z, x)
    a, b = np.modf(np.abs(s + 30) / 0.62)[0] - 0.5, np.modf(np.abs(y + 0.31 * (np.floor(np.abs(s + 30) / 0.62) % 2) + 6) / 0.62)[0] - 0.5
    dots = w & (np.hypot(a, b) < 0.14) & (np.abs(n[:, 1]) < 0.5)
    base = np.where(dots[:, None], rgb("#B8C8E4"), base)
    base = np.where((w & (n[:, 1] > 0.5))[:, None], rgb("#F6EFE4"), base)
    q = m == QUILT
    k = (np.floor(x / 0.42) + np.floor(z / 0.42)) % 3
    base = np.where(q[:, None], np.stack([rgb(c) for c in ("#E86A7A", "#FFF2E0", "#5AA0D8")])[k.astype(int)], base)
    r = np.hypot(x - 0.55, z - 0.75)
    base = np.where(((m == RUG))[:, None], rainbow(np.floor(r / 0.2216) / 6.5) * 0.62 + 0.08, base)
    b_ = m == BOOK
    base = np.where(b_[:, None], rainbow(chance(np.round((x + 1.55) / 0.145), 7.0)) * 0.7 + 0.03, base)
    c, k = cast(p)
    lit = base * (0.50 + 0.25 * n[:, 2:3]) * V(0.9, 0.9, 1.05) + c * 0.62
    emit = np.where((m == GLASS)[:, None], stone.look(p, n, 1.12, dark="#B8C4E8"), np.where((k > 0.05)[:, None], mix(base * V(0.55, 0.52, 0.62), lit, k), 0))
    emit = np.where((m == PANE)[:, None], mix(rgb("#FFF0D0"), rgb("#8AD0FF"), (y - 1.6) / 2.0) * 1.2, emit)
    emit = np.where((m == SHADE)[:, None], rgb("#FFE0A0") * 1.05, emit)
    line = (np.abs(np.modf(y / 0.10)[0] - 0.5) < 0.22) & (chance(np.floor(y / 0.10), 3.0) * 0.8 + 0.1 > (2.9 - z) / 0.9)
    emit = np.where((m == SCREEN)[:, None], np.where(line[:, None], rainbow(chance(np.floor(y / 0.10), 8.0)), rgb("#22305A")), emit)
    return dict(base=base, gloss=f * 0.3, thin=(m == LEAF) * 0.4, emit=emit)


sky = fade([(0, "#F6D8E0"), (1, "#A8B8F0")])
scene = Scene(parts, surface, [((-3.7, -1.0, -3.7), (3.7, 5.0, 3.7))], sky, sun=(0.25, 0.75, 0.62), warm="#FFE8CC", bright=0.95, cool="#A8A4E0", dim=0.85, lamps=[((-2.9, 2.3, -2.7), "#FFC070", 1.0), ((-2.6, 2.6, 0.2), "#FFF0D0", 1.7)], airy=(GLASS, PANE))
back = None
pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
s_ = shot.spot
def place(x, y, z):
    """Where a point of the room is on the screen, from the corner view."""
    e, t = np.array(shot.eye, float), np.array([0, shot.floor, 0], float)
    f = t - e
    rise, f[1] = f[1], 0
    far = np.linalg.norm(f)
    f /= far
    rt = np.array([-f[2], 0, f[0]])
    q = np.array([x, y, z], float) - e
    k = far / (q @ f)
    return round(float(q @ rt * k * shot.scale * shot.cell), 1), round(float(-(q[1] * k - rise) * shot.scale * shot.cell), 1)


gx, gy = place(*stone.at)
AREA = (int(243 + gx / shot.cell - 26), int(shot.up + gy / shot.cell - 26), 52, 52)
sheet = palette(pic, mask, AREA, 90)
layers = shot.cut(sheet, sheet.rows(pic, mask, 0.03), 0.4)
more = living(shot, scene, back, sheet, pic, mask, AREA, 0.41, 18, 12, 0.06)
air = []
for i in range(12):                                              # dust in the sun, from the window into the room
    a = [place(-3.0 + 4.4 * t, 2.9 - 1.3 * t + 0.6 * float(chance(i, 1.0)), -0.7 + 1.8 * float(chance(i, 2.0))) for t in (0, 1)]
    air.append(pixels(["x"], {"x": "#FFFFFF"}, shot.cell, 0.6, shot.at, a[0], moves=[move("x", 24, 0, a[1][0] - a[0][0], phase=i / 12, ease="line"), move("y", 24, 0, a[1][1] - a[0][1], phase=i / 12, ease="line"), move("alpha", 24, 0, 0.9, 0.5, 0.9, 0, phase=i / 12)]))
bow = place(1.0, 2.9, -3.3)
shade = [path(oval(0, 218, 170 - 14 * i, 26 - 3 * i), "#6A4A90", 0.2, shot.at, alpha=0.10) for i in range(4)]
write(__file__, [*shade, *layers, *more, *halo(shot.at, [(*place(-3.0, 2.6, 0.2), 80)], "#FFF0C8", 0.22, every=12, depth=0.45, levels=4), *air, *glints(shot.at, [(gx - 6, gy - 14, 4), (bow[0], bow[1], 2), (bow[0] + 40, bow[1] + 20, 2)], shot.cell)], ["#7C7CCC", "#A88CD0", "#E0A8C8", "#F0BCC0"], [0, 0.4, 0.75, 1], L, still=1)
