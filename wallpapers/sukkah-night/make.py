"""Writes live.json: Sukkot: supper in a leafy hut under the stars. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.66)
q = random.Random(7)
hang = lambda x, y, long, d, c, p: [path(rect(-0.7, 0, 1.4, long), "#D9C49A", 0.42, A, (x, y), moves=[move("turn", 4, -4, 4, -4, phase=p)]), path(d(long), c, 0.43, A, (x, y), moves=[move("turn", 4, -4, 4, -4, phase=p)])]
fruit = lambda r: (lambda l: oval(0, l + r, r))
grapes = lambda l: "".join(oval(x, l + 6 + y, 5) for x, y in ((-7, 0), (0, 0), (7, 0), (-4, 8), (4, 8), (0, 16)))
layers = [*stars(200, 9, 0.6), path(oval(0, 0, 30), "#FFF3D0", 0.03, (0.80, 0.13)), path(oval(-8, -6, 5) + oval(9, 6, 7) + oval(-4, 12, 3), "#F0DDB0", 0.03, (0.80, 0.13)), *glow("#FFF3D0", 90, 0.10, 4, 0.02, (0.80, 0.13)), path(hills(520, [40, 70, 50, 86]), "#2A3A6B", 0.1, (0.3, 0.62), tile=520), path(ALL(10), "#33553F", 0.2, A),
          *art(A, (0, 0), 0.3, [(rect(-132, -190, 264, 212), "#F2D6A8"), ("".join(rect(x, -190, 16, 212) for x in range(-128, 130, 36)), "#E8C48C"), (rect(-138, -196, 10, 224) + rect(128, -196, 10, 224) + rect(-142, -198, 284, 9), "#8A5A34"), (rect(-96, -120, 66, 58), "#2F4A86"), (rect(-98, -122, 70, 4) + rect(-98, -62, 70, 4) + rect(-98, -122, 4, 62) + rect(-32, -122, 4, 62) + rect(-65, -120, 3, 60), "#8A5A34")]), path("".join(star(4, 4, 1.2, x, y) for x, y in ((-82, -104), (-50, -96), (-76, -78), (-46, -74))), "#FFFFFF", 0.31, A, moves=[move("alpha", 4, 0.4, 1, 0.4)]),
          *glow("#FFE0A0", 110, 0.12, 5, 0.35, A, (20, -84), [move("scale", 6, 1, 1.06, 1)], near=0.3), path(poly([(-16, -14), (16, -14), (12, 16), (-12, 16)]) + rect(-1, -80, 2, 66), "#FFD27A", 0.36, A, (20, -92), moves=[move("turn", 6, -2, 2, -2)]),
          *hang(-104, -184, 34, fruit(9), "#D9343F", 0), *hang(-68, -184, 18, fruit(8), "#F29A3F", 0.4), *hang(-24, -184, 24, grapes, "#7A4FA8", 0.7), *hang(66, -184, 22, fruit(8), "#8FB83F", 0.2), *hang(104, -184, 34, fruit(10), "#C8323F", 0.6),
          path("".join(leaf(q.uniform(-156, 156), q.uniform(-206, -190), q.uniform(28, 52), 5, q.choice((-1, 1)) * q.uniform(1.1, 2.0)) for _ in range(46)), "#3F7F4A", 0.45, A), path("".join(leaf(q.uniform(-156, 156), q.uniform(-214, -196), q.uniform(24, 44), 4.4, q.choice((-1, 1)) * q.uniform(1.0, 1.9)) for _ in range(40)), "#6FAE5A", 0.46, A),
          *art(A, (0, 0), 0.5, [(oval(-60, 20, 15, 5) + oval(80, 20, 15, 5) + rect(-104, -26, 208, 8), "#6B4029"), (rect(-108, -30, 216, 12), "#FFFDF4"), (rect(-92, -18, 7, 48) + rect(85, -18, 7, 48), "#6B4029"), ("".join(poly([(x, -18), (x + 9, -8), (x + 18, -18)]) for x in range(-108, 108, 18)), "#FFFDF4"), (curve([(-90, -30), (-84, -44), (-68, -50), (-50, -44), (-42, -30)]) + "Z", "#B8743A"), ("".join(oval(x, -40, 9, 5) for x in (-78, -66, -54)), "#D9964F"), (poly([(56, -30), (62, -30), (62, -44), (56, -44)]) + curve([(48, -62), (50, -48), (59, -42), (68, -48), (70, -62)]) + "Z", "#D9C27A"), (oval(28, -39, 10, 8) + rect(26, -50, 4, 5), "#F2D43F")]),
          path("".join(leaf(-6 + x, -34, 78 - 4 * abs(x), 3.2, x * 0.035) for x in (-6, -3, 0, 3, 6)), "#5F9A4A", 0.52, A), path(ALL(60), "#24402F", 0.6, A), path("".join(poly([(x, 66), (x + 3, 60 - h), (x + 6, 66)]) for x, h in ((q.uniform(0, 414), q.uniform(4, 16)) for _ in range(60))), "#24402F", 0.6, A, tile=420)]
write(__file__, layers, ["#131C4A", "#2F3F7F", "#5F5F9F"], [0, 0.4, 0.62], L, still=1)
