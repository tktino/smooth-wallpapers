"""Writes live.json: A basket of yarn, needles at work and a curious kitten. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.66)
q = random.Random(5)
def ball(x, y, r, c, dark, light, d, moves=(), t=0.0):
    """A ball of yarn: bundles of threads that go around it."""
    def thread(a, k):
        o = []
        for i in range(-8, 9):
            u = i / 8
            px, py = r * 0.97 * u, k * r * math.sqrt(max(0, 1 - u * u)) * 0.96
            o.append((px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a), 0.2 + r * 0.022 * math.sqrt(max(0, 1 - u * u))))
        return ribbon(o)
    return art(A, (x, y), d, [(oval(0, 0, r), c), ("".join(thread(t + 0.6, k) for k in (-0.86, -0.7, -0.54, -0.38, -0.22)), dark), ("".join(thread(t + 2.2, k) for k in (-0.75, -0.6, -0.45, -0.3)), light), ("".join(thread(t - 0.7, k) for k in (0.2, 0.36, 0.52, 0.68, 0.84)), dark)], moves)
weave = lambda y0, y1, w0, w1: "".join(poly(rounded(x - 10 + (0 if r % 2 else 11), y, 20, 9, 4)) for r, y in enumerate(range(y0, y1, 11)) for x in range(-w0 + 14, w0 - 20, 22))
roll = [move("x", 12, 0, 26, 0), move("turn", 12, 0, 36, 0)]
paw = [move("turn", 6, (0, 0), (0.4, 0), (0.5, -10), (0.6, 0), (0.7, -9), (0.8, 0), (1, 0))]
kit_ = "#8A7F9A"
K = (112, 70)
cat = [(curve([(-34, 72), (-38, 30), (-22, -4), (22, -4), (38, 30), (34, 72)], True), kit_), (curve([(-14, 72), (-16, 30), (0, 14), (16, 30), (14, 72)], True), "#F7F0EA"), (curve([(-34, -18), (-37, -54), (-16, -46), (16, -46), (37, -54), (34, -18), (22, 2), (0, 8), (-22, 2)], True), kit_), (poly([(-32, -36), (-33, -48), (-22, -42)]) + poly([(32, -36), (33, -48), (22, -42)]), "#F2A8B8"), ("".join(poly([(x - 2, -44), (x + 2, -44), (x, -31)]) for x in (-9, 0, 9)), "#6A5F7F"), (oval(0, -6, 13, 9), "#F7F0EA"), (oval(-14, -19, 6.4, 7) + oval(14, -19, 6.4, 7), "#2A2238"), (oval(-12, -21.5, 2.2) + oval(16, -21.5, 2.2), "#FFFFFF"), (poly([(-3.4, -11), (3.4, -11), (0, -7)]), "#F2738A"), (ribbon([(-7, -4, 0.7), (-3, -2, 1), (0, -7, 0.8), (3, -2, 1), (7, -4, 0.7)]), "#6A5F7F")]
wool = lambda l, c, d, **m: path(curve(l), None, d, A, stroke=c, width=3, **m)
layers = [path("".join(oval(x, y, 7) for x in range(0, 360, 60) for y in range(-900, 900, 120)) + "".join(oval(x + 30, y + 60, 7) for x in range(0, 360, 60) for y in range(-900, 900, 120)), "#F2D3C0", 0.02, (0, 0.5), tile=360), path(ALL(88), "#C98F6B", 0.1, A), path(rect(-2000, 88, 4000, 6), "#E0AD88", 0.11, A), path(oval(0, 128, 210, 38), "#8FB8B0", 0.12, A), path(oval(0, 126, 188, 32), "#A9CEC4", 0.13, A), path(poly(around(0, 126, 170, 27, 6)), None, 0.14, A, stroke="#F7F0E3", width=2.4),
          *art(A, (-44, 0), 0.2, [(poly([(-34, -170), (-30, -172), (6, -40), (2, -38)]) + poly([(40, -186), (44, -184), (4, -36), (0, -38)]), "#D9A05F"), (oval(-32, -173, 6) + oval(43, -188, 6), "#8A4F34")], [move("turn", 6, -1, 1, -1)]), *ball(-92, -38, 38, "#F2B13F", "#C98820", "#FFD27A", 0.24, t=0.3), *ball(6, -36, 36, "#4FA8A0", "#2F7F78", "#8AD0C6", 0.24, t=1.4), *ball(-44, -58, 46, "#E8607A", "#B83F5A", "#FF9AAC", 0.26, t=0),
          path(curve([(-134, -22), (-126, 60), (-112, 104), (24, 104), (38, 60), (46, -22)]) + "Z", "#A8703F", 0.3, A), path(shifted("".join(poly(rounded(x + (0 if r % 2 else 11) - 9, y, 18, 8, 4)) for r, y in enumerate(range(-8, 96, 11)) for x in range(-int(82 - max(0, (y + 8)) * 0.17) + 12, int(82 - max(0, (y + 8)) * 0.17) - 14, 22)), -44, 0), "#C98F58", 0.31, A), path(poly(rounded(-142, -34, 196, 18, 9)), "#C98F58", 0.32, A), path("".join(poly([(x, -34), (x + 7, -34), (x + 13, -16), (x + 6, -16)]) for x in range(-134, 40, 16)), "#A8703F", 0.33, A),
          wool([(150, 160), (120, 172), (80, 160), (40, 176), (2, 168), (-30, 150)], "#7F6FD0", 0.5, moves=[move("y", 12, 0, 2, 0)]), *ball(-6, 148, 27, "#8F7FE0", "#6A5AC0", "#B8ACF5", 0.55, roll, 0.8),
          path(curve([(30, 60), (52, 52), (66, 30), (56, 8), (46, 12), (50, 28), (40, 40), (24, 46)], True), kit_, 0.4, A, (K[0], K[1] + 8), moves=[move("turn", 4, -4, 5, -4)]), path(oval(0, 74, 46, 8), "#5F8A82", 0.41, A, K, alpha=0.5), *art(A, K, 0.45, cat[:2]), *art(A, K, 0.47, cat[2:], [move("turn", 12, -5, 4, -5), move("y", 6, 0, -1.4, 0)]), path(oval(-13, 74, 11, 7) + oval(13, 74, 11, 7), "#F7F0EA", 0.48, A, K)]
write(__file__, layers, ["#F7E0D0", "#F2D0B8"], [0, 0.7], L, still=3)
