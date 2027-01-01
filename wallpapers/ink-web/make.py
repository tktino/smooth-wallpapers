#!/usr/bin/env python3
"""A spider web with the dew still on it. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 40, 40, 60, .2), 70, 40, 14)
    v = put(p, v, seg(40, 12, 100, 60, 3) | seg(216, 10, 176, 70, 3) | seg(128, 170, 70, 130, 3), .95, .3)
    ring = np.zeros(Y.shape, bool)
    anchors = [(128 + 62 * np.cos(a), 88 + 62 * np.sin(a)) for a in np.linspace(0, 6.283, 13)[:-1] + .2]
    for ax, ay in anchors:
        ring |= seg(128, 88, ax, ay, .4)
    for f in (.16, .3, .45, .6, .75, .9):
        pts = [(128 + (ax - 128) * f, 88 + (ay - 88) * f) for ax, ay in anchors]
        for a, b in zip(pts, pts[1:] + pts[:1]):
            ring |= seg(*a, *b, .4)
    v = np.where(ring, 1 if not p.night else .65, v)
    p.ground(v)
    blinks(p, [(int(128 + 62 * f * np.cos(a)), int(88 + 62 * f * np.sin(a))) for a, f in ((.2, .6), (1.25, .9), (2.3, .45), (3.34, .75), (4.4, .6), (5.4, .9), (1.8, .3), (4.9, .3))], 6, 1)
    for q in range(16):
        E, L, P, x, y = local(76, 23)
        d = round(30 + 26 * np.sin(q / 16 * 6.283))
        m = L(11, 0, 11, d, .4) | E(11, d + 7, 4, 5) | E(11, d + 1, 2.5, 2.5)
        for s in (-1, 1):
            for k in range(4):
                m |= L(11, d + 4 + k, 11 + s * 7, d + k * 4 - 2, .6) | L(11 + s * 7, d + k * 4 - 2, 11 + s * 10, d + k * 5 + 2, .5)
        thing(p, m, 150, 6, 1.0, turns(12, 16, q))


write(__file__, 'Ink Web', 'A spider web with the dew still on it.', ['spider', 'web'], paint, 24)
