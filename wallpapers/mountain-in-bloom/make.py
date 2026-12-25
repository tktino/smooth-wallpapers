"""Writes live.json: Shavuot: a desert mountain that bloomed overnight. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.62)
q = random.Random(10)
side = [(-210, 10), (-150, -60), (-104, -96), (-62, -168), (-20, -206), (10, -222), (44, -196), (78, -140), (116, -100), (160, -48), (214, 10)]
edge = lambda x: next(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]) for a, b in zip(side, side[1:]) if a[0] <= x <= b[0])
blooms = [(x, q.uniform(edge(x) + 16, 16), q.uniform(4, 8), k % 4) for k in range(210) for x in [q.uniform(-196, 200)]]
near = [(q.uniform(0, 420), q.uniform(60, 330), q.uniform(9, 15), k % 4) for k in range(54)]
INK = ["#F28AB0", "#FFFFFF", "#F2C04B", "#A98AE8"]
tab = lambda x, d=0: rect(x - 21, -38, 42, 80 - d)
layers = [*glow("#FFF6D0", 270, 0.12, 7, 0.02, (0.5, 0.32), moves=[move("alpha", 6, 0.75, 1, 0.75)], near=0.2), path("".join(poly([(0, 0), (800 * math.cos(a), 800 * math.sin(a)), (800 * math.cos(a + 0.12), 800 * math.sin(a + 0.12))]) for a in [i * math.pi / 10 for i in range(20)]), "#FFF9E0", 0.03, (0.5, 0.32), alpha=0.4, moves=[move("turn", 24, 0, 18, ease="line")]), *clouds([(0.16, 420, 1), (0.24, 480, -1), (0.34, 440, 1)], "#FFFFFF", L, 0.85, 0.05, 1.4), *art((0.5, 0.24), (0, 0), 0.06, [(tab(-23) + tab(23), "#C9B8A0"), (tab(-24, 4) + tab(22, 4), "#E8DCC8"), ("".join(rect(s * 24 - 13, y, 26 - 6 * (i % 2), 3) for s in (-1, 1) for i, y in enumerate((-18, -6, 6, 18, 28))), "#A8947A")], [move("y", 8, 0, -7, 0)]),
          path(poly(side + [(214, 60), (-210, 60)]), "#B88A6B", 0.2, A), path(poly([(10, -222), (44, -196), (78, -140), (116, -100), (160, -48), (214, 10), (214, 60), (60, 60), (40, -60), (16, -130)]), "#A3765C", 0.2, A), path("".join(oval(x, y + 5, s * 1.5, s * 0.9) for x, y, s, _ in blooms[::2]), "#7FA85F", 0.21, A), *[path("".join(oval(x, y, s * 0.72) for x, y, s, j in blooms if j == k), c, 0.22, A) for k, c in enumerate(INK)],
          path(hills(420, [20, 40, 26, 46]), "#8FC07A", 0.35, (0.2, 0.68), tile=420), path(ALL(50), "#8FC07A", 0.35, A), path(ALL(110), "#76AE66", 0.45, A), path("".join(leaf(x, y + 34, 30, 4, a) for x, y, s, _ in near for a in (-0.5, 0.5)) + "".join(rect(x - 1, y, 2, 34) for x, y, s, _ in near), "#4F8A4A", 0.5, A, tile=420), *[path("".join(bloom(x, y, s, 5, 0.62, 0.5, x) for x, y, s, j in near if j == k), c, 0.51, A, tile=420, moves=[move("x", 4, -1.5, 1.5, -1.5, phase=k / 4)]) for k, c in enumerate(INK)], path("".join(oval(x, y, s * 0.36) for x, y, s, _ in near), "#D98A3F", 0.52, A, tile=420),
          *art((0.5, 0.80), (0, 0), 0.4, [(oval(-40, 0, 20, 13) + oval(-58, -8, 8, 7) + oval(46, 14, 22, 14) + oval(66, 4, 9, 8), "#FFFDF4"), (rect(-50, 8, 3, 12) + rect(-33, 8, 3, 12) + rect(36, 22, 3, 13) + rect(56, 22, 3, 13) + oval(-63, -7, 5, 4) + oval(71, 5, 5.5, 4.5), "#4A3A3A")])]
write(__file__, layers, ["#8FC4F0", "#F7E3EA", "#FFE9C0"], [0, 0.35, 0.6], L, still=1)
