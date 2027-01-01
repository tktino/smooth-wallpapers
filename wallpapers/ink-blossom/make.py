#!/usr/bin/env python3
"""Petals leaving a branch. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 12, 60), 146, 74, 24)
    branch = seg(40, 40, 96, 62, 4) | seg(96, 62, 128, 60, 3) | seg(128, 60, 158, 46, 2) | seg(96, 62, 112, 88, 2.2) | seg(112, 88, 134, 96, 1.4) | seg(78, 55, 88, 34, 1.8) | seg(128, 60, 146, 66, 1.3)
    v = put(p, v, branch, 1, .45)
    r = np.random.default_rng(7)
    for cx, cy in ((90, 34), (100, 54), (120, 56), (138, 52), (158, 44), (150, 66), (112, 88), (136, 96), (76, 48), (106, 78), (84, 66), (126, 92), (166, 50)):
        for _ in range(3):
            fx, fy = cx + int(r.integers(-9, 10)), cy + int(r.integers(-8, 9))
            flower = ellipse(fx, fy, 2.6, 2.6)
            for a in range(5):
                flower |= ellipse(fx + 3.2 * np.cos(a * 1.257), fy + 3.2 * np.sin(a * 1.257), 2.4, 2.4)
            v = put(p, v, flower, 0, .85)
            v = np.where(ellipse(fx, fy, 1.2, 1.2), .9 if not p.night else .2, v)
    v = land(p, v, 138 + noise(8, X) * 4, .2, .07)
    p.ground(v)
    weather(p, "petal", 10, 21, top=30, h=108)


write(__file__, 'Ink Blossom', 'Petals leaving a branch.', ['blossom', 'spring'], paint, 24)
