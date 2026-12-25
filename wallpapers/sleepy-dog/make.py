"""Writes live.json: a dog that naps in a warm spot by the window. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 16, (0.5, 0.74)
breath = [move("scale", 4, 1, 1.035, 1)]
FUR, DARK, LIGHT, INK = "#D9965A", "#B8743F", "#F9E3C4", "#4A2C2A"
zed = lambda i: path(poly([(-8, -9), (8, -9), (8, -5), (-2, 6), (8, 6), (8, 10), (-9, 10), (-9, 6), (1, -5), (-8, -5)]), "#FFFFFF", 0.8, A, (-92, -86), moves=[move("y", 4, 0, -110, phase=i / 3, ease="line"), move("x", 4, 0, 16, -6, 14, phase=i / 3), move("scale", 4, 0.4, 1.4, phase=i / 3), move("alpha", 4, (0, 0), (0.2, 0.9), (0.7, 0.7), (1, 0), phase=i / 3)])
fringe = "".join(rect(s * (178 + 6) - 6, y, 12, 4) for s in (-1, 1) for y in range(-6, 60, 11))
layers = [
    path("".join(rect(x, -1200, 3, 2400) for x in (0, 60, 120, 180, 240, 300)), "#A8C9C0", 0.02, A, tile=360, alpha=0.5),
    path(rect(-128, -440, 256, 220), "#FFF8EC", 0.1, A), path(rect(-116, -428, 110, 196) + rect(6, -428, 110, 196), "#AEE0EE", 0.1, A), path(oval(60, -366, 26), "#FFF3B8", 0.1, A),
    *[path(oval(0, 0, 26, 11) + oval(-18, 4, 15, 8) + oval(20, 5, 16, 8), "#FFFFFF", 0.11, A, (0, y), moves=[move("x", 16, (0, -84), (0.94, 84), (0.95, -84), (1, -84), phase=p, ease="line"), move("alpha", 16, (0, 0), (0.12, 1), (0.8, 1), (0.93, 0), (1, 0), phase=p)]) for y, p in ((-392, 0.3), (-330, 0.8))],
    path(poly([(-116, -232), (-116, -266), (-70, -286), (-30, -262), (-6, -270), (-6, -232)]) + poly([(6, -232), (6, -272), (50, -258), (90, -284), (116, -262), (116, -232)]), "#8FC98A", 0.12, A), path(rect(-6, -432, 12, 206) + rect(-120, -334, 240, 8) + rect(-140, -226, 280, 12), "#FFF8EC", 0.13, A),
    path(rect(-2000, -92, 4000, 1200), "#E8C08A", 0.2, A), path(rect(-2000, -104, 4000, 14), "#FFF8EC", 0.2, A), path("".join(rect(0, y, 420, 2) for y in range(-60, 420, 46)) + "".join(rect((y * 7) % 380, y, 2, 46) for y in range(-60, 420, 46)), "#C99A60", 0.2, A, tile=420, alpha=0.7),
    path(poly([(-150, -90), (30, -90), (150, 130), (-60, 130)]), "#FFF6C8", 0.25, A, alpha=0.4, moves=[move("alpha", 8, 0.7, 1, 0.7)]),
    path(oval(0, 26, 184, 46), "#3F7F8F", 0.3, A), path(oval(0, 24, 164, 38), "#5FA8B0", 0.3, A), path(poly(around(0, 24, 146, 32), False), None, 0.3, A, stroke="#FFE3A0", width=3), path(oval(0, 30, 140, 24), "#2F6470", 0.35, A, alpha=0.6),
    path(curve([(96, 20), (140, 22), (142, -14), (118, -28), (112, -20), (126, -8), (118, 6), (90, 4)], True), DARK, 0.4, A, moves=[move("turn", 8, (0, 0), (0.6, 0), (0.66, -7), (0.72, 0), (0.78, -7), (0.84, 0), (1, 0))]),
    path(curve([(-96, 28), (-88, -24), (-30, -62), (50, -60), (108, -22), (112, 26), (60, 36), (-50, 36)], True), FUR, 0.45, A, moves=breath), path(curve([(-10, -62), (40, -64), (74, -44), (48, -30), (4, -34)], True), DARK, 0.46, A, moves=breath), path(curve([(44, 34), (40, 6), (72, -12), (104, 4), (108, 28), (80, 36)], True), "#CC8850", 0.46, A, moves=breath),
    path(curve([(-40, 34), (-20, 20), (30, 22), (40, 34), (0, 38)], True), LIGHT, 0.47, A), path(curve([(-134, 36), (-128, 24), (-90, 22), (-70, 36), (-100, 40)], True), LIGHT, 0.47, A), path(poly([(-122, 28), (-122, 36)], False) + poly([(-112, 27), (-112, 36)], False), None, 0.47, A, stroke=DARK, width=1.6),
    path(curve([(-150, 14), (-146, -10), (-118, -34), (-78, -38), (-46, -18), (-42, 10), (-66, 28), (-120, 30)], True), FUR, 0.5, A, moves=[move("y", 4, 0, -2.5, 0)]), path(curve([(-152, 14), (-148, 0), (-124, -6), (-104, 6), (-106, 24), (-132, 30)], True), LIGHT, 0.5, A, moves=[move("y", 4, 0, -2.5, 0)]),
    path(oval(-148, 6, 8, 6), INK, 0.51, A, moves=[move("y", 4, 0, -2.5, 0)]), path(curve([(-120, -12), (-113, -7), (-105, -11)]) + curve([(-146, 15), (-136, 20), (-124, 17)]), None, 0.51, A, stroke=INK, width=2.4, moves=[move("y", 4, 0, -2.5, 0)]),
    path(curve([(0, 0), (22, 4), (34, 30), (26, 52), (8, 48), (-6, 20)], True), DARK, 0.52, A, (-82, -34), moves=[move("y", 4, 0, -2.5, 0), move("turn", 16, (0, 0), (0.4, 0), (0.415, 16), (0.43, 0), (0.445, 12), (0.46, 0), (1, 0))]),
    path(oval(-62, 25, 26, 7), "#E8483F", 0.49, A, moves=[move("y", 4, 0, -1.5, 0)]), path(oval(-88, 34, 6), "#FFD24B", 0.52, A), *[zed(i) for i in range(3)],
    path(oval(0, 0, 16), "#F2545B", 0.6, A, (128, 86)), path(curve([(-14, -6), (0, 2), (14, -8)]) + curve([(-13, 8), (0, 3), (12, 10)]), None, 0.6, A, (128, 86), stroke="#FFF8EC", width=2.4), path(oval(4, 17, 16, 4), "#A8784A", 0.58, A, (128, 86), alpha=0.5),
    *[path(poly([(-3, 0), (0, -2), (3, 0), (0, 2)]), "#FFFBE0", 0.85, A, (x, y), alpha=0.8, moves=[move("y", 8, 0, -40, 0, phase=p), move("x", 16, -14, 14, -14, phase=p), move("alpha", 8, 0.1, 1, 0.1, phase=p * 2)]) for x, y, p in ((-60, -150, 0), (20, -120, 0.3), (70, -60, 0.6), (-20, -90, 0.8), (110, -10, 0.15))]]
write(__file__, layers, ["#BFDCD2", "#CDE6DA", "#CDE6DA"], [0, 0.5, 1], L, still=1)
