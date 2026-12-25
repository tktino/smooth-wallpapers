"""Writes live.json: a cabin in the snow, with a fire inside. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 24, (0.5, 0.79), random.Random(5)
g = Grid(66, 52)
g.box(8, 24, 50, 28, "a")
for y in range(24, 52, 4):
    g.box(8, y + 3, 50, 1, "b"); g.box(5, y + 1, 3, 2, "c"); g.box(58, y + 1, 3, 2, "c")
for i in range(33):
    g.box(33 - i, 6 + i * 0.6, 2 * i, 2, "r"); g.box(33 - i, 3 + i * 0.6, 2 * i + 1, 3, "s")
for i in range(27):
    g.box(33 - i, 9 + i * 0.6, 2 * i, 1, "a" if i % 4 else "b")
g.box(46, 1, 8, 14, "k"); g.box(45, 0, 10, 2, "s")
for x in (13, 41):
    g.box(x, 30, 12, 12, "f"); g.box(x + 1, 31, 10, 10, "y"); g.box(x + 6, 31, 1, 10, "f"); g.box(x + 1, 36, 10, 1, "f"); g.box(x - 1, 42, 14, 2, "s")
g.box(28, 32, 10, 20, "d"); g.box(29, 33, 8, 19, "D"); g.box(35, 42, 1, 2, "y"); g.box(30, 35, 6, 5, "y"); g.disc(33, 23, 2, 2, "y")
COL = {"a": "#8A5238", "b": "#6B3B2C", "c": "#A86A48", "r": "#4A2A30", "s": "#F4F8FF", "k": "#5E4A56", "f": "#4A2A28", "y": "#FFD27A", "d": "#4A2A28", "D": "#A83F38"}
puff = lambda k: path(oval(0, 0, 11, 9) + oval(11, -5, 9) + oval(-9, -4, 8), "#C9D2EA", 0.35, A, (68, -206), moves=[move("y", 8, 0, -170, phase=k / 8, ease="line"), move("x", 8, 0, 14, 60, phase=k / 8), move("scale", 8, 0.35, 1.9, phase=k / 8, ease="line"), move("alpha", 8, (0, 0), (0.12, 0.6), (1, 0), phase=k / 8)])
lights = [(-104 + 13 * i, -112 + 5 * math.sin(i * 0.9)) for i in range(17)]
fire = move("alpha", 2, 1, 0.75, 0.95, 0.7, 1)
one = lambda tall, seed: [r[30:] + r[:30] for r in pines(60, 70, tall, tall + 6, (99, 99), seed)]          # a single tree, in the middle
flake = [[(cells(["..x..", "x.x.x", ".xxx.", "x.x.x", "..x.."], "x", 2.2), "#FFFFFF")], [(cells([".x.", "xxx", ".x."], "x", 2.2), "#E3ECFF")]]
layers = [
    {"kind": "scatter", "seed": 6, "count": 100, "cell": 1.5, "colors": ["#FFFFFF", "#C9D6FF"], "every": [3, 8], "glow": [0.1, 0.9], "between": [0, 0.6]},
    path(hills(520, [70, 150, 110, 230, 130, 190, 90]), "#3A4F86", 0.08, (0.35, 0.73), tile=520), path("".join(poly([(x - 34, -h + 40), (x, -h), (x + 38, -h + 44), (x + 16, -h + 34), (x + 2, -h + 48), (x - 14, -h + 32)]) for x, h in ((223, 232), (371, 192))), "#DCE8FF", 0.08, (0.35, 0.73), tile=520, alpha=0.85),
    *falling(70, (12, 18), [[(rect(-1.2, -1.2, 2.4, 2.4), "#A8B8E0")]], L, 4, 0, (3, 8), (6, 12), 0.15),
    pixels(pines(150, 60, 26, 52, (7, 13), 4), {"a": "#22386A", "b": "#8FA8D8"}, 3, 0.2, (0.5, 0.755), hold=(0.5, 1), tile=True), path(ALL(), "#A9BCE4", 0.22, (0.5, 0.752)),
    *[puff(k) for k in range(8)], *glow("#FFC46B", 170, 0.06, 5, 0.38, A, (0, -50), [fire], near=0.3), path(oval(0, 0, 170, 22), "#FFE3A8", 0.39, A, (0, 10), alpha=0.6, moves=[fire]),
    pixels(g.rows, COL, 4, 0.45, A, (0, 6), (0.5, 1)), path(rect(-78, -78, 40, 40) + rect(34, -78, 40, 40), "#FF9A4B", 0.46, A, alpha=0.45, moves=[move("alpha", 1.5, 0.2, 1, 0.4, 0.9, 0.2)]),
    *[path("".join(oval(x, y, 3.2) for i, (x, y) in enumerate(lights) if i % 3 == k), c, 0.5, A, moves=[move("alpha", 3, 0.35, 1, 0.35, phase=k / 3)]) for k, c in enumerate(("#FF6B6B", "#FFE07A", "#6FE3A8"))],
    pixels(one(56, 7), {"a": "#17294F", "b": "#C9D8F8"}, 4, 0.6, (0.0, 0.83), (20, 0), (0.5, 1)), pixels(one(46, 8), {"a": "#17294F", "b": "#C9D8F8"}, 4, 0.6, (1.0, 0.84), (-10, 0), (0.5, 1)),
    path(hills(480, [20, 44, 26, 52, 30]), "#DCE6FA", 0.62, (0.4, 0.85), tile=480), path(hills(420, [16, 40, 22, 34]), "#F4F8FF", 0.7, (0.3, 0.94), tile=420),
    *falling(26, (24, 40), flake, L, 9, 0, (6, 14), (5, 8), 0.8), *falling(7, (46, 60), [[(cells(["...x...", ".x.x.x.", "..xxx..", "xxxxxxx", "..xxx..", ".x.x.x.", "...x..."], "x", 2.8), "#FFFFFF")]], L, 12, 0, (8, 16), (5, 8), 0.95, groups=2)]
write(__file__, layers, ["#101A44", "#2A3C80", "#6F7FC0"], [0, 0.4, 0.74], L, fps=24, still=5, calm=("#121D48", 0.29, 0.13, 0.99))
