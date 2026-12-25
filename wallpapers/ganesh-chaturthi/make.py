"""Writes live.json: Ganesh Chaturthi: Ganesha with a plate of sweets, among marigolds. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, GOLD = 24, (0.5, 0.66), "#F2C04B"
def modak(x, y, s):
    """A steamed dumpling with pleats that meet in a tip: Ganesha's favorite."""
    z = lambda l: [(x + a * s, y + b * s) for a, b in l]
    return curve(z([(0, -46), (5, -32), (20, -16), (29, 4), (22, 19), (0, 23), (-22, 19), (-29, 4), (-20, -16), (-5, -32)]), True), "".join(ribbon([(x + u * 0.12 * s, y - 36 * s, 0.5 * s), (x + u * 0.75 * s, y - 14 * s, 1.5 * s), (x + u * s, y + 6 * s, 1.3 * s), (x + u * 0.85 * s, y + 17 * s, 0.4 * s)]) for u in (-20, -10, 0.1, 10, 20))
M = [[(-66, 6, 1.05), (0, 2, 1.05), (66, 6, 1.05)], [(-34, -34, 1.05), (34, -34, 1.05)], [(0, -76, 1.1)]]
def hibiscus(x, y, s, p):
    m = [move("turn", 8, -3, 3, -3, phase=p)]
    return art(A, (x, y), 0.6, [("".join(leaf(0, 0, 44 * s, 11 * s, a) for a in (0.62, 1.9, 3.1, 4.4, 5.6)), "#3F8A4A"), (ring(5, 2, 36 * s, 0.95, 0.25), "#D9263F"), (ring(5, 2, 26 * s, 0.4, 0.25), "#F25A68"), (oval(0, 0, 6 * s), "#8A1230"), (ribbon([(0, 0, 2.2 * s), (10 * s, -14 * s, 2 * s), (18 * s, -26 * s, 1.6 * s)]), "#F7C04B"), ("".join(oval((13 + a) * s, (-20 + b) * s, 2 * s) for a, b in ((0, 2), (6, -1), (1, -5), (7, -8), (3, -11))), "#FFE07A")], m)
swag = lambda x0, x1, y, sag, m: [(x0 + (x1 - x0) * i / m, y + sag * 4 * (i / m) * (1 - i / m)) for i in range(m + 1)]
S1 = swag(-190, 0, 0, 58, 15) + swag(0, 190, 0, 58, 15)[1:]
layers = [*glow("#FFE48F", 260, 0.10, 6, 0.02, (0.5, 0.42), near=0.3), path(ring(32, 60, 168, 0.5), "#FFD45F", 0.04, (0.5, 0.42), alpha=0.9, moves=[move("turn", 24, 0, 90, ease="line")]), path(ring(32, 60, 146, 0.36, 0.5), "#F28A3F", 0.05, (0.5, 0.42), moves=[move("turn", 24, 0, -90, ease="line")]), path(oval(0, 0, 92), "#C8323F", 0.06, (0.5, 0.42)), path(poly(around(0, 0, 84, 84, 6)), None, 0.06, (0.5, 0.42), stroke=GOLD, width=3), path("".join(oval(74 * math.cos(a), 74 * math.sin(a), 3) for a in [i * math.pi / 12 for i in range(24)]), "#FFE07A", 0.06, (0.5, 0.42)),
          *art((0.5, 0.42), (0, 12), 0.07, [("".join(leaf(0, 14, 62, 12, a) for a in (-1.35, -0.95, 0.95, 1.35)), "#E09A2F"), ("".join(leaf(0, 14, 66, 12, a) for a in (-0.62, 0.62, -0.2, 0.2)), GOLD), ("".join(leaf(0, 14, 48, 10, a) for a in (-1.0, 1.0, -0.42, 0.42, 0)), "#FFE48F")]), path(rect(-2000, 0, 4000, 900), "#6B1838", 0.2, (0.5, 0.72)), path(rect(-2000, 0, 4000, 6) + "".join(poly([(x, 6), (x + 15, 24), (x + 30, 6)]) for x in range(-360, 360, 30)), GOLD, 0.21, (0.5, 0.72)),
          path(oval(0, 62, 150, 26), "#4A0F26", 0.3, A), path(rect(-34, 34, 68, 26) + oval(0, 60, 52, 12), "#B8862F", 0.3, A), path(oval(0, 26, 142, 32), "#C9962F", 0.31, A), path(oval(0, 20, 142, 32), GOLD, 0.32, A), path(oval(0, 19, 124, 25), "#FFDF8A", 0.33, A), *[l for k, r in enumerate(M) for l in art(A, (0, 0), 0.4 + 0.04 * k, [("".join(modak(*v)[0] for v in r), ("#F5E3C6", "#FAECD4", "#FFF5E3")[k]), ("".join(modak(*v)[1] for v in r), "#DCC09A")])],
          *art(A, (0, 0), 0.55, [("".join(leaf(x, 40, h, 3, a) for x, h, a in ((-24, 58, -0.75), (-18, 66, -0.4), (-10, 60, -0.1), (10, 60, 0.12), (18, 66, 0.4), (24, 58, 0.75))), "#4F9A3F"), (rect(-27, 32, 54, 8), "#D9263F")]), *hibiscus(-92, 34, 0.95, 0), *hibiscus(92, 34, 0.95, 0.4), *diya(A, [(-120, 118, 1.2), (0, 126, 1.35), (120, 118, 1.2)], 0.7),
          *[path("".join(oval(x, y, 8) for i, (x, y) in enumerate(S1) if i % 2 == k), c, 0.8, (0.5, 0.0), (0, 10), moves=[move("y", 6, 0, 2, 0)]) for k, c in enumerate(("#F28A2F", "#FFD03F"))], *[path("".join(oval(x, 14 * i, 7.6) for x in (-168, -136, -64, 64, 136, 168) for i in range(k, 9 if abs(x) != 64 else 5, 2)), c, 0.82, (0.5, 0.0), (0, 14), moves=[move("x", 6, -2, 2, -2)]) for k, c in enumerate(("#FFD03F", "#F28A2F"))], *falling(18, (26, 40), [[(oval(0, 0, 4, 2.4), "#FF9F3F")], [(oval(0, 0, 2.6, 4), "#F0508A")]], L, 3, 0, (8, 18), (4, 6), 0.9)]
write(__file__, layers, ["#8A1F4F", "#C8433F", "#E8803F"], [0, 0.45, 0.8], L, still=1, calm=("#8A1F4F", 0.27, 0.11, 0.75))
