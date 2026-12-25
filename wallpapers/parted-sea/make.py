"""Writes live.json: Passover: the sea opens and a road goes through. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, V = 24, (0.5, 0.46)
def wall(s, k):
    """One side of the water, from far to near."""
    x0, x1 = 16 + 14 * k, 60 + 62 * k
    return poly([(s * x0, 0), (s * (x0 + 16), -16 - 22 * k), (s * 900, -150 - 110 * k), (s * 900, 900), (s * (x1 + 220), 900)])
crest = lambda s, k: curve([(s * (30 + 14 * k), -16 - 22 * k), (s * (90 + 14 * k), -46 - 30 * k), (s * (170 + 14 * k), -58 - 40 * k), (s * (320 + 14 * k), -86 - 60 * k)])
swim = lambda s, y, c, z, p: art(V, (0, 0), 0.4, [(curve([(-14 * z, 0), (-2 * z, -7 * z), (12 * z, 0), (-2 * z, 7 * z)], True) + poly([(-12 * z, 0), (-21 * z, -7 * z), (-21 * z, 7 * z)]), c)], along(24, lambda t: (s * (128 + 24 * math.sin(6.28319 * t)), y + 26 * math.cos(6.28319 * t)), 32, p), alpha=0.7)
walk = random.Random(5)
crowd = [(walk.uniform(-1, 1), walk.uniform(0, 1)) for _ in range(46)]
sizes = lambda v: 2 + 10 * v ** 1.6
layers = [*sun((0.5, 0.40), 36, "#FFF6D0", "#FFE48F", 4.2, off=(0, 0)), *clouds([(0.08, 460, 1), (0.18, 540, -1)], "#5F6FA0", L, 0.6, 0.05, 1.7), path(hills(480, [14, 30, 18, 36]), "#C98F6B", 0.08, (0.2, 0.465), tile=480), path(poly([(-26, 0), (26, 0), (330, 520), (-330, 520)]), "#E3B87F", 0.1, V), path("".join(oval((a - 0.5) * (52 + 1.1 * y), y, 3 + y / 40, 1 + y / 160) for a, y in ((walk.random(), walk.uniform(10, 440)) for _ in range(60))), "#C99A63", 0.11, V),
          *[l for k, c, t in ((0, "#2F8FA8", "#BFEFF2"), (1, "#1F6F98", "#8FDCE8"), (2, "#175483", "#5FB8D9")) for l in [path(wall(1, k) + wall(-1, k), c, 0.2 + 0.05 * k, V, moves=[move("y", 6, 0, -5, 0, phase=k / 3)]), path(crest(1, k) + crest(-1, k), None, 0.2 + 0.05 * k, V, stroke=t, width=4 + 2 * k, moves=[move("y", 6, 0, -5, 0, phase=k / 3)]), path("".join(oval(s * (40 + 14 * k + i * 34), -26 - 24 * k - i * 12 + (i % 2) * 5, 5 + 2 * k) for s in (-1, 1) for i in range(8)), "#FFFFFF", 0.2 + 0.05 * k, V, moves=[move("y", 6, 0, -9, 0, phase=k / 3 + 0.1), move("scale", 6, 1, 1.02, 1, phase=k / 3)])]],
          *swim(1, 150, "#7FD0E0", 1.0, 0), *swim(-1, 190, "#7FD0E0", 1.3, 0.4), *swim(1, 260, "#A8E3EA", 1.5, 0.7), *swim(-1, 90, "#A8E3EA", 0.8, 0.2),
          *[path("".join(oval(a * (12 + 26 * v), 6 + 150 * v ** 1.5 - sizes(v) * 2.4, sizes(v) * 0.42) + curve([(a * (12 + 26 * v) - sizes(v) * 0.62, 6 + 150 * v ** 1.5), (a * (12 + 26 * v) - sizes(v) * 0.4, 6 + 150 * v ** 1.5 - sizes(v) * 2), (a * (12 + 26 * v) + sizes(v) * 0.4, 6 + 150 * v ** 1.5 - sizes(v) * 2), (a * (12 + 26 * v) + sizes(v) * 0.62, 6 + 150 * v ** 1.5)]) + "Z" for i, (a, v) in enumerate(sorted(crowd, key=lambda z: z[1])) if i % 4 == j), c, 0.35, V, moves=[move("y", 1.5, 0, -1.4, 0, phase=j / 4)]) for j, c in enumerate(("#6B3A3F", "#F2E3C4", "#3F5A86", "#A8543F"))]]
write(__file__, layers, ["#3F4F8F", "#C98F9A", "#FFD9A0"], [0, 0.28, 0.46], L, still=1)
