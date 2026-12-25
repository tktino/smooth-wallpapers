"""Writes live.json: Skiing: a slalom course under a slow gondola. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.5)
q = random.Random(7)
gates = [(-70, -40, 0.55), (52, 22, 0.72), (-66, 104, 0.92), (62, 206, 1.15), (-70, 326, 1.4)]
track = [(6, -118), (-30, -62), (-58, -20), (0, 2), (36, 46), (-6, 80), (-46, 128), (4, 172), (40, 236), (-10, 290), (-52, 356), (-20, 430)]
wide = lambda k: 2 + 1.0 * k
line = lambda s: ribbon([(x + s * wide(i) * 1.5, y, 0.7 + 0.16 * i) for i, (x, y) in enumerate(track)])
def fir(x, y, s):
    t = lambda k, w, h: poly([(x - w * s, y - k * s), (x, y - (k + h) * s), (x + w * s, y - k * s)])
    return t(8, 24, 34) + t(26, 19, 30) + t(44, 13, 28), poly([(x - 9 * s, y - 31 * s), (x, y - 42 * s), (x + 9 * s, y - 31 * s), (x, y - 27 * s)]) + poly([(x - 8 * s, y - 45 * s), (x, y - 56 * s), (x + 8 * s, y - 45 * s), (x, y - 42 * s)]) + poly([(x - 7 * s, y - 60 * s), (x, y - 73 * s), (x + 7 * s, y - 60 * s), (x, y - 57 * s)]), rect(x - 3 * s, y - 9 * s, 6 * s, 10 * s)
F = sorted([(-150, -60, 0.7), (-128, -84, 0.6), (-172, -20, 0.8), (142, -66, 0.68), (166, -30, 0.8), (118, -88, 0.55), (-160, 70, 1.0), (158, 90, 1.1), (178, 30, 0.9), (-176, 190, 1.25), (172, 260, 1.4), (-182, 350, 1.6)], key=lambda v: v[1])
firs = [fir(*v) for v in F]
def cabin(p, way, y):
    m = [move("x", 24, -460 * way, 460 * way, phase=p, ease="line"), move("y", 24, 77 * way, -77 * way, phase=p, ease="line")]
    return art((0.5, 0.17), (0, y), 0.3, [(rect(-1.4, 0, 2.8, 24) + rect(-7, -3, 14, 5), "#4A5670"), (poly(rounded(-19, 22, 38, 34, 9)), "#E8484F"), (poly(rounded(-15, 27, 13, 14, 3)) + poly(rounded(2, 27, 13, 14, 3)), "#CDEBFA"), (rect(-19, 45, 38, 4), "#FFFFFF")], m)
flags = lambda red: [(x, y, s) for i, (x, y, s) in enumerate(gates) if (i % 2 == 0) == red]
def gate(l, c, dark, p):
    f = lambda d: "".join(d(x, y, s) for x, y, s in l)
    return [path(f(lambda x, y, s: oval(x - 15 * s, y, 5 * s, 1.8 * s) + oval(x + 15 * s, y, 5 * s, 1.8 * s)), "#B9CFE6", 0.4, A), path(f(lambda x, y, s: rect(x - 16.4 * s, y - 52 * s, 2.8 * s, 52 * s) + rect(x + 13.6 * s, y - 52 * s, 2.8 * s, 52 * s)), dark, 0.41, A), path(f(lambda x, y, s: curve([(x - 14 * s, y - 49 * s), (x, y - 47 * s), (x + 14 * s, y - 49 * s), (x + 14 * s, y - 27 * s), (x, y - 25 * s), (x - 14 * s, y - 27 * s)], True)), c, 0.42, A, moves=[move("y", 3, -0.8, 0.8, -0.8, phase=p)])]
layers = [*sun((0.80, 0.10), 26, "#FFFBE6", "#FFFFFF", 3.4), *clouds([(0.08, 460, 1), (0.22, 540, 1)], "#FFFFFF", L, 0.75), path(poly([(-300, 20), (-190, -120), (-150, -90), (-84, -196), (-40, -140), (-10, -170), (60, -270), (110, -180), (140, -200), (230, -90), (300, 20)]), "#7F9FD0", 0.06, A), path(poly([(60, -270), (110, -180), (140, -200), (230, -90), (300, 20), (90, 20), (76, -130)]) + poly([(-84, -196), (-40, -140), (-10, -170), (-20, 20), (-70, 20)]), "#6A89BE", 0.06, A), path(poly([(60, -270), (88, -220), (72, -226), (62, -204), (46, -222), (30, -228)]) + poly([(-84, -196), (-62, -168), (-78, -172), (-88, -156), (-98, -170), (-106, -160)]), "#FFFFFF", 0.07, A),
          path("M-2000 -40L" + curve([(-420, -40), (-300, -54), (-190, -76), (-80, -112), (20, -132), (110, -112), (200, -78), (300, -54), (420, -40)])[1:] + "L2000 900L-2000 900Z", "#F2F8FE", 0.2, A), path(curve([(-190, 420), (-150, 200), (-40, 60), (-70, -40), (-10, -132), (20, -134), (50, -60), (30, 40), (110, 180), (190, 420)]) + "Z", "#FFFFFF", 0.21, A), path(line(-1) + line(1), "#C4D8EC", 0.22, A), path("".join(curve([(x, y), (x + w / 2, y - w * 0.12), (x + w, y)]) for x, y, w in ((q.uniform(-190, 150), q.uniform(-60, 380), q.uniform(16, 44)) for _ in range(34))), None, 0.22, A, stroke="#D5E4F2", width=1.8),
          path("".join(oval(x + 8 * s, y + 1, 26 * s, 5 * s) for x, y, s in F), "#CFE0F0", 0.25, A), path("".join(f[2] for f in firs), "#5A3F34", 0.26, A), path("".join(f[0] for f in firs), "#2F6B5A", 0.27, A), path("".join(f[1] for f in firs), "#FFFFFF", 0.28, A), path(poly([(-480, 80), (480, -80)], False), None, 0.29, (0.5, 0.17), stroke="#4A5670", width=1.6), *cabin(0.1, 1, 0), *cabin(0.6, 1, 0), *gate(flags(True), "#E8404A", "#B82A36", 0), *gate(flags(False), "#3F7FE0", "#2A5AB0", 0.5), *falling(40, (22, 40), [[(oval(0, 0, 1.8), "#FFFFFF")], [(oval(0, 0, 2.8), "#FFFFFF")]], L, 3, 6, (6, 14), (4, 6), 0.8, 0.95)]
write(__file__, layers, ["#5FA8E8", "#A8D4F5", "#E3F2FC"], [0, 0.3, 0.5], L, still=2, calm=("#6FB0EA", 0.27, 0.11, 0.75))
