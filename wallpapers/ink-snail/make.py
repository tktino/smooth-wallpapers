#!/usr/bin/env python3
"""A snail on its long way past the toadstools. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 22, 60, 60, .14)
    v = land(p, v, 92 + noise(7, X) * 9, .42, .09)
    v = land(p, v, 128 + noise(3, X * 2) * 1.5, .07, .05)
    for cx, cy, rx in ((86, 66, 26), (170, 88, 19), (64, 102, 12), (198, 108, 11)):
        v = put(p, v, poly([(cx - rx * .24, cy), (cx + rx * .24, cy), (cx + rx * .36, 129), (cx - rx * .36, 129)]), .03, .55)
        cap = ellipse(cx, cy, rx, rx * .72) & (Y <= cy)
        v = put(p, v, cap, .85, .3)
        for dx, dy, r in ((-.5, -.28, .15), (.1, -.5, .17), (.55, -.22, .12), (-.05, -.15, .09)):
            v = np.where(ellipse(cx + dx * rx, cy + dy * rx, r * rx, r * rx * .8) & cap, 0 if not p.night else .9, v)
    r = np.random.default_rng(2)
    for _ in range(150):
        gx, gy = int(r.integers(W)), int(r.integers(130, 165))
        v = np.where(seg(gx, gy, gx + int(r.integers(-3, 4)), gy - int(r.integers(3, 9)), .5), .9 if not p.night else .4, v)
    p.ground(v)
    y, x = grid(28, 44)
    foot = seg(4, 24, 36, 24, 3, y, x) | seg(34, 22, 38, 14, 3, y, x) | seg(37, 13, 35, 4, .8, y, x) | seg(40, 13, 42, 5, .8, y, x) | ellipse(35, 4, 1.6, 1.6, y, x) | ellipse(42, 5, 1.6, 1.6, y, x)
    d = np.hypot(x - 20, y - 14)
    shell = d <= 11.5
    swirl = shell & (np.abs((d - np.arctan2(y - 14, x - 20) * 1.3) % 5 - 2.5) < .9)
    travel(p, foot | shell, 106, 48, -70, 300, keep=shell & ~swirl & ~(shell & grow(~shell)))
    blinks(p, ((110, 44), (142, 58), (128, 108), (190, 60)), 6, 1)


write(__file__, 'Ink Snail', 'A snail on its long way past the toadstools.', ['snail', 'forest'], paint, 48)
