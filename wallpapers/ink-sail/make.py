#!/usr/bin/env python3
"""A little boat riding the swell while clouds go by. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

Y, X = fine()                                                    # the finer dot


def paint(p):
    n = p.night
    v = np.clip((38 - Y) / 38, 0, 1) + .05 if not n else 0 * Y
    sun = ellipse(164, 52, 13, 13)
    if not n:
        v = np.where(grow(sun, 2), 1, v)
        v = np.where(grow(sun), 0, v)
    else:
        r = np.random.default_rng(3)
        for _ in range(80):
            v[ellipse(r.uniform(0, W), r.uniform(4, 84), .6, .6)] = 1
        moon = sun & ~ellipse(171, 47, 12, 12)
        v = np.where(grow(sun, 2), 0, v)
        v = np.where(moon, 1, v)
    isle = (Y >= 90 - np.clip(16 - np.abs(X - 76) * .42, 0, None) - noise(7, X, (13, 29, 47)) * 1.4) & (np.abs(X - 76) < 40) & (Y < 91)
    v = np.where(isle, .7 if not n else .2, v)
    sea = Y >= 91
    v = np.where(sea, (.22 + .45 * np.clip((Y - 91) / 59, 0, 1)) * (1 if not n else .3), v)
    v = np.where((Y >= 91) & (Y < 92), 1 if not n else .55, v)
    v = np.where(sea & (np.abs(X - 164) < 4 + (Y - 91) * .35 + 3 * np.sin(Y * 1.9)) & (Y.astype(int) % 4 < 2), 0.0 if not n else .8, v)
    p.ground(v)
    y, i = strip(30)                                          # clouds, once round the screen
    for seed, row, col in ((1, 14, 30), (2, 20, 100)):
        x = i / 1.8
        c = ellipse(col, row, 20, 5, y, x) | ellipse(col - 7, row - 4, 10, 7, y, x) | ellipse(col + 8, row - 2, 9, 6, y, x)
        c &= y < row + 3
        if seed == 1:
            cloud = c
        else:
            cloud |= c
    p.over(cloud & ~grow(~cloud), cloud & grow(~cloud), 0, 36, [glide("x", 48, 256 * 5 / 9)], tile=True, depth=.35) if n else p.over(grow(cloud) & ~cloud, cloud, 0, 36, [glide("x", 48, 256 * 5 / 9)], tile=True, depth=.35)
    y, x = grid(66, 56)                                        # the boat
    main = poly([(28, 2), (28, 47), (51, 47)], y, x) & ~poly([(40, 2), (56, 2), (56, 40)], y, x) | poly([(28, 2), (28, 47), (50, 47), (41, 24)], y, x)
    jib = poly([(24, 10), (24, 47), (6, 47)], y, x)
    mast = (np.abs(x - 26) <= .6) & (y >= 1) & (y < 52)
    hull = poly([(2, 51), (54, 51), (45, 62), (12, 62)], y, x)
    ink = mast | hull | (grow(main | jib) & ~(main | jib)) | (main & (y.astype(int) % 9 == 0)) | (jib & dither(np.full(y.shape, .3)))
    paper = (main | jib) & ~ink
    if n:
        ink, paper = (grow(main | jib) & ~(main | jib)) | mast | (grow(hull) & ~hull) | main & dither(np.full(y.shape, .8)) | jib & dither(np.full(y.shape, .45)), hull | main | jib
        paper &= ~ink
    bob = [0, -1, -1, -2, -2, -1, -1, 0]
    p.over(ink, paper, 100, 48, [steps("y", 4, bob), steps("x", 48, [0, 1, 2, 3, 4, 5, 6, 7, 8, 7, 6, 5, 4, 3, 2, 1])], halo=1)
    for row, every, sign, seed in ((98, 8, 1, 1), (112, 6, -1, 2), (126, 4, 1, 3), (142, 3, -1, 4)):
        y, x = strip(9)
        x = x / 2
        crest = (np.abs(y - 4 + 3 * np.abs(np.sin((x + seed * 13) * np.pi / 32)) ** .6 - 1) < .8) & (np.sin((x + seed * 29) * np.pi / 16) > -.2)
        shift = [sign * round(64 * i / (every * 4)) * 5 / 9 for i in range(every * 4)]
        p.over(crest, grow(crest) & ~crest if not n else None, 0, row - 4, [steps("x", every, shift)], tile=True, depth=.7)


write(__file__, 'Ink Sail', 'A little boat riding the swell while clouds go by.', ['boat', 'sea', 'clouds'], paint, 48)
