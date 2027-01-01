#!/usr/bin/env python3
"""A big wheel turning above the fairground. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 44, 70), 76, 32, 9)
    v = land(p, v, 138, .22, .07)
    for cx, w in ((62, 22), (196, 24), (226, 18), (30, 20)):
        v = put(p, v, poly([(cx - w / 2, 124), (cx, 108), (cx + w / 2, 124)]), .85, .35)
        v = put(p, v, (np.abs(X - cx) <= w / 2 - 2) & (Y >= 124) & (Y < 138), .08, .12)
    v = put(p, v, seg(128, 78, 98, 140, 2) | seg(128, 78, 158, 140, 2), 1, .6)
    p.ground(v)
    for q in range(8):
        E, L, P, x, y = local(112, 112)
        m = E(56, 56, 50, 50) & ~E(56, 56, 47.5, 47.5) | E(56, 56, 38, 38) & ~E(56, 56, 36.5, 36.5) | E(56, 56, 5, 5)
        for k in range(12):
            a = k * .5236 + q / 8 * .5236
            m |= L(56, 56, 56 + 49 * np.cos(a), 56 + 49 * np.sin(a), .6)
        p.over(m, None, 72, 22, turns(3, 8, q), halo=0)
    E, L, P, x, y = local(13, 13)
    car = (np.abs(x - 6) <= 5) & (y >= 4) & (y < 11) | P([(0, 5), (6, 0), (12, 5)])
    for k in range(8):
        orbit(p, car, 128, 82, 49, 49, 48, k / 8, fill=1.0, n=96, keep=(np.abs(x - 6) <= 2) & (y >= 6) & (y < 9))


write(__file__, 'Ink Wheel', 'A big wheel turning above the fairground.', ['fair', 'wheel'], paint, 48)
