#!/usr/bin/env python3
"""A small rocket on its way past the moon. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 11, 140, 60)
    moon = ellipse(158, 56, 22, 22)
    v = put(p, v, moon, .08, .85)
    for cx, cy, r in ((150, 48, 5), (166, 62, 7), (153, 68, 3)):
        v = np.where(ellipse(cx, cy, r, r), .5 if not p.night else .45, v)
    v = land(p, v, 134 + ((X - 128) / 80) ** 2 * 16 + noise(6, X) * 2, .6, .22)
    for cx, cy in ((86, 146), (150, 142), (176, 154), (112, 158)):
        v = put(p, v, ellipse(cx, cy, 8, 3), .1, .05)
    p.ground(v)
    y, x = grid(44, 24)
    body = (ellipse(12, 15, 7, 15, y, x) & (y < 20)) | ((np.abs(x - 12) <= 7) & (y >= 15) & (y < 30))
    fins = poly([(5, 21), (1, 34), (7, 30)], y, x) | poly([(19, 21), (23, 34), (17, 30)], y, x)
    port = ellipse(12, 16, 3.5, 3.5, y, x)
    for q in range(2):
        flame = poly([(8, 31), (16, 31), (12, 38 + q * 5)], y, x) & dither(np.full(y.shape, .7))
        m = body | fins | flame
        rise(p, m, 92, 130, 2, 12, 0) if False else None
        y_ = {"what": "y", "every": 12, "keys": [[0, 0], [1, -snap(150)]], "ease": "line"}
        a = {"what": "alpha", "every": 12, "keys": [[0, 0], [.03, 1], [.9, 0], [1, 0]], "ease": "step"}
        p.over((m & grow(~m)) | flame | fins, m & ~(m & grow(~m)) & ~fins & ~flame & ~port, 92, 128, [y_, a, turns(.5, 2, q)], halo=1)
    blinks(p, ((76, 30), (122, 44), (182, 96), (70, 92)), 4, 1)


write(__file__, 'Ink Launch', 'A small rocket on its way past the moon.', ['space', 'rocket'], paint, 24)
