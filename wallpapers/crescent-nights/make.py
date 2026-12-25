"""Writes live.json: brass lanterns under a crescent, over a sleeping city. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 16, (0.5, 0.74), random.Random(7)
GOLD = "#F2C04B"
def lantern(x, y, s, p, d, glass):
    m = [move("turn", 8, -3, 3, -3, phase=p)]
    at = (x, 0)
    k = lambda l: poly([(a * s, y + b * s) for a, b in l])
    body = [(-16, -22), (16, -22), (24, 0), (16, 26), (-16, 26), (-24, 0)]
    return [path(oval(0, 0, 78 * s), glass, d, at, (0, y), alpha=0.12, moves=[move("scale", 2, 1, 1.08, 0.97, 1.04, 1, phase=p)]), path(poly([(0, -80), (0, y - 46 * s)], False), None, d, at, stroke=GOLD, width=1.3, moves=m), path(k(body), glass, d, at, moves=m), path(k([(-7, -22), (7, -22), (10, 0), (7, 26), (-7, 26), (-10, 0)]), "#FFF3C8", d, at, alpha=0.75, moves=m + [move("alpha", 2, 1, 0.7, 0.95, 0.75, 1, phase=p)]),
            path(k(body + body[:1]) .replace("Z", ""), None, d, at, stroke=GOLD, width=2.4 * s, moves=m), path(k([(-18, -22), (0, -46), (18, -22)]) + k([(-18, 26), (18, 26), (12, 34), (-12, 34)]) + oval(0, y - 47 * s, 4 * s) + rect(-1, y + 34 * s, 2, 14 * s) + oval(0, y + 50 * s, 3.4 * s), GOLD, d, at, moves=m)]
star = lambda r, k=5, s=0.42: poly([((r if i % 2 == 0 else r * s) * math.sin(math.pi * i / k), -(r if i % 2 == 0 else r * s) * math.cos(math.pi * i / k)) for i in range(2 * k)])
hang = lambda x, y, r, p: path(star(r), "#FFE39A", 0.4, (x, 0), (0, y), moves=[move("turn", 4, -14, 14, -14, phase=p), move("alpha", 4, 0.65, 1, 0.65, phase=p)])
dome = lambda x, y, w: curve([(x - w, y), (x - w * 1.08, y - w * 0.5), (x - w * 0.6, y - w * 1.15), (x, y - w * 1.7), (x + w * 0.6, y - w * 1.15), (x + w * 1.08, y - w * 0.5), (x + w, y)]) + "Z" + rect(x - 1, y - w * 1.7 - 14, 2, 16) + oval(x, y - w * 1.7 - 9, 3)
minaret = lambda x, h: rect(x - 7, -h, 14, h + 60) + rect(x - 11, -h * 0.72, 22, 5) + rect(x - 11, -h, 22, 5) + dome(x, -h, 8)
night = "".join([dome(0, -60, 50), rect(-62, -60, 124, 120), dome(-84, -34, 24), dome(84, -34, 24), rect(-112, -34, 224, 100), minaret(-134, 190), minaret(134, 190)])
arch = lambda x, y, w, h: curve([(x - w, y), (x - w, y - h * 0.6), (x, y - h), (x + w, y - h * 0.6), (x + w, y)]) + "Z"
town = "".join(rect(x, -h, w, h + 80) for x, w, h in ((0, 50, 44), (50, 40, 66), (90, 62, 36), (152, 44, 58), (196, 70, 40), (266, 46, 70), (312, 58, 34), (370, 50, 54))) + dome(120, -36, 17) + dome(340, -34, 15)
C = (0.70, 0.36)
layers = [{"kind": "scatter", "seed": 5, "count": 130, "cell": 1.5, "colors": ["#FFFFFF", "#BFE8F0", "#FFE9B8"], "every": [2, 8], "glow": [0.1, 1], "between": [0, 0.7]},
          *glow("#FFE9B0", 170, 0.07, 5, 0.03, C, near=0.4), path(poly(around(0, 0, 54, 54, 6, 40, 320) + [(p[0] + 20, p[1]) for p in around(0, 0, 42, 42, 6, 38, 322)[::-1]]), "#FFF0C0", 0.04, C, moves=[move("turn", 16, -5, 5, -5)]),
          *[path(oval(0, 0, 80, 8) + oval(56, -6, 50, 7), "#2F6F8A", 0.05, (0, y), alpha=0.5, tile=t, moves=[move("x", 16, 0, t, ease="line")]) for y, t in ((0.30, 380), (0.46, 460))],
          path(night, "#1F4F70", 0.12, A, (0, 0)), path("".join(arch(x, 10, 11, 44) for x in (-80, -40, 0, 40, 80)) + "".join(rect(x, y, 6, 10) for x in (-137, 131) for y in (-170, -110)) + "".join(arch(x, -40, 5, 16) for x in (-30, -10, 10, 30)), "#FFC96B", 0.13, A, moves=[move("alpha", 8, 1, 0.75, 1)]),
          path(town, "#14385A", 0.2, (0.5, 0.80), tile=420), *[path("".join(arch(x, y, 5, 15) for i, (x, y) in enumerate(((20, -18), (66, -36), (76, -8), (110, -10), (170, -30), (214, -12), (244, -12), (286, -44), (290, -14), (330, -8), (390, -28))) if i % 2 == k), "#FFD98A", 0.21, (0.5, 0.80), tile=420, moves=[move("alpha", 16, *v)]) for k, v in enumerate(((1, 0.3, 1), (0.4, 1, 0.4)))], path(ALL(), "#0E2A48", 0.3, (0.5, 0.86)),
          path("".join(poly([(x + 26 * math.sin(math.pi * i / 4), 40 + 26 * math.cos(math.pi * i / 4)) for i in range(8)]) + poly([(x + 16 * math.sin(math.pi * i / 4), 40 + 16 * math.cos(math.pi * i / 4)) for i in range(8)]) for x in range(30, 360, 60)), None, 0.31, (0, 0.86), stroke="#2F6F8A", width=1.4, tile=360, alpha=0.8), path(rect(-2000, 0, 4000, 3) + rect(-2000, 76, 4000, 3), GOLD, 0.31, (0.5, 0.86), alpha=0.8),
          hang(0.36, 92, 9, 0.2), hang(0.60, 60, 7, 0.7), hang(0.74, 96, 8, 0.4), hang(0.05, 60, 7, 0.9), *lantern(0.17, 236, 1.05, 0.1, 0.6, "#F2743F"), *lantern(0.48, 330, 0.8, 0.5, 0.45, "#3FB0A8"), *lantern(0.90, 176, 0.9, 0.8, 0.6, "#C85A9A")]
write(__file__, layers, ["#0B1E3F", "#134A66", "#2F8088", "#F2B88A"], [0, 0.4, 0.62, 0.80], L, still=2, calm=("#0C2443", 0.27, 0.11, 0.75))
