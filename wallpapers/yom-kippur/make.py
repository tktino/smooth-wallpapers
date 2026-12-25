"""Writes live.json: Yom Kippur: the gates of heaven, still open at the last light. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.60)
arch = lambda w, h: curve([(-w, 0), (-w, -h + w), (-w * 0.7, -h + w * 0.29), (0, -h), (w * 0.7, -h + w * 0.29), (w, -h + w), (w, 0)]) + "Z"
door = lambda s: poly([(s * 84, 0), (s * 84, -250), (s * 128, -290), (s * 128, 34)])
pan = lambda s: "".join(poly([(s * 90, y), (s * 90, y - 56), (s * 122, y - 62 - (250 - abs(y)) * 0.0), (s * 122, y + 6)]) for y in (-176, -102, -28))
layers = [*clouds([(0.10, 460, 1), (0.22, 540, -1), (0.34, 500, 1)], "#FFFFFF", L, 0.55, 0.05, 1.6), *glow("#FFF6E0", 320, 0.12, 7, 0.06, (0.5, 0.44), moves=[move("alpha", 12, 0.8, 1, 0.8)], near=0.3),
          *art(A, (0, 0), 0.2, [(rect(-150, -330, 34, 340) + rect(116, -330, 34, 340), "#F4EEE4"), (rect(-146, -330, 6, 340) + rect(-132, -330, 4, 340) + rect(120, -330, 6, 340) + rect(134, -330, 4, 340), "#DCD0C4"), (rect(-158, -342, 50, 14) + rect(108, -342, 50, 14) + rect(-156, 0, 46, 14) + rect(110, 0, 46, 14), "#E8DCC8"), (arch(116, 350), "#E8DCC8"), (arch(104, 338), "#FFF9EA")]), path(arch(84, 300), "#FFFFFF", 0.21, A, moves=[move("alpha", 12, 0.6, 1, 0.6)]),
          *[path(poly([(-16 + 20 * i, -300), (-4 + 20 * i, -300), (90 * i + 40, 260), (90 * i - 40, 260)]), "#FFFFFF", 0.22, A, alpha=0.16, moves=[move("alpha", 12, 0.4, 1, 0.4, phase=0.3 * i + 0.3)]) for i in (-1, 0, 1)], path(door(-1) + door(1), "#D9B87F", 0.3, A), path(pan(-1) + pan(1), "#C49F63", 0.31, A), path(oval(-92, -120, 4) + oval(92, -120, 4), "#8A6A3A", 0.32, A),
          *[path("".join(rect(-120 - 26 * k, 14 + 18 * k, 240 + 52 * k, 18) for k in range(5) if k % 2 == j), c, 0.35, A) for j, c in enumerate(("#F2EAE0", "#E3D8CC"))], *clouds([(0.78, 420, -1), (0.86, 480, 1), (0.95, 440, -1)], "#FFFFFF", L, 0.92, 0.7, 2.2), path(ALL(0), "#FFFFFF", 0.7, (0.5, 0.97)),
          path("".join(rect(x - 6, -h, 12, h) for x, h in ((-104, 50), (104, 50))), "#FFFDF6", 0.75, (0.5, 0.74)), *flame((0.5, 0.74), -104, -54, 1.1, 0, 0.76, 50), *flame((0.5, 0.74), 104, -54, 1.1, 0.4, 0.76, 50), *[path(d, "#FFFFFF", 0.5, (0.5, 0.36), moves=[*along(24, lambda t: (130 * math.sin(6.28319 * t), 40 * math.sin(12.5664 * t)), 48, turn=False), f]) for d, f in zip(BIRD, flick(2, 0.5))]]
write(__file__, layers, ["#A8B8DC", "#D9C8DC", "#F7D9C0"], [0, 0.4, 0.75], L, still=1)
