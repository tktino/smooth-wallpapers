"""Writes live.json: a pixel campfire that never goes out. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

F, L = (0.5, 0.80), 12
def flame(k, m=8):
    g, w = Grid(28, 34), 2 * math.pi * k / m
    for x in range(28):
        e = 1 - abs((x - 13.5) / 12) ** 1.7
        if e > 0:
            tall = e * (17 + 5 * math.sin(w + x * 0.8) + 5 * math.sin(2 * w - x * 1.25 + 1)) + 7 * max(0, 1 - abs(x - 13.5 - 3 * math.sin(w)) / 4)
            for c, f in (("r", 1), ("o", 0.76), ("y", 0.5), ("w", 0.25)):
                if f > 0.3 or abs(x - 13.5) < 7:
                    g.box(x, 34 - tall * f, 1, tall * f + 1, c)
    return g.rows
q = random.Random(4)
logs = Grid(44, 14)
for i in range(38):
    logs.box(3 + i, 3 + i * 0.22, 1, 4, "a"); logs.box(3 + i, 11 - i * 0.22, 1, 4, "b")
    if i % 7 < 3:
        logs.dot(3 + i, 4 + i * 0.22, "c")
for x, y in ((3, 4), (40, 12), (3, 12), (40, 4)):
    logs.disc(x, y, 1.6, 1.6, "d")
stones = Grid(64, 10)
for i in range(9):
    stones.disc(5 + i * 6.8, 6 + (i % 2), 3.4, 2.6, "s"); stones.box(3 + i * 6.8, 4 + (i % 2), 3, 1, "t")
ember = lambda i: path(rect(-1.6, -1.6, 3.2, 3.2), q.choice(["#FFD27A", "#FF9A4B", "#FFF0B8"]), 0.75, F, (q.uniform(-28, 28), -50), moves=[
    move("y", (e := q.choice([3, 4, 6])), 0, -q.uniform(180, 320), phase=(p := q.random()), ease="line"), move("x", e, 0, q.uniform(-18, 18), q.uniform(-30, 30), phase=p), move("x", 2, -5, 5, -5, phase=p), move("alpha", e, (0, 0), (0.08, 1), (0.6, 0.8), (1, 0), phase=p)])
beat = [move("alpha", 1.5, 0.8, 1, 0.86, 0.95, 0.8), move("scale", 2, 1, 1.05, 0.98, 1.03, 1)]
tent = lambda x, s: [path(poly([(0, 0), (70 * s, -96 * s), (150 * s, 0)]), "#B8563F", 0.45, F, (x, -2)), path(poly([(70 * s, -96 * s), (150 * s, 0), (182 * s, -14 * s), (96 * s, -100 * s)]), "#7C3440", 0.45, F, (x, -2)), path(poly([(70 * s, -84 * s), (46 * s, 0), (100 * s, 0)]), "#FFC46B", 0.45, F, (x, -2), moves=beat[:1]), path(poly([(70 * s, -84 * s), (70 * s, 0), (100 * s, 0)]), "#E58A4B", 0.45, F, (x, -2), moves=beat[:1])]
layers = [
    {"kind": "scatter", "seed": 3, "count": 130, "cell": 1.5, "colors": ["#FFFFFF", "#BFD0FF", "#FFE3C0"], "every": [2, 6], "glow": [0.1, 0.95], "between": [0, 0.62]},
    path(oval(0, 0, 22), "#FFF6DA", 0.02, (0.78, 0.12)), path(oval(-9, -4, 20), "#12183C", 0.02, (0.78, 0.12)),
    path(hills(560, [60, 120, 80, 170, 96, 140, 70]), "#1D2650", 0.1, (0.3, 0.72), tile=560),
    pixels(pines(150, 60, 24, 52, (6, 11), 3), {"a": "#141C3C", "b": "#27305C"}, 3, 0.25, (0.5, 0.76), hold=(0.5, 1), tile=True),
    pixels(pines(110, 64, 34, 58, (13, 24), 9), {"a": "#0E1430", "b": "#33294A"}, 4, 0.4, (0.3, 0.785), hold=(0.5, 1), tile=True), path(ALL(), "#1B1730", 0.4, (0.5, 0.784)),
    *glow("#FF8A3C", 210, 0.055, 7, 0.42, F, (0, -30), beat, near=0.15), path(oval(0, 0, 190, 26), "#6B3A34", 0.44, F, (0, 8), alpha=0.7, moves=beat[:1]), path(oval(0, 0, 110, 15), "#A8593C", 0.44, F, (0, 8), alpha=0.7, moves=beat[:1]),
    *tent(-206, 1.0), pixels(stones.rows, {"s": "#4A4560", "t": "#8A6A70"}, 3, 0.5, F, (0, 2)), pixels(logs.rows, {"a": "#6B3F2E", "b": "#55301F", "c": "#A8633A", "d": "#D99A5E"}, 3, 0.55, F, (0, -10)),
    *frames([flame(k) for k in range(8)], {"r": "#E2472E", "o": "#FF8A2E", "y": "#FFC84A", "w": "#FFF6CF"}, 4, 1, 0.6, F, (0, -8), (0.5, 1)), *[ember(i) for i in range(12)],
    path(hills(420, [10, 26, 14, 34, 18]), "#0B0A1C", 0.85, (0.4, 0.975), tile=420)]
write(__file__, layers, ["#0A0F2C", "#1A2250", "#3A2C5C"], [0, 0.45, 0.78], L, fps=24, still=2)
