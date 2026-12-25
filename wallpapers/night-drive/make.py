"""Writes live.json: a striped sun over a grid that comes towards you. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

H = 0.60
at = (0.5, H)
def slab(r, a, b):
    """The part of a disc between two heights, seen from its foot."""
    top = [(math.sqrt(max(0, r * r - y * y)), y) for y in [-r * math.cos(math.acos(-a / r) + (math.acos(-b / r) - math.acos(-a / r)) * i / 16) for i in range(17)]]
    return poly(top + [(-x, y) for x, y in top[::-1]])
R = 118
stripes, y, inks = [], -R, ["#FFE66B", "#FFD45E", "#FFBE58", "#FFA457", "#FF8A5C", "#FF6F68", "#FF5679", "#F5428C"]
cuts = [-R, -44, -26, -8, 12, 34, 58, 86]
for i, c in enumerate(inks[1:]):
    a, b = cuts[i], cuts[i + 1]
    stripes.append(path(slab(R, a, b - 2.5 - i * 1.1), c if i else inks[0], 0.1, at, (0, -46)))
near = lambda p: 1 / (1 - p * 0.985)      # evenly spaced lines, seen in perspective
STEP = 18
rows = [path(poly([(-1200, 13), (1200, 13)], False), None, 0.45, at, stroke="#4FE3F0", width=0.22, moves=[move("scale", 24, *[near(i / 40) for i in range(41)], phase=k / STEP, ease="line"), move("alpha", 24, (0, 0), (0.12, 0.7), (0.4, 1), (1, 1), phase=k / STEP)]) for k in range(STEP)]
def peaks(seed, m, wide, lo, hi):
    q = random.Random(seed)
    top = [(0, -lo)] + [(wide * (i + q.uniform(-0.25, 0.25)) / m, -q.uniform(lo, hi) * (1 if i % 2 else 0.45)) for i in range(1, m)] + [(wide, -lo)]
    face = poly(top + [(wide, 0), (0, 0)])
    lines = "".join(poly([p, (p[0] + d, 0)], False) for p in top[1:-1] for d in (-16, 5, 24)) + poly(top, False)
    return face, lines
f, l = peaks(5, 9, 420, 14, 84)
PALM = Grid(38, 60)
for j in range(16, 60):
    PALM.box(18 + math.sin(j / 15) * 2.4, j, 2, 1, "x")
for a, long, drop in ((-2.9, 17, 9), (-2.4, 15, 4), (-1.9, 11, 1), (-1.2, 11, 1), (-0.7, 15, 4), (-0.2, 17, 9), (3.05, 14, 16), (0.1, 14, 16)):
    for i in range(long * 2):
        e = i / (long * 2)
        x, y = 20.5 + math.cos(a) * long * e, 15 + math.sin(a) * long * 0.7 * e + drop * e * e
        PALM.box(x, y, 2, 2 if e < 0.8 else 1, "x")
        if i % 3 == 0 and e > 0.2:
            PALM.box(x, y + 1, 1, 3 - 2 * e, "x")
layers = [
    {"kind": "scatter", "depth": 0, "seed": 2, "count": 90, "cell": 1.5, "colors": ["#FFFFFF", "#FFB3E6", "#9FD8FF"], "every": [2, 8], "glow": [0.1, 1], "between": [0, 0.5]},
    *glow("#FF4F9A", 210, 0.06, 6, 0.05, at, (0, -40), near=0.6), *stripes,
    path(f, "#1C0838", 0.25, at, tile=420), path(l, None, 0.25, at, tile=420, stroke="#C04FE0", width=1),
    path(rect(-2000, 0, 4000, 900), "#14052E", 0.4, at), path(rect(-2000, 0, 4000, 26), "#8A1F7A", 0.4, at, alpha=0.4), path(rect(-2000, 0, 4000, 10), "#FF5FA8", 0.4, at, alpha=0.4),
    path("".join(poly([(x * 4, 0), (x * 90, 600)], False) for x in range(-34, 35)), None, 0.45, at, stroke="#4FE3F0", width=1, alpha=0.75), *rows,
    path(poly([(-2000, 0), (2000, 0)], False), None, 0.46, at, stroke="#FFD3F2", width=1.6),
    pixels(PALM.rows, {"x": "#0B0220"}, 5, 0.85, (0, 0.71), (26, 0), (0.5, 1), moves=[move("x", 6, -1, 2, -1)]), pixels([q[::-1] for q in PALM.rows], {"x": "#0B0220"}, 4, 0.8, (1, 0.665), (-22, 0), (0.5, 1), moves=[move("x", 7, 1, -2, 1)]),
    path(oval(0, 0, 74, 9), "#0B0220", 0.85, (0, 0.71), (18, 3)), path(oval(0, 0, 60, 7), "#0B0220", 0.8, (1, 0.665), (-20, 2)),
    path(poly([(0, 0), (-60, 26)], False), None, 0.02, (0.86, 0.06), stroke="#FFFFFF", width=1.6, moves=[move("x", 13, (0, 60), (0.9, 60), (0.96, -200), (1, -200)), move("y", 13, (0, -26), (0.9, -26), (0.96, 87), (1, 87)), move("alpha", 13, (0, 0), (0.9, 0), (0.92, 1), (0.955, 0), (1, 0))])]
write(__file__, layers, ["#0D0428", "#3A0F63", "#A3216F", "#FF7352"], [0, 0.28, 0.5, 0.61], 24, still=4)
