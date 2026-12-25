"""Writes live.json: sixteen pendulums that fall out of step and meet again. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.22)
N = 16
layers = [path(rect(-150, -5, 300, 5), "#3A3F58", 0.2, A), path(rect(-150, 0, 300, 2), "#23273C", 0.2, A)]
hue = lambda t: "#%02X%02X%02X" % tuple(round(a + (b - a) * (t * 3 % 1)) for a, b in zip(*[((0xF2, 0x5C, 0x54), (0xF7, 0xB2, 0x67), (0x4F, 0xB3, 0xA8), (0x5C, 0x6F, 0xC9))[min(3, int(t * 3) + k)] for k in (0, 1)]))
for i in range(N):
    swings = 12 + i                                                # whole swings in one loop: that brings them together again
    long = 270 * (12 / swings) ** 1.15
    t = i / (N - 1)
    x = -138 + 276 * t
    m = [move("turn", L / swings, 17, -17, 17)]
    layers += [path(rect(-0.6, 0, 1.2, long), "#8A8FA8", 0.3, A, (x, 0), moves=m), path(oval(0, long, 10.5), hue(t), 0.4, A, (x, 0), moves=m), path(oval(-3, long - 3.6, 3.2), "#FFFFFF", 0.41, A, (x, 0), alpha=0.7, moves=m)]
write(__file__, layers, ["#F6F1E7", "#EDE4D3"], [0, 1], L, fps=40, still=1.1)
