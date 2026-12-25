"""Writes live.json: a dragon that dances for the new moon year. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 16, (0.5, 0.52), random.Random(6)
GOLD, RED = "#F7C948", "#D92F2F"
spot = lambda t: (560 - 1440 * t, 74 * math.sin(2 * math.pi * (2 * t)) + 22 * math.sin(2 * math.pi * 5 * t))
def follow(back, turn=True):
    """The way of the dragon, a little later for every part behind its head."""
    p = [spot(i / 64 - back) for i in range(65)]
    m = [move("x", 8, *[v[0] for v in p], ease="line"), move("y", 8, *[v[1] for v in p], ease="line")]
    if turn:
        d = [math.degrees(math.atan2(-(spot(i / 64 - back + 0.004)[1] - spot(i / 64 - back - 0.004)[1]), 1440 * 0.008)) for i in range(65)]
        m.append(move("turn", 8, *d, ease="line"))
    return m
body = []
for i in range(13, 0, -1):
    s = 25 * (1 - (i / 16) ** 3) + 2
    m = follow(i * 0.0205)
    body.append(path(oval(0, 0, 24, s) + poly([(-10, -s + 2), (0, -s - 13), (10, -s + 2)]), RED if i % 2 else "#F2543F", 0.6, A, moves=m)); body.append(path(oval(0, s * 0.5, 18, s * 0.42) + oval(-3, -s * 0.3, 5), GOLD, 0.6, A, moves=m))
h = follow(0)
head = [path(poly([(18, -30), (44, -44), (34, -22), (58, -20), (36, -6), (58, 6), (32, 10), (40, 26), (14, 18)]), "#F28A2F", 0.65, A, moves=h), path(curve([(26, -26), (0, -34), (-24, -20), (-54, -12), (-58, 0), (-34, 4), (-22, 22), (10, 26), (28, 10)], True), RED, 0.65, A, moves=h), path(curve([(-50, 6), (-26, 12), (-12, 24), (-30, 26), (-46, 18)], True), "#A81F2F", 0.65, A, moves=h),
        path("".join(poly([(x, 3), (x + 7, 4), (x + 3, 12)]) for x in (-50, -41, -32)), "#FFFFFF", 0.66, A, moves=h), path(oval(-10, -14, 9), "#FFFFFF", 0.66, A, moves=h), path(oval(-13, -13, 4.5), "#1B1B2E", 0.66, A, moves=h + [move("alpha", 4, (0, 1), (0.5, 0), (0.54, 1), (1, 1), ease="step")]), path(curve([(-50, -6), (-76, -20), (-92, -6), (-108, -20)]) + curve([(-46, 0), (-74, 12), (-90, 26), (-106, 20)]), None, 0.66, A, stroke=GOLD, width=2.6, moves=h), path(poly([(2, -30), (-6, -56), (12, -32)]) + poly([(16, -28), (18, -54), (26, -24)]) + oval(-52, -9, 4), GOLD, 0.66, A, moves=h)]
def lantern(x, y, s, p, d):
    m = [move("turn", 4, -4, 4, -4, phase=p)]
    at = (x, 0)
    k = lambda l: [(a * s, y + b * s) for a, b in l]
    return [path(poly([(0, -60), (0, y - 24 * s)], False), None, d, at, stroke=GOLD, width=1.6, moves=m), path(curve(k([(-14, -20), (0, -23), (14, -20), (30, 0), (14, 20), (0, 23), (-14, 20), (-30, 0)]), True), RED, d, at, moves=m), path(curve(k([(0, -22), (13, 0), (0, 22), (-13, 0)]), True), "#FF7A4B", d, at, moves=m + [move("alpha", 2, 0.75, 1, 0.8, 0.95, 0.75, phase=p)]), path(rect(-12 * s, y - 26 * s, 24 * s, 6 * s) + rect(-12 * s, y + 20 * s, 24 * s, 6 * s) + rect(-1.4, y + 26 * s, 2.8, 24 * s) + rect(-4 * s, y + 40 * s, 8 * s, 20 * s), GOLD, d, at, moves=m)]
swirl = lambda x, y, s: curve([(x + s * r * math.cos(a), y + s * r * math.sin(a)) for a, r in ((3.1 + i * 0.6, 26 - i * 2.1) for i in range(11))])
cloud = "".join(swirl(x, y, s) for x, y, s in ((0, 0, 1), (46, 10, 0.7), (-40, 12, 0.6))) + poly([(-70, 28), (90, 28)], False)
layers = [
    path(oval(0, 0, 104), "#F7C948", 0.02, (0.5, 0.40), alpha=0.9), path(oval(0, 0, 92), "#FFDF7A", 0.02, (0.5, 0.40), alpha=0.9), *glow("#FFB84B", 230, 0.07, 6, 0.02, (0.5, 0.40), near=0.5),
    *[path(cloud, None, 0.05, (0, y), (70, 0), stroke="#F7A84B", width=2.6, alpha=0.55, tile=t, moves=[move("x", 16, 0, t * w, ease="line")]) for y, t, w in ((0.24, 300, 1), (0.62, 340, -1))],
    path(hills(520, [40, 90, 56, 120, 70, 100]), "#8A1F33", 0.1, (0.2, 0.80), tile=520),
    path("".join(poly([(x - 14, -56), (x, -64), (x + w, -64), (x + w + 14, -56), (x + w + 4, -52), (x - 4, -52)]) + rect(x + 4, -52, w - 8, 80) for x, w in ((20, 70), (130, 96), (262, 60), (350, 80))), "#5E1428", 0.15, (0, 0.84), tile=460), path("".join(rect(x, -40, 9, 14) for x in (36, 56, 148, 170, 192, 276, 296, 366, 388, 408)), "#FFC46B", 0.15, (0, 0.84), tile=460, moves=[move("alpha", 8, 1, 0.7, 1)]), path(ALL(26), "#5E1428", 0.15, (0, 0.84)),
    *body, *head,
    *[path("".join(rect(r * math.cos(a) - 2, r * math.sin(a) - 2, 4, 4) for a in [k * 0.52 for k in range(12)] for r in (18, 30)), c, 0.7, (x, y), moves=[move("scale", 4, (0, 0.1), (0.25, 1.3), (1, 1.4), phase=p), move("alpha", 4, (0, 0), (0.02, 1), (0.25, 0), (1, 0), phase=p)]) for x, y, p, c in ((0.2, 0.72, 0, "#FFE98A"), (0.8, 0.70, 0.3, "#FF9A6B"), (0.45, 0.76, 0.6, "#FFFFFF"), (0.66, 0.28, 0.8, "#FFE98A"))],
    *lantern(0.13, 118, 1.0, 0.1, 0.8), *lantern(0.88, 150, 1.15, 0.6, 0.85), *falling(20, (30, 44), [[(rect(-2.4, -1.2, 4.8, 2.4), GOLD)], [(rect(-1.6, -2.4, 3.2, 4.8), "#FF7A5E")]], L, 3, 0, (8, 18), (3, 5), 0.92)]
write(__file__, layers, ["#7A1230", "#B8203A", "#E8583A", "#C2303A"], [0, 0.3, 0.6, 1], L, still=3.4)
