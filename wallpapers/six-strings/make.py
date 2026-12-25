"""Writes live.json: A guitar hums while the notes float off. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.70)
q = random.Random(4)
body = curve(sides([(0, -96), (34, -97), (62, -78), (66, -48), (52, -20), (56, 6), (82, 40), (88, 82), (62, 120), (24, 131)]), True)
inner = curve(sides([(0, -90), (32, -91), (57, -74), (60, -48), (46, -20), (50, 8), (75, 42), (81, 81), (57, 114), (22, 125)]), True)
hum = [move("turn", 6, 9, 11, 9)]
note = lambda s: curve([(0, 0), (-12 * s, 2 * s), (-16 * s, 10 * s), (-8 * s, 15 * s), (3 * s, 10 * s), (4 * s, 2 * s), (4 * s, -30 * s), (18 * s, -20 * s), (18 * s, -30 * s), (4 * s, -44 * s), (0, -44 * s)], False) + "Z"
eighth = lambda s: oval(-8 * s, 8 * s, 8.5 * s, 6.4 * s) + rect(-2.4 * s, -34 * s, 3.4 * s, 42 * s) + poly([(-2.4 * s, -34 * s), (14 * s, -22 * s), (17 * s, -8 * s), (10 * s, -15 * s), (-2.4 * s, -22 * s)])
pair = lambda s: oval(-14 * s, 9 * s, 8 * s, 6 * s) + oval(14 * s, 3 * s, 8 * s, 6 * s) + poly([(-9.6 * s, 9 * s), (-9.6 * s, -32 * s), (22 * s, -38 * s), (22 * s, 3 * s), (18.8 * s, 3 * s), (18.8 * s, -26 * s), (-6.4 * s, -21 * s), (-6.4 * s, 9 * s)])
layers = [path(oval(0, -46, 172), "#FFB85F", 0.05, A), path(oval(0, -46, 146), "#FFCB7A", 0.05, A), *[path(poly(around(0, -46, r, r, 5)), None, 0.04, A, stroke="#FF9A5A", width=2.4, moves=[move("scale", 6, 1, 1.22, phase=p, ease="line"), move("alpha", 6, (0, 0), (0.1, 0.9), (1, 0), phase=p, ease="line")]) for r, p in ((176, 0), (176, 0.5))], path(ALL(150), "#5A2A4F", 0.1, A), path(rect(-2000, 150, 4000, 5), "#8A4A68", 0.11, A), path(oval(0, 156, 120, 12), "#3F1C3A", 0.12, A),
          *art(A, (0, 0), 0.5, [(body, "#7A3A22"), (inner, "#D9843F"), (curve(sides([(0, -84), (28, -84), (50, -70), (53, -48), (40, -20), (44, 10), (68, 44), (73, 80), (50, 106), (20, 117)]), True), "#E89A52"), (oval(0, -28, 28), "#7A3A22"), (oval(0, -28, 25), "#F2D3A0"), (oval(0, -28, 21), "#3A1C1A"), (poly([(-11, -34), (11, -34), (9, -276), (-9, -276)]), "#4A2A24"), ("".join(rect(-10.6 + (i * 0.1), y, 21.2 - i * 0.2, 2) for i, y in enumerate((-52, -66, -81, -97, -114, -132, -151, -171, -192, -214, -237, -261))), "#D9C9B0"), (oval(0, -89, 2.6) + oval(0, -122, 2.6) + oval(0, -161, 2.6) + oval(0, -203, 2.6), "#F7EFE0"), (curve([(-9, -274), (-17, -288), (-15, -332), (-6, -340), (0, -336), (6, -340), (15, -332), (17, -288), (9, -274)], True), "#7A3A22"), ("".join(oval(s * 21, y, 5.4, 4) + rect(min(s * 12, s * 20), y - 1.4, 8, 2.8) for s in (-1, 1) for y in (-326, -311, -296)), "#E3DDE0"), (poly(rounded(-31, 62, 62, 12, 5)), "#4A2A24"), (rect(-22, 64, 44, 2.6), "#F7EFE0"), (curve([(20, -14), (44, -8), (46, 14), (34, 40), (24, 22)], True), "#4A2A24")], hum),
          *[path(poly([(x0, 65), (x1, -275), (x1 + w, -275), (x0 + w, 65)]), "#FFF3DC", 0.6, A, moves=[*hum, move("x", 0.5, 0, 0.7, 0, -0.7, 0, phase=i / 6)]) for i, (x0, x1, w) in enumerate((-9 + 3.6 * k, -6.4 + 2.56 * k, 1.1 - 0.1 * k) for k in range(6))],
          *[path(f(s), c, 0.8, A, (x, y), moves=[move("y", 12, 40, -110, phase=p, ease="line"), move("x", 4, -7, 7, -7, phase=p), move("turn", 4, -10, 10, -10, phase=p), move("alpha", 12, (0, 0), (0.15, 1), (0.8, 1), (1, 0), phase=p)]) for f, s, c, x, y, p in ((eighth, 1.0, "#C83F5F", -120, -20, 0), (pair, 0.95, "#7A3F8F", 124, -10, 0.25), (eighth, 0.8, "#7A3F8F", -104, 30, 0.55), (pair, 0.8, "#C83F5F", 128, 40, 0.75))]]
write(__file__, layers, ["#F2785A", "#F78F5A"], [0, 0.7], L, still=2)
