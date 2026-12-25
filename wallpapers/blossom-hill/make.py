"""Writes live.json: a pastel painting: one pink tree and a swing. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 16, (0.5, 0.72), random.Random(13)
def crown(seed, w, h, m, lo, hi):
    r = random.Random(seed)
    return "".join(oval(math.cos(a) * w * d, math.sin(a) * h * d, r.uniform(lo, hi)) for a, d in ((r.random() * 6.28319, r.random() ** 0.5) for _ in range(m)))
trunk = curve([(-22, 20), (-12, -40), (-18, -96), (-70, -150), (-64, -156), (-14, -118), (-4, -170), (4, -170), (8, -120), (62, -156), (68, -150), (18, -92), (14, -40), (26, 20)], True)
air = lambda p, a=2.6: [move("x", 8, -a, a, -a, phase=p), move("y", 4, 0, -a * 0.4, 0, phase=p)]
swing = [move("turn", 4, -9, 9, -9)]
wash = lambda seed: "".join(oval(s.uniform(0, 480), s.uniform(0, 420), s.uniform(50, 120), s.uniform(10, 24)) for s in [random.Random(seed)] for _ in range(9))
layers = [
    *[path(wash(i + 3), c, 0.02, (0, 0), tile=480, alpha=0.4, moves=[move("x", 16, 0, w * 480, ease="line")]) for i, (c, w) in enumerate((("#FFFFFF", 1), ("#FFE6D6", 1), ("#DCE4FA", -1)))], path(oval(0, 0, 70), "#FFF3DA", 0.03, (0.66, 0.42)), *glow("#FFF0D6", 190, 0.1, 5, 0.03, (0.66, 0.42), near=0.42),
    path(hills(540, [40, 90, 50, 110, 70]), "#CBD3EE", 0.08, (0.2, 0.70), tile=540), path(hills(500, [20, 50, 30, 64]), "#C7E0D8", 0.12, (0.5, 0.74), tile=500),
    path(curve([(-460, 150), (-220, 60), (0, 0), (220, 60), (460, 150)]) + "L460 900L-460 900Z", "#B5D9B0", 0.3, A), path(ALL(140), "#B5D9B0", 0.3, A), path("".join(oval(x, 14 + abs(x) * 0.27 + y, w, 4) for x, y, w in ((q.uniform(-190, 190), q.uniform(6, 200), q.uniform(14, 44)) for _ in range(44))), "#C9E6BD", 0.31, A, alpha=0.8), path("".join(oval(x, 14 + abs(x) * 0.27 + y, 3) for x, y in ((q.uniform(-190, 190), q.uniform(4, 190)) for _ in range(60))), "#F6B9D0", 0.32, A), path(oval(30, 22, 110, 14), "#8FBF98", 0.32, A, alpha=0.5),
    *[path(crown(s, w, h, k, 15, 32), c, 0.36, A, off, moves=air(p)) for s, w, h, k, c, off, p in ((1, 118, 72, 40, "#E793B4", (4, -196), 0), (2, 86, 48, 24, "#EDA3C0", (-20, -170), 0.2))],
    path(trunk, "#8A6272", 0.4, A), path(curve([(-16, 18), (-8, -40), (-10, -96), (-2, -140), (-2, -90), (2, -40), (0, 18)], True), "#A67C88", 0.41, A),
    path(poly([(-12, 0), (-12, 104)], False) + poly([(12, 0), (12, 104)], False), None, 0.42, A, (68, -132), stroke="#7A5866", width=1.6, moves=swing), path(rect(-17, 102, 34, 5), "#C98A6E", 0.43, A, (68, -132), moves=swing), *[path(d, c, 0.44, A, (68, -132), moves=swing) for d, c in ((curve([(-9, 102), (-8, 84), (0, 78), (8, 84), (9, 102)], True), "#F2E3D2"), (oval(0, 74, 8) + curve([(-7, 70), (-8, 54), (-3, 54), (-2, 68)], True) + curve([(2, 68), (3, 54), (8, 54), (7, 70)], True), "#F2E3D2"), (oval(-3, 73, 1.3) + oval(3, 73, 1.3), "#5E4654"), (oval(0, 77, 1.8, 1.2), "#F0A0B4"))],
    *[path(crown(s, w, h, k, lo, hi), c, 0.5, A, off, moves=air(p, 3.4)) for s, w, h, k, lo, hi, c, off, p in ((3, 110, 58, 34, 13, 26, "#F5B9D2", (-8, -214), 0.35), (4, 78, 38, 26, 10, 20, "#FBD0E0", (-26, -230), 0.5), (5, 60, 26, 16, 8, 15, "#FFE6EF", (-36, -244), 0.6), (6, 46, 22, 14, 9, 17, "#F9C8DA", (74, -186), 0.8), (7, 40, 18, 12, 9, 15, "#F5B9D2", (-92, -168), 0.1))],
    *falling(34, (20, 38), [[(oval(0, 0, 3.8, 2.3), "#F9C3D7")], [(oval(0, 0, 2.4, 3.6), "#FFE1EC")], [(oval(0, 0, 3, 2), "#EFA3C0")]], L, 4, -22, (12, 26), (3, 6), 0.8)]
write(__file__, layers, ["#CFE0F7", "#F5E1EE", "#FFEBDD"], [0, 0.4, 0.72], L, still=1)
