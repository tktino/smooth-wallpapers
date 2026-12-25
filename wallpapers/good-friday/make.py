"""Writes live.json: Good Friday: three crosses on a hill as the light goes. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.66)
cross = lambda x, y, s: rect(x - 4 * s, y - 100 * s, 8 * s, 116 * s) + rect(x - 30 * s, y - 74 * s, 60 * s, 8 * s)
beam = lambda a, w: poly([(0, 0), (900 * math.sin(a - w), 900 * math.cos(a - w)), (900 * math.sin(a + w), 900 * math.cos(a + w))])
layers = [*glow("#F2A07F", 260, 0.09, 7, 0.02, (0.5, 0.52), moves=[move("alpha", 24, 1, 0.55, 1)], near=0.2), *[path(beam(a, 0.07), "#FFE3C4", 0.04, (0.5, 0.16), alpha=0.11, moves=[move("alpha", 24, 0.4, 1, 0.4, phase=i * 0.27), move("turn", 48, -3, 3, -3, phase=i * 0.2)]) for i, a in enumerate((-0.42, -0.14, 0.12, 0.4))],
          *clouds([(0.10, 460, 1), (0.17, 520, -1)], "#4A3A56", L, 0.85, 0.06, 1.7), *clouds([(0.25, 480, 1), (0.36, 560, -1)], "#6B4A60", L, 0.6, 0.05, 1.3), path(hills(560, [30, 60, 44, 76]), "#5E3F56", 0.1, (0.2, 0.72), tile=560),
          path(curve([(-420, 110), (-200, 64), (-90, 10), (0, 0), (90, 10), (200, 64), (420, 110)]) + "L420 900L-420 900Z", "#2A1D30", 0.3, A), path(cross(0, 0, 1.35) + cross(-82, 20, 0.95) + cross(84, 20, 0.95), "#2A1D30", 0.35, A), path(curve([(-38, -96), (-20, -84), (0, -90), (22, -82), (40, -96), (34, -60), (26, -84), (0, -78), (-22, -80), (-32, -56)], True), "#6A3F9A", 0.36, A, moves=[move("turn", 12, -1.5, 1.5, -1.5)]),
          path(ALL(100), "#2A1D30", 0.3, A), path("".join(poly([(x, 4), (x + 3, -h), (x + 6, 4)]) for x, h in [(random.Random(i).uniform(0, 414), random.Random(i + 50).uniform(8, 26)) for i in range(60)]), "#1D1424", 0.5, (0, 0.98), tile=420, moves=[move("x", 6, -1, 2, -1)]), path(ALL(0), "#1D1424", 0.5, (0.5, 0.98)),
          path(curve([(0, 20), (4, -20), (0, -52)]), None, 0.6, (0.22, 0.98), stroke="#3F5A3A", width=3, moves=[move("turn", 8, -2, 2, -2)]), path(bloom(0, -56, 13, 6), "#C85A6B", 0.61, (0.22, 0.98), moves=[move("turn", 8, -2, 2, -2), move("alpha", 48, (0, 0.5), (0.5, 1), (1, 0.5))])]
write(__file__, layers, ["#3A2F4A", "#8A5566", "#E8A07F"], [0, 0.4, 0.66], L, still=12)
