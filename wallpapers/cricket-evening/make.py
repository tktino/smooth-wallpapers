"""Writes live.json: Cricket: the stumps, a bat and a red ball under the floodlights. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.60)
q = random.Random(3)
def tower(x, h, s):
    return [(rect(x - 3 * s, -h, 6 * s, h) , "#3A4468"), (rect(x - 30 * s, -h - 40 * s, 60 * s, 42 * s), "#2C3558"), ("".join(oval(x + a * 13 * s, -h - 32 * s + b * 13 * s, 4.6 * s) for a in (-1.6, -0.55, 0.55, 1.6) for b in range(3)), "#FFF9DC")]
stump = lambda x: rect(x - 5.5, -150, 11, 174)
seam = "".join(ribbon([(x, -15.4 + abs(x) * 0.35, 1), (x + 1.2, 0, 1), (x, 15.4 - abs(x) * 0.35, 1)]) for x in (-4, 3))
layers = [*sun((0.5, 0.52), 44, "#FFE9A8", "#FFB45F", 4.6), *clouds([(0.14, 460, 1), (0.30, 520, -1)], "#F7B7A0", L, 0.5, 0.04, 1.3),
          *art(A, (0, 0), 0.08, [(d, c) for t in (tower(-140, 230, 1.0), tower(146, 210, 0.92)) for d, c in t]), *[path(oval(0, 0, 70), "#FFF6C8", 0.07, A, (x, y), alpha=0.16, moves=[move("alpha", 6, 0.8, 1, 0.8)]) for x, y in ((-140, -250), (146, -230))],
          path(curve([(-260, 12), (-180, -34), (-60, -48), (60, -48), (180, -34), (260, 12)]) + "Z", "#4A3F70", 0.1, A), path(curve([(-260, -22), (-150, -46), (0, -54), (150, -46), (260, -22), (260, -30), (150, -56), (0, -64), (-150, -56), (-260, -30)], True), "#6A5A90", 0.1, A), *[path("".join(oval(q.uniform(-190, 190), y, 1.7) for y in range(-34, 2, 4) for _ in range(9)), c, 0.11, A) for c in ("#F2B85F", "#E87F8A", "#8FD0E8")],
          path(ALL(0), "#4F9A4F", 0.2, A), path("".join(poly([(x * 30, 0), (x * 30 + 30, 0), (x * 130 + 130, 420), (x * 130, 420)]) for x in range(-8, 8, 2)), "#5BAA58", 0.2, A), path(rect(-2000, 0, 4000, 4), "#FFFFFF", 0.2, A, alpha=0.8), path(poly([(-34, 14), (34, 14), (150, 420), (-150, 420)]), "#DDBF8A", 0.22, A), path(poly([(-52, 58), (52, 58), (53, 61), (-53, 61)]) + poly([(-150, 236), (150, 236), (152, 242), (-152, 242)]), "#FFFFFF", 0.23, A), path("".join(rect(x - 2, 6, 4, 14) for x in (-6, 0, 6)), "#F2E0B8", 0.24, A),
          path(oval(-4, 224, 46, 7) + poly([(40, 214), (150, 220), (150, 228), (40, 224)]), "#B8965F", 0.3, A), *art(A, (0, 200), 0.5, [("".join(stump(x) + oval(x, -150, 5.5, 3) for x in (-26, 0, 26)), "#F2D49A"), ("".join(rect(x + 1.5, -150, 4, 174) for x in (-26, 0, 26)), "#D0A562"), ("".join(rect(x - 5.5, y, 11, 3) for x in (-26, 0, 26) for y in (-134, -126)), "#C8463F"), (rect(-30, -156, 28, 4.6) + rect(-21, -158, 12, 8) + rect(2, -156, 28, 4.6) + rect(9, -158, 12, 8), "#B8803F")]),
          *art(A, (96, 222), 0.55, [(poly(rounded(-19, -150, 38, 152, 9)), "#E8C98F"), (poly([(-19, -140), (-6, -148), (-6, -6), (-19, -8)]), "#F7E0B0"), (poly([(6, -148), (19, -140), (19, -8), (6, -4)]), "#CFA765"), (poly([(-9, -146), (0, -112), (9, -146)]) + rect(-5.5, -226, 11, 82), "#2F4F98"), ("".join(rect(-5.5, y, 11, 2) for y in range(-222, -150, 9)), "#4A6FC0"), (rect(-13, -72, 26, 20), "#D9463F"), (rect(-13, -65, 26, 5), "#FFFFFF")], [move("turn", 6, 9, 10, 9)]),
          *art(A, (0, 0), 0.7, [(oval(0, 0, 16), "#B8232F"), (oval(-4, -5, 7, 6), "#D94F55"), (seam, "#FFEFD6")], [move("x", 4, (0, 10), (0.5, 60), (1, 230), ease="line"), move("y", 4, (0, 8), (0.28, -46), (0.5, 60), (0.68, -20), (1, 80)), move("scale", 4, (0, 0.15), (0.5, 0.7), (1, 2.2), ease="line"), move("turn", 4, 0, 720, ease="line"), move("alpha", 4, (0, 0), (0.05, 1), (0.95, 1), (1, 0))])]
write(__file__, layers, ["#3F3F88", "#C86F88", "#FFC27A"], [0, 0.36, 0.58], L, still=1.6)
