"""Writes live.json: Sailing: bright spinnakers on a windy bay. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.58)
q = random.Random(5)
def yacht(x, y, s, c, light, p, d):
    z = lambda l: [(a * s, b * s) for a, b in l]
    m = [move("turn", 6, -3, 3, -3, phase=p), move("y", 4, 0, -5 * s, 0, phase=p), move("x", 24, -10 * s, 10 * s, -10 * s, phase=p)]
    puff = [move("turn", 6, -3, 3, -3, phase=p), *m[1:]]
    outer = [(8, -176), (40, -150), (72, -104), (80, -58), (66, -26), (36, -40), (8, -46)]
    stripe = lambda a, b: curve(z([(8 + 1, -176), (24 + a * 0.7, -140), (30 + a, -96), (28 + a, -58), (22 + a, -34), (22 + b, -34), (28 + b, -58), (30 + b, -96), (24 + b * 0.7, -140)]), True)
    return art(A, (x, y), d, [(curve(z([(-6, -170), (-34, -104), (-58, -22), (-6, -20)])) + "Z", "#FFFFFF"), ("".join(poly(z([(-6, v), (-6, v + 1.6), (-w, v + 1.6), (-w, v)])) for v, w in ((-124, 24), (-88, 40), (-54, 48))), "#C9D6E4"), (curve(z(outer), True), c), (stripe(6, 22) , light), (rect(-5 * s, -178 * s, 3 * s, 172 * s) + rect(-60 * s, -20 * s, 58 * s, 3 * s), "#4A5670"), (curve(z([(-66, -12), (0, -8), (76, -14), (56, 12), (0, 18), (-52, 12)]), True), "#F7FAFC"), (curve(z([(-62, 2), (0, 7), (66, 0), (56, 12), (0, 18), (-52, 12)]), True), c), (poly(z([(-4, -178), (18, -184), (-4, -190)])), light)], m)
wave = lambda y, c, d, t, w, h: path(hills(180, [0, h, 0, h * 0.7]), c, d, (0, y), tile=180, moves=[move("x", t, 0, w * 180, ease="line"), move("y", 6, 0, 4, 0)])
layers = [*sun((0.22, 0.14), 34, "#FFFBE0", "#FFF3B0", 3.4), *clouds([(0.10, 460, 1), (0.22, 540, 1), (0.34, 600, 1)], "#FFFFFF", L, 0.9, 0.05, 1.2), path(hills(560, [20, 56, 34, 70, 26]), "#8FBFD0", 0.06, (0.2, 0.50), tile=560), path(ALL(0), "#4FB0D0", 0.1, (0.5, 0.505)), *[path("".join(rect(q.uniform(0, 330), y, q.uniform(18, 46), 2.4) for y in range(10 + 9 * k, 150, 18)), "#BFEAF2", 0.11, (0, 0.505), tile=400, alpha=0.8, moves=[move("x", 24, 0, w * 400, ease="line")]) for k, w in ((0, 1), (1, 2))],
          *yacht(-120, -48, 0.42, "#F2963F", "#FFF3D6", 0.1, 0.2), *yacht(24, -38, 0.48, "#8A5FD0", "#E8D8FF", 0.5, 0.2), wave(0.575, "#3FA0C8", 0.25, 8, 1, 9), *yacht(98, 30, 0.92, "#2FA88A", "#FFE07A", 0.3, 0.3), wave(0.655, "#2F8AB8", 0.35, 6, 1, 12), *yacht(-62, 158, 1.5, "#E8404A", "#FFD45F", 0, 0.4), wave(0.80, "#2474A4", 0.5, 4, 1, 16), wave(0.90, "#1C5F8C", 0.6, 3, 1, 18), *[path(d, "#FFFFFF", 0.8, (0.5, 0.26), off, moves=[*along(24, lambda t: (230 * math.sin(6.28319 * t), 50 * math.sin(12.5664 * t)), 48, p), f]) for off, p in (((0, 0), 0.05), ((20, 26), 0.09)) for d, f in zip(BIRD, flick(2, 0.5, p))]]
write(__file__, layers, ["#5FB8EC", "#BFE6F5", "#F2F7E6"], [0, 0.34, 0.5], L, still=1)
