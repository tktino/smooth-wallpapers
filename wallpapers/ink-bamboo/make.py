#!/usr/bin/env python3
"""Bamboo moving in a light wind. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 13, 50), 128, 52, 20)
    r = np.random.default_rng(5)
    for cx in (20, 48, 66, 84, 172, 190, 206, 232):
        w = int(r.integers(3, 5))
        stalk = (np.abs(X - cx - (Y - 80) * .03) <= w) & (Y >= 10)
        v = put(p, v, stalk, .65 if cx % 4 else .9, .18)
        v = np.where(stalk & ((Y + cx) % 22 < 2), 0 if not p.night else .8, v)
    v = land(p, v, 140 + noise(2, X) * 3, .25, .08)
    p.ground(v)
    def sprig(q, flip, seed):
        y, x = grid(36, 44)
        sway = (0, 1, 2, 1, 0, -1, -2, -1)[q]
        m = seg(2, 8, 20, 12, .8, y, x)
        for ax, ay, ang, ln in ((8, 9, 62, 16), (14, 11, 40, 20), (20, 12, 78, 17), (20, 12, 15, 18), (11, 10, 100, 12)):
            a = np.radians(ang + sway * 3 + seed)
            bx, by = ax + ln * np.cos(a), ay + ln * np.sin(a)
            nx, ny = -np.sin(a) * 2.2, np.cos(a) * 2.2
            m |= poly([(ax, ay), ((ax + bx) / 2 + nx, (ay + by) / 2 + ny), (bx, by), ((ax + bx) / 2 - nx, (ay + by) / 2 - ny)], y, x)
        return m[:, ::-1] if flip else m
    for i, (col, row, flip) in enumerate(((86, 36, False), (130, 58, True), (68, 82, False), (142, 96, True), (88, 112, False), (150, 26, True))):
        for q in range(8):
            thing(p, sprig(q, flip, i * 3), col, row, 1.0, turns(3, 8, (q + i) % 8))
    drift(p, "birds", 60, 24, 8)


write(__file__, 'Ink Bamboo', 'Bamboo moving in a light wind.', ['bamboo', 'forest'], paint, 24)
