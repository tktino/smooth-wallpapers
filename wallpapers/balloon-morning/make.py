"""Writes live.json: Hot-air balloons rise over a misty valley. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 48, (0.5, 0.5)
top = [(math.sin(a) * 60 * (1 if a < math.pi / 2 else 1), -math.cos(a) * 62) for a in [i * math.pi / 14 for i in range(8)]]
half = top + [(57, 16), (48, 34), (35, 52), (22, 68), (14, 78)]
def gore(a, b):
    """A strip of the balloon from share a to share b of its half width (-1 to 1)."""
    return poly([(x * b, y) for x, y in half] + [(x * a, y) for x, y in half[::-1]])
def balloon(x, y, s, cs, p, d, t=12):
    z = lambda v: re.sub(r"-?\d+\.?\d*", lambda m: n(float(m[0]) * s), v)
    c1, c2, c3 = cs
    e = [math.sin(v * math.pi / 14) for v in range(-7, 8)]
    parts = [(gore(-1, 1), c1), ("".join(gore(a, b) for a, b in zip(e[1::2], e[2::2])), c2), (poly([(x * k, y) for k in (1,) for x, y in ((-60, -7), (60, -7), (60, 7), (-60, 7))]), c3), (gore(0.62, 1), "#2A1F4A")]
    m = [move("y", t, 7 * s, -7 * s, 7 * s, phase=p), move("x", 24, -6 * s, 6 * s, -6 * s, phase=p), move("turn", t, -1.6, 1.6, -1.6, phase=p + 0.2)]
    o = [path(z(v), c, d, A, (x, y), moves=m, **({"alpha": 0.14} if k == 3 else {})) for k, (v, c) in enumerate(parts)]
    return o + [path(z("".join(poly([(a, 78), (b, 100)], False) for a, b in ((-13, -9), (-4, -3), (4, 3), (13, 9)))), None, d, A, (x, y), stroke="#5A3F4A", width=round(1.2 * s, 2), moves=m), path(z(poly([(-14, 76), (14, 76), (12, 82), (-12, 82)])), c3, d, A, (x, y), moves=m), path(z(poly(rounded(-11, 99, 22, 18, 4))), "#A8683F", d, A, (x, y), moves=m), path(z(rect(-12, 98, 24, 4)), "#7A452A", d, A, (x, y), moves=m), path(z(curve([(0, 74), (4, 84), (0, 90), (-4, 84)], True)), "#FFC04F", round(d + 0.001, 4), A, (x, y), moves=m + [move("alpha", 6, (0, 0), (0.05, 1), (0.25, 1), (0.3, 0), (1, 0), phase=p)])]
import re
mist = lambda y, c, d, w, a: path("".join(oval(x, 0, 92, 13) for x in range(100, 520, 100)), c, d, (0, y), tile=600, alpha=a, moves=[move("x", 48, 0, w * 600, ease="line")])
layers = [*sun((0.5, 0.62), 46, "#FFF3C4", "#FFE0A0", 4.2), *clouds([(0.30, 520, 1), (0.40, 600, -1)], "#FFFFFF", L, 0.55, 0.05, 1.2), path(hills(620, [60, 110, 70, 130, 80]), "#C9A0C8", 0.08, (0.2, 0.72), tile=620), mist(0.71, "#FFEFE3", 0.09, 1, 0.45), *balloon(118, -46, 0.52, ("#7FB8E8", "#FFFFFF", "#F2B13F"), 0.6, 0.12, 16), *balloon(-138, 42, 0.42, ("#F2869A", "#FFE3B0", "#8F5FB0"), 0.2, 0.12, 16),
          path(hills(560, [40, 84, 50, 96]), "#9A7FBF", 0.15, (0.5, 0.79), tile=560), mist(0.79, "#FFE9DC", 0.16, -1, 0.4), path(hills(520, [30, 66, 42, 78, 36]), "#6F64A8", 0.2, (0.1, 0.86), tile=520), mist(0.87, "#F7DCE0", 0.21, 1, 0.35), *balloon(82, 110, 0.9, ("#3FA89A", "#FFE9B8", "#E8584F"), 0.35, 0.3), *balloon(-56, -26, 1.28, ("#E8504F", "#FFC04F", "#FFF3DC"), 0, 0.4),
          path("".join(poly([(x - 9 * s, 6), (x, -34 * s), (x + 9 * s, 6)]) + poly([(x - 7 * s, -14 * s), (x, -48 * s), (x + 7 * s, -14 * s)]) for x, s in ((14, 1), (36, 1.3), (62, 0.9), (120, 1.1), (142, 0.8), (210, 1.4), (236, 1), (262, 1.2), (330, 0.9), (350, 1.2))), "#3F3F78", 0.5, (0, 0.93), tile=360), path(ALL(0), "#3F3F78", 0.5, (0, 0.93))]
write(__file__, layers, ["#8FA8E0", "#D9B8DC", "#FFD9B8"], [0, 0.38, 0.62], L, still=1)
