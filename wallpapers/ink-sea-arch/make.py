#!/usr/bin/env python3
"""Waves running through an arch of rock. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 58, 80), 124, 84, 14)
    rock = poly([(70, 124), (76, 74), (92, 52), (120, 46), (150, 50), (170, 66), (184, 124), (156, 124), (150, 96), (136, 80), (116, 78), (104, 94), (100, 124)])
    v = put(p, v, rock, .65, .18)
    v = np.where(rock & (np.sin(Y * .5 + noise(3, X * 3) * 4) > .7), .95 if not p.night else .45, v)
    v = put(p, v, poly([(196, 124), (202, 84), (210, 82), (216, 124)]), .7, .16)
    v = water(p, v, 120)
    p.ground(v)
    for i, (cx, cy, rx, ry, t) in enumerate(((100, 30, 26, 8, 12), (166, 40, 18, 6, 8))):
        E, L, P, x, y = local(9, 17)
        m = L(8, 5, 4, 2, .8) | L(4, 2, 1, 5, .6) | L(8, 5, 12, 2, .8) | L(12, 2, 15, 5, .6)
        orbit(p, m, cx, cy, rx, ry, t, i * .5)
    for q in range(8):
        E, L, P, x, y = local(16, 120)
        m = np.zeros(x.shape, bool)
        for cx, ph in ((14, 0), (44, 3), (84, 5), (108, 2)):
            h = max(0, np.sin(q / 8 * 6.283 + ph))
            m |= E(cx, 12, 5 + 7 * h, 1 + 5 * h) & (y < 13) & dither(np.full(x.shape, .6))
        p.over(m, grow(m) & ~m, 68, 112, turns(4, 8, q))
    waves(p, (128, 140, 153))


write(__file__, 'Ink Arch', 'Waves running through an arch of rock.', ['coast', 'arch'], paint, 24)
