#!/usr/bin/env python3
"""A fire by a tent under the stars. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 6, 90), 82, 34, 9)
    for cx in range(3, 256, 13):
        h = 36 + (cx * 7) % 22
        v = put(p, v, poly([(cx, 112 - h), (cx + 9, 112), (cx - 9, 112)]), .62, .10)
    v = land(p, v, 112, .06, .05)
    tent = poly([(88, 126), (112, 86), (138, 126)])
    v = put(p, v, tent, .4, .22)
    v = put(p, v, poly([(104, 126), (112, 100), (121, 126)]), 1, .02)
    v = put(p, v, seg(144, 128, 170, 134, 2.4) | seg(144, 134, 170, 128, 2.4), .9, .35)
    p.ground(v)
    masks = []
    for q in range(6):
        y, x = grid(34, 26)
        m = np.zeros(y.shape, bool)
        for cx, h, w, ph in ((13, 28, 7, 0), (7, 17, 4, 2), (19, 20, 4.5, 4)):
            top = 32 - h * (1 + .22 * np.sin(q * 1.05 + ph))
            m |= poly([(cx - w, 30), (cx - w * .6, 22), (cx + 2.5 * np.sin(q * 1.3 + ph), top), (cx + w * .7, 22), (cx + w, 30), (cx, 33)], y, x)
        masks.append(m & ~ellipse(13, 27, 3, 5, y, x))
    frames(p, masks, 144, 99, 1, .3 if not p.night else .8)
    steam(p, 157, 94, 44)


write(__file__, 'Ink Campfire', 'A fire by a tent under the stars.', ['campfire', 'forest'], paint, 24)
