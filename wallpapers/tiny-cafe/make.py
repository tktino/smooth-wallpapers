"""Writes live.json: a little café while it rains outside. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 12
r = Room(floor="#B8805A", left="#7A4A4A", right="#8F5A55", edge="#F2DCC4")
for i in range(1, 8):
    r.quad([(0, i, 0), (8, i, 0), (8, i + 0.06, 0), (0, i + 0.06, 0)], "#9A6746")
# the window with rain, by the seats
r.left(3.6, 1.7, 3.9, 3.3, "#F2DCC4"); r.left(3.8, 1.9, 3.5, 2.9, "#4F6F8F"); r.left(3.8, 1.9, 1.0, 1.7, "#3F5A78"); r.left(5.1, 1.9, 0.8, 2.3, "#456480"); r.left(6.2, 1.9, 1.1, 1.4, "#3F5A78")
r.left(5.3, 3.2, 0.25, 0.3, "#FFD98A"); r.left(4.1, 2.8, 0.25, 0.3, "#FFD98A")
for i in range(5):
    y = 4.0 + i * 0.72
    r.quad([(0, y, 4.3), (0, y + 0.05, 4.3), (0, y + 0.05, 4.75), (0, y, 4.75)], "#C4DCF0", [move("y", 1.5, (0, 0), (1, 46), phase=i * 0.37, ease="line"), move("alpha", 1.5, (0, 0), (0.1, 0.9), (0.9, 0.9), (1, 0), phase=i * 0.37)])
r.left(5.5, 1.9, 0.12, 2.9, "#F2DCC4")
# the board, shelves with cups, the counter with the machine
r.right(0.7, 3.2, 2.0, 2.2, "#D9A66B"); r.right(0.85, 3.35, 1.7, 1.9, "#2F4A44"); r.right(1.1, 4.8, 1.2, 0.12, "#F2EAD8"); r.right(1.1, 4.4, 0.8, 0.1, "#C9D8C8"); r.right(1.1, 4.1, 1.0, 0.1, "#C9D8C8"); r.right(1.1, 3.8, 0.7, 0.1, "#FFC4A0")
r.box(3.4, 0, 3.6, 4.2, 0.7, 0.16, "#D9A66B"); r.box(3.4, 0, 4.9, 4.2, 0.7, 0.16, "#D9A66B")
for i, c in enumerate(("#FFFFFF", "#F2A08F", "#8FC8B8", "#FFFFFF", "#FFD98A", "#F2A08F")):
    r.pole(3.8 + i * 0.65, 0.35, 3.76, 0.22, 0.4, c); r.pole(3.8 + i * 0.65, 0.35, 5.06, 0.2, 0.6 if i % 2 else 0.45, ("#A8704A", "#6FA88F", "#F2DCC4")[i % 3])
r.box(2.6, 1.9, 0, 5.3, 1.2, 2.1, "#D98F6B"); r.box(2.5, 1.8, 2.1, 5.45, 1.4, 0.18, "#F7E3C8")
for i in range(6):
    r.right(2.8 + i * 0.86, 0.25, 0.66, 1.6, "#E8A884", 3.11)
r.box(3.0, 2.0, 2.28, 1.5, 0.9, 1.2, "#C9D3DD"); r.right(3.2, 2.5, 1.1, 0.5, "#4A5470", 2.91); r.box(3.2, 2.9, 2.28, 0.4, 0.3, 0.12, "#8F9AB0"); r.pole(3.75, 2.75, 2.3, 0.15, 0.25, "#FFFFFF"); r.steam(3.75, 2.75, 2.7, 3, 3, 3, 30)
r.box(5.2, 2.05, 2.28, 1.7, 0.85, 0.12, "#FFFFFF"); r.add(oval(*r.p(5.6, 2.5, 2.55), 6, 5), "#E8A85E"); r.add(oval(*r.p(6.05, 2.5, 2.55), 6, 5), "#C97A4A"); r.add(oval(*r.p(6.5, 2.5, 2.55), 6, 5), "#F2A6B8"); r.quad([(5.2, 2.9, 2.4), (6.9, 2.9, 2.4), (6.9, 2.9, 3.1), (5.2, 2.9, 3.1)], "#E8F4FF", alpha=0.35)
r.pole(7.45, 2.5, 2.28, 0.2, 0.4, "#6FA88F"); r.add(oval(*r.p(7.45, 2.5, 3.0), 6, 7), "#F2A6B8")
bear = [".xx....xx.", ".xxxxxxxx.", ".xkxxxxkx.", ".xxxwwxxx.", ".xxwkkwxx.", "..xxxxxx..", ".ggggggggg", "xggggggggx", "xggggggggx"]
r_blink = [*bear[:2], ".xxxxxxxx.", *bear[3:]]
# the bear behind the counter comes out a little higher than the counter
r2 = [(bear, [(0, 1), (0.9, 0), (0.95, 1), (1, 1)]), (r_blink, [(0, 0), (0.9, 1), (0.95, 0), (1, 0)])]
at = next(i for i, l in enumerate(r.out) if l.get("fill") == r.shade("#D98F6B", 0.88))
for rows, k in r2:
    r.sprite(rows, {"x": "#A8704A", "k": "#3A2430", "w": "#F2DCC4", "g": "#6FA88F"}, 3.2, 4.95, 1.75, 2.15, [move("alpha", 4, *k, ease="step"), move("y", 2, 0, -1.6, 0)])
    l = r.out.pop(); l["depth"] = r.out[at]["depth"]; r.out.insert(at, l); at += 1
# seats by the window
r.disc(3.0, 6.0, 1.7, "#C8645A"); r.disc(3.0, 6.0, 1.4, "#D97F70")
r.box(0.3, 4.6, 0, 1.0, 1.0, 0.8, "#6FA88F"); r.box(0.3, 4.6, 0.8, 0.25, 1.0, 1.1, "#7FBCA0"); r.pole(2.5, 6.0, 0, 0.15, 1.5, "#6B4236"); r.pole(2.5, 6.0, 1.5, 0.9, 0.14, "#D9A66B", "#F2C48F"); r.pole(2.3, 5.8, 1.64, 0.2, 0.3, "#FFFFFF", "#7A4A3A"); r.steam(2.3, 5.8, 2.1, 3, 2, 2.6, 20); r.box(2.6, 6.1, 1.64, 0.6, 0.4, 0.08, "#5F8FC8"); r.box(4.2, 6.2, 0, 1.0, 1.0, 0.8, "#6FA88F"); r.box(4.95, 6.2, 0.8, 0.25, 1.0, 1.1, "#7FBCA0")
for x, y in ((3.4, 4.4), (6.2, 4.6)):
    X, Y = r.p(x, y, 4.6); r.add(rect(X - 0.7, Y - 60, 1.4, 60), "#4A2F2F", alpha=0.7); r.add(poly([(X - 9, Y + 7), (X - 4, Y - 4), (X + 4, Y - 4), (X + 9, Y + 7)]), "#E8B45E"); r.shine(x, y, 4.2, 24, "#FFD98A", 0.16, [move("scale", 3, 1, 1.06, 1)])
back = [path(stream_, "#6F8FB0", 0.03, (0, 0), tile=420, alpha=0.5, moves=[move("y", 1.5, -250, 0, ease="line")]) for stream_ in ["".join(rect(x, y + k * 250, 1.6, 20) for k in range(5) for x, y in [(random.Random(i).uniform(0, 418), random.Random(i + 99).uniform(0, 250)) for i in range(26)])]]
write(__file__, back + r.layers(), ["#2F4258", "#3F5870", "#54708A"], [0, 0.5, 1], L, still=1)
