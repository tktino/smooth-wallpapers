"""Writes live.json: a black cat on a roof under a large moon. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, M, A = 20, (0.5, 0.40), (0.5, 0.70)
NIGHT, COAT = "#141433", "#1B1A33"
tail = lambda k: curve([(0, 0), (22, 6), (40, -6), (44 + 10 * k, -34), (34 + 26 * k, -58), (40 + 30 * k, -62), (54 + 12 * k, -34), (50, 2), (26, 18), (0, 12)], True)
wag = [flick(5, 4)[i] for i in range(5)]
roof = lambda w, h: "".join(curve([(x, y), (x + 9, y + 11), (x + 18, y)]) + "Z" for y in range(0, h, 14) for x in range(-(y // 14 % 2) * 9, w, 18))
moth = lambda s: poly([(0, 0), (-9, -9 * s), (-12, 2 * s), (0, 3)]) + poly([(0, 0), (9, -9 * s), (12, 2 * s), (0, 3)])
trip = along(10, lambda t: (70 * math.sin(6.28318 * t) + 16 * math.sin(18.85 * t), 34 * math.sin(12.566 * t) - 12), 48, turn=False)
layers = [
    {"kind": "scatter", "seed": 9, "count": 150, "cell": 1.5, "colors": ["#FFFFFF", "#C9D0FF", "#FFE9B8"], "every": [2, 8], "glow": [0.1, 1], "between": [0, 0.7]},
    *glow("#F7E9B8", 250, 0.05, 6, 0.02, M, near=0.5), path(oval(0, 0, 122), "#FBEFC6", 0.03, M), path(oval(-44, -40, 22) + oval(36, -62, 14) + oval(54, 10, 26) + oval(-20, 50, 17) + oval(-74, 22, 10) + oval(6, -14, 8), "#EBD9A0", 0.03, M),
    path(poly([(0, 0), (-64, 22)], False), None, 0.04, (0.9, 0.05), stroke="#FFFFFF", width=2, moves=[move("x", 20, (0, 60), (0.3, 60), (0.345, -300), (1, -300)), move("y", 20, (0, -20), (0.3, -20), (0.345, 104), (1, 104)), move("alpha", 20, (0, 0), (0.3, 0), (0.31, 1), (0.34, 0), (1, 0))]),
    *[path(rect(0, 0, w, 8) + rect(20, -8, w * 0.5, 8) + rect(-14, 8, w * 0.7, 6), "#3A3A70", 0.05, (0, y), alpha=0.55, tile=t, moves=[move("x", 20, 0, t, ease="line")]) for y, w, t in ((0.30, 120, 380), (0.47, 90, 300))],
    path("".join(rect(x, -h, w, h + 400) + poly([(x - 6, -h), (x + w / 2, -h - w * 0.5), (x + w + 6, -h)]) for x, w, h in ((10, 70, 60), (100, 54, 96), (170, 84, 40), (270, 60, 84), (346, 66, 52))), "#26264F", 0.15, A, tile=430), path("".join(rect(x, y, 10, 14) for x, y in ((30, -40), (54, -40), (118, -74), (118, -44), (200, -18), (228, -18), (290, -60), (370, -30))), "#FFD27A", 0.15, A, tile=430, moves=[move("alpha", 10, 1, 0.7, 1)]),
    path(poly([(-2000, 0), (2000, 0), (2000, 900), (-2000, 900)]), NIGHT, 0.4, A), path(roof(432, 420), "#2A2A58", 0.4, A, (0, 6), tile=432), path(rect(-2000, -7, 4000, 14), "#3F3F78", 0.42, A), path("".join(oval(x, 0, 15, 9) for x in range(15, 360, 36)), "#33336A", 0.42, A, tile=360),
    path(rect(92, -84, 50, 90), "#33305E", 0.38, A), path(rect(86, -94, 62, 14), "#4A467E", 0.38, A), *[path(oval(0, 0, 11) + oval(9, -6, 9), "#8F8FC0", 0.37, A, (116, -100), moves=[move("y", 5, 0, -120, phase=i / 4, ease="line"), move("x", 5, 0, 10, 40, phase=i / 4), move("scale", 5, 0.4, 1.8, phase=i / 4), move("alpha", 5, (0, 0), (0.15, 0.4), (1, 0), phase=i / 4)]) for i in range(4)],
    *[path(tail(math.sin(2 * math.pi * k / 5)), COAT, 0.5, A, (22, -20), moves=[wag[k]]) for k in range(5)],
    path(curve([(-32, -4), (-34, -40), (-20, -78), (6, -82), (26, -48), (34, -4)], True), COAT, 0.5, A, moves=[move("scale", 4, 1, 1.02, 1)]), path(rect(-24, -14, 12, 14) + rect(0, -14, 12, 14), COAT, 0.5, A),
    path(curve([(-38, -98), (-30, -118), (-8, -124), (14, -118), (22, -98), (12, -78), (-8, -72), (-28, -78)], True) + poly([(-36, -104), (-34, -138), (-12, -120)]) + poly([(20, -104), (18, -138), (-4, -120)]), COAT, 0.55, A, moves=[move("x", 10, -1, 3, -1)]), path(poly([(-31, -112), (-31, -128), (-20, -118)]) + poly([(15, -112), (15, -128), (4, -118)]), "#7A4A6A", 0.55, A, moves=[move("x", 10, -1, 3, -1)]),
    *[path(d, c, 0.56, A, moves=[move("x", 10, -1, 3, -1), move("alpha", 5, *k, ease="step")]) for d, c, k in ((oval(-20, -98, 6, 7.5) + oval(5, -98, 6, 7.5), "#FFE07A", [(0, 1), (0.8, 0), (0.83, 1), (0.88, 0), (0.91, 1), (1, 1)]), (oval(-19, -98, 2, 6) + oval(6, -98, 2, 6), NIGHT, [(0, 1), (0.8, 0), (0.83, 1), (0.88, 0), (0.91, 1), (1, 1)]))],
    path(poly([(-11, -88), (-4, -88), (-7.5, -84)]), "#F2A6B8", 0.56, A, moves=[move("x", 10, -1, 3, -1)]), path(poly([(-26, -86), (-48, -90)], False) + poly([(-26, -83), (-48, -81)], False) + poly([(11, -86), (33, -90)], False) + poly([(11, -83), (33, -81)], False), None, 0.56, A, stroke="#8F8FC0", width=1, moves=[move("x", 10, -1, 3, -1)]), path(oval(-8, -70, 19, 4.5), "#E8483F", 0.56, A), path(oval(-8, -64, 5), "#FFD24B", 0.57, A),
    *[path(moth(s), "#FFF6D8", 0.8, A, (-20, -190), moves=trip + [m]) for s, m in zip((1, 0.2), flick(2, 0.4, 0.13))]]
write(__file__, layers, ["#0F1036", "#262A68", "#4F4A98"], [0, 0.4, 0.75], L, still=3)
