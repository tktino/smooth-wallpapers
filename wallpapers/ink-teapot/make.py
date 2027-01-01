#!/usr/bin/env python3
"""A pot and two cups, steam rising. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = .10 + 0 * Y if not p.night else 0 * Y
    v = np.where(Y < 30, np.clip((30 - Y) / 30, 0, 1) if not p.night else 0, v)
    v = np.where((X % 24 < 1) & (Y < 104), .35 if not p.night else .12, v)
    v = put(p, v, Y >= 112, .45, .10)
    v = np.where((Y >= 112) & ((X.astype(int) // 12 + Y.astype(int) // 8) % 2 == 0), .75 if not p.night else .18, v)
    pot = ellipse(112, 92, 27, 22) & (Y < 111)
    spout = poly([(134, 88), (154, 70), (159, 74), (140, 102)])
    handle = ellipse(85, 90, 13, 14) & ~ellipse(85, 90, 7, 8)
    lid = (ellipse(112, 70, 14, 6) & (Y < 72)) | ellipse(112, 62, 3.5, 3.5)
    v = put(p, v, handle | spout, .9, .5)
    v = put(p, v, pot, .85, .4)
    v = put(p, v, lid, .3, .6)
    v = np.where(pot & (np.abs(Y - 88) < 4) & (((X.astype(int) + Y.astype(int)) // 4) % 2 == 0), 0, v)
    for cx in (160, 183):
        v = put(p, v, ellipse(cx + 10, 103, 4, 5) & ~ellipse(cx + 10, 103, 2, 3), .1, .6)
        v = put(p, v, poly([(cx - 9, 97), (cx + 9, 97), (cx + 5, 111), (cx - 5, 111)]), .04, .6)
    p.ground(v)
    steam(p, 156, 70, 40, 3)
    steam(p, 160, 95, 26, 2)
    steam(p, 184, 95, 30, 3)


write(__file__, 'Ink Teapot', 'A pot and two cups, steam rising.', ['tea', 'still life'], paint, 24)
