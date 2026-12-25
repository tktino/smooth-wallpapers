"""Writes live.json: Kwanzaa: seven candles, one more every night. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.60)
INK = ["#C8323F", "#C8323F", "#C8323F", "#1F1A20", "#2F8A4F", "#2F8A4F", "#2F8A4F"]
X = [-102, -68, -34, 0, 34, 68, 102]
order = [3, 0, 1, 2, 4, 5, 6]   # the black one first, then from left to right
q = random.Random(3)
def lit(i):
    t = 0.05 + order.index(i) * 0.11
    return [move("alpha", 24, (0, 0), (t, 0), (t + 0.015, 1), (0.93, 1), (0.98, 0), (1, 0))]
wood = "#7A4A2F"
zig = lambda x0, x1, y, h, s: poly([(x0 + s * i, y + (0 if i % 2 else h)) for i in range(int((x1 - x0) / s) + 1)] + [(x0 + s * i, y + 7 + (0 if i % 2 else h)) for i in range(int((x1 - x0) / s), -1, -1)])
corn = lambda x, y, a: [(ribbon([(x + math.sin(a) * t * 60, y - math.cos(a) * t * 60, w) for t, w in ((0, 8), (0.3, 12), (0.7, 11), (1, 4))]), "#F2C04B"), ("".join(oval(x + math.sin(a) * t * 60 + math.cos(a) * u, y - math.cos(a) * t * 60 + math.sin(a) * u, 2) for t in (0.15, 0.3, 0.45, 0.6, 0.75) for u in (-6, 0, 6)), "#D98F2F"), (leaf(x, y, 46, 8, a - 0.5) + leaf(x, y, 46, 8, a + 0.5), "#7FA04F")]
layers = [path("".join(poly([(x, y), (x + 20, y - 14), (x + 40, y), (x + 20, y + 14)]) for x, y in [(60 * i + 30 * (j % 2), 20 + 30 * j) for j in range(30) for i in range(6)]), "#8A3F2A", 0.02, (0, 0), tile=360, alpha=0.5), *glow("#FFC46B", 260, 0.09, 6, 0.04, A, (0, -90), near=0.35), path(rect(-2000, 0, 4000, 1100), "#2A1A1A", 0.2, A, (0, 60)), *[path(zig(0, 360, y, 14, 15), c, 0.21, A, (0, 60), tile=360) for y, c in ((8, "#2F8A4F"), (22, "#F2C04B"), (36, "#C8323F"))], *[path("".join(rect(x, 80 + (0 if (x // 30) % 2 else 14), 26, 12) for x in range(0, 360, 30)), "#F2C04B", 0.21, A, (0, 60), tile=360)], *art(A, (0, 0), 0.4, [(poly([(-124, 0), (124, 0), (112, 24), (-112, 24)]) + poly([(-60, 24), (60, 24), (84, 62), (-84, 62)]) + "".join(rect(x - 11, -14, 22, 16) for x in X), wood), (poly([(-124, 0), (124, 0), (121, 6), (-121, 6)]), "#A86A45"), ("".join(poly([(x, 28), (x + 9, 40), (x, 52), (x - 9, 40)]) for x in (-44, -22, 0, 22, 44)), "#F2C04B")])]
layers += [path("".join(rect(X[i] - 7, -86 + abs(3 - i) * 5, 14, 74 - abs(3 - i) * 5) for i in range(7) if INK[i] == c), c, 0.45, A) for c in ("#C8323F", "#1F1A20", "#2F8A4F")] + [path("".join(rect(X[i] - 5, -86 + abs(3 - i) * 5, 3, 74 - abs(3 - i) * 5) for i in range(7)), "#FFFFFF", 0.46, A, alpha=0.22)]
layers += [f for i in range(7) for f in flame(A, X[i], -91 + abs(3 - i) * 5, 1.0, i * 0.37 % 1, 0.5, 50 if i % 2 else 0, lit(i))]
layers += [*art(A, (0, 0), 0.6, corn(-116, 122, -0.9) + corn(-84, 128, 0.7)), *art(A, (102, 128), 0.6, [(curve([(-24, -56), (-20, -16), (0, -4), (20, -16), (24, -56)]) + "Z" + rect(-4, -8, 8, 22) + oval(0, 16, 20, 6), "#9A6240"), (oval(0, -56, 24, 7), "#4A2A20"), (zig(-20, 20, -40, 7, 5), "#F2C04B")]), *art(A, (0, 142), 0.6, [(curve([(-46, -10), (-34, 14), (0, 20), (34, 14), (46, -10)]) + "Z", "#A85F34"), (oval(-24, -18, 13) , "#D9303F"), (oval(2, -22, 14), "#F2962F"), (oval(26, -17, 12), "#7FB03F"), (oval(0, -10, 46, 6), "#C87F4F")])]
write(__file__, layers, ["#5A2420", "#8A3A2A"], [0, 0.6], L, still=21)
