"""Writes live.json: a fish tank in pixels. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, q = 24, random.Random(9)
FISH = {
    "tang": ([".......yyyy.....", ".x...xxxxxxxx...", ".xx.xxdddddxxx..", ".xxxxddddddxkx..", ".xx.xxddxxxxxxx.", ".x...xxxxxxxx...", ".......yyyy....."], {"x": "#3F7FE8", "d": "#1B2F7A", "y": "#F7D24B", "k": "#FFFFFF"}),
    "clown": (["....oooo.....", "x..oowooowo..", "xxoowwoowwkoo", "xxoowwoowwooo", "x..oowooowo..", "....oooo....."], {"x": "#F2812E", "o": "#F2812E", "w": "#FFFFFF", "k": "#1B1B2E"}),
    "angel": ([".....yy......", "....yy.......", "...yyyy......", "x.ykyyky.....", "xxykyykyyy...", "xxykyykyyky..", "x.ykyyky.....", "...yyyy......", "....yy.......", ".....yy......"], {"x": "#FFF1C2", "y": "#FFE27A", "k": "#3A2F4A"}),
    "neon": (["x..bbbb..", "xxbbbbbk.", "x.rrrrr.."], {"x": "#FF8AA0", "b": "#5FF0F0", "r": "#FF4F6B", "k": "#12203A"})}
def swim(kind, y, cell, every, phase, depth, way=1, dx=0):
    rows, inks = FISH[kind]
    beat = [r.replace("x", ".", 1) if r.startswith("x") or r.startswith(".x") else r for r in rows]
    if way < 0:
        rows, beat = [r[::-1] for r in rows], [r[::-1] for r in beat]
    return frames([rows, beat], inks, cell, 0.5, depth, (0.5, y), (0, dx), moves=[move("x", every, -way * 500, way * 500, phase=phase, ease="line"), move("y", 6, -8, 8, -8, phase=phase)])
def weed(h, k, w=9):
    g = Grid(w + 8, h)
    for y in range(h):
        x = w / 2 + 4 + 3 * math.sin((h - y) * 0.22 + k * math.pi / 2) * (h - y) / h
        g.box(x - 1, y, 3, 1, "a" if y % 6 < 4 else "b")
        if y % 6 == 2:
            g.box(x + (2 if y % 12 < 6 else -4), y - 1, 3, 2, "b")
    return g.rows
def plant(x, h, cell, phase, inks, depth):
    return frames([weed(h, k) for k in range(4)], dict(zip("ab", inks)), cell, 4, depth, (0.5, 0.90), (x, 6), (0.5, 1), phase=phase)
sand = Grid(140, 26)
for x in range(140):
    t = 5 - round(2.5 * math.sin(2 * math.pi * x / 140) + 1.5 * math.sin(6 * math.pi * x / 140))
    sand.box(x, t, 1, 26, "a")
    for y in range(t, 26):
        if q.random() < 0.16:
            sand.dot(x, y, q.choice("bcd"))
castle = Grid(38, 44)
castle.box(4, 16, 30, 28, "s"); castle.box(0, 8, 10, 36, "s"); castle.box(28, 4, 10, 40, "s")
for x0, y0, w in ((0, 5, 10), (28, 1, 10), (10, 13, 18)):
    for i in range(0, w, 4):
        castle.box(x0 + i, y0, 2, 3, "s")
castle.disc(19, 34, 5, 7, "k"); castle.box(14, 34, 11, 10, "k"); castle.box(3, 16, 3, 6, "k"); castle.box(31, 12, 3, 6, "k")
for x, y in ((6, 28), (12, 22), (24, 24), (31, 26), (2, 36), (34, 36), (8, 40), (27, 18), (17, 20)):
    castle.box(x, y, 4, 1, "t")
bub = lambda x, i: path(cells([".xx.", "x..x", "x..x", ".xx."], "x", 2), "#D9F7FF", 0.7, (0.5, 0.86), (x, 0), moves=[move("y", 6, 0, -760, phase=i / 6, ease="line"), move("x", 2, -4, 4, -4, phase=i / 3), move("scale", 6, 0.6, 1.5, phase=i / 6), move("alpha", 6, (0, 0), (0.04, 0.9), (0.92, 0.7), (1, 0), phase=i / 6)])
layers = [
    *[path(poly([(-w, -40), (w, -40), (w * 3 + s, 900), (-w * 3 + s, 900)]), "#BFF4FF", 0.05, (x, 0), alpha=0.10, moves=[move("alpha", e, 0.5, 1, 0.5, phase=x), move("x", e * 2, -12, 12, -12)]) for x, w, s, e in ((0.2, 18, -60, 6), (0.55, 28, 20, 8), (0.85, 16, 90, 12))],
    *swim("neon", 0.22, 4, 12, 0.1, 0.15), *swim("neon", 0.255, 4, 12, 0.14, 0.15), *swim("neon", 0.20, 4, 12, 0.18, 0.15), *swim("neon", 0.27, 4, 12, 0.21, 0.15),
    pixels(castle.rows, {"s": "#7C7FA8", "k": "#23305E", "t": "#A5A8CC"}, 4, 0.3, (0.5, 0.90), (76, 8), (0.5, 1)),
    *plant(-140, 46, 3.4, 0, ("#2F9A6B", "#5FD08A"), 0.25), *swim("angel", 0.55, 6, 24, 0.40, 0.35, -1), *swim("clown", 0.68, 5.4, 12, 0.35, 0.45), *swim("tang", 0.42, 6, 24, 0.42, 0.6), *swim("tang", 0.34, 4, 24, 0.9, 0.2, -1), *swim("clown", 0.76, 4.4, 24, 0.5, 0.42, -1),
    *plant(-104, 62, 4, 0.3, ("#1F7F5E", "#46B87A"), 0.55), *plant(160, 54, 4, 0.6, ("#C2476B", "#F07A92"), 0.6), *plant(-172, 38, 4, 0.8, ("#C2476B", "#F07A92"), 0.62), *[bub(-46, i) for i in range(6)],
    pixels(sand.rows, {"a": "#E8CF9A", "b": "#C9A66B", "c": "#FFF1C8", "d": "#D98A6B"}, 4, 0.72, (0.5, 0.90), hold=(0.5, 0), tile=True), path(ALL(100), "#E8CF9A", 0.72, (0.5, 0.90)),
    {"kind": "scatter", "depth": 0.8, "seed": 2, "count": 34, "cell": 2, "colors": ["#D9F7FF"], "every": [3, 8], "glow": [-0.3, 0.6]}]
write(__file__, layers, ["#5FD3E8", "#2F93D0", "#1F5FA8", "#1B3F80"], [0, 0.35, 0.7, 0.95], L, fps=24, still=2)
