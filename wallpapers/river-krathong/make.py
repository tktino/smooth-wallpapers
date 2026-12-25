"""Writes live.json: Loy Krathong and Yi Peng: lights on the river, lights in the sky. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, R = 24, (0.5, 0.60)
q = random.Random(3)
lamp = lambda x, y, s: curve([(x - 11 * s, y - 14 * s), (x, y - 20 * s), (x + 11 * s, y - 14 * s), (x + 9 * s, y + 14 * s), (x - 9 * s, y + 14 * s)], True)
def sky(n_, s, times, seed, d):
    r = random.Random(seed)
    tall = 1000
    pts = [(r.uniform(0, 420), (i + r.random()) / n_ * tall) for i in range(n_)]
    m = [move("y", L / times, 0, -tall, ease="line"), move("x", 8, -5, 5, -5, phase=seed / 7)]
    f = lambda shape: "".join(shape(x, y - j * tall, 1) for j in (-1, 0, 1) for x, y in pts if -100 <= y - j * tall <= 2100)
    return [path(f(lambda x, y, _: oval(x, y, 26 * s)), "#FFB45F", d, (0, 0), tile=420, alpha=0.16, moves=m), path(f(lambda x, y, _: lamp(x, y, s)), "#FFB04F", d, (0, 0), tile=420, moves=m), path(f(lambda x, y, _: oval(x, y + 6 * s, 6 * s, 7 * s)), "#FFEFB0", d, (0, 0), tile=420, moves=m)]
roof = lambda x, y, w, h: poly([(x - w, y), (x - w * 0.62, y - h * 0.34), (x - w * 0.3, y - h * 0.62), (x, y - h), (x + w * 0.3, y - h * 0.62), (x + w * 0.62, y - h * 0.34), (x + w, y)])
def krathong(x, y, s, c, p):
    m = [move("y", 4, 0, -3, 0, phase=p), move("x", 12, -8, 8, -8, phase=p)]
    return art(R, (x, y), 0.6, [("".join(leaf(0, 8 * s, 40 * s, 8 * s, a) for a in (-1.5, -1.05, -0.6, 0.6, 1.05, 1.5)), "#3F8A5A"), (oval(0, 6 * s, 30 * s, 10 * s), "#2F6A45"), ("".join(oval(a * s, 0, 7 * s, 5 * s) for a in (-18, -6, 6, 18)), c), (rect(-1.6 * s, -26 * s, 3.2 * s, 26 * s), "#FFF3DC"), (rect(-13 * s, -30 * s, 1.2 * s, 28 * s) + rect(-9 * s, -28 * s, 1.2 * s, 28 * s) + rect(10 * s, -30 * s, 1.2 * s, 28 * s), "#E8A04B")], m) + flame(R, x, y - 28 * s, 0.8 * s, p, 0.61, 46, m)
layers = [*stars(120, 5, 0.6), path(oval(0, 0, 28), "#FFF6DC", 0.03, (0.80, 0.13)), *glow("#FFF3D0", 84, 0.1, 4, 0.02, (0.80, 0.13)), *sky(16, 0.55, 1, 4, 0.1), *sky(9, 0.95, 1, 11, 0.2), *art((0.5, 0.60), (0, 0), 0.15, [(roof(-90, 6, 70, 78) + roof(-90, -26, 48, 84) + roof(110, 6, 56, 62) + roof(110, -20, 38, 66) + poly([(8, 6), (12, -60), (22, -80), (26, -150), (30, -80), (40, -60), (44, 6)]) + "".join(oval(x, 0, 28, 22) for x in (-190, -170, 60, 190, 170, 0)), "#141A44")]), path("".join(rect(x, y, 5, 9) for x, y in ((-110, -10), (-94, -10), (-78, -10), (98, -8), (114, -8), (24, -20))), "#FFC45F", 0.16, (0.5, 0.60)), path(ALL(0), "#1D2F6B", 0.3, R), *[path("".join(rect(q.uniform(0, 330), y, q.uniform(18, 60), 2.4) for y in range(10 + 11 * k, 420, 22)), c, 0.31, (0, 0.60), tile=400, alpha=0.55, moves=[move("x", 24, 0, w * 400, ease="line")]) for k, w, c in ((0, 1, "#FFB45F"), (1, -1, "#5F7FC8"))], *krathong(-104, 66, 0.8, "#F28AB0", 0), *krathong(84, 86, 0.95, "#FFD84F", 0.4), *krathong(-30, 146, 1.3, "#F7F0FF", 0.7), *krathong(116, 210, 1.35, "#F28A5F", 0.2)]
write(__file__, layers, ["#0E1240", "#2A2A6B", "#6B4478"], [0, 0.4, 0.6], L, still=1, calm=("#11164A", 0.29, 0.13, 0.99))
