"""Writes live.json: made-up constellations that draw themselves. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.42)
INK = "#E8D8A8"
FIG = {  # stars and the lines between them, around the middle of each figure
    "fox": ([(-44, 10), (-30, -22), (-20, -4), (-4, -2), (22, 4), (44, -22), (30, 22), (-10, 24)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (4, 6), (3, 7), (0, 2)]),
    "whale": ([(-50, 4), (-30, -16), (6, -18), (34, -2), (52, -22), (58, -4), (6, 18), (-30, 18)], [(0, 1), (1, 2), (2, 3), (3, 4), (3, 5), (3, 6), (6, 7), (7, 0)]),
    "teapot": ([(-24, -14), (22, -14), (28, 16), (-26, 16), (-46, -8), (0, -28), (46, -6)], [(0, 1), (1, 2), (2, 3), (3, 0), (0, 5), (5, 1), (3, 4), (1, 6), (6, 2)]),
    "kite": ([(0, -36), (22, -8), (0, 26), (-22, -8), (10, 42), (-4, 56)], [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (1, 3), (2, 4), (4, 5)]),
    "snail": ([(-40, 20), (30, 20), (48, 6), (54, -10), (4, -20), (-22, -4), (-6, 8), (12, 2)], [(0, 1), (1, 2), (2, 3), (1, 4), (4, 5), (5, 0), (5, 6), (6, 7)])}
layers = [{"kind": "scatter", "seed": 21, "count": 260, "cell": 1.4, "colors": ["#FFFFFF", "#C9D8FF", "#FFE9C0"], "every": [3, 8], "glow": [0.15, 1]}, *glow("#3F5FA8", 300, 0.07, 6, 0.03, A, near=0.3)]
ring = lambda r, w, al: path(poly(around(0, 0, r, r, 5)), None, 0.1, A, stroke=INK, width=w, alpha=al)
layers += [ring(168, 1.6, 0.8), ring(162, 0.8, 0.6), ring(84, 0.6, 0.35), path("".join(poly([(r0 * math.cos(a), r0 * math.sin(a)), (168 * math.cos(a), 168 * math.sin(a))], False) for i in range(72) for a in [i * math.pi / 36] for r0 in [152 if i % 6 == 0 else 158]), None, 0.1, A, stroke=INK, width=1, alpha=0.7, moves=[move("turn", 48, 0, -30, 0)]),
           path("".join(poly([(20 * math.cos(a), 20 * math.sin(a)), (152 * math.cos(a), 152 * math.sin(a))], False) for a in [i * math.pi / 6 for i in range(12)]), None, 0.1, A, stroke=INK, width=0.5, alpha=0.3, moves=[move("turn", 48, 0, -30, 0)])]
# each figure is drawn line by line, one after another
S = [(-96, -236), (98, -250), (0, -14), (-86, 236), (96, 262)]
for k, ((name, (stars, joins)), (x, y)) in enumerate(zip(FIG.items(), S)):
    p = k / 5
    at = lambda i: stars[i]
    for part in range(4):
        some = joins[part::4]
        t = 0.02 + part * 0.03
        layers.append(path("".join(poly([at(a), at(b)], False) for a, b in some), None, 0.3, A, (x, y), stroke="#9FC0FF", width=1.3, moves=[move("alpha", 48, (0, 0.12), (t, 0.12), (t + 0.03, 1), (0.36, 1), (0.46, 0.12), (1, 0.12), phase=-p)]))
    layers.append(path("".join(oval(*v, 2.6 + (i % 3) * 0.7) for i, v in enumerate(stars)), "#FFFFFF", 0.35, A, (x, y), moves=[move("alpha", 6, 1, 0.75, 1, phase=p)]))
    layers.append(path("".join(oval(*v, 9) for v in stars), "#9FC0FF", 0.34, A, (x, y), alpha=0.2, moves=[move("alpha", 48, (0, 0.2), (0.14, 1), (0.36, 1), (0.46, 0.2), (1, 0.2), phase=-p)]))
layers += [path(poly([(0, 0), (-70, 26), (0, 2.4)]), "#FFFFFF", 0.4, (1, 0.12), moves=[move("x", 48, (0, 60), (0.7, 60), (0.72, -420), (1, -420)), move("y", 48, (0, -20), (0.7, -20), (0.72, 158), (1, 158)), move("alpha", 48, (0, 0), (0.7, 0), (0.705, 0.9), (0.72, 0), (1, 0))])]
write(__file__, layers, ["#0C1633", "#142450", "#1D3160"], [0, 0.5, 1], L, still=7, calm=("#0C1633", 0.30, 0.10, 0.85))
