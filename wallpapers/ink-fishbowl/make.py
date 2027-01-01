#!/usr/bin/env python3
"""One goldfish going round its bowl. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.16 + 0 * Y) if not p.night else 0 * Y
    v = np.where(Y < 24, np.clip((24 - Y) / 24, 0, 1) if not p.night else 0, v)
    v = np.where((X % 18 < 6) & (Y < 132), .28 if not p.night else .08, v)
    v = put(p, v, Y >= 132, .7, .12)
    bowl = ellipse(128, 90, 48, 44) & (Y > 55) & (Y < 132)
    v = put(p, v, bowl, .02, .02)
    v = put(p, v, ellipse(128, 55, 27, 5), .02, .4)
    v = np.where(bowl & (np.abs(Y - 64) < .8), 1 if not p.night else .6, v)
    v = np.where(bowl & ~ellipse(124, 92, 42, 39) & (X < 106) & (Y < 104), .35, v)
    for k, (cx, cy, r) in enumerate(((108, 126, 7), (122, 128, 5), (136, 127, 8), (150, 125, 6))):
        v = put(p, v, ellipse(cx, cy, r, r * .6) & bowl, .5 + .1 * k, .4)
    for cx, h in ((148, 34), (154, 24), (102, 22)):
        v = put(p, v, seg(cx, 122, cx + 3, 122 - h / 2, 1.5) | seg(cx + 3, 122 - h / 2, cx - 1, 122 - h, 1.2), .9, .45)
    p.ground(v)
    for q in range(48):
        a = q / 48 * 6.283
        face = -1 if np.sin(a) > 0 else 1
        E, L, P, x, y = local(21, 31)
        cx = 15
        flick = 2 * np.sin(q * 1.57)
        m = E(cx + face * 3, 10, 9, 6) | P([(cx - face * 4, 10), (cx - face * 13, 3 + flick), (cx - face * 10, 10), (cx - face * 13, 17 + flick)])
        eye = E(cx + face * 8, 8, 1.5, 1.5)
        col, row = round(128 + 24 * np.cos(a) - 15), round(94 + 10 * np.sin(2 * a) - 10)
        p.over(m & ~eye, grow(m) & ~m | eye, col, row, turns(24, 48, q)) if q % 1 == 0 else None
    E, L, P, x, y = local(7, 7)
    for col, ph in ((112, 0), (140, .5)):
        rise(p, E(3, 3, 2.5, 2.5) & ~E(3, 3, 1.4, 1.4), col, 118, 62, 6, ph, sway=1)


write(__file__, 'Ink Bowl', 'One goldfish going round its bowl.', ['fish', 'bowl'], paint, 24)
