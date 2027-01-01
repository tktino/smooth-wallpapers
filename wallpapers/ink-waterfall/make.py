#!/usr/bin/env python3
"""Water falling between two cliffs into a pool. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 7)
    left = (X < 112 + noise(3, Y * 2) * 5) & (Y >= 42 + noise(4, X) * 7)
    right = (X > 144 + noise(5, Y * 2) * 5) & (Y >= 54 + noise(6, X) * 7)
    for m, d, n in ((left, .55, .16), (right, .72, .10)):
        v = put(p, v, m, d, n)
        v = np.where(m & (np.sin(X * .45 + noise(8, Y * 3) * 5) > .8), .95 if not p.night else .4, v)
    fall = (X >= 110) & (X <= 146) & (Y >= 58) & ~left & ~right
    v = np.where(fall, .02, v)
    v = water(p, v, 122)
    for cx in (74, 190, 100):
        v = put(p, v, ellipse(cx, 132, 13, 7) & (Y < 134), .8, .3)
    p.ground(v)
    for q in range(8):
        y, x = grid(66, 34)
        m = ((y - q * 2 + (x * 7 % 13)) % 16 < 7) & (x % 5 < 2)
        p.over(m, None, 111, 58, turns(1, 8, q), depth=.6)
    masks = []
    for q in range(4):
        y, x = grid(16, 56)
        m = np.zeros(y.shape, bool)
        for i in range(9):
            m |= ellipse(6 + i * 5.5, 9 + 2 * np.sin(i * 2 + q * 1.57), 4, 4, y, x)
        masks.append(m & dither(np.full(y.shape, .5)))
    frames(p, masks, 100, 114, 1, .5)
    waves(p, (136, 148))


write(__file__, 'Ink Falls', 'Water falling between two cliffs into a pool.', ['waterfall', 'cliffs'], paint, 24)
