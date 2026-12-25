"""Writes live.json: Badminton: a shuttlecock drifts down and flies up again. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 8, (0.5, 0.58)
q = random.Random(2)
T = 4
fe = [(-1, -44, -84), (-0.66, -30, -92), (-0.33, -15, -97), (0, 0, -99), (0.33, 15, -97), (0.66, 30, -92), (1, 44, -84)]
feather = lambda b, x, y: curve([(b * 11, -8), (x * 0.72 - 6, y * 0.66), (x - 8, y + 6), (x, y - 4), (x + 8, y + 6), (x * 0.72 + 6, y * 0.66)], True)
fly = [move("y", T, (0, 128), (0.12, -40), (0.32, -118), (0.45, -130), (0.75, -30), (1, 128)), move("x", T, (0, 14), (0.32, -40), (0.5, -52), (0.8, -8), (1, 14)), move("turn", T, (0, 170), (0.10, 176), (0.2, 330), (0.32, 344), (0.5, 372), (0.7, 356), (1, 350), ease="line"), move("scale", T, (0, 0.9), (0.4, 1.12), (1, 0.9))]
fly[2] = move("turn", T, (0, 0), (0.05, -170), (0.32, -190), (0.5, -346), (0.62, -372), (0.75, -354), (0.88, -364), (1, -360))
strings = "".join(poly([(x, -58 * math.sqrt(1 - (x / 47) ** 2)), (x, 58 * math.sqrt(1 - (x / 47) ** 2))], False) for x in range(-40, 41, 8)) + "".join(poly([(-47 * math.sqrt(1 - (y / 58) ** 2), y), (47 * math.sqrt(1 - (y / 58) ** 2), y)], False) for y in range(-48, 49, 8))
hit = [move("turn", T, (0, 54), (0.10, 72), (0.3, 60), (0.8, 34), (0.94, 40), (1, 54)), move("y", T, (0, 0), (0.08, -26), (0.3, 0), (0.88, 16), (1, 0))]
C = (0.5, 0.66)
back = lambda l: [(a, b) for a, b in l]
layers = [path(poly([(-2000, -900), (2000, -900), (2000, 60), (-2000, 60)]), "#1F5F78", 0.02, A), *[path(poly([(x, -500), (x + w, -500), (x + w + 130 * s, 500), (x - 130 * s * -1, 500)]), "#BFF0F5", 0.03, A, alpha=0.10, moves=[move("alpha", 8, 0.7, 1, 0.7, phase=p)]) for x, w, s, p in ((-190, 60, 1, 0), (-10, 60, 0.4, 0.4), (120, 60, -0.6, 0.7))], path(ALL(60), "#2F9A6F", 0.1, A), path(poly([(-2000, 60), (2000, 60), (2000, 66), (-2000, 66)]), "#237A58", 0.1, A), path(poly([(-120, 66), (-114, 66), (-214, 420), (-224, 420)]) + poly([(120, 66), (114, 66), (214, 420), (224, 420)]) + poly([(-3, 66), (3, 66), (6, 420), (-6, 420)]) + rect(-2000, 104, 4000, 5) + rect(-2000, 236, 4000, 8), "#F2FBF6", 0.12, A),
          path(rect(-190, -84, 380, 104), "#0F3A4A", 0.2, A, alpha=0.35), path("".join(rect(x, -84, 1.2, 104) for x in range(-190, 191, 9)) + "".join(rect(-190, y, 380, 1.2) for y in range(-78, 20, 9)), "#9AC4C8", 0.21, A, alpha=0.7), path(rect(-190, -92, 380, 11), "#FFFFFF", 0.22, A), path(oval(0, 0, 30, 7), "#1F6F50", 0.25, A, (0, 200), alpha=0.6, moves=[fly[1], move("scale", T, (0, 1.2), (0.4, 0.6), (1, 1.2))]),
          *art(A, (0, 0), 0.6, [("".join(feather(*v) for v in fe[::2]), "#FFFFFF"), ("".join(feather(*v) for v in fe[1::2]), "#DDEBF2"), ("".join(ribbon([(b * 10, -6, 1.1), (x * 0.96, y * 0.94, 0.7)]) for b, x, y in fe), "#A9C2CF"), (ribbon([(-23, -44, 1.6), (0, -48, 1.6), (23, -44, 1.6)]) + ribbon([(-16, -26, 1.6), (0, -29, 1.6), (16, -26, 1.6)]), "#7FA0B0"), (curve([(-14, -8), (14, -8), (15, 4), (9, 16), (0, 19), (-9, 16), (-15, 4)], True), "#F7F0E0"), (rect(-15, -9, 30, 7), "#E8404A")], fly),
          path(shifted(strings, 0, -150), None, 0.7, A, (150, 250), stroke="#F7FBFC", width=1.1, moves=[move("turn", T, (0, -62), (0.10, -76), (0.3, -62), (0.85, -44), (1, -62))]), path(shifted(poly(around(0, 0, 47, 58, 8)), 0, -150), None, 0.71, A, (150, 250), stroke="#FF8A3F", width=6.5, moves=[move("turn", T, (0, -62), (0.10, -76), (0.3, -62), (0.85, -44), (1, -62))]), *art(A, (150, 250), 0.72, [(rect(-2.6, -92, 5.2, 74), "#E3E9F0"), (poly([(-9, -93), (9, -93), (3, -80), (-3, -80)]), "#FF8A3F"), (poly(rounded(-6.5, -22, 13, 84, 4)), "#2A2F45"), ("".join(poly([(-6.5, y), (6.5, y + 5), (6.5, y + 8), (-6.5, y + 3)]) for y in range(-18, 52, 12)), "#4A5270")], [move("turn", T, (0, -62), (0.10, -76), (0.3, -62), (0.85, -44), (1, -62))])]
write(__file__, layers, ["#174A60", "#2A7A90"], [0, 0.6], L, still=2.4)
