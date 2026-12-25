"""Writes live.json: a little kitchen where something is always cooking. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 12
r = Room(floor="#E8D2B0", left="#A8D8C0", right="#C4E8D2", edge="#FFFFFF")
for x in range(8):
    for y in range(8):
        if (x + y) % 2:
            r.rug(x, y, 1, 1, "#F7E8CC")
r.right(0.6, 2.9, 2.6, 2.5, "#FFFFFF"); r.right(0.75, 3.05, 2.3, 2.2, "#9ADCF5"); r.add(oval(*r.p(2.5, 0, 4.7), 6), "#FFF0A8"); r.right(0.75, 3.05, 2.3, 0.5, "#8FD08A"); r.right(1.85, 3.05, 0.1, 2.2, "#FFFFFF"); r.right(0.4, 2.7, 3.0, 0.2, "#FFFFFF")
r.right(0.5, 5.1, 2.8, 0.5, "#FF8F8F"); r.right(0.8, 5.1, 0.35, 0.5, "#FFFFFF"); r.right(1.6, 5.1, 0.35, 0.5, "#FFFFFF"); r.right(2.4, 5.1, 0.35, 0.5, "#FFFFFF")
# shelves with jars and plates
r.box(0, 1.2, 3.6, 0.7, 4.6, 0.18, "#D9A66B"); r.box(0, 1.2, 4.9, 0.7, 4.6, 0.18, "#D9A66B")
for y, c, h in ((1.5, "#FF8F8F", 0.7), (2.1, "#FFD070", 0.6), (2.7, "#8FC8F0", 0.75), (4.4, "#FFFFFF", 0.5), (5.0, "#FFB08F", 0.65)):
    r.pole(0.35, y, 3.78, 0.22, h, c, "#FFFFFF")
for y, c in ((1.6, "#FFFFFF"), (2.3, "#8FC8F0"), (3.0, "#FFFFFF"), (4.6, "#8FD08A")):
    r.pole(0.35, y, 5.08, 0.24, 0.45, c)
# along the left wall: fridge, counter with a sink. Along the right wall: stove and counter
r.box(0.1, 0.1, 0, 1.6, 1.5, 0.01, "#E8D2B0")
r.box(3.4, 0.1, 0, 1.7, 1.6, 2.0, "#FFFFFF"); r.right(3.6, 0.35, 1.3, 1.0, "#4A5470", 1.71); r.right(3.75, 0.5, 1.0, 0.7, "#FF9A4B", 1.72, moves=[move("alpha", 1.5, 1, 0.7, 0.95, 0.75, 1)])
r.box(3.4, 0.1, 2.0, 1.7, 1.6, 0.08, "#4A5470")
r.box(5.1, 0.1, 0, 2.8, 1.6, 2.0, "#FF9F8F"); r.box(5.1, 0.1, 2.0, 2.8, 1.65, 0.16, "#FFF6EA"); r.right(5.3, 0.4, 1.1, 1.3, "#FFB8A8", 1.71); r.right(6.6, 0.4, 1.1, 1.3, "#FFB8A8", 1.71)
r.box(1.7, 0.1, 0, 1.7, 1.6, 2.0, "#FF9F8F"); r.box(1.7, 0.1, 2.0, 1.7, 1.65, 0.16, "#FFF6EA"); r.box(0.1, 0.1, 0, 1.6, 1.7, 4.0, "#8FD0D8"); r.right(0.1, 2.4, 1.6, 0.08, "#5FA8B4", 1.81); r.right(1.4, 2.7, 0.12, 0.8, "#FFFFFF", 1.82); r.right(1.4, 1.3, 0.12, 0.8, "#FFFFFF", 1.82); r.right(0.4, 3.0, 0.4, 0.4, "#FFD070", 1.82)
lid = [move("y", 0.75, (0, 0), (0.3, -4), (0.6, 0), (0.8, -2), (1, 0)), move("turn", 1.5, -5, 5, -5)]
r.pole(4.25, 0.95, 2.1, 0.55, 0.75, "#E8483F", "#7A2A2A"); X, Y = r.p(4.25, 0.95, 2.9); r.add(oval(0, 0, 14, 7) + rect(-3, -10, 6, 6), "#FF7A6B", lid, off=(X, Y)); r.steam(4.25, 0.95, 3.2, 4, 4, 6, 60)
r.pole(5.8, 0.9, 2.16, 0.3, 0.5, "#8FC8F0"); r.box(6.6, 0.5, 2.16, 0.9, 0.7, 0.1, "#D9A66B"); r.add(oval(*r.p(6.9, 0.8, 2.4), 6, 5), "#FFC46B"); r.add(oval(*r.p(7.3, 0.95, 2.4), 5, 4.5), "#E8483F")
r.box(0.1, 1.8, 0, 1.6, 4.2, 2.0, "#FF9F8F"); r.box(0.1, 1.8, 2.0, 1.65, 4.2, 0.16, "#FFF6EA"); r.rug(0.4, 2.4, 0.95, 1.5, "#9AB0C0", 2.17); r.box(0.2, 3.0, 2.16, 0.12, 0.2, 0.8, "#C9D3DD"); r.box(0.2, 3.0, 2.9, 0.6, 0.2, 0.12, "#C9D3DD")
r.add(oval(0, 0, 1.6, 2.6), "#7FD0F5", [move("y", 1.5, (0, 0), (0.6, 14), (1, 14)), move("alpha", 1.5, (0, 1), (0.6, 0), (1, 0))], off=r.p(0.75, 3.1, 2.8))
r.pole(0.8, 5.0, 2.16, 0.3, 0.45, "#FFFFFF"); r.add(oval(*r.p(0.8, 5.0, 3.1), 9, 8) + oval(*r.p(0.6, 5.2, 3.4), 6, 6), "#6FBF6A"); r.add("".join(oval(*r.p(0.8 + a, 5.0 + b, 3.2 + c), 2) for a, b, c in ((0.2, 0.1, 0), (-0.2, 0.2, 0.3), (0.1, -0.2, 0.4))), "#E8483F")
# the table with breakfast and two stools
r.disc(4.9, 5.0, 2.1, "#FFC9B0"); r.disc(4.9, 5.0, 1.8, "#FFDCC8")
r.pole(3.4, 5.2, 0, 0.45, 0.9, "#8FC8F0", "#FFFFFF"); r.pole(4.9, 5.0, 0, 0.25, 1.4, "#C98A5E"); r.pole(4.9, 5.0, 1.4, 1.25, 0.18, "#E8B47E", "#F5CC9A"); r.disc(4.6, 4.8, 0.45, "#FFFFFF", 1.6); r.add(oval(*r.p(4.6, 4.8, 1.72), 6, 4), "#FFD070"); r.pole(5.5, 5.3, 1.58, 0.2, 0.35, "#FF8F8F", "#7A4A3A"); r.steam(5.5, 5.3, 2.1, 3, 2, 2.6, 20); r.pole(6.3, 5.6, 0, 0.45, 0.9, "#8FC8F0", "#FFFFFF")
# a mouse looks out of its hole
r.quad([(1.71, 4.4, 0), (1.71, 5.2, 0), (1.71, 5.2, 0.6), (1.71, 4.8, 0.85), (1.71, 4.4, 0.6)], "#4A3040"); r.sprite(["x..x", "xxxx", "kxxk", ".pp."], {"x": "#C9C2D0", "k": "#2A2030", "p": "#F2A6B8"}, 2.1, 1.75, 4.8, 0.0, [move("x", 12, (0, 0), (0.5, 0), (0.56, 9), (0.8, 9), (0.84, 0), (1, 0)), move("alpha", 12, (0, 0), (0.5, 0), (0.53, 1), (0.81, 1), (0.84, 0), (1, 0))])
back = [path("".join(oval(x, y, 10) for y in range(20, 1000, 80) for x in (30, 120, 210, 300)) + "".join(oval(x, y, 10) for y in range(60, 1000, 80) for x in (75, 165, 255, 345)), "#FFE3C8", 0.02, (0, 0), tile=360), path(oval(0, 0, 190, 60), "#F2C6A8", 0.05, (0.5, 0.52), (0, 160), alpha=0.6)]
write(__file__, back + r.layers(), ["#FFF1DC", "#FFEBD2", "#FFE0C4"], [0, 0.5, 1], L, still=1)
