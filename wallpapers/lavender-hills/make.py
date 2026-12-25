"""Writes live.json: a pastel painting: lavender rows, a house and a slow sky. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, V, q = 24, (0.5, 0.52), random.Random(2)
def wash(w, h, m, seed, r0=0.3):
    """A soft patch of paint: many blobs with a loose edge."""
    s = random.Random(seed)
    return "".join(oval((s.random() + s.random() - 1) * w, (s.random() + s.random() - 1) * h, s.uniform(0.6, 1.2) * r0 * w, s.uniform(0.6, 1.2) * r0 * h * 1.3) for _ in range(m))
def strokes(w, y0, y1, m, seed, l0=20, l1=60, t=2.4):
    s = random.Random(seed)
    return "".join(poly([(x, y), (x + l * 0.3, y - t), (x + l, y - t * 0.3), (x + l * 0.7, y + t)]) for x, y, l in ((s.uniform(0, w), s.uniform(y0, y1), s.uniform(l0, l1)) for _ in range(m)))
rows = lambda a, b: "".join(poly([(x + a, 0), (x + b, 0), ((x + b) * 9, 420), ((x + a) * 9, 420)]) for x in range(-300, 300, 14))
clouds = [layer for i, (y, c, t, s) in enumerate(((0.10, "#FFE9E4", 440, 1), (0.17, "#FFFFFF", 520, 1), (0.27, "#FFDDE0", 480, -1), (0.36, "#FFF1DC", 560, 1))) for layer in [path(wash(80, 15, 13, i + 3), c, 0.05, (0, y), (110, 0), tile=t, alpha=0.75, moves=[move("x", 24, 0, s * t, ease="line")])]]
blow = [move("x", 6, -1.6, 2.2, -1.6)]
layers = [
    *[path(strokes(420, 0, 420, 46, 20 + i, 50, 130, 7), c, 0.02, (0, 0), tile=420, alpha=0.28) for i, c in enumerate(("#F7D9E6", "#CFE0F5", "#FFF0DC"))], path(oval(0, 0, 44), "#FFF4D6", 0.03, (0.72, 0.30)), *glow("#FFEFCF", 140, 0.12, 5, 0.03, (0.72, 0.30), near=0.4), *clouds,
    path(hills(560, [40, 84, 60, 104, 70, 90]), "#C6CCEB", 0.10, (0.2, 0.50), tile=560), path(hills(480, [20, 58, 30, 70, 44]), "#B4CBD6", 0.14, (0.6, 0.52), tile=480), path(strokes(480, -34, 10, 40, 4, 20, 60, 3), "#D3E2E4", 0.14, (0.6, 0.52), tile=480, alpha=0.6), path(hills(520, [10, 34, 16, 40, 22]), "#AFCBA8", 0.18, (0.1, 0.535), tile=520),
    *[path(d, c, 0.25, (0.30, 0.52)) for d, c in ((rect(-26, -30, 52, 36), "#FFF3E2"), (poly([(-34, -28), (-20, -50), (24, -50), (34, -28)]), "#E79E8C"), (rect(12, -62, 8, 16), "#D98C7E"), (rect(-18, -20, 9, 11) + rect(6, -20, 9, 11), "#8FB0C8"), (rect(-5, -14, 8, 20), "#A88AB8"))], path(rect(6, -20, 9, 11), "#FFE08F", 0.26, (0.30, 0.52), moves=[move("alpha", 24, (0, 0), (0.5, 0), (0.53, 1), (0.8, 1), (0.83, 0), (1, 0))]),
    *[path(curve([(x, 8), (x - 8, -24), (x, -h), (x + 8, -24)], True), c, 0.25, (0.30, 0.52)) for x, h, c in ((-50, 84, "#7FA58A"), (-68, 66, "#8FB596"), (48, 74, "#7FA58A"))],
    path(ALL(), "#D9CDEB", 0.3, V), path(rows(0, 8.4), "#B79FDB", 0.35, V), path(rows(1.2, 5), "#A288CF", 0.36, V, moves=blow), path(rows(2, 3.4), "#CDB8EC", 0.37, V, moves=[move("x", 6, 1.6, -2, 1.6)]),
    *[path("".join(oval(q.uniform(0, 400), (y := 8 + 380 * q.random() ** 1.5), 1 + y / 80, 1.6 + y / 46) for _ in range(120)), c, 0.4, (0, 0.52), tile=400, alpha=0.75, moves=[move("x", 6, -2, 2, -2, phase=p), move("y", 3, 0, -1.6, 0, phase=p)]) for c, p in (("#8E72C2", 0), ("#C9A8EC", 0.3), ("#F2C6E4", 0.6))],
    *[l for x, y, s, p, c in ((-70, 120, 1, 0, "#FFFFFF"), (60, 190, 1.2, 0.4, "#FFE7A8"), (10, 70, 0.7, 0.7, "#FFD0DC")) for tr in [along(12, lambda t, x=x, y=y, p=p: (x + 56 * math.sin(6.28319 * (t + p)), y + 26 * math.sin(12.5664 * (t + p))), 36, turn=False)] for l in [path(poly([(0, 0), (-8 * s, -9 * s * w), (-9 * s, 1), (0, 3)]) + poly([(0, 0), (8 * s, -9 * s * w), (9 * s, 1), (0, 3)]), c, 0.8, V, moves=tr + [f]) for w, f in zip((1, 0.25), flick(2, 0.5, p + 0.03))]]]
write(__file__, layers, ["#C9DDF5", "#F3DCEB", "#FFE9D2"], [0, 0.3, 0.52], L, still=14)
