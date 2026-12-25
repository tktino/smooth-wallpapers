"""Writes live.json: Advent: four candles, lit one after another. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 24, (0.5, 0.60), random.Random(5)
rx, ry = 142, 46
sprig = lambda n_, seed: "".join(leaf(rx * math.cos(a) * d, ry * math.sin(a) * d, s.uniform(18, 32), 3.2, s.uniform(-1.9, 1.9)) for s in [random.Random(seed)] for a, d in ((s.random() * 6.28319, s.uniform(0.84, 1.12)) for _ in range(n_)))
spots = [(-84, -16), (84, -16), (-54, 26), (54, 26)]
order = (2, 0, 3, 1)   # the pink one is the third
layers = [path("".join(star(4, 6, 1.6, x, y) for x, y in [(30 + 60 * (i % 6) + 30 * (j % 2), 20 + 46 * j) for j in range(24) for i in range(6)]), "#4A6A8A", 0.02, (0, 0), tile=360, alpha=0.5), path(ALL(60), "#7A4A34", 0.1, A), path("".join(rect(0, y, 420, 2) for y in range(92, 460, 38)), "#633A29", 0.1, A, tile=420), path(rect(-2000, 58, 4000, 5), "#A8704F", 0.1, A), path(oval(0, 34, 176, 40), "#4A2A22", 0.15, A, alpha=0.4),
          path(sprig(120, 1), "#1F5A3F", 0.3, A)]
for i, (x, y) in enumerate(spots):
    c = "#F2A0B8" if i == 3 else "#7A4FA8"
    t = 0.06 + order.index(i) * 0.17
    on = [move("alpha", 24, (0, 0), (t, 0), (t + 0.02, 1), (0.92, 1), (0.97, 0), (1, 0))]
    d = 0.35 if y < 0 else 0.5
    layers += [path(rect(x - 11, y - 96, 22, 96), c, d, A), path(rect(x + 4, y - 96, 7, 96), "#D9829C" if i == 3 else "#5F3A8A", d, A), path(oval(x, y - 96, 11, 3.6), "#FFF3E4", d, A), *flame(A, x, y - 101, 1.15, i * 0.3, round(d + 0.02, 3), 74, on)]
layers += [path(sprig(70, 2).replace("M", "M"), "#2F7A52", 0.40, A), path("".join(leaf(rx * math.cos(a) * d, ry * math.sin(a) * d + 6, q.uniform(18, 30), 3.2, q.uniform(1.0, 5.2)) for a, d in ((q.uniform(0.1, 3.04), q.uniform(0.9, 1.14)) for _ in range(90))), "#3F9562", 0.6, A), path("".join(oval(rx * math.cos(a) + dx, ry * math.sin(a) + 4 + dy, 5) for a in (0.2, 0.75, 1.57, 2.4, 2.95, 3.6, 5.8) for dx, dy in ((0, 0), (8, 3), (3, -7))), "#D9383F", 0.62, A), path("".join(oval(rx * math.cos(a), ry * math.sin(a) + 8, 9, 11) for a in (1.15, 2.0, 0.45)), "#9A6A44", 0.62, A), path("".join(oval(rx * math.cos(a), ry * math.sin(a) + 8 + k * 6, 7, 2) for a in (1.15, 2.0, 0.45) for k in (-1, 0, 1)), "#6B4429", 0.62, A), *falling(20, (18, 28), [[(oval(0, 0, 1.8), "#E8F0FF")]], L, 3, 0, (4, 10), (4, 6), 0.05, 0.6)]
write(__file__, layers, ["#1D3350", "#2F4F6F"], [0, 0.6], L, still=20)
