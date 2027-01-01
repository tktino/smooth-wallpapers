#!/usr/bin/env python3
"""A kite tugging above the hills. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 16, 60)
    v = land(p, v, 112 + noise(15, X) * 10, .3, .09)
    v = land(p, v, 132 - ((X - 90) / 90) ** 2 * -8, .06, .04)
    v = put(p, v, ellipse(86, 118, 3, 3.5) | seg(86, 121, 86, 130, 2) | seg(86, 130, 83, 136, .8) | seg(86, 130, 89, 136, .8) | seg(86, 123, 93, 119, .8), 1, .8)
    p.ground(v)
    drift(p, "clouds", 34, seed=2)
    for q in range(8):
        y, x = grid(120, 100)
        dx, dy = 5 * np.sin(q / 8 * 2 * np.pi), 3 * np.sin(q / 8 * 4 * np.pi)
        cx, cy = 62 + dx, 22 + dy
        kite = poly([(cx, cy - 15), (cx + 11, cy - 2), (cx, cy + 17), (cx - 11, cy - 2)], y, x)
        line = seg(1, 101, 30, 70 + dy / 2, .4, y, x) | seg(30, 70 + dy / 2, cx, cy + 3, .4, y, x)
        tail = np.zeros(y.shape, bool)
        pts = [(cx + i * 5 + 3 * np.sin(q * .78 + i), cy + 17 + i * 6) for i in range(6)]
        for a, b in zip(pts, pts[1:]):
            tail |= seg(*a, *b, .5, y, x) | ellipse(b[0], b[1], 2.2, 1.2, y, x)
        cross = (np.abs(x - cx) < .7) & kite | (np.abs(y - cy + 2) < .7) & kite
        m = kite | line | tail
        ink = (kite & grow(~kite)) | cross | line | tail | (kite & ((x - cx) * (y - cy + 2) > 0))
        p.over(ink, kite & ~ink, 93, 18, turns(3, 8, q), halo=1)


write(__file__, 'Ink Kite', 'A kite tugging above the hills.', ['kite', 'wind'], paint, 24)
