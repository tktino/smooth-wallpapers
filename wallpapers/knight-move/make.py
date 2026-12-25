"""Writes live.json: A chess knight steps over the board. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.56)
V = (0.5, 0.36)
def at(u, v):
    """A place on the board: u from -4 to 4 across, v from 0 (far) to 8 (near)."""
    k = 1 / (2.55 - 0.215 * v)
    return u * 58 * k * 1.9, 40 + 330 * k - 129
cell = lambda i, j: poly([at(i - 4, j), at(i - 3, j), at(i - 3, j + 1), at(i - 4, j + 1)])
horse = curve([(-34, 40), (-30, 14), (-14, -8), (-6, -28), (-20, -22), (-34, -8), (-46, -4), (-54, -16), (-50, -32), (-34, -52), (-26, -74), (-10, -88), (-8, -104), (4, -92), (24, -80), (38, -52), (42, -16), (38, 14), (36, 40)], True)
mane = curve([(4, -92), (24, -80), (38, -52), (42, -16), (38, 14), (36, 40), (22, 40), (26, 10), (26, -20), (18, -50), (4, -70)], True)
base = lambda w, y: poly(rounded(-w, y, 2 * w, 12, 6))
def king(c, light, dark):
    return [(rect(-3, -146, 6, 26) + rect(-10, -139, 20, 6), "#E8C46B"), (curve([(-14, -92), (-24, -118), (0, -124), (24, -118), (14, -92)], True), c), (poly(rounded(-19, -96, 38, 9, 4)), light), (curve([(-12, -88), (-11, -40), (-24, 34), (24, 34), (11, -40), (12, -88)]) + "Z", c), (curve([(3, -88), (3, -40), (8, 34), (24, 34), (11, -40), (12, -88)]) + "Z", dark), (base(30, 30), light), (base(36, 42), c), (rect(-30, 51, 60, 3), dark)]
def pawn(c, light, dark):
    return [(curve([(-8, -34), (-9, -4), (-20, 34), (20, 34), (9, -4), (8, -34)]) + "Z", c), (curve([(2, -34), (2, -4), (6, 34), (20, 34), (9, -4), (8, -34)]) + "Z", dark), (poly(rounded(-15, -36, 30, 8, 4)), light), (oval(0, -50, 17), c), (oval(-6, -56, 5), light), (base(25, 30), light), (base(30, 41), c)]
def knight(c, light, dark):
    return [(horse, c), (mane, dark), (oval(-20, -52, 3.6), "#2A1F3A"), (oval(-48, -20, 2), dark), (ribbon([(-52, -10, 0.6), (-42, -13, 1.4), (-34, -12, 0.6)]), dark), (ribbon([(-24, 20, 1), (-8, -2, 2.4), (4, -30, 1)]), light), (base(38, 34), light), (base(44, 46), c)]
def put(f, u, v, s, cs, d, moves=()):
    x, y = at(u, v)
    z = lambda t: re.sub(r"-?\d+\.?\d*", lambda m: n(float(m[0]) * s), t)
    return art(A, (x, y - 50 * s), d, [(z(t), c) for t, c in f(*cs)], moves)
import re
CREAM, NAVY = ("#F7E9CF", "#FFFAF0", "#DCC49C"), ("#4A4F88", "#7A80C0", "#33376B")
shade = lambda u, v, s: path(oval(0, 0, 40 * s, 9 * s), "#2A1F3A", 0.31, A, (at(u, v)[0] + 6 * s, at(u, v)[1] + 2 * s), alpha=0.3)
# two steps and one to the side, and back again
(x0, y0), (x1, y1) = at(-0.5, 6.5), at(0.5, 4.5)
way = [(0, 0, 0), (0.10, 0, 0), (0.18, 0.5, -70), (0.26, 1, 0), (0.50, 1, 0), (0.60, 1, 0), (0.68, 0.5, -70), (0.76, 0, 0), (1, 0, 0)]
hop = [move("x", 12, *[(t, (x1 - x0) * k) for t, k, _ in way]), move("y", 12, *[(t, (y1 - y0) * k + h) for t, k, h in way]), move("scale", 12, *[(t, 1 - 0.27 * k) for t, k, _ in way])]
flat = [hop[0], move("y", 12, *[(t, (y1 - y0) * k) for t, k, _ in way]), move("scale", 12, *[(t, 1 - 0.27 * k if h == 0 else 0.7) for t, k, h in way])]
layers = [*glow("#FFC98A", 250, 0.09, 6, 0.03, A, (0, -40), near=0.4), path("".join(cell(i, j) for i in range(8) for j in range(8) if (i + j) % 2 == 0), "#F2DDB8", 0.2, A), path("".join(cell(i, j) for i in range(8) for j in range(8) if (i + j) % 2), "#B8704F", 0.2, A), path(poly([at(-4, 0), at(4, 0), at(4, 8), at(-4, 8)]), None, 0.21, A, stroke="#6B3A34", width=7), path(poly([at(-4.1, 8.06), at(4.1, 8.06), (at(4.1, 8.06)[0], at(4, 8.06)[1] + 400), (at(-4.1, 8.06)[0], at(4, 8.06)[1] + 400)]), "#4F2A2F", 0.19, A),
          shade(2.5, 0.5, 0.9), *put(king, 2.5, 0.5, 0.86, NAVY, 0.32), shade(-2.5, 1.5, 0.8), *put(pawn, -2.5, 1.5, 0.86, NAVY, 0.33), shade(-0.5, 2.5, 0.8), *put(pawn, -0.5, 2.5, 0.92, NAVY, 0.34), path(oval(0, 0, 62, 13), "#2A1F3A", 0.4, A, (x0 + 6, y0 + 2), alpha=0.3, moves=flat), *put(knight, -0.5, 6.5, 1.45, CREAM, 0.6, hop), shade(1.7, 6.5, 1.2), *put(pawn, 1.7, 6.5, 1.25, CREAM, 0.5)]
write(__file__, layers, ["#3A2A5A", "#8A4F6F", "#D98F6B"], [0, 0.4, 0.7], L, still=0)
