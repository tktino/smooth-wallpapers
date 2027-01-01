#!/usr/bin/env python3
"""Rain on a pond, rings opening on the water. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    n = p.night
    sky = np.clip((30 - Y) / 30, 0, 1) if not n else 0 * Y
    v = (1 - (1 - sky) * (1 - .06)) if not n else np.clip((Y - 5) / 60, 0, 1) * .05
    bank = 44 + noise(3, X) * 5
    crowns = Y > bank - 7 - 6 * np.abs(noise(9, X, (9, 17, 31)))
    v = np.where(crowns & (Y < 52), .55 if not n else .18, v)
    water = Y >= 52
    v = np.where(water, (.10 + .28 * np.clip(1 - (Y - 52) / 26, 0, 1)) * (1 if not n else .35), v)
    v = np.where(water & (Y.astype(int) % 5 == 0) & (np.sin(X * 2 * np.pi * 9 / W + Y * 1.7) > .55), .8 if not n else .3, v)
    for cx, cy, rx in ((92, 110, 18), (164, 128, 23), (158, 78, 9), (30, 90, 13), (226, 96, 11)):
        pad = ellipse(cx, cy, rx, rx * .36) & ~poly([(cx, cy), (cx + rx, cy - rx * .3), (cx + rx, cy + rx * .05)])
        v = np.where(grow(pad, 2), 1 if not n else 0, v)
        v = np.where(grow(pad, 1), 0 if not n else .9, v)
        v = np.where(pad, .86 if not n else .22, v)
        v = np.where((seg(cx, cy, cx - rx * .8, cy, .5) | seg(cx, cy, cx - rx * .4, cy - rx * .25, .5) | seg(cx, cy, cx - rx * .4, cy + rx * .25, .5)) & pad, 0 if not n else .8, v)
    flower = ellipse(90, 105, 7, 4) | poly([(83, 105), (85, 95), (90, 103)]) | poly([(87, 103), (91, 92), (95, 103)]) | poly([(91, 104), (97, 96), (97, 106)])
    v = np.where(grow(flower), 1 if not n else 0, v)
    v = np.where(flower, 0 if not n else 1, v)
    for x, top, lean in ((70, 70, -3), (74, 58, 2), (79, 76, 4), (182, 62, -4), (187, 74, 2)):
        stem = seg(x, 112 if x < 128 else 104, x + lean, top, .6)
        head = seg(x + lean, top, x + lean * .85, top + 11, 2)
        v = np.where(grow(stem | head), 0, v)
        v = np.where(stem | head, 1 if not n else .75, v)
    p.ground(v)
    # rings that open where a drop has landed
    for k, (cx, cy) in enumerate(((112, 88), (142, 104), (100, 126), (150, 134), (132, 70), (92, 72))):
        for q in range(6):
            y, x = grid(17, 41)
            rx = 3 + q * 3.2
            ring = ellipse(20, 8, rx, rx * .38, y, x) & ~ellipse(20, 8, rx - 1.3, rx * .38 - 1.1, y, x)
            if q > 3:
                ring &= (x.astype(int) + y.astype(int)) % 2 == 0
            slot = (q + k * 2) % 12
            p.over(ring, grow(ring) & ~ring, cx - 20, cy - 8, turns(3, 12, slot))
    # rain, in four pictures that take turns
    r = np.random.default_rng(5)
    drops = [(int(r.integers(64)), int(r.integers(24))) for _ in range(9)]
    for q in range(8):
        y, x = grid(96, 64)
        m = np.zeros(y.shape, bool)
        for dx, dy in drops:
            for base in range(0, 96, 24):
                top = base + (dy + q * 3) % 24
                m |= (x == (dx - ((dy + q * 3) % 24) // 6) % 64) & (y >= top) & (y < top + 6)
        p.over(m, grow(m) & ~m if not n else None, 0, 36, turns(1, 8, q), tile=True, depth=.8)


write(__file__, 'Ink Pond', 'Rain on a pond, rings opening on the water.', ['rain', 'pond', 'water'], paint, 24)
