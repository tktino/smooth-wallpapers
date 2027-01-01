#!/usr/bin/env python3
"""A little car on the long road through the mountains. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 54, 80), 128, 58, 18)
    for summit, cx, sl, d, n in ((60, 70, .6, .35, .10), (52, 196, .7, .5, .14), (84, 132, .4, .14, .06)):
        top = summit + np.abs(X - cx) * sl + noise(cx % 5, X * 3) * 3
        v = land(p, v, top, d, n)
        v = np.where((Y >= top) & (Y < summit + 16 + noise(4, X * 6) * 3), 0 if not p.night else .8, v)
    v = land(p, v, 108 + noise(2, X) * 3, .1, .05)
    road = (Y >= 128) & (Y < 148)
    v = put(p, v, road, .85, .2)
    v = np.where((np.abs(Y - 138) < 1) & (X % 16 < 8), 0 if not p.night else .9, v)
    for cx in range(6, 256, 22):
        v = put(p, v, poly([(cx, 102 + cx % 13), (cx + 6, 126), (cx - 6, 126)]), .95, .22)
        v = put(p, v, seg(cx + 11, 150, cx + 11, 160, 1), 1, .5)
    p.ground(v)
    for q in range(2):
        E, L, P, x, y = local(34, 60)
        body = P([(4, 26), (6, 18), (16, 16), (22, 6), (42, 6), (50, 16), (56, 19), (56, 26)])
        wins = P([(22, 15), (26, 9), (32, 9), (32, 15)]) | P([(35, 15), (35, 9), (41, 9), (46, 15)])
        wheels = E(16, 27, 6, 6) | E(44, 27, 6, 6)
        hubs = E(16, 27, 2, 2) | E(44, 27, 2, 2)
        m = body | wheels | E(30, 4, 10, 3)
        go = {"what": "x", "every": 24, "keys": [[0, 0], [1, snap(380)]], "ease": "line"}
        p.over(m & ~wins & ~hubs, wins | hubs, -90, 106, [go, steps("y", 1, [0, -1] if q == 0 else [0, -1]), turns(.5, 2, q)], halo=1)
    drift(p, "birds", 28, 24, 19)


write(__file__, 'Ink Road', 'A little car on the long road through the mountains.', ['road', 'car'], paint, 24)
