"""Writes live.json: Makar Sankranti: a whole city on the roofs with kites. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, R = 24, (0.5, 0.78)
def kite(x, y, s, a, b, p, w, back):
    m = along(24 / w, lambda t: (x + 16 * math.sin(6.28319 * t) * s, y + 11 * math.sin(12.5664 * t) * s), 32, p, False) + [move("turn", 24 / w, back - 9, back + 9, back - 9, phase=p)]
    at = (0.5, 0.36)
    string = path(curve([(0, 34 * s), (6, 150), (-10, 290), (14, 460)]), None, 0.1, at, stroke="#FFFFFF", width=0.9, alpha=0.7, moves=m)
    return [string] + art(at, (0, 0), round(0.1 + s * 0.2, 2), [(poly([(0, -36 * s), (32 * s, 0), (0, 36 * s), (-32 * s, 0)]), a), (poly([(0, -36 * s), (32 * s, 0), (0, 0)]) + poly([(0, 36 * s), (-32 * s, 0), (0, 0)]), b), (poly([(-7 * s, 46 * s), (0, 34 * s), (7 * s, 46 * s)]) + rect(-0.7 * s, -36 * s, 1.4 * s, 72 * s), "#FFFFFF")], m)
K = [(-86, -150, 1.0, "#D9303F", "#FFD03F", 0, 3, 12), (70, -196, 0.8, "#2F8FC8", "#FFFFFF", 0.3, 4, -10), (96, -60, 1.15, "#7A3FA8", "#F28AB0", 0.6, 3, 16), (-30, -66, 0.7, "#2F9A5A", "#C8E85F", 0.2, 4, -14), (-124, -20, 0.62, "#F28A2F", "#FFF3C4", 0.8, 5, 8), (20, 12, 0.6, "#D9303F", "#2F2F5F", 0.5, 4, -8)]
q = random.Random(4)
house = [(-190, 60, 62), (-132, 54, 34), (-80, 64, 76), (-18, 56, 48), (36, 62, 70), (96, 50, 38), (144, 60, 84)]
layers = [*sun((0.22, 0.60), 40, "#FFF3C4", "#FFE07A", 4), *clouds([(0.09, 460, 1), (0.44, 540, -1)], "#FFFFFF", L, 0.6), *[path("".join(poly([(x, y - 8 * s), (x + 7 * s, y), (x, y + 8 * s), (x - 7 * s, y)]) for x, y, s in l), c, 0.05, (0, 0.10), tile=420, moves=[move("y", 6, 0, -7, 0, phase=k / 3), move("x", 8, -5, 5, -5, phase=k / 3)]) for k, (c, l) in enumerate((("#D9303F", ((30, 60, 0.8), (180, 20, 0.6), (300, 170, 0.8), (110, 230, 0.7))), ("#7A3FA8", ((90, 120, 0.7), (250, 90, 0.8), (380, 30, 0.6), (350, 250, 0.7))), ("#2F9A5A", ((140, 170, 0.6), (220, 210, 0.8), (50, 190, 0.7), (330, 110, 0.6)))))],
          *[l for v in K for l in kite(*v)],
          path("".join(rect(x + 10, -h - 26, 40, h + 40) for x, w, h in house), "#D98A6B", 0.4, R, (24, 0)), *[path("".join(rect(x, -h, w, 700) for i, (x, w, h) in enumerate(house) if i % 3 == k), c, 0.5, R) for k, c in enumerate(("#C8705F", "#F2B98A", "#E8998F"))], path("".join(rect(x - 3, -h - 8, w + 6, 9) for x, w, h in house), "#FFF0DC", 0.51, R), path("".join(rect(x + a, -h + b, 11, 17) + oval(x + a + 5.5, -h + b, 5.5) for x, w, h in house for a in (12, 36) for b in range(26, 200, 40)), "#8A3F4A", 0.52, R),
          path("".join("M%d 0C%d 14 %d 14 %d 0" % (x, x + 20, x + 40, x + 60) for x in range(0, 360, 60)), None, 0.6, (0, 0.90), tile=360, stroke="#FFF0DC", width=1.2), *[path("".join(poly([(x, 6), (x + 12, 6), (x + 6, 20)]) for x in range(8 + 20 * k, 360, 60)), c, 0.6, (0, 0.90), tile=360) for k, c in enumerate(("#FFD03F", "#2F9A8A", "#D9303F"))]]
write(__file__, layers, ["#4FA8E0", "#A8DAEC", "#FFE3B0"], [0, 0.45, 0.76], L, still=1, calm=("#5FB0E2", 0.27, 0.11, 0.75))
