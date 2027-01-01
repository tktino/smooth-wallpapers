#!/usr/bin/env python3
"""Rain over a city, windows going on and off. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = sky(p, 3, 0, 60, .12)
    r = np.random.default_rng(12)
    lights = []
    for layer, (base, tone, night) in enumerate(((100, .35, .08), (132, .9, .18))):
        cx = 4
        while cx < 252:
            w, top = int(r.integers(14, 26)), int(r.integers(44, 84)) + layer * 18
            m = (X >= cx) & (X < cx + w) & (Y >= top) & (Y < base + 40)
            v = put(p, v, m, tone, night)
            if layer:
                for wy in range(top + 5, 134, 8):
                    for wx in range(cx + 3, cx + w - 3, 6):
                        win = (X >= wx) & (X < wx + 3) & (Y >= wy) & (Y < wy + 4)
                        v = np.where(win, (1 if r.random() < .25 else .35) if p.night else .15, v)
                        if 70 < wx < 186 and r.random() < .06:
                            lights.append((wx + 1, wy + 2))
            cx += w + int(r.integers(1, 5))
    v = land(p, v, 136, .25, .05)
    p.ground(v)
    blinks(p, lights[:10], 6, 1)
    weather(p, "rain", 11, top=10)


write(__file__, 'Ink City Rain', 'Rain over a city, windows going on and off.', ['city', 'rain'], paint, 24)
