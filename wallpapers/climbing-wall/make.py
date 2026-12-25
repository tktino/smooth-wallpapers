"""Writes live.json: Climbing: bright holds, a swinging rope and a little chalk. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.5)
q = random.Random(21)
INK = [("#FF5F6F", "#C83A4C", "#FF9AA4"), ("#FFC93F", "#D99A1F", "#FFE48F"), ("#3FC4A8", "#249480", "#8FE8D4"), ("#5F9FF5", "#3A70C4", "#A8CCFF"), ("#B07FF0", "#7F50C0", "#D9BFFF")]
def hold(x, y, r, seed):
    p = random.Random(seed)
    k, t = p.choice((5, 6, 7)), p.uniform(0, 6)
    sq = p.uniform(0.62, 1)
    return [(x + r * p.uniform(0.78, 1.12) * math.cos(t + 6.28319 * i / k), y + r * sq * p.uniform(0.8, 1.1) * math.sin(t + 6.28319 * i / k)) for i in range(k)]
spots = []
while len(spots) < 46:
    x, y, r = q.uniform(-176, 176), q.uniform(-400, 400), q.uniform(9, 23)
    if all(math.dist((x, y), v[:2]) > r + v[2] + 15 for v in spots) and abs(x - 92) > r + 9:
        spots.append((x, y, r))
H_ = [(*v, hold(*v, i), i % 5) for i, v in enumerate(spots)]
grid = [(x, y) for x in range(-190, 200, 38) for y in range(-420, 430, 38)]
panels = [poly([(-240, -440), (-40, -440), (-90, -120), (-240, -170)]), poly([(-40, -440), (240, -440), (240, -210), (60, -60), (-90, -120)]), poly([(-240, -170), (-90, -120), (60, -60), (-20, 210), (-240, 120)]), poly([(240, -210), (60, -60), (-20, 210), (240, 160)]), poly([(-240, 120), (-20, 210), (240, 160), (240, 480), (-240, 480)])]
sway = [move("turn", 6, -1.6, 1.6, -1.6)]
layers = [*[path(d, c, 0.02, A) for d, c in zip(panels, ("#E3DCD0", "#D6CDBF", "#EDE7DC", "#DDD4C6", "#D2C8B8"))], path("".join(oval(x, y, 2.4) for x, y in grid), "#B8AC9A", 0.03, A), path("".join(curve([(a + 5, b + 8) for a, b in v[3]], True) for v in H_), "#A89C8A", 0.1, A, alpha=0.6)]
for k, (c, dark, light) in enumerate(INK):
    mine = [v for v in H_ if v[4] == k]
    layers += [path("".join(curve([(a, b + v[2] * 0.16) for a, b in v[3]], True) for v in mine), dark, 0.2, A), path("".join(curve(v[3], True) for v in mine), c, 0.21, A), path("".join(curve([(v[0] + (a - v[0]) * 0.52 - v[2] * 0.12, v[1] + (b - v[1]) * 0.46 - v[2] * 0.2) for a, b in v[3]], True) for v in mine), light, 0.22, A)]
layers += [path("".join(oval(v[0], v[1], max(2, v[2] * 0.15)) for v in H_), "#3A3440", 0.23, A), path("".join(oval(v[0] + v[2] * q.uniform(-0.4, 0.4), v[1] - v[2] * 0.3, v[2] * 0.42, v[2] * 0.2) for v in H_ if v[2] > 14), "#FFFFFF", 0.24, A, alpha=0.5), path(rect(-4, 0, 8, 700), "#A89C8A", 0.3, (0.5, 0), (98, 6), alpha=0.6, moves=sway), path(rect(-4, -20, 8, 720), "#2F6FC8", 0.5, (0.5, 0), (92, 0), moves=sway), path("".join(poly([(-4, y), (4, y + 7), (4, y + 12), (-4, y + 5)]) for y in range(-20, 690, 17)), "#FFD45F", 0.51, (0.5, 0), (92, 0), moves=sway),
           *[l for l in [path(poly(around(0, 0, 13, 21, 10)), None, 0.52, (0.5, 0), (92, 712), stroke="#C4CCD9", width=6, moves=[move("x", 6, 19.6, -19.6, 19.6), move("turn", 6, -1.6, 1.6, -1.6)])]], *[path(oval(0, 0, 16, 11) + oval(14, -6, 11, 8) + oval(-13, -5, 10, 8), "#FFFFFF", 0.6, A, (x, y), moves=[move("scale", 12, (0, 0.2), (0.2, 1.5), (1, 1.5), phase=p), move("alpha", 12, (0, 0), (0.02, 0.8), (0.2, 0), (1, 0), phase=p), move("y", 12, (0, 0), (0.2, 14), (1, 14), phase=p)]) for x, y, p in ((spots[3][0], spots[3][1], 0), (spots[9][0], spots[9][1], 0.35), (spots[16][0], spots[16][1], 0.7))]]
write(__file__, layers, ["#DDD4C6", "#DDD4C6"], [0, 1], L, still=1, calm=("#DDD4C6", 0.32))
