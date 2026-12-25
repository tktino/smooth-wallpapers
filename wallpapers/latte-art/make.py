"""Writes live.json: A latte with a leaf in the foam, seen from above. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.585)
q = random.Random(4)
R = 112
def rosetta(k):
    """The leaf of milk, drawn as one heart above many thin crescents."""
    d = ""
    for i in range(7):
        y, w = -58 + i * 17, (34, 48, 58, 60, 54, 42, 26)[i] * k
        d += curve([(0, y + 15), (-w * 0.55, y + 7), (-w, y - 9), (-w * 0.86, y - 13), (-w * 0.42, y - 2), (0, y + 4), (w * 0.42, y - 2), (w * 0.86, y - 13), (w, y - 9), (w * 0.55, y + 7)], True)
    return d + curve([(0, -62), (-15, -84), (-27, -76), (-22, -60), (0, -44), (22, -60), (27, -76), (15, -84)], True)
bean = lambda x, y, s, t: [f for f in (poly([(x + s * (12 * math.cos(a) * math.cos(t) - 8 * math.sin(a) * math.sin(t)), y + s * (12 * math.cos(a) * math.sin(t) + 8 * math.sin(a) * math.cos(t))) for a in [i * math.pi / 12 for i in range(24)]]), ribbon([(x + s * (u * math.cos(t) - v * math.sin(t)), y + s * (u * math.sin(t) + v * math.cos(t)), 1.3 * s) for u, v in ((-10, 1), (-4, -2), (3, 2), (10, -1))]))]
beans = [bean(x, y, s, t) for x, y, s, t in ((-140, -148, 1.3, 0.5), (-112, -172, 1.15, 1.9), (150, -150, 1.2, 2.6), (128, 196, 1.3, 0.9), (156, 176, 1.15, 2.2), (150, 214, 1.2, 0.1), (-152, 196, 1.2, 2.8))]
grain = "".join(ribbon([(x, y, 0.5), (x + 60, y + q.uniform(-2, 2), 1.1), (x + 120, y + q.uniform(-2, 2), 0.5)]) for x, y in ((q.uniform(0, 300), q.uniform(-420, 330)) for _ in range(46)))
layers = [path("".join(rect(-2000, y, 4000, 2.4) for y in range(-450, 340, 88)), "#8F5C3A", 0.03, A), path(grain, "#A8704A", 0.02, (0, 0.585), tile=440), path("".join(f[0] for f in beans), "#4A2A1C", 0.2, A), path("".join(f[1] for f in beans), "#7F4F34", 0.21, A),
          path(oval(10, 14, 158), "#6E4329", 0.1, A, alpha=0.55), path(oval(0, 0, 156), "#F2E9DC", 0.3, A), path(oval(0, 0, 144), "#E3D6C4", 0.31, A), path(oval(0, 0, 138), "#EFE5D6", 0.32, A), path(poly(rounded(96, -17, 66, 34, 14)), "#5FA8A0", 0.4, A), path(poly(rounded(104, -8, 44, 16, 8)), "#EFE5D6", 0.41, A), path(oval(6, 8, 124), "#CDBCA6", 0.35, A, alpha=0.7), path(oval(0, 0, 124), "#5FA8A0", 0.42, A), path(oval(-3, -3, 119), "#7FC4BA", 0.42, A), path(oval(0, 0, R), "#6B3A1F", 0.43, A), path(oval(0, 2, R - 4), "#A8683A", 0.44, A), path(oval(0, 3, R - 13), "#B87844", 0.44, A),
          *art(A, (0, 6), 0.5, [(rosetta(1.18), "#E2BE92"), (rosetta(1), "#FFF6E6"), (ribbon([(0, -60, 0.6), (0, 0, 1.6), (0, 66, 1.2)]), "#C99A66")], [move("turn", 12, -2.5, 2.5, -2.5), move("scale", 6, 1, 1.02, 1)]), path("".join(oval(x, y, r) for x, y, r in ((-70, 56, 3), (-78, 46, 2), (-62, 66, 2), (74, -50, 2.6), (80, -40, 1.8), (68, 64, 2.4))), "#E8C79A", 0.52, A, moves=[move("turn", 24, 0, 360, ease="line")]),
          *art(A, (-118, 154), 0.6, [(ribbon([(-52, 20, 5), (0, 0, 3), (44, -17, 3)]), "#C9CED6"), (poly([(58 + 20 * math.cos(a) * 0.93 - 12 * math.sin(a) * -0.37, -22 + 20 * math.cos(a) * -0.37 + 12 * math.sin(a) * 0.93) for a in [i * math.pi / 14 for i in range(28)]]), "#C9CED6"), (oval(57, -22, 11, 7), "#E9EDF2")]),
          *[path(curve([(-7, 0), (3, -24), (-7, -48), (4, -74), (11, -74), (1, -48), (11, -24), (1, 0)], True), "#FFFFFF", 0.7, A, (x, -20), alpha=0.22, moves=[move("y", 6, 10, -60, phase=p, ease="line"), move("x", 6, -5, 6, -5, phase=p), move("scale", 6, 0.8, 1.5, phase=p), move("alpha", 6, (0, 0), (0.25, 1), (1, 0), phase=p)]) for x, p in ((-40, 0), (0, 0.4), (40, 0.7))]]
write(__file__, layers, ["#7A4A30", "#965F3E", "#8A5638"], [0, 0.45, 1], L, still=2)
