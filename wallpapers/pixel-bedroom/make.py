"""Writes live.json: a little room for playing until late. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 16
r = Room(floor="#8A6FA8", left="#4A4680", right="#5A5596", edge="#D9CFF5")
glow_ = lambda e, *k: [move("alpha", e, *k)]
# the window with the moon, posters and a shelf
r.right(1.0, 2.6, 2.6, 2.7, "#F2EAFF"); r.right(1.15, 2.75, 2.3, 2.4, "#1D2150"); r.add(oval(*r.p(2.6, 0, 4.5), 7), "#FFF0B8"); r.right(2.25, 2.75, 0.1, 2.4, "#F2EAFF")
r.sprite(["x"], {"x": "#FFFFFF"}, 2, 1.6, 0, 4.6, glow_(4, 0.2, 1, 0.2)); r.sprite(["x"], {"x": "#FFFFFF"}, 2, 1.9, 0, 3.5, glow_(4, 1, 0.2, 1))
r.right(4.4, 3.3, 1.3, 1.7, "#FF7FB0"); r.right(4.65, 3.7, 0.8, 0.8, "#FFF0B8"); r.right(6.1, 3.0, 1.4, 1.9, "#5FD0D8"); r.right(6.4, 3.4, 0.8, 1.0, "#2A3A6B")
r.left(1.0, 3.4, 3.0, 0.2, "#F2EAFF"); r.box(0, 1.0, 3.3, 0.7, 3.2, 0.18, "#C9A6E8")
for y, h, c in ((1.2, 0.9, "#FF7FB0"), (1.45, 1.1, "#FFC95E"), (1.7, 0.8, "#5FD0D8"), (1.95, 1.0, "#8FE09A"), (3.2, 0.9, "#FF9A5E"), (3.45, 0.75, "#A88AF0")):
    r.box(0.1, y, 3.48, 0.5, 0.22, h, c)
r.box(0.1, 2.5, 3.48, 0.45, 0.45, 0.35, "#F2EAFF"); r.add(oval(*r.p(0.3, 2.7, 4.1), 5, 7), "#6FCF8A")
# a string of lights
for k in range(3):
    r.add("".join(oval(*r.p(0, 0.6 + 0.8 * i, 5.9 - 0.35 * math.sin(math.pi * ((i % 3) / 3))), 2.6) for i in range(9) if i % 3 == k) + "".join(oval(*r.p(0.6 + 0.8 * i, 0, 5.9 - 0.35 * math.sin(math.pi * ((i % 3) / 3))), 2.6) for i in range(9) if i % 3 == k), ("#FFE07A", "#FF9AC8", "#8FE8FF")[k], glow_(2, 0.3, 1, 0.3) if k == 0 else [move("alpha", 2, 0.3, 1, 0.3, phase=k / 3)])
r.rug(2.6, 3.4, 4.2, 3.6, "#FF9AC8"); r.rug(2.9, 3.7, 3.6, 3.0, "#FFC4DE")
# the bed, the desk with a screen, the machine
r.box(0.1, 4.4, 0, 2.6, 3.5, 0.7, "#C9A6E8"); r.box(0.1, 4.4, 0.7, 2.6, 3.5, 0.45, "#FFFFFF"); r.box(0.1, 5.5, 0.75, 2.65, 2.4, 0.5, "#5FD0D8"); r.box(0.5, 4.5, 1.15, 1.6, 0.8, 0.3, "#FFF0F6")
r.box(3.3, 0.1, 0, 0.25, 1.5, 1.9, "#C9A6E8"); r.box(6.0, 0.1, 0, 0.25, 1.5, 1.9, "#C9A6E8"); r.box(3.1, 0.1, 1.9, 3.3, 1.6, 0.2, "#F2EAFF")
r.box(3.7, 0.3, 2.1, 2.0, 0.3, 1.5, "#2A2A4A"); r.right(3.85, 2.25, 1.7, 1.2, "#2F6FD0", 0.61)
r.quad([(3.85, 0.62, 2.25), (5.55, 0.62, 2.25), (5.55, 0.62, 2.55), (3.85, 0.62, 2.55)], "#6FD06A"); r.sprite(["xx", "xx"], {"x": "#FFE07A"}, 2.4, 4.3, 0.63, 2.55, [move("x", 4, 0, 18, 0), move("y", 1, 0, -6, 0)]); r.quad([(3.85, 0.62, 2.25), (5.55, 0.62, 2.25), (5.55, 0.62, 3.45), (3.85, 0.62, 3.45)], "#FFFFFF", [move("alpha", 1.6, 0, 0.14, 0.02, 0.1, 0)])
r.box(3.9, 0.95, 2.1, 1.4, 0.45, 0.1, "#FF9AC8"); r.box(5.7, 1.0, 2.1, 0.3, 0.3, 0.12, "#5FD0D8")
r.box(4.2, 2.1, 0, 0.9, 0.9, 1.0, "#6A5FC8"); r.box(4.2, 2.8, 1.0, 0.9, 0.2, 1.0, "#7F74E0")
r.box(6.6, 0.1, 0, 1.3, 1.5, 3.5, "#E8487F"); r.box(6.6, 0.1, 3.5, 1.3, 1.5, 0.5, "#FFC95E"); r.right(6.75, 1.9, 1.0, 1.1, "#141433", 1.61); r.box(6.6, 1.6, 1.1, 1.3, 0.5, 0.3, "#2A2A4A"); r.add(oval(*r.p(6.95, 1.85, 1.55), 2.4), "#FFE07A"); r.add(oval(*r.p(7.45, 1.85, 1.4), 2.2), "#5FD0D8")
for i, (x, c) in enumerate(((6.9, "#5FF0B0"), (7.2, "#FF9AC8"), (7.5, "#FFE07A"))):
    r.sprite(["x.x", ".x.", "x.x"], {"x": c}, 1.7, x, 1.62, 2.5, [move("y", 2, 0, -5, 0, phase=i / 3)])
r.shine(7.2, 1.7, 3.7, 26, "#FFC95E", 0.13, [move("alpha", 1, 1, 0.5, 1)])
# a cat that sleeps, wakes and looks; a pad on the rug
r.box(4.0, 5.0, 0, 0.9, 0.6, 0.18, "#F2EAFF"); r.add(oval(*r.p(4.2, 5.2, 0.22), 1.6), "#E8487F")
cat = ["x...x......", "xxxxx......", "xkxkx......", "xxpxxxxxx..", ".xxxxxxxxx.", ".xxxxxxxxxx", "..xxxxxxx.x"]
for rows, k in ((cat, [(0, 0), (0.6, 1), (0.75, 0), (1, 0)]), ([cat[0], cat[1], "xxxxx......"] + cat[3:], [(0, 1), (0.6, 0), (0.75, 1), (1, 1)])):
    r.sprite(rows, {"x": "#FFB05E", "k": "#2A2A4A", "p": "#FF7FB0"}, 2.6, 1.4, 6.8, 1.35, [move("alpha", 16, *k, ease="step"), move("scale", 4, 1, 1.03, 1)])
back = [{"kind": "scatter", "seed": 7, "count": 90, "cell": 2, "colors": ["#FFFFFF", "#FFC4DE", "#8FE8FF"], "every": [2, 8], "glow": [0.05, 0.7]}, *glow("#8A6FE8", 260, 0.07, 5, 0.03, (0.5, 0.52), near=0.4)]
write(__file__, back + r.layers(), ["#1B1740", "#2E2562", "#4A3A86"], [0, 0.5, 1], L, still=2)
