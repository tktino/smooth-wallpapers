#!/usr/bin/env python3
"""A dog asleep in front of the fire. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.12 + 0 * Y) if not p.night else .18 * np.clip(1 - np.hypot(X - 128, Y - 100) / 70, 0, 1)
    v = np.where(Y < 22, np.clip((22 - Y) / 22, 0, 1) if not p.night else 0, v)
    wall = (X >= 76) & (X < 180) & (Y >= 48) & (Y < 122)
    v = put(p, v, wall, .3, .16)
    v = np.where(wall & ((Y.astype(int) % 8 == 0) | ((X.astype(int) + (Y.astype(int) // 8) * 7) % 16 == 0)), .8 if not p.night else .4, v)
    v = put(p, v, (X >= 70) & (X < 186) & (Y >= 42) & (Y < 50), .95, .45)
    mouth = (X >= 100) & (X < 156) & (Y >= 78) & (Y < 118) | ellipse(128, 78, 28, 12) & (Y < 79)
    v = put(p, v, mouth, 1, .02)
    v = put(p, v, seg(110, 114, 146, 108, 3) | seg(110, 108, 146, 114, 3), .5, .5)
    v = put(p, v, Y >= 122, .45, .08)
    v = np.where((Y >= 122) & (X % 22 < 1), .8 if not p.night else .3, v)
    v = put(p, v, ellipse(128, 146, 50, 13), .7, .2)
    v = put(p, v, (np.abs(X - 96) < 5) & (Y >= 28) & (Y < 42), .9, .4)
    v = put(p, v, ellipse(156, 32, 9, 9), 0, .7)
    v = np.where(seg(156, 32, 156, 27, .6) | seg(156, 32, 160, 34, .6), 1 if not p.night else 0, v)
    p.ground(v)
    for q in range(6):
        E, L, P, x, y = local(34, 34)
        m = np.zeros(x.shape, bool)
        for cx, h, w, ph in ((17, 30, 8, 0), (9, 18, 5, 2), (25, 22, 5, 4)):
            top = 31 - h * (1 + .2 * np.sin(q * 1.05 + ph))
            m |= P([(cx - w, 28), (cx + 3 * np.sin(q * 1.3 + ph), top), (cx + w, 28), (cx, 33)])
        core = E(17, 27, 3.5, 6)
        p.over(m & ~core & dither(np.full(x.shape, .25 if not p.night else .8)) | core & grow(~core) | m & grow(~m), m, 111, 78, turns(1, 6, q))
    for q in range(8):
        E, L, P, x, y = local(34, 66)
        br = (0, 0, 1, 2, 2, 1, 0, 0)[q]
        m = E(38, 22 - br / 2, 22, 10 + br / 2) | E(15, 25, 10, 8) | E(8, 28, 6, 4.5) | E(52, 27, 10, 6) | L(56, 29, 38, 31, 2)
        ear = E(19, 22, 4, 8)
        ink = m & grow(~m) | ear | E(4, 27, 1.8, 1.8) | L(9, 23, 13, 23, .6) | m & dither(np.full(x.shape, .15))
        p.over(ink, m & ~ink, 95, 120, turns(4, 8, q), halo=1)
    E, L, P, x, y = local(9, 8)
    zed = L(1, 1, 6, 1, .6) | L(6, 1, 1, 7, .6) | L(1, 7, 6, 7, .6)
    for ph in (0, .33, .66):
        rise(p, zed, 92, 116, 84, 6, ph, sway=3)


write(__file__, 'Ink Hearth', 'A dog asleep in front of the fire.', ['dog', 'fire'], paint, 24)
