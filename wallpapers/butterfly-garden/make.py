"""Writes live.json: Butterflies visit a garden in full bloom. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.5)
q = random.Random(18)
def wing(s, k):
    up = curve([(0, -2), (s * 10, -22), (s * 30, -34), (s * 40, -24), (s * 34, -6), (s * 14, 2)], True)
    low = curve([(0, 0), (s * 18, 3), (s * 30, 12), (s * 26, 28), (s * 14, 32), (s * 4, 16)], True)
    return up + low
import re
def squeeze(d, kx, s):
    """Makes a drawing narrower: that is how a butterfly folds its wings."""
    return re.sub(r"(-?\d+\.?\d*) (-?\d+\.?\d*)", lambda m: f"{n(float(m[1]) * kx * s)} {n(float(m[2]) * s)}", d)
dots = "".join(oval(s * x, y, r) for s in (-1, 1) for x, y, r in ((30, -24, 3.4), (25, -14, 2.4), (20, 22, 3)))
patch = "".join(curve([(s * 5, -6), (s * 14, -20), (s * 26, -25), (s * 26, -10), (s * 13, -3)], True) + curve([(s * 5, 4), (s * 16, 7), (s * 22, 14), (s * 15, 22), (s * 7, 14)], True) for s in (-1, 1))
def fly(c, light, dark, s, spot, p, every, d, beat):
    way = along(every, spot, 48, p, turn=False)
    tilt = move("turn", every, -14, 16, -10, 18, -14, phase=p)
    o = []
    for i, k in enumerate((1.0, 0.72, 0.36, 0.72)):
        show = move("alpha", beat, *([(0, 1), (0.25, 0), (1, 0)] if i == 0 else [(0, 0), (i / 4, 1), ((i + 1) / 4, 0), (1, 0)] if i < 3 else [(0, 0), (0.75, 1), (1, 1)]), phase=p, ease="step")
        for v, ink in ((wing(1, 1) + wing(-1, 1), dark), (patch, c), (dots, light)):
            o.append(path(squeeze(v, k, s), ink, d, A, moves=[*way, tilt, show]))
    return o + [path(oval(0, 0, 2.6 * s, 13 * s) + oval(0, -14 * s, 3.2 * s) + ribbon([(0, -15 * s, 0.5 * s), (-5 * s, -26 * s, 0.7 * s), (-10 * s, -29 * s, 1 * s)]) + ribbon([(0, -15 * s, 0.5 * s), (5 * s, -26 * s, 0.7 * s), (10 * s, -29 * s, 1 * s)]), "#3A2A3F", d, A, moves=[*way, tilt])]
def daisy(l, c, mid, d, p):
    f = {"stem": "", "leaf": "", "far": "", "mid": ""}
    for x, y, r in l:
        f["stem"] += ribbon([(x + 6, 330, 2.4), (x - 3, (y + 330) / 2, 2), (x, y, 1.6)])
        f["leaf"] += leaf(x - 1, y + 60, r * 1.7, r * 0.34, -0.5) + leaf(x - 1, y + 84, r * 1.7, r * 0.34, math.pi + 0.5)
        f["far"] += "".join(leaf(x + r * 0.2 * math.cos(a), y + r * 0.2 * math.sin(a), r * 0.95, r * 0.24, a) for a in [i * math.pi / 6 for i in range(12)])
        f["mid"] += oval(x, y, r * 0.34)
    m = [move("turn", 6, -1.2, 1.2, -1.2, phase=p)]
    return [path(f["stem"], "#4F8A4A", round(d - 0.01, 3), A, moves=m), path(f["leaf"], "#62A358", round(d - 0.01, 3), A, moves=m), path(f["far"], c, d, A, moves=m), path(f["mid"], mid, round(d + 0.01, 3), A, moves=m)]
def tulip(l, c, dark, d, p):
    m = [move("turn", 6, -1.5, 1.5, -1.5, phase=p)]
    return [path("".join(ribbon([(x + 3, 330, 2.6), (x, y, 2.2)]) + leaf(x + 2, y + 104, 74, 8, -1.25) + leaf(x + 2, y + 116, 66, 8, -1.95) for x, y, s in l), "#4F9A5A", round(d - 0.01, 3), A, moves=m), path("".join(curve([(x, y + 4 * s), (x - 17 * s, y - 6 * s), (x - 17 * s, y - 34 * s), (x - 8 * s, y - 24 * s), (x, y - 38 * s), (x + 8 * s, y - 24 * s), (x + 17 * s, y - 34 * s), (x + 17 * s, y - 6 * s)], True) for x, y, s in l), c, d, A, moves=m), path("".join(curve([(x, y + 4 * s), (x - 7 * s, y - 10 * s), (x, y - 36 * s), (x + 7 * s, y - 10 * s)], True) for x, y, s in l), dark, round(d + 0.01, 3), A, moves=m)]
tau = 2 * math.pi
layers = [*sun((0.5, 0.44), 44, "#FFF6CC", "#FFF0B0", 4), *clouds([(0.30, 480, 1), (0.40, 560, 1)], "#FFFFFF", L, 0.8, 0.05, 1.1), path(hills(560, [40, 76, 44, 88]), "#A8D8B0", 0.08, (0.1, 0.66), tile=560), path(hills(480, [30, 54, 26, 60]), "#7FC08A", 0.1, (0.6, 0.76), tile=480),
          *tulip([(-150, 122, 0.9), (-60, 108, 0.95), (38, 126, 0.9), (128, 104, 1)], "#F28AB0", "#F7AAC6", 0.3, 0.2), *daisy([(-108, 150, 27), (84, 150, 30), (0, 168, 25), (168, 164, 24)], "#FFFFFF", "#FFC43F", 0.4, 0), *tulip([(-146, 210, 1.2), (44, 212, 1.25), (134, 226, 1.2)], "#E8504F", "#FF7F6F", 0.5, 0.5), *daisy([(-70, 236, 36), (96, 262, 30), (-176, 276, 30), (0, 280, 30)], "#C9A0F0", "#FFE07A", 0.6, 0.6), path("".join(poly([(x, 330), (x + 5 + (x % 7) - 3, 330 - 46 - (x * 7 % 23)), (x + 11, 330)]) for x in range(-440, 440, 8)) + rect(-2000, 320, 4000, 400), "#3F8A4F", 0.7, A),
          *fly("#FF9A3F", "#FFF3D6", "#3A2A3F", 1.15, lambda t: (90 * math.sin(tau * t), -20 + 34 * math.sin(2 * tau * t)), 0, 24, 0.8, 0.5), *fly("#5FA8F0", "#E3F2FF", "#2A3A78", 0.85, lambda t: (-70 + 60 * math.cos(tau * t), 52 + 30 * math.sin(2 * tau * t)), 0.4, 24, 0.75, 0.5)]
write(__file__, layers, ["#8FD0F0", "#CBEBF0", "#FFF6D0"], [0, 0.36, 0.6], L, still=5)
