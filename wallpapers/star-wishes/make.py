"""Writes live.json: Tanabata: paper wishes on bamboo, while two stars meet across the Milky Way. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 24
q = random.Random(9)
INK = ["#F28AB0", "#FFD84F", "#6FC4E8", "#A98AE8", "#8FD08A", "#FF9F6B"]
def bamboo(x, a, s, p, d):
    m = [move("turn", 8, a - 0.8, a + 0.8, a - 0.8, phase=p)]
    joint = range(0, 900, 74)
    return [path("".join(rect(-5 * s, -y - 72, 10 * s, 70) for y in joint), "#5FA05F", d, (x, 1.04), moves=m), path("".join(rect(-6 * s, -y - 3, 12 * s, 4) for y in joint), "#B8D98A", d, (x, 1.04), moves=m), path("".join(leaf(0, -y - 72, q.uniform(44, 74) * s, 6 * s, w * q.uniform(0.9, 2.1)) for y in joint if y > 150 for w in (-1, 1, -1, 1)), "#3F8A56", d, (x, 1.04), moves=m)]
def wish(x, y, c, p, s=1.0):
    m = [move("turn", 4, -8, 8, -8, phase=p)]
    return art((x, y), (0, 0), 0.6, [(rect(-0.6, 0, 1.2, 22 * s), "#FFFFFF"), (rect(-9 * s, 20 * s, 18 * s, 62 * s), c), ("".join(rect(-1 * s + o * s, (28 + 8 * i) * s, 2 * s, 5 * s) for i in range(6) for o in ((0,) if i % 2 else (-3, 3))), "#4A3A6B")], m)
way = [(q.gauss(0, 1), q.uniform(-1.3, 1.3)) for _ in range(270)]
river = lambda k: "".join(dot(v * 250 + u * 44, v * -330 + u * 26, 0.8 + (i % 3) * 0.5) for i, (u, v) in enumerate(way) if i % 3 == k)
layers = [*stars(190, 11, 1.0), *[path(ribbon([(-330, 440, w * 0.7), (-160, 220, w), (0, 0, w * 1.15), (160, -220, w), (330, -440, w * 0.7)]), c, 0.03, (0.5, 0.40), alpha=0.16) for w, c in ((120, "#5F6FD0"), (84, "#7F8FE8"), (48, "#C4B8F7"))], *[path(river(k), c, 0.05, (0.5, 0.40), moves=[move("alpha", 6, 0.35, 1, 0.35, phase=k / 3)]) for k, c in enumerate(("#FFFFFF", "#FFE9C4", "#C4D9FF"))],
          *[l for at, c, dx, dy in (((0.5, 0.40), "#FFD0E0", -104, -64), ((0.5, 0.40), "#BFE3FF", 104, 64)) for l in [path(oval(0, 0, 26), c, 0.1, at, alpha=0.25, moves=[move("x", 24, dx, dx * 0.16, dx), move("y", 24, dy, dy * 0.16, dy), move("scale", 3, 1, 1.2, 1)]), path(star(4, 22, 4.4), "#FFFFFF", 0.1, at, moves=[move("x", 24, dx, dx * 0.16, dx), move("y", 24, dy, dy * 0.16, dy), move("scale", 3, 1, 1.2, 1)])]], path(hills(480, [20, 50, 28, 60]), "#1A1F4F", 0.2, (0.2, 0.96), tile=480), *bamboo(0.02, 8, 1.1, 0, 0.5), *bamboo(0.99, -9, 1.0, 0.5, 0.5), *[l for i, (x, y) in enumerate(((0.10, 0.42), (0.91, 0.40), (0.14, 0.68), (0.86, 0.66))) for l in wish(x, y, INK[i % 6], i * 0.29 % 1, 1.0 if i % 2 else 0.86)], *[l for x, p, c, e in ((0.36, 0.1, "#F28AB0", "#FFE3EC"), (0.66, 0.6, "#6FC4E8", "#E3F7FF")) for l in art((x, 0.70), (0, 0), 0.65, [(rect(-0.7, -40, 1.4, 40), "#FFFFFF"), (oval(0, 12, 21) + "".join(rect(-18 + 7.4 * i, 26, 5, 74 + (i % 2) * 14) for i in range(5)), c), ("".join(bloom(a, b, 6) for a, b in ((-9, 6), (8, 4), (0, 18), (-1, 0))), e)], [move("turn", 6, -4, 4, -4, phase=p)])]]
write(__file__, layers, ["#0C0F3A", "#23246B", "#3F3A85"], [0, 0.55, 1], L, still=11, calm=("#0C0F3A", 0.32, 0.12))
