#!/usr/bin/env python3
"""An airship drifting over the roofs. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 53, 60), 80, 36, 10)
    for k, cx in enumerate(range(0, 256, 21)):
        top = 106 + (k * 13) % 22
        v = put(p, v, (X >= cx) & (X < cx + 20) & (Y >= top), (.35, .75, .15)[k % 3], .10)
        v = put(p, v, poly([(cx - 1, top), (cx + 10, top - 9 - k % 4 * 3), (cx + 21, top)]), .9, .25)
        v = put(p, v, (X >= cx + 7) & (X < cx + 13) & (Y >= top + 8) & (Y < top + 16), 0 if k % 3 == 1 else .9, .8 if k % 2 else .02)
    v = put(p, v, (np.abs(X - 128) < 7) & (Y >= 70), .6, .16)
    v = put(p, v, poly([(118, 70), (128, 44), (138, 70)]), 1, .35)
    v = put(p, v, ellipse(128, 84, 5, 5), 0, .9)
    p.ground(v)
    drift(p, "clouds", 20, 24, 17)
    E, L, P, x, y = local(42, 96)
    bag = E(52, 17, 40, 15)
    fins = P([(22, 12), (4, 2), (12, 17), (4, 32), (22, 22)])
    car = (x >= 42) & (x < 66) & (y >= 32) & (y < 39)
    ribs = bag & ((np.abs(y - 11) < .7) | (np.abs(y - 23) < .7))
    m = bag | fins | car | L(46, 30, 46, 33, .6) | L(62, 30, 62, 33, .6)
    travel(p, m, 44, 48, 290, -110, fill=1.0, keep=(ribs | car & (x % 6 < 3) & (y >= 34) & (y < 37)), bob=True) if False else None
    go = {"what": "x", "every": 48, "keys": [[0, 0], [1, snap(-390)]], "ease": "line"}
    mm = m[:, ::-1]
    ink = mm & grow(~mm) | (ribs | fins | car)[:, ::-1] & ~((car & (x % 6 < 3) & (y >= 34) & (y < 37))[:, ::-1]) | mm & dither(np.full(x.shape, .18))
    p.over(ink, mm & ~ink, 270, 38, [go, steps("y", 8, [0, -1, -2, -2, -2, -1, 0, 0])], halo=1)


write(__file__, 'Ink Airship', 'An airship drifting over the roofs.', ['airship', 'city'], paint, 48)
