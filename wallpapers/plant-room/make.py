"""Writes live.json: a little greenhouse with a robot that waters the plants. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 16
r = Room(floor="#D9C4A0", left="#CDEBE0", right="#E0F5EC", edge="#FFFFFF")
for i in range(4):
    r.left(0.3 + i * 1.95, 1.4, 1.6, 4.5, "#A8E0EA"); r.right(0.3 + i * 1.95, 1.4, 1.6, 4.5, "#B8E8F0")
for i in range(4):
    r.left(0.3 + i * 1.95, 1.4, 1.6, 0.9, "#8FD0A0"); r.right(0.3 + i * 1.95, 1.4, 1.6, 0.7, "#9FDCAC")
for i in range(4):
    r.left(0.3 + i * 1.95, 3.6, 1.6, 0.12, "#FFFFFF"); r.right(0.3 + i * 1.95, 3.6, 1.6, 0.12, "#FFFFFF")
r.add("".join(oval(*r.p(x, 0, z), a, b) for x, z, a, b in ((1.1, 5.0, 7, 3.4), (4.8, 4.7, 7, 3.2), (6.9, 5.2, 6, 3))), "#FFFFFF")
for x in range(8):
    for y in range(8):
        if (x + y) % 2:
            r.rug(x + 0.04, y + 0.04, 0.92, 0.92, "#E8D8B8")
GREEN = ("#5FB06A", "#7FC97A", "#3F8F5F", "#A0D870")
def leaves(x, y, z, k, size, m, seed, flower=None, p=0.0):
    """A plant: a bunch of leaves that sways as one."""
    q = random.Random(seed); X, Y = r.p(x, y, z)
    for c in range(2):
        d = ""
        for i in range(m // 2):
            a = q.uniform(-1.25, 1.25); l = size * q.uniform(0.6, 1.1); w = l * 0.2
            d += curve([(0, 0), (l * 0.55 * math.sin(a) - w * math.cos(a), -l * 0.55 * math.cos(a) - w * math.sin(a)), (l * math.sin(a), -l * math.cos(a)), (l * 0.55 * math.sin(a) + w * math.cos(a), -l * 0.55 * math.cos(a) + w * math.sin(a))], True)
        r.add(d, GREEN[(k + c) % 4], [move("turn", 8, -2, 2.5, -2, phase=p + c * 0.1)], off=(X, Y))
    if flower:
        r.add("".join(oval(size * 0.8 * math.sin(a), -size * 0.8 * math.cos(a), 3.4) for a in (-0.8, -0.2, 0.35, 0.9)), flower, [move("turn", 8, -2, 2.5, -2, phase=p)], off=(X, Y))
pot = lambda x, y, z, s, h, c: r.pole(x, y, z, s, h, c, "#6B4A3A")
# benches along both walls
r.box(0.1, 0.1, 0, 1.4, 7.6, 1.3, "#C98F5E"); r.box(1.5, 0.1, 0, 6.3, 1.4, 1.3, "#C98F5E")
pot(0.8, 0.8, 1.3, 0.45, 0.7, "#E8805E"); leaves(0.8, 0.8, 2.0, 0, 46, 14, 1, None, 0.0)
pot(2.6, 0.75, 1.3, 0.36, 0.55, "#FFFFFF"); leaves(2.6, 0.75, 1.85, 1, 26, 12, 2, "#FF9AB8", 0.3)
X, Y = r.p(4.2, 0.75, 1.75); pot(4.2, 0.75, 1.3, 0.36, 0.45, "#F2B45E"); r.add(poly(rounded(X - 6, Y - 28, 12, 30, 6)) + poly(rounded(X - 14, Y - 20, 7, 12, 3)) + rect(X - 9, Y - 12, 5, 4) + poly(rounded(X + 7, Y - 24, 7, 12, 3)) + rect(X + 4, Y - 16, 5, 4), "#4FA878"); r.add(oval(X, Y - 29, 4, 3), "#FF7FA0")
pot(5.8, 0.75, 1.3, 0.4, 0.6, "#8FC8E8"); leaves(5.8, 0.75, 1.9, 2, 34, 12, 3, None, 0.6)
pot(7.3, 0.75, 1.3, 0.34, 0.5, "#E8805E"); leaves(7.3, 0.75, 1.8, 3, 24, 10, 4, "#FFE07A", 0.8)
pot(0.8, 2.5, 1.3, 0.38, 0.6, "#F2B45E"); leaves(0.8, 2.5, 1.9, 3, 28, 12, 5, "#C8A0F0", 0.2)
pot(0.8, 4.2, 1.3, 0.4, 0.55, "#FFFFFF"); leaves(0.8, 4.2, 1.85, 1, 32, 12, 6, None, 0.5)
pot(0.8, 6.4, 1.3, 0.46, 0.65, "#8FC8E8"); leaves(0.8, 6.4, 1.95, 0, 36, 14, 7, "#FF9A7F", 0.7)
# a sprout that grows once a loop
pot(6.6, 6.5, 0, 0.5, 0.7, "#E8805E"); X, Y = r.p(6.6, 6.5, 0.7); r.add(rect(-1.4, -26, 2.8, 26), "#5FB06A", [move("scale", 16, (0, 0.05), (0.35, 0.05), (0.6, 1), (0.92, 1), (1, 0.05))], off=(X, Y)); r.add("".join(oval(7 * math.cos(k * 1.047), -30 + 7 * math.sin(k * 1.047), 5) for k in range(6)), "#FFB0C8", [move("scale", 16, (0, 0.05), (0.35, 0.05), (0.6, 1), (0.92, 1), (1, 0.05)), move("alpha", 16, (0, 0), (0.48, 0), (0.58, 1), (0.93, 1), (0.97, 0), (1, 0))], off=(X, Y)); r.add(oval(0, -30, 4.4), "#FFE07A", [move("scale", 16, (0, 0.05), (0.35, 0.05), (0.6, 1), (0.92, 1), (1, 0.05)), move("alpha", 16, (0, 0), (0.48, 0), (0.58, 1), (0.93, 1), (0.97, 0), (1, 0))], off=(X, Y))
# the robot goes to the sprout and back
bot = ["...r.....", "...x.....", ".xxxxxx..", ".xkxxkx.b", ".xxxxxxbb", "..yyyy.b.", ".yyyyyyb.", ".yyyyyy..", ".kk..kk.."]
A0, B0 = r.p(3.4, 4.6), r.p(5.4, 6.5)
go = [move("x", 16, (0, 0), (0.08, 0), (0.25, B0[0] - A0[0]), (0.42, B0[0] - A0[0]), (0.6, 0), (1, 0)), move("y", 16, (0, 0), (0.08, 0), (0.25, B0[1] - A0[1]), (0.42, B0[1] - A0[1]), (0.6, 0), (1, 0)), move("turn", 0.5, -1.5, 1.5, -1.5)]
r.add(oval(0, 0, 13, 5), "#8A7A5E", go[:2], off=A0, alpha=0.35); r.sprite(bot, {"r": "#FF6F6F", "x": "#F4F8FF", "k": "#3A4A6B", "y": "#FFB84B", "b": "#6FC8E8"}, 3.3, 3.4, 4.6, 0, go)
for i in range(3):
    r.add(oval(0, 0, 1.8, 3), "#6FC8F0", [move("y", 1, 0, 16, phase=i / 3, ease="line"), move("alpha", 1, (0, 0), (0.2, 1), (0.8, 1), (1, 0), phase=i / 3), move("x", 1, 0, 6, phase=i / 3), move("alpha", 16, (0, 0), (0.27, 0), (0.28, 1), (0.4, 1), (0.41, 0), (1, 0))], off=(B0[0] + 15, B0[1] - 14))
for (x, y, z, p, c) in ((4.5, 3.0, 3.6, 0, "#FFC95E"), (6.2, 4.0, 3.0, 0.4, "#FF9AC8")):
    X, Y = r.p(x, y, z); tr = along(16, lambda t, p=p: (46 * math.sin(6.28319 * (t + p)), 22 * math.sin(12.5664 * (t + p))), 36, turn=False)
    for w, f in zip((1, 0.25), flick(2, 0.5, p + 0.03)):
        r.add(poly([(0, 0), (-7, -7 * w), (-8, 1), (0, 3)]) + poly([(0, 0), (7, -7 * w), (8, 1), (0, 3)]), c, tr + [f], off=(X, Y))
back = [path(oval(0, 0, 60, 18) + oval(-40, 6, 32, 13) + oval(42, 7, 36, 13), "#FFFFFF", 0.02, (0, y), tile=t, alpha=0.7, moves=[move("x", 16, 0, t * w, ease="line")]) for y, t, w in ((0.1, 400, 1), (0.22, 330, 1), (0.82, 380, -1), (0.93, 440, -1))]
write(__file__, back + r.layers(), ["#BFE8F5", "#D8F2EC", "#EAF7DC"], [0, 0.5, 1], L, still=6)
