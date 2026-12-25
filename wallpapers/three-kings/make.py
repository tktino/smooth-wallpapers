"""Writes live.json: Epiphany: three crowned riders follow a star. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 48, (0.5, 0.70)
S_ = (0.5, 0.345)
leg = lambda x, p: path(poly([(-3, 0), (3, 0), (2, 34), (-2, 34)]), "#1D1A3F", 0.5, H, (x, -16), moves=[move("turn", 2, -13, 13, -13, phase=p)])
def rider(x, robe, crown, gift, p):
    bob = [move("y", 1, 0, -2, 0, phase=p)]
    camel = curve([(-34, -14), (-32, -34), (-14, -46), (2, -36), (18, -32), (30, -44), (36, -66), (46, -72), (60, -68), (58, -62), (46, -60), (42, -38), (32, -18), (10, -12)], True)
    return [leg(x - 24, p), leg(x - 18, p + 0.5), leg(x + 20, p + 0.25), leg(x + 27, p + 0.75), *art(H, (x, 0), 0.52, [(camel, "#1D1A3F"), (curve([(-22, -40), (-12, -76), (0, -82), (10, -72), (14, -38), (0, -30)], True), robe), (oval(0, -88, 7.5), "#8A5A44"), (poly([(-8, -92), (-9, -104), (-4, -98), (0, -106), (4, -98), (9, -104), (8, -92)]), crown), (rect(8, -66, 12, 10), gift), (poly([(-24, -40), (16, -36), (18, -22), (-24, -26)]), crown)], bob)]
dune = lambda w, t: hills(w, t)
layers = [*stars(200, 5, 0.75), *glow("#FFF3C4", 170, 0.10, 6, 0.03, S_, moves=[move("scale", 6, 1, 1.12, 1)], near=0.12), path(poly([(-3, 0), (3, 0), (0.6, 330), (-0.6, 330)]), "#FFF3C4", 0.03, S_, alpha=0.5, moves=[move("alpha", 6, 0.6, 1, 0.6)]), path(star(4, 58, 7), "#FFF9E0", 0.04, S_, moves=[move("scale", 6, 1, 1.15, 1)]), path(star(4, 26, 7, turn=0.785), "#FFE9A0", 0.04, S_, moves=[move("scale", 6, 1.1, 0.9, 1.1)]),
          *art((0.5, 0.685), (0, 0), 0.08, [("".join(rect(x, -h, w, h + 20) for x, w, h in ((-74, 26, 24), (-46, 32, 36), (-12, 26, 28), (16, 36, 40), (54, 24, 26))) + oval(-30, -36, 10) + oval(34, -40, 11), "#4A4486"), ("".join(rect(x, y, 5, 8) for x, y in ((-64, -14), (-34, -24), (-4, -16), (26, -28), (38, -16), (64, -14))), "#FFD98A")]),
          path(hills(520, [24, 60, 30, 70]), "#5A4A86", 0.1, (0.1, 0.70), tile=520), path(hills(600, [20, 44, 26, 56]), "#7A5588", 0.2, (0, 0.74), tile=600, moves=[move("x", 48, 0, -600, ease="line")]), path(ALL(16), "#A86F7F", 0.45, H), path("".join(oval(x, y, w, 3) for x, y, w in ((40, 30, 40), (180, 44, 60), (320, 34, 36), (110, 70, 70), (270, 88, 50), (60, 120, 60), (220, 140, 80))), "#8F5A74", 0.46, H, tile=400, moves=[move("x", 12, 0, -400, ease="line")]),
          *rider(-106, "#B8323F", "#F2C04B", "#FFD98A", 0), *rider(4, "#3F6FB8", "#FFE07A", "#C98ACF", 0.3), *rider(112, "#4F9A6B", "#F2C04B", "#8FD0E0", 0.6), path(hills(480, [20, 50, 26]), "#4A2F56", 0.8, (0, 0.97), tile=480, moves=[move("x", 8, 0, -480, ease="line")])]
write(__file__, layers, ["#10123A", "#2F2F70", "#6B4F8F"], [0, 0.4, 0.7], L, still=2)
