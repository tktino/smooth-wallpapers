"""Writes live.json: Bowling: a strike under neon light. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.46)
T = 6
q = random.Random(8)
PIN = curve(sides([(0, -64), (8, -60), (10, -50), (6.5, -37), (8, -26), (14, -10), (14.5, 4), (8.5, 20)]), True)
OUT = curve(sides([(0, -67), (10, -62), (12.4, -50), (9, -37), (10.6, -26), (16.6, -10), (17, 4), (10.5, 23)]), True)
SIDE = curve([(1, -64), (8, -60), (10, -50), (6.5, -37), (8, -26), (14, -10), (14.5, 4), (8.5, 20), (4, 20), (9, 2), (8, -10), (3, -26), (3, -38), (5, -50)], True)
def pin(x, y, s, k):
    way = 1 if x > 0 or (x == 0 and k % 2) else -1
    v = q.uniform(0.7, 1.2)
    m = [move("x", T, (0, 0), (0.48, 0), (0.62, way * 90 * v + x * 0.8), (0.63, 0), (1, 0), ease="line"), move("y", T, (0, 0), (0.48, 0), (0.54, -58 * v), (0.62, -4), (0.63, -70), (0.76, -70), (0.86, 0), (1, 0)), move("turn", T, (0, 0), (0.48, 0), (0.62, way * 250 * v), (0.63, 0), (1, 0), ease="line"), move("alpha", T, (0, 1), (0.58, 1), (0.62, 0), (0.74, 0), (0.78, 1), (1, 1), ease="line")]
    z = lambda d: re.sub(r"-?\d+\.?\d*", lambda t: n(float(t[0]) * s), d)
    return art(A, (x, y), 0.4 + y / 1000, [(re.sub(r"-?\d+\.?\d*", lambda t: n(float(t[0]) * s), OUT), "#3F3870"), (z(PIN), "#FFFDF6"), (z(SIDE), "#D3D6EC"), (z(ribbon([(-7, -40, 2), (0, -39, 2), (7, -40, 2)]) + ribbon([(-6.6, -33, 1.6), (0, -32, 1.6), (6.6, -33, 1.6)])), "#E8404A")], m)
import re
spots = [(x * 37, -24, 0.86) for x in (-1.5, -0.5, 0.5, 1.5)] + [(x * 39, -8, 0.95) for x in (-1, 0, 1)] + [(x * 41, 10, 1.04) for x in (-0.5, 0.5)] + [(0, 30, 1.14)]
roll = [move("y", T, (0, 420), (0.08, 420), (0.48, 14), (0.52, -20), (1, -20), ease="line"), move("x", T, (0, -34), (0.08, -34), (0.3, -8), (0.48, 0), (1, 0)), move("scale", T, (0, 1.7), (0.08, 1.7), (0.48, 0.62), (1, 0.62), ease="line"), move("alpha", T, (0, 0), (0.05, 1), (0.50, 1), (0.53, 0), (1, 0))]
layers = [path("".join(star(4, r, r * 0.3, x, y) for x, y, r in ((q.uniform(-190, 190), q.uniform(-350, -130), q.uniform(3, 7)) for _ in range(30))), "#7F6FF0", 0.03, A, alpha=0.7, moves=[move("alpha", 6, 0.5, 1, 0.5)]), *[path(poly(l, False), None, 0.06, A, stroke=c, width=w, alpha=a, moves=[move("alpha", 3, 1, 0.75, 1, phase=p)]) for l, c, p in (([(-190, -120), (-150, -168), (150, -168), (190, -120)], "#FF5FB0", 0), ([(-190, -148), (-140, -204), (140, -204), (190, -148)], "#5FE0F0", 0.5)) for w, a in ((14, 0.22), (4, 1))], *[path(d, c, 0.06, A, moves=[move("alpha", 3, 1, 0.6, 1, phase=p)]) for d, c, p in ((star(5, 26, 11, 0, -262), "#FFD45F", 0.2), (star(5, 16, 7, -62, -250, -0.3) + star(5, 16, 7, 62, -250, 0.3), "#FF8AC8", 0.6))],
          path(rect(-112, -128, 224, 150), "#140F2E", 0.1, A), path(rect(-128, -134, 256, 40), "#4A3FB8", 0.5, A), path("".join(rect(x, -120, 26, 12) for x in range(-118, 110, 42)), "#FFD45F", 0.51, A, moves=[move("alpha", 1.5, 0.6, 1, 0.6)]), path(ALL(22), "#241A4A", 0.11, A), path(poly([(-92, 6), (92, 6), (250, 430), (-250, 430)]), "#1A1238", 0.12, A), path(poly([(-78, -30), (78, -30), (196, 430), (-196, 430)]), "#D99A5F", 0.13, A), path("".join(poly([(x * 9.75, -30), (x * 9.75 + 9.75, -30), (x * 24.5 + 24.5, 430), (x * 24.5, 430)]) for x in range(-8, 8, 2)), "#C98A50", 0.14, A), path("".join(poly([(x - 5, 236 + abs(x) * 0.5), (x, 214 + abs(x) * 0.5), (x + 5, 236 + abs(x) * 0.5)]) for x in (-84, -56, -28, 0, 28, 56, 84)), "#7A3F2A", 0.16, A),
          *[l for k, v in enumerate(spots) for l in pin(*v, k)], path(oval(0, 26, 34, 8), "#5A3420", 0.6, A, alpha=0.4, moves=roll), *art(A, (0, 0), 0.62, [(oval(0, 0, 33), "#5F3FD0"), (oval(-3, -4, 27), "#7F5FF0"), (oval(-11, -13, 10, 8), "#B8A4FF")], roll), path(oval(-6, 0, 4) + oval(6, 0, 4) + oval(0, 11, 4.4), "#1F1440", 0.63, A, moves=[*roll])]
layers.sort(key=lambda l: l["depth"])
write(__file__, layers, ["#1A1240", "#2F1F68"], [0, 0.5], L, still=1.7, calm=("#1A1240", 0.26))
