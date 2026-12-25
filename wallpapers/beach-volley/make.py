"""Writes live.json: Beach volleyball: the ball floats over the net. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.60)
q = random.Random(9)
T = 4
fx = [(0, -120), (0.5, 120), (1, -120)]
m_ = [move("x", T, *fx, ease="line"), move("y", T, (0, 10), (0.25, -190), (0.5, 10), (0.75, -190), (1, 10)), move("turn", T, 0, 360, ease="line")]
arc = lambda a0, a1, r: [(r * math.cos(a0 + (a1 - a0) * i / 8), r * math.sin(a0 + (a1 - a0) * i / 8)) for i in range(9)]
panel = lambda k: poly([(0, 0)] + [(30 * math.cos(2.0944 * k + 1.0472 * i / 8), 30 * math.sin(2.0944 * k + 1.0472 * i / 8)) for i in range(9)])
curl = "".join(curve([(0, 0), (15 * math.cos(a + 0.35), 15 * math.sin(a + 0.35)), (30 * math.cos(a), 30 * math.sin(a))]) for a in [i * math.pi / 3 for i in range(6)])
mesh = "".join(rect(x, -146, 1.4, 62) for x in range(-134, 136, 9)) + "".join(rect(-136, y, 272, 1.4) for y in range(-140, -84, 9))
layers = [*sun((0.74, 0.18), 36, "#FFF9D0", "#FFE98A", 3.8), *clouds([(0.10, 460, 1), (0.26, 540, -1)], "#FFFFFF", L, 0.85), path(curve([(-60, 0), (-40, -26), (0, -42), (50, -34), (100, -10), (120, 0)]) + "Z", "#6FB0A0", 0.06, (0.22, 0.50)), path(ALL(0), "#2FA8C8", 0.1, (0.5, 0.50)), *[path("".join(rect(q.uniform(0, 330), y, q.uniform(20, 54), 2.4) for y in range(10 + 9 * k, 76, 18)), "#A8EAF0", 0.11, (0, 0.50), tile=400, moves=[move("x", 12, 0, w * 400, ease="line")]) for k, w in ((0, 1), (1, -1))], path(hills(360, [4, 16, 6, 18]), "#FFFFFF", 0.14, (0, 0.61), tile=360, moves=[move("y", 6, 0, 10, 0)]), path(hills(360, [0, 12, 2, 14]), "#F7DFA8", 0.15, (0, 0.62), tile=360), path("".join(oval(q.uniform(0, 416), q.uniform(20, 330), q.uniform(1, 2.2)) for _ in range(120)), "#E3C488", 0.16, (0, 0.62), tile=420), path(poly([(-128, 76), (128, 76), (176, 250), (-176, 250)]), None, 0.17, A, stroke="#3F7FE0", width=5),
          path(oval(-146, 158, 26, 6) + oval(146, 158, 26, 6) + rect(-140, 155, 280, 3), "#DDBB7C", 0.2, A), path(rect(-151, -160, 10, 318) + rect(141, -160, 10, 318), "#C98F55", 0.3, A), path(rect(-151, -160, 4, 318) + rect(141, -160, 4, 318), "#E8B47A", 0.31, A), path(poly(rounded(-154, 60, 16, 90, 6)) + poly(rounded(138, 60, 16, 90, 6)), "#3F7FE0", 0.32, A), path(oval(0, 0, 24, 6), "#D0AC6C", 0.25, A, (0, 164), moves=[m_[0], move("scale", T, (0, 1.1), (0.25, 0.6), (0.5, 1.1), (0.75, 0.6), (1, 1.1))]), path(mesh, "#F2F7FA", 0.4, A), path(rect(-141, -152, 282, 9) + rect(-141, -88, 282, 7) + rect(-141, -152, 7, 71) + rect(134, -152, 7, 71), "#FFD03F", 0.41, A), path(rect(-119, -196, 4, 112) + rect(115, -196, 4, 112), "#E8404A", 0.42, A), path("".join(rect(s * 117 - 2, y, 4, 9) for s in (-1, 1) for y in (-187, -169)), "#FFFFFF", 0.43, A),
          *art(A, (0, 0), 0.6, [(oval(0, 0, 30), "#FFFFFF"), (panel(0), "#FFD03F"), (panel(1), "#3F9FE0"), (panel(2), "#FF8A5F")], m_), path(curl, None, 0.61, A, stroke="#4A6078", width=1.6, moves=m_), path(poly(around(0, 0, 30, 30, 8)), None, 0.61, A, stroke="#4A6078", width=1.6, moves=m_[:2]),
          *art((0.20, 0.925), (0, 0), 0.7, [(oval(8, 26, 60, 9), "#DDBB7C"), (poly(rounded(-44, -6, 96, 30, 4)), "#FF7A6A"), ("".join(rect(x, -6, 9, 30) for x in range(-36, 50, 20)), "#FFFFFF")])]
write(__file__, layers, ["#4FB4EC", "#B8E6F5", "#FFF6D6"], [0, 0.34, 0.5], L, still=0.55)
