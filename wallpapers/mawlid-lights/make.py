"""Writes live.json: Mawlid: strings of light over a green dome. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 24, (0.5, 0.66)
GOLD = "#F2C95F"
dome = lambda x, y, w, k=1.0: curve([(x - w, y), (x - w * 1.02, y - w * 0.5), (x - w * 0.66, y - w * 1.02 * k), (x, y - w * 1.3 * k), (x + w * 0.66, y - w * 1.02 * k), (x + w * 1.02, y - w * 0.5), (x + w, y)]) + "Z"
arch = lambda x, y, w, h: curve([(x - w, y), (x - w, y - h * 0.62), (x, y - h), (x + w, y - h * 0.62), (x + w, y)]) + "Z"
def tower(x, h):
    return rect(x - 11, -h * 0.55, 22, h * 0.55 + 60) + rect(x - 7.5, -h * 0.86, 15, h * 0.34) + rect(x - 14, -h * 0.57, 28, 6) + rect(x - 10, -h * 0.88, 20, 5) + dome(x, -h * 0.88, 7.5, 1.5)
line = lambda x0, y0, x1, y1, sag, m: [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)) for t in [i / m for i in range(m + 1)]]
strings = [line(-132, -238, 0, -196, 36, 13), line(132, -238, 0, -196, 36, 13), line(-132, -238, -300, -150, 30, 14), line(132, -238, 300, -150, 30, 14), line(-132, -150, 132, -150, 46, 24)]
lamps = [p for l in strings for p in l]
layers = [*stars(150, 6, 0.6, ("#FFFFFF", "#BFF2DC", "#FFE9B8")), *glow("#7FE0A8", 240, 0.07, 6, 0.03, (0.5, 0.50), moves=[move("alpha", 6, 0.8, 1, 0.8)], near=0.3), path(crescent(0, 0, 26), "#FFF3C4", 0.03, (0.82, 0.14), moves=[move("turn", 24, -42, -34, -42)]),
          *art(H, (0, 0), 0.2, [(tower(-132, 300) + tower(132, 300), "#E8DCC0"), (rect(-96, -92, 192, 160), "#DCCDAA"), (rect(-44, -124, 88, 40), "#E8DCC0"), (dome(0, -122, 46), "#2F9A5F"), ("".join(curve([(x * 0.98, -122), (x * 1.0, -146), (x * 0.6, -168), (0, -180)]) for x in (-30, -12, 12, 30)), "#2F9A5F"), (dome(-74, -90, 16) + dome(74, -90, 16), "#B8AC8F"), (rect(-1, -204, 2, 24) + crescent(0, -208, 6, turn=-90) + "".join(rect(s * 132 - 1, -290, 2, 18) + crescent(s * 132, -294, 5, turn=-90) for s in (-1, 1)), GOLD), (rect(-100, -94, 200, 5) + rect(-48, -126, 96, 4), GOLD)]),
          path("".join(arch(x, 30, 13, 66) for x in (-74, -37, 0, 37, 74)) + "".join(arch(x, -96, 6, 20) for x in (-26, -9, 9, 26)) + "".join(rect(s * 132 - 3, y, 6, 14) for s in (-1, 1) for y in (-120, -70, -216)), "#FFD98A", 0.21, H, moves=[move("alpha", 6, 1, 0.82, 1)]),
          *[path("".join(oval(x, y, 3) for i, (x, y) in enumerate(lamps) if i % 4 == k), c, 0.3, H, moves=[move("alpha", 2, 0.3, 1, 0.3, phase=k / 4)]) for k, c in enumerate(("#8FF0B0", "#FFE07A", "#FFFFFF", "#8FE0FF"))], *[path("".join(oval(x, y, 9) for i, (x, y) in enumerate(lamps) if i % 4 == k), c, 0.29, H, alpha=0.16, moves=[move("alpha", 2, 0.3, 1, 0.3, phase=k / 4)]) for k, c in enumerate(("#8FF0B0", "#FFE07A", "#FFFFFF", "#8FE0FF"))],
          path(ALL(44), "#123A38", 0.4, H), path(folk([(420 / m * (i + 0.5 * (v % 2)) + 5 * math.sin(i * 7 + v), 68 + 30 * v + 4 * math.sin(i * 5), 7 + 2 * v) for v, m in enumerate((15, 12, 10)) for i in range(m)]) + rect(0, 150, 420, 600), "#0C2A2A", 0.45, H, tile=420),
          *[l for x, s, p, c in ((0.10, 1.2, 0.1, "#F2B84B"), (0.92, 1.35, 0.5, "#5FD08F")) for l in art((x, 0.88), (0, 0), 0.6, [(poly([(-16 * s, -22 * s), (16 * s, -22 * s), (22 * s, 4 * s), (14 * s, 26 * s), (-14 * s, 26 * s), (-22 * s, 4 * s)]), c), (poly([(-6 * s, -22 * s), (6 * s, -22 * s), (8 * s, 4 * s), (5 * s, 26 * s), (-5 * s, 26 * s), (-8 * s, 4 * s)]), "#FFF6D0"), (dome(0, -22 * s, 17 * s) + rect(-16 * s, 26 * s, 32 * s, 6 * s) + oval(0, -48 * s, 5 * s), "#B8862F")], [move("y", 8, 0, -8, 0, phase=p), move("turn", 8, -3, 3, -3, phase=p)])]]
write(__file__, layers, ["#0A2438", "#125048", "#2F8A6B"], [0, 0.45, 0.66], L, still=1)
