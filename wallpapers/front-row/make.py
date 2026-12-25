"""Writes live.json: A concert: lights sweep over raised hands. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.60)
q = random.Random(21)
beam = lambda x, c, p, a, b: path(poly([(-5, 0), (5, 0), (64, 520), (-64, 520)]), c, 0.12, (0.5, 0.30), (x, 0), alpha=0.26, moves=[move("turn", 6, a, b, a, phase=p)])
def crowd(y, count, size, c, d, p, seed):
    f = random.Random(seed)
    s, hands = "", ""
    for i in range(count):
        x = (i + 0.5) * 360 / count + f.uniform(-6, 6)
        h = f.uniform(-6, 6)
        s += oval(x, h, size * 0.62, size * 0.74) + poly(rounded(x - size * 1.15, h + size * 0.72, size * 2.3, 400, size * 0.7))
        if f.random() < 0.62:
            w = f.choice([-1, 1]) * size * 0.8
            s += ribbon([(x + w, h + size * 1.6, size * 0.34), (x + w * 1.5, h - size * 0.5, size * 0.26), (x + w * 1.2, h - size * 2.1, size * 0.2)]) + oval(x + w * 1.2, h - size * 2.3, size * 0.3)
    return path(s, c, d, (0, y), tile=360, moves=[move("y", 1.5, 0, -size * 0.22, 0, phase=p)])
sticks = lambda y, count, c, d, p, seed, size: (lambda f: [path("".join(poly(rounded(x - 2.4 * size, h - 26 * size, 4.8 * size, 26 * size, 2)) for x, h in f), c, d, (0, y), tile=360, moves=[move("turn", 3, -5, 5, -5, phase=p)]), path("".join(oval(x, h - 13 * size, 10 * size, 18 * size) for x, h in f), c, round(d - 0.005, 3), (0, y), tile=360, alpha=0.2, moves=[move("turn", 3, -5, 5, -5, phase=p)])])([(random.Random(seed * 100 + i).uniform(0, 360 / count - 8) + i * 360 / count + 4, random.Random(seed * 77 + i).uniform(-14, 10)) for i in range(count)])
screen = [path(rect(-128, -150, 256, 128), "#0E0A24", 0.1, A), path(rect(-122, -144, 244, 116), "#3A1F7A", 0.11, A)] + [path(rect(-3.6, -y, 7.2, y), c, 0.115, A, (x, -32), moves=[move("scale", 1.5, 0.75, 1, 0.8, 1.06, 0.75, phase=p)]) for x, y, c, p in [(-108 + i * 18, 26 + 60 * abs(math.sin(i * 1.3 + 0.6)), ("#FF5FA8", "#B86FFF", "#5FC8FF")[i % 3], (i * 0.31) % 1) for i in range(13)]]
layers = [*glow("#8A4FFF", 280, 0.10, 6, 0.03, A, (0, -70), [move("alpha", 3, 0.7, 1, 0.7)], near=0.3), *screen, path(rect(-2000, -12, 4000, 16) + "".join(rect(x, 0, 0, 0) for x in ()), "#2A2050", 0.10, (0.5, 0.30)), path("".join(poly([(x, -12), (x + 15, 4), (x + 18, 4), (x + 3, -12)]) + poly([(x + 15, -12), (x + 18, -12), (x + 33, 4), (x + 30, 4)][::-1]) for x in range(0, 360, 30)), "#4A3A80", 0.11, (0, 0.30), tile=360),
          beam(-150, "#FF5FA8", 0, -34, 6), beam(-76, "#5FC8FF", 0.3, -24, 20), beam(0, "#FFE08A", 0.6, -20, 20), beam(76, "#5FC8FF", 0.2, -20, 24), beam(150, "#FF5FA8", 0.5, -6, 34), path("".join(oval(x, 8, 8, 5) for x in (-150, -76, 0, 76, 150)), "#FFF6E0", 0.13, (0.5, 0.30)),
          path(rect(-2000, -22, 4000, 60), "#17102F", 0.14, A), path(rect(-2000, -22, 4000, 4), "#B86FFF", 0.15, A, moves=[move("alpha", 1.5, 1, 0.5, 1)]),
          *sticks(0.70, 9, "#FF8AC8", 0.2, 0, 1, 0.8), crowd(0.71, 9, 13, "#3F2A78", 0.21, 0, 1), *sticks(0.79, 7, "#7FE0FF", 0.3, 0.3, 2, 1.1), crowd(0.80, 7, 18, "#271A54", 0.31, 0.35, 2), crowd(0.92, 5, 27, "#120B2C", 0.41, 0.7, 5), *falling(22, (24, 40), [[(rect(-3, -1.6, 6, 3.2), "#FF8AC8")], [(rect(-1.8, -3, 3.6, 6), "#FFE08A")]], L, 3, 0, (8, 16), (3, 4), 0.6)]
write(__file__, layers, ["#0F0A28", "#251456", "#4A1F78"], [0, 0.4, 0.75], L, still=0.6)
