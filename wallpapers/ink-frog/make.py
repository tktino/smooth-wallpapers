#!/usr/bin/env python3
"""A frog on a lily pad, waiting for something to fly by. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 36, 60), 158, 44, 14)
    v = water(p, v, 88)
    pad = ellipse(126, 122, 40, 11) & ~poly([(126, 122), (172, 112), (170, 126)])
    v = put(p, v, pad, .6, .25)
    for cx, cy, r in ((68, 142, 18), (190, 138, 16), (66, 102, 10)):
        v = put(p, v, ellipse(cx, cy, r, r * .3), .75, .2)
    for cx, top in ((188, 66), (196, 80), (60, 70)):
        v = put(p, v, seg(cx, 118, cx, top, .7) | seg(cx, top, cx, top + 12, 2.2), 1, .5)
    p.ground(v)
    for q in range(8):
        E, L, P, x, y = local(34, 44)
        puff = (0, 0, 1, 2, 2, 1, 0, 0)[q]
        m = E(22, 22, 14, 10) | E(14, 11, 6, 6) | E(30, 11, 6, 6) | E(8, 29, 8, 4) | E(36, 29, 8, 4)
        belly = E(22, 25, 8 + puff, 5 + puff)
        eyes = E(14, 10, 3.5, 3.5) | E(30, 10, 3.5, 3.5)
        ink = (m & ~eyes & ~belly) | E(14, 10, 1.6, 1.6) | E(30, 10, 1.6, 1.6) | belly & grow(~belly) | L(15, 19, 29, 19, .6) & ~belly
        p.over(ink, (m | belly) & ~ink, 104, 90, turns(6, 8, q), halo=1)
    E, L, P, x, y = local(7, 9)
    orbit(p, E(4, 4, 2, 1.5) | E(2, 2, 2, 1) | E(6, 2, 2, 1), 128, 60, 40, 16, 8)
    waves(p, (100, 154))


write(__file__, 'Ink Frog', 'A frog on a lily pad, waiting for something to fly by.', ['frog', 'pond'], paint, 24)
