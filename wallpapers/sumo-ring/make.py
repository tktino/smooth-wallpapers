"""Writes live.json: Sumo: the clay ring, the hanging roof and its four tassels. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.70)
q = random.Random(2)
P = lambda x, y: (x * (1 + 0.0016 * y), y * 0.42)
RING = [P(132 * math.cos(a), 132 * math.sin(a)) for a in [i * math.pi / 30 for i in range(60)]]
bales = "".join(poly([P(r * math.cos(a + d), r * math.sin(a + d)) for r, d in ((139, 0.0), (139, 0.145), (126, 0.145), (126, 0.0))]) for a in [i * 2 * math.pi / 40 for i in range(40)] for _ in (0,))
def tassel(x, y, s, c, light, p):
    m = [move("turn", 6, -2.5, 2.5, -2.5, phase=p)]
    return art((0.5, 0.385), (x, y), 0.5, [(rect(-1.6 * s, -12 * s, 3.2 * s, 26 * s), "#E0B04A"), (oval(0, 18 * s, 13 * s, 11 * s), c), (curve([(-11 * s, 22 * s), (-15 * s, 60 * s), (-19 * s, 112 * s), (19 * s, 112 * s), (15 * s, 60 * s), (11 * s, 22 * s)]) + "Z", c), ("".join(ribbon([(k * 3.4 * s, 28 * s, 0.7 * s), (k * 5.4 * s, 110 * s, 0.9 * s)]) for k in (-2, -1, 0, 1, 2)), light), (rect(-13 * s, 25 * s, 26 * s, 5 * s), "#E0B04A")], m)
roof = [(-196, 0), (-168, -34), (-120, -74), (-70, -104), (70, -104), (120, -74), (168, -34), (196, 0)]
layers = [*glow("#FFE7B0", 270, 0.09, 7, 0.03, (0.5, 0.56), near=0.25), *[path("".join(oval(q.uniform(-205, 205), -86 + 17 * r + q.uniform(-3, 3), 6.4, 7.4) for r in range(6) for _ in range(9)), c, 0.05, A, (0, -40), alpha=0.8) for c in ("#5A3448", "#6B4052", "#4A2A40")], path(poly([(-150, -190), (150, -190), (260, 260), (-260, 260)]), "#FFF0C4", 0.06, A, alpha=0.10),
          path(poly([(-154, -66), (154, -66), (196, 84), (-196, 84)]), "#E3BC82", 0.2, A), path(poly([(-196, 84), (196, 84), (214, 146), (-214, 146)]), "#C4965A", 0.2, A), path(poly([(-196, 84), (196, 84), (197, 89), (-197, 89)]), "#F2D5A0", 0.2, A), path("".join(poly([(x, y), (x + 34, y), (x + 34, y + 2), (x, y + 2)]) for x, y in ((q.uniform(-196, 160), q.uniform(94, 140)) for _ in range(26))), "#B0844C", 0.21, A), path(poly([(-26, 146), (26, 146), (30, 118), (-30, 118)]) + poly([(-30, 146), (30, 146), (30, 134), (-30, 134)]), "#D9AE72", 0.22, A), path(rect(-30, 118, 60, 3) + rect(-32, 133, 64, 3), "#8A6236", 0.23, A),
          path(poly([(x * 1.03, y * 1.03 + 5) for x, y in RING]), "#C49A60", 0.24, A), path(poly(RING), "#EBC991", 0.25, A), path(bales, "#CDA94F", 0.26, A), path("".join(poly([P(r * math.cos(a), r * math.sin(a)) for r in (139, 126)], False) for a in [i * 2 * math.pi / 40 for i in range(40)]), None, 0.27, A, stroke="#8F6F2A", width=1.6), path(poly([P(-22, -17), P(-16, -17), P(-16, 17), P(-22, 17)]) + poly([P(16, -17), P(22, -17), P(22, 17), P(16, 17)]), "#FFFFFF", 0.28, A),
          *[path("".join(oval(q.uniform(-60, 60), q.uniform(-40, 10), 1.6) for _ in range(26)), "#FFFFFF", 0.6, A, moves=[move("y", 6, (0, -40), (0.3, 40), (1, 40), phase=p, ease="line"), move("x", 6, (0, w * -70), (0.3, w * 30), (1, w * 30), phase=p), move("alpha", 6, (0, 0), (0.04, 1), (0.24, 0.9), (0.32, 0), (1, 0), phase=p)]) for p, w in ((0, 1), (0.5, -1))],
          *art((0.5, 0.0), (0, 0), 0.1, [(rect(-121, 0, 2, 210) + rect(119, 0, 2, 210), "#8A7060")]), *tassel(-112, -4, 0.62, "#C8323F", "#E86B70", 0.2), *tassel(112, -4, 0.62, "#F7F3EA", "#D0C8BC", 0.6), *art((0.5, 0.385), (0, 0), 0.45, [(poly([(x, y) for x, y in roof]), "#8A6A48"), ("".join(poly([(x * 0.36, -104), (x * 0.36 + 2, -104), (x + 3, -3), (x, -3)]) for x in range(-180, 181, 20)), "#74573A"), (rect(-82, -112, 164, 12) + "".join(poly([(k * 70 - 5, -112), (k * 70 + 5, -112), (k * 88 + 4, -138), (k * 88 - 4, -138)]) for k in (-1, 1)), "#5F452C"), (rect(-196, -4, 392, 9), "#E0B04A"), (rect(-188, 5, 376, 20), "#6B3A8A"), ("".join(poly([(x, 25), (x + 47, 25), (x + 23.5, 36)]) for x in range(-188, 180, 47)), "#6B3A8A"), ("".join(oval(x, 15, 6) for x in range(-164, 170, 47)), "#F7E9C4")]),
          *tassel(-150, 6, 0.95, "#2F8F5F", "#6FC498", 0), *tassel(150, 6, 0.95, "#1F1F2A", "#55556A", 0.4)]
write(__file__, layers, ["#2A1626", "#4A2838", "#3A1F2C"], [0, 0.5, 1], L, still=0.6)
