"""Writes live.json: Beltane and May Day: ribbons go in, ribbons come out. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.74)
q = random.Random(7)
INK = ["#F0607F", "#FFD03F", "#5FB8E8", "#A97FE0", "#6FC47F", "#FF9A5F"]
H_ = -330
def ribbons(k):
    """A silk ribbon from the top of the pole that the wind lifts."""
    s, far = (-1, 1)[k % 2], (150, 104, 58)[k // 2]
    drop = (212, 262, 296)[k // 2]
    return path(ribbon([(0, 0, 3), (s * far * 0.30, drop * 0.36, 4.4), (s * far * 0.62, drop * 0.62, 5), (s * far * 0.80, drop * 0.80, 5), (s * far * 1.06, drop * 0.92, 5), (s * far * 1.0, drop * 1.06, 4), (s * far * 1.16, drop * 1.16, 1.5)]), INK[k], 0.45, A, (0, H_), moves=[move("turn", 6, -2.5, 2.5, -2.5, phase=k / 6)])
layers = [*sun((0.82, 0.13), 32, "#FFF9D8", "#FFF0A8", 3.4), *clouds([(0.09, 440, 1), (0.28, 520, -1)], "#FFFFFF", L, 0.85), path(hills(520, [50, 90, 60, 100]), "#A8D49A", 0.06, (0.2, 0.70), tile=520), path("".join(oval(x, -10, 26, 24) + oval(x + 18, 0, 20, 18) for x in range(10, 420, 60)), "#6FB46A", 0.1, (0, 0.71), tile=420), path("".join(oval(x + a, -14 + b, 3) for x in range(10, 420, 60) for a, b in ((-10, -6), (4, 2), (14, 8), (-2, -16), (20, -2))), "#FFFFFF", 0.11, (0, 0.71), tile=420), path(ALL(-14), "#8FCB6F", 0.2, A), path(oval(0, 12, 160, 40), "#7DBA5F", 0.21, A), path(rect(-6, H_, 12, -H_ + 10), "#FFF6E4", 0.4, A), path("".join(poly([(-6, y), (6, y - 16), (6, y - 6), (-6, y + 10)]) for y in range(H_ + 30, 0, 44)), "#F0607F", 0.41, A), *[ribbons(k) for k in range(6)], *art(A, (0, H_), 0.46, [("".join(leaf(26 * math.cos(a), 8 * math.sin(a), 16, 5, a) for a in [i * 0.4488 for i in range(14)]), "#4F9A4F"), ("".join(oval(30 * math.cos(a), 9 * math.sin(a), 7) for a in [i * 0.8976 for i in range(7)]), "#F0607F"), ("".join(oval(30 * math.cos(a), 9 * math.sin(a), 6) for a in [i * 0.8976 + 0.45 for i in range(7)]), "#FFFFFF")]), *[path("".join(poly([(-6, y), (6, y + w * 16), (6, y + w * 16 + 5), (-6, y + 5)]) for y in range(H_ + 150 + 8 * k, -10, 32)), c, 0.42, A) for k, (c, w) in enumerate((("#5FB8E8", 1), ("#FFD03F", -1), ("#6FC47F", 1)))], *[path("".join(bloom(x, y, 8, 5, 0.62, 0.46, x) for x, y in ((r.uniform(0, 420), r.uniform(70, 250)) for r in [random.Random(k)] for _ in range(14))), c, 0.61, A, tile=420) for k, c in enumerate(("#FFFFFF", "#FFE06F", "#F7A0C0"))], *falling(16, (20, 30), [[(oval(0, 0, 4, 2.6), "#FFFFFF")], [(oval(0, 0, 2.6, 4), "#F7A0C0")]], L, 3, 6, (10, 18), (4, 6), 0.9)]
write(__file__, layers, ["#6FC0EC", "#CDECF0", "#F7F3C8"], [0, 0.4, 0.7], L, still=1)
