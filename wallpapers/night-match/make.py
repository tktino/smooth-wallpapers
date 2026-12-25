"""Writes live.json: a stadium at night, in the last minutes. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, V = 16, (0.5, 0.60)
q = random.Random(9)
crowd = lambda seed, y0, y1, w, m, s: "".join(oval(x, y, s * (0.8 + 0.5 * (y - y0) / (y1 - y0))) for r in [random.Random(seed)] for x, y in ((r.uniform(0, w), r.uniform(y0, y1)) for _ in range(m)))
P = lambda x, y: (x * (150 + y * 34), y * 30 + y * y * 5.2)          # the pitch, seen from a stand
field = lambda x0, y0, x1, y1: poly([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)])
line = lambda pts: poly([P(*v) for v in pts], False)
beam = lambda x, a, w: poly([(x, 0), (x + 900 * math.sin(a - w), 900 * math.cos(a - w)), (x + 900 * math.sin(a + w), 900 * math.cos(a + w))])
# the ball goes from foot to foot; each player waits for it
men = [(-0.62, 4.6, "#F2543F"), (0.05, 3.2, "#F2543F"), (0.58, 4.9, "#F2543F"), (0.18, 6.6, "#F2543F"), (-0.22, 4.2, "#4F8FF0"), (0.36, 3.6, "#4F8FF0"), (-0.4, 6.2, "#4F8FF0"), (0.0, 0.7, "#FFD24B")]
way = [0, 1, 2, 3, 0]
def player(i, x, y, c):
    X, Y = P(x, y); s = 0.7 + y * 0.12
    jog = [move("x", 8, 0, (i % 3 - 1) * 7 + 4, -5, 0, phase=i * 0.17), move("y", 0.5, 0, -1.4, 0, phase=i * 0.2)]
    z = lambda l: poly([(a * s, b * s) for a, b in l])
    return [path(oval(0, 0, 11 * s, 3.4 * s), "#1F5A3A", 0.4, V, (X, Y), alpha=0.6, moves=jog[:1]), path(z([(-6, -12), (6, -12), (5, 0), (1.4, 0), (0, -8), (-1.4, 0), (-5, 0)]), "#F4F4F8", 0.5, V, (X, Y), moves=jog), path(z([(-7, -27), (7, -27), (9, -15), (6.4, -14), (6, -11), (-6, -11), (-6.4, -14), (-9, -15)]), c, 0.5, V, (X, Y), moves=jog), path(oval(0, -32 * s, 5 * s), "#C98A66" if i % 2 else "#8A5A42", 0.5, V, (X, Y), moves=jog)]
kx, ky, kz = [], [], []
for j in range(4):
    (x0, y0), (x1, y1) = P(*men[way[j]][:2]), P(*men[way[j + 1]][:2])
    for s in range(8):
        f = s / 8
        g = min(1, f / 0.7)
        kx.append(((j + f) / 4, x0 + 9 + (x1 - x0) * g)); ky.append(((j + f) / 4, y0 + (y1 - y0) * g)); kz.append(((j + f) / 4, y0 + (y1 - y0) * g - 70 * 4 * g * (1 - g) * (0.35 if j % 2 else 1) - 4))
end = lambda k: k + [(1, k[0][1])]
layers = [{"kind": "scatter", "seed": 3, "count": 60, "cell": 1.4, "colors": ["#FFFFFF"], "every": [3, 8], "glow": [0.1, 0.8], "between": [0, 0.35]},
          path(curve([(-600, -96), (-300, -176), (0, -196), (300, -176), (600, -96)]) + "L600 40L-600 40Z", "#1C2850", 0.08, V), *[path(crowd(i, -168, -8, 420, 210, 2.2), c, 0.1, V, tile=420, alpha=0.85, moves=[move("y", 1, 0, -2.4, 0, phase=i * 0.3)]) for i, c in enumerate(("#F2543F", "#F2E8D8", "#5F7FC0"))],
          path(curve([(-600, -96), (-300, -176), (0, -196), (300, -176), (600, -96)]) + "L600 -500L-600 -500Z", "#0F1838", 0.12, V), path(curve([(-600, -96), (-300, -176), (0, -196), (300, -176), (600, -96)]), None, 0.13, V, stroke="#3F5590", width=5),
          *[path("".join(rect(x + c * 9 - 18, -286 + r * 9, 7, 7) for c in range(5) for r in range(3)), "#FFFFF0", 0.2, V) for x in (-128, 128)], path("".join(rect(x - 2, -258, 4, 100) for x in (-128, 128)), "#2A3868", 0.13, V), *[path(oval(0, 0, r), "#E8F2FF", 0.21, V, (x, -272), alpha=a, moves=[move("alpha", 4, 1, 0.88, 1)]) for x in (-128, 128) for r, a in ((34, 0.25), (66, 0.12))], *[path(beam(0, a, 0.14), "#DCE8FF", 0.22, V, (x, -272), alpha=0.09) for x, a in ((-128, 0.45), (-128, 0.1), (128, -0.45), (128, -0.1))],
          path("".join(oval(q.uniform(-200, 200), q.uniform(-150, -16), 3) for _ in range(9)), "#FFFFFF", 0.23, V, moves=[move("alpha", 4, (0, 0), (0.1, 0), (0.12, 1), (0.16, 0), (1, 0))]),
          path(rect(-2000, -10, 4000, 14), "#F2F4FA", 0.25, V), path("".join(rect(x, -8, w, 10) for x, w, k in ((6, 60, 0), (146, 70, 0), (300, 54, 0))), "#F2543F", 0.25, V, tile=400, moves=[move("x", 16, 0, -400, ease="line")]), path("".join(rect(x, -8, w, 10) for x, w in ((80, 52), (232, 58))), "#4F8FF0", 0.25, V, tile=400, moves=[move("x", 16, 0, -400, ease="line")]),
          path(ALL(3), "#3FA05F", 0.3, V), path("".join(field(-3, y, 3, y + 1) for y in range(0, 12, 2)), "#4FB46C", 0.3, V), path(line([(-1, 0.25), (1, 0.25), (1.0, 9), (-1.0, 9), (-1, 0.25)]) + line([(-0.4, 0.25), (-0.4, 1.7), (0.4, 1.7), (0.4, 0.25)]) + line([(-1, 5.2), (1, 5.2)]) + line([(0.3 * math.cos(a * 0.3142), 5.2 + 1.35 * math.sin(a * 0.3142)) for a in range(21)]), None, 0.31, V, stroke="#E8F8EC", width=2, alpha=0.85),
          path(poly([(-34, 8), (-34, -28), (34, -28), (34, 8)], False), None, 0.32, V, stroke="#FFFFFF", width=3), path("".join(poly([(x, -28), (x, 6)], False) for x in range(-28, 34, 7)) + "".join(poly([(-34, y), (34, y)], False) for y in range(-22, 6, 7)), None, 0.31, V, stroke="#FFFFFF", width=0.6, alpha=0.6),
          *[l for i, m in sorted(enumerate(men), key=lambda v: v[1][1]) for l in player(i, *m)],
          path(oval(0, 0, 6, 2.2), "#1F5A3A", 0.55, V, alpha=0.7, moves=[move("x", 16, *end(kx), ease="line"), move("y", 16, *end(ky), ease="line")]), path(oval(0, 0, 5.4), "#FFFFFF", 0.6, V, moves=[move("x", 16, *end(kx), ease="line"), move("y", 16, *end(kz), ease="line")]), path(poly([(0, -2.6), (2.4, -0.8), (1.5, 2), (-1.5, 2), (-2.4, -0.8)]), "#2A2F48", 0.61, V, moves=[move("x", 16, *end(kx), ease="line"), move("y", 16, *end(kz), ease="line"), move("turn", 2, 0, 360, ease="line")])]
write(__file__, layers, ["#0A1130", "#16224E", "#22326B"], [0, 0.35, 0.6], L, still=2)
