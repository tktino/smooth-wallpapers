#!/usr/bin/env python3
"""A fountain playing in a quiet square. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 45, 50), 170, 40, 11)
    for cx in range(0, 256, 24):
        v = put(p, v, (X >= cx) & (X < cx + 23) & (Y >= 66 + cx % 17) & (Y < 118), .2, .07)
        for wy in range(76 + cx % 17, 112, 12):
            for wx in (cx + 4, cx + 14):
                v = put(p, v, (X >= wx) & (X < wx + 4) & (Y >= wy) & (Y < wy + 6), .8, .5 if (wx + wy) % 5 == 0 else .02)
    v = land(p, v, 118, .06, .06)
    basin = poly([(80, 124), (176, 124), (164, 144), (92, 144)])
    v = put(p, v, basin, .55, .3)
    v = put(p, v, ellipse(128, 124, 48, 7), .12, .15)
    v = put(p, v, (np.abs(X - 128) <= 5) & (Y >= 94) & (Y < 124), .45, .35)
    v = put(p, v, ellipse(128, 94, 20, 7) & (Y >= 94), .65, .35)
    v = put(p, v, (np.abs(X - 128) <= 2) & (Y >= 80) & (Y < 94), .45, .35)
    v = np.where((Y >= 144) & ((X + Y) % 14 < 1), .6 if not p.night else .3, v)
    p.ground(v)
    for q in range(6):
        E, L, P, x, y = local(78, 90)
        m = np.zeros(x.shape, bool)
        for spread, high in ((-36, 20), (-20, 34), (0, 42), (20, 34), (36, 20)):
            for k in range(9):
                t = (k + q / 6) / 9
                px, py = 45 + spread * t, 46 - 4 * high * t * (1 - t) + 30 * t * t
                m |= E(px, py, 1.3, 1.6)
        p.over(m, grow(m) & ~m, 83, 34, turns(1, 6, q), depth=.8)
    drift(p, "birds", 30, 24, 7)


write(__file__, 'Ink Fountain', 'A fountain playing in a quiet square.', ['fountain', 'square'], paint, 24)
