"""Writes live.json: a little room for music, with a record that turns. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 12
r = Room(floor="#A8684A", left="#E8A85E", right="#F2BE78", edge="#FFF3DC")
for i in range(1, 8):
    r.quad([(i, 0, 0), (i + 0.06, 0, 0), (i + 0.06, 8, 0), (i, 8, 0)], "#8F563C")
for i, c in enumerate(("#E8683F", "#F2F0D8", "#3F9A98")):
    r.left(0, 1.2 + i * 0.35, 8, 0.35, c); r.right(0, 1.2 + i * 0.35, 8, 0.35, c)
# record sleeves on the wall
sun = lambda x, z, c, k: (r.right(x, z, 1.5, 1.5, "#FFF3DC"), r.right(x + 0.1, z + 0.1, 1.3, 1.3, c), r.add(oval(*r.p(x + 0.75, 0, z + 0.75), 7, 8), k))
sun(1.0, 3.6, "#3F9A98", "#FFD98A"); sun(3.1, 3.9, "#C8484F", "#FFF3DC"); sun(5.2, 3.6, "#4F4A8A", "#F2A0B8"); r.right(7.0, 3.2, 0.7, 1.9, "#FFF3DC"); r.right(7.1, 3.3, 0.5, 1.7, "#2F3A5E")
r.left(1.0, 3.0, 2.4, 2.4, "#FFF3DC"); r.left(1.15, 3.15, 2.1, 2.1, "#F2885E"); r.left(1.15, 3.15, 2.1, 0.8, "#8A4A7A"); r.add(oval(*r.p(0, 2.2, 4.3), 8, 9), "#FFE9A8")
# the low cabinet with player and speakers
r.box(1.6, 0.1, 0, 4.6, 1.5, 1.5, "#8A4F38"); q = random.Random(2)
for k in range(2):
    r.right(1.8 + k * 2.2, 0.2, 2.0, 1.1, "#4A2A28", 1.61); x = 1.9 + k * 2.2
    while x < 3.6 + k * 2.2:
        r.right(x, 0.2, 0.1, 0.95, q.choice(("#E8683F", "#3F9A98", "#FFD98A", "#F2F0D8", "#C8484F", "#4F4A8A")), 1.62); x += 0.13
r.box(2.9, 0.25, 1.5, 2.0, 1.25, 0.35, "#D99A5E"); X, Y = r.p(3.75, 0.88, 1.87)
r.add(oval(X, Y, 14.5, 8.4), "#1F1B2E"); r.add(poly(around(X, Y, 11, 6.4)) + poly(around(X, Y, 8, 4.6)), None, stroke="#4A4460", width=0.8); r.add(oval(X, Y, 5, 2.9), "#E8683F")
for i in range(6):                                             # light on the record, one step after another
    a = i * math.pi / 6
    r.add(poly([(X + 5 * math.cos(a), Y + 2.9 * math.sin(a)), (X + 14 * math.cos(a - 0.13), Y + 8 * math.sin(a - 0.13)), (X + 14 * math.cos(a + 0.13), Y + 8 * math.sin(a + 0.13))]) + poly([(X - 5 * math.cos(a), Y - 2.9 * math.sin(a)), (X - 14 * math.cos(a - 0.13), Y - 8 * math.sin(a - 0.13)), (X - 14 * math.cos(a + 0.13), Y - 8 * math.sin(a + 0.13))]), "#8F88B0", [flick(6, 1)[i]])
r.add(poly([r.p(4.7, 0.45, 2.1), r.p(4.75, 0.55, 2.1), r.p(4.15, 1.1, 1.95), r.p(4.1, 1.0, 1.95)]), "#F2F0D8")
for x in (0.3, 6.4):
    r.box(x, 0.2, 0, 1.2, 1.2, 2.6, "#5E3A30"); r.right(x + 0.12, 0.15, 0.96, 2.3, "#3A2430", 1.41)
    for z, s in ((0.8, 8.5), (1.85, 5)):
        r.add(oval(0, 0, s, s * 1.1), "#8F7A6B", [move("scale", 0.5, 1, 1.1, 1)], off=r.p(x + 0.6, 1.42, z)); r.add(oval(0, 0, s * 0.45), "#F2F0D8", off=r.p(x + 0.6, 1.42, z), moves=[move("scale", 0.5, 1, 1.1, 1)])
r.disc(4.4, 5.0, 2.7, "#E8683F"); r.disc(4.4, 5.0, 2.2, "#FFD98A"); r.disc(4.4, 5.0, 1.7, "#3F9A98"); r.disc(4.4, 5.0, 1.1, "#FFF3DC")
# the sofa and a dog that nods in time
r.box(0.2, 3.6, 0, 0.7, 4.0, 2.0, "#3F9A98"); r.box(0.2, 3.6, 0, 2.2, 0.6, 1.4, "#4FB0A8"); r.box(0.9, 4.2, 0, 1.6, 2.8, 0.9, "#4FB0A8"); r.box(1.0, 4.3, 0.9, 0.45, 1.0, 0.8, "#FFD98A")
nod = [move("turn", 1, -5, 6, -5)]
dog = [".xx....xx.", "xxxxxxxxxx", "xxkxxxxkxx", "xx.xwwx.xx", "xx.wkkw.xx", "x..wwww..x"]
r.sprite(["..xxxx..", ".xxwwxx.", ".xxwwxx.", ".xxwwxx.", ".ww..ww."], {"x": "#C98A5E", "w": "#FFF3DC"}, 3, 1.8, 6.0, 0.9); r.sprite(dog, {"x": "#C98A5E", "k": "#2F2430", "w": "#FFF3DC"}, 3, 1.8, 6.0, 1.45, nod); r.sprite([".rrrrrrrr.", "rr......rr", "rr......rr"], {"r": "#E8484F"}, 3, 1.8, 6.0, 1.75, nod)
r.box(0.2, 7.0, 0, 2.2, 0.6, 1.4, "#4FB0A8")
r.pole(6.9, 3.2, 0, 0.42, 0.6, "#F2F0D8", "#5E3A30"); X, Y = r.p(6.9, 3.2, 0.6); r.add("".join(curve([(X, Y), (X + a - 6, Y - 24 - b), (X + a * 1.5, Y - 40 - b), (X + a + 4, Y - 20 - b * 0.6)], True) for a, b in ((-20, 0), (-9, 14), (4, 18), (15, 6), (24, -8))), "#5FA878")
r.pole(5.4, 6.8, 0, 0.7, 0.8, "#8A4F38", "#D99A5E"); r.box(5.1, 6.5, 0.8, 0.6, 0.6, 0.08, "#C8484F"); r.disc(5.6, 6.95, 0.35, "#1F1B2E", 0.9)
note = lambda x, y, z, p, c: r.sprite(["..xxx", "..x.x", "..x..", "xxx..", "xxx.."], {"x": c}, 2.3, x, y, z, [move("y", 4, 0, -70, phase=p, ease="line"), move("x", 4, 0, 9, -8, 10, phase=p), move("alpha", 4, (0, 0), (0.15, 1), (0.7, 1), (1, 0), phase=p)])
for v in ((3.8, 0.9, 2.4, 0, "#FFF3DC"), (1.0, 1.3, 2.6, 0.4, "#E8683F"), (7.0, 1.3, 2.6, 0.7, "#3F9A98")):
    note(*v)
back = [path(poly([(0, 0), (900 * math.cos(a), 900 * math.sin(a)), (900 * math.cos(a + 0.19635), 900 * math.sin(a + 0.19635))]), "#FFE0A0", 0.02, (0.5, 0.52), alpha=0.5) for a in ()] + [path("".join(poly([(0, 0), (900 * math.cos(a), 900 * math.sin(a)), (900 * math.cos(a + 0.19635), 900 * math.sin(a + 0.19635))]) for a in [k * 0.3927 for k in range(16)]), "#F7D9A0", 0.02, (0.5, 0.52), alpha=0.7, moves=[move("alpha", 6, 0.8, 1, 0.8)])]
write(__file__, back + r.layers(), ["#FFE9C4", "#FFE2B4", "#FFD8A0"], [0, 0.5, 1], L, still=1)
