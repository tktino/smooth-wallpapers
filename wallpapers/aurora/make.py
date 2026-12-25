"""Writes live.json: northern lights in stepped curtains over a pixel forest. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

r = random.Random(4)

def curtain(wide, rise, bend, seed, share):
    """Upright bars side by side along a wave, like light through a comb. Repeats every `wide` units."""
    q, bar, d = random.Random(seed), 6, ""
    m = wide // bar
    a = [q.random() * 6.28 for _ in range(4)]
    for i in range(m):
        p = i / m * 2 * math.pi
        foot = bend * (math.sin(p + a[0]) + 0.45 * math.sin(2 * p + a[1]))
        top = rise * share * (0.62 + 0.25 * math.sin(3 * p + a[2]) + 0.13 * math.sin(7 * p + a[3]) + 0.14 * q.random())
        d += rect(i * bar, round((foot - top) / 6) * 6, bar, round(top / 6) * 6 + 6 * (share < .5))
    return d

layers = [{"kind": "scatter", "depth": 0, "seed": 3, "count": 110, "cell": 1.5, "colors": ["#FFFFFF", "#BFE3FF", "#8FB8E8"], "every": [3, 9], "glow": [0.15, 0.95], "between": [0, 0.75]}]
for y, wide, rise, bend, seed, inks, every, depth in ((0.30, 540, 190, 26, 5, ("#6A4BD8", "#4C7BE8", "#46C7D8", "#9BF5E0"), 90, 0.08), (0.46, 660, 230, 34, 11, ("#2F9E8F", "#2FCB95", "#5CF0A8", "#D2FFD9"), 70, 0.18), (0.55, 480, 130, 18, 23, ("#8A3FA8", "#D0559F", "#F08FB0", "#FFD9C9"), 60, 0.25)):
    for k, (share, ink) in enumerate(zip((1, 0.72, 0.42, 0.14), inks)):
        layers.append(path(curtain(wide, rise, bend, seed, share), ink, depth, (0, y), tile=wide, alpha=(0.20, 0.24, 0.30, 0.42)[k],
                           moves=[move("x", every, 0, wide, ease="line"), move("alpha", 7 + 2 * k, 0.65, 1, 0.65, phase=k * 0.21 + y)]))
layers.append(path(hills(620, [30, 78, 52, 118, 66, 90, 40, 60]), "#10304A", 0.35, (0.3, 0.80), tile=620))

def forest(w, h, lo, hi, step, seed):
    q, g = random.Random(seed), Grid(w, h)
    x = 0
    while x < w:
        tall = q.randint(lo, hi)
        for j in range(tall):
            half = (j % 5 + j // 4 + 1) * 0.62
            for i in range(int(-half), int(half) + 1):
                g.dot((x + i) % w, h - tall - 4 + j, "a" if i > -half + 1.4 or j % 5 else "b")
        g.box(x, h - 5, 1, 5, "a")
        x += q.randint(*step)
    g.box(0, h - 4, w, 4, "a")
    return g.rows

layers += [pixels(forest(150, 44, 14, 36, (5, 9), 2), {"a": "#0B2337", "b": "#1D4C5C"}, 3, 0.55, (0.5, 0.86), hold=(0.5, 1), tile=True),
           path(rect(-2000, 0, 4000, 900), "#0B2337", 0.55, (0.5, 0.859)),
           pixels(forest(110, 56, 22, 50, (9, 17), 8), {"a": "#061521", "b": "#12384A"}, 4, 0.8, (0.35, 0.985), hold=(0.5, 1), tile=True),
           path(rect(-2000, 0, 4000, 900), "#061521", 0.8, (0.5, 0.984))]
write(__file__, layers, ["#050B20", "#0A1C3C", "#12405A", "#1B6068"], [0, 0.4, 0.75, 1], 54, fps=20, still=12, calm=("#050B20", 0.32, 0.14, 0.85))
