#!/usr/bin/env python3
"""A candle on a desk with a stack of books. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = .16 + .3 * np.clip(np.hypot(X - 116, Y - 62) / 110, 0, 1) if not p.night else .22 * np.clip(1 - np.hypot(X - 116, Y - 62) / 52, 0, 1)
    v = put(p, v, Y >= 118, .55, .10)
    for a, w0, w1, d in ((108, 140, 188, .8), (98, 144, 184, .2), (89, 138, 180, .55)):
        v = put(p, v, (X >= w0) & (X < w1) & (Y >= a) & (Y < a + 10), d, d * .4)
        v = put(p, v, (X >= w0 + 5) & (X < w1 - 3) & (Y >= a + 3) & (Y < a + 7), .02, .6)
    v = put(p, v, ellipse(116, 118, 22, 5), .3, .35)
    v = put(p, v, (X >= 108) & (X < 124) & (Y >= 82) & (Y < 117), .03, .65)
    v = put(p, v, ellipse(108, 90, 2.5, 7) | ellipse(123, 86, 2.5, 5), .03, .65)
    v = np.where(seg(116, 82, 116, 76, .7), 1 if not p.night else .5, v)
    v = put(p, v, ellipse(76, 112, 9, 8) & (Y < 118), .7, .3)
    v = put(p, v, seg(76, 104, 70, 78, 1) | seg(76, 104, 84, 82, 1) | ellipse(70, 76, 4, 6) | ellipse(85, 80, 4, 5), .9, .4)
    p.ground(v)
    masks = []
    for q in range(8):
        y, x = grid(30, 20)
        lean = (0, 1, 2, 1, 0, -1, -1, 0)[q]
        flame = poly([(10 + lean * 1.6, 2 + q % 3), (15, 17), (14, 24), (10, 27), (6, 24), (5, 17)], y, x)
        masks.append(flame & ~ellipse(10, 22, 2, 4, y, x))
    frames(p, masks, 106, 48, 2, .12 if not p.night else 1.0)


write(__file__, 'Ink Candle', 'A candle on a desk with a stack of books.', ['candle', 'books'], paint, 24)
