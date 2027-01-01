#!/usr/bin/env python3
"""Snow over a cabin in the pines, smoke rising. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    n = p.night
    v = np.clip((40 - Y) / 40, 0, 1) * .9 + .14 if not n else np.clip((Y - 20) / 80, 0, 1) * .04
    far = 62 + noise(5, X) * 13
    v = np.where(Y > far, (.30 - .22 * np.clip((Y - far) / 30, 0, 1)) * (1 if not n else .6), v)
    v = np.where((Y > far) & (Y < far + 1.5), 1 if not n else .7, v)
    near = 100 + noise(8, X) * 7
    def pine(v, cx, foot, h):
        m = np.zeros(Y.shape, bool)
        for i in range(4):
            top, wide = foot - h + i * h * .2, h * (.13 + .06 * i)
            m |= poly([(cx, top), (cx + wide, top + h * .34), (cx - wide, top + h * .34)])
        m |= (np.abs(X - cx) <= 1) & (Y >= foot - h * .2) & (Y <= foot)
        snow = m & ~np.roll(m, 3, 0)
        v = np.where(grow(m), 0 if not n else .0, v)
        v = np.where(m, np.where(X > cx, .95, .72) if not n else np.where(X > cx, .10, .26), v)
        return np.where(snow, 0 if not n else .9, v)
    r = np.random.default_rng(11)
    for cx in range(6, 256, 11):
        if not 100 < cx < 160:
            v = pine(v, cx + int(r.integers(-3, 4)), int(near[0, cx]) - 8, int(r.integers(18, 34)))
    v = np.where(Y > near, 0.0 if not n else .14, v)
    v = np.where((Y > near) & (Y < near + 1.5), 1 if not n else .85, v)
    v = np.where((Y > near + 6) & (noise(2, X + Y * 3, (3, 7, 13, 29)) > .75), .16 if not n else .06, v)
    for cx, foot, h in ((78, 124, 52), (96, 112, 36), (172, 118, 48), (188, 130, 40), (28, 128, 44), (232, 122, 38)):
        v = pine(v, cx, foot, h)
    wall = (X >= 112) & (X < 148) & (Y >= 90) & (Y < 110)
    roof = poly([(107, 92), (130, 72), (153, 92)])
    chim = (X >= 139) & (X < 145) & (Y >= 71) & (Y < 86)
    v = np.where(grow(wall | roof | chim, 2), 0 if not n else 0, v)
    v = np.where(chim, .9 if not n else .5, v)
    v = np.where(wall, np.where(Y.astype(int) % 4 == 0, 1, .4) if not n else np.where(Y.astype(int) % 4 == 0, .4, .08), v)
    v = np.where(roof, 0.0 if not n else .3, v)
    v = np.where(grow(roof) & ~roof, 1 if not n else .9, v)
    for x0 in (116, 137):
        win = (X >= x0) & (X < x0 + 8) & (Y >= 94) & (Y < 102)
        v = np.where(grow(win), 1 if not n else 0, v)
        v = np.where(win, 0 if not n else 1, v)
        v = np.where(win & ((X == x0 + 4) | (Y == 98)), 1 if not n else 0, v)
    door = (X >= 127) & (X < 134) & (Y >= 97) & (Y < 110)
    v = np.where(door, 1 if not n else 0, v)
    p.ground(v)
    for q in range(8):                                        # smoke that climbs and thins
        y, x = grid(44, 40)
        m = np.zeros(y.shape, bool)
        for i in range(4):
            a = (i + q / 8) / 4
            m |= ellipse(10 + 18 * a + 3 * np.sin(a * 7), 40 - 34 * a, 2.5 + 5 * a, 2 + 4 * a, y, x) & dither(np.full(y.shape, .95 - .75 * a))
        p.over(m, grow(m) & ~m if not n else None, 132, 28, turns(2, 8, q))
    r = np.random.default_rng(6)
    flakes = [(int(r.integers(64)), int(r.integers(48)), int(r.integers(2))) for _ in range(30)]
    for q in range(16):
        y, x = grid(111, 64)
        m = np.zeros(y.shape, bool)
        for fx, fy, big in flakes:
            sway = int(round(1.6 * np.sin(q / 16 * 2 * np.pi + fx)))
            for base in range(-48, 111, 48):
                yy = base + fy + q * 3
                m |= (np.abs(x - (fx + sway) % 64) <= big * .6) & (np.abs(y - yy) <= big * .6)
        p.over(m, grow(m) & ~m if not n else None, 0, 36, turns(4, 16, q), tile=True, depth=.9)


write(__file__, 'Ink Pines', 'Snow over a cabin in the pines, smoke rising.', ['snow', 'winter', 'forest'], paint, 24)
