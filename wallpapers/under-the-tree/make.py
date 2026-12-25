"""Writes live.json: a fir with lights, and a toy train that goes around it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A, q = 12, (0.5, 0.76), random.Random(9)
boughs = [(-300, 44, 40), (-262, 66, 52), (-214, 88, 62), (-160, 110, 70), (-100, 130, 76)]
fir = lambda k, lift: "".join(curve([(0, y - h), (w * k * 0.4, y - h * 0.4), (w * k, y + 14), (w * k * 0.6, y + 10), (w * k * 0.3, y + 19), (0, y + 12), (-w * k * 0.3, y + 19), (-w * k * 0.6, y + 10), (-w * k, y + 14), (-w * k * 0.4, y - h * 0.4)], True) for y, w, h in [(y - lift, w, h) for y, w, h in boughs])
balls = [(q.uniform(-0.8, 0.8) * w, y + q.uniform(-14, 8)) for y, w, h in boughs for _ in range(int(w // 14))]
R = (168, 34)
def track(p, extra=()):
    k = [i / 48 for i in range(49)]
    e = lambda t: 2 * math.pi * (t + p)
    return [move("x", 12, *[R[0] * math.cos(e(t)) for t in k], ease="line"), move("y", 12, *[R[1] * math.sin(e(t)) for t in k], ease="line"), move("scale", 12, *[0.86 + 0.2 * math.sin(e(t)) for t in k], ease="line"), *extra]
def half(p, front):
    """Cars go behind the tree and before it: each is drawn twice and shows only in its half."""
    a, b = sorted(((0 - p) % 1, (0.5 - p) % 1))
    first = ((a + b) / 2 + p) % 1 < 0.5
    on = 1 if first == front else 0
    ks = [(0, 1 - on)] * (a > 0) + [(a, on), (b, 1 - on), (1, 1 - on)]
    return move("alpha", 12, *ks, ease="step")
def car(p, ink, front, engine=False):
    m = track(p, (half(p, front),))
    d = 0.62 if front else 0.3
    o = [path(rect(-15, -22, 30, 18), ink, d, A, (0, 14), moves=m), path(oval(-9, -3, 5) + oval(9, -3, 5), "#3A2A3E", d, A, (0, 14), moves=m)]
    return o + ([path(rect(-13, -40, 14, 20) + rect(5, -34, 6, 14) + oval(8, -34, 5, 3), "#2F4F7F", d, A, (0, 14), moves=m), path(rect(-10, -36, 8, 9), "#FFE9A8", d, A, (0, 14), moves=m)] if engine else [path(rect(-12, -30, 10, 9) + rect(0, -28, 11, 7), "#F7D26B", d, A, (0, 14), moves=m)])
train = lambda front: [l for i, c in ((3, "#5FA87A"), (2, "#F2A02F"), (1, "#8A6FD0")) for l in car(-0.045 * i, c, front)] + car(0, "#D93F3F", front, True)
gift = lambda x, y, w, h, c, r_: [path(rect(x, y - h, w, h), c, 0.55, A), path(rect(x + w / 2 - 3, y - h, 6, h) + rect(x, y - h * 0.62, w, 5) + oval(x + w / 2 - 8, y - h - 5, 8, 5) + oval(x + w / 2 + 8, y - h - 5, 8, 5), r_, 0.55, A)]
star5 = poly([((22 if i % 2 == 0 else 9) * math.sin(math.pi * i / 5), -(22 if i % 2 == 0 else 9) * math.cos(math.pi * i / 5)) for i in range(10)])
layers = [
    path("".join(rect(x, -1500, 30, 3000) for x in (0, 60, 120, 180, 240, 300)), "#26406B", 0.02, A, tile=360, alpha=0.45), path(rect(-2000, 20, 4000, 1200), "#7A4A3A", 0.1, A), path(rect(-2000, 6, 4000, 14), "#F4E8DC", 0.1, A), path("".join(rect(0, y, 420, 2) for y in range(60, 420, 40)), "#5E3630", 0.1, A, tile=420, alpha=0.6),
    path(oval(0, 26, 230, 58), "#A82F3A", 0.15, A), path(oval(0, 24, 208, 50), "#D9574B", 0.15, A), path(poly(around(0, 24, 186, 43), False), None, 0.15, A, stroke="#FFE3B8", width=3),
    *glow("#FFC46B", 260, 0.08, 3, 0.2, A, (0, -170), [move("alpha", 3, 0.8, 1, 0.8)], near=0.3), path(poly(around(0, 14, *R), True), None, 0.25, A, stroke="#8A6A5A", width=5), path(poly(around(0, 14, *R), True), None, 0.25, A, stroke="#D9C9B8", width=1.6), *train(False),
    path(rect(-13, -70, 26, 78), "#5E3A2E", 0.4, A), path(fir(1, 0), "#1F5E4A", 0.45, A), path(fir(0.82, 6), "#2F7F5A", 0.46, A), path(fir(0.5, 13), "#4F9F6B", 0.47, A, alpha=0.7),
    *[path("".join(curve([(-w * 0.72, y - 2), (0, y + 9), (w * 0.72, y - 8)]) for y, w, h in boughs), None, 0.5, A, stroke="#F7D26B", width=2)],
    *[path("".join(oval(x, y, 6.4) for i, (x, y) in enumerate(balls) if i % 4 == k), c, 0.52, A) for k, c in enumerate(("#E8483F", "#F7D26B", "#6FA8F0", "#F28AB0"))],
    *[path("".join(oval(w * s, y - 4 + 12 * abs(s) * (s < 0) - 7 * s, 3) for i, (y, w, h) in enumerate(boughs) for j, s in enumerate((-0.6, -0.4, -0.2, 0, 0.2, 0.4, 0.6)) if (i + j) % 3 == k), "#FFFBE0", 0.53, A, moves=[move("alpha", 3, 0.15, 1, 0.15, phase=k / 3)]) for k in range(3)],
    *glow("#FFF0A8", 60, 0.12, 4, 0.53, A, (0, -346), [move("scale", 3, 0.9, 1.1, 0.9)], near=0.4), path(star5, "#FFE07A", 0.54, A, (0, -346)),
    *gift(-112, 34, 46, 40, "#4F8AC8", "#FFF6E6"), *gift(-58, 40, 38, 26, "#F2A02F", "#D93F3F"), *gift(52, 36, 54, 46, "#D93F5A", "#FFE07A"), *gift(20, 42, 34, 24, "#5FA87A", "#FFF6E6"), *train(True)]
write(__file__, layers, ["#16294F", "#1F3A66", "#1F3A66"], [0, 0.5, 1], L, still=2)
