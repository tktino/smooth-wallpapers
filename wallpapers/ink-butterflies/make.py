#!/usr/bin/env python3
"""Butterflies over a field of flowers. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = orb(p, sky(p, 38, 60), 166, 42, 11)
    v = land(p, v, 114 + noise(2, X) * 6, .12, .05)
    v = grass(v, p, 120, 240, 5, 14)
    r = np.random.default_rng(6)
    for cx in range(8, 256, 13):
        cy = int(r.integers(104, 140))
        v = np.where(seg(cx, cy, cx + 1, cy + 22, .6), 1 if not p.night else .6, v)
        petals = ellipse(cx, cy, 2, 2)
        for a in range(6):
            petals |= ellipse(cx + 4 * np.cos(a * 1.047), cy + 4 * np.sin(a * 1.047), 2.4, 2.4)
        v = put(p, v, petals, 0, .85)
        v = np.where(ellipse(cx, cy, 2, 2), 1 if not p.night else .1, v)
    p.ground(v)
    for i, (cx, cy, rx, ry, t) in enumerate(((106, 72, 20, 12, 12), (152, 90, 16, 16, 8), (132, 48, 30, 8, 24), (90, 100, 10, 12, 12))):
        for q in range(2):
            E, L, P, x, y = local(19, 23)
            w = 1 if q == 0 else .4
            m = L(11, 5, 11, 15, 1) | L(11, 6, 8, 1, .4) | L(11, 6, 14, 1, .4)
            for s in (-1, 1):
                m |= E(11 + s * 6 * w, 7, 5.5 * w + .6, 5) | E(11 + s * 4.5 * w, 13, 4 * w + .6, 4)
            spots = E(11 - 6 * w, 7, 2 * w, 2) | E(11 + 6 * w, 7, 2 * w, 2)
            mv = [turns(1, 2, q)]
            for what, rr, f in (("x", rx, np.cos), ("y", ry, np.sin)):
                k = [[j / 32, snap(round(float(rr * f(j / 32 * 6.283 + i))))] for j in range(32)]
                mv.append({"what": what, "every": t, "keys": k + [[1, k[-1][1]]], "ease": "step"})
            p.over(m & ~spots, spots, cx - 11, cy - 9, mv, halo=1)


write(__file__, 'Ink Butterflies', 'Butterflies over a field of flowers.', ['butterfly', 'flowers'], paint, 24)
