"""Writes live.json: Easter: lilies, painted eggs and a church in the first sun. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 24, (0.5, 0.70)
q = random.Random(4)
band = lambda x, y, s: "".join(oval(x + k * 6.5 * s, y - 3 * s, 2.4 * s) for k in (-1.4, -0.5, 0.5, 1.4)) + rect(x - 11 * s, y + 4 * s, 22 * s, 2.6 * s)
EGGS = [(-104, 78, 1.1, "#F28AB0"), (-62, 104, 1.3, "#7FC8E8"), (52, 98, 1.2, "#FFD05E"), (98, 74, 1.05, "#A98AE0"), (8, 118, 1.35, "#8FD08A")]
def lily(x, h, s, p):
    m = [move("turn", 6, -2, 2, -2, phase=p)]
    at = (x, 1.0)
    return [path(curve([(-2, 20), (3, -h * 0.5), (0, -h)]), None, 0.7, at, stroke="#4F9A5F", width=4 * s, moves=m), path(leaf(1, -h * 0.3, 60 * s, 8 * s, 0.7) + leaf(1, -h * 0.45, 56 * s, 8 * s, -0.8), "#5FB06F", 0.7, at, moves=m), path("".join(leaf(0, -h, 52 * s, 12 * s, a) for a in (-1.5, -0.75, 0, 0.75, 1.5)), "#FFFDF4", 0.72, at, moves=m), path("".join(leaf(0, -h, 34 * s, 5 * s, a) for a in (-1.1, -0.38, 0.38, 1.1)), "#F2E6D8", 0.72, at, moves=m), path("".join(oval(18 * s * math.sin(a), -h - 20 * s * math.cos(a), 3 * s) for a in (-0.6, 0, 0.6)), "#F2A83F", 0.73, at, moves=m)]
rays = "".join(poly([(0, 0), (700 * math.cos(a), 700 * math.sin(a)), (700 * math.cos(a + 0.13), 700 * math.sin(a + 0.13))]) for a in [math.pi + i * math.pi / 12 for i in range(12)])
layers = [path(rays, "#FFF3C4", 0.02, (0.5, 0.60), alpha=0.35, moves=[move("turn", 24, -4, 11, -4)]), *sun((0.5, 0.60), 62, "#FFF6D8", "#FFE9A8", 3.2), *clouds([(0.13, 420, 1), (0.30, 500, -1)], "#FFFFFF", L),
          path(hills(520, [50, 90, 60, 104, 74]), "#C4DFC0", 0.1, (0.2, 0.68), tile=520), *art((0.5, 0.655), (0, 0), 0.2, [(rect(-34, -40, 74, 60), "#FFF8EA"), (poly([(-42, -38), (3, -68), (48, -38)]), "#C97F6B"), (rect(-50, -86, 28, 106), "#FFF8EA"), (poly([(-55, -84), (-36, -128), (-17, -84)]), "#C97F6B"), (rect(-37.5, -150, 3, 24) + rect(-43, -144, 14, 3), "#8A5A4A"), (rect(-6, -22, 18, 42) + oval(3, -22, 9), "#8A5A4A"), (oval(-36, -66, 8.4, 10), "#6B4A4A")]), path(curve([(-6, 4), (-3.6, -1), (-2.6, -5), (0, -6.6), (2.6, -5), (3.6, -1), (6, 4)]) + "Z" + oval(0, 4.6, 1.8), "#F2C04B", 0.21, (0.5, 0.655), (-36, -66), moves=[move("turn", 1.5, -24, 24, -24)]),
          path(hills(480, [30, 48, 34, 56]), "#93C98A", 0.3, (0.4, 0.74), tile=480), path(ALL(20), "#93C98A", 0.3, H), path("".join(poly([(x, y + 8), (x + 2, y - 8), (x + 4, y + 8)]) for x, y in ((q.uniform(0, 416), q.uniform(40, 260)) for _ in range(70))), "#7AB576", 0.32, H, tile=420), path("".join(oval(x, y, 3) for x, y in ((q.uniform(0, 416), q.uniform(36, 260)) for _ in range(40))), "#FFFFFF", 0.33, H, tile=420),
          *art(H, (30, 62), 0.4, [(curve([(-9, 24), (-12, 4), (0, -8), (12, 4), (9, 24)], True) + leaf(-5, -4, 34, 5, -0.12) + leaf(5, -4, 34, 5, 0.2), "#E8DCCB"), (leaf(-5, -8, 24, 2.4, -0.12) + leaf(5, -8, 24, 2.4, 0.2), "#F2B8B8"), (oval(-4, 3, 1.8) + oval(5, 3, 1.8), "#4A3A3A"), (oval(0.5, 8, 2, 1.5), "#E88A98")], [move("y", 24, (0, 40), (0.3, 40), (0.36, 0), (0.62, 0), (0.68, 40), (1, 40))]),
          path(hills(300, [30, 40, 26]), "#7FBC78", 0.45, H, (0, 128), tile=300), path(ALL(110), "#7FBC78", 0.45, H), *[path(egg(x, y, s), c, 0.5, H) for x, y, s, c in EGGS], path("".join(band(x, y, s) for x, y, s, c in EGGS), "#FFFDF4", 0.51, H), *lily(0.10, 150, 1.2, 0), *lily(0.93, 178, 1.3, 0.4)]
write(__file__, layers, ["#8FC4E8", "#F7D9D0", "#FFE9B8"], [0, 0.36, 0.62], L, still=12)
