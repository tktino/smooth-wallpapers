#!/usr/bin/env python3
"""Sunflowers nodding in a field. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 57, 50), 128, 42, 16)
    v = land(p, v, 100 + noise(6, X) * 6, .25, .07)
    for row, r in ((108, 3), (118, 4)):
        for cx in range(4, 256, 12):
            v = put(p, v, ellipse(cx + row % 7, row, r, r), .9, .3)
    v = land(p, v, 128, .1, .05)
    v = grass(v, p, 140, 220, 7, 14)
    for cx, cy in ((84, 108), (128, 92), (172, 112), (40, 118), (216, 104)):
        v = put(p, v, seg(cx, cy, cx, 165, 2), 1, .5)
        for s, dy in ((-1, 22), (1, 38)):
            v = put(p, v, ellipse(cx + s * 9, cy + dy, 9, 4.5), .7, .3)
    p.ground(v)
    for i, (cx, cy) in enumerate(((84, 108), (128, 92), (172, 112), (40, 118), (216, 104))):
        for q in range(4):
            E, L, P, x, y = local(45, 45)
            tip = (0, 1.5, 0, -1.5)[q]
            c = 22 + tip
            petals = E(c, 22, 10, 10)
            for k in range(14):
                a = k * .4488
                petals |= E(c + 13 * np.cos(a), 22 + 13 * np.sin(a), 4.5, 4.5)
            heart = E(c, 22, 9, 9)
            ink = petals & grow(~petals) | heart & dither(np.full(x.shape, .75)) | heart & grow(~heart)
            p.over(ink, petals & ~ink, cx - 22, cy - 22, turns(4, 4, (q + i) % 4), halo=1)
    drift(p, "birds", 30, 24, 23)


write(__file__, 'Ink Sunflowers', 'Sunflowers nodding in a field.', ['sunflower', 'summer'], paint, 24)
