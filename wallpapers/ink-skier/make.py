#!/usr/bin/env python3
"""A skier taking the slope in long turns. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 55, 60), 176, 38, 10)
    for summit, cx, d, n in ((50, 88, .45, .16), (62, 190, .6, .18)):
        top = summit + np.abs(X - cx) * .8 + noise(cx % 9, X * 3) * 2
        v = land(p, v, top, d, n)
    slope = 66 + (X - 40) * .42
    v = land(p, v, slope, 0, .22)
    for cx in (58, 74, 92, 196, 210, 180, 30):
        base = int(66 + (cx - 40) * .42) + (26 if cx < 120 else -6)
        v = put(p, v, poly([(cx, base - 24), (cx + 8, base), (cx - 8, base)]), .95, .08)
    p.ground(v)
    for q in range(2):
        E, L, P, x, y = local(30, 32)
        lean = 2 if q == 0 else -2
        m = E(18 + lean, 5, 4, 4) | L(17 + lean, 9, 14, 18, 2.5) | L(14, 18, 20, 20, 2) | L(20, 20, 17, 25, 2) | L(3, 20, 30, 30, 1) | L(17 + lean, 11, 25, 16, 1) | L(25, 16, 22, 27, .5)
        go = [{"what": "x", "every": 12, "keys": [[0, 0], [1, snap(330)]], "ease": "line"},
              {"what": "y", "every": 12, "keys": [[0, 0], [1, snap(139)]], "ease": "line"}, turns(2, 2, q)]
        p.over(m, None, -40, 15, go, halo=1)
    weather(p, "snow", 10, 23, h=120)


write(__file__, 'Ink Skier', 'A skier taking the slope in long turns.', ['ski', 'winter'], paint, 24)
