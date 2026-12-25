"""Writes live.json: Sushi on little plates goes round on a belt. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.5)
P = 150
rice = lambda x, y, w=34, h=13: poly(rounded(x - w, y - h, 2 * w, 2 * h, 11))
def plate(c, d):
    return [(oval(2, 24, 62, 13), "#3A2A2A"), (oval(0, 16, 60, 14), d), (oval(0, 12, 60, 14), c), (oval(0, 11, 48, 10), "#FFFFFF")]
def salmon():
    return [(rice(0, -2), "#FFFDF5"), ("".join(oval(x, y, 3.4, 2.2) for x, y in ((-24, 4), (-12, 7), (2, 4), (14, 8), (26, 3))), "#E6E0D2"), (curve([(-42, -6), (-34, -22), (0, -29), (34, -23), (43, -6), (30, -10), (0, -13), (-30, -10)], True), "#FF8A5F"), ("".join(ribbon([(x, -11, 1.1), (x + 7, -18, 1.8), (x + 10, -25, 0.8)]) for x in (-30, -17, -4, 9, 22)), "#FFD0B0")]
def maki():
    o = []
    for x, y in ((-24, 0), (24, 0), (0, 8)):
        o += [(rect(x - 20, y - 14, 40, 18) + oval(x, y + 4, 20, 8), "#1F3A34"), (oval(x, y - 14, 20, 9), "#2C5148"), (oval(x, y - 14, 16.5, 7.2), "#FFFDF5"), (oval(x - 3, y - 15, 5.5, 3), "#FF7F5F"), (oval(x + 4, y - 13, 5, 2.6), "#7FC45F")]
    return o
def egg_(x=0):
    return [(rice(0, -2), "#FFFDF5"), (poly(rounded(-40, -26, 80, 18, 5)), "#FFD45F"), (poly(rounded(-40, -26, 80, 7, 4)), "#FFE79A"), (rect(-8, -27, 16, 29), "#1F3A34")]
def shrimp():
    return [(rice(0, -2), "#FFFDF5"), (curve([(-42, -7), (-30, -22), (0, -26), (30, -22), (42, -10), (30, -9), (0, -12), (-30, -8)], True), "#FFB59A"), ("".join(ribbon([(x, -11, 1.6), (x + 4, -17, 2.4), (x + 5, -24, 1.2)]) for x in (-26, -12, 2, 16)), "#F2694F"), (curve([(38, -14), (58, -28), (62, -18), (54, -14), (62, -6), (50, -4), (38, -9)], True), "#F2694F")]
def cream():
    o = []
    for x in (-24, 24):
        o += [(rect(x - 20, -14, 40, 18) + oval(x, 4, 20, 8), "#1F3A34"), (oval(x, -14, 20, 9), "#FFF6DC"), ("".join(oval(x + a, -17 + b, 5) for a, b in ((-10, 1), (0, -2), (10, 1), (-5, 4), (6, 4))), "#FF8A3F"), ("".join(oval(x + a - 1.4, -18.4 + b, 1.5) for a, b in ((-10, 1), (0, -2), (10, 1), (-5, 4), (6, 4))), "#FFE0B8")]
    return o
def belt(y, way, l, d):
    n_ = len(l)
    o = [path(rect(-2000, 14, 4000, 30), "#4A4F63", d, (0.5, y)), path(rect(-2000, 10, 4000, 9), "#8A90A8", d, (0.5, y)), path("".join(rect(x, 24, 3, 20) for x in range(0, 60, 30)), "#373B4D", round(d + 0.005, 3), (0, y), tile=60, moves=[move("x", L, 0, way * P * n_, ease="line")])]
    for i, (c, k, food) in enumerate(l):
        inks = {}
        for v, ink in plate(c, k) + food:
            o.append(path(v, ink, round(d + 0.02, 3), (0, y), (75 + i * P, -4), tile=P * n_, moves=[move("x", L, 0, way * P * n_, ease="line")]))
    return o
T1 = [("#E8505F", "#A8303F", salmon()), ("#3F8FC8", "#28608A", egg_())]
T2 = [("#F2B13F", "#B87A20", shrimp()), ("#4FA878", "#2F7850", cream())]
curtain = lambda: [path("".join(poly(rounded(x + 3, 0, 66, 66, 4)) for x in range(0, 288, 72)), "#2F4A8A", 0.3, (0, 0.285), tile=288, moves=[move("y", 6, 0, 1.5, 0)]), path("".join(oval(x + 36, 34, 17) for x in range(0, 288, 72)), "#F7F2E6", 0.31, (0, 0.285), tile=288), path("".join(curve([(x + 22, 38), (x + 29, 30), (x + 36, 38), (x + 43, 30), (x + 50, 38)]) for x in range(0, 288, 72)), None, 0.32, (0, 0.285), tile=288, stroke="#2F4A8A", width=3), path(rect(-2000, -9, 4000, 10), "#6B3F2A", 0.33, (0.5, 0.285))]
layers = [path("".join(rect(x, -2000, 3, 4000) for x in range(0, 360, 60)), "#D9B48A", 0.05, (0, 0.5), tile=360, alpha=0.6), *curtain(), *belt(0.52, 1, T1, 0.4), *belt(0.70, -1, T2, 0.5), path(rect(-2000, 0, 4000, 900), "#8A4F34", 0.6, (0.5, 0.80)), path(rect(-2000, 0, 4000, 8), "#B8734A", 0.61, (0.5, 0.80)),
          *art((0.5, 0.875), (-92, 0), 0.7, [(oval(0, 16, 34, 9), "#6B3A26"), (curve([(-32, -14), (-28, 10), (-12, 18), (12, 18), (28, 10), (32, -14)]) + "Z", "#4F8A84"), (oval(0, -14, 32, 9), "#7FB8AE"), (oval(0, -13, 27, 7), "#9AB85F")]), path(ribbon([(-60, 24, 3), (90, -8, 2)]) + ribbon([(-56, 32, 3), (94, 4, 2)]), "#2F1F2A", 0.7, (0.5, 0.875), (54, 0))]
write(__file__, layers, ["#EBCBA0", "#F2D8B4"], [0, 0.6], L, still=3)
