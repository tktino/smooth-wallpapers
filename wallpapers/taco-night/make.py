"""Writes live.json: Three tacos, lime and a string of paper flags. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.66)
q = random.Random(3)
def taco(x, y, s, t, seed):
    f = random.Random(seed)
    z = lambda l: [(a * s, b * s) for a, b in l]
    dome = [(math.cos(math.radians(v)), math.sin(math.radians(v))) for v in range(180, 361, 6)]
    back = [(74 * a, 74 * b) for a, b in dome]
    rim = [(62 * a, 66 * b - 8) for a, b in dome]
    lett = "".join(oval(a * 66 * s, (b * 68 - 7) * s, f.uniform(9, 12) * s, f.uniform(8, 11) * s) for a, b in dome[1:-1:2])
    lett2 = "".join(oval(a * 62 * s, (b * 63 - 7) * s, f.uniform(6, 8) * s) for a, b in dome[2:-1:3])
    meat = "".join(oval(a * 56 * s, (b * 57 - 6) * s, f.uniform(7, 9.5) * s) for a, b in dome[1:-1:2])
    tom = "".join(poly(z([(a * 63 - 5, b * 63 - 11), (a * 63 + 5, b * 63 - 13), (a * 63 + 6, b * 63 - 3), (a * 63 - 4, b * 63 - 2)])) for a, b in dome[3:-2:5])
    cheese = "".join(ribbon([(a * 60 * s, (b * 61 - 13) * s, 1.4 * s), (a * 55 * s + 3 * s, (b * 54 - 2) * s, 1.8 * s)]) for a, b in dome[2:-1:3])
    spots = "".join(oval(f.uniform(-46, 46) * s, f.uniform(-36, -6) * s, f.uniform(2, 4.4) * s, f.uniform(1.4, 3) * s) for _ in range(12))
    return art(A, (x, y), 0.5 + y / 2000, [(poly(z(back)), "#D99A3F"), (lett, "#5FA83F"), (lett2, "#8FD05F"), (meat, "#8A4A2C"), (tom, "#E8453A"), (cheese, "#FFD45F"), (poly(z([(60 * a, 54 * b + 2) for a, b in dome])), "#F2C063"), (spots, "#D99A3F"), (ribbon(z([(-60, 2)]) and [(60 * a * s, (54 * b + 2) * s, 1.4 * s) for a, b in dome[2:-2]]), "#FFDC93")], [move("turn", 6, t - 1.4, t + 1.4, t - 1.4, phase=seed / 5), move("y", 3, 0, -2, 0, phase=seed / 4)])
flag = lambda y, c, k: path("".join(poly([(x, 0), (x + 46, 0), (x + 46, 34), (x + 38, 28), (x + 30, 34), (x + 23, 28), (x + 16, 34), (x + 8, 28), (x, 34)]) for x in (4 + k * 60,)), c, 0.2, (0, y), tile=360, moves=[move("y", 6, 0, 2, 0, phase=k / 6)])
lime = lambda x, y, r, t: art(A, (x, y), 0.7, [(oval(0, 0, r), "#4F9A3F"), (oval(0, 0, r * 0.9), "#E9F7C0"), ("".join(poly([(r * 0.1 * math.cos(a), r * 0.1 * math.sin(a))] + [(r * 0.8 * math.cos(a + k), r * 0.8 * math.sin(a + k)) for k in (-0.3, -0.15, 0, 0.15, 0.3)]) for a in [t + i * math.pi / 4 for i in range(8)]), "#A8D94F")])
layers = [*glow("#FFC46B", 240, 0.10, 6, 0.03, A, (0, -40), near=0.35), *[flag(0.31, c, k) for k, c in enumerate(("#F2437A", "#FFC03F", "#3FB8A0", "#FF7F3F", "#8F6FE0", "#5FC45F"))], path(rect(-2000, -1.5, 4000, 3), "#F7E6C8", 0.21, (0.5, 0.31)),
          path(rect(-2000, 54, 4000, 900), "#2F6F78", 0.3, A), path("".join(poly([(x, 54), (x + 30, 84), (x, 114), (x - 30, 84)]) for x in range(0, 360, 60)), "#3F8F94", 0.31, (0, 0.66), tile=360), path("".join(poly([(x, 70), (x + 14, 84), (x, 98), (x - 14, 84)]) for x in range(0, 360, 60)), "#FFD070", 0.32, (0, 0.66), tile=360), path(rect(-2000, 114, 4000, 6), "#F2E3C8", 0.32, A),
          path(oval(4, 66, 172, 24), "#1F4F58", 0.35, A, alpha=0.6), path(oval(0, 56, 172, 24), "#C8553F", 0.36, A), path(oval(0, 51, 172, 23), "#E8785A", 0.36, A), path(oval(0, 50, 150, 18), "#F7E6D0", 0.37, A), *taco(-88, 34, 0.98, -9, 1), *taco(90, 34, 0.98, 9, 2), *taco(0, 54, 1.12, 0, 3), *lime(-122, 150, 27, 0.2), *lime(-74, 172, 21, 0.6),
          *art(A, (104, 158), 0.7, [(curve([(-46, -14), (-40, 16), (-20, 28), (20, 28), (40, 16), (46, -14)]) + "Z", "#3A3A48"), (oval(0, -14, 46, 13), "#50505F"), (oval(0, -13, 40, 10), "#D9402F"), ("".join(oval(x, y, 4, 2.4) for x, y in ((-20, -14), (-4, -9), (12, -16), (24, -11), (-10, -18))), "#F28A5F"), ("".join(oval(x, y, 2.4, 1.6) for x, y in ((-26, -10), (4, -14), (18, -8))), "#7FC45F")])]
write(__file__, layers, ["#3A1F5A", "#8A2F5F", "#E8784F"], [0, 0.34, 0.66], L, still=1)
