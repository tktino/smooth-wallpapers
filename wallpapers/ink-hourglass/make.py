#!/usr/bin/env python3
"""Sand running through a glass. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 9, 50, 40, .12)
    v = np.where(Y >= 132, .6 if not p.night else .14, v)
    v = np.where((Y >= 132) & (Y < 133.5), 1, v)
    glass = poly([(104, 36), (152, 36), (150, 62), (131, 84), (150, 106), (152, 128), (104, 128), (106, 106), (125, 84), (106, 62)])
    v = put(p, v, glass, 0.0, .0)
    top = glass & (Y >= 58) & (Y < 83)
    heap = poly([(110, 128), (128, 104), (146, 128)]) & glass
    v = np.where(top | heap, .6 if not p.night else .7, v)
    for a in (28, 128):
        v = put(p, v, (X >= 96) & (X < 161) & (Y >= a) & (Y < a + 8), .95, .4)
    for a in (99, 156):
        v = put(p, v, (X >= a) & (X < a + 3) & (Y >= 36) & (Y < 128), .6, .3)
    p.ground(v)
    for q in range(6):
        y, x = grid(24, 7)
        m = (x == 3) & ((y - q) % 6 < 3) | ((x == 2) | (x == 4)) & ((y - q * 2) % 12 == 0)
        p.over(m, None, 125, 83, turns(1, 6, q))
    blinks(p, ((82, 50), (176, 66), (74, 98), (184, 108)), 6, 1)


write(__file__, 'Ink Hourglass', 'Sand running through a glass.', ['time', 'still life'], paint, 24)
