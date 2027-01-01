#!/usr/bin/env python3
"""A metronome keeping a slow time on top of a piano. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.1 + 0 * Y) if not p.night else 0 * Y
    v = np.where(Y < 22, np.clip((22 - Y) / 22, 0, 1) if not p.night else 0, v)
    v = put(p, v, Y >= 122, .95, .16)
    for k in range(0, 256, 9):
        v = put(p, v, (X >= k) & (X < k + 8) & (Y >= 134), 0, .8)
        if k // 9 % 7 not in (2, 6):
            v = put(p, v, (X >= k + 6) & (X < k + 11) & (Y >= 134) & (Y < 150), 1, .02)
    body = poly([(112, 44), (144, 44), (160, 122), (96, 122)])
    v = put(p, v, body, .75, .3)
    v = put(p, v, poly([(119, 52), (137, 52), (146, 100), (110, 100)]), .0, .05)
    for k in range(56, 98, 6):
        v = np.where((np.abs(Y - k) < .8) & (np.abs(X - 128) < 4), 1 if not p.night else .7, v)
    v = put(p, v, ellipse(128, 111, 4, 4), 0, .9)
    for cx, cy in ((186, 74), (70, 60)):
        v = put(p, v, (np.abs(X - cx) < 16) & (np.abs(Y - cy) < 20), .9, .4)
        v = put(p, v, (np.abs(X - cx) < 12) & (np.abs(Y - cy) < 16), .02, .06)
        v = put(p, v, ellipse(cx, cy - 2, 5, 5) | poly([(cx - 10, cy + 14), (cx, cy + 3), (cx + 10, cy + 14)]), .8, .5)
    p.ground(v)
    for q in range(16):
        E, L, P, x, y = local(80, 84)
        a = np.radians(26 * np.sin(q / 16 * 6.283))
        bx, by = 42 + 72 * np.sin(a), 76 - 72 * np.cos(a)
        m = L(42, 76, bx, by, .9) | E(42 + 50 * np.sin(a), 76 - 50 * np.cos(a), 5, 5) | E(42, 76, 3, 3)
        p.over(m, grow(m) & ~m, 86, 22, turns(2, 16, q))
    E, L, P, x, y = local(13, 11)
    note = E(3, 10, 3, 2.4) | L(5.5, 10, 5.5, 1, .7) | L(5.5, 1, 9, 4, 1)
    for col, ph in ((92, .1), (160, .6)):
        rise(p, note, col, 70, 10, 8, ph, sway=3)


write(__file__, 'Ink Metronome', 'A metronome keeping a slow time on top of a piano.', ['music', 'still life'], paint, 24)
