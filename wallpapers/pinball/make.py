"""Writes live.json: a pinball table in space where the ball never gets lost. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.5)
B = [(-78, -150), (70, -168), (0, -70)]                           # the bumpers
hits = [(46, 226, 0), (-40, -128, 1), (30, -156, 1), (-26, -86, 1), (128, 20, 0), (-34, 214, 0), (24, -46, 1), (-124, -20, 0), (-60, 128, 0), (46, 226, 0)]
times = [0, 1.25, 1.9, 2.5, 3.7, 5.2, 6.7, 7.9, 9.2, 12]
def ball():
    """From wall to wall in arcs, pulled down a little like on a real table."""
    xs, ys = [], []
    for (x0, y0, _), (x1, y1, _), a, b in zip(hits, hits[1:], times, times[1:]):
        for i in range(9):
            f = i / 9
            xs.append(((a + (b - a) * f) / L, x0 + (x1 - x0) * f)); ys.append(((a + (b - a) * f) / L, y0 + (y1 - y0) * f - 34 * (b - a) ** 1.4 * f * (1 - f)))
    return [move("x", L, *xs, (1, hits[0][0]), ease="line"), move("y", L, *ys, (1, hits[0][1]), ease="line")]
def flash(ts, on=1.0, off=0.0, long=0.35):
    ks = [(0, off)]
    for t in ts:
        t = max(t, 0.01)
        ks += [(t / L - 0.002, off), (t / L, on), ((t + long) / L, off)]
    return move("alpha", L, *ks, (1, off), ease="line")
hit_at = {0: [1.25], 1: [1.9], 2: [2.5, 6.7]}
def flip(ts, a, b, phase=0.0):
    ks = [(0, a)]
    for t in ts:
        ks += [((t - 0.10) / L, a), (t / L, b), ((t + 0.22) / L, a)]
    return move("turn", L, *ks, (1, a), phase=phase)
star = lambda n_, r, s: poly([((r if i % 2 == 0 else s) * math.sin(math.pi * i / n_), -(r if i % 2 == 0 else s) * math.cos(math.pi * i / n_)) for i in range(2 * n_)])
paddle = poly([(0, -9)] + around(0, 0, 9, 9, 30, 90, 270) + [(62, -4)] + around(62, 0, 5, 5, 30, 270, 450)[::1] + [(0, 9)])
layers = [
    {"kind": "scatter", "seed": 4, "count": 110, "cell": 2, "colors": ["#FFFFFF", "#7FE0FF", "#FF9ADB"], "every": [2, 6], "glow": [0.05, 0.8]},
    path(poly(around(0, 0, 118)), "#4A2A9A", 0.05, A, (0, -30), alpha=0.7), path(poly(around(0, 0, 118)), None, 0.05, A, (0, -30), stroke="#8F6FF0", width=2, alpha=0.6), path(star(5, 88, 38), "#FFD24B", 0.06, A, (0, -30), alpha=0.22, moves=[move("turn", 12, 0, 72, ease="line")]),
    path(poly([(-2000, -2000), (2000, -2000), (2000, 2000), (-2000, 2000), (-2000, -2000), (-150, -300), (-150, 150), (-150, 190), (-84, 236), (-84, 1500), (84, 1500), (84, 236), (150, 190), (150, -300)] + around(0, -270, 150, 100, 10, 0, -180 % 360)[::1][:0] + [(120, -352), (0, -384), (-120, -352), (-150, -300), (-2000, -2000)]), "#1B1250", 0.1, A),
    path(poly([(-84, 1500), (-84, 236), (-150, 190), (-150, -300), (-120, -352), (0, -384), (120, -352), (150, -300), (150, 190), (84, 236), (84, 1500)], False), None, 0.12, A, stroke="#5FF0FF", width=5), path(poly([(-84, 1500), (-84, 236), (-150, 190), (-150, -300), (-120, -352), (0, -384), (120, -352), (150, -300), (150, 190), (84, 236), (84, 1500)], False), None, 0.12, A, stroke="#FFFFFF", width=1.4),
    *[path("".join(oval(x, y, 4.5) for i, (x, y) in enumerate([(-60 + 24 * j, 36 + 5 * abs(j - 2.5)) for j in range(6)] + [(-104, -70 + 26 * j) for j in range(5)] + [(104, -80 + 26 * j) for j in range(4)]) if i % 3 == k), c, 0.2, A, moves=[move("alpha", 1.5, 0.25, 1, 0.25, phase=k / 3)]) for k, c in enumerate(("#FF6FB5", "#FFD24B", "#5FF0B0"))],
]
for i, ((x, y), c) in enumerate(zip(B, ("#FF5F9A", "#FF9A4B", "#4FD0F0"))):
    kick = move("scale", L, *([(0, 1)] + [k for t in hit_at[i] for k in ((t / L - 0.002, 1), (t / L, 1.16), ((t + 0.3) / L, 1))] + [(1, 1)]))
    layers += [path(oval(0, 0, 62), c, 0.25, A, (x, y), alpha=0.5, moves=[flash(hit_at[i])]), path(oval(0, 5, 36), "#0D0830", 0.26, A, (x, y), alpha=0.6), path(oval(0, 0, 36), c, 0.3, A, (x, y), moves=[kick]), path(oval(0, 0, 27), "#FFF6E6", 0.3, A, (x, y), moves=[kick]), path(star(5, 19, 8.5), c, 0.31, A, (x, y), moves=[kick, move("turn", 6, 0, 72, ease="line")])]
sling = lambda s: [path(poly([(s * 112, 96), (s * 112, 156), (s * 72, 182)]), "#FF6FB5", 0.3, A), path(poly([(s * 104, 116), (s * 104, 150), (s * 82, 165)]), "#FFD0E8", 0.3, A)]
layers += [*sling(-1), *sling(1), path(paddle, "#FFD24B", 0.4, A, (-76, 232), moves=[flip([5.2], 20, -26)]), path(oval(0, 0, 4), "#B8602A", 0.41, A, (-76, 232)),
           path("".join([paddle.replace("M", "M")]), "#FFD24B", 0.4, A, (76, 232), moves=[flip([6], 160, 206, 0.5)]), path(oval(0, 0, 4), "#B8602A", 0.41, A, (76, 232)),
           path(oval(5, 8, 11), "#0D0830", 0.44, A, alpha=0.5, moves=ball()), path(oval(0, 0, 11), "#C9D3E6", 0.45, A, moves=ball()), path(oval(-3, -4, 4.5), "#FFFFFF", 0.46, A, moves=ball())]
write(__file__, layers, ["#2A1A7A", "#3A2090", "#1F1560"], [0, 0.5, 1], L, fps=40, still=1.25, calm=("#2A1A7A", 0.27, 0.11, 0.75))
