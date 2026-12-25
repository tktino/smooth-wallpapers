"""Writes live.json: crooked houses along a canal. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, W = 24, (0.5, 0.62), 432
q = random.Random(11)
INKS = ["#C8503F", "#2F5F7F", "#E8B45E", "#6B3F4A", "#4F8A7A", "#D97F5A", "#3A4668", "#B84A5A"]
SKIN = {}
def add(c, d):
    SKIN[c] = SKIN.get(c, "") + d
x = 0
glass, lit, door = "", ["", "", ""], ""
for i, c in enumerate(INKS):
    w, h = 54, [196, 224, 180, 236, 206, 188, 230, 200][i]
    add(c, rect(x, -h, w, h))
    kind = i % 4
    top = [[(0, 0), (9, 0), (9, -14), (18, -14), (18, -28), (36, -28), (36, -14), (45, -14), (45, 0), (54, 0)], [(0, 0), (6, -10), (14, -14), (17, -32), (27, -40), (37, -32), (40, -14), (48, -10), (54, 0)], [(0, 0), (27, -38), (54, 0)], [(0, 0), (4, -16), (16, -18), (18, -34), (36, -34), (38, -18), (50, -16), (54, 0)]][kind]
    add(c, poly([(x + a, -h + b) for a, b in top])); add("#FFF6E6", poly([(x + a, -h + b) for a, b in top] + [(x + a, -h + b - 4) for a, b in top[::-1]]))
    add("#4A2F3A", rect(x + 25, -h - 26 + (kind == 2) * 8, 3, 12))
    for r_ in range(4):
        for k in range(3):
            wx, wy = x + 6 + k * 15, -h + 12 + r_ * 38
            if wy < -44:
                add("#FFF6E6", rect(wx - 1.5, wy - 1.5, 15, 27))
                if q.random() < 0.45:
                    lit[q.randrange(3)] += rect(wx, wy, 12, 24)
                glass += rect(wx, wy, 12, 24)
    door += rect(x + 20, -34, 15, 34)
    add("#FFF6E6", rect(x + 18, -37, 19, 3)); add("#FFF6E6", rect(x + 4, -30, 11, 20) + rect(x + 40, -30, 11, 20))
    x += w
flat = lambda d: re.sub(r"(-?[\d.]+) (-?[\d.]+)", lambda m: f"{m[1]} {n(-float(m[2]) * 0.8)}", d)
AT = (0.5, 0.62)
O = (-W / 2, 0)
wind = [move("x", 3, -2, 2, -2)]
boat = [move("x", 24, 560, -560, ease="line"), move("y", 3, 0, 2, 0)]
bike = [move("x", 24, (0, -520), (0.3, -520), (0.8, 520), (1, 520), ease="line")]
wheel = lambda bx: path("".join(poly([(0, 0), (9 * math.cos(a), 9 * math.sin(a))], False) for a in (0, 1.05, 2.1, 3.14, 4.2, 5.2)) + oval(0, 0, 9), None, 0.6, AT, (bx, 3), stroke="#2A2438", width=1.4, moves=bike + [move("turn", 1, 0, 360, ease="line")])
layers = [
    path(oval(0, 0, 40), "#FFF0C0", 0.02, (0.22, 0.16)), *glow("#FFF0C0", 120, 0.1, 5, 0.02, (0.22, 0.16), near=0.4),
    *[path(oval(0, 0, 66, 20) + oval(-46, 8, 36, 14) + oval(48, 8, 40, 14), "#FFF6EE", 0.05, (0, y), alpha=0.75, tile=t, moves=[move("x", 24, 0, t, ease="line")]) for y, t in ((0.1, 420), (0.21, 520))],
    path(ALL(), "#3F7F98", 0.2, AT), *[path(flat(d), c, 0.22, AT, O, tile=W, alpha=0.42, moves=wind) for c, d in SKIN.items()], *[path(flat(d), "#FFD98A", 0.23, AT, O, tile=W, alpha=0.55, moves=wind) for d in lit[:1]],
    *[path("".join(rect(x, y, w, 2.4) for x, w in ((0, 50), (80, 26), (140, 70), (250, 34), (310, 20))), "#BFE8F0", 0.25, AT, tile=360, alpha=0.55, moves=[move("x", 12, 0, 360 * (-1) ** k, ease="line")]) for k, y in enumerate((26, 48, 76, 110, 150, 196, 250))],
    *[path(d, c, 0.4, AT, O, tile=W) for c, d in SKIN.items()], path(glass, "#37506B", 0.41, AT, O, tile=W), path(door, "#2F2438", 0.41, AT, O, tile=W),
    *[path(d, "#FFD98A", 0.42, AT, O, tile=W, moves=[move("alpha", 24, (0, 1), (0.3 + 0.2 * k, 1), (0.31 + 0.2 * k, 0.1), (0.5 + 0.2 * k, 0.1), (0.51 + 0.2 * k, 1), (1, 1))]) for k, d in enumerate(lit)],
    path(rect(-2000, -2, 4000, 16), "#8A6A62", 0.5, AT), path(rect(-2000, -4, 4000, 4), "#C9A894", 0.5, AT), path("".join(rect(x, 2, 1.5, 12) for x in range(0, 360, 18)), "#6B4E4A", 0.5, AT, tile=360),
    *[path(rect(x, -60, 3, 58) + rect(x - 5, -66, 13, 4) + poly([(x - 4, -82), (x + 7, -82), (x + 5, -66), (x - 2, -66)]), "#2A2438", 0.55, AT, tile=216) for x in (60,)], path(poly([(58, -80), (65, -80), (64, -67), (59, -67)]), "#FFE3A0", 0.56, AT, tile=216, moves=[move("alpha", 6, 1, 0.8, 1)]),
    wheel(-14), wheel(14), path(poly([(-14, 3), (-4, -12), (12, -12), (0, 4), (-14, 3)], False) + poly([(12, -18), (14, 3)], False) + poly([(0, 4), (-5, -16)], False) + poly([(8, -19), (15, -20)], False), None, 0.6, AT, stroke="#E8483F", width=2, moves=bike), path(poly([(-9, -18), (-1, -18), (6, -36), (-2, -38)]) + poly([(2, -34), (13, -20), (11, -18), (-1, -30)]), "#F2C04B", 0.6, AT, moves=bike), path(oval(4, -44, 6), "#F2C9A8", 0.6, AT, moves=bike), path(poly([(-4, -18), (1, -18), (3, 2), (-2, 2)]), "#2F4F7F", 0.6, AT, moves=bike), path(curve([(-2, -46), (4, -53), (11, -47), (4, -48)], True), "#5E3A2A", 0.6, AT, moves=bike),
    *[path(d, c, 0.8, AT, (0, 120), moves=boat) for d, c in ((poly([(-92, -14), (96, -14), (80, 16), (-72, 16)]), "#7A2F3A"), (rect(-92, -18, 188, 6), "#FFF6E6"), (poly([(-54, -18), (-48, -44), (34, -44), (40, -18)]), "#E8B45E"), ("".join(rect(x, -39, 16, 14) for x in (-42, -20, 2)), "#BFE8F0"), (oval(58, -26, 6) + rect(54, -20, 9, 6), "#3A4668"), (oval(-74, -22, 5) + oval(-66, -25, 6) + oval(-80, -24, 5), "#F27A9A"))]]
write(__file__, layers, ["#8FC3E0", "#F2D3C0", "#FFE3BE"], [0, 0.4, 0.62], L, still=13)
