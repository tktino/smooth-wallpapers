#!/usr/bin/env python3
"""A whale passing through the deep. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.12 + .6 * np.clip((Y - 20) / 140, 0, 1)) if not p.night else .02 + 0 * Y
    v = np.where(Y < 14, 1 if not p.night else 0, v)
    v = np.where((np.sin(X * 2 * np.pi * 7 / W + Y * .05) > .93) & (Y < 80), .02 if not p.night else .18, v)
    v = land(p, v, 142 + noise(5, X) * 6, .9, .2)
    for cx in (70, 78, 172, 186, 30, 222):
        v = put(p, v, ellipse(cx + 2 * np.sin(Y / 6), 144, 2.5, 26) & (Y > 112), .95, .35)
    p.ground(v)
    y, x = grid(44, 100)
    body = ellipse(40, 22, 36, 15, y, x) | poly([(60, 10), (88, 20), (88, 24), (60, 35)], y, x)
    tail = poly([(85, 22), (99, 8), (95, 22), (99, 36)], y, x)
    fin = poly([(34, 30), (50, 43), (46, 30)], y, x)
    belly = body & (y > 27) & ((x + y) % 6 < 2) & (x < 55)
    m = body | tail | fin
    travel(p, m, 58, 48, -130, 300, keep=belly | ellipse(16, 19, 2, 2, y, x), bob=True)
    y, x = grid(9, 14)
    fish = ellipse(5, 4, 4, 2.5, y, x) | poly([(8, 4), (13, 1), (13, 7)], y, x)
    for i, (row, ph) in enumerate(((40, 0), (46, .06), (112, .5), (120, .55), (116, .61))):
        travel(p, fish, row, 24, 300, -60, phase=ph) if False else travel(p, fish[:, ::-1], row, 24, -30, 290, phase=ph)
    y, x = grid(7, 7)
    ring = ellipse(3, 3, 3, 3, y, x) & ~ellipse(3, 3, 1.8, 1.8, y, x)
    for col, ph in ((76, 0), (178, .4), (104, .7)):
        rise(p, ring, col, 138, 16, 12, ph)


write(__file__, 'Ink Whale', 'A whale passing through the deep.', ['whale', 'sea'], paint, 48)
