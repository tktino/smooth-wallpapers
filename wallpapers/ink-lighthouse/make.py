#!/usr/bin/env python3
"""A lighthouse on its rock, the sea moving and gulls going by; at night the light comes round. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

Y, X = fine()                                                    # the finer dot


def paint(p):
    n = p.night
    v = np.clip((34 - Y) / 34, 0, 1) + .04 if not n else 0 * Y
    if n:
        r = np.random.default_rng(2)
        for _ in range(70):
            v[ellipse(r.uniform(0, W), r.uniform(4, 80), .6, .6)] = 1
    sea = Y >= 96
    v = np.where(sea, (.34 + .3 * np.clip((Y - 96) / 54, 0, 1)) * (1 if not n else .25), v)
    v = np.where((Y >= 96) & (Y < 97), 1 if not n else .6, v)
    rock = poly([(112, 118), (126, 96), (138, 90), (156, 92), (166, 102), (184, 118)])
    face = np.where(X > 148 + noise(4, Y * 6) * 3, .82, .55) * (1 if not n else .35)
    v = np.where(grow(rock, 2) & sea, 0 if not n else .7, v)
    v = np.where(rock, face, v)
    v = np.where(grow(rock) & ~rock & (Y < 97), 1 if not n else .8, v)
    tower = poly([(138, 92), (142, 40), (153, 40), (157, 92)])
    v = np.where(grow(tower), 1 if not n else 0, v)
    v = np.where(tower, np.where(X > 150, .45, 0.0) if not n else np.where(X > 150, .12, .5), v)
    for a, b in ((50, 59), (70, 79)):
        v = np.where(tower & (Y >= a) & (Y < b), .9 if not n else .15, v)
    gallery = poly([(138, 40), (157, 40), (156, 37), (139, 37)])
    lamp = (X >= 142) & (X <= 153) & (Y >= 29) & (Y < 37)
    roof = poly([(140, 29), (147.5, 20), (155, 29)])
    door = (X >= 145) & (X <= 150) & (Y >= 82) & (Y < 91)
    for m, t in ((gallery, 1), (lamp, 0 if not n else 1), (roof, 1), (door, 1 if not n else .0)):
        v = np.where(grow(m), 1 if not n else 0, v)
        v = np.where(m, t, v)
    v = np.where(lamp & ((X == 142) | (X == 147) | (X == 153)), 1 if not n else 0, v)
    p.ground(v)
    if n:                                                     # the beam, sweeping up and down the left and the right
        for q, (side, ang) in enumerate([(-1, -10), (-1, -2), (-1, 6), (-1, 14), (1, 14), (1, 6), (1, -2), (1, -10)]):
            y, x = grid(72, 72)
            ox = 71 if side < 0 else 0
            d = np.hypot(x - ox, y - 30)
            a = np.degrees(np.arctan2(y - 30, (x - ox) * side))
            beam = (np.abs(a - ang) < 5) & (d > 5) & (d < 70)
            light = beam & dither(np.clip(.85 - d / 90, 0, 1))
            p.over(light, None, 141 - 71 if side < 0 else 154, 33 - 30, turns(8, 8, q))
    # the swell: two rows of crests that roll past each other
    for row, step, every, seed in ((100, 64, 8, 1), (117, 64, 6, 2), (137, 64, 4, 3)):
        y, x = strip(9)
        x = x / 2
        crest = (np.abs(y - 5 + 3.4 * np.abs(np.sin((x + seed * 11) * np.pi / 32)) ** .6 - 1) < .8) & (np.sin((x + seed * 23) * np.pi / 16) > -.35)
        shift = [round(step * i / (every * 4)) * 5 / 9 * (1 if seed % 2 else -1) for i in range(every * 4)]
        p.over(crest, grow(crest) & ~crest if not n else None, 0, row - 5, [steps("x", every, shift)], tile=True)
    if not n:
        for q in range(1):
            y, x = strip(34)
            x = x / 1.8
            lift = 3 if q == 0 else -2
            m = np.zeros(y.shape, bool)
            for cx, cy in ((60, 8), (88, 24), (210, 6)):
                m |= seg(cx, cy, cx - 4, cy - lift, .8, y, x) | seg(cx - 4, cy - lift, cx - 7, cy + 1 - lift, .6, y, x) | seg(cx, cy, cx + 4, cy - lift, .8, y, x) | seg(cx + 4, cy - lift, cx + 7, cy + 1 - lift, .6, y, x)
            p.over(m, None, 0, 34, glide("x", 24, 256 * 5 / 9), tile=True, depth=.8, halo=1)

write(__file__, 'Ink Lighthouse', 'A lighthouse on its rock, the sea moving and gulls going by; at night the light comes round.', ['lighthouse', 'sea'], paint, 24)
