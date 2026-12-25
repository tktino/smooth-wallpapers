"""Writes live.json: Bubble tea with pearls that rise and sink. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.62)
q = random.Random(9)
W_ = lambda y: 76 - 0.12 * (y + 130)                            # half the width of the cup at y
wall = lambda k, a, b, r: poly([(-W_(a) + k, a), (W_(a) - k, a), (W_(b - r) - k, b - r)] + [(W_(b - r) - k - r + r * math.cos(v), b - r + r * math.sin(v)) for v in [i * math.pi / 12 for i in range(1, 7)]] + [(-W_(b - r) + k + r - r * math.sin(v), b - r + r * math.cos(v)) for v in [i * math.pi / 12 for i in range(0, 6)]] + [(-W_(b - r) + k, b - r)])
def swirl(y, deep, low, seed):
    """Milk that hangs down into the tea, exactly as wide as the cup."""
    f = random.Random(seed)
    k = [(-1 + i / 5, y + (deep if i % 2 else 0) * f.uniform(0.6, 1)) for i in range(11)]
    edge = []
    for (a, b), (c, d) in zip(k, k[1:]):
        for s in range(6):
            u = s / 6
            edge.append((a + (c - a) * u, b + (d - b) * (u * u * (3 - 2 * u))))
    edge.append(k[-1])
    return poly([(-W_(low) + 7, low), (W_(low) - 7, low)] + [(v * (W_(w) - 7), w) for v, w in edge[::-1]])
pearls = [(x + (r % 2) * 7 - 3.5, 150 - r * 12.4) for r in range(4) for x in range(-28, 32, 14)]
fly = [(-46, 0.1, 8, 120), (44, 0.4, 6, 130), (-50, 0.6, 12, 90), (48, 0.8, 8, 80), (-36, 0.3, 6, 40), (34, 0.9, 12, 46)]
layers = [path("".join(oval(x, y, 26) for x in (0, 120) for y in range(-600, 600, 120)) + "".join(oval(x + 60, y + 60, 26) for x in (0, 120) for y in range(-600, 600, 120)), "#FFD9E3", 0.02, (0, 0.5), tile=240, alpha=0.7, moves=[move("x", 24, 0, 240, ease="line")]), path(oval(0, -10, 168), "#FFEFF3", 0.05, A), path(oval(0, 170, 78, 11), "#E8A0B8", 0.1, A, alpha=0.6),
          path(wall(0, -130, 172, 16), "#FFFFFF", 0.2, A, alpha=0.8), path(wall(6, -104, 165, 12), "#D3A06F", 0.25, A), path(swirl(-20, 40, -104, 3), "#E3BE92", 0.26, A), path(swirl(-62, 34, -104, 8), "#F7E3C6", 0.27, A), path(poly([(8, -146), (26, -146), (6, 146), (-10, 146)]), "#F2608A", 0.28, A), path(poly([(20, -146), (26, -146), (6, 146), (2, 146)]), "#C83F6B", 0.29, A), path(wall(6, -104, 165, 12), "#E0B486", 0.30, A, alpha=0.4),
          path("".join(oval(x, y, 7.2) for x, y in pearls), "#3A1F24", 0.35, A, moves=[move("y", 4, 0, -1.6, 0)]), path("".join(oval(x - 2.4, y - 2.6, 2) for x, y in pearls), "#8A5A54", 0.36, A, moves=[move("y", 4, 0, -1.6, 0)])]
for x, p, t, h in fly:
    m = [move("y", t, 0, -h, 0, phase=p), move("x", t, -3, 3, -3, phase=p + 0.2)]
    layers += [path(oval(x * 0.62, 100, 7.2), "#3A1F24", 0.34, A, moves=m), path(oval(x * 0.62 - 2.4, 97.4, 2), "#8A5A54", 0.34, A, moves=m)]
face = [(oval(0, 24, 40), "#F7C9D6"), (oval(0, 24, 37), "#FFFFFF"), (oval(-14, 20, 4.4) + oval(14, 20, 4.4), "#4A2A2A"), (oval(-15.4, 18.4, 1.5) + oval(12.6, 18.4, 1.5), "#FFFFFF"), (oval(-23, 30, 6, 3.8) + oval(23, 30, 6, 3.8), "#F9A8B8"), (ribbon([(-7, 27, 0.9), (-3.5, 31, 1.5), (0, 28, 1.3), (3.5, 31, 1.5), (7, 27, 0.9)]), "#4A2A2A")]
layers += [*art(A, (0, 0), 0.5, face), path(poly([(-66, -98), (-58, -98), (-41, 130), (-46, 130)]), "#FFFFFF", 0.55, A, alpha=0.45), path(poly(rounded(-84, -146, 168, 20, 9)), "#FFFFFF", 0.6, A), path(rect(-78, -131, 156, 4), "#F2C4D2", 0.61, A), path(oval(17, -146, 14, 3.6), "#E8A0B8", 0.62, A), path(poly([(14, -232), (32, -236), (26, -146), (8, -146)]), "#F2608A", 0.63, A), path(poly([(26, -234.6), (32, -236), (26, -146), (20, -146)]), "#C83F6B", 0.64, A), path("".join(poly([(14 - 0.068 * (y + 232), y), (32 - 0.068 * (y + 232), y - 5), (31.5 - 0.068 * (y + 232), y + 3), (13.5 - 0.068 * (y + 232), y + 8)]) for y in range(-218, -154, 21)), "#FFFFFF", 0.65, A, alpha=0.85),
           path("".join(curve([(x, y + 6 * s), (x - 9 * s, y - 3 * s), (x - 5 * s, y - 9 * s), (x, y - 5 * s), (x + 5 * s, y - 9 * s), (x + 9 * s, y - 3 * s)], True) for x, y, s in ((-136, -70, 1.4), (140, -20, 1.1), (-140, 90, 1), (134, 126, 1.5))), "#F2608A", 0.7, A, moves=[move("scale", 3, 1, 1.03, 1)])]
write(__file__, layers, ["#FFC4D4", "#FFD3DC", "#FFE0D8"], [0, 0.5, 1], L, still=2)
