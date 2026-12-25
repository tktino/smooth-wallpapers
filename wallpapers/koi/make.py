"""Writes live.json: three koi that swim, with tails that follow. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

SPAN = 72
BODY = [(46, 0), (38, -9), (18, -14), (-8, -11), (-32, -4), (-32, 4), (-8, 11), (18, 14), (38, 9)]
TAIL = [(4, 0), (-10, -5), (-30, -15), (-26, -3), (-22, 0), (-26, 3), (-30, 15), (-10, 5)]
FINS = [(16, -10), (4, -26), (-6, -26), (2, -10), (2, 10), (-6, 26), (4, 26), (16, 10)]

def koi(spot, every, size, colors, phase, depth, patches):
    p = [spot(i / SPAN) for i in range(SPAN + 1)]
    h = headings(p)
    back = [(x - 30 * size * math.cos(math.radians(a)), y - 30 * size * math.sin(math.radians(a))) for (x, y), a in zip(p, h)]
    line = lambda q, a: [move("x", every, *[v[0] for v in q], phase=phase, ease="line"), move("y", every, *[v[1] for v in q], phase=phase, ease="line"), move("turn", every, *a, phase=phase, ease="line")]
    s = lambda l: [(x * size, y * size) for x, y in l]
    shade = path(curve(s(BODY), True), "#06282C", depth - 0.02, off=(9, 14), alpha=0.35, moves=line(p, h))
    tail = path(curve(s(TAIL), True), colors[2], depth, moves=line(back, h) + [move("turn", 1.7 * size ** 0.5, -20, 20, -20, phase=phase)], alpha=0.9)
    m = line(p, h) + [move("turn", 1.7 * size ** 0.5, 3, -3, 3, phase=phase)]
    fins = path(poly(s(FINS[:4])) + poly(s(FINS[4:])), colors[2], depth, moves=m, alpha=0.75)
    eyes = path(oval(37 * size, -6 * size, 1.9 * size) + oval(37 * size, 6 * size, 1.9 * size), "#1B2A2E", depth, moves=m)
    return [shade, tail, fins, path(curve(s(BODY), True), colors[0], depth, moves=m), path("".join(curve(s(q), True) for q in patches), colors[1], depth, moves=m), eyes]

A = [[(40, -4), (30, -11), (16, -12), (10, -3), (18, 5), (32, 6)], [(-2, -9), (-18, -7), (-22, 1), (-10, 7), (0, 3)]]
B = [[(24, -12), (6, -13), (-2, -4), (6, 4), (20, 0)], [(-14, 2), (-26, -1), (-28, 4), (-16, 8)], [(38, 2), (30, 1), (28, 8), (36, 7)]]
loop = lambda a, b, x, y, k=0.0, way=1: lambda t: (x + a * math.cos(way * 2 * math.pi * t) + k * math.cos(way * 4 * math.pi * t), y + b * math.sin(way * 2 * math.pi * t) + k * math.sin(way * 6 * math.pi * t))

def pad(x, y, size, turn, color, vein, at, depth, phase):
    """A lily pad with its notch, its veins and its shade on the water."""
    pts = [(0, 0)] + [(size * math.cos(math.radians(a)), size * math.sin(math.radians(a))) for a in range(turn + 16, turn + 345, 12)]
    veins = "".join(poly([(size * 0.12 * math.cos(math.radians(a)), size * 0.12 * math.sin(math.radians(a))), (size * 0.82 * math.cos(math.radians(a)), size * 0.82 * math.sin(math.radians(a)))], False) for a in range(turn + 40, turn + 345, 40))
    m = [move("turn", 17, -3, 3, -3, phase=phase), move("y", 11, -2, 3, -2, phase=phase)]
    return [path(poly(pts), "#05252A", depth, at, (x + 7, y + 10), alpha=0.4, moves=m), path(poly(pts), color, depth, at, (x, y), moves=m), path(veins, None, depth, at, (x, y), stroke=vein, width=1.4, moves=m)]

def lotus(x, y, at, depth, size):
    leaf = lambda a, l, w: curve([(0, 0), (l * 0.5 * math.cos(a - w), l * 0.5 * math.sin(a - w)), (l * math.cos(a), l * math.sin(a)), (l * 0.5 * math.cos(a + w), l * 0.5 * math.sin(a + w))], True)
    ring = lambda k, l, w, o: "".join(leaf(2 * math.pi * i / k + o, l * size, w) for i in range(k))
    m = [move("turn", 17, -4, 4, -4), move("y", 11, -2, 3, -2)]
    return [path(ring(9, 30, 0.42, 0), "#F2A0B8", depth, at, (x, y), moves=m), path(ring(8, 22, 0.45, 0.3), "#FBCBD6", depth, at, (x, y), moves=m), path(ring(6, 14, 0.5, 0.1), "#FFF0EE", depth, at, (x, y), moves=m), path(oval(0, 0, 4.5 * size), "#F6C445", depth, at, (x, y), moves=m)]

def ripple(x, y, every, phase, size):
    return [path(oval(0, 0, size), None, 0.45, (x, y), stroke="#BFEDE0", width=1.2, moves=[move("scale", every, 0.05, 1, 1, phase=phase + k * -0.09, ease="line"), move("alpha", every, (0, 0), (0.05, 0.5), (0.5, 0), (1, 0), phase=phase + k * -0.09, ease="line")]) for k in range(2)]

layers = [
    {"kind": "scatter", "depth": 0.05, "seed": 6, "count": 60, "cell": 3, "colors": ["#1F6E66", "#0D4348"], "every": [6, 14], "glow": [0.1, 0.6]},
    *koi(loop(128, 210, 0, 30, 26), 34, 0.85, ("#F4B942", "#E88A2A", "#F9D98A"), 0.62, 0.2, B),
    *koi(loop(112, 160, 10, 60, -22, -1), 27, 1.1, ("#FBF6EC", "#E8452F", "#FBE6DC"), 0.12, 0.3, A),
    *koi(loop(140, 120, -6, -40, 18), 31, 1.25, ("#F2542D", "#FBF1E3", "#FF9A6B"), 0.30, 0.36, B),
    *ripple(0.7, 0.36, 9, 0.7, 70), *ripple(0.22, 0.62, 12, 0.35, 90),
    *pad(-20, 34, 74, 150, "#3E8E5A", "#7CC48A", (1, 0.03), 0.75, 0.2), *pad(-92, 16, 34, 20, "#55A868", "#9ADCA0", (1, 0.03), 0.72, 0.5),
    *pad(26, -46, 88, -40, "#2F7F56", "#6FB884", (0, 0.92), 0.8, 0.7), *pad(118, -8, 42, 200, "#4E9E62", "#94D49C", (0, 0.93), 0.78, 0.0), *pad(-30, 0, 50, 100, "#3E8E5A", "#7CC48A", (1, 0.82), 0.74, 0.4),
    *lotus(52, -66, (0, 0.92), 0.85, 1.2)]
write(__file__, layers, ["#0C3B42", "#12565A", "#0E4A4E", "#0A353C"], [0, 0.35, 0.7, 1], 30, still=6, calm=("#0D3F46", 0.27, 0.11, 0.75))
