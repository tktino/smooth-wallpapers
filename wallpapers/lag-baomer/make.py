"""Writes live.json: Lag BaOmer: songs around the biggest fire of the year. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, F = 12, (0.5, 0.72)
q = random.Random(3)
tongue = lambda x, w, h, b: curve([(x - w, 0), (x - w * 0.9, -h * 0.35), (x - w * 0.2 + b, -h * 0.7), (x + b, -h), (x + w * 0.35 + b, -h * 0.62), (x + w * 0.95, -h * 0.3), (x + w, 0), (x, 8)], True)
kid = lambda x, y, s: folk([(x, y - 34 * s, 8 * s)], 4.8)
layers = [*stars(180, 4, 0.55), path(hills(520, [50, 90, 60, 104]), "#1D2A58", 0.08, (0.2, 0.68), tile=520), path("".join(poly([(x, 10), (x + w / 2, -h), (x + w, 10)]) for x, w, h in [(i * 30 + q.uniform(0, 10), q.uniform(26, 40), q.uniform(40, 90)) for i in range(14)]), "#141E42", 0.12, (0, 0.71), tile=430), *[l for x, s in ((0.12, 0.35), (0.88, 0.3)) for l in flame((x, 0.69), 0, 0, 1.0 * s * 2, x, 0.13, 40)], path(ALL(0), "#2A2238", 0.2, F), *glow("#FF9A3F", 260, 0.08, 7, 0.21, F, (0, -70), [move("scale", 3, 1, 1.05, 0.98, 1)], near=0.25), path(oval(0, 14, 190, 34), "#8A4A34", 0.22, F, alpha=0.7),
          path(kid(-128, 6, 1.0) + kid(-92, -6, 0.85) + kid(100, -6, 0.9) + kid(136, 8, 1.05), "#120E22", 0.3, F),
          *[path("".join(poly([(x + a * u - b * v, y + b * u + a * v) for u, v in ((-w, -6), (w, -6), (w, 6), (-w, 6))]) for x, y, w, t in l for a, b in [(math.cos(t), math.sin(t))]), c, 0.4, F) for c, l in (("#5A3424", [(-24, 0, 70, -0.5), (24, 0, 70, 0.5), (0, 8, 80, 0)]), ("#7A4A30", [(-12, 4, 60, -0.9), (14, 4, 60, 0.95)]))],
          *[path(tongue(x, w, h, b), c, 0.42 + 0.01 * i, F, moves=[move("scale", 1.5, 1, 1.09, 0.95, 1.05, 1, phase=i * 0.23), move("turn", 3, -2.5, 2.5, -2.5, phase=i * 0.31)]) for i, (x, w, h, b, c) in enumerate(((-34, 36, 130, -8, "#E8502F"), (36, 36, 144, 8, "#E8502F"), (0, 58, 210, 4, "#F2742F"), (-18, 32, 126, -4, "#FF9F3F"), (22, 30, 118, 6, "#FF9F3F"), (0, 28, 96, 2, "#FFD45F"), (0, 16, 56, 0, "#FFF3C4")))],
          *falling(34, (-46, -70), [[(oval(0, 0, 2), "#FFC45F")], [(oval(0, 0, 1.5), "#FF8A3F")]], L, 6, 0, (8, 18), (3, 4), 0.5, 0.9), path(folk([(-138, 66, 12), (-88, 84, 13), (88, 84, 13), (138, 66, 12)]) + rect(-2000, 116, 4000, 1200), "#0E0A1C", 0.8, F)]
write(__file__, layers, ["#0C1236", "#1F2558", "#4A2F55"], [0, 0.45, 0.72], L, still=1, calm=("#10163E", 0.27, 0.11, 0.75))
