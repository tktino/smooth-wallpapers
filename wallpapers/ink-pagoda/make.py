#!/usr/bin/env python3
"""A tower of many roofs standing in the mist. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 59, 60), 170, 48, 20)
    v = land(p, v, 88 + noise(4, X) * 14, .16, .06)
    v = land(p, v, 116 + noise(5, X) * 7, .4, .10)
    tower = np.zeros(Y.shape, bool)
    roofs = np.zeros(Y.shape, bool)
    for k in range(5):
        base, w = 124 - k * 17, 22 - k * 3
        tower |= (np.abs(X - 120) <= w * .7) & (Y >= base - 12) & (Y < base)
        roofs |= poly([(120 - w - 9, base - 9), (120 - w, base - 13), (120, base - 18), (120 + w, base - 13), (120 + w + 9, base - 9), (120, base - 12)])
    v = put(p, v, tower, .15, .25)
    v = put(p, v, roofs, 1, .55)
    v = put(p, v, seg(120, 52, 120, 28, .8) | ellipse(120, 36, 2.5, 2.5), 1, .8)
    for k in range(5):
        v = put(p, v, (np.abs(X - 120) < 2) & (Y >= 115 - k * 17) & (Y < 122 - k * 17), .9, .9)
    v = land(p, v, 134, .05, .05)
    for cx in (66, 78, 172, 186, 200):
        v = put(p, v, ellipse(cx, 130, 9, 9) | seg(cx, 130, cx, 142, 1), .8, .2)
    p.ground(v)
    for row, sign in ((100, 1), (126, -1)):
        E, L, P, x, y = local(11, 256)
        m = (E(40, 5, 34, 4) | E(140, 6, 48, 3.5) | E(220, 4, 26, 3)) & ((x + y * 2) % 4 < 2)
        p.over(np.zeros(x.shape, bool) if not p.night else m, m if not p.night else None, 0, row, [glide("x", 24, 256 * sign)], True, .6)
    drift(p, "birds", 26, 24, 25, -1)
    weather(p, "petal", 5, 27, h=120)


write(__file__, 'Ink Pagoda', 'A tower of many roofs standing in the mist.', ['pagoda', 'mist'], paint, 24)
