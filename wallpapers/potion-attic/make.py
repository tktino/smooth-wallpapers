"""Writes live.json: a little attic of a wizard, with a cauldron that bubbles. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 16
r = Room(floor="#6B4A5E", left="#3A3560", right="#4A4478", edge="#8A6A8F")
for i in range(1, 8):
    r.quad([(i, 0, 0), (i + 0.06, 0, 0), (i + 0.06, 8, 0), (i, 8, 0)], "#5A3C50")
r.add(poly(around(*r.p(4.0, 0, 4.4), 23, 27, 20)), "#8A6A8F"); r.add(poly(around(*r.p(4.0, 0, 4.4), 19, 23, 20)), "#1A2050"); X, Y = r.p(4.0, 0, 4.4)
r.add(oval(X + 3, Y - 4, 8), "#FFF0B8"); r.add(oval(X + 7, Y - 6, 7), "#1A2050"); r.add(rect(X - 1, Y - 23, 2, 46) + rect(X - 19, Y - 1, 38, 2), "#8A6A8F")
r.right(6.0, 2.8, 1.5, 2.2, "#E8D2A8"); r.right(6.2, 4.4, 1.1, 0.12, "#8A5A5A"); r.right(6.2, 4.0, 0.8, 0.1, "#B88A7A"); r.right(6.2, 3.7, 1.0, 0.1, "#B88A7A"); r.add(poly(around(*r.p(6.75, 0, 3.25), 5, 5, 60), True), "#C8483F")
# a wall of books on the left
r.box(0.1, 0.4, 0, 1.0, 4.2, 5.4, "#7A4E3A"); q = random.Random(4)
for z in (0.3, 1.55, 2.8, 4.05):
    r.left(0.6, z, 3.8, 1.05, "#3A2230", 1.11); y = 0.7
    while y < 4.1:
        w = q.choice((0.18, 0.24, 0.3)); h = q.uniform(0.65, 0.98)
        if q.random() < 0.12:
            y += 0.4
        r.left(y, z, w, h, q.choice(("#C8483F", "#E8A84B", "#4F9A8F", "#6F62C8", "#D9C9B0", "#B85A8F")), 1.12); y += w + 0.03
r.disc(4.6, 4.6, 2.5, "#8F5FC8", alpha=0.35); r.add(poly(around(*r.p(4.6, 4.6), 52, 30, 12)), None, stroke="#C8A8FF", width=1.4, moves=[move("alpha", 4, 0.3, 1, 0.3)]); r.add("".join(oval(*r.p(4.6 + 2.05 * math.cos(k * 0.5236), 4.6 + 2.05 * math.sin(k * 0.5236)), 2.2, 1.4) for k in range(12)), "#E0C8FF", [move("alpha", 4, 1, 0.3, 1)])
# the table with bottles and a crystal ball
r.box(5.2, 0.3, 0, 0.25, 0.25, 1.7, "#7A4E3A"); r.box(7.5, 0.3, 0, 0.25, 0.25, 1.7, "#7A4E3A"); r.box(5.0, 0.2, 1.7, 2.9, 1.5, 0.2, "#A8704A"); r.box(5.2, 1.4, 0, 0.25, 0.25, 1.7, "#7A4E3A"); r.box(7.5, 1.4, 0, 0.25, 0.25, 1.7, "#7A4E3A")
for x, y, c, h in ((5.4, 0.6, "#5FE0A8", 0.7), (5.9, 0.5, "#FF7FB0", 0.9), (6.3, 0.9, "#FFC95E", 0.5)):
    r.pole(x, y, 1.9, 0.2, h, c); r.pole(x, y, 1.9 + h, 0.09, 0.2, "#D9C9B0")
r.pole(7.2, 0.9, 1.9, 0.26, 0.2, "#E8A84B"); X, Y = r.p(7.2, 0.9, 2.55); r.add(oval(X, Y, 11), "#8FB0FF"); r.add(oval(X - 3, Y - 4, 4), "#FFFFFF", [move("alpha", 4, 0.4, 1, 0.4)]); r.shine(7.2, 0.9, 2.55, 26, "#A8C0FF", 0.18, [move("scale", 4, 1, 1.15, 1)])
# the owl on the shelf turns and blinks
owl = [".xx..xx.", "xxxxxxxx", "xyyxxyyx", "xykxxkyx", "xxxooxxx", "xwxwxwxx", "xxwxwxwx", ".xxxxxx."]
for rows, k in ((owl, [(0, 1), (0.45, 0), (0.48, 1), (0.8, 0), (0.83, 1), (1, 1)]), ([*owl[:2], "xxxxxxxx", "xkkxxkkx", *owl[4:]], [(0, 0), (0.45, 1), (0.48, 0), (0.8, 1), (0.83, 0), (1, 0)])):
    r.sprite(rows, {"x": "#B88A6A", "y": "#FFE07A", "k": "#2A2030", "o": "#FF9A4B", "w": "#F2DCC0"}, 2.6, 0.6, 2.4, 5.4, [move("alpha", 8, *k, ease="step")])
# the cauldron on its fire
for k, h in enumerate((9, 13)):
    r.add("".join(curve([(x, -h - d), (x + 5, -3), (x, 3), (x - 5, -3)], True) for x, d in ((-14, 0), (-5, 4), (5, 1), (14, 3))), ("#FF7A3F", "#FFD05E")[k], [flick(2, 0.5)[k]], off=r.p(4.6, 4.6, 0.1))
r.shine(4.6, 4.6, 0.6, 60, "#FF9A4B", 0.12, [move("scale", 1, 1, 1.07, 0.97, 1)])
X, Y = r.p(4.6, 4.6, 0.55); r.add(curve([(X - 26, Y - 26), (X - 32, Y - 8), (X - 18, Y + 10), (X + 18, Y + 10), (X + 32, Y - 8), (X + 26, Y - 26)]) + "Z", "#2A2740"); r.add(curve([(X + 6, Y + 10), (X + 18, Y + 10), (X + 32, Y - 8), (X + 26, Y - 26), (X + 18, Y - 26), (X + 20, Y - 6)], True), "#1D1A30"); r.add(oval(X, Y - 27, 29, 12), "#45406A"); r.add(oval(X, Y - 27, 24, 9), "#4FD88A")
for i in range(5):
    r.add(oval(0, 0, 4.4), "#A8FFC8", [move("scale", 2, (0, 0), (0.7, 1), (0.8, 1.5), (1, 1.5), phase=i / 5), move("alpha", 2, (0, 1), (0.7, 1), (0.8, 0), (1, 0), phase=i / 5)], off=(X + (-13, 9, -3, 15, 2)[i], Y - 27 + (0, -3, 4, 2, -5)[i]))
for i in range(5):
    r.add(oval(0, 0, 5), ("#5FF0A0", "#A8FFC8")[i % 2], [move("y", 4, 0, -110, phase=i / 5, ease="line"), move("x", 4, 0, 9, -8, 10, phase=i / 5), move("scale", 4, 0.4, 1.5, phase=i / 5), move("alpha", 4, (0, 0), (0.15, 0.6), (1, 0), phase=i / 5)], off=(X, Y - 32))
r.box(1.4, 6.0, 0, 1.6, 1.4, 0.9, "#8A5A3A"); r.box(1.4, 6.0, 0.9, 1.6, 1.4, 0.35, "#A8704A"); r.add(oval(*r.p(3.0, 6.7, 0.9), 2.6), "#FFD05E"); r.pole(6.9, 6.6, 0, 0.35, 0.5, "#E8D2A8"); r.pole(6.9, 6.6, 0.5, 0.12, 0.6, "#FFF6E0"); r.add(curve([(0, -9), (3, -3), (0, 1), (-3, -3)], True), "#FFD05E", [move("scale", 1, 1, 1.2, 0.9, 1)], off=r.p(6.9, 6.6, 1.15))
# a broom that floats by itself
X, Y = r.p(7.2, 4.0, 2.2); r.add(poly([(-26, 3), (12, -9), (13, -6), (-25, 6)]), "#A8704A", [move("y", 4, 0, -7, 0), move("turn", 8, -4, 4, -4)], off=(X, Y)); r.add(curve([(10, -10), (34, -24), (38, -8), (13, -5)], True), "#E8B45E", [move("y", 4, 0, -7, 0), move("turn", 8, -4, 4, -4)], off=(X, Y))
back = [{"kind": "scatter", "seed": 3, "count": 90, "cell": 2, "colors": ["#FFFFFF", "#C8A8FF", "#A8FFC8"], "every": [2, 8], "glow": [0.05, 0.7]}, *glow("#5F4FA8", 260, 0.07, 5, 0.03, (0.5, 0.52), near=0.4)]
write(__file__, back + r.layers(), ["#15122E", "#231C4A", "#2F2A5E"], [0, 0.5, 1], L, still=5)
