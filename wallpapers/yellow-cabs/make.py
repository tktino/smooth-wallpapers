"""Writes live.json: an avenue at dusk, with cabs that never stop. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, V, q = 16, (0.5, 0.60), random.Random(12)
def cab(s, back):
    z = lambda l: poly([(a * s, b * s) for a, b in l])
    body = z([(-20, 0), (-20, -14), (-15, -16), (-11, -28), (11, -28), (15, -16), (20, -14), (20, 0)])
    return [(oval(0, 1 * s, 24 * s, 4 * s), "#1A1433"), (body, "#F7C02F"), (z([(-12, -16), (-9, -26), (9, -26), (12, -16)]), "#2A3458"), (z([(-6, -28), (-6, -33), (6, -33), (6, -28)]), "#FFF6C8"), (z([(-20, -7), (20, -7), (20, -5), (-20, -5)]), "#2A2438"), (oval(-14 * s, -10 * s, 3 * s, 2.4 * s) + oval(14 * s, -10 * s, 3 * s, 2.4 * s), "#FF4F4F" if back else "#FFFBE0")]
near = lambda p: 0.06 + 2.2 * p ** 2.4
def drive(way, lane, p, every=8):
    k = [i / 24 for i in range(25)]
    f = (lambda t: t) if way > 0 else (lambda t: 1 - t)
    fade = (0, 0), (0.12, 1), (0.9, 1), (1, 1)
    return [move("scale", every, *[(t, near(f(t))) for t in k], phase=p, ease="line"), move("x", every, *[(t, lane * near(f(t))) for t in k], phase=p, ease="line"), move("y", every, *[(t, 250 * near(f(t)) - 10) for t in k], phase=p, ease="line"), move("alpha", every, *([(0, 0), (0.12, 1), (1, 1)] if way > 0 else [(0, 1), (0.88, 1), (1, 0)]), phase=p)]
cars = sorted([(1, -62, 0.0), (1, -62, 0.5), (1, -24, 0.27), (-1, 62, 0.2), (-1, 62, 0.7)], key=lambda c: c[2])
layers = [
    path(oval(0, 0, 50), "#FFE9A8", 0.02, V, (0, -46)), *glow("#FFD98A", 190, 0.16, 3, 0.02, V, (0, -46), near=0.35),
    path(ALL(), "#2A2048", 0.2, V),
    *[path(poly([(s * 26, 6), (s * 26, -330 - 60 * (s > 0)), (s * 62, -430), (s * 62, -430), (s * 420, -1500), (s * 1400, -1500), (s * 1400, 700), (s * 420, 380)]), "#33224F", 0.25, V) for s in (-1, 1)],
    *[path("".join(poly([(s * a, -y * a / 60 - 4), (s * (a + a * 0.13), -y * (a * 1.13) / 60 - 4), (s * (a + a * 0.13), -(y - 13) * (a * 1.13) / 60 - 4), (s * a, -(y - 13) * a / 60 - 4)]) for a in (34, 44, 57, 74, 96, 125, 162, 210, 274, 356) for y in range(26, 360, 26) if random.Random(int(a * y + s + k)).random() < 0.3), c, 0.26, V, moves=[move("alpha", 16, *v)]) for k, (c, v) in enumerate((("#FFC46B", (1, 0.7, 1)), ("#FF9A6B", (0.4, 1, 0.4)))) for s in (-1, 1)],
    path(poly([(-10, 0), (10, 0), (420, 900), (-420, 900)]), "#3F3566", 0.3, V), path(poly([(-12, 0), (-10, 0), (-420, 900), (-500, 900)]) + poly([(12, 0), (10, 0), (420, 900), (500, 900)]), "#6B5A8A", 0.3, V),
    *[path(poly([(-1, 100), (1, 100), (1.4, 124), (-1.4, 124)]), "#FFE3A0", 0.31, V, moves=[move("scale", 4, *[0.1 + 8 * (i / 24) ** 2.4 for i in range(25)], phase=k / 6, ease="line"), move("alpha", 4, (0, 0), (0.15, 0.9), (1, 0.9), phase=k / 6)]) for k in range(6)],
    *[path(d, c, 0.6, V, moves=drive(way, lane, p)) for way, lane, p in cars for d, c in cab(1.5, way < 0)],
    *[path(oval(0, 0, 14, 10) + oval(12, -6, 11), "#E8D6F0", 0.7, V, (128, 180), moves=[move("y", 4, 10, -120, phase=i / 5, ease="line"), move("x", 4, 0, -26, phase=i / 5), move("scale", 4, 0.4, 2.2, phase=i / 5), move("alpha", 4, (0, 0), (0.15, 0.4), (1, 0), phase=i / 5)]) for i in range(5)],
    path(rect(-3, -230, 6, 1000) + rect(-3, -230, 60, 5), "#1A1433", 0.8, (0, 0.80), (22, 0)), path(rect(44, -232, 20, 52), "#F2B12F", 0.8, (0, 0.80), (22, 0)), *[path(oval(54, y, 6), c, 0.81, (0, 0.80), (22, 0), moves=[move("alpha", 16, *k, ease="step")]) for y, c, k in ((-222, "#FF4F4F", [(0, 0.15), (0.6, 1), (1, 1)]), (-206, "#FFD24B", [(0, 0.15), (0.5, 1), (0.6, 0.15), (1, 0.15)]), (-190, "#5FE08A", [(0, 1), (0.5, 0.15), (1, 0.15)]))]]
write(__file__, layers, ["#4A3A8A", "#B85A8A", "#F28A6B", "#FFC98A"], [0, 0.28, 0.46, 0.6], L, still=5, calm=("#4F3C8A", 0.27, 0.11, 0.75))
