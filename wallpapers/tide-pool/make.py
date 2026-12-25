"""Writes live.json: a tide pool with a crab, a star and slow light on the water. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, q = 16, random.Random(6)
blob = lambda s, a, b, k=10, lo=0.8: curve([(a * (r := random.Random(s * 31 + i).uniform(lo, 1.08)) * math.cos(6.28319 * i / k), b * r * math.sin(6.28319 * i / k)) for i in range(k)], True)
web = lambda seed: "".join(curve([(x + 34 * math.cos(a) * w, y + 26 * math.sin(a) * w) for a, w in ((i * 1.0472, random.Random(seed * 77 + int(x + y) + i).uniform(0.7, 1.25)) for i in range(6))], True) for y in range(0, 1040, 52) for x in range((y // 52 % 2) * 30, 420, 60))
def rock(x, y, s, a, b, d=0.3):
    return [path(blob(s, a, b), "#4A5A66", d, (x, y), (4, 7), alpha=0.5), path(blob(s, a, b), "#7F8A8C", d, (x, y)), path(blob(s + 1, a * 0.72, b * 0.66), "#9AA5A2", d, (x, y), (-a * 0.1, -b * 0.14))]
def anemone(x, y, r, c, light, p):
    arms = "".join(curve([(r * 0.3 * math.cos(t - 0.14), r * 0.3 * math.sin(t - 0.14)), (r * math.cos(t), r * math.sin(t)), (r * 0.3 * math.cos(t + 0.14), r * 0.3 * math.sin(t + 0.14))], True) for t in [i * 0.3491 for i in range(18)])
    return [path(arms, c, 0.4, (x, y), moves=[move("turn", 8, -6, 7, -6, phase=p), move("scale", 8, 0.94, 1.06, 0.94, phase=p)]), path(arms, light, 0.41, (x, y), moves=[move("turn", 8, 4, 14, 4, phase=p + 0.1), move("scale", 8, 0.62, 0.72, 0.62, phase=p)]), path(oval(0, 0, r * 0.3), c, 0.42, (x, y))]
star = curve([((30 if i % 2 == 0 else 13) * math.sin(math.pi * i / 5), -(30 if i % 2 == 0 else 13) * math.cos(math.pi * i / 5)) for i in range(10)], True)
crab = [("".join(curve([(s * 13, 4 * k - 4), (s * 25, 5 * k - 10), (s * 29, 7 * k - 1)]) for s in (-1, 1) for k in range(3)), None), (curve([(-18, 0), (-12, -11), (0, -13), (12, -11), (18, 0), (10, 9), (-10, 9)], True), "#E8593F"), (curve([(-12, -4), (0, -9), (12, -4), (0, -5)], True), "#FF8A66"), ("".join(oval(s * 22, -15, 8, 6) for s in (-1, 1)), "#E8593F"), ("".join(poly([(s * 22, -15), (s * 19, -24), (s * 26, -23)]) for s in (-1, 1)), "#4FA8B0"), (oval(-5, -14, 2.6) + oval(5, -14, 2.6), "#2A2438")]
walk = [move("x", 16, (0, 0), (0.1, 0), (0.42, 118), (0.6, 118), (0.92, 0), (1, 0)), move("y", 0.5, 0, -1.6, 0)]
fish = lambda s, x, y, c, every, p: [path(curve([(-13, 0), (-4, -5), (10, 0), (-4, 5)], True) + poly([(-10, 0), (-19, -6), (-16, 0), (-19, 6)]), c, 0.45, (x, y), moves=along(every, lambda t: (60 * s * math.sin(6.28319 * (t + p)), 40 * math.cos(6.28319 * (t + p)) + 10 * math.sin(12.5664 * (t + p))), 48))]
layers = [path("".join(oval(q.uniform(0, 420), q.uniform(0, 1000), q.uniform(3, 12), q.uniform(2, 7)) for _ in range(90)), c, 0.05, (0, 0), tile=420, alpha=0.5) for c in ("#D9C79A", "#8FB8A8", "#C9A98A")]
layers += [*rock(0.02, 0.16, 1, 92, 78), *rock(0.98, 0.34, 3, 84, 100), *rock(0.0, 0.62, 5, 74, 88), *rock(0.92, 0.88, 7, 116, 84), *rock(0.26, 0.98, 9, 100, 56), *rock(0.70, 0.03, 11, 90, 50),
           *anemone(0.24, 0.30, 32, "#E86F9A", "#FFB8D0", 0), *anemone(0.80, 0.52, 40, "#6FC88A", "#C8F2B0", 0.3), *anemone(0.20, 0.80, 36, "#A87FE0", "#DCC4FF", 0.6), path(star, "#C8602F", 0.4, (0.60, 0.24), (2, 4), alpha=0.5), path(star, "#F2954B", 0.4, (0.60, 0.24), moves=[move("turn", 16, 0, 12, 0)]), path("".join(oval(r * math.sin(a), -r * math.cos(a), 1.7) for a in [i * 1.2566 for i in range(5)] for r in (8, 15, 22)), "#FFD9A0", 0.41, (0.60, 0.24), moves=[move("turn", 16, 0, 12, 0)]),
           *fish(1, 0.5, 0.42, "#FFC95E", 16, 0), *fish(1, 0.5, 0.42, "#FFE3A0", 16, 0.06), *fish(-1, 0.46, 0.68, "#5F8FD9", 16, 0.4),
           *[path(d, c, 0.5, (0.36, 0.60), moves=walk, **({} if c else {"stroke": "#C8432F", "width": 3})) for d, c in crab],
           *[path(web(s), None, 0.8, (0, 0), tile=420, stroke="#FFFFFF", width=w, alpha=al, moves=[move("x", 8, -9, 9, -9, phase=p), move("y", 16, -12, 12, -12, phase=p), move("alpha", 4, 1, 0.55, 1, phase=p)]) for s, w, al, p in ((1, 2.2, 0.30, 0), (2, 1.4, 0.26, 0.4))],
           *[path(poly(around(0, 0, 50, 50, 12)), None, 0.85, (x, y), stroke="#FFFFFF", width=1.6, moves=[move("scale", 8, 0.05, 1.3, phase=p, ease="line"), move("alpha", 8, (0, 0), (0.06, 0.6), (0.7, 0), (1, 0), phase=p)]) for x, y, p in ((0.62, 0.36, 0), (0.62, 0.36, 0.1), (0.40, 0.88, 0.55))]]
write(__file__, layers, ["#7FC8C4", "#5FB0B8", "#4F9AAE"], [0, 0.5, 1], L, still=3, calm=("#78C2C1", 0.27, 0.11, 0.75))
