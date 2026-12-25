"""Writes live.json: Tu BiShvat: the almond trees wake up first. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, H = 24, (0.5, 0.72)
q = random.Random(12)
twig = [((-190, -120), (-120, -150), (-60, -190), (10, -204), (70, -250)), ((-90, -168), (-70, -230), (-20, -280), (0, -340)), ((-20, -200), (40, -170), (90, -150), (150, -160)), ((-120, -150), (-110, -90), (-80, -50))]
spots = [(x + q.uniform(-10, 10), y + q.uniform(-14, 14), q.uniform(13, 21), q.uniform(0, 6)) for t in twig for (a, b), (c, d) in zip(t[1:] if t is twig[0] else t, (t[1:] if t is twig[0] else t)[1:]) for f in (0.15, 0.4, 0.65, 0.95) for x, y in [(a + (c - a) * f, b + (d - b) * f)]]
wood = lambda w: [path("".join(curve(t) for t in twig), None, 0.6, (0.5, 0.62), stroke=c, width=v, moves=[move("turn", 8, -0.8, 0.8, -0.8)]) for c, v in (("#6B4A40", w), ("#8A6254", w * 0.45))]
M_ = [move("turn", 8, -0.8, 0.8, -0.8)]
layers = [*sun((0.78, 0.16), 30, "#FFF9E0", "#FFF0B8", 3.6), *clouds([(0.10, 440, 1), (0.30, 520, -1)], "#FFFFFF", L, 0.7), path(hills(540, [50, 100, 64, 116]), "#B8D0C8", 0.06, (0.3, 0.70), tile=540), path(hills(460, [26, 50, 30, 60]), "#9AC49A", 0.12, (0.1, 0.74), tile=460),
          *[path("".join(rect(x - 1.5, 0, 3, 18) for x in range(20 + 10 * j, 420, 46)), "#8A6254", 0.15 + j * 0.05, (0, 0.735 + j * 0.05), tile=414) for j in range(2)], *[path("".join(oval(x, -4, 13, 12) + oval(x - 8, 2, 9, 8) + oval(x + 8, 2, 9, 8) for x in range(20 + 10 * j, 420, 46)), c, 0.15 + j * 0.05, (0, 0.735 + j * 0.05), tile=414) for j, c in enumerate(("#F7DCE6", "#FBE8EE"))], path(ALL(40), "#7FB87A", 0.3, H), path("".join(poly([(x, y), (x + 2.4, y - 15), (x + 5, y)]) for x, y in ((q.uniform(0, 414), q.uniform(52, 260)) for _ in range(90))), "#6AA568", 0.32, H, tile=420), *[path("".join(oval(x, y, 3.6) for x, y in ((q.uniform(0, 420), q.uniform(48, 250)) for _ in range(16))), c, 0.33, H, tile=420) for c in ("#E8485A", "#FFFFFF")],
          *art((0.22, 0.84), (0, 0), 0.4, [(curve([(-3, 26), (0, 0), (2, -30)]) + "L5 -30L6 26Z", "#8A6254")]), path(leaf(3, -26, 26, 7, -0.7) + leaf(3, -16, 24, 7, 0.8) + leaf(3, -30, 24, 6, 0.15), "#5FA85A", 0.41, (0.22, 0.84), moves=[move("turn", 4, -4, 4, -4)]), path(curve([(-26, 34), (-14, 18), (6, 14), (24, 20), (34, 34)]) + "Z", "#7A5444", 0.42, (0.22, 0.84)),
          *wood(9), path("".join(bloom(x, y, s, 5, 0.6, 0.44, t) for x, y, s, t in spots), "#F7C4D4", 0.61, (0.5, 0.62), moves=M_), path("".join(bloom(x, y, s * 0.92, 5, 0.58, 0.36, t) for x, y, s, t in spots), "#FFF4F6", 0.61, (0.5, 0.62), moves=M_), path("".join(oval(x, y, s * 0.24) for x, y, s, t in spots), "#E0708F", 0.62, (0.5, 0.62), moves=M_), path("".join(oval(x + s * 0.3 * math.sin(a), y + s * 0.3 * math.cos(a), 1.2) for x, y, s, t in spots for a in (0, 1.26, 2.5, 3.8, 5)), "#F2C04B", 0.62, (0.5, 0.62), moves=M_),
          *falling(26, (20, 34), [[(oval(0, 0, 4, 2.6), "#FFF4F6")], [(oval(0, 0, 2.8, 4), "#F7C4D4")]], L, 3, 8, (6, 16), (4, 6), 0.8)]
write(__file__, layers, ["#8FCBEA", "#CFE8EE", "#F7EFD9"], [0, 0.45, 0.72], L, still=1)
