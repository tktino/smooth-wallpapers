"""Writes live.json: jellyfish that breathe, far below the surface. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

def jelly(x, y, s, depth, every, phase, ink, light, core):
    """A bell that opens and closes, with arms that follow it."""
    rise = [move("y", every * 4, 26, -34, 26, phase=phase), move("x", every * 6.3, -14, 14, -14, phase=phase), move("turn", every * 5, -7, 8, -7, phase=phase)]
    pulse = move("scale", every, (0, 1), (0.3, 0.9), (0.42, 0.89), (1, 1), phase=phase)
    m = rise + [pulse]
    bell = [(-40, 8), (-43, -8), (-33, -32), (0, -46), (33, -32), (43, -8), (40, 8), (27, 3), (14, 10), (0, 4), (-14, 10), (-27, 3)]
    z = lambda l: [(a * s, b * s) for a, b in l]
    r = random.Random(int(s * 100))
    arms = []
    for k in range(3):
        d = "".join(curve(z([(a, 4), (a + r.uniform(-9, 9), 34), (a * 0.8 + r.uniform(-14, 14), 74), (a * 0.7 + r.uniform(-18, 18), 116 + 26 * r.random())])) for a in range(-30 + k * 7, 34, 20))
        arms.append(path(d, None, depth, (x, y), stroke=light if k else ink, width=(1.1 + 0.3 * k) * s, alpha=0.45 + 0.12 * k, moves=m + [move("turn", every * 1.7, -4 - k, 4 + k, -4 - k, phase=phase + k * 0.23)]))
    frill = path("".join(curve(z([(a, 2), (a - 7, 24), (a + 5, 46), (a - 4, 70), (a + 2, 80), (a + 7, 68), (a + 10, 44), (a + 5, 22), (a + 9, 2)]), True) for a in (-17, -3, 11)), light, depth, (x, y), alpha=0.5, moves=m + [move("turn", every * 1.4, 3, -3, 3, phase=phase)])
    return glow(ink, 92 * s, 0.05, 5, depth, (x, y), (0, -10 * s), rise[:2], near=0.35) + arms + [frill, path(curve(z(bell), True), ink, depth, (x, y), alpha=0.72, moves=m), path(curve(z([(-31, -8), (-24, -28), (0, -38), (24, -28), (31, -8), (0, -2)]), True), light, depth, (x, y), alpha=0.4, moves=m),
            path("".join(oval(a * s, b * s, 6.5 * s, 8 * s) for a, b in ((-10, -18), (10, -18), (-5, -26), (6, -27))), core, depth, (x, y), alpha=0.75, moves=m), path(curve(z([(-27, -20), (-17, -33), (-4, -39)])), None, depth, (x, y), stroke="#FFFFFF", width=2.4 * s, alpha=0.6, moves=m)]
BUBBLE = [{"rows": [".xx.", "x..x", "x..x", ".xx."], "colors": {"x": "#9FE3F2"}}, {"rows": [".x.", "x.x", ".x."], "colors": {"x": "#7CC9E8"}}]
def shaft(x, wide, turn, every, a):
    return path(poly([(-wide * 0.3, -60), (wide * 0.3, -60), (wide * 1.6, 900), (-wide * 1.6, 900)]), "#8FE0F0", 0.05, (x, 0), alpha=a, moves=[move("turn", every, turn - 3, turn + 3, turn - 3), move("alpha", every * 0.7, 0.5, 1, 0.5)])
r = random.Random(3)
weed = lambda x, tall, w_: curve([(x - w_, 40), (x - w_ - 8, -tall * 0.3), (x + 7, -tall * 0.62), (x, -tall), (x + 13, -tall * 0.6), (x + w_ * 0.4, -tall * 0.28), (x + w_, 40)], True)
layers = [
    shaft(0.2, 26, 12, 19, 0.10), shaft(0.42, 44, 5, 23, 0.09), shaft(0.72, 30, -8, 17, 0.10),
    {"kind": "scatter", "depth": 0.1, "seed": 2, "count": 90, "cell": 1.5, "colors": ["#6FC7E0", "#B8F0F2"], "every": [4, 11], "glow": [0, 0.7]},
    *jelly(0.80, 0.24, 0.42, 0.15, 4.6, 0.6, "#5C7FE0", "#A9C4FF", "#E3EBFF"), *jelly(0.20, 0.60, 0.58, 0.3, 5.2, 0.25, "#8A6BE8", "#C9B4FF", "#F2E8FF"),
    {"kind": "fall", "depth": 0.45, "seed": 6, "count": 16, "cell": 1.5, "speed": [-26, -14], "sway": [2, 7], "swing": [2, 5], "sprites": BUBBLE, "alpha": 0.7},
    *jelly(0.60, 0.44, 1.12, 0.7, 6.0, 0.0, "#F0679E", "#FFB8D2", "#FFF0D8"),
    path("".join(weed(x, r.uniform(60, 170), 7) for x in (14, 40, 58, 300, 330, 352, 470, 500)), "#062638", 0.8, (0, 1), tile=560, moves=[move("x", 8, -4, 4, -4)]), path(hills(560, [22, 46, 14, 30, 10, 40]), "#041C2C", 0.82, (0, 1), tile=560),
    {"kind": "fall", "depth": 0.92, "seed": 16, "count": 7, "cell": 3, "speed": [-44, -26], "sway": [3, 10], "swing": [2, 5], "sprites": BUBBLE, "alpha": 0.6}]
write(__file__, layers, ["#1F8FB0", "#0F5A8C", "#0A2F62", "#051A38"], [0, 0.28, 0.65, 1], 30, still=1)
