#!/usr/bin/env python3
"""Paper planes sailing out of a high window. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 56, 70), 150, 44, 15)
    v = land(p, v, 128 + noise(8, X) * 7, .3, .09)
    for cx, w, top in ((24, 28, 118), (70, 20, 132), (184, 30, 112), (222, 20, 126)):
        v = put(p, v, (X >= cx) & (X < cx + w) & (Y >= top), .7, .14)
        for wy in range(top + 6, 165, 10):
            for wx in range(cx + 3, cx + w - 4, 7):
                v = put(p, v, (X >= wx) & (X < wx + 3) & (Y >= wy) & (Y < wy + 5), .05, .7 if (wx + wy) % 4 == 0 else .02)
    p.ground(v)
    drift(p, "clouds", 30, 24, 21)
    def plane(n):
        E, L, P, x, y = local(int(n * .7) + 2, n + 2)
        top = P([(0, n * .2), (n, 0), (n * .35, n * .42)])
        under = P([(n * .35, n * .42), (n, 0), (n * .55, n * .65)])
        return (top & grow(~top)) | under & dither(np.full(x.shape, .7)) | under & grow(~under), top | under
    for n, row, t, ph in ((34, 60, 12, 0), (22, 38, 24, .35), (26, 92, 12, .55), (16, 22, 24, .8), (20, 108, 24, .1)):
        ink, body = plane(n)
        go = [{"what": "x", "every": t, "keys": [[0, 0], [1, snap(330)]], "ease": "line", "phase": ph},
              {"what": "y", "every": t, "keys": [[i / 8, snap((0, -6, -9, -5, 0, 5, 3, -2, 0)[i])] for i in range(9)], "ease": "line", "phase": ph}]
        p.over(ink, body & ~ink, -50, row, go, halo=1)


write(__file__, 'Ink Paper Planes', 'Paper planes sailing out of a high window.', ['paper plane', 'sky'], paint, 24)
