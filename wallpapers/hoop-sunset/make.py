"""Writes live.json: Street basketball: the ball drops through the net again and again. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.45)
q = random.Random(6)
T = 4
def ball(lo, hi, depth):
    """The same flight twice: behind the front of the ring on the way down, before it on the way up."""
    show = move("alpha", T, *([(0, 0), (lo, 1), (hi, 0), (1, 0)] if lo else [(0, 1), (hi, 0), (1, 0)]), ease="step")
    m = [move("x", T, (0, -150), (0.42, 0), (1, 0)), move("y", T, (0, 540), (0.12, 220), (0.25, 40), (0.38, -84), (0.44, -92), (0.52, -40), (0.60, 60), (0.70, 230), (0.80, 540), (1, 540), ease="line"), move("scale", T, (0, 1.5), (0.42, 0.94), (0.8, 1.0), (1, 1.5)), move("turn", T, 0, 360, ease="line"), show]
    lines = curve([(-30, 0), (0, 3), (30, 0)]) + curve([(0, -30), (-3, 0), (0, 30)]) + curve([(-22, -21), (-10, 0), (-22, 21)]) + curve([(22, -21), (10, 0), (22, 21)])
    return art(A, (0, 0), depth, [(oval(0, 0, 31), "#E8762F"), (oval(-8, -9, 15, 13), "#F2924A")], m) + [path(lines, None, depth, A, stroke="#5A2A1F", width=2.4, moves=m)]
x_ = lambda i: -46 + 92 * i / 8
net = "".join(poly([(x_(i), 6), (x_(min(8, i + 2)) * 0.80, 36), (x_(min(8, i + 3)) * 0.66, 62), (x_(min(8, i + 4)) * 0.58, 84)], False) + poly([(-x_(i), 6), (-x_(min(8, i + 2)) * 0.80, 36), (-x_(min(8, i + 3)) * 0.66, 62), (-x_(min(8, i + 4)) * 0.58, 84)], False) for i in range(8))
swish = [move("scale", T, (0, 1), (0.52, 1), (0.58, 1.1), (0.64, 0.95), (0.70, 1.04), (0.78, 1), (1, 1)), move("turn", T, (0, 0), (0.54, 0), (0.60, 4), (0.68, -4), (0.76, 2), (0.84, 0), (1, 0))]
layers = [*sun((0.5, 0.60), 74, "#FFE07A", "#FF9A5F", 3.6), *clouds([(0.12, 460, 1), (0.30, 520, -1)], "#F7A8A0", L, 0.5, 0.04, 1.4), path("".join(rect(x, -h, w, h + 20) for x, w, h in [(i * 44, 40, 60 + (i * 53) % 90) for i in range(10)]), "#8A4A78", 0.08, (0, 0.74), tile=440), path("".join(rect(x + 7 + 11 * a, -h + 10 + 16 * b, 5, 8) for x, h in [(i * 44, 60 + (i * 53) % 90) for i in range(10)] for a in range(3) for b in range(3) if (a * 5 + b * 3 + x) % 4), "#FFD08A", 0.09, (0, 0.74), tile=440),
          path("".join(poly([(x, -96), (x + 96, 0)], False) + poly([(x + 96, -96), (x, 0)], False) for x in range(-96, 360, 12)), None, 0.14, (0, 0.76), tile=360, stroke="#5A3A68", width=1, alpha=0.6), path("".join(rect(x, -100, 4, 104) for x in range(0, 360, 90)) + rect(0, -100, 360, 4), "#4A2F5A", 0.15, (0, 0.76), tile=360), path(ALL(0), "#C8603F", 0.2, (0.5, 0.76)), path(poly([(-84, 0), (84, 0), (150, 260), (-150, 260)]), "#3F6F98", 0.21, (0.5, 0.76)), path(poly([(-84, 0), (-150, 260)], False) + poly([(84, 0), (150, 260)], False) + curve([(-116, 126), (-70, 168), (0, 180), (70, 168), (116, 126)]) + poly([(-2000, 2), (2000, 2)], False), None, 0.22, (0.5, 0.76), stroke="#FFF3E0", width=4),
          *art(A, (0, 0), 0.24, [(rect(-7, 10, 14, 242), "#4A3A58"), (rect(-7, 10, 5, 242), "#6A5878"), (poly([(-7, 60), (7, 60), (40, 0), (-40, 0)]), "#4A3A58")]), *art(A, (0, 0), 0.3, [(poly(rounded(-112, -142, 224, 150, 8)), "#F7F3EE"), (poly(rounded(-104, -134, 208, 134, 4)), "#FFFFFF"), (hollow([(-42, -84), (42, -84), (42, -14), (-42, -14)], [(-36, -78), (36, -78), (36, -20), (-36, -20)]) + hollow([(-104, -134), (104, -134), (104, 0), (-104, 0)], [(-99, -129), (99, -129), (99, -5), (-99, -5)]), "#E8503F"), (rect(-13, -8, 26, 14), "#B83A2F")]),
          path(curve([(-48, 4), (-30, -5), (0, -8), (30, -5), (48, 4)]), None, 0.35, A, stroke="#B83A2F", width=6), *ball(0.42, 0.82, 0.4), path(net, None, 0.45, A, stroke="#FFFFFF", width=2.2, moves=swish), path(curve([(-48, 4), (-30, 13), (0, 16), (30, 13), (48, 4)]), None, 0.46, A, stroke="#E8503F", width=6), *ball(0, 0.42, 0.6)]
write(__file__, layers, ["#4A3F88", "#E0708A", "#FFB86F"], [0, 0.38, 0.66], L, still=2.02)
