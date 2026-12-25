"""Writes live.json: Vaisakhi: drums and dancing beside the golden wheat. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.60)
q = random.Random(3)
wheat = lambda x, h: "".join(leaf(x, -h + 6 * i, 12, 3, a) for i in range(5) for a in (-0.5, 0.5)) + leaf(x, -h, 14, 3, 0) + rect(x - 0.9, -h, 1.8, h + 20)
row = lambda y0, y1, m, seed: "".join(wheat(12 + 360 / m * i + random.Random(seed + i).uniform(-4, 4), random.Random(seed * 7 + i).uniform(y0, y1)) for i in range(m))
beat = [move("scale", 1.5, 1, 1.025, 1, 1.015, 1, 1, 1)]
shell = [(-104, -52), (-60, -66), (0, -71), (60, -66), (104, -52), (104, 52), (60, 66), (0, 71), (-60, 66), (-104, 52)]
top = lambda x: 71 - 19 * (abs(x) / 104) ** 2
rope = "".join(ribbon([(x, s * top(x), 1.8), (min(96, x + 16), 0, 1.8), (x, 0, 1.8)][:2] + [(min(100, x + 32), -s * top(min(100, x + 32)), 1.8)]) for x in range(-100, 80, 32) for s in (-1, 1))
string = [(-112 + 14 * i, 62 + 38 * math.sin(math.pi * i / 16)) for i in range(17)]
def kite(x, y, s, a, b, p):
    m = [move("x", 12, -12, 12, -12, phase=p), move("y", 6, -6, 6, -6, phase=p), move("turn", 6, 8, 20, 8, phase=p)]
    return art((0.5, 0.2), (x, y), 0.06, [(poly([(0, -26 * s), (22 * s, 0), (0, 26 * s), (-22 * s, 0)]), a), (poly([(0, -26 * s), (22 * s, 0), (0, 0)]) + poly([(0, 26 * s), (-22 * s, 0), (0, 0)]) + poly([(-5 * s, 36 * s), (0, 25 * s), (5 * s, 36 * s)]), b)], m)
layers = [*sun((0.5, 0.40), 66, "#FFF3B0", "#FFD84F", 3.8), *clouds([(0.10, 440, 1), (0.24, 520, -1)], "#FFFFFF", L, 0.7), *kite(-110, 0, 1.0, "#D9305F", "#F7A8C0", 0), *kite(104, -34, 0.8, "#2F6FB8", "#BFE0F7", 0.4), *kite(40, 28, 0.6, "#2F9A6B", "#F2E05F", 0.7), path(hills(480, [30, 50, 36, 58]), "#C8B84F", 0.06, (0.2, 0.62), tile=480), path(row(34, 52, 30, 3), "#E8B83F", 0.1, (0, 0.65), tile=360, moves=[move("x", 4, -3, 3, -3)]), path(ALL(0), "#D9A84F", 0.15, (0.5, 0.65)), path(row(40, 66, 26, 11), "#CF9634", 0.18, (0, 0.76), tile=360, moves=[move("x", 4, 3, -3, 3)]), path(ALL(124), "#C98F33", 0.18, A),
          path(oval(0, 96, 150, 18), "#A87426", 0.3, A), *art(A, (0, 10), 0.4, [(curve(shell, True), "#A8482F"), (curve([(-104, -52), (-60, -66), (0, -71), (60, -66), (104, -52), (104, -28), (0, -44), (-104, -28)], True), "#C8623F"), (rope, "#F7E8C4"), (rect(-90, -53, 6, 106) + rect(84, -53, 6, 106), "#F2C04B"), (oval(-106, 0, 23, 58) + oval(106, 0, 23, 58), "#7A3424"), (oval(-108, 0, 20, 52) + oval(108, 0, 20, 52), "#FFF6E0"), (oval(-109, 0, 12, 32) + oval(109, 0, 8, 21), "#E8D4AE")], beat),
          *[path("".join(shifted(ring(9, 0, r, 1.5), x, y) for i, (x, y) in enumerate(string) if i % 2 == k), c, 0.5, A, moves=[move("y", 3, 0, 2, 0)]) for k, c, r in ((0, "#F28A1F", 13), (1, "#FFC92F", 12))], path("".join(oval(x, y, 3.6) for x, y in string), "#C8561F", 0.51, A, moves=[move("y", 3, 0, 2, 0)]),
          path(ribbon([(-30, -128, 4.4), (-70, -90, 4.4), (-104, -64, 4.4), (-126, -34, 4), (-124, -14, 3.4)]), "#6B3A1F", 0.6, A, moves=[move("turn", 1.5, 0, 5, 0, 4, 0, 0, 0)]), path(ribbon([(52, -132, 3.4), (90, -80, 2.8), (122, -22, 2)]), "#8A5230", 0.6, A, moves=[move("turn", 1.5, 0, -4, 0, 0, -4, 0, 0)]),
          path(row(60, 100, 22, 5), "#D9942F", 0.7, (0, 0.95), tile=360, moves=[move("x", 3, -3, 3, -3)]), path(row(70, 120, 18, 9), "#F2BE4B", 0.8, (0, 1.02), tile=360, moves=[move("x", 3, 4, -4, 4)]), *falling(16, (-20, -30), [[(oval(0, 0, 2), "#FFF3B0")]], L, 3, 0, (8, 16), (4, 6), 0.9)]
write(__file__, layers, ["#5FB8E8", "#BFE3E0", "#FFEDB0"], [0, 0.4, 0.62], L, still=0.4, calm=("#72C0E6", 0.27, 0.11, 0.75))
