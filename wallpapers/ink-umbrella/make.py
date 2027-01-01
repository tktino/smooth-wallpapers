#!/usr/bin/env python3
"""Somebody walking home under an umbrella. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 46, 0, 70, .14)
    for cx, top in ((10, 56), (44, 70), (180, 62), (214, 48)):
        v = put(p, v, (X >= cx) & (X < cx + 30) & (Y >= top) & (Y < 122), .4, .09)
        for wy in range(top + 6, 112, 12):
            for wx in (cx + 5, cx + 18):
                v = put(p, v, (X >= wx) & (X < wx + 6) & (Y >= wy) & (Y < wy + 7), .05, .6 if (wx * wy) % 7 == 0 else .03)
    v = land(p, v, 122, .2, .05)
    v = put(p, v, seg(158, 122, 158, 56, 1.5) | seg(158, 58, 150, 56, 1.5), 1, .55)
    v = put(p, v, ellipse(148, 60, 4.5, 4), 0, 1)
    for cx, cy in ((90, 140), (160, 150), (120, 158)):
        v = np.where(ellipse(cx, cy, 16, 2.5), 0 if not p.night else .4, v)
    p.ground(v)
    for q in range(4):
        E, L, P, x, y = local(60, 46)
        s = (7, 2, -7, -2)[q]
        top = E(23, 18, 21, 16) & (y < 19)
        for k in range(4):
            top &= ~E(7 + k * 11, 20, 5, 3)
        m = top | L(23, 18, 23, 34, .6) | E(21, 29, 5, 5) | P([(15, 33), (28, 33), (31, 47), (13, 47)]) | L(19, 46, 19 - s, 58, 2) | L(24, 46, 24 + s, 58, 2)
        go = {"what": "x", "every": 24, "keys": [[0, 0], [1, snap(380)]], "ease": "line"}
        p.over(m, None, -90, 86, [turns(1, 4, q), go], halo=1)
    weather(p, "rain", 13, 9)


write(__file__, 'Ink Umbrella', 'Somebody walking home under an umbrella.', ['rain', 'walk'], paint, 24)
