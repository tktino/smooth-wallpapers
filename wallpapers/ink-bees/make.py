#!/usr/bin/env python3
"""Bees coming and going from a hive in the orchard. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 39, 50), 88, 44, 12)
    v = put(p, v, seg(0, 30, 120, 40, 4) | seg(60, 34, 80, 22, 2), .95, .3)
    r = np.random.default_rng(3)
    for _ in range(90):
        v = put(p, v, ellipse(int(r.integers(0, 120)), int(r.integers(20, 50)), 5, 3), .65, .18)
    v = land(p, v, 132 + noise(3, X) * 3, .15, .06)
    hive = (ellipse(128, 70, 14, 10) | ellipse(128, 84, 23, 11) | ellipse(128, 99, 26, 11) | ellipse(128, 113, 22, 10) | ellipse(128, 124, 14, 7))
    v = put(p, v, seg(128, 36, 128, 62, 1.5), 1, .5)
    v = put(p, v, hive, .35, .35)
    v = np.where(hive & ((np.abs(Y - 77) < 1) | (np.abs(Y - 92) < 1) | (np.abs(Y - 106) < 1) | (np.abs(Y - 119) < 1)), 1 if not p.night else 0, v)
    v = put(p, v, ellipse(128, 102, 5, 6), 1, .02)
    v = grass(v, p, 136)
    p.ground(v)
    E, L, P, x, y = local(9, 11)
    bee = E(5, 5, 4, 3) | E(3, 2, 2, 1.5) | E(7, 2, 2, 1.5)
    stripes = (np.abs(x - 5) < .6) & E(5, 5, 4, 3)
    for i, (cx, cy, rx, ry, t) in enumerate(((100, 70, 16, 12, 6), (160, 88, 20, 16, 8), (150, 52, 14, 10, 4), (96, 112, 12, 14, 12), (172, 120, 18, 8, 6), (128, 66, 46, 30, 24))):
        orbit(p, bee, cx, cy, rx, ry, t, i * .17, n=24, keep=stripes)


write(__file__, 'Ink Hive', 'Bees coming and going from a hive in the orchard.', ['bees', 'garden'], paint, 24)
