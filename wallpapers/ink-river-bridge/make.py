#!/usr/bin/env python3
"""An old bridge over a slow river, a paper boat going under. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 23, 60), 128, 46, 12)
    for cx, h in ((30, 40), (46, 28), (214, 46), (232, 30), (60, 20), (196, 24)):
        v = put(p, v, seg(cx, 100, cx, 100 - h * .5, 1) | ellipse(cx, 100 - h * .7, 8, h * .4), .55, .14)
    v = water(p, v, 106)
    deck = lambda: 78 + ((X - 128) / 70) ** 2 * 24
    arch = ellipse(128, 118, 34, 30)
    bridge = (Y >= deck()) & (Y < 112) & ~arch & (np.abs(X - 128) < 80)
    v = put(p, v, bridge, .35, .22)
    v = np.where(bridge & ((Y.astype(int) % 6 == 0) | ((X.astype(int) + (Y.astype(int) // 6) * 5) % 11 == 0)), .8 if not p.night else .45, v)
    rail = (np.abs(Y - deck() + 9) < 1) & (np.abs(X - 128) < 76) | (np.abs(X % 9 - 4) < 1) & (Y > deck() - 9) & (Y < deck()) & (np.abs(X - 128) < 76)
    v = np.where(rail, 1 if not p.night else .7, v)
    p.ground(v)
    y, x = grid(16, 30)
    boat = poly([(1, 8), (29, 8), (22, 15), (8, 15)], y, x) | poly([(15, 0), (22, 8), (8, 8)], y, x)
    travel(p, boat, 120, 48, -60, 290, fill=.15, bob=True)
    drift(p, "clouds", 24, seed=14)
    waves(p, (134, 148))


write(__file__, 'Ink Bridge', 'An old bridge over a slow river, a paper boat going under.', ['bridge', 'river'], paint, 48)
