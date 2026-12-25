"""Writes live.json: Paryushan and Mahavir Jayanti: a white temple, a lotus and harm to no one. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.60)
tower = lambda x, y, w, h: curve([(x - w, y), (x - w * 0.92, y - h * 0.4), (x - w * 0.5, y - h * 0.82), (x - w * 0.16, y - h), (x + w * 0.16, y - h), (x + w * 0.5, y - h * 0.82), (x + w * 0.92, y - h * 0.4), (x + w, y)]) + "Z"
bands = lambda x, y, w, h: "".join(rect(x - w * f, y - h * t, 2 * w * f, 2.4) for t, f in ((0.12, 0.98), (0.26, 0.95), (0.4, 0.9), (0.54, 0.8), (0.68, 0.66), (0.82, 0.48)))
T_ = [(0, -84, 46, 176), (-66, -64, 30, 112), (66, -64, 30, 112), (-112, -50, 20, 70), (112, -50, 20, 70)]
arch = lambda x, y, w, h: curve([(x - w, y), (x - w, y - h * 0.6), (x, y - h), (x + w, y - h * 0.6), (x + w, y)]) + "Z"
def lotus(x, y, s, p, d):
    m = [move("y", 6, 0, -3, 0, phase=p)]
    return art(A, (x, y), d, [(oval(0, 12 * s, 58 * s, 12 * s), "#5FA88A"), ("".join(leaf(0, 14 * s, 54 * s, 11 * s, a) for a in (-1.35, -0.9, 0.9, 1.35)), "#F2A0BC"), ("".join(leaf(0, 14 * s, 58 * s, 12 * s, a) for a in (-0.6, 0.6, -0.2, 0.2)), "#F7BFD0"), ("".join(leaf(0, 14 * s, 44 * s, 11 * s, a) for a in (-0.95, 0.95, -0.42, 0.42, 0)), "#FFE3EA")], m)
layers = [*sun((0.5, 0.26), 46, "#FFFFFF", "#FFF6D8", 4.4), *clouds([(0.10, 440, 1), (0.20, 520, -1), (0.38, 480, 1)], "#FFFFFF", L, 0.75), path(hills(520, [40, 80, 54, 92]), "#B8C8D9", 0.06, (0.2, 0.585), tile=520), *art(A, (0, 0), 0.2, [("".join(tower(*v) for v in T_), "#FFFDF8"), ("".join(bands(*v) for v in T_), "#DCD0D9"), (rect(-138, -52, 276, 52) + rect(-60, -86, 120, 40), "#FBF4F2"), (rect(-144, -56, 288, 6) + rect(-64, -90, 128, 5) + rect(-150, -6, 300, 10) + rect(-162, 4, 324, 10), "#E3D6DC"), ("".join(arch(x, -6, 11, 40) for x in (-116, -84, 84, 116)) + arch(0, -6, 24, 70) + arch(-44, -6, 11, 44) + arch(44, -6, 11, 44), "#C9B0C4"), (arch(0, -6, 17, 58), "#FFE9B0"), ("".join(oval(x, y - h - 4, 4) + rect(x - 0.8, y - h - 18, 1.6, 16) for x, y, w, h in T_), "#E8B84B")]), *[path(curve([(0, 0), (22, -4), (20, 6), (24, 14), (0, 10)], True), c, 0.21, A, (x, y - h - 18), moves=[move("turn", 3, -7, 7, -7, phase=x / 200 + 0.5)]) for (x, y, w, h), c in zip(T_, ("#D9405F",) * 5)],
          path(ALL(14), "#8FC4CC", 0.3, A), *[path("".join(rect(x, y, w, 2.4) for x, y, w in ((14, 34 + 9 * k, 60), (130, 60 + 9 * k, 70), (270, 40 + 9 * k, 50), (60, 110 + 9 * k, 80), (220, 140 + 9 * k, 70), (330, 180, 40))), "#FFFFFF", 0.32, A, tile=400, alpha=0.7, moves=[move("x", 24, 0, s * 400, ease="line")]) for k, s in ((0, 1), (1, -1))], *lotus(-106, 96, 0.8, 0, 0.4), *lotus(108, 110, 0.9, 0.4, 0.4), *lotus(0, 176, 1.5, 0.2, 0.5), 
          *[path(d, "#FFFFFF", 0.7, (0.5, 0.34), off, moves=[*along(24, lambda t: (230 * math.sin(6.28319 * t), 60 * math.sin(12.5664 * t)), 48, p), f]) for off, p in (((0, 0), 0), ((0, 30), 0.04)) for d, f in zip(BIRD, flick(2, 0.5, p))], *falling(16, (16, 26), [[(oval(0, 0, 4, 2.6), "#F7BFD0")]], L, 4, 0, (8, 16), (4, 6), 0.9)]
write(__file__, layers, ["#A8CCE8", "#E3DCEC", "#FFEFD9"], [0, 0.36, 0.6], L, still=7)
