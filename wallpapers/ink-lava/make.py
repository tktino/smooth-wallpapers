#!/usr/bin/env python3
"""A lamp whose slow drops rise and fall. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.6 - .5 * np.clip(1 - np.hypot(X - 128, Y - 80) / 90, 0, 1)) if not p.night else .3 * np.clip(1 - np.hypot(X - 128, Y - 80) / 70, 0, 1)
    v = np.where(Y < 20, 1 if not p.night else 0, v)
    v = put(p, v, Y >= 138, .85, .10)
    glass = poly([(112, 40), (144, 40), (156, 118), (100, 118)])
    v = put(p, v, glass, 0, .04)
    v = put(p, v, poly([(116, 26), (140, 26), (144, 40), (112, 40)]), .95, .45)
    v = put(p, v, poly([(100, 118), (156, 118), (146, 132), (164, 142), (92, 142), (110, 132)]), .95, .45)
    v = put(p, v, ellipse(128, 118, 24, 5) & glass, .7, .8)
    p.ground(v)
    def drop(rx, ry):
        E, L, P, x, y = local(ry * 2 + 3, rx * 2 + 3)
        return E(rx + 1, ry + 1, rx, ry)
    for cx, rx, ry, y0, y1, t in ((120, 11, 9, 106, 46, 24), (137, 7, 8, 50, 104, 12), (130, 5, 5, 104, 52, 8), (122, 4, 4, 58, 100, 12)):
        mv = {"what": "y", "every": t, "keys": [[0, 0], [.5, snap(y1 - y0)], [1, 0]], "ease": "line"}
        p.over(drop(rx, ry), None, cx - rx - 1, y0 - ry - 1, [mv])


write(__file__, 'Ink Lamp', 'A lamp whose slow drops rise and fall.', ['lamp', 'room'], paint, 24)
