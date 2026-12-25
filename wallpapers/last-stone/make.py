"""Writes live.json: Curling: stones glide into the rings. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 24, (0.5, 0.42)
q = random.Random(6)
def stone(x, y, c, dark, moves=(), turn=0, light="#FFFFFF"):
    m = list(moves)
    co, si = math.cos(turn), math.sin(turn)
    r = lambda l: poly([(a * co - b * si, a * si + b * co) for a, b in l])
    return art(A, (x, y), 0.5, [(oval(0, 0, 27), "#5F6878"), (oval(-1, -1.5, 25), "#8F99AA"), (oval(0, 0, 17), dark), (oval(0, -0.8, 15.6), c), (r(rounded(-4, -4, 27, 8, 4)), light)], m)
speck = "".join(oval(q.uniform(-200, 200), q.uniform(-420, 520), q.uniform(0.6, 1.5)) for _ in range(330))
glide = lambda x0, x1, y1, a, b: [move("x", 24, (0, x0), (a, x0), ((a + b) / 2, x0 + (x1 - x0) * 0.62), (b, x1), (0.96, x1), (1, x1)), move("y", 24, (0, 700), (a, 700), (a + (b - a) * 0.25, y1 + (700 - y1) * 0.56), (a + (b - a) * 0.5, y1 + (700 - y1) * 0.25), (a + (b - a) * 0.75, y1 + (700 - y1) * 0.0625), (b, y1), (1, y1), ease="line"), move("turn", 24, (0, 0), (a, 0), (b, 400), (1, 400)), move("alpha", 24, (0, 1), (0.94, 1), (0.98, 0), (1, 0))]
shades = [path(oval(5, 7, 28), "#7FA8C4", 0.4, A, (x, y), alpha=0.4) for x, y in ((-62, -40), (78, 48))]
moving = [glide(20, -14, 14, 0.02, 0.34), glide(-40, 44, -52, 0.40, 0.72)]
layers = [path(rect(-168, -800, 336, 1900), "#F2F8FC", 0.05, A), path(oval(0, 0, 152), "#2F6FC0", 0.1, A), path(oval(0, 0, 102), "#F7FBFE", 0.11, A), path(oval(0, 0, 54), "#D9343F", 0.12, A), path(oval(0, 0, 17), "#F7FBFE", 0.13, A), path(rect(-1.4, -800, 2.8, 1900) + rect(-168, -1.4, 336, 2.8) + rect(-168, -153, 336, 2.8), "#3A4A60", 0.14, A, alpha=0.75), path(rect(-168, 330, 336, 13), "#D9343F", 0.14, A), path(speck, "#FFFFFF", 0.15, A, alpha=0.6), path("".join(curve([(x, 520), (x + d * 0.5, 240), (x + d, y)]) for x, d, y in ((30, -40, 30), (-30, 70, -40), (70, 14, 60), (-70, 6, -20))), None, 0.16, A, stroke="#FFFFFF", width=9, alpha=0.35), path(rect(-190, -800, 24, 1900) + rect(166, -800, 24, 1900), "#24406B", 0.2, A), path(rect(-168, -800, 4, 1900) + rect(164, -800, 4, 1900), "#C4D8E8", 0.2, A), *shades, *[path(oval(5, 7, 28), "#7FA8C4", 0.4, A, alpha=0.4, moves=[v for v in m if v["what"] != "turn"]) for m in moving],
          *stone(-62, -40, "#F2C93F", "#C89A1F", turn=0.7), *stone(78, 48, "#E8484F", "#B02A36", turn=2.4), *stone(0, 0, "#E8484F", "#B02A36", moving[0]), *stone(0, 0, "#F2C93F", "#C89A1F", moving[1])]
write(__file__, layers, ["#24406B", "#24406B"], [0, 1], L, still=11, calm=("#E3EFF7", 0.28))
