#!/usr/bin/env python3
"""A sea turtle rowing slowly through the water. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.08 + .5 * np.clip((Y - 20) / 140, 0, 1)) if not p.night else 0 * Y
    v = np.where(Y < 16, 1 if not p.night else 0, v)
    v = np.where((np.sin(X * 6.283 * 6 / W + Y * .09) > .94) & (Y < 70), .0 if not p.night else .16, v)
    v = land(p, v, 140 + noise(4, X) * 6, .06, .14)
    for cx, h in ((70, 34), (84, 22), (176, 40), (192, 26), (24, 30), (230, 36)):
        v = put(p, v, seg(cx, 145, cx, 145 - h, 2.5) | seg(cx, 145 - h * .5, cx - 9, 145 - h * .8, 2) | seg(cx, 145 - h * .35, cx + 9, 145 - h * .7, 2), .8, .35)
    p.ground(v)
    for q in range(8):
        E, L, P, x, y = local(58, 74)
        a = np.sin(q / 8 * 6.283)
        shell = E(34, 28, 22, 15)
        m = shell | E(62, 26, 8, 6) | L(46, 20, 58 - 6 * a, 6 + 3 * a, 4) | L(46, 36, 58 - 6 * a, 50 - 3 * a, 4) | L(18, 20, 8, 14 + 3 * a, 3) | L(18, 36, 8, 42 - 3 * a, 3)
        plates = shell & ((np.abs((x % 11) - 5) < .8) | (np.abs(y - 28 - 4 * np.sin(x / 3.5)) < .8)) | E(64, 24, 1.4, 1.4)
        ink = m & grow(~m) | plates | m & ~shell & dither(np.full(x.shape, .7)) & ~plates
        yy = {"what": "y", "every": 12, "keys": [[i / 8, snap((0, -2, -3, -2, 0, 2, 3, 2, 0)[i])] for i in range(9)], "ease": "step"}
        p.over(ink, m & ~ink, 91, 56, [turns(3, 8, q), yy], halo=1)
    E, L, P, x, y = local(7, 7)
    for col, ph in ((78, 0), (170, .35), (156, .7)):
        rise(p, E(3, 3, 3, 3) & ~E(3, 3, 1.8, 1.8), col, 136, 14, 8, ph)


write(__file__, 'Ink Turtle', 'A sea turtle rowing slowly through the water.', ['turtle', 'sea'], paint, 24)
