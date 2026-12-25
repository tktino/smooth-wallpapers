"""Writes live.json: a clearing at night, and the lights that live there. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

def trunks(w, seed, lo, hi, step):
    """Stems from the top to the ground, with roots and a few boughs. Repeats."""
    q, d, x = random.Random(seed), "", 20
    while x < w - 20:
        a, lean = q.uniform(lo, hi), q.uniform(-14, 14)
        d += poly([(x + lean - a * 0.7, -1000), (x + lean + a * 0.7, -1000), (x + a, -60), (x + a * 2.3, 6), (x - a * 2.3, 6), (x - a, -60)])
        x += q.uniform(*step)
    return d
def blades(w, h, seed, tall, count, letters):
    q, g = random.Random(seed), Grid(w, h)
    for _ in range(count):
        x, l, b, c = q.randrange(w), q.uniform(0.35, 1) * tall, q.uniform(-7, 7), q.choice(letters)
        for j in range(int(l)):
            g.dot((x + b * (j / l) ** 2) % w, h - 1 - j, c)
            if j < l * 0.55:
                g.dot((x + 1 + b * (j / l) ** 2) % w, h - 1 - j, c)
    g.box(0, h - 4, w, 4, letters[0])
    return g.rows
def fly(x, y, a, b, every, phase, size, depth):
    q = random.Random(int(x * 1000 + y * 77))
    p1, p2 = q.random() * 6.28, q.random() * 6.28
    m = along(every, lambda t: (a * math.sin(6.28319 * t + p1) + a * 0.4 * math.sin(6.28319 * 3 * t), b * math.sin(6.28319 * 2 * t + p2) + b * 0.4 * math.cos(6.28319 * 3 * t + p1)), 36, phase, False)
    m.append(move("alpha", every / 5, (0, 0.15), (0.2, 1), (0.55, 1), (0.8, 0.15), (1, 0.15), phase=phase * 3))
    return [path(oval(0, 0, size * k), c, depth, (x, y), alpha=o, moves=m) for k, c, o in ((7, "#B8E05A", 0.09), (4.2, "#CDEB6B", 0.16), (2.2, "#E6F78A", 0.35), (1, "#FCFFD6", 1))]
CAP = Grid(17, 14)
CAP.disc(8, 6, 7.4, 5, "a"); CAP.box(0, 8, 17, 6, "."); CAP.box(6, 8, 5, 6, "s"); CAP.box(6, 8, 1, 6, "t"); CAP.box(1, 7, 15, 1, "b")
for x, y in ((4, 4), (9, 3), (12, 5), (7, 6)):
    CAP.box(x, y, 2, 1, "w")
SHROOM = {"a": "#D9573F", "b": "#A83A3A", "s": "#E9DDBE", "t": "#C4B48F", "w": "#FFE9D0"}
layers = [
    *glow("#D6F0C0", 230, 0.05, 7, 0.02, (0.47, 0.2), near=0.12), path(oval(0, 0, 25), "#F3FBDD", 0.02, (0.47, 0.2)),
    path(trunks(420, 3, 4, 8, (26, 60)), "#24564F", 0.08, (0.1, 0.72), tile=420), path(rect(-2000, 0, 4000, 900), "#24564F", 0.08, (0.5, 0.725)),
    *[path(hills(640, [k, k + 18, k + 6, k + 26, k + 10]), "#7FB59A", 0.12, (0.2, 0.74), tile=640, alpha=0.10, moves=[move("x", 80 + 9 * i, 0, 640, ease="line")]) for i, k in enumerate((20, 44, 70))],
    path(trunks(520, 9, 8, 15, (70, 130)), "#143C3B", 0.25, (0.55, 0.79), tile=520), path(hills(520, [4, 20, 10, 26, 8]), "#143C3B", 0.25, (0.55, 0.79), tile=520),
    {"kind": "scatter", "depth": 0.3, "seed": 5, "count": 46, "cell": 2, "colors": ["#CDEB6B", "#F2F7A0"], "every": [2, 6], "glow": [-0.6, 1], "between": [0.42, 0.86]},
    *fly(0.30, 0.42, 46, 26, 23, 0.1, 1.5, 0.35), *fly(0.72, 0.52, 40, 34, 27, 0.5, 1.7, 0.4), *fly(0.46, 0.68, 60, 22, 31, 0.8, 2.2, 0.45),
    path(poly([(-26, -1000), (22, -1000), (28, -300), (34, -90), (62, 8), (90, 20), (-90, 20), (-40, -70), (-34, -300)]), "#0A2426", 0.6, (0.02, 0.88)), path(poly([(-20, -1000), (26, -1000), (32, -90), (70, 20), (-80, 20), (-26, -90)]), "#0A2426", 0.6, (1.0, 0.87)),
    pixels(blades(120, 34, 4, 26, 230, "ab"), {"a": "#0D2F2C", "b": "#1D5A48"}, 3, 0.6, (0.5, 0.90), hold=(0.5, 1), tile=True, moves=[move("x", 7, -2, 2, -2)]), path(rect(-2000, 0, 4000, 900), "#0D2F2C", 0.6, (0.5, 0.898)),
    pixels(blades(100, 40, 14, 32, 170, "ab"), {"a": "#061A1B", "b": "#10403A"}, 4, 0.85, (0.35, 0.995), hold=(0.5, 1), tile=True, moves=[move("x", 6, 3, -3, 3)]),
    pixels(CAP.rows, SHROOM, 4, 0.88, (0.74, 0.965), hold=(0.5, 1)), pixels(CAP.rows, SHROOM, 3, 0.88, (0.74, 0.972), (48, 0), hold=(0.5, 1)),
    *fly(0.58, 0.30, 70, 40, 37, 0.3, 2.6, 0.9), *fly(0.16, 0.78, 34, 30, 29, 0.65, 3, 0.92)]
write(__file__, layers, ["#0C2B33", "#1C5450", "#3C7F68", "#1A4A44"], [0, 0.3, 0.62, 0.9], 48, still=7)
