#!/usr/bin/env python3
"""A deer standing still in the morning mist. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 33, 60), 170, 48, 16)
    for cx in (14, 36, 60, 196, 220, 244):
        v = put(p, v, (np.abs(X - cx) < 3 + cx % 3) & (Y > 16), .75, .13)
    for row, tone in ((96, .04), (108, .06)):
        v = np.where((Y > row) & (Y < row + 5) & (np.sin(X * 6.283 * 3 / W + row) > -.2), tone, v)
    v = land(p, v, 120 + noise(6, X) * 4, .2, .06)
    legs = seg(112, 110, 110, 128, 2) | seg(120, 110, 122, 128, 2) | seg(142, 110, 140, 128, 2) | seg(149, 106, 153, 128, 2)
    body = ellipse(132, 100, 22, 12) | seg(116, 98, 106, 76, 5)
    v = put(p, v, legs | body | ellipse(154, 97, 3, 4), 1, .55)
    v = grass(v, p, 124)
    p.ground(v)
    for q in range(8):
        E, L, P, x, y = local(40, 42)
        d = (0, 0, 0, 1, 2, 1, 0, 0)[q]
        m = E(22, 26 + d, 7, 5) | E(16, 29 + d, 5, 3) | P([(25, 22 + d), (33, 17 + d), (28, 25 + d)])
        for ax, ay, bx, by in ((22, 22, 18, 8), (19, 13, 12, 8), (18, 8, 22, 3), (25, 22, 32, 8), (30, 12, 38, 9), (32, 8, 29, 2)):
            m |= L(ax, ay + d, bx, by, 1)
        thing(p, m, 85, 49, 1.0, turns(6, 8, q))
    blinks(p, ((76, 60), (180, 80), (88, 110)), 6, 1)


write(__file__, 'Ink Deer', 'A deer standing still in the morning mist.', ['deer', 'forest'], paint, 24)
