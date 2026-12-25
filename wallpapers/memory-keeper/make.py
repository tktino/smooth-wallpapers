"""Writes live.json: a robot on a ladder puts a shining cube back on an endless shelf; other cubes come flying home by themselves. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 2.0, 12), 0, 46, 235, 95)
WALL, SHELF, CUBE, LADDER, FLOOR, HELD, CART, RUG = range(8)
bot = Robot(0.35, 1.32, 0.42, -22, hands=((-0.70, 0.80, 0.20), (0.36, 0.44, 0.20)), size=1.2)
q = 0.66                                                         # one compartment
COL = [rgb(c) for c in ("#FF8CC8", "#6AD8FF", "#FFD07A", "#A08CFF", "#6AF0C0", "#FF8A6A", "#F4F0FF")]
hx = bot.at[0] + 1.2 * (-0.70 * math.cos(math.radians(-22)) + 0.20 * math.sin(math.radians(-22)))
hz = bot.at[2] + 1.2 * (0.20 * math.cos(math.radians(-22)) + 0.70 * math.sin(math.radians(-22)))
HY = 1.32 + 1.2 * 0.80 + 0.27


def there(i, j):                                                 # which compartments have a cube, and how large
    k = chance(i, j, 1.0)
    return np.where((k < 0.80) & (j >= 0) & (j < 7), 0.13 + 0.09 * chance(i, j, 2.0), 0.0)


def parts(x, y, z):
    yield from bot.parts(x, y, z)
    yield y + 0.0 * x, FLOOR
    i, j = np.floor(x / q), np.floor((y - 0.22) / q)
    u, v = x - (i + 0.5) * q, y - 0.22 - (j + 0.5) * q
    back_ = np.maximum(z + 1.10, y - 4.90)
    yield back_, WALL
    grid = np.minimum(q / 2 - np.abs(u), q / 2 - np.abs(v)) - 0.030
    s = np.maximum(np.maximum(grid, np.abs(z + 0.86) - 0.28), np.maximum(y - 4.87, -y))
    top = box(x, y - 4.92, z + 0.84, 9.0, 0.09, 0.36, 0.03)
    yield np.minimum(np.minimum(s, top), box(x, y - 0.10, z + 0.82, 9.0, 0.12, 0.34, 0.02)), SHELF
    s = there(i, j)
    w = (chance(i, j, 4.0) - 0.5) * 0.9                           # each turned a little in another way
    a = (u - 0.06 * (chance(i, j, 3.0) - 0.5)) * np.cos(w) + (z + 0.84) * np.sin(w)
    c = (z + 0.84) * np.cos(w) - (u - 0.06 * (chance(i, j, 3.0) - 0.5)) * np.sin(w)
    d = np.maximum(np.maximum(np.abs(a), np.abs(v + q / 2 - 0.035 - s)), np.abs(c)) - s
    yield np.where(s > 0, d, 9.0) * 0.75, CUBE
    l = np.min([stick(x, y, z, (0.35 + k, 0.0, 0.95), (0.35 + k * 0.86, 4.6, -0.42), 0.040) for k in (-0.34, 0.34)] + [stick(x, y, z, (0.35 - 0.33, h, 0.95 - 0.298 * h), (0.35 + 0.33, h, 0.95 - 0.298 * h), 0.030) for h in np.arange(0.3, 4.4, 0.42)], 0)
    yield np.minimum(l, box(x - 0.35, y - 1.29, z - 0.55, 0.36, 0.028, 0.20, 0.01)), LADDER
    a, c = spin(x - hx, z - hz - 0.02, 26)
    yield box(a, y - HY, c, 0.185, 0.185, 0.185, 0.025), HELD
    # a small cart with cubes that wait
    a, c = spin(x + 1.75, z - 0.9, 16)
    d = np.maximum(box(a, y - 0.42, c, 0.46, 0.20, 0.30, 0.04), -box(a, y - 0.50, c, 0.41, 0.20, 0.25, 0.02))
    d = np.minimum(d, np.maximum(np.hypot(np.abs(a) - 0.30, y - 0.12) - 0.12, np.abs(np.abs(c) - 0.27) - 0.03))
    yield np.minimum(d, stick(a, y, c, (0.44, 0.55, 0), (0.74, 0.92, 0), 0.025)), CART
    d = np.min([box(a - p, y - h, c - r, s, s, s, 0.015) for p, h, r, s in ((-0.22, 0.46, 0.05, 0.16), (0.14, 0.44, 0.02, 0.14), (-0.02, 0.70, -0.02, 0.13), (0.30, 0.52, -0.1, 0.11))], 0)
    yield d, CUBE
    yield np.maximum(np.hypot(x * 0.55, (z - 1.6) * 1.0) - 0.95, np.abs(y) - 0.02), RUG


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#1E2068", "#4A3E9A", "#FFFFFF", "#E0A060", "#2E2C70", "#FFE08A", "#E8704A", "#C04A7A"] if NIGHT else ["#8A9AD0", "#F4F0FA", "#FFFFFF", "#D89A5A", "#D8C4A8", "#FFE08A", "#F0784E", "#E0608A"]
    base = np.stack([rgb(tab[k]) if k < 8 else V(1, 1, 1) for k in range(95)])[m].copy()
    emit, gloss = np.zeros_like(base), np.zeros(len(p), F)
    robot_paint(p, m, base, emit, gloss)
    i, j = np.floor(x / q), np.floor((y - 0.22) / q)
    k = m == CUBE
    cart = k & (z > 0.3)
    c = np.stack(COL)[np.where(cart, np.floor(x * 4.3 + 40), chance(i, j, 5.0) * 7).astype(int) % 7]
    # each cube has a small picture in it: hills, a sun, a heart, stripes
    u = np.modf(np.abs(np.where(np.abs(n[:, 0]) > 0.6, z, x) * 14 + 40))[0]
    face = 0.78 + 0.22 * (chance(np.floor(x * 15), np.floor(y * 15), np.floor(z * 15)))
    edge = np.abs(n).max(1) < 0.94
    c = np.where(edge[:, None], np.minimum(c * 1.4 + 0.15, 1), c * face[:, None])
    base = np.where(k[:, None], c, base)
    lit = k & (chance(i, j, 6.0) < 0.55) | cart
    if NIGHT:
        emit = np.where(lit[:, None], c * (0.62 + 0.38 * np.clip(n[:, 2], 0, 1) + 0.25 * np.clip(n[:, 1], 0, 1))[:, None] * 1.1, emit)
    h = m == HELD
    a, b = spin(x - hx, z - hz - 0.02, 26)
    v = y - HY
    s = np.where(np.abs(n[:, 0]) > 0.72, b, a)
    heart = (np.abs(s) * 1.0 + np.abs(v - 0.02 + 0.0) * 0.9 - np.where(v > 0.02, np.abs(s) * 0.55, 0) < 0.105) & (np.abs(n[:, 1]) < 0.5)
    emit = np.where(h[:, None], np.where(heart[:, None], rgb("#FF5A8A"), rgb("#FFE9A8")) * (1.25 if NIGHT else 0.95), emit)
    f = m == FLOOR
    ti, tj = np.floor(x / 0.55), np.floor(z / 0.55)
    line = (np.abs(x / 0.55 - ti - 0.5) > 0.47) | (np.abs(z / 0.55 - tj - 0.5) > 0.47)
    base = np.where(f[:, None], base * (0.82 + 0.35 * chance(ti, tj))[:, None] * np.where(line, 0.6, 1)[:, None], base)
    g = m == RUG
    r = np.hypot(x * 0.55, z - 1.6)
    base = np.where((g & ((np.abs(r - 0.80) < 0.04) | (np.abs(r - 0.45) < 0.03)))[:, None], rgb("#FFE08A"), base)
    # the shelf fades to the top, there the clock stands
    if NIGHT:
        base = base * np.interp(y, [2.6, 5.0], [1.0, 0.62])[:, None]
    return dict(base=base, emit=emit, gloss=gloss + f * 0.5)


scene = Scene(parts, surface, [((-6.4, -0.05, -1.15), (6.4, 5.05, 1.9)), ((-6.4, -0.05, 1.8), (6.4, 0.05, 9))], fade([(0, "#8A7AE8"), (0.35, "#3A3AA0"), (1, "#141850")]), sun=(-0.42, 0.52, 0.74), warm="#B8B4FF" if NIGHT else "#FFF2DA", bright=0.55 if NIGHT else 1.15, cool="#5A54C8", dim=0.58, lamps=[((hx, HY + 0.05, hz + 0.45), "#FFD890", 1.7), ((-1.75, 0.9, 1.5), "#C89CFF", 0.9)] if NIGHT else [])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88, keep=("#8CF4FF",))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(50, 12, 0.24)] if NIGHT else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
layers += blink(bot, shot, C, 0.32, 6, 0.2)
x, y = shot.spot(hx, HY, hz)
if NIGHT:
    layers += halo(shot.at, [(round(x, 1), round(y, 1), 92)], "#FFD890", 0.34, every=6, levels=5)
# cubes come flying home, each into an empty place, and new ones leave
CUBE_ = ["wwwwww", "wxxxxd", "wxxxxd", "wxxxxd", "wxxxxd", "wddddd"]
from_, home = [(-150, 30), (160, -40), (-160, -120), (150, 60), (-140, -60), (165, -110)], []
taken = {(i, j) for i in range(-9, 9) for j in range(7) if float(there(np.float32(i), np.float32(j))) > 0}
free = [(i, j) for i in range(-3, 3) for j in range(1, 6) if (i, j) not in taken and not (-1 <= i <= 1 and 1 <= j <= 4)]
for k, (col, lt, dk) in enumerate((("#FF8CC8", "#FFD0E8", "#B84A8A"), ("#6AD8FF", "#D0F4FF", "#2A7AC0"), ("#FFD07A", "#FFF4D0", "#C08030"), ("#6AF0C0", "#D8FFF0", "#2A9A80"))):
    kit.OWN.update([col, lt, dk])
    i, j = free[(k * 2) % len(free)] if free else (-2 + k, 5)
    a, b = shot.spot((i + 0.5) * q, 0.22 + (j + 0.32) * q, -0.7)
    sx, sy = from_[k]
    ph = k * 0.25 + 0.05
    layers.append(pixels(CUBE_, {"x": col, "w": lt, "d": dk}, C * 1.25, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[
        move("x", 24, (0, sx - a), (0.14, (sx - a) * 0.45), (0.24, 0), (0.88, 0), (1, 0), phase=ph), move("y", 24, (0, sy - b), (0.10, (sy - b) * 0.5 + 24), (0.20, -9), (0.25, 0), (0.88, 0), (1, 0), phase=ph),
        move("turn", 24, (0, -180), (0.22, 0), (1, 0), phase=ph), move("alpha", 24, (0, 0), (0.02, 1), (0.88, 1), (0.94, 0), (1, 0), phase=ph)]))
for i in range(8):                                               # dust of light round the cube in its hand
    t = 6.28319 * i / 8
    layers.append(pixels(["x"] if i % 2 else [".x.", "xxx", ".x."], {"x": "#FFE9A8"}, C, 0.6, shot.at, (round(x + 26 * math.cos(t), 1), round(y + 22 * math.sin(t), 1)), moves=[move("y", 6, 6, -16, phase=i * 0.382 % 1, ease="line"), move("alpha", 6, (0, 0), (0.3, 0.95), (0.7, 0.8), (1, 0), phase=i * 0.382 % 1)]))
kit.OWN.add("#FFE9A8")
ground = ["#0E1146", "#1C1E6A", "#2A2A80", "#34308A"] if NIGHT else ["#8CC4F0", "#A8D4F4", "#C4E0F6", "#D8E8F8"]
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-5:][mask[-5:]], 0))
kit.OWN.add(low)
kit.OWN.update(ground)
write(__file__, [*layers, shot.under(low)], ground, [0, 0.25, 0.40, 0.70], L, still=3)
