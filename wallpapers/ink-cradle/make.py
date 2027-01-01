#!/usr/bin/env python3
"""Five steel balls clicking back and forth. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.08 + 0 * Y) if not p.night else 0 * Y
    v = np.where(Y < 22, np.clip((22 - Y) / 22, 0, 1) if not p.night else 0, v)
    v = put(p, v, Y >= 124, .45, .10)
    frame = seg(72, 40, 72, 122, 2.5) | seg(184, 40, 184, 122, 2.5) | seg(72, 40, 184, 40, 2.5)
    v = put(p, v, frame, .95, .5)
    v = put(p, v, (X >= 62) & (X < 194) & (Y >= 120) & (Y < 132), .9, .3)
    for k in (-1, 0, 1):
        v = np.where(seg(128 + k * 15, 42, 128 + k * 15, 92, .4), 1 if not p.night else .6, v)
        v = put(p, v, ellipse(128 + k * 15, 96, 7.4, 7.4), .9, .6)
        v = np.where(ellipse(125 + k * 15, 93, 2, 2), 0 if not p.night else 1, v)
    p.ground(v)
    for q in range(16):
        s = np.sin(q / 16 * 6.283)
        for side, col in ((-1, 98), (1, 158)):
            a = np.radians(40 * max(0, s * side))
            E, L, P, x, y = local(66, 90)
            bx, by = 45 + side * 54 * np.sin(a), 2 + 54 * np.cos(a)
            ball = E(bx, by, 7.4, 7.4) & ~E(bx - 3, by - 3, 2, 2)
            p.over(ball & dither(np.full(x.shape, .85)) | ball & grow(~ball) | L(45, 2, bx, by - 7, .4), E(bx, by, 7.4, 7.4) & ~ball, col - 45, 40, turns(2, 16, q))
    blinks(p, ((98, 110), (158, 110)), 2, 1)


write(__file__, 'Ink Cradle', 'Five steel balls clicking back and forth.', ['physics', 'still life'], paint, 24)
