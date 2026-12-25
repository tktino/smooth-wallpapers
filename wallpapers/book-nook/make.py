"""Writes live.json: a chair, a lamp, a fire and one more chapter. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.66)
q = random.Random(12)
def books(x, y, w, seed):
    s, o, cx = random.Random(seed), {}, x
    while cx < x + w - 9:
        b, h, c = s.uniform(6, 11), s.uniform(28, 43), s.choice(["#B8483F", "#D9964B", "#4F7A6B", "#3F5A80", "#8A5A7F", "#D9C9A0"])
        if s.random() < 0.1:
            cx += 12
        o[c] = o.get(c, "") + rect(cx, y - h, b, h); cx += b + 0.8
    return o
shelves, wood = {}, ""
for r in range(5):
    for x in (-178, 74):
        for c, d in books(x + 6, -110 - r * 56, 94, r * 7 + x).items():
            shelves[c] = shelves.get(c, "") + d
case = rect(-180, -396, 106, 396) + rect(72, -396, 106, 396)
boards = "".join(rect(x, -110 - r * 56, 106, 6) for r in range(6) for x in (-180, 72)) + "".join(rect(x, -396, 6, 396) for x in (-180, -80, 72, 172)) + rect(-184, -402, 114, 9) + rect(68, -402, 114, 9)
flame = [curve([(-26, 0), (-30, -26), (-14, -44), (-12, -70), (4, -48), (16, -60), (28, -24), (24, 0)], True), curve([(-24, 0), (-28, -34), (-18, -54), (-2, -40), (8, -76), (22, -40), (28, -16), (22, 0)], True), curve([(-26, 0), (-24, -30), (-6, -62), (2, -44), (18, -52), (30, -28), (24, 0)], True)]
small = [curve([(-13, 0), (-13, -16), (-3, -34), (6, -20), (13, 0)], True), curve([(-13, 0), (-10, -20), (3, -36), (10, -16), (13, 0)], True), curve([(-13, 0), (-15, -14), (0, -30), (11, -18), (12, 0)], True)]
warm = [move("scale", 2, 1, 1.05, 0.97, 1.03, 1)]
layers = [path("".join(rect(x, -1200, 2, 2400) for x in range(0, 360, 30)), "#5F3A40", 0.02, A, tile=360, alpha=0.5), path(case, "#4A2A2A", 0.1, A), *[path(d, c, 0.11, A) for c, d in shelves.items()], path(boards, "#7A4A36", 0.12, A),
          path(rect(-72, -400, 144, 160), "#7A4A36", 0.1, A), path(rect(-62, -390, 124, 140), "#23325A", 0.1, A), *falling(16, (14, 24), [[(oval(0, 0, 1.9), "#E8F0FF")]], L, 6, 0, (3, 6), (4, 6), 0.101, wide=124, high=140)[:0], *[path(oval(0, 0, 1.9), "#E8F0FF", 0.1, A, (x, -390), moves=[move("y", 6, 0, 138, phase=p, ease="line"), move("x", 6, -4, 4, -4, phase=p), move("alpha", 6, (0, 0), (0.06, 1), (0.94, 1), (1, 0), phase=p)]) for x, p in ((-50, 0), (-34, 0.4), (-18, 0.7), (-4, 0.15), (12, 0.55), (28, 0.3), (42, 0.85), (52, 0.05))], path(rect(-2.5, -390, 5, 140) + rect(-62, -324, 124, 5) + rect(-78, -250, 156, 9), "#A8704A", 0.105, A),
          path(rect(-66, -150, 132, 150), "#9A5A4A", 0.15, A), path("".join(rect(-64 + (i % 5) * 27 + (r % 2) * -13, -146 + r * 15, 24, 12) for r in range(10) for i in range(5) if -66 <= -64 + (i % 5) * 27 + (r % 2) * -13 and -64 + (i % 5) * 27 + (r % 2) * -13 <= 42), "#B06A55", 0.15, A), path(curve([(-46, 0), (-46, -72), (0, -108), (46, -72), (46, 0)]) + "Z", "#1F1418", 0.16, A), path(rect(-80, -164, 160, 16), "#A8704A", 0.17, A),
          path(oval(0, -30, 60, 52), "#FF8A3F", 0.17, A, alpha=0.22, moves=warm), *[path(d, "#FF7A3A", 0.18, A, (0, -8), moves=[f]) for d, f in zip(flame, flick(3, 0.75))], *[path(d, "#FFD25E", 0.19, A, (0, -8), moves=[f]) for d, f in zip(small, flick(3, 0.75, 0.2))], path(poly([(-32, -12), (30, -4), (30, 2), (-32, -5)]) + poly([(32, -12), (-30, -4), (-30, 2), (32, -5)]), "#6B3F30", 0.2, A),
          path(rect(-14, -184, 10, 20) + rect(-28, -180, 9, 16), "#F2E4C8", 0.2, A), path(oval(44, -172, 10, 9) + rect(40, -186, 8, 8), "#5F8F8A", 0.2, A),
          path(rect(-3000, 0, 6000, 1400), "#6B4034", 0.3, A), path("".join(rect(0, y, 420, 2) for y in range(30, 420, 34)), "#573228", 0.3, A, tile=420), path(oval(-6, 92, 178, 58), "#A83F45", 0.31, A), path(oval(-6, 90, 156, 48), "#C85A55", 0.31, A), path(poly(around(-6, 90, 138, 40), False), None, 0.31, A, stroke="#F2D2A0", width=3),
          *[path(oval(0, 0, r), "#FFC46B", 0.32, A, (92, -96), alpha=0.08, moves=warm) for r in (150, 105, 64)],
          # the chair, the lamp, the cat on the arm
          *[path(d, c, 0.5, A, (-66, 90)) for d, c in ((rect(-46, 20, 10, 22) + rect(40, 20, 10, 22), "#4A2A2A"), (curve([(-56, 24), (-62, -70), (-44, -118), (0, -128), (42, -118), (56, -70), (56, 24)], True), "#3F6F6B"), (curve([(-38, -20), (-42, -72), (-28, -102), (0, -108), (28, -102), (40, -72), (38, -20)], True), "#4F8580"), (poly(rounded(-44, -22, 88, 30, 12)), "#5F9A92"), (poly(rounded(-68, -36, 30, 66, 13)) + poly(rounded(38, -36, 30, 66, 13)), "#4A7F7A"), (poly(rounded(-20, -62, 40, 38, 7)), "#E8A85E"))],
          path(poly([(-22, -28), (0, -23), (0, -20), (-22, -25)]) + poly([(22, -28), (0, -23), (0, -20), (22, -25)]), "#B8483F", 0.55, A, (-66, 82)), path(poly([(-20, -31), (0, -25), (0, -23), (-20, -28)]) + poly([(20, -31), (0, -25), (0, -23), (20, -28)]), "#FFF6E0", 0.56, A, (-66, 82)), path(curve([(0, -25), (10, -38), (20, -30), (10, -28)], True), "#FFFDF0", 0.57, A, (-66, 82), moves=[move("turn", 24, (0, 0), (0.45, 0), (0.5, -86), (0.52, -86), (1, -86)), move("alpha", 24, (0, 0), (0.44, 0), (0.455, 1), (0.5, 1), (0.52, 0), (1, 0))]),
          path(rect(90, -92, 5, 190) + oval(92, 98, 24, 6), "#4A3A3A", 0.5, A), path(poly([(66, -84), (118, -84), (106, -126), (78, -126)]), "#FFDF9A", 0.51, A, moves=[move("alpha", 12, (0, 1), (0.7, 1), (0.71, 0.75), (0.72, 1), (0.73, 0.8), (0.74, 1), (1, 1))]), path(rect(60, 36, 62, 6) + rect(66, 42, 5, 52) + rect(110, 42, 5, 52), "#8A5A40", 0.52, A), path(poly([(72, 18), (90, 18), (88, 36), (74, 36)]), "#F2E4C8", 0.53, A), *[path(curve([(0, 0), (4, -8), (-2, -16), (3, -26), (0, -16), (6, -8)], True), "#FFFFFF", 0.54, A, (81, 16), moves=[move("y", 4, 6, -18, phase=p, ease="line"), move("alpha", 4, (0, 0), (0.3, 0.6), (1, 0), phase=p)]) for p in (0, 0.5)],
          path(curve([(-24, 0), (-22, -18), (-2, -24), (20, -18), (26, 0)], True), "#3A3040", 0.6, A, (30, 120), moves=[move("scale", 4, 1, 1.03, 1)]), path(oval(-20, -10, 12, 10) + poly([(-30, -14), (-30, -27), (-21, -18)]) + poly([(-18, -18), (-10, -26), (-10, -13)]), "#3A3040", 0.61, A, (30, 120)), path(curve([(-27, -9), (-24, -7), (-21, -9)]) + curve([(-18, -9), (-15, -7), (-12, -9)]), None, 0.62, A, (30, 120), stroke="#FFD98A", width=1.3), path(curve([(22, -6), (40, -4), (46, -18), (50, -16), (44, 4), (20, 4)], True), "#3A3040", 0.6, A, (30, 120), moves=[move("turn", 8, 0, -9, 4, 0)])]
write(__file__, layers, ["#6B4247", "#7A4C4C", "#7A4C4C"], [0, 0.5, 1], L, still=2)
