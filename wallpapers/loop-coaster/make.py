"""Writes live.json: A roller coaster runs through its loop above a fairground. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.60)
R, H, P_ = 74, 78, 200
raw = [(x, -H * (1 - math.cos(2 * math.pi * x / P_)) / 2) for x in range(-800, 1, 5)] + [(R * math.sin(a), -R + R * math.cos(a)) for a in [i * math.pi / 40 for i in range(1, 80)]] + [(x, -H * (1 - math.cos(2 * math.pi * x / P_)) / 2) for x in range(0, 801, 5)]
far = [0]
for a, b in zip(raw, raw[1:]): far.append(far[-1] + math.dist(a, b))
def spot(t):
    s = (t % 1) * far[-1]
    i = max(0, min(len(raw) - 2, next((k for k, f in enumerate(far) if f > s), len(far) - 1) - 1))
    f = (s - far[i]) / (far[i + 1] - far[i])
    return raw[i][0] + (raw[i + 1][0] - raw[i][0]) * f, raw[i][1] + (raw[i + 1][1] - raw[i][1]) * f
def ride(p, up):
    """The way of one car: it stays `up` above the rail, on the inner side of the loop."""
    n_ = 130
    pts, turns, last = [], [], 0
    for k in range(n_ + 1):
        t = min(max(k / n_, 0.0005), 0.9995)
        (a, b), (c, d) = spot(t - 0.0004), spot(t + 0.0004)
        v = math.degrees(math.atan2(d - b, c - a))
        while v - last > 180: v -= 360
        while v - last < -180: v += 360
        last = v
        x, y = spot(t)
        turns.append(v)
        pts.append((x, y))
    return [move("x", 8, *[round(v[0], 1) for v in pts], phase=p, ease="line"), move("y", 8, *[round(v[1], 1) for v in pts], phase=p, ease="line"), move("turn", 8, *[round(v, 1) for v in turns], phase=p, ease="line")]
def car(c, dark, p, front):
    m = ride(p, 0)
    o = [(ribbon([(-9, -12, 3), (-13, -31, 1.6)]) + ribbon([(6, -12, 3), (2, -31, 1.6)]) + oval(-9, -20, 5.4) + oval(6, -20, 5.4), "#8A5440"), (poly([(-9 + 6.2 * math.cos(a), -20.5 + 6.2 * math.sin(a)) for a in [math.radians(v) for v in range(150, 331, 20)]]) + poly([(6 + 6.2 * math.cos(a), -20.5 + 6.2 * math.sin(a)) for a in [math.radians(v) for v in range(150, 331, 20)]]), "#3A2433"), (curve([(-18, -3), (-19, -15), (0, -13), (15, -16), (24 if front else 19, -8), (21 if front else 18, -3)], True), c), (rect(-17, -5, 35, 3), dark)]
    return art(A, (0, 0), 0.6, o, m)
rails = poly(raw, False)
legs = "".join(rect(x - 1.6, -H * (1 - math.cos(2 * math.pi * x / P_)) / 2, 3.2, 400) for x in range(-800, 801, 25) if abs(x) > 20)
cross = "".join(poly([(x, y), (x + 25, y + 34)], False) + poly([(x + 25, y), (x, y + 34)], False) for x in range(-800, 800, 25) for y in (10, 44, 78) if not -40 < x < 20)
wheel = [move("turn", 24, 0, 360, ease="line")]
W2 = (0.80, 0.52)
layers = [*sun((0.28, 0.44), 46, "#FFE9A0", "#FFD08A", 4), *clouds([(0.32, 460, 1), (0.42, 540, -1)], "#FFFFFF", L, 0.6, 0.05, 1.1), path(hills(520, [36, 70, 44, 84]), "#B87FC4", 0.08, (0.3, 0.60), tile=520),
          path("".join(poly([(0, 0), (60 * math.cos(a), 60 * math.sin(a))], False) for a in [i * math.pi / 6 for i in range(12)]) + poly(around(0, 0, 60, 60, 6)) + poly(around(0, 0, 50, 50, 6)), None, 0.1, W2, stroke="#8F5FB0", width=2, moves=wheel), path(poly([(0, 0), (-32, 130), (-27, 130), (0, 10), (27, 130), (32, 130)]), "#8F5FB0", 0.1, W2), *[path("".join(oval(62 * math.cos(a), 62 * math.sin(a), 6.5) for a in [i * math.pi / 6 + k for i in range(0, 12, 2)]), c, 0.11, W2, moves=wheel) for k, c in ((0, "#FFD45F"), (math.pi / 6, "#FF7F8F"))],
          path(ALL(92), "#7A4FA0", 0.15, A), path("".join(poly([(x, 96), (x + 30, 60), (x + 60, 96)]) + rect(x + 5, 96, 50, 60) for x in (0, 130, 250)), "#FF7F8F", 0.2, (0, 0.60), tile=360), path("".join(poly([(x + 12 * k + 3, 96), (x + 30, 60), (x + 12 * k + 9, 96)]) for x in (0, 130, 250) for k in range(5)), "#FFF3E0", 0.21, (0, 0.60), tile=360), path("".join(poly(rounded(x + 14, 108, 32, 48, 3)) for x in (0, 130, 250)), "#FFE3A0", 0.21, (0, 0.60), tile=360), path("".join(oval(x, y, 17, 20) for x, y in ((82, 112), (104, 118), (212, 110), (232, 120), (330, 114))), "#4F8A6F", 0.22, (0, 0.60), tile=360),
          path(legs, "#F7EFE3", 0.4, A), path(cross, None, 0.39, A, stroke="#E3D3D9", width=1.6), path(poly([(-R - 8, 200), (-R - 3, 200), (-R + 1, -R), (-R - 4, -R)]) + poly([(R + 3, 200), (R + 8, 200), (R + 4, -R), (R - 1, -R)][::1]), "#F7EFE3", 0.39, A), path(rails, None, 0.5, A, stroke="#C8304F", width=6), path(rails, None, 0.51, A, stroke="#FF6F7F", width=2.6),
          *[l for train in (0.25, 0.75) for k in range(3) for l in car(("#FFD45F", "#3FB8C0", "#FF9A4F")[k], ("#C8963A", "#23808A", "#C8662F")[k], train - k * 44 / far[-1], k == 0)],
          path(ALL(156), "#5A3A88", 0.7, A), path("".join(oval(x, 158 + (x % 7), 26, 16) for x in range(0, 360, 36)), "#5A3A88", 0.7, (0, 0.60), tile=360), path(poly([(x, 184 + 10 * math.sin(x / 360 * 2 * math.pi * 3)) for x in range(-1080, 1081, 10)], False), None, 0.71, (0, 0.60), stroke="#7F5FB0", width=2), *[path("".join(oval(x, 190 + 10 * math.sin(x / 360 * 2 * math.pi * 3), 4) for x in range(k, 360, 48)), c, 0.72, (0, 0.60), tile=360, moves=[move("alpha", 3, 0.4, 1, 0.4, phase=k / 48)]) for k, c in ((12, "#FFE08A"), (36, "#FF9AB0"))]]
write(__file__, layers, ["#5F6FC8", "#C88FC8", "#FFC4A0"], [0, 0.32, 0.6], L, still=1.6)
