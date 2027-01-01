#!/usr/bin/env python3
"""Northern lights over a cabin by a frozen lake. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 47, 120, 60)
    for k, (base, amp, seed) in enumerate(((52, 12, 3), (72, 10, 7))):
        low = base + noise(seed, X, (2, 3, 5)) * amp
        d = low - Y
        ray = .55 + .45 * np.sin(X * 6.283 * 37 / W + noise(seed + 1, X) * 5)
        veil = (d > 0) & (d < 38)
        a = np.clip(1 - d / 38, 0, 1) * ray
        v = np.where(veil, np.clip(v - a * .85, 0, 1) if not p.night else np.maximum(v, a * .8), v)
    for summit, cx in ((78, 60), (70, 196), (92, 130)):
        v = land(p, v, summit + np.abs(X - cx) * .55 + noise(cx % 7, X * 4) * 2, .75, .10)
    v = land(p, v, 116, .03, .18)
    for cx in (66, 76, 176, 188, 198):
        v = put(p, v, poly([(cx, 96 + cx % 9), (cx + 7, 124), (cx - 7, 124)]), .95, .05)
    v = put(p, v, (X >= 114) & (X < 142) & (Y >= 106) & (Y < 124), .7, .15)
    v = put(p, v, poly([(110, 108), (128, 92), (146, 108)]), .05, .5)
    v = put(p, v, (X >= 120) & (X < 127) & (Y >= 111) & (Y < 118), 0, 1)
    p.ground(v)
    for q in range(8):
        E, L, P, x, y = local(40, 150)
        low = 24 + 8 * np.sin(x * .07 + q * .785)
        m = (y < low) & (y > low - 22) & ((x + 2 * np.sin(y * .2)) % 11 < 1.2) & dither(np.clip(1 - (low - y) / 22, 0, 1))
        p.over(m, None, 54, 22, turns(6, 8, q), depth=.4)
    blinks(p, ((80, 20), (170, 34), (128, 12)), 6, 1)


write(__file__, 'Ink Aurora', 'Northern lights over a cabin by a frozen lake.', ['aurora', 'north'], paint, 24)
