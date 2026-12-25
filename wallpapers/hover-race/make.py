"""Writes live.json: a hover race on a road of light. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 12, (0.5, 0.46)
near = lambda p: 1 / (1 - p * 0.9972)
PLACES = [1 - (1 - i / 40) ** 2 for i in range(41)]                 # more of them close by, where it goes fast
def coming(every, phase, lift=1.0):
    return [move("scale", every, *[(p, near(p)) for p in PLACES], phase=phase, ease="line"), move("alpha", every, (0, 0), (0.1, 0.8), (0.3, 1), (1, 1), phase=phase)]
EDGE = 6.4                                                        # half the road right at the horizon, 1.6 below it
road = lambda a, b, y0=1.6: poly([(a * EDGE, y0), (b * EDGE, y0), (b * EDGE * 400, y0 * 400), (a * EDGE * 400, y0 * 400)])
def ship(ink, light, dark, s):
    z = lambda l: poly([(x * s, y * s) for x, y in l])
    return [(z([(-34, 8), (-22, -4), (22, -4), (34, 8), (26, 14), (-26, 14)]), ink), (z([(-14, -4), (-8, -16), (8, -16), (14, -4)]), "#1B2350"), (z([(-9, -6), (-5, -13), (2, -13), (0, -6)]), "#8FE8FF"), (z([(-40, 2), (-30, -14), (-26, -14), (-28, 10), (-38, 12)]) + z([(40, 2), (30, -14), (26, -14), (28, 10), (38, 12)]), dark), (z([(-20, 7), (-8, 7), (-8, 12), (-20, 12)]) + z([(20, 7), (8, 7), (8, 12), (20, 12)]), light)]
sway = [move("x", 6, -46, 40, -14, 52, -46), move("y", 1.5, 0, -4, 0), move("turn", 6, 4, -6, 5, -5, 4)]
me = (0.5, 0.80)
gate = lambda c, p: path(poly([(-9, 1.6), (-9, -7), (-6, -10), (6, -10), (9, -7), (9, 1.6)], False), None, 0.35, H, stroke=c, width=0.5, moves=coming(6, p))
layers = [
    {"kind": "scatter", "seed": 3, "count": 120, "cell": 1.5, "colors": ["#FFFFFF", "#9BE8FF", "#FFB3E6"], "every": [2, 6], "glow": [0.1, 0.9], "between": [0, 0.45]},
    path(oval(0, 0, 58), "#FF9AD0", 0.05, (0.28, 0.2)), path(oval(12, 10, 44), "#E86FB8", 0.05, (0.28, 0.2), alpha=0.5), path(curve([(-98, 26), (-40, 18), (40, -14), (96, -34), (60, -4), (-20, 26), (-98, 26)]), "#FFE3A0", 0.06, (0.28, 0.2), alpha=0.9),
    path("".join(rect(x, -h, w, h + 4) for x, w, h in ((0, 26, 60), (28, 14, 96), (44, 30, 44), (80, 18, 120), (100, 34, 66), (138, 12, 88), (152, 40, 38), (200, 22, 104), (226, 26, 56), (256, 14, 130), (272, 44, 50), (320, 20, 82), (344, 36, 42))), "#33207A", 0.1, H, tile=384),
    path("".join(rect(x + 4 + 7 * i, -h + 8 + 12 * j, 3, 5) for x, w, h in ((28, 14, 96), (80, 18, 120), (138, 12, 88), (200, 22, 104), (256, 14, 130), (320, 20, 82)) for i in range(int((w - 4) // 7)) for j in range(h // 12 - 1) if (i * 3 + j * 5 + x) % 4), "#FFD27A", 0.1, H, tile=384, moves=[move("alpha", 3, 0.6, 1, 0.6)]),
    path(ALL(), "#1D1252", 0.2, H), path(ALL(0) and rect(-2000, 0, 4000, 3), "#FF7FD0", 0.2, H),
    path(road(-1, 1), "#2E2478", 0.25, H),
    *[path(poly([(-EDGE, 1.6), (EDGE, 1.6), (EDGE * 1.16, 1.86), (-EDGE * 1.16, 1.86)]), "#3F33A0", 0.26, H, moves=coming(3, k / 8)) for k in range(8)],
    path(road(-1.06, -0.96) + road(0.96, 1.06), "#5FF0FF", 0.3, H), path(road(-0.345, -0.32) + road(0.32, 0.345), "#8F7FFF", 0.3, H, alpha=0.8),
    *[gate(c, k / 4) for k, c in enumerate(("#FF6FB5", "#FFD24B", "#5FF0B0", "#FF6FB5"))],
    *[path(rect(s * 11 - 0.6, -3.4, 1.2, 5), c, 0.33, H, moves=coming(3, k / 5)) for k in range(5) for s, c in ((-1, "#FFD24B"), (1, "#FF6FB5"))],
    *[path(d, c, 0.4, H, (0, 0), moves=[move("scale", 12, *[(i / 20, 0.16 + 0.5 * math.sin(math.pi * i / 20) ** 2) for i in range(21)], phase=p), move("y", 12, *[(i / 20, 14 + 96 * math.sin(math.pi * i / 20) ** 2) for i in range(21)], phase=p), move("x", 12, *[(i / 20, x * (0.1 + math.sin(math.pi * i / 20) ** 2)) for i in range(21)], phase=p)]) for x, p, ink, dark in ((-86, 0.2, "#5FD0B0", "#2F8F8A"), (92, 0.7, "#FFD24B", "#D9883A")) for d, c in ship(ink, "#FFFFFF", dark, 1)],
    path(oval(0, 26, 58, 9), "#0D0830", 0.6, me, alpha=0.5, moves=sway[:1]), *[path(poly([(s * 14 - 6, 14), (s * 14 + 6, 14), (s * 14, 44)]), c, 0.62, me, moves=sway + [move("alpha", 0.5, 1, 0.45, 1, phase=0.3 * s)]) for s in (-1, 1) for c in ("#5FF0FF",)],
    *[path(d, c, 0.65, me, moves=sway) for d, c in ship("#FF5F7A", "#FFF6C8", "#B8335E", 1.5)],
    *[path(poly([(0, 0), (x, 90), (x * 1.06, 90)]), "#FFFFFF", 0.9, (0.5, 0.46), alpha=0.35, moves=[move("scale", 1.5, 1.5, 9, phase=p, ease="line"), move("alpha", 1.5, (0, 0), (0.3, 1), (1, 0), phase=p)]) for x, p in ((-210, 0.1), (230, 0.6), (-320, 0.8), (340, 0.35))]]
write(__file__, layers, ["#120A3E", "#4A1F8A", "#C23F9A"], [0, 0.25, 0.46], L, fps=30, still=2)
