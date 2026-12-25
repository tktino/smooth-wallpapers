"""Writes live.json: Skateboarding: a board rolls up and down a sunset bowl. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.52)
q = random.Random(4)
R = 176
bowl = [(R * math.sin(a), R * math.cos(a)) for a in [math.radians(t) for t in range(-80, 81, 5)]]
swing = lambda extra=0: [move("turn", 4, 66 + extra, -66 - extra, 66 + extra)]
def palm(x, y, h, lean, s, p):
    fan = "".join(curve([(lean, -h), (lean + 34 * s * math.cos(a), -h + 26 * s * math.sin(a) - 12 * s), (lean + 62 * s * math.cos(a), -h + 48 * s * math.sin(a) + 8 * s), (lean + 30 * s * math.cos(a), -h + 24 * s * math.sin(a))], True) for a in (-2.7, -2.1, -1.0, -0.4, 0.35, 2.8)) + leaf(lean, -h, 44 * s, 6 * s, 0.25) + leaf(lean, -h, 40 * s, 6 * s, -0.3)
    return [path(ribbon([(0, 44, 6 * s), (lean * 0.3, -h * 0.5, 4.4 * s), (lean, -h, 3 * s)]), "#5A2A68", 0.1, (x, y)), path(fan, "#5A2A68", 0.11, (x, y), moves=[move("x", 6, -1.5, 1.5, -1.5, phase=p)])]
wall = poly([(-600, 30)] + bowl + [(600, 30), (600, 700), (-600, 700)])
inner = lambda k: [(x * k, y * k) for x, y in bowl]
layers = [*sun((0.5, 0.42), 92, "#FFE07A", "#FF8A7A", 3.0), path("".join(rect(-math.sqrt(92 ** 2 - (y + h) ** 2), y, 2 * math.sqrt(92 ** 2 - (y + h) ** 2), h) for y, h in ((14, 4), (30, 6), (48, 8), (68, 10))), "#F2857F", 0.03, (0.5, 0.42)), *clouds([(0.10, 460, 1), (0.22, 540, -1)], "#FFB0B8", L, 0.55, 0.05, 1.3), *palm(0.10, 0.52, 200, 22, 1.2, 0), *palm(0.93, 0.52, 164, -22, 1.05, 0.4), path(poly(bowl + [(x * 0.93, y * 0.90 - 6) for x, y in bowl[::-1]]), "#8F62B0", 0.21, A), path(wall, "#3F2F78", 0.3, A), path(poly(bowl, False), None, 0.32, A, stroke="#C9A8F0", width=6), path("".join(poly([(x, y), (x * 1.5, y * 1.5)], False) for x, y in bowl[3:-3:3]), None, 0.31, A, stroke="#4F3D90", width=3), path("".join(star(5, r, r * 0.42, x, y, t) for x, y, r, t in ((-118, 210, 24, 0.2), (104, 232, 30, -0.3), (-20, 268, 18, 0.5))), "#F2609A", 0.34, A), path("".join(oval(x, y, r) for x, y, r in ((-66, 246, 12), (54, 216, 9), (150, 180, 14), (-152, 160, 9))), "#3FC4C8", 0.34, A), path(curve([(-150, 290), (-120, 262), (-90, 296), (-60, 266), (-30, 300), (0, 272), (30, 302), (60, 268), (90, 300), (120, 266), (150, 292)]), None, 0.34, A, stroke="#FFD45F", width=6),
          *[path("".join(oval(R * 0.965 * math.sin(math.radians(k * 5)), R * 0.965 * math.cos(math.radians(k * 5)), 2.4) for k in range(-3, 4)), "#FFFFFF", 0.5, A, alpha=a, moves=[move("turn", 4, 66, -66, 66, phase=-p % 1)]) for a, p in ((0.22, 0.05), (0.12, 0.09))],
          *art(A, (0, 0), 0.6, [(rect(-29, R - 21, 11, 6) + rect(18, R - 21, 11, 6), "#C9CEDC"), (curve([(-56, R - 34), (-44, R - 26), (0, R - 25), (44, R - 26), (56, R - 34)]) + f"L{58} {R - 30}" + curve([(58, R - 30), (45, R - 20), (0, R - 19), (-45, R - 20), (-58, R - 30)])[len(f"M58 {R - 30}"):] + "Z", "#F2609A"), (curve([(-55, R - 36), (-43, R - 28), (0, R - 27), (43, R - 28), (55, R - 36), (43, R - 25), (0, R - 24), (-43, R - 25)], True), "#2A1F3A"), (oval(-24, R - 10, 8) + oval(24, R - 10, 8), "#FFF3D0"), (oval(-24, R - 10, 3) + oval(24, R - 10, 3), "#E8984F")], swing())]
write(__file__, layers, ["#5A3A98", "#E06A98", "#FFB47A"], [0, 0.32, 0.52], L, still=0.6, calm=("#6A3F98", 0.27, 0.11, 0.75))
