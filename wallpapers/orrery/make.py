"""Writes live.json: a brass model of the planets on old paper. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

C = (0.5, 0.46)
INK, BRASS = "#2E3A4F", "#B08D4C"
def turn(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))
def ticks(r, l, step, skip=0):
    return "".join(poly([turn(r, a), turn(r + l, a)], False) for a in range(0, 360, step) if not skip or a % skip)
def ring(r, w=1.0, ink=BRASS, a=0.8):
    return path(oval(0, 0, r), None, 0.1, C, stroke=ink, width=w, alpha=a)
def planet(r, size, color, every, phase, band=None, shade="#1F2A3C", depth=0.4):
    m = [move("turn", every, 0, 360, phase=phase, ease="line")]
    o = [path(poly([(0, 0), (r - size, 0)], False), None, 0.3, C, stroke=BRASS, width=1.6, alpha=0.8, moves=m), path(oval(r, 0, size), color, depth, C, moves=m)]
    if band:
        o.append(path(curve([(r - size * 0.94, -size * 0.3), (r, -size * 0.1), (r + size * 0.94, -size * 0.3), (r + size * 0.94, size * 0.22), (r, size * 0.42), (r - size * 0.94, size * 0.22)], True), band, depth, C, moves=m))
    # The side away from the sun lies in shade, wherever it is.
    arc = [(r + size * math.cos(math.radians(a)), size * math.sin(math.radians(a))) for a in range(-80, 81, 10)]
    o.append(path(poly(arc + [(r + size * 0.25, size * 0.5), (r + size * 0.32, 0), (r + size * 0.25, -size * 0.5)]), shade, depth, C, alpha=0.28, moves=m))
    return o
def moon(r, every, phase, far, times, size):
    return path(oval(0, 0, size), "#8A8F9C", 0.45, C, moves=along(every, lambda t: (r * math.cos(6.28319 * t) + far * math.cos(6.28319 * t * times), r * math.sin(6.28319 * t) + far * math.sin(6.28319 * t * times)), 144, phase, False))
r = random.Random(8)
stars = [(r.uniform(-400, 400), r.uniform(-420, 440)) for _ in range(70)]
star = lambda x, y, s: poly([(x, y - s), (x + s * 0.22, y - s * 0.22), (x + s, y), (x + s * 0.22, y + s * 0.22), (x, y + s), (x - s * 0.22, y + s * 0.22), (x - s, y), (x - s * 0.22, y - s * 0.22)])
layers = [
    path("".join(star(x, y, 2 + 3 * r.random() ** 3 * 2) for x, y in stars if math.hypot(x, y) > 172), BRASS, 0.0, C, alpha=0.55),
    path(oval(0, 0, 166), "#FBF5E6", 0.05, C, alpha=0.8),
    ring(166, 2.2, INK, 0.75), ring(158, 0.8, INK, 0.6), path(ticks(158, 8, 5), None, 0.1, C, stroke=INK, width=0.9, alpha=0.6), path(ticks(154, 12, 30), None, 0.1, C, stroke=INK, width=1.8, alpha=0.75),
    *[ring(q) for q in (40, 62, 90, 126)],
    path(ticks(126, 4, 10), None, 0.1, C, stroke=BRASS, width=0.8, alpha=0.8),
    path("".join(poly([turn(24, a - 5), turn(34 if a % 30 else 38, a), turn(24, a + 5)]) for a in range(0, 360, 15)), "#E0A33A", 0.5, C, moves=[move("turn", 60, 0, 360, ease="line")]),
    *planet(40, 5, "#A8714A", 9, 0.35), *planet(62, 8.5, "#D8A25A", 16, 0.8, "#E8C48A"), *planet(90, 9.5, "#3F7F8C", 26, 0.07, "#6FAF8E"), moon(90, 26, 0.07, 18, 9, 2.6), *planet(126, 16, "#C2673F", 48, 0.58, "#E3A070"), moon(126, 48, 0.58, 25, 7, 3), moon(126, 48, 0.58, 31, -5, 2.2),
    path(oval(0, 0, 21), "#EDB548", 0.55, C), path(oval(-5, -6, 10), "#F9DC8E", 0.55, C, alpha=0.8),
    path(poly([(-1, 0), (0, -150), (1, 0), (0, 26)]) + oval(0, 26, 5), INK, 0.35, C, alpha=0.75, moves=[move("turn", 60, 0, 360, phase=0.1, ease="line")]),
    *[path(curve([(-420, y), (-150, y + 14), (120, y - 10), (420, y + 6)]), None, 0.0, C, stroke=BRASS, width=0.8, alpha=0.35) for y in (236, 252, 330, 346)],
    path("".join(oval(x, 291, s) for x, s in ((-128, 4), (-92, 7), (-52, 8), (0, 16), (56, 13), (104, 9), (138, 5))), None, 0.0, C, stroke=INK, width=1.2, alpha=0.55), path(curve([(-24, 296), (0, 303), (24, 286)]), None, 0.0, C, stroke=INK, width=1.2, alpha=0.55)]
write(__file__, layers, ["#EFE3C8", "#F6EDD8", "#EBDCBC"], [0, 0.45, 1], 48, still=3)
