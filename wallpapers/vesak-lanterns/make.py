"""Writes live.json: Vesak: paper lanterns under the full moon of May. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.62)
def lantern(x, y, s, c, light, p, d):
    """A star of folded paper with tails, as they hang in Sri Lanka in May."""
    m = [move("turn", 6, -4, 4, -4, phase=p), move("y", 8, 0, -4, 0, phase=p)]
    z = lambda l: [(a * s, b * s) for a, b in l]
    at = (x, y)
    return [path(rect(-0.8, -900, 1.6, 900 - 40 * s), "#4A5F98", d, at, moves=m), *art(at, (0, 0), d, [(poly(z([(-34, -20), (-20, -34), (20, -34), (34, -20), (34, 20), (20, 34), (-20, 34), (-34, 20)])), c), (poly(z([(-18, -18), (18, -18), (18, 18), (-18, 18)])) + "".join(poly(z([(a * 34, b * 20), (a * 20, b * 34), (a * 22, b * 22)])) for a in (-1, 1) for b in (-1, 1)), light), ("".join(poly(z([(a * 34, b * 34 - 9 * (a != 0)), (a * 34 + 16 * a, b * 34 + 16 * b), (a * 34 + 0, b * 34 + 9 * (a != 0))]) if a else z([(-9, b * 34), (0, b * 50), (9, b * 34)])) for a, b in ((1, 0), (-1, 0), (0, -1))) + "".join(ribbon([(t * s, 32 * s, 3 * s), ((t + 4) * s, 56 * s, 2.6 * s), ((t - 3) * s, 84 * s, 1.6 * s)]) for t in (-24, -8, 8, 24)), light)], m), path(oval(0, 0, 62 * s), light, d, at, alpha=0.16, moves=m + [move("alpha", 4, 0.6, 1, 0.6, phase=p)])]
stupa = [(0, -196), (3, -150), (12, -132), (14, -118), (44, -108), (68, -72), (72, -34), (84, -30), (88, -12), (108, -8), (112, 16)]
layers = [*stars(150, 4, 0.6), *glow("#FFF3C4", 200, 0.10, 6, 0.02, (0.5, 0.36), near=0.36), path(oval(0, 0, 62), "#FFF6D8", 0.03, (0.5, 0.36)), path(oval(-20, -12, 11) + oval(18, 16, 14) + oval(-4, 30, 6), "#F2E2B8", 0.03, (0.5, 0.36)), path(hills(480, [30, 70, 40, 84]), "#26386F", 0.08, (0.2, 0.63), tile=480), *art(A, (0, 0), 0.2, [(poly(sides(stupa)), "#F7F2FF"), (poly([(x, y) for x, y in stupa] + [(30, 16), (26, -40), (10, -100)]), "#D3CCE8"), (rect(-114, -10, 228, 4) + rect(-90, -32, 180, 4) + rect(-70, -54, 140, 3), "#B8AED9"), (oval(0, -200, 4) + poly([(-3, -150), (3, -150), (0, -198)]), "#F2C04B")]), path(ALL(16), "#16244F", 0.3, A), path(ALL(80), "#1F3F7A", 0.32, A), *[path("".join(oval(x, 60 + y, 3, 4.4) for x, y in [(i * 13 % 420, (i * 29) % 34) for i in range(60)] if (x // 13) % 3 == k), "#FFC95F", 0.33, A, tile=420, moves=[move("alpha", 1.5, 1, 0.6, 0.9, 1, phase=k / 3)]) for k in range(3)],
          *lantern(0.20, 0.22, 1.0, "#D9405F", "#FFC4A8", 0, 0.5), *lantern(0.80, 0.18, 1.1, "#2F8FC8", "#C4F0FF", 0.4, 0.5), *lantern(0.10, 0.44, 0.72, "#F2A92F", "#FFF0B0", 0.7, 0.4), *lantern(0.92, 0.44, 0.78, "#5FAF5F", "#E3FFC4", 0.2, 0.4), *[l for x, y, s, p in ((-90, 150, 0.9, 0), (76, 176, 1.1, 0.5)) for l in art(A, (x, y), 0.6, [(oval(0, 8 * s, 44 * s, 9 * s), "#2F6F5F"), ("".join(leaf(0, 10 * s, 44 * s, 9 * s, a) for a in (-1.2, -0.6, 0, 0.6, 1.2)), "#F7B8CC"), ("".join(leaf(0, 10 * s, 32 * s, 8 * s, a) for a in (-0.8, -0.3, 0.3, 0.8)), "#FFE8EE")], [move("y", 6, 0, -3, 0, phase=p)])]]
write(__file__, layers, ["#0F1848", "#2A3A80", "#5F5FA8"], [0, 0.4, 0.62], L, still=1, calm=("#141E50", 0.27, 0.11, 0.75))
