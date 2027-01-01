#!/usr/bin/env python3
"""A telescope looking out from its dome. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 50, 150, 60)
    v = land(p, v, 116 + ((X - 128) / 52) ** 2 * 20 + noise(6, X) * 3, .6, .10)
    base = (X >= 98) & (X < 158) & (Y >= 92) & (Y < 120)
    dome = ellipse(128, 92, 32, 30) & (Y < 92)
    v = put(p, v, base, .25, .3)
    v = put(p, v, dome, .02, .65)
    v = put(p, v, dome & (np.abs(X - 128 - (92 - Y) * .35) < 5), 1, .02)
    v = put(p, v, seg(132, 74, 160, 46, 5), .9, .55)
    v = put(p, v, ellipse(160, 46, 6, 6), 1, .9)
    for cx in (106, 118, 138, 150):
        v = put(p, v, (X >= cx - 2) & (X < cx + 3) & (Y >= 100) & (Y < 108), .9, .9 if cx % 4 else .05)
    for cx in (64, 76, 184, 198):
        v = put(p, v, ellipse(cx, 126, 7, 12), .9, .2)
    p.ground(v)
    E, L, P, x, y = local(9, 15)
    sat = (np.abs(x - 7) <= 2) & (np.abs(y - 4) <= 2) | (np.abs(x - 2) <= 2) & (np.abs(y - 4) <= 1) | (np.abs(x - 12) <= 2) & (np.abs(y - 4) <= 1)
    travel(p, sat, 30, 24, -30, 290)
    blinks(p, ((78, 24), (110, 42), (182, 34), (94, 60), (176, 66), (150, 18)), 4, 1)


write(__file__, 'Ink Observatory', 'A telescope looking out from its dome.', ['observatory', 'stars'], paint, 24)
