"""Writes live.json: Laylat al-Qadr: an open book, and light that comes down until dawn. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.64)
GOLD = "#E8BE5F"
arch = lambda w, h, y=0: [(-w, y), (-w, y - h * 0.58), (-w * 0.8, y - h * 0.80), (-w * 0.36, y - h * 0.93), (0, y - h), (w * 0.36, y - h * 0.93), (w * 0.8, y - h * 0.80), (w, y - h * 0.58), (w, y)]
def window(w, h, y):
    return curve(arch(w, h, y)) + "Z"
W_ = curve(arch(126, 430, 20))
beam = lambda x0, x1, x2, x3: poly([(x0, -420), (x1, -420), (x2, 30), (x3, 30)])
eight = lambda x, y, r: poly([(x + r * math.cos(a), y + r * math.sin(a)) for a in [i * math.pi / 2 + math.pi / 4 for i in range(4)]]) + poly([(x + r * math.cos(a), y + r * math.sin(a)) for a in [i * math.pi / 2 for i in range(4)]])
page = lambda s: curve([(0, -16), (s * 26, -30), (s * 74, -26), (s * 92, -20)]) + f"L{s * 84} 6" + curve([(s * 84, 6), (s * 66, 0), (s * 24, -4), (0, 10)])[len(f"M{n(s * 84)} 6"):] + "Z"
rows_ = "".join(poly([(s * (16 + 3 * k), -19 + 5.4 * k), (s * 70, -21 + 5 * k), (s * 70, -19.4 + 5 * k), (s * (16 + 3 * k), -17.4 + 5.4 * k)]) for s in (-1, 1) for k in range(4))
layers = [path("".join(eight(x, y, 15) for x, y in [(30 + 60 * (i % 6) + 30 * (j % 2), 20 + 44 * j) for j in range(24) for i in range(6)]), None, 0.02, (0, 0), tile=360, stroke="#3F5F98", width=1.4, alpha=0.7), path(W_ + "Z", "#0A1238", 0.05, A), path(curve(arch(118, 418, 20)) + "Z", "#1D2F78", 0.05, A)]
pts = random.Random(3)
sky = [(x, y) for x, y in ((pts.uniform(-104, 104), pts.uniform(-380, -40)) for _ in range(120)) if y > -300 or abs(x) < 104 * (400 + y) / 130]
layers += [path("".join(star(4, r, r * 0.3, x, y) for i, (x, y) in enumerate(sky) if i % 4 == k for r in [3 + i % 3]), "#FFF6D8", 0.06, A, moves=[move("alpha", 6, 0.25, 1, 0.25, phase=k / 4)]) for k in range(4)]
layers += [*[path(beam(*v), "#FFF0B8", 0.08, A, alpha=0.13, moves=[move("alpha", 12, 0.5, 1, 0.5, phase=i * 0.3)]) for i, v in enumerate(((-14, 14, 104, -104), (-8, 8, 60, -60), (-30, -10, 10, -100), (10, 30, 100, -10)))], path(star(8, 24, 8, 0, -372), "#FFF9E0", 0.09, A, moves=[move("alpha", 6, 0.75, 1, 0.75)]), path(W_, None, 0.1, A, stroke=GOLD, width=5), path(curve(arch(138, 446, 20)), None, 0.1, A, stroke=GOLD, width=1.8),
           path(rect(-2000, 16, 4000, 1200), "#1A2452", 0.2, A), path(rect(-2000, 16, 4000, 5), GOLD, 0.2, A), path(poly([(-120, 60), (120, 60), (190, 300), (-190, 300)]), "#8A2F4A", 0.25, A), path(poly([(-108, 70), (108, 70), (168, 290), (-168, 290)]), None, 0.26, A, stroke=GOLD, width=3), path(curve([(-54, 270), (-46, 160), (0, 92), (46, 160), (54, 270)]), None, 0.26, A, stroke=GOLD, width=2.4),
           *glow("#FFE9A8", 130, 0.12, 5, 0.4, A, (0, -20), [move("scale", 6, 1, 1.08, 1)], near=0.3), *art(A, (0, 0), 0.5, [(poly([(-74, 70), (-60, 70), (66, -6), (52, -12)]) + poly([(74, 70), (60, 70), (-66, -6), (-52, -12)]), "#8A5A34"), (poly([(-96, -14), (0, 14), (96, -14), (92, -8), (0, 22), (-92, -8)]), "#2F7F6B"), (page(1) + page(-1), "#FFFBEC"), (rows_, "#C9BDA0")]), path(page(1), "#FFFFFF", 0.52, A, alpha=0.7, moves=[move("alpha", 4, 0.1, 0.8, 0.1)]),
           *falling(26, (18, 26), [[(oval(0, 0, 1.8), "#FFF3C4")], [(star(4, 5, 1.4), "#FFFFFF")]], L, 4, 0, (4, 10), (4, 6), 0.7, 0.8), path(oval(-138, 26, 11, 6) + oval(138, 26, 11, 6), "#B8862F", 0.45, A), *candles(A, [(-138, 40, "#FFF3DC"), (138, 40, "#FFF3DC")], 0.45, 9, 50)]
write(__file__, layers, ["#0F1A48", "#1D2C66"], [0, 1], L, still=2, calm=("#0F1A48", 0.20, 0.10, 0.8))
