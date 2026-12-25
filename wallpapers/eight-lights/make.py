"""Writes live.json: nine candles that light one after another, and a spinning top. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.66)
GOLD, DEEP = "#E8B84B", "#A87A2F"
xs = [-140, -105, -70, -35, 0, 35, 70, 105, 140]
arms = "".join(curve([(-x, -118), (-x * 0.98, -70), (-x * 0.62, -36), (0, -22 - (140 - x) * 0.08)]) + curve([(x, -118), (x * 0.98, -70), (x * 0.62, -36), (0, -22 - (140 - x) * 0.08)]) for x in (35, 70, 105, 140))
def flame(i, x):
    """The one in the middle always burns and lights the others, the newest first, from the left."""
    y = -218 if i == 4 else -182
    order = [k for k in (0, 1, 2, 3, 5, 6, 7, 8)]
    on = [] if i == 4 else [move("alpha", L, (0, 0), ((t := 0.06 + order.index(i) * 0.085), 0), (t + 0.02, 1), (0.93, 1), (0.98, 0), (1, 0))]
    dance = [move("scale", 1.5, 1, 1.12, 0.94, 1.07, 1, phase=i * 0.17), move("turn", 3, -4, 4, -4, phase=i * 0.21)]
    return [path(oval(0, 0, 52), "#FFC46B", 0.3, A, (x, y), alpha=0.13, moves=on), path(curve([(0, -22), (8, -5), (0, 6), (-8, -5)], True), "#FFB03F", 0.55, A, (x, y), moves=dance + on), path(curve([(0, -12), (4, -2), (0, 4), (-4, -2)], True), "#FFF6D0", 0.56, A, (x, y), moves=dance + on)]
face = lambda k: [poly([(-20 * k, -20), (20 * k, -20), (20 * k, 12), (0, 34), (-20 * k, 12)])]
spin = [math.cos(math.pi * i / 6) for i in range(6)]
top = []
way = [move("x", 24, -34, 40, -20, 30, -34), move("turn", 1.5, -5, 5, -5)]
for i, (f, k) in enumerate(zip(flick(6, 1.0, 0.03), spin)):
    a, b = abs(math.cos(math.pi * i / 6)) * 22 + 1.5, abs(math.sin(math.pi * i / 6)) * 22 + 1.5
    m = way + [f]
    left = -(a + b) / 2
    top += [path(poly([(left, -20), (left + a, -20), (left + a, 10), (0, 32), (left, 10)]), "#4F8AE0", 0.75, A, (96, 126), moves=m), path(poly([(left + a, -20), (left + a + b, -20), (left + a + b, 10), (0, 32), (left + a, 10)]), "#2F5FB0", 0.75, A, (96, 126), moves=m)]
snow = [[(oval(0, 0, 2), "#DCE8FF")]]
pane = rounded(-118, -430, 236, 180, 10)
layers = [
    path("".join(poly([(x, y - 14), (x + 12, y + 7), (x - 12, y + 7)]) + poly([(x, y + 14), (x + 12, y - 7), (x - 12, y - 7)]) for x, y in [(30 + 60 * (i % 6) + 30 * (j % 2), 30 + 60 * j) for j in range(16) for i in range(6)]), None, 0.02, (0, 0), stroke="#2F4F8F", width=1.2, tile=360, alpha=0.7),
    path(rect(-2000, 0, 4000, 1200), "#6B4A3A", 0.2, (0.5, 0.75)), path(rect(-2000, 0, 4000, 9), "#9A6F50", 0.2, (0.5, 0.75)), path(rect(-150, 0, 300, 1000), "#DCE6F8", 0.22, (0.5, 0.75)), path("".join(rect(x, 0, 6, 1000) for x in (-138, -126, 120, 132)), "#4F8AE0", 0.22, (0.5, 0.75)),
    path(oval(0, 72, 74, 11), "#4A3A4A", 0.25, A, alpha=0.35), *[flame(i, x)[k] for k in (0,) for i, x in enumerate(xs)],
    path(arms, None, 0.4, A, stroke=DEEP, width=9), path(arms, None, 0.4, A, (0, -1), stroke=GOLD, width=5), path(rect(-5, -150, 10, 200) + oval(0, -84, 11) + oval(0, -20, 13) + oval(0, 20, 11) + poly([(-56, 70), (-40, 54), (-12, 44), (12, 44), (40, 54), (56, 70)]) + rect(-62, 66, 124, 8), GOLD, 0.45, A), path(rect(2, -140, 3, 180) + rect(-62, 70, 124, 4), DEEP, 0.45, A, alpha=0.7), path("".join(rect(x - 10, -122 - 32 * (x == 0), 20, 7) for x in xs), GOLD, 0.46, A),
    *[path("".join(rect(x - 5, (-206 if x == 0 else -170), 10, 50) for i, x in enumerate(xs) if i % 2 == k), c, 0.5, A) for k, c in enumerate(("#F4F8FF", "#7FB0F2"))], *[flame(i, x)[k] for k in (1, 2) for i, x in enumerate(xs)],
    path(oval(0, 34, 34, 6), "#8FA8D0", 0.7, A, (96, 126), alpha=0.5, moves=way[:1]), path(rect(-2.5, -36, 5, 17), "#D9E6FF", 0.75, A, (96, 126), moves=way), *top,
    *[l for x, y in ((-104, 146), (-70, 158), (-126, 164)) for l in [path(oval(x, y, 12, 8), DEEP, 0.7, A), path(oval(x, y - 2, 12, 8), "#F7D26B", 0.7, A)]]]
write(__file__, layers, ["#16264F", "#223C78", "#2F4F8F"], [0, 0.5, 0.75], L, still=22)
