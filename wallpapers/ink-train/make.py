#!/usr/bin/env python3
"""A train crossing a viaduct of stone arches. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 2), 84, 38, 10)
    v = land(p, v, 70 + noise(5, X) * 14, .28, .08)
    v = land(p, v, 128 + noise(6, X) * 4, .10, .04)
    deck = (Y >= 92) & (Y < 99)
    piers = (Y >= 99) & (Y < 138)
    arches = ellipse(0, 0, 1, 1) & False
    for cx in range(0, 257, 32):
        arches |= ellipse(cx + 16, 116, 12, 13) | ((np.abs(X - cx - 16) <= 12) & (Y >= 116))
    v = put(p, v, deck | (piers & ~arches), .55, .22)
    v = np.where((deck | (piers & ~arches)) & (Y.astype(int) % 5 == 0), .9 if not p.night else .5, v)
    p.ground(v)
    drift(p, "clouds", 28, seed=9)
    y, x = grid(20, 150)
    cars = np.zeros(y.shape, bool)
    holes = np.zeros(y.shape, bool)
    for k in range(4):
        x0 = k * 31
        cars |= (x >= x0) & (x < x0 + 29) & (y >= 5) & (y < 16)
        for w0 in (4, 12, 20):
            holes |= (x >= x0 + w0) & (x < x0 + w0 + 5) & (y >= 8) & (y < 12)
        cars |= ellipse(x0 + 6, 17, 2.5, 2.5, y, x) | ellipse(x0 + 22, 17, 2.5, 2.5, y, x)
    cars |= ((x >= 124) & (x < 146) & (y >= 7) & (y < 16)) | ((x >= 136) & (x < 141) & (y >= 1) & (y < 7)) | ellipse(129, 17, 3, 3, y, x) | ellipse(142, 17, 3, 3, y, x)
    travel(p, cars, 73, 24, -160, 290, keep=holes)


write(__file__, 'Ink Viaduct', 'A train crossing a viaduct of stone arches.', ['train', 'bridge'], paint, 24)
