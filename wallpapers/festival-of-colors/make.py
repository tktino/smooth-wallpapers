"""Writes live.json: clouds of colored powder that burst and drift. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, q = 12, random.Random(14)
INKS = ["#F2437A", "#FFB02F", "#3FB8E8", "#8A5FE0", "#4FCF7A", "#FF6F3F", "#E85FC8", "#FFD93F"]
def puff(r, m, seed, edge=0.34):
    s = random.Random(seed)
    return "".join(oval(math.cos(a) * r * d, math.sin(a) * r * d * 0.9, r * edge * s.uniform(0.6, 1.2)) for a, d in ((s.random() * 6.28, s.random() ** 0.6 * 0.72) for _ in range(m)))
def burst(x, y, r, p, c, seed):
    """A cloud that opens fast, drifts up and thins out, with grains thrown ahead of it."""
    s = random.Random(seed)
    grow = lambda far, a: [move("scale", 12, (0, 0.05), (0.06, 0.62), (0.16, 0.86), (0.5, far), (1, far * 1.06), phase=-p), move("y", 12, (0, 0), (0.06, -8), (1, -52), phase=-p), move("alpha", 12, (0, 0), (0.012, a), (0.16, a), (0.55, 0), (1, 0), phase=-p)]
    grains = "".join(rect(r * d * math.cos(a) - g / 2, r * d * math.sin(a) - g / 2, g, g) for a, d, g in ((s.random() * 6.28, s.uniform(0.7, 1.35), s.uniform(1.6, 4.4)) for _ in range(46)))
    d = 0.2 + 0.7 * (seed % 3) / 3
    return [path(puff(r, 26, seed), c, d, (x, y), moves=grow(1.12, 0.42)), path(puff(r * 0.72, 20, seed + 50), c, d, (x, y), moves=grow(1.08, 0.75)), path(puff(r * 0.36, 9, seed + 90), "#FFFFFF", d, (x, y), moves=grow(1.2, 0.38)), path(grains, c, d, (x, y), moves=grow(1.35, 0.95))]
SPOTS = [(0.24, 0.30, 120), (0.78, 0.42, 130), (0.40, 0.62, 140), (0.84, 0.78, 120), (0.16, 0.84, 125), (0.62, 0.18, 110), (0.06, 0.55, 105), (0.55, 0.90, 130), (0.92, 0.12, 100), (0.48, 0.44, 125)]
layers = [path("".join(oval(q.uniform(0, 420), q.uniform(0, 1000), q.uniform(1.4, 4)) for _ in range(36)), c, 0.05, (0, 0), tile=420, alpha=0.45) for c in INKS[:5]]
layers += [l for i, (x, y, r) in enumerate(SPOTS) for l in burst(x, y, r, i / 10, INKS[i % 8], i * 7 + 1)]
layers += [*falling(24, (18, 34), [[(oval(0, 0, 2.2), INKS[0])], [(oval(0, 0, 1.8), INKS[2])], [(oval(0, 0, 2.4), INKS[1])]], L, 5, 5, (6, 14), (3, 6), 0.9)]
write(__file__, layers, ["#FFFDF8", "#FFF6EE", "#FFF0F2"], [0, 0.5, 1], L, still=5, calm=("#FFFDF8", 0.28))
