"""Writes live.json: Motor racing: little cars around a winding circuit. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.5)
q = random.Random(9)
KNOTS = [(-20, 300), (-110, 290), (-128, 210), (-70, 150), (-96, 70), (-134, -10), (-118, -120), (-60, -150), (-20, -80), (20, -30), (62, -70), (40, -160), (-30, -230), (-10, -300), (90, -300), (130, -220), (118, -110), (128, 10), (70, 70), (40, 130), (112, 190), (110, 285)]
def spline(t):
    m = len(KNOTS)
    i, f = int(t * m) % m, t * m % 1
    a, b, c, d = (KNOTS[(i + k) % m] for k in (-1, 0, 1, 2))
    return tuple(0.5 * (2 * b[j] + (c[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * f * f + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * f ** 3) for j in (0, 1))
pts = [spline(i / 1200) for i in range(1201)]
far = [0]
for a, b in zip(pts, pts[1:]):
    far.append(far[-1] + math.dist(a, b))
def spot(t, side=0.0):
    """Even speed around the lap, `side` units off the middle."""
    d = t % 1 * far[-1]
    i = next(k for k, v in enumerate(far) if v >= d)
    a, b = pts[max(0, i - 1)], pts[min(1200, i + 1)]
    h = math.dist(a, b)
    return pts[i][0] - (b[1] - a[1]) / h * side, pts[i][1] + (b[0] - a[0]) / h * side
road = curve([spot(i / 90) for i in range(90)], True)
kerb = lambda s, odd: "".join(poly([spot(i / 220, s - 2.6), spot((i + 1) / 220, s - 2.6), spot((i + 1) / 220, s + 2.6), spot(i / 220, s + 2.6)]) for i in range(220) if i % 2 == odd)
def car(p, side, c, dark):
    m = along(24, lambda t: spot(t, side + 3 * math.sin(6.28319 * 3 * t + p * 9)), 120, p)
    return art(A, (0, 0), 0.5, [(rect(-12, -9, 7, 4.6) + rect(-12, 4.4, 7, 4.6) + rect(5, -8.4, 6, 4) + rect(5, 4.4, 6, 4), "#16161E"), (poly([(-13, -4), (2, -4.6), (17, -1.6), (17, 1.6), (2, 4.6), (-13, 4)]) + rect(13, -7.6, 3.4, 15.2) + rect(-16, -7, 4, 14), c), (oval(-1, 0, 3.6, 2.6), dark)], m)
trees = [(x, y, r) for x, y, r in ((q.uniform(-200, 200), q.uniform(-430, 430), q.uniform(9, 17)) for _ in range(420)) if min(math.dist((x, y), p) for p in pts[::12]) > 44 + r and not (-120 < x < 80 and y > 320)][:64]
gate = spot(0.02)
layers = [path("".join(rect(-2000, y, 4000, 40) for y in range(-480, 480, 80)), "#6FB85F", 0.02, A), path(oval(0, 218, 46, 34) + oval(30, 236, 34, 24), "#5FB4D9", 0.03, A), path(oval(-8, 212, 26, 14), "#8FD0EA", 0.03, A), path(road, None, 0.05, A, stroke="#E8D6A8", width=58), path(road, None, 0.06, A, stroke="#4A4E5C", width=40), path(kerb(20, 0) + kerb(-20, 0), "#E8404A", 0.07, A), path(kerb(20, 1) + kerb(-20, 1), "#FFFFFF", 0.07, A), path("".join(poly([spot(i / 80, -0.8), spot((i + 0.45) / 80, -0.8), spot((i + 0.45) / 80, 0.8), spot(i / 80, 0.8)]) for i in range(80)), "#8A8F9E", 0.08, A),
          path("".join(rect(gate[0] - 6 + 4 * i, gate[1] - 17 + 4 * j, 4, 4) for i in range(3) for j in range(9) if (i + j) % 2 == 0), "#FFFFFF", 0.08, A), *art(A, (-20, 356), 0.2, [(rect(-74, -14, 148, 40), "#C4CCDA"), ("".join(rect(-74, -14 + 10 * i, 148, 3) for i in range(4)), "#97A2B8")]), *[path("".join(oval(q.uniform(-90, 50), 346 + 10 * r, 2.6) for r in range(4) for _ in range(9)), c, 0.21, A, moves=[move("y", 1.5, 0, -1.5, 0, phase=k / 3)]) for k, c in enumerate(("#E8404A", "#F2C04B", "#3F6FC8"))],
          path("".join(oval(x + 4, y + 6, r) for x, y, r in trees), "#4F8A48", 0.3, A), path("".join(oval(x, y, r) for x, y, r in trees), "#3F8A4F", 0.6, A), path("".join(oval(x - r * 0.25, y - r * 0.3, r * 0.55) for x, y, r in trees), "#5FA85F", 0.61, A), *car(0.02, 5, "#E8404A", "#5A1420"), *car(0.055, -5, "#3F8FE8", "#14305A"), *car(0.13, 3, "#F2C93F", "#5A4410"), *car(0.42, -4, "#FFFFFF", "#3A3F50"), *car(0.47, 5, "#2FB88A", "#0F4A36"), *car(0.72, 0, "#A05FE0", "#3A1A5A")]
write(__file__, layers, ["#63AC55", "#63AC55"], [0, 1], L, still=1.4, calm=("#4F9A48", 0.30, 0.10, 0.94))
