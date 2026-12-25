"""Writes live.json: a round glass lamp on a wooden foot, with slow warm drops. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.56)
glass = [(-78, -212), (78, -212), (78, 96), (-78, 96)]
def drop(r, x, p, c, every=24, wob=1.0):
    up = [(0, 118), (0.12, 96), (0.45, -170), (0.58, -178), (0.9, 100), (1, 118)]
    side = lambda y: (78 - r - 7)
    m = [move("y", every, *up, phase=p), move("x", every, *[(t, max(-side(y), min(side(y), x * k))) for (t, y), k in zip(up, (0.3, 0.8, -0.7, -0.4, 0.9, 0.3))], phase=p), move("scale", every / 4, 1, 1.07, 0.95, 1, phase=p)]
    return path(curve([(0, -r * 1.12), (r * 0.8, -r * 0.6), (r, r * 0.12), (r * 0.62, r * 0.86), (0, r), (-r * 0.62, r * 0.86), (-r, r * 0.12), (-r * 0.8, -r * 0.6)], True), c, 0.4, A, moves=m)
outside = "M-3000 -3000L3000 -3000L3000 3000L-3000 3000L-3000 -3000" + "L" + " ".join(f"{n(x)} {n(y)}" + ("L" if i < 4 else "") for i, (x, y) in enumerate([glass[0], glass[3], glass[2], glass[1], glass[0]])).replace("L ", "L") + "Z"
WALL = "#4A2350"
layers = [path(poly(glass), "#7A2A6B", 0.3, A), path(poly(glass), "#B8386B", 0.31, A, alpha=0.5, moves=[move("alpha", 8, 0.7, 1, 0.7)]),
          path(curve([(-90, 100), (-60, 70), (-20, 82), (20, 66), (60, 80), (90, 100)]) + "Z", "#FF7A4B", 0.39, A, moves=[move("y", 12, 0, -10, 0)]), *[drop(*v) for v in ((30, 20, 0, "#FF7A4B"), (22, -26, 0.22, "#FF8F55"), (26, 14, 0.47, "#FF7A4B"), (15, -30, 0.6, "#FFA564"), (19, 24, 0.78, "#FF8F55"), (11, 6, 0.35, "#FFA564"))], drop(24, -16, 0.1, "#FF7A4B", 48), path(curve([(-90, -216), (-45, -194), (0, -202), (45, -192), (90, -216)]) + "Z", "#FF8F55", 0.41, A, moves=[move("y", 12, 0, 6, 0, phase=0.3)]),
          path(outside, WALL, 0.5, A), path("".join("".join(poly(around(x, y, r, r, 12)) for r in rs) for y in range(60, 1080, 120) for x, rs in ((60, ()), )), WALL, 0.5, (0, 0)),
          *[path("".join(oval(x + 60 * (y // 120 % 2), y, r) for y in range(0, 1080, 120) for x in (0, 120, 240)), c, 0.51 + 0.001 * i, (0, 0), tile=360, alpha=0.55) for i, (r, c) in enumerate(((52, "#8A3A5F"), (36, "#B8553F"), (19, "#E09A4B")))],
          *[path(oval(0, 0, r), "#FF9A5F", 0.52, A, (0, -50), alpha=0.07, moves=[move("alpha", 8, 0.7, 1, 0.7)]) for r in (170, 230, 290)]]
# the wall must stay out of the lamp: the pattern is painted first and the lamp stands on top of it
wall = [l for l in layers if l["depth"] >= 0.51]
inside = [l for l in layers if l["depth"] < 0.5]
rim = [path(rect(-86, -216, 9, 316) + rect(77, -216, 9, 316), "#8A3A5F", 0.6, A)]
for l in wall:
    l["depth"] = round(l["depth"] - 0.45, 3)
# a flat wooden lid and a round wooden foot on three short legs
wood = [path(poly(rounded(-94, -236, 188, 28, 12)), "#C98A52", 0.7, A), path(poly(rounded(-94, -236, 188, 9, 4)), "#E8B27A", 0.71, A), path(poly(rounded(-16, -252, 32, 18, 8)), "#A86A3A", 0.69, A),
        path(poly([(-74, 150), (-54, 150), (-70, 270), (-84, 270)]) + poly([(74, 150), (54, 150), (70, 270), (84, 270)]) + rect(-9, 150, 18, 120), "#8A5230", 0.69, A),
        path(poly(rounded(-104, 92, 208, 66, 26)), "#C98A52", 0.7, A), path(poly(rounded(-104, 92, 208, 14, 7)), "#E8B27A", 0.71, A), path(rect(-96, 124, 192, 3) + rect(-88, 138, 176, 3), "#A86A3A", 0.71, A), path(oval(0, 128, 7), "#FFE0A0", 0.72, A),
        path(poly(rounded(-62, -196, 9, 262, 4)), "#FFFFFF", 0.72, A, alpha=0.3), path(rect(-3000, 268, 6000, 1200), "#2F1838", 0.65, A), path(rect(-3000, 268, 6000, 7), "#7A4A5F", 0.65, A)]
write(__file__, wall + inside + rim + wood, [WALL, "#3A1B45"], [0, 1], L, still=9)
