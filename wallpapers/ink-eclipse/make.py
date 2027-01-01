#!/usr/bin/env python3
"""The moon crossing the sun, slowly, and back again. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    d = np.hypot(X - 128, Y - 74)
    a = np.arctan2(Y - 74, X - 128)
    v = (np.clip(1 - (d - 30) / 70, 0, 1) * (.35 + .25 * np.sin(a * 11) * np.sin(a * 7 + 1))) if p.night else np.clip((d - 26) / 60, 0, 1)
    if p.night:
        r = np.random.default_rng(49)
        for _ in range(130):
            v[int(r.integers(2, 165)), int(r.integers(W))] = 1
    v = put(p, v, ellipse(128, 74, 30, 30), .0, 1)
    v = land(p, v, 130 + noise(8, X) * 7, .85, .08)
    for cx in range(6, 256, 19):
        v = put(p, v, poly([(cx, 120 + cx % 11), (cx + 7, 142), (cx - 7, 142)]), .95, .14)
    p.ground(v)
    E, L, P, x, y = local(63, 63)
    moon = E(31, 31, 30, 30)
    go = {"what": "x", "every": 48, "keys": [[0, snap(-52)], [.4, 0], [.6, 0], [1, snap(-52)]], "ease": "line"}
    if p.night:
        p.over(moon & ~grow(~moon), moon & grow(~moon), 97, 43, [go])
    else:
        p.over(moon, None, 97, 43, [go])
    blinks(p, ((74, 30), (184, 44), (188, 112), (66, 104)), 6, 1)


write(__file__, 'Ink Eclipse', 'The moon crossing the sun, slowly, and back again.', ['space', 'eclipse'], paint, 48)
