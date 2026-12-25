"""Writes live.json: Losar: five colors in the wind of the highest mountains. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L = 12
INK = ["#3F7FD0", "#FFFFFF", "#D9405A", "#4FA85F", "#F7C93F"]
q = random.Random(5)
def line(x0, y0, x1, y1, sag, s, p, d):
    """Flags always hang in the same order: sky, wind, fire, water, earth."""
    m = 10
    pt = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t))
    out = [path(curve([pt(i / 12) for i in range(13)]), None, d, (0.5, 0.5), stroke="#8A7A6A", width=1.6)]
    for k, c in enumerate(INK):
        sh = "".join(poly([(a[0], a[1]), (b[0], b[1]), (b[0] + 2 * s, b[1] + 34 * s), (a[0] + 2 * s, a[1] + 34 * s)]) for i in range(m) if i % 5 == k for a, b in [(pt((i + 0.08) / m), pt((i + 0.92) / m))])
        ln = "".join(poly([(a[0] + (b[0] - a[0]) * u + 1 * s, a[1] + (b[1] - a[1]) * u + (9 + 7 * j + e) * s) for u, e in ((0.16, 0), (0.84, 0), (0.84, 1.4), (0.16, 1.4))]) for i in range(m) if i % 5 == k for a, b in [(pt((i + 0.08) / m), pt((i + 0.92) / m))] for j in range(3))
        w = [move("x", 2, 0, 3 * s, -1 * s, 0, phase=p + k / 5), move("y", 2, 0, -2 * s, 1 * s, 0, phase=p + k / 5)]
        out += [path(sh, c, d, (0.5, 0.5), moves=w), path(ln, "#2F3A5A", d, (0.5, 0.5), alpha=0.35, moves=w)]
    return out
peaks = lambda l, base: poly([(-420, base)] + l + [(420, base)])
P1 = [(-300, -20), (-200, -110), (-150, -70), (-60, -210), (-20, -170), (30, -240), (90, -150), (140, -180), (230, -60), (320, -110)]
M_ = (0.5, 0.60)
snow = lambda x, y, s: poly([(x, y), (x + 34 * s, y + 50 * s), (x + 16 * s, y + 42 * s), (x + 4 * s, y + 62 * s), (x - 12 * s, y + 40 * s), (x - 30 * s, y + 48 * s)])
layers = [*sun((0.18, 0.12), 26, "#FFFFFF", "#FFFFFF", 3.4), *clouds([(0.10, 460, 1), (0.30, 540, 1)], "#FFFFFF", L, 0.8), path(peaks(P1, 40), "#7F9AC8", 0.06, M_), path(poly([(30, -240), (90, -150), (140, -180), (230, -60), (420, 40), (60, 40), (40, -100)]), "#6A85B8", 0.06, M_), path(snow(30, -240, 1.2) + snow(-60, -210, 0.8) + snow(140, -180, 0.7) + snow(-200, -110, 0.6), "#FFFFFF", 0.07, M_), path(hills(520, [40, 84, 50, 96]), "#8FA87A", 0.12, (0.2, 0.68), tile=520), *art((0.72, 0.665), (0, 0), 0.2, [(rect(-70, -40, 140, 60) + rect(-46, -76, 92, 40) + rect(-24, -104, 48, 30), "#FFF9EE"), (rect(-74, -46, 148, 8) + rect(-50, -82, 100, 8) + rect(-28, -112, 56, 10), "#A8323F"), ("".join(poly([(x, y), (x + 9, y), (x + 10.5, y + 14), (x - 1.5, y + 14)]) for x, y in ((-58, -28), (-36, -28), (-14, -28), (8, -28), (30, -28), (50, -28), (-36, -64), (-12, -64), (10, -64), (30, -64), (-14, -92), (6, -92))), "#4A2F3A"), (oval(0, -116, 8, 6) + rect(-1, -132, 2, 14), "#F2C04B")]), path(hills(440, [24, 44, 30, 54]), "#6F9A62", 0.3, (0.6, 0.76), tile=440), path(ALL(0), "#6F9A62", 0.3, (0.5, 0.765)),
          *line(-230, -330, 200, -190, 44, 0.8, 0, 0.35), *line(230, -260, -210, -30, 50, 1.0, 0.4, 0.45), *line(-230, 20, 220, 60, 64, 1.2, 0.7, 0.6), *art((0.24, 0.90), (0, 0), 0.7, [(oval(0, -26, 46, 28) + oval(-42, -34, 20, 18) + "".join(rect(x, -14, 9, 32) for x in (-34, -18, 14, 28)), "#3A2A2A"), ("".join(curve([(x, -30), (x - 6, 0), (x + 5, 6), (x + 7, -30)], True) for x in range(-36, 44, 9)), "#4A3633"), (curve([(-50, -48), (-64, -58), (-60, -72), (-56, -58), (-46, -52)], True) + curve([(-34, -48), (-22, -60), (-28, -72), (-30, -58), (-38, -52)], True), "#E8DCC8"), (oval(-46, -26, 9, 7), "#C9A89A"), (oval(0, -48, 24, 7), "#D9405A"), (oval(-48, -38, 2), "#FFFFFF")], [move("turn", 6, -1, 1, -1)])]
write(__file__, layers, ["#3F8FD9", "#9ACBF0", "#E8F2F7"], [0, 0.4, 0.66], L, still=1)
