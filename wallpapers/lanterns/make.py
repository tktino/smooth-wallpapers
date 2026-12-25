"""Writes live.json: paper lanterns that rise from a lake at dusk. Run it after changing anything here, then tools/build.py."""
import math, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *

def lamp(s, cap=True):
    """A paper lantern: ribs, warm belly, a tassel."""
    body = curve([(-18 * s, -20 * s), (0, -23 * s), (18 * s, -20 * s), (24 * s, 2 * s), (13 * s, 24 * s), (0, 25 * s), (-13 * s, 24 * s), (-24 * s, 2 * s)], True)
    heart = oval(0, 9 * s, 12 * s, 14 * s)
    ribs = "".join(curve([(x * 0.72 * s, -21 * s), (x * s, 2 * s), (x * 0.52 * s, 24 * s)]) for x in (-13, 0, 13))
    return body, heart, ribs

def lantern(x, y, s, depth, phase, every, colors):
    body, heart, ribs = lamp(s)
    m = [move("y", every, 7, -9, 7, phase=phase), move("x", every * 1.7, -5, 5, -5, phase=phase), move("turn", every * 1.3, -4, 4, -4, phase=phase)]
    beat = [move("alpha", 3.1 + phase, 0.75, 1, 0.8, 0.95, 0.75, phase=phase)]
    return glow("#FF9A4B", 62 * s, 0.06, 5, depth, (x, y), moves=m[:2] + beat, near=0.45) + [path(body, colors[0], depth, (x, y), moves=m), path(heart, colors[1], depth, (x, y), moves=m + beat, alpha=0.85), path(ribs, None, depth, (x, y), stroke=colors[2], width=1.1 * s, alpha=0.6, moves=m),
            path(rect(-13 * s, 23 * s, 26 * s, 4 * s), colors[2], depth, (x, y), moves=m)]

SMALL = [{"rows": [".xxx.", "xyyyx", "xyyyx", ".xyx."], "colors": {"x": "#D9654A", "y": "#FFC06B"}}, {"rows": [".xx.", "xyyx", "xyyx", ".xx."], "colors": {"x": "#C9566A", "y": "#FFAE6B"}}]
TINY = [{"rows": ["xy", "yx"], "colors": {"x": "#E88B5A", "y": "#FFC98A"}}]
layers = [
    {"kind": "scatter", "depth": 0, "seed": 15, "count": 50, "cell": 1.5, "colors": ["#C9C4FF", "#FFE3D0"], "every": [3, 9], "glow": [0.1, 0.7], "between": [0, 0.5]},
    {"kind": "fall", "depth": 0.1, "seed": 5, "count": 36, "cell": 1.6, "speed": [-7, -4], "sway": [3, 9], "swing": [8, 14], "sprites": TINY, "alpha": 0.75},
    path(hills(700, [40, 96, 70, 150, 84, 122, 58, 80]), "#4A2F63", 0.16, (0.2, 0.74), tile=700), path(hills(520, [20, 58, 40, 86, 34, 60]), "#33204F", 0.25, (0.6, 0.755), tile=520),
    path(rect(-2000, 0, 4000, 900), "#3A2450", 0.3, (0.5, 0.75)), path(rect(-2000, 0, 4000, 900), "#241640", 0.3, (0.5, 0.86), alpha=0.7),
    {"kind": "scatter", "depth": 0.32, "seed": 9, "count": 150, "cell": 2.5, "colors": ["#FF9A5A", "#FFC27A", "#C9566A"], "every": [2, 6], "glow": [0.0, 0.75], "between": [0.76, 0.93]},
    {"kind": "fall", "depth": 0.4, "seed": 12, "count": 18, "cell": 2.6, "speed": [-13, -8], "sway": [5, 14], "swing": [7, 12], "sprites": SMALL},
    *lantern(0.22, 0.34, 0.95, 0.45, 0.1, 11, ("#E8643C", "#FFD27A", "#8E2F3C")), *lantern(0.80, 0.44, 1.2, 0.6, 0.5, 13, ("#F07A45", "#FFE09A", "#94323A")), *lantern(0.40, 0.60, 0.7, 0.42, 0.75, 9, ("#D9573F", "#FFC56B", "#7C2A3C")), *lantern(0.10, 0.79, 1.7, 0.85, 0.3, 15, ("#F58A4B", "#FFECB0", "#A13C3C")),
    path(curve([(0, 0), (-10, -60), (-4, -130)]) + curve([(16, 0), (22, -50), (40, -104)]) + curve([(30, 0), (44, -40), (72, -74)]) + curve([(-14, 0), (-30, -44), (-52, -84)]), None, 0.9, (0.93, 1.01), stroke="#140C28", width=3.4, moves=[move("turn", 7, -2, 2.5, -2)])]
write(__file__, layers, ["#15143A", "#3A2560", "#8A4168", "#E07A56"], [0, 0.34, 0.6, 0.76], 30, still=5)
