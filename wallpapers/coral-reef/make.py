"""Writes live.json: A sea turtle glides over a bright reef. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.52)
q = random.Random(15)
def branch(x, y, long, a, w, k):
    if k == 0: return ""
    u, v = x + long * math.sin(a), y - long * math.cos(a)
    return ribbon([(x, y, w), ((x + u) / 2 + 2, (y + v) / 2, w * 0.9), (u, v, w * 0.8)]) + oval(u, v, w * 0.8) + branch(u, v, long * 0.74, a - q.uniform(0.3, 0.6), w * 0.78, k - 1) + branch(u, v, long * 0.74, a + q.uniform(0.3, 0.6), w * 0.78, k - 1)
sway = lambda p, k=2: [move("turn", 6, -k, k, -k, phase=p)]
weed = lambda x, y, h, c, d, p: path("".join(curve([(x + i * 11 - 4, 0), (x + i * 11 - 9, -h * v * 0.35), (x + i * 11 + 3, -h * v * 0.7), (x + i * 11, -h * v), (x + i * 11 + 9, -h * v * 0.7), (x + i * 11 - 1, -h * v * 0.35), (x + i * 11 + 4, 0)], True) for i, v in enumerate((0.7, 1, 0.8))), c, d, (0.5, y), moves=sway(p, 3))
def fish(y, c, stripe, s, p, way, t, d, x0=0):
    z = lambda l: [(a * s * way, b * s) for a, b in l]
    m = [move("x", t, -470 * way, 470 * way, phase=p, ease="line"), move("y", 4, -5, 5, -5, phase=p)]
    return art(A, (x0, y), d, [(curve(z([(-16, 0), (-32, -13), (-29, 0), (-32, 13)]), True), stripe), (curve(z([(-6, -12), (4, -20), (12, -10)]), True) + curve(z([(-4, 11), (2, 18), (8, 10)]), True), stripe), (curve(z([(-20, 0), (-6, -12), (10, -12), (24, 0), (10, 12), (-6, 12)]), True), c), (curve(z([(-6, -12), (-1, -12.6), (-1, 12.6), (-6, 12), (-3, 0)]), True) + curve(z([(8, -12), (12, -11), (13, 0), (12, 11), (8, 12), (10, 0)]), True), "#FFFFFF"), (oval(17 * s * way, -3 * s, 2.4 * s), "#1F2A44")], m)
glide = [move("y", 12, 8, -8, 8), move("x", 24, -12, 12, -12), move("turn", 12, -16, -11, -16)]
flip = lambda a, b, p=0: glide
shell = curve([(-62, 6), (-50, -22), (-14, -40), (28, -34), (56, -8), (58, 8), (20, 16), (-30, 16)], True)
turtle = [path(curve([(-8, 6), (-24, 36), (-56, 66), (-64, 58), (-48, 26), (-34, 4)], True), "#4F9A7A", 0.49, A, moves=[*glide, move("scale", 3, 0.92, 1.05, 0.92)]), *art(A, (0, 0), 0.5, [(curve([(-54, 6), (-80, 12), (-92, 24), (-78, 26), (-50, 16)], True), "#5FB08A"), (curve([(50, -8), (66, -24), (88, -28), (101, -16), (97, -2), (78, 4), (56, 10)], True), "#6FC49A"), (curve([(-58, 8), (0, 20), (58, 8), (30, 26), (-30, 26)], True), "#F2E3B0"), (shell, "#8A6A3A"), ("".join(poly(l) for l in ([(-46, -8), (-34, -24), (-16, -22), (-14, -4), (-32, 2)], [(-10, -24), (4, -34), (20, -26), (20, -6), (2, -2), (-9, -7)], [(26, -25), (40, -20), (48, -6), (38, 2), (25, -5)], [(-28, 7), (-12, 1), (2, 3), (2, 11), (-24, 12)], [(8, 3), (22, 0), (36, 6), (30, 11), (8, 11)], [(-22, -28), (-12, -35), (0, -37), (-9, -29)])), "#C89A54"), (oval(86, -17, 3.4), "#1F2A44"), (oval(87, -18.2, 1.1), "#FFFFFF"), (ribbon([(100, -10, 0.6), (92, -7, 1.2), (86, -7, 0.6)]), "#3F7F62"), ("".join(oval(x, y, 2.6, 2) for x, y in ((66, -12), (72, -4), (63, -2), (-70, 16), (-78, 20))), "#4F9A7A")], glide),
          path(curve([(28, 8), (42, 30), (30, 66), (12, 92), (2, 86), (8, 54), (6, 14)], True), "#6FC49A", 0.51, A, moves=[*glide, move("scale", 3, 1, 0.86, 1)]), path("".join(oval(x, y, 3.4, 2.6) for x, y in ((24, 34), (20, 50), (13, 66), (28, 48), (16, 34))), "#4F9A7A", 0.52, A, moves=[*glide, move("scale", 3, 1, 0.86, 1)])]
bubbles = [path(oval(0, 0, 3 + k % 3), "#FFFFFF", 0.7, (0.5, 0.9), (x, 0), alpha=0.5, moves=[move("y", 8, 0, -420, phase=k / 5, ease="line"), move("x", 4, -5, 5, -5, phase=k / 5), move("alpha", 8, (0, 0), (0.1, 1), (0.8, 1), (1, 0), phase=k / 5)]) for k, x in enumerate((-120, -110, 96, 104, 20))]
layers = [*[path(poly([(-22, -400), (22, -400), (100, 900), (-60, 900)]), "#BFF0F5", 0.03, (0.5, 0.2), (x, 0), alpha=0.10, moves=[move("turn", 12, a, a + 5, a, phase=p), move("alpha", 6, 0.6, 1, 0.6, phase=p)]) for x, a, p in ((-130, 12, 0), (-20, 4, 0.4), (110, -6, 0.7))], path(hills(480, [50, 110, 60, 130, 70]), "#1F7FA0", 0.1, (0.1, 0.80), tile=480), *fish(-86, "#FFD45F", "#F2A02F", 0.62, 0.2, 1, 24, 0.2), *fish(-66, "#FFD45F", "#F2A02F", 0.55, 0.1, 1, 24, 0.2), path(hills(420, [30, 66, 40, 80]), "#1A6488", 0.25, (0.6, 0.86), tile=420), *turtle, *fish(130, "#FF7F3F", "#E8552F", 0.95, 0.5, -1, 24, 0.55),
          weed(-150, 0.90, 130, "#2FA878", 0.6, 0), weed(136, 0.93, 150, "#3FB88A", 0.6, 0.4), path(branch(-86, 0, 40, -0.05, 9, 5), "#F2608A", 0.62, (0.5, 0.93), moves=sway(0.2, 0.8)), path(branch(66, 0, 34, 0.05, 8, 5), "#FF9A4F", 0.62, (0.5, 0.95), moves=sway(0.6, 0.8)), path("".join(poly([(x + r * math.cos(a), -h + r * 0.35 * math.sin(a)) for a in [i * math.pi / 9 for i in range(18)]]) + rect(x - r, -h, 2 * r, h + 40) for x, h, r in ((-14, 44, 11), (8, 64, 12), (30, 36, 10))), "#8F6FD0", 0.64, (0.5, 0.95)), path("".join(oval(x, -h, r * 0.66, r * 0.22) for x, h, r in ((-14, 44, 11), (8, 64, 12), (30, 36, 10))), "#5A3FA0", 0.65, (0.5, 0.95)), path(hills(400, [14, 34, 18, 40], 500), "#F2D8A0", 0.7, (0.2, 0.96), tile=400), *bubbles]
write(__file__, layers, ["#2FA8C8", "#2488B0", "#17527F"], [0, 0.45, 1], L, still=3)
