#!/usr/bin/env python3
"""A duck leading her ducklings across the pond. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 35, 50), 92, 40, 11)
    v = land(p, v, 62 + noise(9, X) * 7, .5, .12)
    v = water(p, v, 76)
    for cx, cy in ((70, 140), (178, 98), (204, 146), (46, 100)):
        v = put(p, v, ellipse(cx, cy, 14, 4) & ~poly([(cx, cy), (cx + 15, cy - 4), (cx + 15, cy + 1)]), .75, .3)
    p.ground(v)
    E, L, P, x, y = local(30, 140)
    m = E(112, 19, 17, 8) | E(126, 9, 7, 7) | P([(132, 8), (140, 11), (132, 13)]) | P([(96, 12), (104, 17), (98, 23)])
    eyes = E(128, 7, 1.3, 1.3)
    for cx in (14, 40, 66):
        m |= E(cx, 22, 8, 5) | E(cx + 7, 16, 4.5, 4.5) | P([(cx + 11, 15), (cx + 15, 17), (cx + 11, 18)])
        eyes |= E(cx + 8, 15, 1, 1)
    travel(p, m, 96, 48, -150, 300, fill=1.0, keep=eyes, bob=True)
    waves(p, (126, 150))


write(__file__, 'Ink Ducklings', 'A duck leading her ducklings across the pond.', ['duck', 'pond'], paint, 48)
