"""Writes live.json: an endless jump and run with a small robot. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, T, G, q = 20, 5, (0.5, 0.72), random.Random(3)
LONG = 640                                                       # so far it runs in T seconds
g = Grid(160, 70)
def land(x, w, up):
    y = 12 - up
    g.box(x, y, w, 70, "d"); g.box(x, y, w, 3, "g"); g.box(x, y, w, 1, "G")
    for i in range(x, x + w):
        if (i * 7) % 5 < 2:
            g.dot(i, y + 3, "g")
        for j in range(y + 6, 70, 6):
            if (i + (j // 6) * 5) % 11 == 0:
                g.box(i, j, 3, 2, "D")
land(0, 62, 0); land(76, 34, 6); land(122, 38, 0)
roll = [move("x", T, 0, -LONG, ease="line")]
JUMPS = [(62, 76, 6), (110, 122, 0)]                              # where the ground ends and goes on
def height(p):
    """How high the robot is at a share of the run."""
    x = (p * 160) % 160
    base = 6 if 76 <= x < 110 else 0
    for a, b, up in JUMPS:
        s, e = a - 5, b + 5
        if s <= x <= e:
            f = (x - s) / (e - s)
            lo = 6 if a == 110 else 0
            return lo + (up - lo) * f + 4 * 15 * f * (1 - f)
    return base
keys = [move("y", T, *[(i / 80, -4 * height(i / 80)) for i in range(81)], ease="line")]
robot = lambda k: ["....a.....", "....x.....", ".xxxxxxxx.", ".xkkkkkkx.", ".xkeekeekx"[:10], ".xkkkkkkx.", ".xxxxxxxx.", "..yyyyyy..", "s.yyryyy.s", "s.yyyyyy.s", "..yyyyyy.."] + [["..ss..ss..", "..ss...ss.", ".kk....kk."], ["...ssss...", "...ssss...", "...kkkk..."], [".ss...ss..", ".ss....ss.", "kk.....kk."], ["...ssss...", "...ssss...", "...kkkk..."]][k]
ROBO = {"a": "#FF5F6B", "x": "#E8EEF6", "k": "#22304A", "e": "#5FF0E0", "y": "#FF9A4B", "r": "#FFE07A", "s": "#8FA0B8"}
gem = lambda w: [("." * (3 - w) + "x" * (2 * w - 1) + "." * (3 - w)) if r in (1, 2) else ("." * (3 - max(1, w - r // 2)) + "xxxxx"[: 2 * max(1, w - r // 2) - 1] + "." * (3 - max(1, w - r // 2))) for r in range(5)]
GEMS = [(20, 5), (28, 5), (36, 5), (66, 19), (72, 19), (88, 11), (96, 11), (114, 20), (120, 17), (140, 5)]
layers = [
    path(oval(0, 0, 40), "#FFF6C8", 0.02, (0.76, 0.17)), *glow("#FFF6C8", 110, 0.12, 4, 0.02, (0.76, 0.17), near=0.5),
    *[path("".join(rect(x + a, y + b, w, 10) for x, y in ((0, 0), (190, 40)) for a, b, w in ((0, 0, 90), (14, -10, 56), (30, -20, 26))), "#FFFFFF", 0.05, (0, yy), tile=380, alpha=al, moves=[move("x", e, 0, -380, ease="line")]) for yy, al, e in ((0.12, 0.9, 20), (0.34, 0.55, 20))],
    pixels(bank(160, 50, [(34, 1, 0.1), (12, 3, 0.4)], 60), {"a": "#8FC8E8", "b": "#79B4DC", "c": "#6AA4D0"}, 4, 0.1, G, (0, -210), (0.5, 0), tile=True, moves=[move("x", 20, 0, -640, ease="line")]),
    pixels(bank(120, 30, [(14, 2, 0.3), (9, 5, 0.1)], 70), {"a": "#6FD08A", "b": "#4FB07A", "c": "#3F9A70"}, 4, 0.2, G, (0, -110), (0.5, 0), tile=True, moves=[move("x", 10, 0, -480, ease="line")]),
    pixels(g.rows, {"g": "#5FC85A", "G": "#B0F07A", "d": "#A8663F", "D": "#8A4E34"}, 4, 0.5, G, (0, -48), (0.5, 0), tile=True, moves=roll)]
# The ground starts with its left edge at -320, the robot stands at -60: it is above cell 65 when a run begins.
at = lambda x: ((x - 65) % 160) / 160
layers[-1]["off"][0] = 0
for i, (x, y) in enumerate(GEMS):
    t = round(at(x), 3)
    layers.append(pixels(["..x..", ".xwx.", "xwxxx", ".xxx.", "..x.."], {"x": ("#FF5F9A", "#5FE0F0", "#FFD24B")[i % 3], "w": "#FFFFFF"}, 4, 0.55, G, (-60, -y * 4 - 14), moves=[move("x", T, (0, t * LONG), (t, 0), (t + 0.0002, LONG), (1, t * LONG)), move("scale", T, 1, 0, *[1] * 24, 0.96, 1, phase=-t) if False else move("scale", T, (0, 0), (0.02, 1), (0.96, 1), (0.995, 0), (1, 0), phase=-t), move("y", 1.25, 0, -5, 0, phase=i * 0.2)]))
    layers[-1]["moves"][0]["ease"] = "line"
    layers.append(path("".join(rect(14 * math.cos(j * 1.047) - 2, 14 * math.sin(j * 1.047) - 2, 4, 4) for j in range(6)), "#FFFFFF", 0.56, G, (-60, -y * 4 - 14), moves=[move("scale", T, 0.4, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, phase=-t, ease="line"), move("alpha", T, (0, 1), (0.08, 0), (1, 0), phase=-t, ease="line")]))
layers += frames([robot(k) for k in range(4)], ROBO, 4, 0.5, 0.6, G, (-60, 4), (0.5, 1), [move("y", T, *[(i / 80, -4 * height(i / 80 + 65 / 160)) for i in range(81)], ease="line")])
layers += [*[pixels([".xx.xx.", "xwxxxxx", "xxxxxxx", ".xxxxx.", "..xxx..", "...x..."], {"x": "#FF5F6B", "w": "#FFFFFF"}, 3.4, 0.8, (0.5, 0.94), (-60 + 30 * i, 0), moves=[move("scale", 2, 1, 1.12, 1, phase=i * 0.1)]) for i in range(3)], pixels(["..x..", ".xwx.", "xwxxx", ".xxx.", "..x.."], {"x": "#5FE0F0", "w": "#FFFFFF"}, 4, 0.8, (0.5, 0.94), (54, 0))]
write(__file__, layers, ["#4FB4E8", "#9BDCF2", "#E8F7E0"], [0, 0.45, 0.72], L, fps=30, still=1.2)
