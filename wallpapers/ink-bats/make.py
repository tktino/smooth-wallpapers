#!/usr/bin/env python3
"""Bats leaving the towers of an old castle. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 41, 80), 128, 58, 26)
    v = land(p, v, 112 + ((X - 128) / 46) ** 2 * 14 + noise(4, X) * 2, .85, .12)
    castle = (X >= 104) & (X < 152) & (Y >= 88) & (Y < 118)
    for cx, top, w in ((100, 70, 8), (156, 74, 8), (128, 60, 10)):
        castle |= (np.abs(X - cx) <= w) & (Y >= top) & (Y < 118)
        castle |= poly([(cx - w - 3, top), (cx, top - 20), (cx + w + 3, top)])
    castle |= (X >= 104) & (X < 152) & (Y >= 83) & (Y < 88) & ((X.astype(int) // 5) % 2 == 0)
    v = put(p, v, castle, .92, .2)
    for cx, cy in ((100, 82), (156, 86), (128, 72), (114, 100), (142, 100)):
        v = put(p, v, (np.abs(X - cx) <= 2) & (np.abs(Y - cy) <= 4) | ellipse(cx, cy - 4, 2, 2), 0, .95)
    v = put(p, v, ellipse(128, 118, 8, 12) & (Y < 118), .1, .02)
    v = grass(v, p, 140)
    p.ground(v)
    for i, (row, t, ph, s, e) in enumerate(((30, 12, 0, -30, 290), (52, 12, .4, 280, -40), (40, 24, .7, -30, 290), (68, 12, .85, 280, -40), (24, 24, .2, 280, -40))):
        for q in range(2):
            E, L, P, x, y = local(11, 23)
            up = 3 if q == 0 else -2
            m = E(11, 6, 2.5, 3) | P([(9, 4), (1, 5 - up), (4, 6), (6, 8 - up * .5), (9, 8)]) | P([(13, 4), (21, 5 - up), (18, 6), (16, 8 - up * .5), (13, 8)]) | P([(9, 4), (10, 1), (11, 4)]) | P([(11, 4), (12, 1), (13, 4)])
            x_ = {"what": "x", "every": t, "keys": [[0, 0], [1, snap(e - s)]], "ease": "line", "phase": ph}
            y_ = steps("y", 4, [0, 1, 2, 1, 0, -1, -2, -1])
            p.over(m, grow(m) & ~m, s, row, [turns(1, 2, q), x_, y_], depth=.8)


write(__file__, 'Ink Castle', 'Bats leaving the towers of an old castle.', ['castle', 'bats'], paint, 24)
