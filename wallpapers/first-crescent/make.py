"""Writes live.json: Islamic New Year: the first thin moon over the road to Medina. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 48, (0.5, 0.68)
q = random.Random(2)
moon = crescent(0, 0, 40, 0.95, 0.16)
M = (0.60, 0.26)
def tree(x, h, s, p):
    fans = "".join(curve([(0, -h), (30 * s * math.cos(a), -h + 26 * s * math.sin(a) - 12 * s), (58 * s * math.cos(a), -h + 44 * s * math.sin(a) + 8 * s), (28 * s * math.cos(a), -h + 24 * s * math.sin(a) - 1 * s)], True) for a in (-2.8, -2.2, -0.9, -0.3, 0.3, 2.8)) + leaf(0, -h, 42 * s, 6 * s, 0.25) + leaf(0, -h, 38 * s, 6 * s, -0.3)
    return [path(curve([(-6 * s, 20), (0, -h * 0.5), (-2 * s, -h), (3 * s, -h), (6 * s, -h * 0.5), (7 * s, 20)], True), "#1D1638", 0.6, (x, 0.80)), path(fans, "#1D1638", 0.61, (x, 0.80), moves=[move("turn", 12, -1, 1, -1, phase=p)])]
layers = [*stars(230, 3, 0.62), *glow("#F7D9C0", 130, 0.08, 5, 0.03, M, near=0.3), path(oval(0, 0, 40), "#4A3F78", 0.03, M, alpha=0.6), path(moon, "#FFF6DC", 0.04, M, moves=[move("turn", 48, -64, -54, -64)]), path(star(4, 9, 2), "#FFFFFF", 0.04, (0.30, 0.20), moves=[move("scale", 6, 0.6, 1.2, 0.6)]), path(poly([(0, 0), (-60, 24), (0, 2)]), "#FFFFFF", 0.04, (0.9, 0.06), moves=[move("x", 48, (0, 60), (0.6, 60), (0.62, -320), (1, -320)), move("y", 48, (0, -20), (0.6, -20), (0.62, 132), (1, 132)), move("alpha", 48, (0, 0), (0.6, 0), (0.605, 0.9), (0.62, 0), (1, 0))]),
          path(hills(600, [60, 120, 80, 140, 90]), "#7A4F7F", 0.08, (0.2, 0.66), tile=600), path(hills(520, [30, 74, 44, 90]), "#5E3F74", 0.12, (0.6, 0.69), tile=520), path(hills(560, [20, 50, 30, 60]), "#B8705F", 0.2, (0, 0.74), tile=560), path(ALL(10), "#C98566", 0.25, (0.5, 0.745)), path(curve([(-6, 0), (-30, 20), (36, 52), (-20, 110), (60, 220)]) + "L190 220" + curve([(190, 220), (60, 110), (76, 52), (-8, 20), (8, 0)])[len("M190 220"):] + "Z", "#E8B08A", 0.26, (0.5, 0.75))]
layers += [*art((0.5, 0.735), (0, 0), 0.22, [("".join(rect(x, -h, w, h + 10) for x, w, h in ((-46, 20, 16), (-24, 22, 24), (0, 18, 18), (20, 24, 22))) + oval(-13, -24, 7), "#8A5560"), ("".join(rect(x, y, 3.4, 5) for x, y in ((-38, -10), (-14, -14), (8, -11), (30, -14))), "#FFD98A")]), *tree(0.08, 190, 1.2, 0), *tree(0.95, 150, 1.05, 0.4), *tree(0.84, 96, 0.8, 0.7), path(hills(480, [30, 60, 24, 50]), "#1D1638", 0.8, (0.3, 0.98), tile=480)]
write(__file__, layers, ["#15153F", "#3F2F6B", "#B8647A", "#F2A87F"], [0, 0.35, 0.58, 0.70], L, still=44)
