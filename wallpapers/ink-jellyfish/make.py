#!/usr/bin/env python3
"""Jellyfish rising slowly in dark water. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.05 + .5 * np.clip((Y - 10) / 150, 0, 1)) if not p.night else 0 * Y
    v = np.where(Y < 18, np.clip((18 - Y) / 18, 0, 1) if not p.night else 0, v)
    r = np.random.default_rng(4)
    for _ in range(160):
        v[int(r.integers(20, 165)), int(r.integers(W))] = 1 if not p.night else .9
    v = land(p, v, 146 + noise(9, X) * 5, .8, .18)
    p.ground(v)
    def jelly(s, q):
        y, x = grid(int(46 * s) + 4, int(30 * s) + 4)
        c = x.shape[1] / 2
        k = (0, .5, 1, .5)[q]
        bell = ellipse(c, 13 * s, (13 - 3 * k) * s, (10 + 2 * k) * s, y, x) & (y < 15 * s)
        arms = np.zeros(y.shape, bool)
        for a in (-9, -4.5, 0, 4.5, 9):
            wig = c + (a * (1 - .25 * k) + 1.8 * np.sin(y / 5 - q * 1.57 + a)) * s
            arms |= (np.abs(x - wig) < .7) & (y >= 15 * s) & (y < (44 - abs(a)) * s)
        return bell | arms
    for s, col, ph, t in ((1.25, 100, .15, 48), (.8, 142, .6, 24), (.6, 72, .35, 48), (.55, 170, .9, 24)):
        for q in range(4):
            y = {"what": "y", "every": t, "keys": [[0, 0], [1, -snap(190)]], "ease": "line", "phase": ph}
            a = {"what": "alpha", "every": t, "keys": [[0, 0], [.03, 1], [.88, 0], [1, 0]], "ease": "step", "phase": ph}
            m = jelly(s, q)
            p.over(m & grow(~m) | m & dither(np.full(m.shape, .3)), None, col, 152, [y, a, turns(2, 4, q)], depth=.6, halo=1)


write(__file__, 'Ink Jellyfish', 'Jellyfish rising slowly in dark water.', ['jellyfish', 'sea'], paint, 48)
