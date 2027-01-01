#!/usr/bin/env python3
"""A windmill turning on its hill under drifting clouds. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    n = p.night
    v = np.clip((38 - Y) / 38, 0, 1) + .05 if not n else 0 * Y
    if n:
        r = np.random.default_rng(8)
        for _ in range(80):
            v[int(r.integers(4, 90)), int(r.integers(W))] = 1
        moon = ellipse(82, 44, 10, 10)
        v = np.where(grow(moon, 2), 0, v)
        v = np.where(moon, np.where(ellipse(85, 41, 3, 3) | ellipse(79, 49, 2, 2), .55, 1), v)
    far = 100 + noise(12, X) * 10
    v = np.where(Y > far, (.42 - .2 * np.clip((Y - far) / 20, 0, 1)) * (1 if not n else .35), v)
    v = np.where((Y > far) & (Y < far + 1.5), 1 if not n else .55, v)
    hill = Y > 104 + ((X - 136) / 58) ** 2 * 16 + noise(13, X) * 1.5
    v = np.where(hill, .16 if not n else .06, v)
    v = np.where(hill & ~np.roll(hill, 2, 0), 1 if not n else .8, v)
    rows = hill & ((Y - ((X - 136) / 58) ** 2 * 10).astype(int) % 8 == 0) & (Y > 116)
    v = np.where(rows, .55 if not n else .25, v)
    body = poly([(124, 108), (129, 62), (143, 62), (148, 108)])
    cap = ellipse(136, 63, 9, 8) & (Y <= 63)
    v = np.where(grow(body | cap), 1 if not n else .85, v)
    v = np.where(body, np.where(X > 138, .5, .0) if not n else np.where(X > 138, .06, .3), v)
    v = np.where(cap, .9 if not n else .35, v)
    door = (X >= 133) & (X < 139) & (Y >= 97) & (Y < 108)
    win = (X >= 134) & (X < 138) & (Y >= 80) & (Y < 86)
    v = np.where(door, 1 if not n else 0, v)
    v = np.where(grow(win), 1 if not n else 0, v)
    v = np.where(win, 1 if not n else 1, v)
    p.ground(v)
    y, x = grid(26, 256)
    cloud = np.zeros(y.shape, bool)
    for row, col in ((12, 30), (17, 120), (11, 196)):
        c = ellipse(col, row, 18, 5, y, x) | ellipse(col - 6, row - 4, 9, 7, y, x) | ellipse(col + 8, row - 2, 8, 6, y, x)
        cloud |= c & (y < row + 3)
    edge = grow(cloud) & ~cloud
    p.over(edge, cloud, 0, 38, [glide("x", 48, 256)], tile=True, depth=.35)
    for q in range(12):                                        # four sails: a quarter turn brings the same picture
        y, x = grid(80, 80)
        frame, cloth = np.zeros(y.shape, bool), np.zeros(y.shape, bool)
        for k in range(4):
            a = np.radians(q * 7.5 + k * 90 + 20)
            ux, uy = np.cos(a), np.sin(a)
            vx, vy = -uy, ux
            at = lambda d, s: (40 + ux * d + vx * s, 40 + uy * d + vy * s)
            frame |= seg(40, 40, *at(37, 0), .8, y, x)
            cloth |= poly([at(11, 0), at(36, 0), at(36, 9), at(11, 9)], y, x)
            for d in (11, 19, 27, 36):
                frame |= seg(*at(d, 0), *at(d, 9), .5, y, x)
            frame |= seg(*at(11, 9), *at(36, 9), .5, y, x)
        hub = ellipse(40, 40, 3.5, 3.5, y, x)
        ink = frame | hub
        p.over(ink, cloth & ~ink, 96, 23, turns(4, 12, q), halo=1)
    for q in range(1):
        y, x = grid(28, 256)
        lift = 2 if q == 0 else -1
        m = np.zeros(y.shape, bool)
        for cx, cy in ((76, 22), (186, 6)):
            m |= seg(cx, cy, cx - 3, cy - lift, .7, y, x) | seg(cx - 3, cy - lift, cx - 5, cy + 1 - lift, .5, y, x) | seg(cx, cy, cx + 3, cy - lift, .7, y, x) | seg(cx + 3, cy - lift, cx + 5, cy + 1 - lift, .5, y, x)
        p.over(m, None, 0, 52, glide("x", 48, 256), tile=True, depth=.8, halo=1)

write(__file__, 'Ink Mill', 'A windmill turning on its hill under drifting clouds.', ['windmill', 'hills', 'clouds'], paint, 48)
