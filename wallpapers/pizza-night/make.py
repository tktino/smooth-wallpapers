"""Writes live.json: A pizza turns slowly while its slice is pulled away. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.60)
q = random.Random(12)
R = 142
arc = lambda r, a, b: [(r * math.cos(math.radians(a + (b - a) * i / 40)), r * math.sin(math.radians(a + (b - a) * i / 40))) for i in range(41)]
wedge = lambda r, a, b, z=0: poly([(z * math.cos(math.radians((a + b) / 2)), z * math.sin(math.radians((a + b) / 2)))] + arc(r, a, b))
wob = lambda a, k: k * math.sin(a * 5) + k * 0.7 * math.sin(a * 9 + 1)
def disk(r, k, a, b):
    return poly([(0, 0)] + [((r + wob(math.radians(t), k)) * math.cos(math.radians(t)), (r + wob(math.radians(t), k)) * math.sin(math.radians(t))) for t in [a + (b - a) * i / 90 for i in range(91)]])
spots = {"big": [], "slice": []}
CUT = (-68, -23)
def inside(t):
    t = (t + 180) % 360 - 180
    return CUT[0] < t < CUT[1]
pep = [(r, t) for r, k, s in ((94, 8, 0), (50, 4, 24)) for t in [s + i * 360 / k for i in range(k)]]
def parts(slice_):
    a, b = CUT if slice_ else (CUT[1], CUT[0] + 360)
    mine = [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t))) for r, t in pep if inside(t) == slice_ and all(abs(((t - c) + 180) % 360 - 180) * r / 57 > 17 for c in CUT)]
    if slice_: mine = [(94 * math.cos(math.radians(-45)), 94 * math.sin(math.radians(-45)))]
    f = random.Random(5)
    free = []
    while len(free) < (3 if slice_ else 26):
        r, t = f.uniform(26, 108), f.uniform(a + 6, b - 6)
        x, y = r * math.cos(math.radians(t)), r * math.sin(math.radians(t))
        if all(math.hypot(x - u, y - v) > 25 for u, v in mine) and all(math.hypot(x - u, y - v) > 16 for u, v, _ in free) and min(abs(t - a), abs(t - b)) * r / 57 > 11: free.append((x, y, f.uniform(0, 6)))
    leaves = "".join(leaf(x - 9 * math.cos(t), y - 9 * math.sin(t), 20, 5.4, t) for x, y, t in free[::2])
    return [(disk(R, 2, a, b), "#C97F3A"), (disk(R - 4, 2, a, b), "#E8A858"), (disk(R - 17, 2.5, a, b), "#C8402F"), (disk(R - 21, 4, a, b), "#FFD070"), ("".join(oval(x, y, r) for x, y, r in ((u + 6, v + 5, 9) for u, v, _ in free)), "#FFE39A"), ("".join(oval(x, y, 15) for x, y in mine), "#A82A26"), ("".join(oval(x, y, 12.6) for x, y in mine), "#D9453A"), ("".join(oval(x + u, y + v, 2.2) for x, y in mine for u, v in ((-5, -4), (4, -5), (0, 4))), "#F28A6B"), (leaves, "#4F9A3F"), ("".join(poly(around(x, y, 5.6, 5.6, 30)) for x, y, _ in free[1::2]), "#3A3340")]
layers = [path("".join(rect(x, y, 45, 45) for x in range(0, 90, 90) for y in range(-900, 900, 90)) + "".join(rect(x + 45, y + 45, 45, 45) for x in range(0, 90, 90) for y in range(-900, 900, 90)), "#C93F3F", 0.02, (0, 0.6), tile=90, alpha=0.9), path("".join(rect(x + 45, y, 45, 45) + rect(x, y + 45, 45, 45) for x in range(0, 90, 90) for y in range(-900, 900, 90)), "#E88A80", 0.02, (0, 0.6), tile=90, alpha=0.55),
          path(rect(-2000, -2000, 4000, 2000), "#6B3A28", 0.05, (0.5, 0.275)), path("".join(rect(-2000, y, 4000, 2) for y in (-52, -104, -156, -208)), "#5A2F20", 0.05, (0.5, 0.275)), path(rect(-2000, 0, 4000, 7), "#F7E6DC", 0.06, (0.5, 0.275)), path(rect(-2000, 7, 4000, 5), "#7A1F26", 0.06, (0.5, 0.275), alpha=0.3),
          path(oval(6, 12, 168), "#7A1F26", 0.1, A, alpha=0.35), path(oval(0, 0, 166), "#B87A48", 0.2, A), path(oval(0, 0, 158), "#D9A068", 0.21, A), path("".join(ribbon([(x, -math.sqrt(150 ** 2 - x * x), 0.6), (x + 3, 0, 1.2), (x, math.sqrt(150 ** 2 - x * x), 0.6)]) for x in range(-130, 140, 26)), "#C48A54", 0.22, A)]
turn = move("turn", L, 0, 360, ease="line")
pull = [(0, 0), (0.12, 0), (0.30, 34), (0.62, 34), (0.8, 0), (1, 0)]
layers += art(A, (0, 0), 0.4, parts(False))
layers += art(A, (0, 0), 0.5, parts(True), [move("x", 12, *pull), move("y", 12, *[(t, -v) for t, v in pull])])
s1 = lambda x, y, s: [("".join(oval(x + a * s, y + b * s, 2 * s) for a, b in ((0, 0), (9, 5), (-8, 8), (4, 14), (-4, -9))), "#4F9A3F")]
layers += [path(poly(rounded(-14, -11, 28, 62, 9)), "#F2F2EA", 0.6, A, (-140, 182), moves=[move("turn", 12, -2, 2, -2)]), path(poly(rounded(-14, -11, 28, 20, 8)), "#D9453A", 0.61, A, (-140, 182), moves=[move("turn", 12, -2, 2, -2)]), path(oval(-6, -4, 1.7) + oval(0, -6, 1.7) + oval(6, -4, 1.7) + oval(0, 1, 1.7), "#7A1F26", 0.62, A, (-140, 182), moves=[move("turn", 12, -2, 2, -2)]),
           *[path(curve([(-6, 0), (3, -22), (-6, -44), (4, -66), (10, -66), (1, -44), (10, -22), (1, 0)], True), "#FFFFFF", 0.8, A, (x, -10), alpha=0.25, moves=[move("y", 6, 10, -70, phase=p, ease="line"), move("scale", 6, 0.8, 1.5, phase=p), move("alpha", 6, (0, 0), (0.25, 1), (1, 0), phase=p)]) for x, p in ((-60, 0), (0, 0.4), (54, 0.7))]]
write(__file__, layers, ["#F7E6DC", "#F7E6DC"], [0, 1], L, still=4)
