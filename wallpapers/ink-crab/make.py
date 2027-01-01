#!/usr/bin/env python3
"""A crab walking sideways along the tide line. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 37, 60), 150, 44, 18)
    v = water(p, v, 86)
    shore = 112 + noise(5, X) * 3
    v = land(p, v, shore, .04, .10)
    r = np.random.default_rng(4)
    for _ in range(220):
        gx, gy = int(r.integers(W)), int(r.integers(118, 165))
        v = np.where((X == gx) & (Y == gy), .8 if p.night else 1, v)
    for cx, cy in ((76, 146), (184, 136)):
        v = put(p, v, ellipse(cx, cy, 6, 5) & (Y < cy + 3), .3, .5)
        v = np.where(seg(cx, cy + 2, cx - 4, cy - 3, .4) | seg(cx, cy + 2, cx, cy - 5, .4) | seg(cx, cy + 2, cx + 4, cy - 3, .4), 1 if not p.night else .1, v)
    p.ground(v)
    for q in range(4):
        E, L, P, x, y = local(30, 46)
        s = (0, 2, 0, -2)[q]
        m = E(23, 19, 12, 8) | L(18, 13, 17, 8, 1) | L(28, 13, 29, 8, 1) | E(17, 7, 2.5, 2.5) | E(29, 7, 2.5, 2.5)
        for side in (-1, 1):
            m |= L(23 + side * 10, 16, 23 + side * 17, 10 - s * .5, 2) | E(23 + side * 18, 8 - s * .5, 4.5, 4.5) & ~P([(23 + side * 18, 8), (23 + side * 14, 1), (23 + side * 22, 1)])
            for k in range(3):
                m |= L(23 + side * 9, 20 + k * 2, 23 + side * (16 + s * (k % 2 * 2 - 1) * .6), 21 + k * 3, .9) | L(23 + side * (16 + s * (k % 2 * 2 - 1) * .6), 21 + k * 3, 23 + side * (18 + s * (k % 2 * 2 - 1) * .6), 27 + k, .9)
        go = {"what": "x", "every": 48, "keys": [[0, 0], [.5, snap(70)], [1, 0]], "ease": "line"}
        p.over(m, None, 68, 116, [turns(1, 4, q), go], halo=1)
    waves(p, (92, 102))
    drift(p, "birds", 30, 24, 3)


write(__file__, 'Ink Crab', 'A crab walking sideways along the tide line.', ['crab', 'beach'], paint, 48)
