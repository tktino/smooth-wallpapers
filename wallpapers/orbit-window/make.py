"""Writes live.json: the window of a space station, with the world below. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.47)
R = 420
q = random.Random(20)
def spin(x, y, a):
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
def patch(seed, r0, r1, wide, m=9):
    """Land or cloud on a ball seen from above its edge: near the rim it gets flat."""
    s = random.Random(seed)
    pts = []
    for i in range(m):
        t = 2 * math.pi * i / m
        k = s.uniform(0.7, 1.15)
        r = (r0 + r1) / 2 + (r1 - r0) / 2 * math.sin(t) * k
        pts.append((r * math.sin(wide * math.cos(t) * k), -r * math.cos(wide * math.cos(t) * k)))
    return pts
six = lambda pts: "".join(curve([spin(x, y, k * math.pi / 3) for x, y in pts], True) for k in range(6))      # six times around, so a sixth of a turn is a loop
C = (0, 470)
turn = lambda every=48, k=1: [move("turn", every, 0, -60 * k, ease="line")]
land = [("#6FB87A", patch(3, 300, 412, 0.16)), ("#8FC87F", patch(5, 330, 400, 0.10)), ("#D9C48A", patch(8, 280, 350, 0.09))]
layers = [{"kind": "scatter", "seed": 4, "count": 200, "cell": 1.4, "colors": ["#FFFFFF", "#C9D8FF", "#FFE3B8"], "every": [3, 8], "glow": [0.15, 1], "between": [0, 0.7]}, path(oval(0, 0, 26), "#E8E4DC", 0.04, A, (86, -178)), path(oval(-8, -6, 6) + oval(8, 6, 4) + oval(6, -10, 3), "#C9C4BC", 0.04, A, (86, -178)),
          *[path(oval(0, 0, R + d), "#6FC0FF", 0.05, A, C, alpha=a) for d, a in ((34, 0.10), (22, 0.16), (10, 0.3))], path(oval(0, 0, R), "#2F7FC8", 0.06, A, C), path(oval(0, 0, R - 30), "#2A70B8", 0.06, A, C, alpha=0.7),
          *[path(six([spin(x, y, sh) for x, y in p]), c, 0.07, A, C, moves=turn()) for (c, p), sh in zip(land, (0, 0.42, 0.72))], *[path(six([spin(x, y, sh) for x, y in patch(s, r0, r1, w)]), "#FFFFFF", 0.08, A, C, alpha=al, moves=turn(48, 2)) for s, r0, r1, w, sh, al in ((11, 380, 402, 0.2, 0.1, 0.75), (12, 340, 366, 0.24, 0.55, 0.65), (13, 300, 322, 0.18, 0.8, 0.6))],
          path(poly(around(0, 0, R, R, 4, 180, 360)), None, 0.09, A, C, stroke="#CFEBFF", width=2.4, alpha=0.8)]
sat = [move("x", 48, (0, -260), (0.4, 260), (1, 260), ease="line"), move("y", 48, (0, -30), (0.2, -76), (0.4, -30), (1, -30))]
layers += [path(rect(-26, -5, 18, 10) + rect(8, -5, 18, 10), "#5F7FD0", 0.12, A, moves=sat), path(rect(-6, -7, 12, 14) + rect(-9, -1, 18, 2), "#E8ECF4", 0.12, A, moves=sat), path(oval(0, -10, 2), "#FF6F6F", 0.12, A, moves=sat + [move("alpha", 1.5, 0, 1, 0)])]
hull = "#3A4260"
layers += [path("M-3000 -3000L3000 -3000L3000 3000L-3000 3000L-3000 -10L-146 -10" + "".join(f"L{n(x)} {n(y)}" for x, y in around(0, -10, 146, 214, 6, 180, 540)[::-1]) + "L-146 -10L-3000 -10Z", hull, 0.5, A), path(poly(around(0, -10, 152, 220, 6)), None, 0.51, A, stroke="#5A6488", width=14), path(poly(around(0, -10, 145, 213, 6)), None, 0.52, A, stroke="#1F2540", width=4), path("".join(oval(152 * math.cos(a), -10 + 220 * math.sin(a), 3.4) for a in [i * math.pi / 10 for i in range(20)]), "#A9B4D4", 0.53, A),
           path(curve([(-104, -110), (-70, -160), (-52, -170), (-84, -118), (-108, -40)], True), "#FFFFFF", 0.54, A, alpha=0.10)]
# a sill with a plant, a mug that floats, and a cat that turns over in the air
layers += [path(rect(-3000, 252, 6000, 26), "#5A6488", 0.6, A), path(rect(-3000, 252, 6000, 5), "#8A96BC", 0.6, A), path("".join(rect(x, 292, 60, 26) for x in range(-190, 190, 76)), "#2F3650", 0.6, A), *[path("".join(oval(-178 + i * 76 + j * 16, 305, 4) for i in range(5) for j in range(3) if (i + j) % 3 == k), c, 0.61, A, moves=[move("alpha", e, 0.3, 1, 0.3, phase=k / 3)]) for k, (c, e) in enumerate((("#6FE0B0", 3), ("#FFC95E", 4), ("#FF7F7F", 6)))],
           path(poly([(-18, 0), (18, 0), (13, -26), (-13, -26)][::-1]), "#E8805E", 0.65, A, (112, 252)), *[path(curve([(0, 0), (a * 0.7 - 6, -30), (a, -52), (a * 0.7 + 6, -28)], True), c, 0.64, A, (112, 228), moves=[move("turn", 8, -2, 2, -2)]) for a, c in ((-24, "#4F9F6F"), (20, "#4F9F6F"), (-4, "#6FBF7F"))]]
spin_ = [move("turn", 24, 0, 360, ease="line"), move("x", 48, -14, 20, -14), move("y", 24, 0, -18, 0)]
cat = [(curve([(-30, 4), (-22, -14), (10, -16), (30, -4), (26, 12), (-14, 16)], True), "#F2A04F"), (curve([(-28, 2), (-46, -8), (-54, -26), (-48, -28), (-38, -14), (-22, -8)], True), "#F2A04F"), (curve([(20, 6), (18, -14), (32, -22), (48, -14), (48, 4), (34, 10)], True) + poly([(21, -12), (20, -28), (32, -19)]) + poly([(36, -19), (48, -27), (48, -10)]), "#F2A04F"), (curve([(-12, 14), (-18, 28), (-10, 28), (-4, 15)], True) + curve([(12, 13), (16, 26), (24, 24), (20, 11)], True), "#D9843A"), (curve([(-10, 12), (6, 4), (24, 8), (12, 14)], True), "#FFF0D8"), (oval(29, -6, 2.4) + oval(41, -6, 2.4), "#2A2438"), (poly([(33.6, -1), (36.4, -1), (35, 1)]), "#E86F7F"), (rect(-14, -15, 4, 14) + rect(-4, -16, 4, 15), "#D9843A")]
layers += [path(d, c, 0.8, A, (-84, 190), moves=spin_) for d, c in cat]
write(__file__, layers, ["#0B1030", "#141C44"], [0, 1], L, still=6)
