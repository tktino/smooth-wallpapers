"""Writes live.json: American football: a tight spiral over the yard lines. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 6, (0.5, 0.46)
Y = 78
P1, P2 = "#8A4A2A", "#6B3520"
grass = [move("y", 3, 0, 2 * Y * 2, ease="line")]
long = 2 * Y * 2
rows = range(-6, 14)
spin = [move("turn", 3, 14, 17, 14), move("x", 6, -10, 10, -10), move("y", 3, -8, 8, -8)]
BALL = sides([(0, -122), (17, -104), (44, -58), (54, 0), (44, 58), (17, 104), (0, 122)])
roll = lambda k: [*spin, move("alpha", 0.75, *([(0, 1), (0.5, 0), (1, 0)] if k == 0 else [(0, 0), (0.5, 1), (1, 1)]), ease="step")]
lace = lambda x: ribbon([(x, -44, 2.6), (x * 1.16, 0, 2.6), (x, 44, 2.6)]) + "".join(poly([(x - 11, y - 2), (x + 11, y - 2), (x + 11, y + 2), (x - 11, y + 2)]) for y in range(-36, 37, 12))
layers = [path("".join(rect(-2000, y * Y, 4000, Y) for y in rows if y % 2 == 0), "#4FA05A", 0.05, (0.5, 0), (0, -2 * Y), moves=grass), path("".join(rect(-2000, y * Y - 2.5, 4000, 5) for y in rows), "#FFFFFF", 0.06, (0.5, 0), (0, -2 * Y), moves=grass), path("".join(rect(x, y * Y + Y * j / 5 - 1.4, 16, 2.8) for y in rows for j in range(1, 5) for x in (-174, -62, 46, 158)), "#FFFFFF", 0.06, (0.5, 0), (0, -2 * Y), moves=grass), path("".join(poly([(k * 134, y * Y - 26), (k * 134 + 7, y * Y - 14), (k * 134 - 7, y * Y - 14)]) for y in rows if y % 2 for k in (-1, 1)), "#FFFFFF", 0.06, (0.5, 0), (0, -2 * Y), moves=grass),
          path(curve(BALL, True), "#1F4A2A", 0.2, A, (74, 118), alpha=0.35, moves=[move("turn", 3, 14, 17, 14), move("x", 6, -16, 16, -16), move("y", 3, 10, -10, 10)]),
          *[path("".join(ribbon([(x, 150, 0.6), (x * 1.1 + 4, 220 + 20 * (i % 3), 2), (x * 1.1 - 2, 330 + 26 * (i % 2), 0.4)]) for i, x in enumerate((-34, -14, 10, 32))), "#FFFFFF", 0.4, A, alpha=0.35, moves=[*spin, move("alpha", 0.75, 0.5, 1, 0.5)])],
          path(curve(BALL, True), P1, 0.6, A, moves=spin), path(curve([(0, -122), (-17, -104), (-44, -58), (-54, 0), (-44, 58), (-17, 104), (0, 122), (-22, 60), (-30, 0), (-22, -60)], True), "#A8623A", 0.61, A, moves=spin), path(curve([(0, -122), (17, -104), (44, -58), (54, 0), (44, 58), (17, 104), (0, 122), (28, 60), (38, 0), (28, -60)], True), P2, 0.61, A, moves=spin), path(curve([(-29, -84), (0, -78), (29, -84), (35, -74), (0, -67), (-35, -74)], True) + curve([(-29, 84), (0, 78), (29, 84), (35, 74), (0, 67), (-35, 74)], True), "#FFF9EE", 0.62, A, moves=spin), path(lace(-8), "#FFF9EE", 0.63, A, moves=roll(0)), path(lace(6), "#FFF9EE", 0.63, A, moves=roll(1))]
write(__file__, layers, ["#459350", "#459350"], [0, 1], L, still=0.2, calm=("#2F7A3F", 0.30))
