"""Writes live.json: An open car drives along the coast at golden hour. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.80)
q = random.Random(8)
WHITE, RED, DARK = "#FFF6E6", "#E8504A", "#A8303A"
tyre = lambda x: [path(oval(x, 30, 22), "#2A2438", 0.62, A), path(oval(x, 30, 13), "#E3DDE8", 0.63, A), path("".join(rect(-1.4, -12, 2.8, 24) for _ in (0,)) + poly([(-12, -1.4), (12, -1.4), (12, 1.4), (-12, 1.4)]), "#8A8298", 0.64, A, (x, 30), moves=[move("turn", 1, 0, 360, ease="line")]), path(oval(x, 30, 4), "#5F586F", 0.65, A)]
body = curve([(-146, 22), (-150, 2), (-140, -14), (-96, -22), (-60, -23), (40, -23), (70, -20), (116, -14), (142, -2), (148, 16), (142, 26), (60, 30), (-60, 30)], True)
bump = [move("y", 1.5, 0, -1.6, 0)]
def palm(x, s, seed):
    lean = 14 * s
    t = ribbon([(x, 0, 7 * s), (x + lean * 0.3, -70 * s, 5 * s), (x + lean, -150 * s, 3.6 * s)])
    f = ""
    for a, k in ((-2.9, 0.95), (-2.4, 1.05), (-1.85, 0.85), (-1.25, 0.85), (-0.7, 1.05), (-0.2, 0.95), (0.35, 0.7), (2.75, 0.7)):
        cx, cy = x + lean, -150 * s
        ex, ey = cx + 66 * s * k * math.cos(a), cy + 66 * s * k * math.sin(a) + 34 * s
        mx, my = cx + 36 * s * k * math.cos(a), cy + 46 * s * k * math.sin(a) - 4 * s
        f += curve([(cx, cy - 3 * s), (mx, my - 6 * s), (ex, ey), (mx, my + 8 * s), (cx, cy + 4 * s)], True)
    return t, f
near = [palm(60, 1.0, 1), palm(250, 1.2, 2), palm(430, 0.9, 3)]
layers = [*sun((0.5, 0.50), 56, "#FFF0B8", "#FFD98A", 4.2), *clouds([(0.31, 520, 1), (0.39, 600, 1)], "#FFD8C0", L, 0.7, 0.05, 1.2), path(ALL(0), "#3F8FB0", 0.1, (0.5, 0.57)), *[path("".join(rect(-w / 2 + dx, y, w, 3) for y, w, dx in l), "#FFE9B0", 0.11, (0.5, 0.57), alpha=0.8, moves=[move("x", 4, -5, 5, -5, phase=p)]) for p, l in ((0, [(6, 96, 2), (24, 66, -6), (42, 40, 4)]), (0.5, [(15, 80, 6), (33, 52, 3), (52, 26, -4)]))],
          *art((0.16, 0.57), (0, 0), 0.12, [(curve([(-140, 4), (-90, -34), (-40, -46), (6, -24), (40, 4)]) + "Z", "#4F6F9A")]), path(curve([(100, 0), (100, -44), (126, -4)], False) + "Z" + curve([(96, -2), (96, -34), (78, -4)], False) + "Z", "#FFF6E6", 0.13, (0, 0.612), tile=600, moves=[move("x", 24, 0, 600, ease="line")]), path(curve([(74, 2), (130, 2), (122, 11), (82, 11)], True), "#A85A4A", 0.13, (0, 0.612), tile=600, moves=[move("x", 24, 0, 600, ease="line")]),
          path(hills(480, [16, 30, 12, 34, 18]), "#4F8A6A", 0.3, (0, 0.76), tile=480, moves=[move("x", 8, 0, -480, ease="line")]), path("".join(t for t, _ in near), "#7A4A3F", 0.35, (0, 0.80), tile=560, moves=[move("x", 4, 0, -560, ease="line")]), path("".join(f for _, f in near), "#2F7A5F", 0.36, (0, 0.80), tile=560, moves=[move("x", 4, 0, -560, ease="line")]),
          path("".join(rect(x, -20, 6, 30) for x in range(0, 280, 70)) , "#E3D6DC", 0.4, (0, 0.80), tile=280, moves=[move("x", 2, 0, -280, ease="line")]), path(rect(-2000, -18, 4000, 8), "#F7EFF0", 0.41, (0.5, 0.80)), path(ALL(8), "#5A5470", 0.5, (0.5, 0.80)), path(rect(-2000, 8, 4000, 5), "#7F7898", 0.51, (0.5, 0.80)), path("".join(rect(x, 92, 60, 6) for x in range(0, 280, 140)), "#FFE9B8", 0.51, (0, 0.80), tile=280, moves=[move("x", 1, 0, -280, ease="line")]),
          path(oval(0, 52, 158, 9), "#3A3450", 0.55, A, alpha=0.7), *art(A, (0, 0), 0.6, [(poly([(34, -22), (14, -56), (19, -57), (42, -22)]), "#C9E3EC"), (ribbon([(38, -22, 2), (15, -57, 2)]), WHITE), (curve([(-64, -20), (-66, -44), (-52, -46), (-46, -20)], True) + curve([(-24, -20), (-26, -42), (-12, -44), (-6, -20)], True), "#8A4A3A"), (body, RED), (curve([(-146, 6), (-60, 2), (60, 2), (146, 8), (146, 14), (60, 9), (-60, 9), (-148, 13)], True), WHITE), (curve([(-146, 22), (-60, 24), (60, 24), (146, 20), (142, 27), (60, 31), (-60, 31), (-142, 28)], True), DARK), (ribbon([(-44, -20, 0.8), (-46, 4, 1), (-42, 24, 0.8)]) + ribbon([(30, -20, 0.8), (34, 4, 1), (32, 24, 0.8)]), DARK), (poly(rounded(-38, -12, 14, 4, 2)), WHITE), (oval(141, 0, 6, 8), "#FFF0B8"), (poly(rounded(-151, -6, 7, 13, 3)), "#FFB04F"), (poly(rounded(126, 18, 28, 8, 4)) + poly(rounded(-156, 18, 28, 8, 4)), "#E3DDE8"), (ribbon([(12, -24, 2), (4, -36, 2)]), "#3A2F3F"), (oval(-92, 30, 27, 27) + oval(92, 30, 27, 27), "#2A2438")], bump), *tyre(-92), *tyre(92),
          path(curve([(-120, -24), (-122, -42), (-106, -44), (-70, -42), (-70, -24)], True), "#D99A5F", 0.59, A, moves=bump), path(rect(-108, -45, 4, 22) + rect(-86, -45, 4, 22), "#8A4A3A", 0.595, A, moves=bump)]
write(__file__, layers, ["#6F6FC0", "#F2A08F", "#FFD08A"], [0, 0.36, 0.56], L, still=2)
