"""Writes live.json: Road cycling from above: the bunch rolls through the fields. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

L, A = 12, (0.5, 0.5)
q = random.Random(12)
TALL = 480
roll = [move("y", 4, 0, TALL, ease="line")]
far = [move("y", 4, 0, TALL, ease="line")]
strip = lambda d: "".join(shifted(d, 0, TALL * k) for k in (-1, 0, 1))
def riders(l, p):
    """Riders of one jersey, seen from right above. They drift a little inside the bunch."""
    m = [move("x", 6, -4, 4, -4, phase=p), move("y", 4, -6, 6, -6, phase=p)]
    a = lambda f: "".join(f(x, y) for x, y in l)
    c, trim, hat = JERSEY[int(p * 5 + 0.5) % 5]
    return art(A, (0, 0), 0.5, [(a(lambda x, y: oval(x + 8, y + 8, 15, 26)), "#4F5566"), (a(lambda x, y: rect(x - 1.6, y - 38, 3.2, 78)), "#14161F"), (a(lambda x, y: ribbon([(x - 13, y - 26, 1.8), (x, y - 29, 1.8), (x + 13, y - 26, 1.8)])), "#2A2D3A"), (a(lambda x, y: ribbon([(x - 10, y - 2, 4), (x - 15, y - 14, 3.2), (x - 11, y - 26, 2.6)]) + ribbon([(x + 10, y - 2, 4), (x + 15, y - 14, 3.2), (x + 11, y - 26, 2.6)])), "#D9A27F"), (a(lambda x, y: curve([(x - 13, y - 6), (x, y - 11), (x + 13, y - 6), (x + 10, y + 12), (x + 9, y + 26), (x, y + 30), (x - 9, y + 26), (x - 10, y + 12)], True)), c), (a(lambda x, y: poly([(x - 11, y + 4), (x + 11, y + 4), (x + 10, y + 11), (x - 10, y + 11)])), trim), (a(lambda x, y: oval(x, y - 14, 8, 10.5)), hat), (a(lambda x, y: "".join(ribbon([(x + k, y - 21, 0.5), (x + k * 1.2, y - 14, 1.1), (x + k, y - 7, 0.5)]) for k in (-3.6, 0, 3.6))), "#2A2D3A")], m)
JERSEY = [("#F2C93F", "#FFFFFF", "#FFFFFF"), ("#E8404A", "#FFD8D8", "#F2F2F2"), ("#3F7FE0", "#CFE0FF", "#CFE0FF"), ("#2FA878", "#D0F2E0", "#FFE07A"), ("#F28AB0", "#FFFFFF", "#8A3F9A")]
B = [[(0, -150)], [(-34, -78), (36, 60), (-6, 176)], [(30, -92), (-44, 40), (40, 190)], [(-4, -24), (-38, 144), (4, 268)], [(38, -14), (0, 78), (-44, 236)]]
rows = lambda x0, x1, y, h, step, r: "".join(oval(x, v, r) for x in range(x0, x1, step) for v in range(y, y + h, step))
trees = [(x + q.uniform(-6, 6), y, q.uniform(13, 19)) for x in (-108, 108) for y in range(20, TALL, 80)]
layers = [path(strip(rect(-2000, 0, 4000, 160)), "#E3C95F", 0.02, (0.5, 0), moves=far), path(strip(rect(-2000, 160, 4000, 120)), "#8FC05F", 0.02, (0.5, 0), moves=far), path(strip(rect(-2000, 280, 4000, 200)), "#A88FD0", 0.02, (0.5, 0), moves=far), path(strip("".join(rect(x, 0, 6, 160) for x in range(-300, 300, 20))), "#CFB34A", 0.03, (0.5, 0), moves=far), path(strip("".join(rect(x, 280, 9, 200) for x in range(-300, 300, 18))), "#8A6FBE", 0.03, (0.5, 0), moves=far), path(strip(rows(-298, 300, 172, 100, 22, 5)), "#F7E9A0", 0.03, (0.5, 0), moves=far),
          path(rect(-92, -20, 184, 1400), "#7FB05A", 0.05, (0.5, 0)), path(rect(-78, -20, 156, 1400), "#747B8C", 0.06, (0.5, 0)), path(rect(-72, -20, 3, 1400) + rect(69, -20, 3, 1400), "#FFFFFF", 0.07, (0.5, 0)), path(strip("".join(rect(-2, y, 4, 34) for y in range(0, TALL, 80))), "#FFFFFF", 0.07, (0.5, 0), moves=roll), *[l for k in range(5) for l in riders(B[k], k / 5)], path(strip("".join(oval(x + 8, y + 10, r) for x, y, r in trees)), "#5F8A48", 0.6, (0.5, 0), alpha=0.6, moves=roll), path(strip("".join(oval(x, y, r) for x, y, r in trees)), "#3F8A50", 0.7, (0.5, 0), moves=roll), path(strip("".join(oval(x - 4, y - 5, r * 0.55) for x, y, r in trees)), "#62AA62", 0.71, (0.5, 0), moves=roll)]
write(__file__, layers, ["#9AC468", "#9AC468"], [0, 1], L, still=1, calm=("#3F6B48", 0.27))
