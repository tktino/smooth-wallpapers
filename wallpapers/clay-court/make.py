"""Writes live.json: A tennis rally on red clay that never ends. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.5)
W2, H2, S2 = 124, 268, 93
line = lambda x0, y0, x1, y1: rect(min(x0, x1) - 1.6, min(y0, y1) - 1.6, abs(x1 - x0) + 3.2, abs(y1 - y0) + 3.2)
lines = line(-W2, -H2, W2, -H2) + line(-W2, H2, W2, H2) + "".join(line(x, -H2, x, H2) for x in (-W2, W2, -S2, S2)) + line(-S2, -144, S2, -144) + line(-S2, 144, S2, 144) + line(0, -144, 0, 144) + line(0, -H2, 0, -H2 + 8) + line(0, H2, 0, H2 - 8)
hits = [(-58, 292), (64, -292), (76, 292), (-44, -292)]                      # where the ball is hit, one after the other
T = 6
keys = lambda i: [(k / 4, hits[k % 4][i]) for k in range(5)]
bx, by = move("x", T, *keys(0), ease="line"), move("y", T, *keys(1), ease="line")
up = move("scale", T, *[(k / 4 + a, b) for k in range(4) for a, b in ((0, 1.0), (0.10, 1.5), (0.175, 0.86), (0.215, 1.15))], (1, 1.0))
def racket(top):
    s = -1 if top else 1
    i = (1, 3) if top else (0, 2)
    x0, x1 = hits[i[0]][0], hits[i[1]][0]
    mx = move("x", T, (0, x0), (0.5, x1), (1, x0), phase=0.75 if top else 0)
    swing = move("turn", T, (0, 6 * s), (0.06, -46 * s), (0.2, 24 * s), (0.44, 34 * s), (0.5, 6 * s), (0.56, -46 * s), (0.7, 24 * s), (0.94, 34 * s), (1, 6 * s), phase=0.75 if top else 0)
    frame = poly(around(0, 0, 25, 31, 8))
    m = [mx, swing]
    c = "#2F5FA8" if top else "#F2F2EA"
    hold = art(A, (0, s * 304), 0.6, [(rect(-3.4, min(s * 44, s * 96), 6.8, 52), "#2A2A34"), (ribbon([(-16, s * 24, 2.6), (-3, s * 46, 2.6)]) + ribbon([(16, s * 24, 2.6), (3, s * 46, 2.6)]), c)], m)
    grid = "".join(poly([(x, -31 * math.sqrt(1 - (x / 25) ** 2)), (x, 31 * math.sqrt(1 - (x / 25) ** 2))], False) for x in range(-20, 21, 5)) + "".join(poly([(-25 * math.sqrt(1 - (y / 31) ** 2), y), (25 * math.sqrt(1 - (y / 31) ** 2), y)], False) for y in range(-25, 26, 5))
    return [path(oval(0, 0, 25, 31), "#6B2A1A", 0.5, A, (9, s * 304 + 12), alpha=0.25, moves=m), path(grid, None, 0.6, A, (0, s * 304), stroke="#FFF9E8", width=0.9, alpha=0.9, moves=m), path(frame, None, 0.61, A, (0, s * 304), stroke=c, width=4.6, moves=m)] + hold
q = random.Random(4)
layers = [path(rect(-W2 - 34, -H2 - 92, 2 * W2 + 68, 2 * H2 + 184), "#D0673F", 0.05, A), path("".join(rect(-W2 - 34, y, 2 * W2 + 68, 26) for y in range(-H2 - 92, H2 + 80, 52)), "#D9734A", 0.05, A), path("".join(curve([(x, y), (x + w * 0.5, y + h), (x + w, y)]) for x, y, w, h in ((q.uniform(-150, 100), q.uniform(-330, 330), q.uniform(16, 50), q.uniform(-8, 8)) for _ in range(46))), None, 0.06, A, stroke="#B8532F", width=1.6, alpha=0.5), path(lines, "#FFF6EA", 0.1, A),
          path(rect(-W2 - 18, 3, 2 * W2 + 36, 13), "#7A3420", 0.2, A, alpha=0.35), path(rect(-W2 - 18, -4, 2 * W2 + 36, 8), "#2A3A34", 0.3, A), path(rect(-W2 - 18, -5, 2 * W2 + 36, 3) + rect(-2, -5, 4, 9), "#FFFFFF", 0.31, A), path(oval(-W2 - 18, 0, 5) + oval(W2 + 18, 0, 5), "#2A3A34", 0.32, A), *racket(True), *racket(False),
          path(oval(0, 0, 6.4, 5.6), "#6B2A1A", 0.4, A, alpha=0.4, moves=[move("x", T, *[(k / 4 + a, x) for k in range(4) for a, x in ((0, hits[k][0] + 5), (0.10, (hits[k][0] * 0.6 + hits[(k + 1) % 4][0] * 0.4) + 22), (0.175, (hits[k][0] * 0.3 + hits[(k + 1) % 4][0] * 0.7) + 2), (0.215, (hits[k][0] * 0.14 + hits[(k + 1) % 4][0] * 0.86) + 9))], (1, hits[0][0] + 5), ease="line"), move("y", T, *[(k / 4 + a, y) for k in range(4) for a, y in ((0, hits[k][1] + 5), (0.10, (hits[k][1] * 0.6 + hits[(k + 1) % 4][1] * 0.4) + 24), (0.175, (hits[k][1] * 0.3 + hits[(k + 1) % 4][1] * 0.7) + 2), (0.215, (hits[k][1] * 0.14 + hits[(k + 1) % 4][1] * 0.86) + 9))], (1, hits[0][1] + 5), ease="line")]),
          path(oval(0, 0, 7), "#D8F03F", 0.8, A, moves=[bx, by, up]), path(curve([(-6, -2), (0, 1.6), (6, -2)]), None, 0.81, A, stroke="#FFFFFF", width=1.2, moves=[bx, by, up])]
write(__file__, layers, ["#3F7A5A", "#3F7A5A"], [0, 1], L, still=0.6, calm=("#3F7A5A", 0.30))
