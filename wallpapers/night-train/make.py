"""Writes live.json: the view from a night train. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, W = 24, (0.5, 0.50)
hole = rounded(-140, -190, 280, 330, 26)
wall = [(-1200, -1400), (1200, -1400), (1200, 1400), (-1200, 1400)]
town = Grid(200, 40)
r = random.Random(2)
x = 0
while x < 194:
    w, h = r.randint(8, 16), r.randint(8, 26)
    town.box(x, 40 - h, min(w, 200 - x), h, "a")
    for j in range(w // 2):
        town.box(x + j, 40 - h - j // 2 - 1, max(1, w - 2 * j), 1, "a")
    for i in range(x + 2, x + w - 2, 4):
        for j in range(43 - h, 38, 5):
            if r.random() < 0.6:
                town.box(i, j, 2, 2, "y")
    x += w + r.randint(0, 9)
pass_ = lambda t, every: [move("x", every, 0, -t, ease="line")]
cup = Grid(24, 18)
cup.box(2, 4, 16, 12, "w"); cup.box(3, 16, 14, 1, "g"); cup.box(18, 6, 4, 2, "w"); cup.box(20, 8, 2, 4, "w"); cup.box(18, 11, 4, 2, "w"); cup.box(2, 4, 16, 2, "t"); cup.box(4, 8, 12, 2, "r"); cup.box(15, 6, 2, 9, "g")
rumble = [move("y", 0.75, 0, -1.2, 0, 0.8, 0)]
layers = [
    {"kind": "scatter", "seed": 5, "count": 120, "cell": 1.5, "colors": ["#FFFFFF", "#C9D6FF"], "every": [2, 7], "glow": [0.1, 0.9], "between": [0, 0.6]},
    path(oval(0, 0, 30), "#FFF3D0", 0.02, W, (64, -110)), *glow("#FFF3D0", 80, 0.10, 4, 0.02, W, (64, -110), near=0.5), path(oval(-6, 6, 5) + oval(9, -8, 7) + oval(10, 12, 4), "#EBD9A8", 0.02, W, (64, -110)),
    pixels(bank(160, 40, [(26, 1, 0.1), (10, 3, 0.5)], 50), {"a": "#3A4A8C", "b": "#2F3C78", "c": "#2A3468"}, 3, 0.08, W, (0, -50), (0.5, 0), tile=True, moves=pass_(480, 24)),
    pixels(town.rows, {"a": "#1D2350", "y": "#FFD27A"}, 3, 0.15, W, (0, 100), (0.5, 1), tile=True, moves=pass_(600, 12)), path(rect(-2000, 99, 4000, 200), "#1D2350", 0.15, W),
    pixels(pines(120, 50, 16, 40, (8, 16), 5), {"a": "#10163A", "b": "#232C5E"}, 3.5, 0.25, W, (0, 150), (0.5, 1), tile=True, moves=pass_(420, 4)),
    path(rect(0, -200, 5, 400) + rect(-16, -150, 37, 4) + rect(-10, -130, 25, 4), "#0B0F28", 0.3, W, tile=520, moves=pass_(520, 2)), path(curve([(0, -148), (130, -118), (260, -108), (390, -118), (520, -148)]) + curve([(0, -128), (130, -98), (260, -88), (390, -98), (520, -128)]), None, 0.3, W, stroke="#0B0F28", width=1.4, tile=520, moves=pass_(520, 2)),
    path(poly([(-60, -190), (-10, -190), (-110, 140), (-160, 140)]) + poly([(10, -190), (26, -190), (-74, 140), (-90, 140)]), "#FFFFFF", 0.35, W, alpha=0.06),
    path(hollow(wall, hole), "#7A3B3F", 0.4, W), path("".join(rect(x, -1400, 3, 2800) for x in range(0, 40, 40)), "#8C4848", 0.4, W, (0, 0), tile=40, alpha=0.0),
    path(hollow(rounded(-154, -204, 308, 358, 36), hole), "#C98B52", 0.42, W), path(poly(hole, True), None, 0.43, W, stroke="#5A2A30", width=4),
    path(rect(-2000, 176, 4000, 1200), "#5E2C34", 0.41, W), path(rect(-2000, 172, 4000, 5), "#C98B52", 0.41, W),
    *[path(curve([(s * 186, -240), (s * 100, -240), (s * (104 + 6), -120), (s * 142, -10), (s * 150, 60), (s * 190, 64)]) + "Z", "#C8473A", 0.6, W, moves=[move("x", 3, -1.5, 1.5, -1.5, phase=0.3 * s)]) for s in (-1, 1)],
    *[path(curve([(s * (120 + 16 * k), -240), (s * (124 + 14 * k), -120), (s * (152 + 8 * k), 56)]), None, 0.6, W, stroke="#96302F", width=3, moves=[move("x", 3, -1.5, 1.5, -1.5, phase=0.3 * s)]) for s in (-1, 1) for k in (0, 1, 2)],
    path(rect(-2000, -252, 4000, 14), "#E0AE6B", 0.62, W), path(rect(-2000, -238, 4000, 4), "#96602F", 0.62, W),
    path(poly([(-124, 168), (124, 168), (150, 204), (-150, 204)]), "#E0AE6B", 0.7, W), path(rect(-150, 204, 300, 12), "#A8703C", 0.7, W), path(rect(-12, 216, 24, 700), "#8A5630", 0.68, W),
    pixels(cup.rows, {"w": "#FFF6E6", "g": "#D9C6B0", "t": "#A8602F", "r": "#4F8A8F"}, 3.2, 0.8, W, (-50, 190), (0.5, 1), moves=rumble),
    *[pixels([".xx.", "xxx.", ".xxx", "..x."], {"x": "#FFF6E6"}, 3, 0.8, W, (-56, 136), moves=[move("y", 4, 0, -64, phase=k / 4, ease="line"), move("x", 4, 0, 6, -4, phase=k / 4), move("alpha", 4, (0, 0), (0.25, 0.5), (1, 0), phase=k / 4)]) for k in range(4)],
    pixels(["bbbbbbbbbbbbbbbbbbbb", "wwwwwwwwwwwwwwwwwwwb", "bbbbbbbbbbbbbbbbbbbb", ".rrrrrrrrrrrrrrrrrrr", ".wwwwwwwwwwwwwwwwwwr", ".rrrrrrrrrrrrrrrrrrr"], {"b": "#3F6F8F", "w": "#F8EEDC", "r": "#D9A441"}, 4, 0.8, W, (58, 190), (0.5, 1), moves=rumble)]
write(__file__, layers, ["#141A48", "#2A3478", "#4F4A98"], [0, 0.4, 0.7], L, fps=30, still=3)
