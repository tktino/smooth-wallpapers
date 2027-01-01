#!/usr/bin/env python3
"""An octopus curling and uncurling on the sea floor. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.05 + .45 * np.clip((Y - 30) / 130, 0, 1)) if not p.night else 0 * Y
    v = np.where(Y < 22, np.clip((22 - Y) / 22, 0, 1) if not p.night else 0, v)
    v = land(p, v, 130 + noise(8, X) * 5, .04, .16)
    for cx, cy, r in ((70, 134, 11), (192, 138, 15), (92, 148, 6), (168, 150, 7)):
        v = put(p, v, ellipse(cx, cy, r, r * .7), .65, .35)
    p.ground(v)
    for q in range(8):
        E, L, P, x, y = local(100, 110)
        a = q / 8 * 6.283
        m = E(55, 32 + np.sin(a), 22, 25)
        for i in range(6):
            base = 38 + i * 7
            px, py = base, 50
            for k in range(1, 11):
                side = (i - 2.5) / 2.5
                nx = base + side * k * 4.2 + 4 * np.sin(k * .7 + a + i * 1.7)
                ny = 50 + k * 4.6 - (k > 7) * (k - 7) * 6 * abs(side)
                m |= L(px, py, nx, ny, 4.6 - k * .36)
                px, py = nx, ny
        eyes = E(46, 38, 5, 5) | E(64, 38, 5, 5)
        pupils = E(46, 39, 2.2, 2.2) | E(64, 39, 2.2, 2.2)
        ink = m & ~eyes & dither(np.full(x.shape, .82)) | m & grow(~m) | pupils | eyes & grow(~eyes)
        p.over(ink, m & ~ink, 73, 40, turns(4, 8, q), halo=1)
    E, L, P, x, y = local(7, 7)
    for col, ph in ((80, .1), (180, .5), (164, .8)):
        rise(p, E(3, 3, 3, 3) & ~E(3, 3, 1.8, 1.8), col, 128, 16, 8, ph)


write(__file__, 'Ink Octopus', 'An octopus curling and uncurling on the sea floor.', ['octopus', 'sea'], paint, 24)
