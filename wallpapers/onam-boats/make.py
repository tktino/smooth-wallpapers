"""Writes live.json: Onam: long snake boats race over the backwaters. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, W_ = 24, (0.5, 0.62)
q = random.Random(4)
def palm(x, y, h, lean, s, c, p, d):
    fan = "".join(curve([(lean, -h), (lean + 34 * s * math.cos(a), -h + 26 * s * math.sin(a) - 12 * s), (lean + 62 * s * math.cos(a), -h + 48 * s * math.sin(a) + 8 * s), (lean + 30 * s * math.cos(a), -h + 24 * s * math.sin(a))], True) for a in (-2.7, -2.1, -1.0, -0.4, 0.35, 2.8)) + leaf(lean, -h, 44 * s, 6 * s, 0.25) + leaf(lean, -h, 40 * s, 6 * s, -0.3)
    return [path(ribbon([(0, 10, 5 * s), (lean * 0.3, -h * 0.5, 4 * s), (lean, -h, 3 * s)]), "#8A6A4A", d, (x, y)), path(fan, c, d, (x, y), moves=[move("x", 6, -1.5, 1.5, -1.5, phase=p)])]
def boat(y, s, hull, shirt, p, d):
    """The crew pulls together, so all paddles are one shape."""
    ride = [move("y", 1.5, 0, -2 * s, 0, phase=p), move("x", 12, -14, 14, -14, phase=p)]
    man = range(-108, 100, 17)
    skin = "".join(oval(x * s, -26 * s, 5 * s) for x in man)
    return [*art(W_, (0, y), d, [(skin, "#8A5A40"), ("".join(curve([((x - 7) * s, -4 * s), ((x - 5) * s, -18 * s), (x * s, -21 * s), ((x + 6) * s, -17 * s), ((x + 8) * s, -4 * s)]) + "Z" for x in man), shirt)], ride), path("".join(poly([((x + 4) * s, -16 * s), ((x + 7) * s, -16 * s), ((x + 15) * s, 14 * s), ((x + 8) * s, 14 * s)]) for x in man), "#F2D08A", d, W_, (0, y), moves=[*ride[:1], move("x", 1.5, -6 * s, 6 * s, -6 * s, phase=p + 0.2)]), *art(W_, (0, y), d + 0.01, [(curve([(-196 * s, -78 * s), (-184 * s, -40 * s), (-150 * s, -10 * s), (-60 * s, 0), (60 * s, 0), (140 * s, -8 * s), (164 * s, -20 * s), (150 * s, 8 * s), (60 * s, 16 * s), (-70 * s, 16 * s), (-166 * s, 4 * s), (-196 * s, -32 * s)], True), hull), ("".join(oval(x * s, (4 + 4 * abs(x) / 160 * -1) * s, 3 * s) for x in range(-140, 141, 20)) + oval(-194 * s, -80 * s, 6 * s), "#F2C04B")], ride)]
layers = [*sun((0.72, 0.18), 34, "#FFF9D8", "#FFF0A8", 3.6), *clouds([(0.10, 440, 1), (0.26, 520, -1)], "#FFFFFF", L, 0.8), path(hills(480, [60, 104, 74, 120]), "#8FC4A0", 0.06, (0.2, 0.52), tile=480), path(hills(400, [34, 50, 30, 56]), "#4F9A5F", 0.1, (0.6, 0.54), tile=400), *palm(0.10, 0.55, 150, 24, 1.0, "#3F8A4A", 0, 0.12), *palm(0.30, 0.545, 104, -14, 0.8, "#5FA858", 0.4, 0.11), *palm(0.90, 0.55, 168, -30, 1.1, "#3F8A4A", 0.6, 0.12), *palm(0.70, 0.545, 96, 12, 0.75, "#5FA858", 0.2, 0.11), path(ALL(0), "#2F9AA0", 0.2, (0.5, 0.54)), *[path("".join(rect(q.uniform(0, 330), y, q.uniform(24, 60), 2.4) for y in range(12 + 11 * k, 420, 24)), "#8FE0D8", 0.21, (0, 0.54), tile=400, alpha=0.7, moves=[move("x", 24, 0, w * 400, ease="line")]) for k, w in ((0, 2), (1, 3))],
          *boat(-10, 0.62, "#5A2F24", "#FFFFFF", 0.3, 0.3), *boat(66, 0.8, "#3A1F1A", "#F2C04B", 0.6, 0.4), *boat(160, 1.0, "#2A1614", "#E8485A", 0, 0.5), path(ALL(-56), "#C98F5A", 0.68, (0.5, 0.95)), path(rect(-2000, -56, 4000, 5), "#E8BA82", 0.68, (0.5, 0.95)), *art((0.5, 0.95), (0, 0), 0.7, [(oval(0, 0, 150, 40), "#F2A02F"), (oval(0, 0, 126, 33), "#FFFFFF"), (oval(0, 0, 104, 27), "#D9303F"), (oval(0, 0, 80, 20), "#FFD84F"), (oval(0, 0, 54, 13), "#8A3FA8"), (oval(0, 0, 26, 6.4), "#FFF3C4"), ("".join(oval(138 * math.cos(a), 36.5 * math.sin(a), 6, 3.4) + oval(92 * math.cos(a), 23.5 * math.sin(a), 5, 2.6) for a in [i * 0.2618 for i in range(24)]), "#FF7A3F")])]
write(__file__, layers, ["#6FC4E8", "#C4EAE4", "#FFF3C4"], [0, 0.35, 0.54], L, still=1)
