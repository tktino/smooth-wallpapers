"""Writes live.json: a pixel cat in the afternoon sun. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

W, HT = 74, 62
frame = Grid(W, HT)
frame.box(0, 0, W, HT, "f"); frame.box(1, 1, W - 2, HT - 2, "F"); frame.box(3, 3, W - 6, HT - 6, "f")
for x, y in ((4, 4), (38, 4), (4, 32), (38, 32)):
    frame.box(x, y, 32, 26, ".")
cat = Grid(40, 40)
cat.disc(20, 28, 11, 11, "a"); cat.disc(20, 12, 9, 8, "a"); cat.box(12, 34, 17, 6, "a")
for i in range(6):
    cat.box(11 + i // 3, 1 + i, 1 + i, 1, "a"); cat.box(28 - i, 1 + i, 1 + i, 1, "a")
cat.box(13, 4, 2, 3, "p"); cat.box(26, 4, 2, 3, "p")
for x in (18, 20, 22):
    cat.box(x, 4, 1, 4, "d")
for y in (22, 26, 30):
    cat.box(9 + (y == 22), y, 4, 1, "d"); cat.box(28 - (y == 22), y, 4, 1, "d")
cat.disc(20, 28, 5, 8, "w"); cat.disc(20, 16, 4, 3, "w"); cat.box(19, 14, 3, 1, "p"); cat.dot(20, 15, "k"); cat.box(18, 16, 2, 1, "k"); cat.box(21, 16, 2, 1, "k")
cat.box(13, 37, 6, 3, "w"); cat.box(22, 37, 6, 3, "w")
CAT = {"a": "#E8934A", "d": "#C56F30", "w": "#FFF0DC", "p": "#F2A6A0", "k": "#4A2C2A", "e": "#3E7F5A"}
eyes = Grid(40, 40); eyes.box(15, 10, 3, 4, "e"); eyes.box(23, 10, 3, 4, "e"); eyes.box(16, 10, 1, 4, "k"); eyes.box(24, 10, 1, 4, "k"); eyes.dot(17, 10, "w"); eyes.dot(25, 10, "w")
shut = Grid(40, 40); shut.box(15, 12, 3, 1, "k"); shut.box(23, 12, 3, 1, "k")
def tail(k):
    g = Grid(40, 40)
    for i in range(26):
        f = i / 25
        x, y = 30 + 9 * f - 3 * f * f, 36 - 17 * f * f + 2 * f
        x += k * 4.5 * f * f
        g.box(x, y, 3, 3, "d" if i % 6 == 0 or i > 22 else "a")
    return g.rows
pot = Grid(30, 44)
pot.box(6, 28, 18, 4, "t"); pot.box(8, 32, 14, 12, "t"); pot.box(8, 32, 3, 12, "u"); pot.box(6, 28, 18, 1, "u")
for a, l in ((-2.6, 14), (-2.1, 20), (-1.7, 24), (-1.3, 23), (-0.95, 19), (-0.5, 13)):
    for i in range(l * 2):
        e = i / (l * 2)
        x, y = 15 + math.cos(a) * l * e, 28 + math.sin(a) * l * e + 5 * e * e
        pot.box(x, y, 2 + int(2.4 * math.sin(math.pi * e)), 2, "G" if i % 7 < 2 else "g")
POT = {"t": "#C8643F", "u": "#E08A5C", "g": "#3F7F55", "G": "#6DB07A"}
books = Grid(34, 14)
for i, (x, y, w_, c) in enumerate(((0, 10, 34, "a"), (3, 5, 28, "b"), (1, 0, 30, "c"))):
    books.box(x, y, w_, 5 if i else 4, c); books.box(x + 3, y, 2, 5 if i else 4, "w"); books.box(x + w_ - 5, y, 1, 5 if i else 4, "w")
cloud = Grid(26, 9)
cloud.disc(8, 5, 6, 3, "w"); cloud.disc(15, 4, 6, 4, "w"); cloud.disc(20, 6, 5, 2, "w"); cloud.box(3, 7, 20, 2, "v")
A = (0.5, 0.60)
S = 4
top = -HT * S
pane = lambda x0, x1: rect(x0, top + 12, x1 - x0, HT * S - 24)
layers = [
    path("".join(rect(x, -1000, 22, 2000) for x in range(0, 440, 44)), "#EBC27E", 0.02, (0.5, 0.5), tile=440, alpha=0.5),
    path(pane(-136, 136), "#9FD4E6", 0.03, A), path(rect(-136, -110, 272, 98), "#C6E8EC", 0.03, A), path(rect(-136, -52, 272, 40), "#E4F4E8", 0.03, A),
    *[pixels(cloud.rows, {"w": "#FFFFFF", "v": "#DDEFF4"}, 3, 0.04, A, (0, y), moves=[move("x", e, (0, -92), (0.86, 92), (0.8601, -92), (1, -92), phase=f, ease="line"), move("alpha", e, (0, 0), (0.08, 1), (0.78, 1), (0.86, 0), (1, 0), phase=f)]) for y, e, f in ((-206, 70, 0.34), (-128, 95, 0.75))],
    path(curve([(-134, -40), (-100, -58), (-62, -44), (-20, -62), (30, -42), (76, -60), (134, -38)]) + "L134 -12L-134 -12Z", "#8FBF8A", 0.05, A),
    pixels(frame.rows, {"f": "#F8EEDC", "F": "#FFFBF0"}, S, 0.1, A, hold=(0.5, 1)),
    # Sunlight falls through the window and over the wall.
    *[path(poly([(x, top + 12), (x + 128, top + 12), (x + 128 - 330, 560), (x - 330 - 40, 560)]), "#FFF3C4", 0.12, A, alpha=0.16, moves=[move("alpha", 17, 1, 0.55, 1, phase=x / 300)]) for x in (-136, 0)],
    path(rect(-2000, 0, 4000, 14), "#FFFBF0", 0.5, A), path(rect(-2000, 14, 4000, 10), "#E4CDA6", 0.5, A), path(rect(-2000, 24, 4000, 14), "#B98A50", 0.4, A, alpha=0.35),
    pixels(pot.rows, POT, 4, 0.52, A, (-112, 2), (0.5, 1)), pixels(books.rows, {"a": "#4F6D8F", "b": "#D9A441", "c": "#A84F4A", "w": "#F8EEDC"}, 3, 0.52, A, (-14, 2), (0.5, 1)),
    *[pixels(tail(k), CAT, 4, 0.6, A, (92, 2), (0.5, 1), moves=[move("alpha", 3.2, *keys, ease="step")]) for k, keys in ((-1, [(0, 1), (0.2, 0), (1, 0)]), (-0.4, [(0, 0), (0.2, 1), (0.3, 0), (0.9, 1), (1, 1)]), (0.4, [(0, 0), (0.3, 1), (0.4, 0), (0.8, 1), (0.9, 0), (1, 0)]), (1, [(0, 0), (0.4, 1), (0.8, 0), (1, 0)]))],
    pixels(cat.rows, CAT, 4, 0.62, A, (92, 2), (0.5, 1)),
    pixels(eyes.rows, CAT, 4, 0.63, A, (92, 2), (0.5, 1), moves=[move("alpha", 7, (0, 1), (0.46, 0), (0.485, 1), (0.52, 0), (0.545, 1), (1, 1), ease="step")]),
    pixels(shut.rows, CAT, 4, 0.63, A, (92, 2), (0.5, 1), moves=[move("alpha", 7, (0, 0), (0.46, 1), (0.485, 0), (0.52, 1), (0.545, 0), (1, 0), ease="step")]),
    {"kind": "fall", "depth": 0.85, "seed": 3, "count": 26, "cell": 1.5, "speed": [-6, -3], "drift": 3, "sway": [6, 18], "swing": [7, 14], "sprites": [{"rows": ["x"], "colors": {"x": "#FFFBE6"}}], "alpha": 0.7}]
write(__file__, layers, ["#F2CE8C", "#F0C37C", "#E2A862"], [0, 0.6, 1], 48, fps=20, still=2)
