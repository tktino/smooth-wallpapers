"""Writes live.json: Saint Lucy's Day: a crown of candles and a line of lights in the snow. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, T = 24, (0.5, 0.70)
q = random.Random(4)
def bun(x, y, s, a):
    """A lussekatt: saffron dough rolled into an S, a raisin in each curl."""
    c = lambda k: [(k * (16 - (15 - 1.9 * i) * math.cos(0.62 * i + 1.2)), k * ((15 - 1.9 * i) * math.sin(0.62 * i + 1.2) - 0)) for i in range(7)]
    line = c(-1)[::-1] + c(1)
    co, si = math.cos(a), math.sin(a)
    p = lambda w, dy: ribbon([(x + s * (u * co - v * si), y + s * ((u * si + v * co) * 0.72 + dy), w * s) for u, v in line])
    r = lambda k: (x + s * k * 15 * co, y + s * k * 15 * si * 0.72)
    return p, r
B = [(-40, 90, 1.25, 0.2), (40, 90, 1.25, -0.25), (-66, 116, 1.35, -0.15), (0, 112, 1.4, 0.1), (66, 118, 1.35, 0.25)]
W_ = (0.5, 0.30)
pane = [(-96, -128, 92, 118), (4, -128, 92, 118), (-96, 0, 92, 118), (4, 0, 92, 118)]
C = [(-62, 3), (-42, 15), (-15, 21), (15, 21), (42, 15), (62, 3)]
K = [(-40, -13), (0, -18), (40, -13)]
sprig = lambda lo, hi, m: "".join(leaf(78 * math.cos(a), 24 * math.sin(a), 24, 5.4, b) for a, b in [(lo + (hi - lo) * i / m, q.uniform(-1.9, 1.9)) for i in range(m)])
berry = [(78 * math.cos(a), 24 * math.sin(a) + 1) for a in (0.15, 0.6, 1.05, 1.57, 2.09, 2.54, 3.0)]
stick = lambda l, h: "".join(rect(x - 4.5, y - h, 9, h) + oval(x, y - h, 4.5, 1.6) for x, y in l)
layers = [path("".join(star(4, 6, 1.8, 30 + 60 * i + 30 * (j % 2), 20 + 44 * j) for j in range(18) for i in range(6)), "#A8475A", 0.01, (0, 0), tile=360, alpha=0.6), *art(W_, (0, 0), 0.05, [(rect(-108, -140, 216, 270), "#FFF6EA"), ("".join(rect(*v) for v in pane), "#1F3568"), ("".join(rect(x, y + h - 34, w, 34) for x, y, w, h in pane[2:]), "#C9D9F2"), ("".join(poly([(x, 88), (x + 9, 88 - h), (x + 18, 88)]) for x, h in ((-92, 44), (-74, 60), (-50, 38), (-30, 54), (10, 50), (34, 66), (58, 40), (74, 56))), "#16264F"), (rect(-118, 128, 236, 12), "#EBDCC8")]),
          *[path("".join(oval(q.uniform(-94, 94), y, r) for y in range(-124, 116, 24)), "#FFFFFF", 0.06, W_, alpha=0.9, moves=[move("alpha", t, 0.2, 1, 0.2, phase=k / 3), move("x", t, -3, 3, -3)]) for k, (r, t) in enumerate(((1.6, 4), (2.2, 6), (1.8, 8)))], path(rect(-4, -128, 8, 246) + rect(-96, -10, 192, 10), "#FFF6EA", 0.07, W_),
          path(rect(-2000, 0, 4000, 900), "#F7F0E6", 0.3, T), path(rect(-2000, 0, 4000, 6), "#D9404F", 0.3, T), path("".join(poly([(x, 190), (x + 12, 202), (x, 214), (x - 12, 202)]) for x in range(15, 360, 30)) + rect(0, 178, 360, 3) + rect(0, 223, 360, 3), "#D9404F", 0.31, T, (0, 0), tile=360),
          *art(T, (0, -4), 0.4, [(oval(0, 30, 104, 13), "#DDD0C0"), (sprig(3.14159, 6.28319, 26), "#2A6B45"), (stick(K, 58), "#FFF3D6"), ("".join(rect(x + 1.5, y - 58, 3, 58) for x, y in K), "#EBD9B4")]), *[f for i, (x, y) in enumerate(K) for f in flame(T, x, y - 64, 1.0, i * 0.37, 0.42, 46)],
          *art(T, (0, -4), 0.45, [(stick(C, 62), "#FFFAEB"), ("".join(rect(x + 1.5, y - 62, 3, 62) for x, y in C), "#F0DFBC"), (sprig(0, 3.14159, 30), "#3F8F58"), (sprig(0.1, 3.0, 18), "#58A86B"), ("".join(oval(x + a, y + b, 4.2) for x, y in berry for a, b in ((-4, 0), (4, 1), (0, -6))), "#D9303F"), ("".join(oval(x + a - 1.3, y + b - 1.3, 1.2) for x, y in berry for a, b in ((-4, 0), (4, 1), (0, -6))), "#FFB0B0")]), *[f for i, (x, y) in enumerate(C) for f in flame(T, x, y - 72, 1.05, i * 0.23, 0.47, 50 if i % 2 else 0)],
          *art(T, (0, 0), 0.5, [(oval(0, 122, 126, 34), "#D9CCBC"), (oval(0, 116, 126, 34), "#FFFFFF"), (oval(0, 114, 104, 25), "#DCE6F0")]), path("".join(bun(*v)[0](8.4, 4) for v in B), "#B8741F", 0.52, T), path("".join(bun(*v)[0](8, 0) for v in B), "#F2B02F", 0.53, T), path("".join(bun(*v)[0](2.6, -2.6) for v in B), "#FFD469", 0.54, T), path("".join(oval(*bun(*v)[1](k), 3.4, 2.8) for v in B for k in (-1, 1)), "#4A2430", 0.55, T)]
write(__file__, layers, ["#7A2F45", "#8F3F50"], [0, 1], L, still=2, calm=("#7C3046", 0.27, 0.11, 0.75))
