#!/usr/bin/env python3
"""A quiet volcano breathing smoke over the sea. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 21, 90), 80, 42, 10)
    cone = poly([(54, 118), (112, 62), (120, 60), (138, 60), (146, 63), (206, 118)])
    v = put(p, v, cone, .6, .14)
    v = np.where(cone & (X > 130 + noise(3, Y * 4) * 4), .88 if not p.night else .06, v)
    for x0, ln in ((116, 30), (126, 18), (136, 38)):
        v = np.where(seg(x0, 61, x0 + (x0 - 128) * .6, 61 + ln, 1.4), 0 if not p.night else .9, v)
    v = water(p, v, 116)
    for cx, h in ((70, 22), (78, 16)):
        v = put(p, v, seg(cx, 124, cx + 3, 124 - h, 1.2) | ellipse(cx + 3, 124 - h, 9, 2.5) | ellipse(cx, 126 - h, 3, 7), 1, .5)
    v = put(p, v, ellipse(74, 126, 18, 5), .8, .25)
    p.ground(v)
    steam(p, 129, 60, 52, 4)
    drift(p, "birds", 30, 24, 11, -1)
    waves(p, (126, 138, 150))


write(__file__, 'Ink Volcano', 'A quiet volcano breathing smoke over the sea.', ['volcano', 'island'], paint, 24)
