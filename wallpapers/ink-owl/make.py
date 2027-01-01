#!/usr/bin/env python3
"""An owl on its branch, blinking at the moon. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 31, 80), 160, 44, 18)
    for cx in (10, 34, 222, 244):
        v = put(p, v, (np.abs(X - cx) < 5) & (Y > 20), .8, .14)
    v = put(p, v, seg(40, 118, 190, 108, 4) | seg(150, 111, 176, 94, 2) | seg(70, 116, 52, 134, 2), .95, .35)
    body = ellipse(122, 90, 19, 23) | poly([(105, 74), (106, 56), (118, 68)]) | poly([(126, 68), (139, 56), (139, 74)])
    v = put(p, v, body, .6, .3)
    for row in range(88, 110, 6):
        for col in range(112, 134, 7):
            v = np.where(ellipse(col + (row % 12) // 2, row, 2.5, 1.5) & body, .05 if not p.night else .8, v)
    for cx in (114, 131):
        v = put(p, v, ellipse(cx, 76, 9, 9), 0, .9)
    v = put(p, v, poly([(119, 81), (126, 81), (122.5, 90)]), .9, .15)
    p.ground(v)
    for cx in (114, 131):
        for q in range(8):
            E, L, P, x, y = local(13, 13)
            look = (0, 0, 2, 2, 0, -2, -2, 0)[q]
            eye = E(6 + look, 6, 3.6, 3.6) & ~E(5 + look, 5, 1.2, 1.2)
            if q == 4:
                eye = E(6, 6, 7, 7) & (y < 9) | L(1, 9, 11, 9, .8)
            p.over(eye if not p.night else eye, None if not p.night else ~eye & E(6, 6, 7, 7), cx - 6, 70, turns(12, 8, q))
    weather(p, "leaf", 4, 5, h=120)


write(__file__, 'Ink Owl', 'An owl on its branch, blinking at the moon.', ['owl', 'night bird'], paint, 24)
