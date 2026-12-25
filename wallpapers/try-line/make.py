"""Writes live.json: Rugby: the kick sails between the posts. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.64)
q = random.Random(8)
fold = lambda k: [(-190 - 10 * k, -56 - 26 * k), (0, -66 - 26 * k), (190 + 10 * k, -56 - 26 * k)]
BALL = curve([(0, -34), (13, -22), (18, 0), (13, 22), (0, 34), (-13, 22), (-18, 0), (-13, -22)], True)
def egg_ball(at, off, d, m):
    return art(at, off, d, [(BALL, "#FFF9EC"), (curve([(-14, -20), (0, -14), (14, -20), (8, -29), (0, -34), (-8, -29)], True) + curve([(-14, 20), (0, 14), (14, 20), (8, 29), (0, 34), (-8, 29)], True), "#2F7F6B"), (ribbon([(0, -14, 0.9), (1.4, 0, 0.9), (0, 14, 0.9)]) + "".join(rect(-3, y, 7, 1.4) for y in (-8, -3, 2, 7)), "#C8463F")], m)
layers = [*stars(60, 3, 0.3), *glow("#CFE0FF", 210, 0.07, 6, 0.04, (0.5, 0.40), near=0.3), *[l for x in (-134, 134) for l in [path(rect(x - 2.5, -330, 5, 300), "#4A5A88", 0.06, A), path(rect(x - 28, -356, 56, 34), "#33406B", 0.06, A), path("".join(oval(x - 18 + 12 * a, -348 + 11 * b, 4.4) for a in range(4) for b in range(3 - 1)) + "".join(oval(x - 18 + 12 * a, -328, 4.4) for a in range(4)), "#FFFBE0", 0.07, A), path(oval(x, -340, 66), "#DCE8FF", 0.07, A, alpha=0.16)]],
          path(poly([(-260, 10), (-260, -118), (-130, -140), (130, -140), (260, -118), (260, 10)]), "#26305A", 0.1, A), path(poly([(-260, -132), (-130, -156), (130, -156), (260, -132), (260, -124), (130, -146), (-130, -146), (-260, -124)]), "#5A6CA8", 0.1, A), *[path("".join(oval(q.uniform(-186, 186), -14 - 9 * r + q.uniform(-1.5, 1.5), 2.8) for r in range(12) for _ in range(15)), c, 0.11, A, moves=[move("y", 1.5, 0, -2, 0, phase=k / 3)]) for k, c in enumerate(("#F2B85F", "#E8EEF7", "#3FA88A"))], path(rect(-2000, -10, 4000, 14), "#E8EEF7", 0.12, A), path("".join(rect(x, -8, 34, 9) for x in range(0, 360, 60)), "#3F8A70", 0.12, A, (-180, 0)),
          path(ALL(0), "#3F8F4F", 0.2, A), *[path("".join(poly([(-2000, y0), (2000, y0), (2000, y1), (-2000, y1)]) for y0, y1 in ((0, 14), (34, 62), (100, 150), (212, 290))), "#4A9F58", 0.2, A)], path(rect(-2000, 14, 4000, 4) + rect(-2000, 148, 4000, 8), "#FFFFFF", 0.21, A), path("".join(rect(x, 76, 24, 5) for x in range(0, 360, 48)), "#FFFFFF", 0.21, A, (-180, 0)),
          *art(A, (0, 0), 0.3, [(oval(-64, 18, 15, 4) + oval(64, 18, 15, 4), "#2F6F3F"), (rect(-68, -300, 8, 318) + rect(60, -300, 8, 318) + rect(-64, -108, 128, 7), "#FFFFFF"), (rect(-62, -300, 2.4, 318) + rect(66, -300, 2.4, 318) + rect(-60, -103, 120, 2.4), "#C4D0E4"), (poly(rounded(-74, -66, 20, 84, 6)) + poly(rounded(54, -66, 20, 84, 6)), "#2F7F6B"), (rect(-74, -34, 20, 8) + rect(54, -34, 20, 8), "#F2B85F")]),
          *art(A, (0, 208), 0.6, [(oval(0, 22, 46, 8), "#2F6F3F"), (poly([(-17, 22), (-9, 2), (9, 2), (17, 22)]), "#F2963F")]), *egg_ball(A, (0, 0), 0.7, [move("x", 6, (0, 0), (0.34, 0), (0.72, 18), (1, 18)), move("y", 6, (0, 174), (0.34, 174), (0.52, -170), (0.62, -224), (0.72, -200), (1, -200)), move("scale", 6, (0, 1.2), (0.34, 1.2), (0.72, 0.16), (1, 0.16)), move("turn", 6, (0, 0), (0.34, 0), (0.72, -720), (1, -720), ease="line"), move("alpha", 6, (0, 0), (0.06, 1), (0.70, 1), (0.74, 0), (1, 0))])]
write(__file__, layers, ["#121B45", "#2F3F80", "#7A88C0"], [0, 0.34, 0.56], L, still=0.9)
