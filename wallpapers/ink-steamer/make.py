#!/usr/bin/env python3
"""An old steamer on the horizon, trailing smoke. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 52, 70), 166, 42, 14)
    v = land(p, v, np.where(X < 96, 92 - np.clip((96 - X) * .22, 0, 14) - noise(5, X * 3), 999), .6, .14)
    v = water(p, v, 92)
    p.ground(v)
    drift(p, "clouds", 26, 24, 15)
    E, L, P, x, y = local(48, 100)
    hull = P([(16, 34), (96, 34), (86, 46), (24, 46)])
    house = (x >= 38) & (x < 76) & (y >= 24) & (y < 34)
    funnels = (x >= 46) & (x < 53) & (y >= 12) & (y < 24) | (x >= 62) & (x < 69) & (y >= 14) & (y < 24)
    smoke = E(40, 10, 5, 3.5) | E(28, 7, 7, 4.5) | E(12, 5, 9, 4.5)
    m = hull | house | funnels | L(84, 34, 84, 18, .6)
    wins = (y >= 27) & (y < 31) & (x % 7 < 3) & house | (y >= 37) & (y < 39) & (x % 9 < 3) & hull
    travel(p, m, 70, 48, -110, 290, keep=wins, bob=True)
    go = {"what": "x", "every": 48, "keys": [[0, 0], [1, snap(400)]], "ease": "line"}
    p.over(smoke & dither(np.full(x.shape, .45)) | smoke & grow(~smoke), smoke, -110, 70, [go, steps("y", 4, [0, -1, -1, 0, 0, 1, 1, 0])])
    waves(p, (100, 116, 134, 152))


write(__file__, 'Ink Steamer', 'An old steamer on the horizon, trailing smoke.', ['ship', 'sea'], paint, 48)
