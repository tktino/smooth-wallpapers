"""Writes live.json: a mouse with a lantern in an old dungeon. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, C, A, q = 24, 4, (0.5, 0.52), random.Random(7)
g = Grid(84, 112)
for y in range(0, 112, 14):
    for x in range(0, 84, 14):
        c = q.choice("aab")
        g.box(x, y, 14, 14, c); g.box(x, y, 14, 1, "c"); g.box(x, y, 1, 14, "c")
        if q.random() < 0.35:
            a, b = x + q.randint(3, 9), y + q.randint(3, 9)
            g.box(a, b, 3, 1, "c"); g.box(a + 2, b + 1, 1, 2, "c")
        if q.random() < 0.2:
            g.box(x + q.randint(2, 9), y + q.randint(2, 9), 2, 2, "m")
g.box(0, 0, 84, 22, "w"); g.box(0, 0, 84, 5, "t"); g.box(0, 5, 84, 1, "T")
for y in range(6, 22, 5):
    g.box(0, y + 4, 84, 1, "W")
    for x in range((y // 5 % 2) * 6, 84, 12):
        g.box(x, y, 1, 4, "W")
g.box(0, 22, 84, 2, "s"); g.box(0, 0, 5, 112, "t"); g.box(79, 0, 5, 112, "t"); g.box(5, 22, 1, 90, "T"); g.box(78, 22, 1, 90, "T"); g.box(0, 106, 84, 6, "t"); g.box(5, 106, 74, 1, "T")
g.box(34, 6, 16, 16, "k"); g.disc(41.5, 8, 7.4, 4, "k")
for i in range(4):
    g.box(35, 9 + i * 4, 14, 2, "s")
for x, y in ((20, 48), (56, 48), (20, 80), (56, 80)):
    g.box(x, y - 8, 9, 16, "w"); g.box(x, y - 10, 9, 4, "t"); g.box(x, y - 6, 9, 1, "T"); g.box(x + 4, y - 4, 1, 12, "W"); g.box(x, y + 8, 9, 2, "s")
COL = {"a": "#3E4468", "b": "#474E76", "c": "#333858", "m": "#4F7A5E", "w": "#5E6490", "W": "#474C74", "t": "#23264A", "T": "#7F88B8", "s": "#282B4A", "k": "#12142C"}
torch = lambda x, y, p: glow("#FF9A4B", 74, 0.08, 5, 0.3, A, (x, y), [move("scale", 1, 1, 1.08, 0.96, 1.04, 1, phase=p)], near=0.25) + [pixels(["..x..", ".xxx.", ".xxx."], {"x": "#8A5A3A"}, C, 0.3, A, (x, y + 12))] + frames([["..r..", ".ror.", ".oyo.", "oyyyo", ".oyo."], [".r...", ".rr..", ".oyor", "oyyyo", ".oyo."], ["...r.", ".rrr.", "royo.", "oyyyo", ".oyo."]], {"r": "#F2545B", "o": "#FF9A4B", "y": "#FFF0A8"}, C, 0.5, 0.31, A, (x, y), phase=p)
# The way around the pillars, in units, with the way it looks at each side
way = [(-122, -44), (0, -44), (0, 84), (122, 84), (122, 168), (0, 168), (0, 84), (-122, 84), (-122, -44)]
far = [math.dist(a, b) for a, b in zip(way, way[1:])]
time = [sum(far[:i]) / sum(far) for i in range(len(way))]
walk = [move("x", L, *[(t, p[0]) for t, p in zip(time, way)], ease="line"), move("y", L, *[(t, p[1]) for t, p in zip(time, way)], ease="line")]
mouse = ["pp...pp...", "ggggggg...", "gkggkgg...", "gggpggg.y.", ".bbbbb.yYy", "gbbbbbg.y.", ".bbbbb....", ".g...g...."]
step = mouse[:7] + ["..g.g....."]
flip = lambda r: [v[::-1] for v in r]
left = [i for i in range(8) if way[i + 1][0] < way[i][0]]
def look(on):
    ks = [(0, on(0))] + [(time[i], on(i)) for i in range(1, 8)] + [(1, on(7))]
    return move("alpha", L, *[(t, 1 if v else 0) for t, v in ks], ease="step")
MOUSE = {"g": "#C9CEDD", "k": "#1B1D33", "p": "#F2A6B8", "b": "#4F8AD9", "y": "#FFD66B", "Y": "#FFFBE0"}
slime = [["..xxxx..", ".xwxxxx.", "xxkxxkxx", "xxxxxxxx", "xxxxxxxx"], ["........", "..xxxx..", ".xwxxxx.", "xxkxxkxx", "xxxxxxxx"]]
chest = ["yyyyyyyyyy", "bbbbbbbbbb", "ybbbbbbbby", "yyyywwyyyy", "bbbbyybbbb", "bbbbbbbbbb", "yyyyyyyyyy"]
layers = [
    path(rect(-2000, -2000, 4000, 4000), "#181A36", 0, A), pixels(g.rows, COL, C, 0.1, A), *torch(-104, -170, 0), *torch(104, -170, 0.5),
    pixels(chest, {"y": "#F2C04B", "b": "#8A4E34", "w": "#FFF6C8"}, C, 0.35, A, (0, -128)), *[pixels(["..x..", "..x..", "xxxxx", "..x..", "..x.."], {"x": "#FFFFFF"}, 2.5, 0.36, A, (x, y), moves=[move("scale", 3, (0, 0), (0.1, 1), (0.2, 0), (1, 0), phase=p), move("alpha", 3, (0, 0), (0.05, 1), (0.2, 0), (1, 0), phase=p)]) for x, y, p in ((-14, -146, 0), (16, -134, 0.35), (4, -156, 0.7))],
    *frames(slime, {"x": "#6FE08A", "w": "#E0FFE8", "k": "#1B3A2A"}, C, 1, 0.4, A, (122, 6), (0.5, 1), [move("y", 6, 0, -22, 0)]), *frames(slime, {"x": "#B48CFF", "w": "#F4E8FF", "k": "#2A1B4A"}, C, 1.5, 0.4, A, (-122, 178), (0.5, 1), [move("x", 8, 0, 40, 0)]),
    *glow("#FFD98A", 92, 0.09, 6, 0.5, A, (0, -8), walk + [move("scale", 1.5, 1, 1.05, 1)], near=0.2),
    *[pixels(r, MOUSE, C, 0.6, A, (0, 0), (0.5, 1), moves=walk + [look((lambda i: i in left) if fl else (lambda i: i not in left)), move("alpha", 0.5, *k, ease="step")]) for fl in (0, 1) for r, k in ((flip(mouse) if fl else mouse, [(0, 1), (0.5, 0), (1, 0)]), (flip(step) if fl else step, [(0, 0), (0.5, 1), (1, 1)]))],
    *[pixels([".xx.xx.", "xwxxxxx", "xxxxxxx", ".xxxxx.", "..xxx..", "...x..."], {"x": c, "w": "#FFFFFF"}, 3.4, 0.7, A, (-136 + 28 * i, 250)) for i, c in enumerate(("#F2545B", "#F2545B", "#F2545B", "#4A3A5E"))], pixels([".yy.", "yYyy", "yYyy", ".yy."], {"y": "#F2C04B", "Y": "#FFF6C8"}, 4, 0.7, A, (136, 250))]
write(__file__, layers, ["#181A36", "#181A36"], [0, 1], L, fps=24, still=3)
