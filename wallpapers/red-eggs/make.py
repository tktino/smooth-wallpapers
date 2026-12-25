"""Writes live.json: Orthodox Easter: red eggs and candles below domes at midnight. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 24, (0.5, 0.62)
q = random.Random(9)
dome = lambda x, y, w: curve([(x - w * 0.62, y), (x - w, y - w * 0.62), (x - w * 0.5, y - w * 1.4), (x, y - w * 2.1), (x + w * 0.5, y - w * 1.4), (x + w, y - w * 0.62), (x + w * 0.62, y)]) + "Z"
cross = lambda x, y, s: rect(x - s, y - 26 * s, 2 * s, 28 * s) + rect(x - 5 * s, y - 22 * s, 10 * s, 1.8 * s) + rect(x - 8 * s, y - 17 * s, 16 * s, 2 * s) + poly([(x - 5 * s, y - 9 * s), (x + 5 * s, y - 6 * s), (x + 5 * s, y - 4 * s), (x - 5 * s, y - 7 * s)])
D = [(0, -170, 30), (-58, -124, 20), (58, -124, 20), (-98, -88, 15), (98, -88, 15)]
E_ = [(-34, 40, 1.2), (0, 34, 1.3), (34, 40, 1.2), (-17, 54, 1.25), (18, 55, 1.25)]
T = (0.5, 0.80)
layers = [*stars(170, 4, 0.55), *glow("#F7B25F", 260, 0.07, 6, 0.04, (0.5, 0.52), moves=[move("alpha", 6, 0.8, 1, 0.8)], near=0.3), *art(H, (0, 0), 0.15, [("".join(rect(x - w * 0.62, y, w * 1.24, 60) for x, y, w in D), "#F2E4D0"), (rect(-116, -84, 232, 130) + rect(-30, -130, 60, 60), "#FFF3E0"), ("".join(dome(*v) for v in D[1:]), "#3F7FB8"), (dome(*D[0]), "#F2C04B"), ("".join(cross(x, y - w * 2.05, w / 24) for x, y, w in D), "#FFE07A"), (rect(-120, -88, 240, 6) + rect(-120, 20, 240, 6), "#C98F5F"), ("".join(star(5, 4, 1.8, x + a, y - w * b) for x, y, w in D[1:] for a, b in ((0, 0.9), (-7, 0.5), (7, 0.5))), "#FFE9A0")]),
          path("".join(rect(x - 7, -52, 14, 34) + oval(x, -52, 7) for x in (-88, -50, 50, 88)) + rect(-16, -46, 32, 92) + oval(0, -46, 16) + "".join(rect(x - 2.5, y + 14, 5, 20) for x, y, w in D[:3]), "#FFC45E", 0.16, H, moves=[move("alpha", 6, 1, 0.8, 1)]), path(ALL(44), "#2A1F3F", 0.2, H)]
crowd = [(430 / m * (i + 0.5 * (r % 2)) + q.uniform(-5, 5), r / 2 + q.uniform(0, 0.1)) for r, m in enumerate((15, 12, 10)) for i in range(m)]
layers += [path(folk([(x, 60 + 60 * v, 7 + 4 * v) for x, v in crowd]) + rect(0, 150, 430, 600), "#1D1530", 0.25, H, tile=430), *[path("".join(oval(x + 12, 64 + 60 * v, 2.4 + v * 1.6, 4 + v * 2) for i, (x, v) in enumerate(crowd) if i % 4 == k), "#FFD67A", 0.26, H, tile=430, moves=[move("alpha", 1.5, 1, 0.6, 0.95, 0.7, 1, phase=k / 4)]) for k in range(4)],
           path(rect(-2000, 30, 4000, 1000), "#7A2F33", 0.45, T), path("".join(poly([(x, 30), (x + 15, 48), (x + 30, 30)]) for x in range(0, 360, 30)), "#FFF6E6", 0.46, T, tile=360), path(oval(0, 62, 84, 20), "#FFF6E6", 0.5, T), path(oval(0, 60, 66, 13), "#E3D3BC", 0.5, T), path("".join(egg(*v) for v in E_), "#C81F2F", 0.55, T), path("".join(oval(x - 5 * s, y - 9 * s, 3 * s, 5 * s) for x, y, s in E_), "#F2707A", 0.56, T), path("".join(rect(x - 1.5 * s, y - 2 * s, 3 * s, 12 * s) + rect(x - 5 * s, y + 1 * s, 10 * s, 3 * s) for x, y, s in E_), "#FFE9C4", 0.57, T), *candles((0.5, 0.86), [(-126, 86, "#FFF0CC"), (126, 86, "#FFF0CC")], 0.6, 13, 70)]
write(__file__, layers, ["#0E1436", "#2A2558", "#6B3F5E"], [0, 0.4, 0.62], L, still=2, calm=("#141A3E", 0.27, 0.11, 0.75))
