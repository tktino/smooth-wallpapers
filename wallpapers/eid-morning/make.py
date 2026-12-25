"""Writes live.json: Eid al-Fitr: sweets, lights and a new moon at the end of the fast. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 24, (0.5, 0.72)
GOLD = "#E8B84B"
q = random.Random(5)
eight = lambda x, y, r: poly([(x + r * 0.707 * math.cos(a) * 1.414, y + r * 0.707 * math.sin(a) * 1.414) for a in [i * math.pi / 2 + math.pi / 4 for i in range(4)]]) + poly([(x + r * math.cos(a), y + r * math.sin(a)) for a in [i * math.pi / 2 for i in range(4)]])
moon = crescent(0, 0, 60, 0.8, 0.36)
bulbs = [(x, 16 * math.sin(math.pi * ((x % 90) / 90))) for x in range(0, 360, 15)]
plate = lambda x, y, r: [(oval(x, y + 8, r, r * 0.34), "#1F7F7A"), (oval(x, y + 3, r, r * 0.34), "#FFFDF4"), (oval(x, y + 1, r * 0.78, r * 0.24), "#E3F0EA")]
date = lambda x, y, a: leaf(x, y, 20, 7, a)
def balloon(x, y, c, p):
    m = [move("y", 12, 0, -12, 0, phase=p), move("turn", 6, -3, 3, -3, phase=p)]
    return art((x, y), (0, 0), 0.3, [(curve([(0, 28), (13, 15), (22, -4), (18, -23), (0, -32), (-18, -23), (-22, -4), (-13, 15)], True) + poly([(-4, 32), (4, 32), (0, 26)]), c), (oval(-8, -14, 4, 8), "#FFFFFF")], m) + [path(curve([(0, 32), (4, 70), (-4, 110), (2, 150)]), None, 0.29, (x, y), stroke="#8FA8A0", width=1.4, moves=m)]
layers = [path("".join(eight(x, y, 17) for x, y in [(30 + 60 * (i % 6) + 30 * (j % 2), 24 + 52 * j) for j in range(20) for i in range(6)]), None, 0.02, (0, 0), tile=360, stroke="#FFFFFF", width=1.3, alpha=0.4), *glow("#FFF6D8", 150, 0.16, 5, 0.04, (0.5, 0.36), near=0.45), path(moon, GOLD, 0.05, (0.5, 0.36), moves=[move("turn", 24, -4, 4, -4)]), path(star(5, 15, 6.4), GOLD, 0.05, (0.5, 0.36), (24, 0), moves=[move("scale", 4, 0.9, 1.12, 0.9)]),
          path("".join(f"M{x} 0C{x + 30} 21 {x + 60} 21 {x + 90} 0" for x in range(0, 360, 90)), None, 0.1, (0, 0.10), tile=360, stroke="#3F8A80", width=1.6), *[path("".join(oval(x, y + 5, 4.4, 5.6) for i, (x, y) in enumerate(bulbs) if i % 3 == k), c, 0.11, (0, 0.10), tile=360, moves=[move("alpha", 3, 0.4, 1, 0.4, phase=k / 3)]) for k, c in enumerate(("#F2B84B", "#E87F6B", "#3FA89A"))],
          *balloon(0.14, 0.44, "#F2A07F", 0.1), *balloon(0.88, 0.40, "#5FB8AA", 0.6), *balloon(0.78, 0.52, "#F2C95F", 0.3), path(rect(-2000, 0, 4000, 1000), "#2F8F88", 0.4, H), path("".join(eight(x, 26, 9) for x in range(18, 360, 36)), "#F7E3B0", 0.41, H, tile=360, alpha=0.9), path(rect(-2000, 0, 4000, 5) + rect(-2000, 46, 4000, 4), "#F7E3B0", 0.41, H),
          *art(H, (0, 0), 0.5, [(oval(0, 100, 150, 46), "#24756F"), *plate(-84, 100, 56), *plate(88, 104, 58), *plate(0, 146, 52), ("".join(date(-84 + x, 100 + y, a) for x, y, a in ((-24, 4, 1.2), (-4, 0, 1.5), (-18, -6, 0.9), (6, -8, 1.8), (-8, -14, 1.3))), "#7A3F2A"), ("".join(poly([(88 + x - 12, 100 + y), (88 + x, 100 + y - 7), (88 + x + 12, 100 + y), (88 + x, 100 + y + 7)]) for x, y in ((-16, 2), (14, 2), (0, -8), (0, 10))), "#E8A84B"), ("".join(oval(88 + x, 99 + y, 3) for x, y in ((-16, 2), (14, 2), (0, -8), (0, 10))), "#7FB85A"), ("".join(oval(x, 143 + y, 11, 9) for x, y in ((-20, 0), (0, 2), (20, 0), (-10, -11), (11, -11))), "#FFF3DC"), ("".join(oval(x, 138 + y, 2) for x, y in ((-20, 0), (0, 2), (20, 0), (-10, -11), (11, -11))), "#D97F8F")]),
          *art(H, (0, 26), 0.55, [(curve([(-20, 28), (-26, 4), (0, -14), (26, 4), (20, 28), (0, 32)], True) + poly([(22, 10), (46, -12), (50, -8), (26, 20)]) + rect(-5, -24, 10, 12), GOLD), (oval(0, -28, 6), "#C98F2F"), (curve([(-24, 2), (-44, -4), (-42, 26), (-22, 22), (-24, 16), (-36, 18), (-36, 5), (-24, 8)], True), "#C98F2F")]), *[path(oval(0, 0, 6), "#FFFFFF", 0.6, H, (50, 12), moves=[move("y", 4, 0, -56, phase=k / 3, ease="line"), move("x", 4, 0, 6, -4, 6, phase=k / 3), move("scale", 4, 0.4, 1.6, phase=k / 3), move("alpha", 4, (0, 0), (0.2, 0.55), (1, 0), phase=k / 3)]) for k in range(3)]]
write(__file__, layers, ["#BFE3DC", "#E3F2E6", "#FFF3D6"], [0, 0.4, 0.72], L, still=1)
