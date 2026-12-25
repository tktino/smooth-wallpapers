"""Writes live.json: Timkat: bright umbrellas go down to the water. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 24, (0.5, 0.60)
q = random.Random(4)
F = (0.5, 0.74)
def shade(x, y, s, c, light, p, d):
    """A velvet parasol with a gold fringe, as they are held over the tabot."""
    z = lambda l: [(a * s, b * s) for a, b in l]
    m = [move("turn", 6, -2, 2, -2, phase=p)]
    return art(F, (x, y), d, [(rect(-2.2 * s, -60 * s, 4.4 * s, 220 * s), "#8A5A3A"), (curve(z([(-70, 0), (-58, -34), (-32, -58), (0, -66), (32, -58), (58, -34), (70, 0)])) + "Z", c), (curve(z([(-22, 0), (-20, -38), (0, -66), (20, -38), (22, 0)])) + "Z", light), ("".join(ribbon([(k * 48 * s, 0, 1.2 * s), (k * 40 * s, -36 * s, 1.2 * s), (0, -65 * s, 0.8 * s)]) for k in (-1, 1)) + rect(-71 * s, -5 * s, 142 * s, 7 * s) + "".join(rect((-69 + 8 * i) * s, 0, 4.4 * s, 13 * s) for i in range(18)) + oval(0, -69 * s, 5.4 * s) + "".join(star(4, 7 * s, 2.6 * s, k * s, -20 * s) for k in (-46, 0, 46)), "#FFD24B")], m)
def cross(x, y, s, p):
    """A processional cross on its staff, with a cloth."""
    z = lambda l: [(a * s, b * s) for a, b in l]
    arm = "".join(poly([(a * co - b * si, a * si + b * co) for a, b in z([(-5, 0), (-11, -34), (0, -44), (11, -34), (5, 0)])]) for co, si in ((1, 0), (0, 1), (-1, 0), (0, -1)))
    return art(F, (x, y), 0.4, [(rect(-2 * s, 30 * s, 4 * s, 230 * s), "#8A5A3A"), (arm + hollow(z(around(0, 0, 32, 32, 12)), z(around(0, 0, 26, 26, 12))) + "".join(oval(a * s, b * s, 4 * s) for a, b in ((0, -47), (47, 0), (-47, 0), (24, -24), (-24, -24), (24, 24), (-24, 24))), "#E0A92F"), (oval(0, 0, 7 * s), "#FFE9A0")], [move("turn", 6, -1.2, 1.2, -1.2, phase=p)])
layers = [*sun((0.24, 0.18), 34, "#FFF6D0", "#FFE9A0", 3.4), *clouds([(0.10, 440, 1), (0.27, 520, 1)], "#FFFFFF", L, 0.75), path(hills(560, [90, 150, 104, 166, 120]), "#8FB0C4", 0.06, (0.2, 0.56), tile=560), path(hills(480, [40, 76, 50, 88]), "#7FA878", 0.1, (0.5, 0.58), tile=480),
          *art((0.5, 0.575), (0, 0), 0.2, [(rect(-74, -50, 148, 66), "#F7E3C4"), ("".join(rect(x, -50, 5, 66) for x in range(-70, 72, 20)), "#C9824F"), (poly([(-96, -46), (0, -122), (96, -46)]), "#A8743F"), (poly([(-96, -46), (0, -122), (-20, -46)]), "#C08A4F"), (rect(-13, -30, 26, 46), "#6B3F2F"), (rect(-2, -150, 4, 30) + rect(-11, -142, 22, 4) + "".join(oval(x, y, 3.2) for x, y in ((0, -152), (-12, -140), (12, -140))), "#F2C04B")]),
          path(ALL(8), "#A8C07F", 0.25, H), path("".join(oval(x, y, 3) for x, y in [(q.uniform(0, 420), q.uniform(14, 60)) for _ in range(40)]), "#FFD24B", 0.26, H, tile=420), path(ALL(150), "#4F9FC0", 0.27, (0.5, 0.76)), *shade(-126, 0, 0.8, "#C8323F", "#E8606B", 0.1, 0.35), *shade(126, 0, 0.8, "#2F8A5A", "#6FB87F", 0.3, 0.35), *cross(-78, -62, 0.95, 0.2), *cross(78, -62, 0.95, 0.6), *shade(0, 34, 1.4, "#6F3FB8", "#A07FE0", 0, 0.5),
          path(hills(360, [0, 8, 2, 10]), "#4F9FC0", 0.6, (0, 0.90), tile=360, moves=[move("x", 12, 0, 360, ease="line")]), *[path("".join(rect(x, y, w, 2.6) for x, y, w in ((20, 16, 60), (150, 26, 80), (290, 18, 40), (90, 52, 70), (240, 60, 60))), "#BFE8F2", 0.61, (0, 0.90), tile=360, alpha=0.8, moves=[move("x", 24, 0, w * 360, ease="line")]) for w in (1, -1)]]
write(__file__, layers, ["#5FB8E8", "#B8E3F0", "#F2EBC8"], [0, 0.35, 0.58], L, still=1)
