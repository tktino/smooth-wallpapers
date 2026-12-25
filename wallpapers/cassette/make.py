"""Writes live.json: a tape that plays forever. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 12, (0.5, 0.47), random.Random(3)
g = Grid(84, 54)
for y in range(54):
    e = max(0, 3 - y, y - 50)
    g.box(e, y, 84 - 2 * e, 1, "s")
g.box(1, 3, 82, 1, "h"); g.box(1, 48, 82, 2, "d")
g.box(6, 6, 72, 34, "c"); g.box(6, 6, 72, 9, "w")
for i, c in enumerate("rory"):
    g.box(6, 17 + i * 3, 72, 3, c)
g.box(6, 29, 72, 11, "b")
for y in (9, 12):
    g.box(18, y, 50 - (y == 12) * 18, 1, "k")
g.box(9, 8, 6, 5, "r"); g.box(11, 9, 2, 3, "w")
g.box(20, 19, 44, 14, "k")
for x in (3, 80):
    for y in (3, 49):
        g.dot(x, y, "h")
for y in range(43, 54):
    g.box(20 - (y - 43) // 3, y, 44 + 2 * ((y - 43) // 3), 1, "d")
for x in (26, 34, 48, 56):
    g.box(x, 47, 3, 3, "k")
INK = {"s": "#F2E3D0", "h": "#FFFFFF", "d": "#C9B39E", "c": "#FFF6E6", "w": "#FFFDF6", "r": "#F2545B", "o": "#F7924A", "y": "#F7C948", "b": "#3FA7A0", "k": "#2A2140"}
C = 3.9
hub = lambda x: [path(poly([(0, 0)] and around(0, 0, 21)), "#F8F2FF", 0.62, A, (x, -4)), path(poly([p for i in range(6) for p in ((17 * math.cos(i * 1.0472 - 0.5), 17 * math.sin(i * 1.0472 - 0.5)), (17 * math.cos(i * 1.0472 + 0.5), 17 * math.sin(i * 1.0472 + 0.5)), (10 * math.cos(i * 1.0472 + 0.36), 10 * math.sin(i * 1.0472 + 0.36)), (10 * math.cos(i * 1.0472 + 0.68), 10 * math.sin(i * 1.0472 + 0.68)))]), "#2A2140", 0.62, A, (x, -4), moves=[move("turn", 4, 0, 360, ease="line")]), path(oval(0, 0, 4), "#F2545B", 0.62, A, (x, -4)), path(rect(-1.5, -20, 3, 7), "#F2545B", 0.62, A, (x, -4), moves=[move("turn", 4, 0, 360, ease="line")])]
bars = []
for i in range(17):
    ks = [q.uniform(18, 104) * (0.55 + 0.45 * math.sin(math.pi * (i + 1) / 18)) for _ in range(12)]
    bars.append(path("".join(rect(-7, j * 9, 14, 6) for j in range(14)), ["#F2545B", "#F7924A", "#F7C948", "#5FD0B0", "#4FA8E8"][i % 5], 0.3, (0.5, 0.86), ((i - 8) * 21, 0), moves=[move("y", 6, *[-round(k / 9) * 9 for k in ks + ks[:1]])]))
note = [["..xxx", "..x.x", "..x.x", "xxx.x", "xx.xx", "...xx"], ["..x..", "..xx.", "..x.x", "..x..", "xxx..", "xx..."]]
rise = lambda i: pixels(note[i % 2], {"x": "#FFE9C4"}, 4, 0.8, A, (q.uniform(-130, 130), -120), moves=[move("y", 6, 30, -230, phase=(p := i / 6), ease="line"), move("x", 3, -12, 12, -12, phase=p), move("alpha", 6, (0, 0), (0.15, 1), (0.6, 0.8), (1, 0), phase=p)])
layers = [
    *[path(poly(around(0, 0, r)), c, 0.05, A, moves=[move("scale", 1.5, 1, 1.03, 1, phase=i * 0.12)]) for i, (r, c) in enumerate(((330, "#43265E"), (268, "#5E2F6E"), (206, "#7E3A74")))],
    *bars, path(ALL(), "#241638", 0.35, (0.5, 0.86)), path(rect(-2000, 0, 4000, 3), "#F7924A", 0.35, (0.5, 0.86)), path("".join(rect((i - 8) * 21 - 7, 12 + j * 9, 14, 5) for i in range(17) for j in range(4)), "#5E3A7A", 0.36, (0.5, 0.86), alpha=0.5, moves=[move("alpha", 1.5, 1, 0.5, 1)]),
    path(poly(rounded(-160, -98, 334, 214, 14)), "#1B1030", 0.5, A, (0, 6), alpha=0.35, moves=[move("y", 3, -2, 4, -2)]),
]
bob = move("y", 3, -3, 3, -3)
tape = [pixels(g.rows, INK, C, 0.6, A), path(oval(0, 0, 27), "#6B4A3A", 0.61, A, (-46, -4)), path(oval(0, 0, 23.5), "#6B4A3A", 0.61, A, (46, -4)), path(rect(-86, -31, 14, 54) + rect(72, -31, 14, 54), "#3FA7A0", 0.61, A, (0, 0), alpha=0.0), *hub(-46), *hub(46)]
layers += [{**t, "moves": t.get("moves", []) + [bob]} for t in tape if t.get("alpha", 1)] + [rise(i) for i in range(6)]
write(__file__, layers, ["#2A1840", "#3A1F54", "#241638"], [0, 0.5, 1], L, still=1)
