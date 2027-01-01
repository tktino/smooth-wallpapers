#!/usr/bin/env python3
"""Paper lanterns rising over the water at night. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 5, 60, 40)
    v = land(p, v, 100 + noise(4, X) * 7, .7, .16)
    v = water(p, v, 110)
    p.ground(v)
    y, x = grid(20, 14)
    body = ellipse(7, 9, 6, 8, y, x) & (y < 15)
    cap = (np.abs(x - 7) <= 3) & (y >= 15) & (y < 18)
    flame = ellipse(7, 11, 2, 3, y, x)
    for i, (col, ph, t) in enumerate(((76, 0, 24), (100, .55, 24), (126, .2, 24), (150, .75, 24), (170, .4, 24), (114, .85, 24), (60, .65, 24), (190, .1, 24))):
        rise(p, body | cap, col, 100, 12, t, ph, .22)
    waves(p, (120, 136))


write(__file__, 'Ink Lanterns', 'Paper lanterns rising over the water at night.', ['lantern', 'festival'], paint, 24)
