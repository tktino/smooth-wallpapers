"""Writes live.json: camels that walk through the evening. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, G = 48, (0.5, 0.735)
LEGS = [["..x.x......x.x..", "..x..x.....x..x.", ".xx..x....xx..x.", ".x....x...x....x", ".x....x...x....x"], ["..x.x......x.x..", "..x.x......x.x..", "...xx.......xx..", "...x.x......x.x.", "...x.x......x.x."],
        ["..x.x......x.x..", "...xx.......xx..", "...x........x...", "..xx.......xx...", "..x.x......x.x.."], ["..x.x......x.x..", "..x.x......x.x..", "..xx.......xx...", ".x.x......x.x...", ".x.x......x.x..."]]
TOP = ["....................xx.", "...................xxxx", "......cc...........xxxx", ".....cccc..........xx..", ".....pppp..........xx..", "....pppppp........xx...", "...xxppppxx.......xx...", "..xxxqppqxxxxx...xxx...", ".xxxxqqqqxxxxxxxxxxx...", "x.xxxxxxxxxxxxxxxxx....", "x.xxxxxxxxxxxxxxxx.....", "...xxxxxxxxxxxxx......."]
def camel(k):
    return TOP + ["." + r + "......" for r in LEGS[k]]
man = ["..rr....", ".rrrr...", ".aakr...", "..aa....", ".wwww...", "wwwwww..", "wwwwww..", ".wwwww..", ".wwww..."]
ride = lambda x, s, p, ink, cloth: frames([camel(k) for k in range(4)], {"x": ink, "p": cloth, "q": "#F7D26B", "c": "#F2E3C8"}, 3.2 * s, 1.6, 0.6, G, (x, 6), (0.5, 1), [move("y", 0.8, 0, -1.6, 0, phase=p)], p)
sand = lambda cols, high, w, c, cell, d, at, off, times: pixels(bank(cols, high, w, 60), dict(zip("abc", c)), cell, d, at, off, (0.5, 0), tile=True, moves=[move("x", L / times, 0, -cols * cell, ease="line")])
layers = [
    path(oval(0, 0, 84), "#FFE9A8", 0.02, (0.5, 0.46)), *glow("#FFD98A", 230, 0.08, 6, 0.02, (0.5, 0.46), near=0.42), {"kind": "scatter", "seed": 4, "count": 40, "cell": 1.5, "colors": ["#FFF6E0"], "every": [3, 8], "glow": [0, 0.8], "between": [0, 0.25]},
    *[path(rect(0, 0, w, 6) + rect(18, -6, w * 0.5, 6), "#FFD9B8", 0.05, (0, y), tile=t, alpha=0.6, moves=[move("x", 48, 0, -t, ease="line")]) for y, w, t in ((0.16, 110, 340), (0.25, 70, 260), (0.31, 130, 400))],
    sand(130, 34, [(20, 1, 0.2), (8, 3, 0.4)], ("#E58A6B", "#D9785E", "#C96A58"), 3, 0.15, (0.5, 0.52), (0, 0), 1), sand(140, 36, [(18, 1, 0.6), (9, 2, 0.1), (3, 5, 0.3)], ("#D96F50", "#C25A48", "#AB4A46"), 3, 0.3, (0.5, 0.60), (0, 0), 2),
    pixels(bank(160, 12, [(5, 1, 0.5), (2, 3, 0.2)], 60), {"a": "#C2563F", "b": "#9E3F3E", "c": "#84323C"}, 3, 0.45, G, (0, -22), (0.5, 0), tile=True, moves=[move("x", 12, 0, -480, ease="line")]),
    *ride(-124, 0.92, 0.3, "#6B2A38", "#D9A441"), *ride(-26, 0.96, 0.7, "#5E2434", "#4F8A8F"), *ride(76, 1.0, 0.1, "#541F30", "#C8473A"), pixels(man, {"r": "#F2E3C8", "a": "#8A4A3A", "k": "#2A1020", "w": "#F7D9A8"}, 3.2, 0.62, G, (64, -40), (0.5, 1), moves=[move("y", 0.8, 0, -1.6, 0, phase=0.1)]),
    path(ALL(150), "#84323C", 0.45, G),
    path(oval(0, 0, 150, 5), "#5E1F33", 0.55, G, (-20, 8), alpha=0.35),
    *[path(rect(0, 0, 9, 3) + rect(60, 16, 6, 3) + rect(130, 6, 10, 3) + rect(200, 22, 7, 3), "#E58A6B", 0.58, G, (0, 14), tile=240, alpha=0.6, moves=[move("x", 6, 0, -240, ease="line")])],
    sand(120, 30, [(14, 1, 0.1), (6, 3, 0.7)], ("#7A2C3E", "#5E2036", "#48182E"), 5, 0.85, (0.5, 0.90), (0, -20), 6),
    *falling(10, (4, 8), [[(rect(-1.2, -1.2, 2.4, 2.4), "#FFE3B0")]], L, 3, -34, depth=0.9, alpha=0.7)]
write(__file__, layers, ["#5A3A7E", "#C2587A", "#F58A5E", "#FFC27A"], [0, 0.22, 0.42, 0.56], L, fps=20, still=4)
