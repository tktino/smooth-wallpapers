"""Writes live.json: Table tennis: tick, tock, over the net. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 6, (0.5, 0.56)
q = random.Random(3)
T = 2
def bat(k, c, dark):
    """One of the two paddles; k is -1 on the left and 1 on the right."""
    m = [move("turn", T, (0, -k * 26), (0.10, k * 20), (0.3, k * 8), (0.8, -k * 34), (1, -k * 26), phase=0 if k < 0 else 0.5), move("x", T, (0, 0), (0.10, -k * 12), (0.4, 0), (0.8, k * 10), (1, 0), phase=0 if k < 0 else 0.5)]
    return art(A, (k * 122, -52), 0.6, [(poly([(-7, 30), (7, 30), (9, 84), (-9, 84)]), "#D9A05F"), (poly([(-7, 30), (-2, 30), (-3, 84), (-9, 84)]), "#F0C48A"), (oval(0, 0, 36, 39) + poly([(-26, 26), (26, 26), (8, 46), (-8, 46)]), dark), (oval(-k * 2, -2, 33, 36) + poly([(-22, 24), (22, 24), (7, 36), (-7, 36)]), c)], m)
hop = [(0, (-100, -62)), (0.10, (-56, -96)), (0.18, (-20, -92)), (0.34, (56, -9)), (0.42, (80, -50)), (0.5, (100, -62)), (0.60, (56, -96)), (0.68, (20, -92)), (0.84, (-56, -9)), (0.92, (-80, -50)), (1, (-100, -62))]
layers = [path("".join(poly([(0, 0), (900 * math.cos(a), 900 * math.sin(a)), (900 * math.cos(a + 0.131), 900 * math.sin(a + 0.131))]) for a in [i * math.pi / 12 for i in range(24)]), "#F7E2B8", 0.02, (0.5, 0.445), moves=[move("turn", 6, 0, 15, ease="line")]), path(oval(0, 0, 128), "#E8503F", 0.05, (0.5, 0.445)), path(poly(around(0, 0, 140, 140, 6)), None, 0.05, (0.5, 0.445), stroke="#E8503F", width=4),
          path(rect(-2000, 176, 4000, 900), "#2A3F68", 0.1, A), path("".join(poly([(x, 176), (x + 3, 176), (x * 2.4 + 6, 700), (x * 2.4, 700)]) for x in range(-300, 301, 40)), "#22345A", 0.11, A), path(oval(0, 188, 176, 14), "#1C2C4E", 0.12, A),
          *art(A, (0, 0), 0.3, [(rect(-112, 14, 9, 170) + rect(103, 14, 9, 170) + rect(-34, 14, 7, 150) + rect(27, 14, 7, 150) + rect(-34, 120, 68, 6), "#1A2238"), (rect(-152, 0, 304, 16), "#1F6F78"), (rect(-152, 0, 304, 5), "#FFFFFF"), (rect(-152, 16, 304, 5), "#15525A")]), *art(A, (0, 0), 0.4, [(rect(-3, -34, 6, 38), "#2A2A3A"), (rect(-3, -36, 6, 4), "#FFFFFF"), (rect(-9, 4, 18, 9), "#2A2A3A")]),
          *bat(-1, "#D9303F", "#8A1A2A"), *bat(1, "#26304F", "#121830"), *[path(oval(0, 0, r), "#FFFFFF", 0.65, A, alpha=a, moves=[move("x", T, *[(t, p[0]) for t, p in hop], phase=-d % 1, ease="line"), move("y", T, *[(t, p[1]) for t, p in hop], phase=-d % 1)]) for r, a, d in ((5.5, 0.18, 0.05), (6.6, 0.3, 0.025))], *art(A, (0, 0), 0.7, [(oval(0, 0, 9), "#FFFFFF"), (oval(2.4, 2.6, 5), "#E3E6EE")], [move("x", T, *[(t, p[0]) for t, p in hop], ease="line"), move("y", T, *[(t, p[1]) for t, p in hop])]),
          *[path("".join(poly([(x + 9 * math.cos(t) , 0 + 5 * math.sin(t) - 4), (x + 17 * math.cos(t), 9 * math.sin(t) - 5)], False) for t in (-2.6, -1.9, -1.2, -0.5)), None, 0.5, A, stroke="#FFFFFF", width=2, moves=[move("alpha", T, (0, 0), (0.33, 0), (0.35, 1), (0.42, 0), (1, 0), phase=p, ease="line")]) for x, p in ((56, 0), (-56, 0.5))]]
write(__file__, layers, ["#FFF3D6", "#FBE8C4"], [0, 1], L, still=0.42)
