"""Writes live.json: a rangoli of colored powder, ringed by small oil lamps. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.5)
P = lambda r, a: (r * math.cos(a), r * math.sin(a))
def ring(k, r0, r1, wide, shift=0.0, pointed=False):
    """Petals side by side in a circle."""
    d = ""
    for i in range(k):
        a, w = 2 * math.pi * (i + shift) / k, wide * math.pi / k
        m = r0 + (r1 - r0) * 0.55
        d += curve([P(r0, a), P(m, a - w), P(r1, a) if not pointed else P(r1 * 0.98, a - w * 0.12), P(m, a + w)], True)
    return d
dots = lambda k, r, s, shift=0.0: "".join(oval(*P(r, 2 * math.pi * (i + shift) / k), s) for i in range(k))
turn = lambda k, way=1: [move("turn", 24, 0, way * 720 / k, 0)]          # there and back, like a kaleidoscope
def lamp(i, m, r, p):
    a = 2 * math.pi * i / m + 0.13
    x, y = P(r, a)
    beat = move("scale", 1.5, 1, 1.14, 0.94, 1.1, 1, phase=p)
    return [path(oval(0, 0, 30), "#FFB84B", 0.5, A, (x, y - 10), alpha=0.13, moves=[beat]), path(curve([(-15, -2), (-9, 9), (0, 11), (9, 9), (15, -2)]) + "Z", "#B8522F", 0.6, A, (x, y)), path(oval(0, -2, 15, 4), "#E8874B", 0.6, A, (x, y)), path(curve([(0, -20), (5, -9), (0, -2), (-5, -9)], True), "#FFE07A", 0.62, A, (x, y - 1), moves=[beat, move("x", 0.75, -0.8, 0.8, -0.8, phase=p)])]
rings = [(24, 130, 168, 0.9, 0, "#D93F7A", 1), (24, 126, 156, 0.6, 0, "#FF8FB0", 1), (16, 98, 142, 0.95, 0.5, "#F2A02F", -1), (16, 100, 130, 0.55, 0.5, "#FFE07A", -1), (12, 66, 114, 0.95, 0, "#2F9A8F", 1), (12, 70, 100, 0.55, 0, "#8FE3C8", 1), (8, 34, 82, 0.95, 0.5, "#6F4FC8", -1), (8, 38, 68, 0.55, 0.5, "#C8B0FF", -1), (8, 0, 44, 0.9, 0, "#F2543F", 1), (8, 6, 32, 0.5, 0, "#FFC46B", 1)]
lamps = [lamp(i, 10, 176, i * 0.37 % 1) for i in range(10)]
layers = [*glow("#FF9A4B", 330, 0.05, 6, 0.02, A, moves=[move("alpha", 3, 0.8, 1, 0.8)], near=0.3), path(oval(0, 0, 172), "#3A1433", 0.05, A),
          *[path(ring(k, a, b, w, s), c, 0.1 + 0.02 * i, A, moves=turn(k, way)) for i, (k, a, b, w, s, c, way) in enumerate(rings)],
          path(dots(24, 160, 3, 0.5) + dots(48, 172, 1.6), "#FFFFFF", 0.35, A, moves=turn(24)), path(dots(12, 112, 3.4, 0.5) + dots(12, 60, 2.6), "#FFFFFF", 0.35, A, moves=turn(12)), path(dots(16, 90, 2.4), "#FFFFFF", 0.35, A, moves=turn(16, -1)), path(oval(0, 0, 11), "#FFF6C8", 0.4, A, moves=[move("scale", 3, 1, 1.15, 1)])]
flat = [l for k in range(4) for q_ in lamps for l in q_[k:k + 1]]
order = sorted(flat, key=lambda l: l["depth"])
merged = {}
for l in [l for l in order if "moves" not in l]:                  # the bowls stand still and share a layer
    merged.setdefault(l["fill"], []).append(l)
layers += [l for l in order if l["depth"] == 0.5] + [path("".join(shifted(l["d"], *l["off"]) for l in v), c, 0.6, A) for c, v in merged.items()] + [l for l in order if l["depth"] == 0.62]
layers += [*falling(24, (-30, -20), [[(rect(-1.4, -1.4, 2.8, 2.8), "#FFD98A")]], L, 5, 0, (6, 16), (3, 6), 0.9, 0.7)]
write(__file__, layers, ["#33102E", "#4A1838", "#33102E"], [0, 0.5, 1], L, still=1)
