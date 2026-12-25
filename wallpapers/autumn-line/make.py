"""Writes live.json: a little pixel train over a viaduct in autumn. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

def wood(w, h, seed, inks, lo, hi, step):
    """Round trees on a hill that repeats."""
    q, g, x = random.Random(seed), Grid(w, h), 0
    ground = [h - 10 - int(5 * math.sin(2 * math.pi * i / w) + 3 * math.sin(6 * math.pi * i / w + 1)) for i in range(w)]
    for i in range(w):
        g.box(i, ground[i], 1, h, "g")
    spots = []
    while x < w:
        spots.append(x)
        x += q.randint(*step)
    for x in spots:
        a, tall, c = q.randint(lo, hi), q.randint(4, 8), q.choice(inks)
        y = ground[x % w] - tall - a // 2
        for j in range(-a, a + 1):
            for i in range(-a, a + 1):
                if i * i + j * j * 1.15 <= a * a + q.random() * a:
                    lit = (i + a * 0.35) ** 2 + (j + a * 0.42) ** 2 < (a * 0.72) ** 2 + q.random() * a * 1.6
                    g.dot((x + i) % w, y + j, c.upper() if lit else c)
        for j in range(y + a - 1, ground[x % w] + 2):
            g.dot(x % w, j, "t")
    return g.rows
LEAF = {"r": "#B8432F", "R": "#DD6A3E", "o": "#D9822B", "O": "#F2A541", "y": "#E0AE3A", "Y": "#F7D26B", "t": "#5A3A32", "g": "#8A5A3A"}
FAR = {"r": "#C98368", "R": "#D9997A", "o": "#D9A066", "O": "#E8B97F", "y": "#DDB675", "Y": "#EBCB92", "t": "#A8806E", "g": "#C49A78"}
car = Grid(46, 15)
car.box(0, 1, 46, 11, "b"); car.box(1, 0, 44, 1, "k"); car.box(0, 8, 46, 2, "c"); car.box(0, 12, 46, 1, "k")
for x in (3, 10, 17, 24, 31, 38):
    car.box(x, 3, 5, 4, "w"); car.box(x, 3, 5, 1, "v")
for x in (5, 10, 34, 39):
    car.box(x, 12, 3, 3, "k")
nose = Grid(46, 15)
for y in range(15):
    for x in range(46):
        c = car.a[y][x]
        nose.dot(x, y, "." if y < 12 and x > 45 - max(0, 5 - y) else c)
nose.box(38, 3, 5, 4, "w"); nose.box(44, 9, 2, 2, "l")
train = [a + "k"[:1] * (i == 11) + "." * (i != 11) + b + "k"[:1] * (i == 11) + "." * (i != 11) + n_ for i, (a, b, n_) in enumerate(zip(car.rows, car.rows, nose.rows))]
RAIL = {"b": "#C23B2E", "c": "#FBEBCB", "k": "#33262B", "w": "#FFE7A0", "v": "#FFF6D6", "l": "#FFF6D6"}
span = Grid(40, 70)
span.box(0, 0, 40, 70, "s"); span.box(0, 0, 40, 2, "h"); span.box(0, 4, 40, 1, "d")
for y in range(9, 70):
    half = 14 if y >= 23 else math.sqrt(max(0, 14 * 14 - (23 - y) ** 2))
    span.box(20 - half, y, 2 * half, 1, ".")
    if half:
        span.dot(20 - half - 1, y, "d"); span.dot(20 + half, y, "h")
for y in range(6, 70, 5):
    for x in (1, 4, 35, 38):
        span.dot(x + (y // 5) % 2, y, "d")
STONE = {"s": "#B79A84", "h": "#D8BFA2", "d": "#96796A"}
AT = (0.5, 0.655)
run = [move("x", 38, (0, -420), (0.06, -420), (0.94, 980), (1, 980), ease="line")]
smoke = {"rows": [".xx.", "xxxx", "xxxx", ".xx."], "colors": {"x": "#FFF4E2"}}
layers = [
    path(oval(0, 0, 54), "#FFF3D0", 0, (0.7, 0.2)), *glow("#FFF3D0", 150, 0.09, 5, 0, (0.7, 0.2), near=0.45),
    *[path(rect(x, 0, l, 9) + rect(x + 14, -9, l * 0.55, 9), "#FFF6E4", 0.06, (0, y), alpha=0.75, tile=760, moves=[move("x", 170 + 40 * k, 0, 760, ease="line")]) for k, (x, y, l) in enumerate(((60, 0.13, 92), (410, 0.27, 120), (250, 0.36, 70)))],
    path(hills(600, [60, 150, 96, 176, 84, 128]), "#E3BFA2", 0.12, (0.2, 0.66), tile=600), path(hills(500, [40, 98, 60, 120, 52]), "#D6A588", 0.18, (0.5, 0.68), tile=500),
    pixels(wood(170, 56, 5, "royy", 4, 7, (7, 12)), FAR, 3, 0.3, (0.5, 0.71), hold=(0.5, 1), tile=True), path(rect(-2000, 0, 4000, 900), "#C49A78", 0.3, (0.5, 0.709)),
    pixels(train, RAIL, 3, 0.55, AT, (0, 2), (1, 1), moves=run),
    pixels(span.rows, STONE, 3, 0.56, AT, hold=(0.5, 0), tile=True),
    pixels(wood(150, 60, 9, "rooy", 6, 11, (9, 17)), LEAF, 4, 0.7, (0.4, 0.93), hold=(0.5, 1), tile=True), path(rect(-2000, 0, 4000, 900), "#8A5A3A", 0.7, (0.5, 0.929)),
    pixels(wood(120, 60, 21, "rro", 7, 12, (15, 30)), {**LEAF, "g": "#5E3B2E", "r": "#8F2F2A", "R": "#C2492F", "o": "#B8602A", "O": "#DE8636"}, 5, 0.85, (0.62, 1.03), hold=(0.5, 1), tile=True),
    {"kind": "fall", "depth": 0.9, "seed": 14, "count": 22, "cell": 3, "speed": [18, 34], "drift": -16, "sway": [10, 28], "swing": [4, 8], "snap": True,
     "sprites": [{"rows": rows, "colors": {"x": c}} for rows, c in ((["xx", ".x"], "#D9562F"), (["x.", "xx"], "#F2A541"), ([".x", "xx"], "#E0AE3A"), (["xx"], "#B8432F"))]}]
write(__file__, layers, ["#BFDCE0", "#E6E3CF", "#F9DDB4", "#F3BE94"], [0, 0.3, 0.52, 0.7], still=23)
