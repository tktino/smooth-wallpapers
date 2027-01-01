#!/usr/bin/env python3
"""A desk fan on a warm afternoon, a ribbon flying from it. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.08 + 0 * Y) if not p.night else 0 * Y
    v = np.where(Y < 22, np.clip((22 - Y) / 22, 0, 1) if not p.night else 0, v)
    v = put(p, v, (X >= 150) & (X < 200) & (Y >= 30) & (Y < 88), .02, .02)
    for k in range(30, 89, 8):
        v = np.where((X >= 150) & (X < 200) & (Y >= k) & (Y < k + 3), .55 if not p.night else .3, v)
    v = put(p, v, Y >= 124, .5, .12)
    v = put(p, v, seg(112, 92, 112, 120, 4) | ellipse(112, 122, 22, 6), .9, .4)
    v = put(p, v, ellipse(112, 66, 34, 34), .0, .03)
    v = put(p, v, (X >= 162) & (X < 178) & (Y >= 102) & (Y < 124), .1, .3)
    v = put(p, v, seg(170, 102, 176, 86, .8), 1, .8)
    p.ground(v)
    for q in range(4):
        E, L, P, x, y = local(70, 70)
        m = E(35, 35, 6, 6)
        for k in range(3):
            a = k * 2.094 + q / 4 * 2.094
            m |= E(35 + 15 * np.cos(a), 35 + 15 * np.sin(a), 11, 11) & (((x - 35) * np.sin(a) - (y - 35) * np.cos(a)) < 6)
        cage = E(35, 35, 33, 33) & ~E(35, 35, 31.5, 31.5) | E(35, 35, 22, 22) & ~E(35, 35, 21.3, 21.3)
        for k in range(8):
            cage |= L(35, 35, 35 + 32 * np.cos(k * .785), 35 + 32 * np.sin(k * .785), .3) & ~E(35, 35, 8, 8)
        ink = m & dither(np.full(x.shape, .6)) | m & grow(~m) | cage
        p.over(ink, m & ~ink, 77, 31, turns(.5, 4, q))
    for q in range(6):
        E, L, P, x, y = local(24, 50)
        m = np.zeros(x.shape, bool)
        for s in (0, 7):
            pts = [(i * 8, 10 + s + 4 * np.sin(i * 1.5 - q * 1.047 + s) * min(1, i / 2)) for i in range(7)]
            for a, b in zip(pts, pts[1:]):
                m |= L(*a, *b, 1.4)
        p.over(m, grow(m) & ~m, 143, 54, turns(1, 6, q), depth=.8)


write(__file__, 'Ink Fan', 'A desk fan on a warm afternoon, a ribbon flying from it.', ['fan', 'still life'], paint, 24)
