#!/usr/bin/env python3
"""A cat on the sill, its tail swinging, snow outside. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 8, 60, 60, .1), 152, 40, 10)
    for cx, w, top in ((70, 24, 84), (96, 18, 70), (150, 30, 90), (182, 22, 76)):
        v = put(p, v, (X >= cx) & (X < cx + w) & (Y >= top) & (Y < 118), .55, .14)
        v = put(p, v, poly([(cx - 3, top), (cx + w / 2, top - 10), (cx + w + 3, top)]), .05, .45)
    frame = (X < 66) | (X >= 190) | ((X >= 126) & (X < 130)) | ((Y >= 70) & (Y < 73) & (X < 190)) | (Y < 4)
    v = put(p, v, frame, .9, .12)
    v = put(p, v, (Y >= 116) & (Y < 124), .06, .45)
    v = np.where(Y >= 124, .45 if not p.night else .08, v)
    cat = ellipse(104, 104, 13, 14) | ellipse(104, 86, 9, 8) | poly([(96, 82), (97, 72), (104, 79)]) | poly([(104, 79), (111, 72), (112, 82)]) | ((Y >= 104) & (Y < 117) & (np.abs(X - 104) <= 13))
    v = np.where(grow(cat, 2), 0 if not p.night else 0, v)
    v = put(p, v, cat, 1, .55)
    pot = poly([(158, 103), (174, 103), (171, 116), (161, 116)])
    leaves = ellipse(161, 95, 4, 9) | ellipse(171, 97, 4, 7) | ellipse(166, 90, 3, 10)
    v = put(p, v, leaves, .8, .35)
    v = put(p, v, pot, .35, .25)
    p.ground(v)
    masks = []
    for q in range(8):
        y, x = grid(34, 40)
        a = np.sin(q / 8 * 2 * np.pi)
        pts = [(4, 4), (14 + a, 8), (20 + 4 * a, 18), (24 + 9 * a, 28)]
        m = np.zeros(y.shape, bool)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            m |= seg(ax, ay, bx, by, 2.4, y, x)
        masks.append(m)
    frames(p, masks, 110, 106, 3)
    weather(p, "snow", 16, top=4, h=64)


write(__file__, 'Ink Windowsill', 'A cat on the sill, its tail swinging, snow outside.', ['cat', 'window', 'snow'], paint, 24)
