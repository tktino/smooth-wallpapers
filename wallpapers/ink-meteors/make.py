#!/usr/bin/env python3
"""Shooting stars over somebody watching from a hill. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (np.where(Y < 60, 1.0, np.clip((96 - Y) / 36, 0, 1) * .9 + .06)) if not p.night else 0 * Y
    r = np.random.default_rng(48)
    for _ in range(260):
        cx, cy = int(r.integers(W)), int(r.integers(2, 100))
        v = np.where((X == cx) & (Y == cy), 1 if p.night else 0, v)
    hill = 118 + ((X - 128) / 60) ** 2 * 18 + noise(5, X) * 2
    v = land(p, v, hill, .95, .14)
    v = put(p, v, ellipse(140, 104, 4, 4) | seg(140, 108, 137, 118, 3) | seg(137, 118, 150, 114, 2) | seg(150, 114, 154, 121, 1.5), 1, .7)
    v = put(p, v, seg(112, 120, 118, 104, .8) | seg(124, 120, 118, 104, .8) | seg(110, 100, 128, 94, 3), 1, .7)
    p.ground(v)
    E, L, P, x, y = local(28, 44)
    streak = L(2, 2, 40, 25, .5) & dither(np.clip((x - 2) / 38, 0, 1)) | E(40, 25, 2, 2)
    for col, row, ph, t in ((60, 14, 0, 6), (130, 6, .45, 8), (96, 40, .7, 12), (170, 30, .2, 8), (40, 46, .6, 6)):
        go = [{"what": "x", "every": t, "keys": [[0, 0], [.18, snap(46)], [1, snap(46)]], "ease": "line", "phase": ph},
              {"what": "y", "every": t, "keys": [[0, 0], [.18, snap(28)], [1, snap(28)]], "ease": "line", "phase": ph},
              {"what": "alpha", "every": t, "keys": [[0, 0], [.02, 1], [.18, 0], [1, 0]], "ease": "step", "phase": ph}]
        p.over(streak if p.night else grow(streak), None if p.night else streak, col, row, go)
    blinks(p, ((84, 70), (176, 58), (112, 24), (196, 82)), 4, 1)


write(__file__, 'Ink Meteors', 'Shooting stars over somebody watching from a hill.', ['stars', 'meteor'], paint, 24)
