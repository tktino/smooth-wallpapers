#!/usr/bin/env python3
"""Dunes under a wide sky, sand lifting off their backs. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 4, 90), 160, 46, 16)
    for base, amp, seed, day, night in ((84, 10, 2, .36, .10), (104, 13, 9, .14, .06), (126, 11, 14, .04, .03)):
        top = base + noise(seed, X, (2, 3, 5)) * amp
        v = land(p, v, top, day, night)
        shade = (Y >= top) & (Y < top + 24) & (np.cos(X * 2 * np.pi * 3 / W + seed) > .1 + (Y - top) / 60)
        v = np.where(shade, .3 if p.night else .72, v)
    p.ground(v)
    drift(p, "birds", 40, 24, 2)
    r = np.random.default_rng(3)
    for q in range(8):
        y, x = grid(70, 256)
        m = np.zeros(y.shape, bool)
        r = np.random.default_rng(5)
        for _ in range(45):
            sx, sy = int(r.integers(256)), int(r.integers(70))
            m |= (y == sy) & ((x - sx - q * 8) % 256 < 5) & (x % 64 > -1)
        p.over(m, None, 0, 80, turns(2, 8, q), True, .9)


write(__file__, 'Ink Dunes', 'Dunes under a wide sky, sand lifting off their backs.', ['desert', 'sand'], paint, 24)
