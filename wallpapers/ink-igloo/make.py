#!/usr/bin/env python3
"""A warm light in an igloo, snow coming down. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 60, 120, 90), 84, 40, 11)
    v = land(p, v, 92 + noise(3, X, (2, 3, 5)) * 8, .25, .10)
    v = land(p, v, 114 + noise(9, X) * 4, .0, .14)
    dome = ellipse(134, 124, 40, 38) & (Y < 124)
    v = put(p, v, dome, .03, .55)
    for row in (96, 106, 115):
        v = np.where(dome & (np.abs(Y - row) < .7), 1 if not p.night else .05, v)
    for row, off in ((90, 0), (101, 8), (110, 0), (120, 8)):
        for cx in range(100 + off, 174, 17):
            v = np.where(dome & (np.abs(X - cx) < .7) & (np.abs(Y - row) < 5), 1 if not p.night else .05, v)
    porch = ellipse(100, 124, 17, 18) & (Y < 124)
    v = put(p, v, porch, .18, .45)
    v = put(p, v, ellipse(100, 124, 9, 11) & (Y < 124), 1, 1)
    for cx, h in ((186, 26), (198, 34)):
        v = put(p, v, poly([(cx, 120 - h), (cx + 8, 120), (cx - 8, 120)]), .9, .2)
    for k in range(8):
        v = np.where(ellipse(82 - k * 3 + (k % 2) * 4, 128 + k * 5, 2.5, 1.5), .75 if not p.night else .02, v)
    p.ground(v)
    steam(p, 140, 88, 40, 3)
    weather(p, "snow", 20, 29, h=120)


write(__file__, 'Ink Igloo', 'A warm light in an igloo, snow coming down.', ['igloo', 'arctic'], paint, 24)
