#!/usr/bin/env python3
"""A bicycle by a lamp post while the leaves come down. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 10, 50)
    v = land(p, v, 118, .16, .07)
    v = np.where((Y >= 118) & ((X + (Y.astype(int) % 2) * 6).astype(int) % 12 == 0), .6 if not p.night else .3, v)
    if p.night:
        v = np.where(poly([(166, 48), (140, 118), (196, 118)]), np.maximum(v, .22), v)
    v = put(p, v, ((np.abs(X - 180) <= 1.5) & (Y >= 44) & (Y < 118)) | seg(180, 46, 166, 40, 1.5), 1, .5)
    v = put(p, v, ellipse(166, 45, 6, 5), .0, 1)
    wheel = lambda cx: ellipse(cx, 100, 18, 18) & ~ellipse(cx, 100, 15.5, 15.5)
    bike = wheel(86) | wheel(134)
    for cx in (86, 134):
        for a in range(0, 180, 30):
            bike |= seg(cx - 15 * np.cos(np.radians(a)), 100 - 15 * np.sin(np.radians(a)), cx + 15 * np.cos(np.radians(a)), 100 + 15 * np.sin(np.radians(a)), .3) & (a % 60 == 0)
    for a, b in (((86, 100), (106, 100)), ((106, 100), (98, 76)), ((98, 76), (126, 74)), ((106, 100), (126, 74)), ((86, 100), (98, 76)), ((134, 100), (123, 66)), ((123, 66), (132, 63)), ((92, 72), (104, 72))):
        bike |= seg(*a, *b, 1.3)
    v = put(p, v, bike, 1, .8, False)
    v = put(p, v, poly([(126, 76), (146, 76), (142, 87), (130, 87)]), .55, .35)
    p.ground(v)
    weather(p, "leaf", 7, 8, top=0, h=116)


write(__file__, 'Ink Bicycle', 'A bicycle by a lamp post while the leaves come down.', ['bicycle', 'autumn'], paint, 24)
