#!/usr/bin/env python3
"""A fox sitting in the snow, its tail keeping warm. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 32, 60), 84, 42, 11)
    for cx in range(5, 256, 17):
        h = 24 + (cx * 5) % 26
        v = put(p, v, poly([(cx, 106 - h), (cx + 8, 106), (cx - 8, 106)]), .6, .09)
    v = land(p, v, 106 + noise(3, X) * 4, .0, .16)
    body = ellipse(126, 118, 17, 21) & (Y < 137)
    head = ellipse(126, 87, 14, 12) | poly([(113, 83), (114, 64), (125, 76)]) | poly([(127, 76), (138, 64), (139, 83)])
    v = put(p, v, body | head, .72, .45)
    v = put(p, v, poly([(115, 90), (126, 103), (137, 90), (126, 93)]) | ellipse(126, 120, 7, 16) & body, .0, .9)
    for cx in (120, 132):
        v = np.where(ellipse(cx, 85, 1.8, 1.8), 1 if not p.night else 0, v)
    v = np.where(ellipse(126, 97, 2.5, 2), 1 if not p.night else 0, v)
    p.ground(v)
    for q in range(8):
        E, L, P, x, y = local(34, 56)
        a = np.sin(q / 8 * 6.283)
        m = E(12, 22, 12, 9) | E(26, 24 - a, 11, 8) | E(38, 24 - 2 * a, 9, 6) | E(47, 22 - 4 * a, 7, 4.5)
        tip = (x > 40) & m
        ink = m & ~tip | tip & grow(~m)
        p.over(ink & dither(np.full(x.shape, .8)) | m & grow(~m), m & ~ink, 128, 108, turns(4, 8, q), halo=1)
    weather(p, "snow", 22, 3, h=120)


write(__file__, 'Ink Fox', 'A fox sitting in the snow, its tail keeping warm.', ['fox', 'winter'], paint, 24)
