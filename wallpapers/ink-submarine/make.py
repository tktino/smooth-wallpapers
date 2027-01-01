#!/usr/bin/env python3
"""A small submarine looking around with its light. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.1 + .6 * np.clip((Y - 16) / 150, 0, 1)) if not p.night else 0 * Y
    v = np.where(Y < 14, 1 if not p.night else 0, v)
    v = np.where((Y > 14) & (Y < 16), 1 if not p.night else .7, v)
    v = land(p, v, 134 + noise(6, X * 2) * 10, .9, .16)
    for cx in (66, 74, 180, 192, 30, 228):
        v = put(p, v, ellipse(cx + 3 * np.sin(Y / 7), 140, 2, 30) & (Y > 104), 1, .4)
    p.ground(v)
    for q in range(4):
        E, L, P, x, y = local(52, 112)
        hull = E(38, 32, 28, 14) | (x >= 30) & (x < 46) & (y >= 12) & (y < 22) | L(40, 12, 40, 4, .8) | L(40, 4, 46, 4, .8)
        fan = E(7, 32, 2, (9, 5, 1.5, 5)[q])
        port = E(30, 31, 4, 4) | E(44, 31, 4, 4) | E(57, 31, 3, 3)
        beam = P([(66, 32), (110, 18), (110, 48)]) & dither(np.clip(.7 - (x - 66) / 70, 0, 1))
        m = hull | fan | L(8, 32, 14, 32, 1)
        ink = m & ~port & dither(np.full(x.shape, .85)) | m & grow(~m) | port & grow(~port)
        go = {"what": "x", "every": 48, "keys": [[0, 0], [1, snap(420)]], "ease": "line"}
        p.over(ink | beam if not p.night else ink, m & ~ink if not p.night else m & ~ink | beam, -130, 58, [turns(.5, 4, q), go, steps("y", 8, [0, 1, 2, 2, 2, 1, 0, 0])])
    E, L, P, x, y = local(9, 14)
    fish = E(8, 4, 4, 2.5) | P([(5, 4), (0, 1), (0, 7)])
    for row, ph in ((38, 0), (44, .05), (112, .5), (104, .56)):
        travel(p, fish[:, ::-1], row, 24, 290, -30, phase=ph)
    E, L, P, x, y = local(7, 7)
    for col, ph in ((86, .2), (172, .7)):
        rise(p, E(3, 3, 3, 3) & ~E(3, 3, 1.8, 1.8), col, 128, 14, 8, ph)


write(__file__, 'Ink Submarine', 'A small submarine looking around with its light.', ['submarine', 'sea'], paint, 48)
