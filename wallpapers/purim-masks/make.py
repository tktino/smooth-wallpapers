"""Writes live.json: Purim: masks, noisemakers and three-cornered cookies. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.42)
mask = curve(sides([(0, -26), (30, -40), (74, -44), (104, -58), (92, -14), (64, 26), (30, 24), (8, 4)]), True)
eye = lambda s: curve([(s * 22, -8), (s * 40, -20), (s * 64, -14), (s * 48, 2), (s * 30, 2)], True)
feather = lambda a, l: leaf(0, -34, l, l * 0.13, a)
cookie = lambda x, y, s, t: curve([(x + r * s * math.sin(t + i * 1.0472), y - r * s * math.cos(t + i * 1.0472)) for i in range(6) for r in [29 if i % 2 == 0 else 18]], True)
C = [(-104, 60, 1.1, 0.1), (-54, 92, 1.2, 0.9), (4, 74, 1.15, 0.2), (62, 98, 1.2, 1.3), (108, 62, 1.1, 0.4), (-104, 126, 1.0, 1.7), (12, 134, 1.1, 0.7), (112, 134, 1.0, 0.1)]
B = (0.5, 0.70)
layers = [path("".join(poly([(0, 0), (900 * math.cos(a), 900 * math.sin(a)), (900 * math.cos(a + 0.196), 900 * math.sin(a + 0.196))]) for a in [i * math.pi / 8 for i in range(16)]), "#7A3FA8", 0.02, A, alpha=0.5, moves=[move("turn", 12, 0, 22.5, ease="line")]), *glow("#F28AD0", 200, 0.08, 5, 0.03, A, near=0.4), *[path("".join(feather(a, l) for a, l in f), c, 0.2, A, moves=[move("turn", 3, -2.4, 2.4, -2.4, phase=p)]) for f, c, p in ((((-0.9, 120), (-0.3, 158), (0.3, 158), (0.9, 120)), "#2FB8A8", 0), (((-0.6, 144), (0, 172), (0.6, 144)), "#F2B52F", 0.3), (((-1.1, 96), (-0.15, 136), (0.15, 136), (1.1, 96)), "#F0508A", 0.6))],
          path(mask, "#F2B52F", 0.3, A), path(mask, None, 0.3, A, stroke="#FFE48F", width=3), path(eye(1) + eye(-1), "#3A1A5A", 0.31, A), path("".join(oval(s * x, y, 3.4) for s in (-1, 1) for x, y in ((14, -26), (30, -32), (48, -35), (66, -36), (82, -38), (76, -16), (66, 2), (52, 14), (34, 14))), "#F0508A", 0.32, A), path(poly([(0, -40), (9, -26), (0, -10), (-9, -26)]), "#2FB8A8", 0.33, A, moves=[move("scale", 3, 1, 1.15, 1)]),
          path(rect(-2000, 0, 4000, 1000), "#2A1248", 0.4, B), path("".join(poly([(x, 0), (x + 15, 14), (x + 30, 0)]) for x in range(0, 360, 30)), "#F2B52F", 0.41, B, tile=360), path(oval(0, 100, 172, 74), "#8A4FC0", 0.42, B), path(oval(0, 96, 158, 65), "#F7EBFA", 0.42, B), path("".join(cookie(*v) for v in C), "#D99A4F", 0.5, B), path("".join(oval(x, y, 11 * s) for x, y, s, _ in C), "#5A2440", 0.51, B), path("".join(oval(x - 3, y - 4, 3 * s) for x, y, s, _ in C), "#A85A7F", 0.52, B),
          *[l for x, p in ((0.13, 0), (0.88, 0.5)) for l in [path(rect(-3, -8, 6, 70), "#F7E3B8", 0.6, (x, 0.60)), *art((x, 0.60), (0, 0), 0.61, [(poly([(0, -14), (46, -14), (46, 14), (0, 14)]), "#2FB8A8"), (rect(8, -9, 30, 4) + rect(8, 4, 30, 4), "#F2B52F"), (oval(0, 0, 9), "#F0508A")], [move("turn", 2, 0, 360, phase=p, ease="line")])]], *falling(46, (40, 70), [[(rect(-3, -3, 6, 6), "#F2B52F")], [(oval(0, 0, 3), "#2FB8A8")], [(rect(-2, -4, 4, 8), "#F0508A")]], L, 5, 0, (6, 14), (3, 4), 0.8)]
write(__file__, layers, ["#4A1F7F", "#8A2F8F", "#C84A8A"], [0, 0.45, 0.75], L, still=1)
