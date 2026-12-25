"""Writes live.json: Palm Sunday: green palms that wave under a gate in the sun. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, q = 12, random.Random(3)
def palm(x, y, a, s, c, d, p):
    """A long leaf with many fingers, from its foot at x, y."""
    m = [move("turn", 4, a - 4, a + 5, a - 4, phase=p)]
    ribs = "".join(leaf(0, -24 * s - i * 11 * s, (74 - abs(i - 5) * 6) * s, 3.6 * s, w * (0.95 - i * 0.04)) for i in range(15) for w in (-1, 1))
    return [path(ribs, c, d, (x, y), moves=m), path(poly([(-2.4 * s, 30), (2.4 * s, 30), (0.6, -200 * s), (-0.6, -200 * s)]), "#D9C97A", d, (x, y), moves=m)]
G = (0.5, 0.66)
arch = lambda x, w, h: "M" + f"{n(x - w)} 0L{n(x - w)} {n(-h)}" + curve([(x - w, -h), (x - w * 0.7, -h - w * 0.72), (x, -h - w), (x + w * 0.7, -h - w * 0.72), (x + w, -h)])[len(f"M{n(x - w)} {n(-h)}"):] + f"L{n(x + w)} 0Z"
layers = [*sun((0.5, 0.40), 50, "#FFF6D0", "#FFE9A0", 3.6), *clouds([(0.12, 440, 1), (0.26, 520, -1)], "#FFFFFF", L, 0.7), path(hills(520, [40, 70, 50, 84]), "#E8CFA0", 0.08, (0.2, 0.64), tile=520),
          *art(G, (0, 0), 0.2, [(rect(-2000, -92, 4000, 130) + rect(-86, -196, 172, 230), "#E3C08F"), ("".join(rect(x, y, 26, 2) for x, y in [(q.uniform(-200, 180), q.uniform(-84, 0)) for _ in range(26)]) + "".join(rect(q.uniform(-80, 50), y, 26, 2) for y in range(-184, -90, 16)), "#CDA673"), ("".join(rect(x, -108, 16, 18) for x in range(-300, 300, 28) if abs(x + 8) > 90) + "".join(rect(x, -212, 16, 18) for x in range(-86, 84, 26)), "#E3C08F"), (arch(0, 46, 90), "#8A5F45"), (arch(0, 38, 88), "#FFE9B8")]),
          path(ALL(0), "#D9B07F", 0.3, G), path(poly([(-40, 0), (40, 0), (170, 340), (-170, 340)]), "#F2D9A8", 0.3, G), *[path("".join(leaf(q.uniform(-60, 60) * (1 + y / 160), y, 52, 7, q.uniform(1, 2.2)) for y in range(k * 14 + 20, 300, 42)), c, 0.32, G) for k, c in enumerate(("#7FA85A", "#5F9050", "#A0BC6A"))],
          *art((0.5, 0.60), (0, 0), 0.25, [(curve([(-9, -5), (0, 0), (9, -5), (0, 4)], True), "#FFFFFF")], along(12, lambda t: (90 * math.sin(6.28319 * t), 24 * math.sin(12.5664 * t) - 150), 32, turn=False)),
          *palm(0.02, 0.86, 24, 1.0, "#6FA058", 0.6, 0), *palm(0.98, 0.84, -26, 1.05, "#6FA058", 0.6, 0.3), *palm(0.16, 1.0, 10, 1.15, "#4F8A4A", 0.7, 0.5), *palm(0.86, 1.0, -12, 1.2, "#4F8A4A", 0.7, 0.8), *palm(-0.04, 1.02, 34, 1.3, "#3A7040", 0.8, 0.2), *palm(1.04, 1.02, -36, 1.3, "#3A7040", 0.8, 0.6), *palm(0.50, 1.10, 2, 0.95, "#3A7040", 0.8, 0.4)]
write(__file__, layers, ["#8FD0E8", "#D9EEDC", "#FFF0C4"], [0, 0.35, 0.62], L, still=1)
