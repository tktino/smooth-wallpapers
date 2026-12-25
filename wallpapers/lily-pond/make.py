"""Writes live.json: a pastel painting: water lilies and a small frog. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, q = 24, random.Random(5)
def strokes(w, y0, y1, m, seed, l0, l1, t):
    s = random.Random(seed)
    return "".join(curve([(x, y), (x + l * 0.4, y - t), (x + l, y), (x + l * 0.5, y + t)], True) for x, y, l in ((s.uniform(0, w), s.uniform(y0, y1), s.uniform(l0, l1)) for _ in range(m)))
def pad(r, gap):
    return poly([(0, 0)] + around(0, 0, r, r * 0.42, 12, gap + 16, gap + 344))
def lily(s, c, light):
    leaf = lambda a, l, w: curve([(0, 0), (l * math.sin(a) - w * math.cos(a), -l * 0.62 * math.cos(a) - w * 0.4), (l * 1.35 * math.sin(a), -l * 1.05 * math.cos(a) - 2), (l * math.sin(a) + w * math.cos(a), -l * 0.62 * math.cos(a) + w * 0.4)], True)
    return [("".join(leaf(a, 17 * s, 5 * s) for a in (-1.35, -0.9, -0.45, 0, 0.45, 0.9, 1.35)), c), ("".join(leaf(a, 12 * s, 4 * s) for a in (-0.95, -0.5, 0, 0.5, 0.95)), light), (oval(0, -4 * s, 5 * s, 3.4 * s), "#FFD98A")]
PADS = [(0.20, 0.30, 34, 20), (0.62, 0.27, 28, 200), (0.86, 0.37, 38, 80), (0.36, 0.47, 46, 300), (0.80, 0.56, 54, 140), (0.14, 0.62, 52, 30), (0.52, 0.72, 62, 250), (0.92, 0.80, 64, 20), (0.20, 0.88, 70, 120)]
FLOWERS = {0: (0.8, "#F5B8D2", "#FFE4EF"), 2: (0.95, "#FFF1E0", "#FFFFFF"), 3: (1.25, "#F2A3C4", "#FFD6E6"), 5: (1.3, "#FFF1E0", "#FFFFFF"), 7: (1.6, "#F2A3C4", "#FFD6E6")}
layers = [path(strokes(420, 0, 1000, 60, 30 + i, 60, 170, 9), c, 0.03, (0, 0), tile=420, alpha=0.32, moves=[move("x", 24, 0, w * 420, ease="line")]) for i, (c, w) in enumerate((("#C6B8EA", 1), ("#A7DCD6", -1), ("#F6CFE0", 1), ("#8FBFE0", -1)))]
layers += [path("".join(rect(x, 0, 2.4, h) for x, h in ((q.uniform(0, 420), q.uniform(40, 190)) for _ in range(28))), c, 0.05, (0, 0), tile=420, alpha=0.35, moves=[move("x", 8, -3, 3, -3)]) for c in ("#7FB59A", "#A8CFA0")]
for i, (x, y, r, g) in enumerate(PADS):
    rock = [move("x", 12, -4, 4, -4, phase=i * 0.17), move("turn", 12, -1.5, 1.5, -1.5, phase=i * 0.29)]
    layers += [path(oval(0, 7, r * 1.06, r * 0.42), "#6F9FC0", 0.2, (x, y), alpha=0.35, moves=rock[:1]), path(pad(r, g), ("#8CC4A0", "#A6D2A2", "#79B79C")[i % 3], 0.3, (x, y), moves=rock), path(pad(r * 0.72, g), "#C3E2B4", 0.31, (x, y), alpha=0.55, moves=rock)]
    if i in FLOWERS:
        layers += [path(d, c, 0.4, (x, y), (r * 0.12, -2), moves=rock) for d, c in lily(*FLOWERS[i])]
frog = [move("x", 12, -4, 4, -4, phase=6 * 0.17), move("y", 24, (0, 0), (0.7, 0), (0.715, -14), (0.73, 0), (1, 0))]
layers += [path(d, c, 0.5, (0.52, 0.72), (6, -6), moves=frog + e) for d, c, e in ((curve([(-19, 5), (-17, -8), (0, -16), (17, -8), (19, 5), (0, 9)], True) + oval(-9, -15, 6) + oval(9, -15, 6), "#6FAF72", []), (curve([(-11, 5), (0, -3), (11, 5), (0, 8)], True), "#E9F2C4", []), (oval(-9, -16, 3) + oval(9, -16, 3), "#3E4A5E", [move("alpha", 4, (0, 1), (0.9, 0), (0.95, 1), (1, 1), ease="step")]), (curve([(-9, -5), (0, -1), (9, -5), (0, -2)], True), "#4E8A5C", []))]
ripple = lambda x, y, p, r: path(poly(around(0, 0, r, r * 0.36, 12)), None, 0.15, (x, y), stroke="#FFFFFF", width=1.6, moves=[move("scale", 8, 0.1, 1.2, phase=p, ease="line"), move("alpha", 8, (0, 0), (0.08, 0.7), (1, 0), phase=p)])
layers += [ripple(*v) for v in ((0.45, 0.36, 0, 60), (0.45, 0.36, 0.12, 60), (0.66, 0.64, 0.45, 80), (0.66, 0.64, 0.57, 80), (0.34, 0.79, 0.75, 70), (0.5, 0.16, 0.3, 50))]
layers += [{"kind": "scatter", "seed": 3, "count": 50, "cell": 2, "colors": ["#FFFFFF"], "every": [3, 6], "glow": [0, 0.8]}]
write(__file__, layers, ["#B9D8EC", "#BFE0DE", "#C9CDEB", "#AFCBE6"], [0, 0.35, 0.7, 1], L, still=4)
