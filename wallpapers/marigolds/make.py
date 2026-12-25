"""Writes live.json: paper flags, candles and a skull with a crown of marigolds. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 16, (0.5, 0.52), random.Random(4)
def flag(w, h, k):
    """Cut paper: holes are painted in the color of the night."""
    edge = [(0, 0), (w, 0), (w, h)] + [(w - (i + 0.5) * w / 6, h - (8 if i % 2 == 0 else 0)) for i in range(6)] + [(0, h)]
    holes = "".join(oval(w * x, h * y, 3, 5) for x in (0.18, 0.82) for y in (0.2, 0.6)) + "".join(poly([(w / 2 + 15 * math.cos(a), h * 0.45 + 15 * math.sin(a)), (w / 2 + 5 * math.cos(a + 0.4), h * 0.45 + 5 * math.sin(a + 0.4)), (w / 2 + 5 * math.cos(a - 0.4), h * 0.45 + 5 * math.sin(a - 0.4))]) for a in [j * 0.785 + k for j in range(8)])
    return poly(edge), holes
FLAGS = ["#F2437A", "#F7A02F", "#4FB8A8", "#9A5FD0", "#F2D24B", "#3F8FD9"]
def line(y, off, wide, h, d):
    out = [path(curve([(0, 0), (wide * 1.5, 9), (wide * 3, 0), (wide * 4.5, 9), (wide * 6, 0)]), None, d, (0, 0), (off, y), stroke="#FFF1D6", width=1.6, tile=wide * 6)]
    for i, c in enumerate(FLAGS):
        a, b = flag(wide - 8, h, i)
        dip = 5 + 4 * math.sin(math.pi * (i % 3 + 0.5) / 3)
        m = [move("turn", 4, -3.4, 3.4, -3.4, phase=i * 0.13 + y / 300)]
        out += [path(a, c, d, (0, 0), (off + i * wide + 4, y + dip), tile=wide * 6, moves=m), path(b, "#3A1450", d, (0, 0), (off + i * wide + 4, y + dip), tile=wide * 6, moves=m)]
    return out
flower = lambda x, y, s: [("".join(oval(x + s * 0.72 * math.cos(i * 0.698), y + s * 0.72 * math.sin(i * 0.698), s * 0.42) for i in range(9)), "#E8761F"), ("".join(oval(x + s * 0.42 * math.cos(i * 0.9), y + s * 0.42 * math.sin(i * 0.9), s * 0.36) for i in range(7)), "#F7A02F"), (oval(x, y, s * 0.3), "#FFD24B")]
crown = [(-78, -96, 22), (-44, -124, 26), (0, -134, 30), (44, -124, 26), (78, -96, 22)]
heap = [(q.uniform(0, 440), q.uniform(-10, 60), q.uniform(19, 27)) for _ in range(22)]
def many(l):
    o = {}
    for f in l:
        for d, c in flower(*f):
            o[c] = o.get(c, "") + d
    return o
nod = [move("turn", 8, -2.5, 2.5, -2.5), move("y", 4, 0, -4, 0)]
petal = lambda a, r, s: oval(r * math.cos(a), r * math.sin(a), s)
skull = [(curve([(0, -112), (62, -96), (88, -44), (78, 8), (50, 30), (46, 66), (0, 74), (-46, 66), (-50, 30), (-78, 8), (-88, -44), (-62, -96)], True), "#FFF6EA"), (curve([(0, 74), (46, 66), (50, 30), (78, 8), (88, -44), (74, 10), (40, 34), (34, 60), (0, 66)], True), "#EBD6D0"),
         ("".join(petal(i * 0.785, 24, 9) for i in range(8)).replace("M", "M") and "".join(oval(sx * 36 + 23 * math.cos(i * 0.785), -22 + 23 * math.sin(i * 0.785), 8) for sx in (-1, 1) for i in range(8)), "#F2437A"), (oval(-36, -22, 23) + oval(36, -22, 23), "#2A1238"), ("".join(oval(sx * 36 + 9 * math.cos(i * 1.257), -22 + 9 * math.sin(i * 1.257), 5) for sx in (-1, 1) for i in range(5)), "#4FB8A8"), (oval(-36, -22, 5) + oval(36, -22, 5), "#FFD24B"),
         (poly([(0, 8), (-9, 24), (-2, 22), (0, 18), (2, 22), (9, 24)]), "#2A1238"), ("".join(oval(-58 + 7 * i, 12 + 0.12 * (i - 4) ** 2 * 5, 2.2) + oval(58 - 7 * i, 12 + 0.12 * (i - 4) ** 2 * 5, 2.2) for i in range(5)) + oval(0, -64, 6) + oval(-12, -72, 4) + oval(12, -72, 4) + oval(0, -80, 4), "#9A5FD0"), (poly([(0, -92), (7, -84), (0, -76 + 2), (-7, -84)]) + oval(0, 66, 4), "#F7A02F")]
candle = lambda x, h, c, p: [path(rect(-11, -h, 22, h + 300), c, 0.55, (0.5, 0.80), (x, 0)), path(oval(0, -h, 11, 4), "#FFF6EA", 0.55, (0.5, 0.80), (x, 0)), path(oval(0, 0, 44), "#FFB84B", 0.56, (0.5, 0.80), (x, -h - 14), alpha=0.15, moves=[move("scale", 2, 1, 1.12, 0.95, 1.05, 1, phase=p)]), path(curve([(0, -17), (7, -2), (0, 8), (-7, -2)], True), "#FFE98A", 0.57, (0.5, 0.80), (x, -h - 9), moves=[move("scale", 1, 1, 1.15, 0.92, 1.08, 1, phase=p), move("turn", 2, -4, 5, -4, phase=p)])]
layers = [{"kind": "scatter", "seed": 6, "count": 70, "cell": 2, "colors": ["#FFE3A0", "#FF9AC8"], "every": [2, 6], "glow": [0.05, 0.8]}, *glow("#F2437A", 280, 0.08, 3, 0.02, A, near=0.3), *line(-6, 0, 72, 62, 0.3),
          *[path(d, c, 0.5, A, moves=nod) for d, c in skull], *[path(d, c, 0.52, A, moves=nod) for c, d in many(crown).items()], *candle(-142, 74, "#F2437A", 0.1), *candle(-104, 40, "#4FB8A8", 0.5), *candle(142, 86, "#9A5FD0", 0.3), *candle(102, 46, "#F7A02F", 0.8),
          path(ALL(34), "#7A2F1F", 0.6, (0, 0.82)), *[path(d, c, 0.62, (0, 0.82), tile=440) for c, d in many(heap).items()], *[path(d, c, 0.72, (0, 0.90), (120, 0), tile=440) for c, d in many(heap[::-1]).items()], path(ALL(56), "#E8761F", 0.72, (0, 0.90)), *[path(d, c, 0.74, (0, 0.97), (40, 0), tile=440) for c, d in many(heap).items()],
          *falling(18, (22, 36), [[(oval(0, 0, 4.4, 2.6), "#F7A02F")], [(oval(0, 0, 2.8, 4.2), "#E8761F")]], L, 8, -8, (10, 24), (4, 6), 0.9)]
write(__file__, layers, ["#2A0F40", "#4A1A5E", "#8A2A5E"], [0, 0.5, 0.85], L, still=3, calm=("#2E1144", 0.27, 0.11, 0.75))
