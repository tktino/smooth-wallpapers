"""Writes live.json: Archery: arrow after arrow into the gold. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.42)
q = random.Random(4)
RINGS = [(150, "#F7F7F2"), (135, "#F7F7F2"), (120, "#22252F"), (105, "#22252F"), (90, "#3FA0E0"), (75, "#3FA0E0"), (60, "#E8404A"), (45, "#E8404A"), (30, "#FFD03F"), (15, "#FFD03F")]
def arrow(x, y, when, c, light):
    """Seen almost from behind: the shaft leans to the right and down. It flies in at `when` and leaves with the others."""
    a = when / 12
    d = lambda l: "".join(poly(v) for v in l)
    far = [(0, 1), (a, 1)] if a > 0 else [(0, 1)]
    show = [move("alpha", 12, *([(0, 0), (a, 0), (a + 0.004, 1)] if a else [(0, 1)]), (0.93, 1), (0.97, 0), (1, 0), ease="line"), move("x", 12, (0, 130), (a, 130), (a + 0.022, 0), (1, 0), ease="line"), move("y", 12, (0, 250), (a, 250), (a + 0.022, 0), (1, 0), ease="line"), move("turn", 12, (0, 0), (a + 0.022, 0), (a + 0.03, 5), (a + 0.042, -4), (a + 0.054, 2.5), (a + 0.066, -1), (a + 0.08, 0), (1, 0))]
    u = (0.46, 0.888)
    n_ = (-u[1], u[0])
    pt = lambda t, s: (u[0] * t + n_[0] * s, u[1] * t + n_[1] * s)
    return [path(oval(3, 4, 6, 4), "#000000", 0.45, A, (x, y), alpha=0.25, moves=show[:1])] + art(A, (x, y), 0.6, [(poly([pt(0, -1.6), pt(0, 1.6), pt(116, 2.6), pt(116, -2.6)]), "#3A3030"), (d([[pt(78, 2.4), pt(90, 13), pt(112, 13), pt(108, 2.4)], [pt(78, -2.4), pt(90, -13), pt(112, -13), pt(108, -2.4)]]), c), (d([[pt(80, 0.9), pt(80, -0.9), pt(110, -1.4), pt(110, 1.4)], [pt(114, 3.6), pt(114, -3.6), pt(121, -3.6), pt(121, 3.6)]]), light)], show)
layers = [*sun((0.80, 0.10), 26, "#FFF9DC", "#FFF0B0", 3.4), *clouds([(0.09, 460, 1), (0.22, 540, 1)], "#FFFFFF", L, 0.85), path(hills(560, [80, 140, 96, 156, 110]), "#9ACFA8", 0.06, (0.2, 0.62), tile=560), path(hills(420, [46, 70, 54, 80]), "#6FB47F", 0.1, (0.5, 0.63), tile=420), path(ALL(0), "#7FC46A", 0.15, (0.5, 0.63)), path("".join(poly([(x, y + 7), (x + 2, y - 9), (x + 4, y + 7)]) for x, y in ((q.uniform(0, 416), q.uniform(20, 300)) for _ in range(90))), "#62A856", 0.16, (0, 0.63), tile=420), *[path("".join(bloom(x, y, 6, 5, 0.62, 0.46, x) for x, y in ((r.uniform(0, 410), r.uniform(120, 290)) for r in [random.Random(k + 3)] for _ in range(12))), c, 0.17, (0, 0.63), tile=420) for k, c in enumerate(("#FFFFFF", "#FFE07A"))],
          path(oval(0, 262, 150, 16), "#5A9A4C", 0.2, A), *art(A, (0, 0), 0.3, [(poly([(-8, -190), (6, -190), (-108, 262), (-126, 262)]) + poly([(8, -190), (-6, -190), (108, 262), (126, 262)]) + poly([(-5, 0), (5, 0), (5, 236), (-5, 236)]), "#9A6A3F"), (poly([(6, -190), (0, -190), (-116, 262), (-108, 262)]) + poly([(8, -190), (13, -190), (134, 262), (126, 262)]), "#7A5230"), (rect(-92, 150, 184, 11), "#9A6A3F")]), path(oval(5, 8, 164), "#8A6A3A", 0.35, A), path(oval(0, 0, 164), "#E3C07A", 0.36, A), path("".join(poly(around(0, 0, r, r, 8)) for r in (158,)), None, 0.36, A, stroke="#C49A54", width=3), *[path(oval(0, 0, r), c, 0.4, A) for r, c in RINGS[::2]], path("".join(poly(around(0, 0, r, r, 6)) for r in (150, 135, 90, 75, 60, 45, 30, 15)), None, 0.41, A, stroke="#22252F", width=1.1), path("".join(poly(around(0, 0, r, r, 6)) for r in (105,)), None, 0.41, A, stroke="#F7F7F2", width=1.1), path(rect(-4, -0.6, 8, 1.2) + rect(-0.6, -4, 1.2, 8), "#22252F", 0.42, A),
          *arrow(-34, 22, 1.0, "#3FC48A", "#FFFFFF"), *arrow(22, -30, 3.4, "#F28AB0", "#FFFFFF"), *arrow(-2, 3, 5.8, "#FF8A3F", "#FFFFFF")]
write(__file__, layers, ["#6FC0EC", "#C4E8F5", "#F5F7DC"], [0, 0.4, 0.62], L, still=8)
