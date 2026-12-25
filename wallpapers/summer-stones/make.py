"""Writes live.json: Litha: the longest day, seen through very old stones. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.66)
q = random.Random(5)
stone = lambda x, y, w, h, t=0: curve([(x - w, y), (x - w * 0.94, y - h * 0.5), (x - w * 0.86 + t, y - h), (x + t, y - h - 3), (x + w * 0.88 + t, y - h + 2), (x + w * 0.96, y - h * 0.5), (x + w, y)]) + "Z"
lintel = lambda x, y, w, h: curve([(x - w, y), (x - w - 2, y - h + 2), (x, y - h - 2), (x + w + 1, y - h), (x + w, y)]) + "Z"
arc = lambda t: (-150 * math.cos(math.pi * t), -190 * math.sin(math.pi * t))
rise = [move("y", 48, 30, -46, 30)]
def daisy(x, y, s):
    return bloom(x, y, 7 * s, 9, 0.75, 0.32)
D = [(q.uniform(0, 420), q.uniform(40, 270), q.uniform(0.8, 1.5)) for _ in range(46)]
layers = [*glow("#FFE9A8", 330, 0.12, 7, 0.02, (0.5, 0.50), moves=rise, near=0.18), path("".join(poly([(0, 0), (900 * math.cos(a), 900 * math.sin(a)), (900 * math.cos(a + 0.1), 900 * math.sin(a + 0.1))]) for a in [i * math.pi / 10 for i in range(20)]), "#FFF3C4", 0.03, (0.5, 0.50), alpha=0.35, moves=[*rise, move("turn", 48, 0, 36, ease="line")]), path(oval(0, 0, 40), "#FFFBE8", 0.04, (0.5, 0.50), moves=rise), *clouds([(0.12, 460, 1), (0.24, 540, -1)], "#FFD9B8", L, 0.7, 0.05, 1.3), path(hills(560, [20, 40, 26, 48]), "#A8A86B", 0.08, (0.2, 0.655), tile=560), path(ALL(-6), "#8FA85A", 0.15, A), *art(A, (0, 0), 0.2, [(stone(-52, 0, 11, 82) + stone(-22, 0, 10, 82) + stone(22, 0, 10, 82) + stone(52, 0, 11, 82) + lintel(-37, -80, 28, 13) + lintel(37, -80, 28, 13), "#8A7F8F")]), *art(A, (0, 14), 0.3, [(stone(-150, 6, 20, 128) + stone(-98, 6, 18, 130) + stone(98, 6, 18, 130) + stone(150, 6, 20, 128) + lintel(-124, -120, 50, 19) + lintel(124, -120, 50, 19) + stone(-66, 24, 12, 34, 3) + stone(74, 26, 15, 26, -4), "#6B6078"), (poly([(-136, 6), (-131, -120), (-136, -122), (-146, 6)]) + poly([(-86, 6), (-82, -120), (-88, -122), (-95, 6)]) + poly([(86, 6), (82, -120), (88, -122), (95, 6)]) + poly([(136, 6), (131, -120), (136, -122), (146, 6)]), "#A8909A"), ("".join(oval(x, y, r, r * 0.7) for x, y, r in ((-158, -40, 6), (-104, -80, 5), (106, -30, 6), (156, -90, 5), (-150, -96, 4), (94, -96, 4))), "#8F9A6B")]),
          path(poly([(-30, 10), (30, 10), (120, 330), (-120, 330)]), "#FFF0B0", 0.16, A, alpha=0.4, moves=[move("alpha", 48, 0.5, 1, 0.5)]), path(ALL(60), "#7F9A4F", 0.35, A), path("".join(poly([(x, y), (x + 2.6, y - q.uniform(12, 26)), (x + 5, y)]) for x, y in ((q.uniform(0, 414), q.uniform(60, 280)) for _ in range(110))), "#64843F", 0.36, A, tile=420, moves=[move("x", 4, -1.4, 1.4, -1.4)]), path("".join(rect(x - 0.8, y, 1.6, 18 * s) for x, y, s in D), "#64843F", 0.37, A, tile=420), path("".join(daisy(*v) for v in D), "#FFFFFF", 0.38, A, tile=420, moves=[move("x", 4, -1.4, 1.4, -1.4)]), path("".join(oval(x, y, 3 * s) for x, y, s in D), "#F2B52F", 0.39, A, tile=420, moves=[move("x", 4, -1.4, 1.4, -1.4)]), *falling(24, (-10, -18), [[(oval(0, 0, 2), "#FFF6C4")]], L, 5, 0, (8, 16), (4, 6), 0.8, 0.9, groups=2)]
write(__file__, layers, ["#7F8FC8", "#F2A88F", "#FFD98A"], [0, 0.36, 0.64], L, still=22)
