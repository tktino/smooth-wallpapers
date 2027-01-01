#!/usr/bin/env python3
"""Wind turbines turning on the ridges. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 51, 60), 84, 38, 10)
    v = land(p, v, 92 + noise(3, X) * 10, .22, .07)
    for cx, top, base in ((108, 50, 94), (168, 62, 100), (52, 66, 96), (216, 56, 98)):
        v = put(p, v, seg(cx, base + 6, cx, top, 1.2), 1, .7)
    v = land(p, v, 118 + noise(7, X) * 8, .45, .11)
    v = land(p, v, 142 + noise(9, X) * 4, .05, .05)
    v = grass(v, p, 146)
    p.ground(v)
    for q in range(8):
        for cx, top, n, t in ((108, 50, 34, 2), (168, 62, 26, 3), (52, 66, 22, 2), (216, 56, 30, 3)):
            E, L, P, x, y = local(n * 2 + 3, n * 2 + 3)
            c = n + 1
            m = E(c, c, 2.5, 2.5)
            for k in range(3):
                a = k * 2.094 + q / 8 * 2.094
                ux, uy = np.cos(a), np.sin(a)
                m |= P([(c, c), (c + ux * n * .35 - uy * 3, c + uy * n * .35 + ux * 3), (c + ux * n, c + uy * n)])
            p.over(m, grow(m) & ~m, cx - c, top - c, turns(t, 8, q))
    drift(p, "clouds", 24, 24, 13)


write(__file__, 'Ink Turbines', 'Wind turbines turning on the ridges.', ['wind', 'hills'], paint, 24)
