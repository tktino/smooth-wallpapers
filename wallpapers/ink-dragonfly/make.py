#!/usr/bin/env python3
"""Dragonflies hovering over the reeds. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 42, 60), 140, 50, 20)
    v = water(p, v, 118)
    r = np.random.default_rng(8)
    for cx in list(range(58, 96, 6)) + list(range(166, 210, 6)) + list(range(0, 40, 8)):
        top = int(r.integers(66, 110))
        v = put(p, v, seg(cx, 150, cx + int(r.integers(-4, 5)), top, .8), 1, .5)
        if cx % 4 == 0:
            v = put(p, v, seg(cx, top, cx, top + 13, 2.3), .95, .4)
    p.ground(v)
    for i, (col, row, t) in enumerate(((84, 58, 12), (142, 80, 8))):
        for q in range(2):
            E, L, P, x, y = local(31, 40)
            m = L(6, 15, 28, 15, 1.3) | E(31, 15, 3.5, 3)
            wings = E(23, 15 - (8 if q == 0 else 6), 3.5, 8 if q == 0 else 6) | E(23, 15 + (8 if q == 0 else 6), 3.5, 8 if q == 0 else 6) | E(16, 15 - (7 if q == 0 else 5), 3, 7 if q == 0 else 5) | E(16, 15 + (7 if q == 0 else 5), 3, 7 if q == 0 else 5)
            mv = [turns(.5, 2, q), steps("x", t, [0, 1, 2, 6, 12, 18, 18, 18, 14, 8, 3, 0]), steps("y", t, [0, 0, -1, -4, -6, -6, -5, -6, -3, -1, 0, 0])]
            ink = m | wings & grow(~wings)
            p.over(ink, wings & ~ink, col, row, mv, halo=1)
    waves(p, (128, 146))


write(__file__, 'Ink Dragonfly', 'Dragonflies hovering over the reeds.', ['dragonfly', 'reeds'], paint, 24)
