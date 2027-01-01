#!/usr/bin/env python3
"""A tram passing the shop fronts. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 20, 40, 44)
    for k, cx in enumerate(range(0, 256, 32)):
        top = 46 + (k * 11) % 24
        house = (X >= cx + 1) & (X < cx + 31) & (Y >= top) & (Y < 122)
        v = put(p, v, house, (.08, .45, .25, .65)[k % 4], .08)
        v = put(p, v, poly([(cx - 1, top), (cx + 16, top - 12 - k % 3 * 4), (cx + 33, top)]), .9, .25)
        for wy in (top + 7, top + 22):
            for wx in (cx + 5, cx + 19):
                v = put(p, v, (X >= wx) & (X < wx + 7) & (Y >= wy) & (Y < wy + 10), .9, .7 if (k + wy) % 3 == 0 else .02)
        v = put(p, v, (X >= cx + 4) & (X < cx + 28) & (Y >= 100) & (Y < 106), .7, .4)
        v = put(p, v, (X >= cx + 7) & (X < cx + 25) & (Y >= 108) & (Y < 122), 0, .55)
    v = land(p, v, 122, .18, .06)
    for a in (140, 146):
        v = np.where((Y >= a) & (Y < a + 1), 1 if not p.night else .8, v)
    v = np.where(np.abs(Y - 82) < .6, 1 if not p.night else .6, v)
    p.ground(v)
    y, x = grid(64, 96)
    body = (x >= 2) & (x < 94) & (y >= 20) & (y < 56) & ~((x < 8) & (y < 26)) & ~((x >= 88) & (y < 26))
    wins = np.zeros(y.shape, bool)
    for w0 in range(8, 84, 15):
        wins |= (x >= w0) & (x < w0 + 11) & (y >= 26) & (y < 39)
    pole = seg(48, 20, 58, 1, .8, y, x) | seg(52, 2, 66, 0, .8, y, x)
    wheels = ellipse(20, 57, 6, 6, y, x) | ellipse(76, 57, 6, 6, y, x)
    stripe = (y >= 45) & (y < 49)
    m = body | pole | wheels
    travel(p, m, 82, 24, -120, 300, keep=wins | stripe | ellipse(20, 57, 2, 2, y, x) | ellipse(76, 57, 2, 2, y, x))
    drift(p, "birds", 14, 24, 5)


write(__file__, 'Ink Tram', 'A tram passing the shop fronts.', ['city', 'street'], paint, 24)
