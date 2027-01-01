#!/usr/bin/env python3
"""A ringed planet with a little moon going round. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = 0 * Y if p.night else np.where(Y < 26, 1.0, np.clip((52 - Y) / 26, 0, 1))
    if p.night:
        r = np.random.default_rng(3)
        for _ in range(220):
            v[int(r.integers(2, 165)), int(r.integers(W))] = 1
    if not p.night:
        r = np.random.default_rng(6)
        for _ in range(110):
            cx, cy = int(r.integers(W)), int(r.integers(54, 165))
            v = np.where((np.abs(X - cx) + np.abs(Y - cy) <= 1) if _ % 5 == 0 else (X == cx) & (Y == cy), 1, v)
    planet = ellipse(128, 84, 32, 32)
    u, w = (X - 128) * .94 + (Y - 84) * .34, -(X - 128) * .34 + (Y - 84) * .94
    ring = ((u / 60) ** 2 + (w / 17) ** 2 <= 1) & ~((u / 40) ** 2 + (w / 9) ** 2 <= 1)
    v = put(p, v, planet, .1, .9)
    lit = np.clip(((X - 112) + (Y - 68)) / 50, 0, 1)
    band = .25 * (np.sin((Y + (X - 128) * .3) * .45) > .3)
    v = np.where(planet, np.clip(lit * .85 + band, 0, 1) if not p.night else np.clip(.95 - lit - band, 0, 1), v)
    front = ring & (w > 0)
    back = ring & (w <= 0) & ~planet
    v = put(p, v, front | back, .6, .6)
    v = np.where((front | back) & (np.abs(np.hypot(u / 60, w / 17) - .84) < .03), 0, v)
    p.ground(v)
    y, x = grid(11, 11)
    moon = ellipse(5, 5, 4.5, 4.5, y, x)
    n = 48
    xs = [round(78 * np.cos(i / n * 2 * np.pi)) for i in range(n)]
    ys = [round(30 * np.sin(i / n * 2 * np.pi)) for i in range(n)]
    thing(p, moon, 123, 79, 1.0, [steps("x", 24, xs), steps("y", 24, ys)], keep=ellipse(3, 4, 1.4, 1.4, y, x))
    blinks(p, ((74, 44), (184, 52), (68, 124), (178, 132), (150, 36)), 4, 1)


write(__file__, 'Ink Rings', 'A ringed planet with a little moon going round.', ['space', 'planet'], paint, 24)
