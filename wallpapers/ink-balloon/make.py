#!/usr/bin/env python3
"""A balloon crossing the hills on a still morning. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p), 174, 40, 11)
    v = land(p, v, 108 + noise(3, X) * 9, .34, .10)
    v = land(p, v, 128 + noise(7, X) * 6, .08, .04)
    for cx in (72, 80, 166, 178, 188, 96):
        h = 10 + cx % 7
        v = put(p, v, poly([(cx, 132 - h), (cx + 5, 132), (cx - 5, 132)]), .85, .25)
    p.ground(v)
    drift(p, "clouds", 30)
    y, x = grid(62, 44)
    bag = ellipse(22, 21, 20, 20, y, x) | poly([(4, 30), (40, 30), (27, 46), (17, 46)], y, x)
    basket = (np.abs(x - 22) <= 6) & (y >= 52) & (y < 61)
    ropes = seg(17, 46, 17, 52, .5, y, x) | seg(27, 46, 27, 52, .5, y, x)
    stripes = bag & ((np.abs(x - 22) < 4) | (np.abs(np.abs(x - 22) - 12) < 3))
    m = bag | basket | ropes
    edge = m & grow(~m)
    p.over(edge | stripes | basket | ropes, m & ~(edge | stripes | basket | ropes), 106, 30, [steps("y", 12, [0, -1, -2, -3, -4, -4, -3, -2, -1, 0, 1, 1]), steps("x", 24, [0, 1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1])], halo=1)


write(__file__, 'Ink Balloon', 'A balloon crossing the hills on a still morning.', ['balloon', 'sky'], paint, 24)
