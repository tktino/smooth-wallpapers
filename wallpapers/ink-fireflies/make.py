#!/usr/bin/env python3
"""Fireflies over a meadow by a fence. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 17, 60, 80, .15), 88, 40, 12)
    v = land(p, v, 104 + noise(2, X) * 8, .55, .10)
    v = land(p, v, 124 + noise(5, X) * 3, .2, .06)
    fence = ((X % 26 < 4) & (Y >= 106) & (Y < 134)) | ((Y >= 112) & (Y < 115)) | ((Y >= 122) & (Y < 125))
    v = put(p, v, fence, .9, .35)
    r = np.random.default_rng(3)
    for _ in range(220):
        gx, gy = int(r.integers(W)), int(r.integers(132, 165))
        v = np.where(seg(gx, gy, gx + int(r.integers(-3, 4)), gy - int(r.integers(5, 13)), .5), .9 if not p.night else .4, v)
    p.ground(v)
    r = np.random.default_rng(8)
    for i in range(16):
        col, row = int(r.integers(72, 184)), int(r.integers(48, 128))
        y, x = grid(9, 9)
        m = (np.abs(x - 4) + np.abs(y - 4) <= 2)
        moves = [steps("x", 12, [round(5 * np.sin(j / 12 * 6.283 + i)) for j in range(12)]), steps("y", 8, [round(4 * np.cos(j / 8 * 6.283 + i)) for j in range(8)]),
                 {"what": "alpha", "every": 4, "keys": [[0, 1], [.55, 0], [1, 0]], "ease": "step", "phase": (i * .31) % 1}]
        p.over(m if not p.night else m | (grow(m) & ~m & dither(np.full(m.shape, .5))), grow(m, 2) & ~m if not p.night else None, col, row, moves, depth=.8)


write(__file__, 'Ink Fireflies', 'Fireflies over a meadow by a fence.', ['fireflies', 'meadow'], paint, 24)
