#!/usr/bin/env python3
"""A rower crossing a misty lake. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 15, 50), 154, 44, 12)
    v = land(p, v, 66 + noise(11, X) * 14, .22, .07)
    v = land(p, v, 84 + noise(12, X) * 7, .5, .13)
    v = water(p, v, 94)
    for cx, h in ((20, 30), (32, 22), (226, 34), (238, 24), (70, 14)):
        v = put(p, v, poly([(cx, 96 - h), (cx + 8, 96), (cx - 8, 96)]), .85, .2)
    v = np.where((Y >= 82) & (Y < 94) & (np.sin(Y * 1.4 + X * 2 * np.pi * 3 / W) > .3), .03, v)
    p.ground(v)
    for q in range(8):
        y, x = grid(36, 66)
        hull = poly([(2, 20), (64, 20), (52, 30), (14, 30)], y, x)
        a = q / 8 * 2 * np.pi
        man = ellipse(32 + 3 * np.sin(a), 6, 3.5, 4, y, x) | seg(32 + 3 * np.sin(a), 10, 33, 20, 3, y, x)
        oar = seg(30 + 3 * np.sin(a), 14, 33 + 16 * np.cos(a), 30 + 4 * np.sin(a), .8, y, x)
        x_ = {"what": "x", "every": 48, "keys": [[0, 0], [1, snap(360)]], "ease": "line"}
        m = hull | man | oar
        p.over(m, None, -82, 88, [x_, turns(3, 8, q)], depth=.7, halo=1)
    waves(p, (116, 132, 148))


write(__file__, 'Ink Rowing', 'A rower crossing a misty lake.', ['lake', 'boat'], paint, 48)
