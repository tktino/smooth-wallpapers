"""Writes live.json: a pastel painting: sails between the clouds. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, q = 24, random.Random(21)
def cloud(seed, w, h, m):
    r = random.Random(seed)
    return "".join(oval((v := r.uniform(-1, 1)) * w, -h * (1 - v * v) * r.uniform(0.2, 1), r.uniform(0.18, 0.34) * w * (1.15 - abs(v) * 0.7)) for _ in range(m)) + oval(0, 6, w * 1.1, h * 0.34)
def sea(y, d, t, seed, inks, way, lift, p):
    """A bank of clouds that slides one tile a loop."""
    m = [move("x", 24, 0, way * t, ease="line"), move("y", 12, 0, lift, 0, phase=p)]
    return [path("".join(shifted(cloud(seed + i, t * 0.19, 46, 13), t * (i + 0.5) / 3, dy) for i in range(3)), c, d + 0.01 * k, (0, y), (0, k * 13), tile=t, moves=m) for k, (c, dy) in enumerate(zip(inks, (0, 8)))] + [path(ALL(8), inks[-1], d + 0.02, (0, y), (0, 16), moves=m[1:])]
def ship(s, sail, hull, d, at, off, moves):
    z = lambda l, shut=True: [(a * s, b * s) for a, b in l]
    return [path(d_, c, d, at, off, moves=moves) for d_, c in ((poly(z([(-1.4, -92), (1.4, -92), (1.4, 0), (-1.4, 0)])) + poly(z([(1, -92), (18, -87), (1, -82)])), "#9A7A8E"), (curve(z([(4, -80), (34, -46), (44, -12), (4, -10)]), True), sail), (curve(z([(-4, -74), (-22, -44), (-32, -12), (-4, -10)]), True), "#FFF6EC"), (curve(z([(-42, -4), (0, 0), (46, -6), (30, 18), (-26, 18)]), True), hull), (poly(z([(-38, -2), (0, 1), (42, -3), (40, 2), (0, 6), (-35, 3)])), "#FFF1DC"))]
bob = lambda p, a=6: [move("y", 8, -a, a, -a, phase=p), move("turn", 8, -2.4, 2.4, -2.4, phase=p + 0.2)]
isle = [(curve([(-60, 0), (60, 0), (34, 34), (8, 74), (-14, 60), (-40, 26)], True), "#B9A6CC"), (curve([(-66, 2), (-30, -12), (20, -14), (66, 0), (0, 10)], True), "#A9D3B4"), (poly([(8, -12), (12, -78), (28, -78), (32, -12)]), "#FFF6EC"), (rect(11, -58, 18, 10) + rect(9.6, -34, 21, 10) + poly([(8, -88), (20, -102), (32, -88)]), "#F0A4A0"), (rect(-34, -34, 26, 24), "#FFE9D6"), (poly([(-39, -33), (-21, -50), (-3, -33)]), "#C79AC0")]
whale = [move("x", 24, (0, 540), (0.45, -540), (1, -540), ease="line"), move("y", 24, (0, 34), (0.22, -34), (0.45, 34), (1, 34)), move("turn", 24, (0, 10), (0.22, 0), (0.45, -10), (1, -10))]
layers = [
    *[path("".join(oval(q.uniform(0, 460), q.uniform(0, 400), q.uniform(50, 120), q.uniform(8, 20)) for _ in range(8)), c, 0.02, (0, 0), tile=460, alpha=0.35, moves=[move("x", 24, 0, w * 460, ease="line")]) for c, w in (("#FFFFFF", 1), ("#FBD5E5", -1))], path(oval(0, 0, 60), "#FFF6DE", 0.03, (0.3, 0.24)), *glow("#FFF1D0", 180, 0.1, 5, 0.03, (0.3, 0.24), near=0.4),
    *sea(0.42, 0.08, 480, 1, ("#E9D3EC", "#F3DFEF"), 1, -4, 0), *[path(d, c, 0.12, (0.74, 0.44), moves=bob(0.3, 4)) for d, c in isle], path(oval(20, -84, 5), "#FFE08F", 0.12, (0.74, 0.44), moves=bob(0.3, 4) + [move("alpha", 4, 0.3, 1, 0.3)]),
    *[path(d, c, 0.16, (0.5, 0.52), moves=whale) for d, c in ((curve([(-72, 4), (-60, -20), (-14, -30), (36, -14), (70, -8), (92, -26), (104, -20), (90, -4), (100, 12), (84, 10), (64, 2), (20, 20), (-40, 24)], True), "#93A9D6"), (curve([(-70, 8), (-30, 12), (14, 12), (30, 10), (12, 22), (-40, 25)], True), "#E6ECFA"), (oval(-48, -4, 2.6), "#4E5678"))],
    *sea(0.56, 0.2, 540, 5, ("#D7CBEE", "#E6DBF5"), -1, 5, 0.3), *ship(0.72, "#F6C3A6", "#A98AB8", 0.25, (0.2, 0.57), (0, 0), bob(0.6, 5) + [move("x", 24, -26, 26, -26)]),
    *sea(0.68, 0.35, 600, 9, ("#F6C9D6", "#FBDCE2"), 1, -6, 0.6), *ship(1.35, "#F39AA6", "#8E78B4", 0.45, (0.58, 0.72), (0, 0), bob(0.1, 7) + [move("x", 24, 18, -18, 18)]),
    *sea(0.80, 0.6, 640, 14, ("#FFE3D2", "#FFEEDF"), -1, 7, 0.1), *sea(0.93, 0.8, 700, 19, ("#FFF4EA", "#FFFBF5"), 1, -8, 0.5),
    *[path(curve([(-11, -5 * u), (-5, -1), (0, 1), (5, -1), (11, -5 * u), (5, 2), (0, 4), (-5, 2)], True), "#8E7A9E", 0.7, (0.5, 0.33), off, moves=[move("x", 24, -500, 500, ease="line"), move("y", 12, 14, -14, 14), f]) for off, p in (((0, 0), 0), ((-28, 14), 0.3), ((-44, -10), 0.6)) for u, f in zip((1, -0.5), flick(2, 1, p + 0.04))]]
write(__file__, layers, ["#BFD8F4", "#E6D5F0", "#FFDCD0"], [0, 0.3, 0.6], L, still=5)
