#!/usr/bin/env python3
"""Gulls over a long wooden pier. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 43, 60), 90, 50, 16)
    v = water(p, v, 96)
    deck = (Y >= 104) & (Y < 111) & (X > 40) & (X < 216)
    posts = np.zeros(Y.shape, bool)
    for cx in range(48, 216, 18):
        posts |= (np.abs(X - cx) <= 2) & (Y >= 111) & (Y < 134)
    rail = (np.abs(Y - 95) < 1) & (X > 40) & (X < 216) | (np.abs(X % 9 - 4) < 1) & (Y > 95) & (Y < 104) & (X > 40) & (X < 216)
    hut = (X >= 146) & (X < 174) & (Y >= 80) & (Y < 104)
    v = put(p, v, deck | posts, .8, .3)
    v = np.where(rail, 1 if not p.night else .7, v)
    v = put(p, v, hut, .35, .2)
    v = put(p, v, poly([(142, 80), (160, 66), (178, 80)]), .95, .4)
    v = put(p, v, (X >= 155) & (X < 165) & (Y >= 88) & (Y < 104), 0, .85)
    for cx in (64, 100):
        v = put(p, v, seg(cx, 104, cx, 70, .8), 1, .6)
        v = put(p, v, ellipse(cx, 68, 4, 4), 0, 1)
    p.ground(v)
    for i, (cx, cy, rx, ry, t) in enumerate(((108, 44, 30, 10, 12), (140, 66, 22, 8, 8), (126, 30, 44, 6, 24))):
        E, L, P, x, y = local(9, 17)
        m = L(8, 5, 4, 2, .8) | L(4, 2, 1, 5, .6) | L(8, 5, 12, 2, .8) | L(12, 2, 15, 5, .6)
        orbit(p, m, cx, cy, rx, ry, t, i * .3)
    waves(p, (120, 138, 154))


write(__file__, 'Ink Pier', 'Gulls over a long wooden pier.', ['pier', 'gulls'], paint, 24)
