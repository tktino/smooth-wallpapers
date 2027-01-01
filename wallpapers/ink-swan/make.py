#!/usr/bin/env python3
"""A swan gliding past the reeds. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 34, 60), 166, 40, 12)
    v = land(p, v, 68 + noise(7, X) * 9, .35, .09)
    v = water(p, v, 82)
    for cx, top in ((64, 70), (70, 84), (76, 66), (186, 78), (192, 62), (198, 88)):
        v = put(p, v, seg(cx, 130, cx + 2, top, .7) | seg(cx + 2, top, cx + 2, top + 12, 2.2), 1, .55)
    p.ground(v)
    E, L, P, x, y = local(46, 60)
    m = E(30, 32, 22, 11) & (y < 40) | P([(40, 24), (58, 16), (50, 34)]) | L(14, 30, 8, 20, 4) | L(8, 20, 15, 9, 3) | E(16, 8, 5, 4) | P([(19, 7), (28, 10), (19, 12)])
    wing = L(22, 30, 46, 24, .7) | L(26, 34, 44, 31, .7)
    m = m
    travel(p, m, 74, 48, 270, -90, fill=.12, keep=None, bob=True)
    waves(p, (104, 122, 142))


write(__file__, 'Ink Swan', 'A swan gliding past the reeds.', ['swan', 'lake'], paint, 48)
