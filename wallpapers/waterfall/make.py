"""Writes live.json: a waterfall between mossy rocks. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, q, P = 12, random.Random(6), (0.5, 0.74)
def cliff(w, h, seed, side):
    """Rock with ledges and moss; the water side is ragged."""
    r, g, edge = random.Random(seed), Grid(w, h), 0
    for y in range(h):
        if y % 7 == 0:
            edge = r.randint(0, 9)
        for x in range(w):
            d = (w - 1 - x if side else x) - (9 - edge)
            if d >= 0:
                v = (x * 7 + (y // 7) * 13 + r.randint(0, 3)) % 23
                g.dot(x, y, "d" if y % 7 == 6 or v == 0 else "b" if d < 2 else "m" if y % 7 < 2 and (x // 5 + y // 7) % 3 == 0 else "a")
    return g.rows
ROCK = {"a": "#3E5560", "b": "#6F8C8E", "d": "#2B3D4A", "m": "#5E9A5A"}
drops = lambda m, lo, hi, w: [(rect(-w / 2, -l / 2, w, l), q.uniform(-86, 86), q.random() * 300) for l in [q.uniform(lo, hi) for _ in range(m)]]
puff = lambda i: path("".join(oval(math.cos(a) * 14, math.sin(a) * 7, 14, 11) for a in (0, 1.3, 2.6, 3.9, 5.2)), "#F2FFFC", 0.62, P, (q.uniform(-92, 92), 0), moves=[move("scale", 3, 0.4, 1.7, phase=(f := i / 12), ease="line"), move("y", 3, 6, -34, phase=f, ease="line"), move("alpha", 3, (0, 0), (0.25, 0.5), (1, 0), phase=f)])
leaf = Grid(150, 40)
for _ in range(420):
    x, y, c = q.randrange(150), q.randrange(6, 40), q.choice("gghG")
    for j in range(q.randint(3, 8)):
        leaf.dot((x + j) % 150, y + j * j // 9, c); leaf.dot((x - j) % 150, y + j * j // 9, c)
layers = [
    path(oval(0, 0, 60), "#FFFBE0", 0.02, (0.5, 0.06)), *glow("#FFF6C8", 220, 0.08, 6, 0.02, (0.5, 0.06), near=0.3),
    path(rect(-104, -1000, 208, 1020), "#7FCFE0", 0.2, P), path(rect(-70, -1000, 120, 1020), "#A5E3EC", 0.2, P),
    stream(drops(26, 40, 120, 8), 300, 1.5, "#C9F2F5", 0.25, P, (0, -1000), alpha=0.7), stream(drops(22, 30, 90, 5), 300, 1.2, "#FFFFFF", 0.3, P, (0, -1000), alpha=0.8), stream(drops(14, 40, 100, 6), 300, 2, "#56AFCB", 0.28, P, (0, -1000), alpha=0.6),
    pixels(cliff(80, 210, 3, True), ROCK, 4, 0.4, P, (-78, 26), (1, 1)), pixels(cliff(80, 210, 11, False), ROCK, 4, 0.4, P, (78, 26), (0, 1)),
    path(rect(-78 - 800, -900, 482, 940), "#3E5560", 0.4, P), path(rect(396, -900, 482, 940), "#3E5560", 0.4, P),
    path(ALL(), "#2F8FA6", 0.5, P), path(ALL(60), "#247A94", 0.5, P), path(ALL(130), "#1B6480", 0.5, P),
    *[path("".join(rect(x, y, w, 4) for x, w in ((0, 60), (90, 30), (150, 80), (270, 40))), "#A5E8EC", 0.52, P, tile=360, alpha=0.6 - k * 0.09, moves=[move("x", 12, 0, 360 * (1 if k % 2 else -1), ease="line"), move("alpha", 3, 0.6, 1, 0.6, phase=k * 0.2)]) for k, y in enumerate((14, 34, 62, 96, 138))],
    *[puff(i) for i in range(12)], path(oval(0, 0, 112, 9), "#F2FFFC", 0.6, P, (0, 4), alpha=0.85, moves=[move("scale", 1.5, 0.96, 1.04, 0.96)]),
    pixels(leaf.rows, {"g": "#2F6B4A", "h": "#4F9A58", "G": "#8CCB6A"}, 4, 0.8, (0.2, 1), hold=(0.5, 1), off=(0, 74), tile=True, moves=[move("x", 6, -3, 3, -3)]),
    *falling(9, (22, 34), [[(poly([(-5, 0), (0, -3), (6, 0), (0, 3)]), "#B8E07A")], [(poly([(-4, -2), (3, -3), (5, 2), (-2, 3)]), "#8CCB6A")]], L, 4, 8, (14, 30), (3, 6), 0.9)]
write(__file__, layers, ["#C9EFE8", "#8FD3D6", "#5BA7B0"], [0, 0.4, 0.75], L, fps=24, still=4, calm=("#A9E0DE", 0.27, 0.11, 0.75))
