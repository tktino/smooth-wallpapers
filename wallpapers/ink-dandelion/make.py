#!/usr/bin/env python3
"""A dandelion giving its seeds to the wind. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 14, 70), 170, 42, 10)
    v = land(p, v, 124 + noise(3, X) * 7, .14, .05)
    r = np.random.default_rng(9)
    for _ in range(260):
        gx, gy = int(r.integers(W)), int(r.integers(128, 165))
        v = np.where(seg(gx, gy, gx + int(r.integers(-4, 5)), gy - int(r.integers(8, 20)), .5), 1 if not p.night else .5, v)
    for cx, cy, rr, full in ((100, 78, 21, 1.0), (152, 100, 13, .6)):
        v = np.where(seg(cx, cy, cx + 5, 150, 1.4), 1 if not p.night else .6, v)
        for i in range(34):
            a, rad = i * 2.4, rr * (.55 + .45 * ((i * 7) % 11) / 10)
            if (i % 5) / 5 < full:
                ex, ey = cx + rad * np.cos(a), cy + rad * np.sin(a)
                v = np.where(seg(cx, cy, ex, ey, .35), .7 if not p.night else .45, v)
                v = np.where(ellipse(ex, ey, 2, 2), 1 if not p.night else .95, v)
        v = put(p, v, ellipse(cx, cy, 3.5, 3.5), 1, .9)
    p.ground(v)
    y, x = grid(13, 11)
    seed = seg(5, 5, 5, 12, .5, y, x)
    for dx, dy in ((-5, -2), (-3, -5), (0, -5), (3, -5), (5, -2)):
        seed |= seg(5, 5, 5 + dx, 5 + dy, .4, y, x)
    for i, ph in enumerate((0, .17, .33, .5, .66, .83)):
        moves = [{"what": "x", "every": 24, "keys": [[0, 0], [1, snap(150)]], "ease": "line", "phase": ph},
                 {"what": "y", "every": 24, "keys": [[j / 8, -snap(round(j * 8.5 + 4 * np.sin(j + i)))] for j in range(9)], "ease": "line", "phase": ph},
                 {"what": "alpha", "every": 24, "keys": [[0, 0], [.04, 1], [.9, 0], [1, 0]], "ease": "step", "phase": ph}]
        thing(p, seed, 104 + i * 3, 70 - i % 3 * 5, 1.0, moves)


write(__file__, 'Ink Dandelion', 'A dandelion giving its seeds to the wind.', ['meadow', 'flower'], paint, 24)
