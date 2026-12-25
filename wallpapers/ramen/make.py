"""Writes live.json: a small ramen shop on a rainy night. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

A, C, L = (0.5, 0.80), 4, 16
back, front = Grid(80, 66), Grid(80, 66)
back.box(4, 8, 72, 42, "i"); back.box(4, 8, 72, 12, "j")
for y in (24, 32):
    back.box(8, y + 5, 64, 1, "k")
    for i, x in enumerate(range(10, 70, 5)):
        if (i * 7 + y) % 5:
            back.box(x, y + (i % 2), 3, 5 - (i % 2), "rgyw"[(i + y) % 4]); back.dot(x + 1, y - 1 + (i % 2), "k")
front.box(0, 0, 80, 5, "R"); front.box(2, 5, 76, 2, "D"); front.box(0, 0, 80, 1, "O")
for i in range(5):
    front.box(8 + i * 13, 8, 12, 11, "n"); front.box(8 + i * 13, 8, 12, 1, "N")
    front.box(12 + i * 13, 11, 4, 1, "w"); front.box(11 + i * 13, 13, 6, 1, "w"); front.box(12 + i * 13, 14, 4, 3, "w")
front.box(2, 5, 3, 61, "D"); front.box(75, 5, 3, 61, "D")
front.box(0, 42, 80, 3, "T"); front.box(0, 45, 80, 1, "D"); front.box(5, 46, 70, 18, "p")
for x in range(5, 75, 4):
    front.box(x, 46, 1, 18, "P")
for x in (14, 34, 54):
    front.box(x, 52, 11, 3, "s"); front.box(x + 2, 55, 2, 11, "S"); front.box(x + 7, 55, 2, 11, "S")
for x in (17, 58):
    front.box(x, 38, 8, 1, "w"); front.box(x + 1, 39, 6, 2, "B"); front.box(x + 2, 41, 4, 1, "B")
COL = {"i": "#F2A65A", "j": "#D9823F", "k": "#8A4A30", "r": "#C8473A", "g": "#5E8F5A", "y": "#F7D26B", "w": "#FFF1DC", "R": "#B8352F", "D": "#4A2430", "O": "#E8604A", "n": "#C8403A", "N": "#8E2A30", "T": "#D99A5E", "p": "#7A3E34", "P": "#5E2C2E", "s": "#D9654A", "S": "#3A1E2C", "B": "#3F6F8F", "a": "#FFE3C4", "h": "#FFFFFF", "e": "#3A1E2C", "c": "#E9EEF4"}
chef = Grid(20, 26)
chef.box(5, 0, 10, 5, "h"); chef.box(4, 1, 12, 3, "h"); chef.box(5, 5, 10, 1, "r"); chef.box(5, 6, 10, 8, "a"); chef.box(7, 9, 1, 2, "e"); chef.box(12, 9, 1, 2, "e"); chef.box(8, 12, 4, 1, "e"); chef.box(2, 14, 16, 12, "c"); chef.box(9, 14, 2, 12, "h")
lamp = Grid(14, 20)
lamp.box(6, 0, 2, 3, "D"); lamp.disc(6.5, 10, 6, 6, "r"); lamp.box(4, 3, 6, 1, "D"); lamp.box(4, 17, 6, 1, "D"); lamp.box(2, 8, 10, 1, "O"); lamp.box(2, 12, 10, 1, "O"); lamp.disc(6.5, 10, 2, 3, "y")
def steam(x, k):
    p = k / 4
    return pixels([".xxx..", "xxxxx.", "xxxxxx", ".xxxx."], {"x": "#FFF6E6"}, 3.4, 0.6, A, (x, -112), moves=[move("y", 4, 0, -96, phase=p, ease="line"), move("x", 4, 0, 9, -5, 8, phase=p), move("scale", 4, 0.5, 1.5, phase=p, ease="line"), move("alpha", 4, (0, 0), (0.2, 0.55), (1, 0), phase=p)])
swing = lambda p: [move("turn", 4, -5, 5, -5, phase=p)]
drop = [[(rect(-0.6, -9, 1.2, 18), "#8FA0D8")]]
layers = [
    pixels(pines(10, 4, 1, 2, (3, 5), 1), {}, 3) if False else path("".join(rect(x, -h, w, h) for x, w, h in ((0, 70, 330), (74, 54, 250), (132, 80, 390), (216, 60, 290), (280, 96, 350), (380, 60, 270))), "#1A1E44", 0.08, (0.1, 0.86), tile=440),
    path("".join(rect(x + 8 + 14 * i, -h + 14 + 20 * j, 6, 8) for x, w, h in ((0, 70, 330), (132, 80, 390), (280, 96, 350)) for i in range(int(w // 14) - 1) for j in range(h // 20 - 2) if (i * 5 + j * 3 + x) % 7 < 2), "#7C6BA8", 0.08, (0.1, 0.86), tile=440, moves=[move("alpha", 8, 0.7, 1, 0.7)]),
    *falling(60, (430, 520), drop, L, 5, -40, depth=0.2, alpha=0.6),
    path(ALL(), "#171430", 0.3, A), *glow("#FF9A4B", 250, 0.05, 6, 0.32, A, (0, -110), [move("alpha", 4, 0.85, 1, 0.85)], near=0.3),
    pixels(back.rows, COL, C, 0.4, A, hold=(0.5, 1)), pixels(chef.rows, COL, C, 0.45, A, (4, -88), (0.5, 1), moves=[move("y", 2, 0, -5, 0), move("x", 8, -34, 30, -34)]),
    *[steam(x, k) for x in (-76, 88) for k in range(4)], pixels(front.rows, COL, C, 0.55, A, hold=(0.5, 1)),
    *[l for x, p in ((-150, 0), (150, 0.4)) for l in glow("#FF6A4B", 58, 0.09, 4, 0.6, A, (x, -196)) + [pixels(lamp.rows, COL, 3.6, 0.62, A, (x, -196), moves=swing(p))]],
    path("".join(rect(x, y, w, 4) for x, y, w in ((-140, 10, 120), (-100, 22, 90), (-60, 34, 60), (30, 12, 100), (60, 26, 70), (-20, 46, 50))), "#FF9A4B", 0.64, A, alpha=0.45, moves=[move("x", 4, -4, 4, -4), move("alpha", 2, 0.7, 1, 0.7)]),
    *[path(oval(0, 0, 16, 4), None, 0.66, (x, y), stroke="#A8B4F0", width=1.2, moves=[move("scale", 2, 0.05, 1, phase=p, ease="line"), move("alpha", 2, (0, 0), (0.05, 0.8), (1, 0), phase=p)]) for x, y, p in ((0.1, 0.87, 0.1), (0.3, 0.92, 0.5), (0.55, 0.89, 0.8), (0.75, 0.94, 0.3), (0.9, 0.86, 0.65), (0.45, 0.97, 0.0))],
    *falling(40, (560, 680), [[(rect(-0.9, -13, 1.8, 26), "#C9D2FF")]], L, 9, -60, depth=0.9, alpha=0.5)]
write(__file__, layers, ["#0D1030", "#20204E", "#4A2F5E"], [0, 0.4, 0.8], L, fps=24, still=3, calm=("#111436", 0.27, 0.11, 0.75))
