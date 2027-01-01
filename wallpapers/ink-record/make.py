#!/usr/bin/env python3
"""A record turning under its arm. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = (.10 + 0 * Y) if not p.night else 0 * Y
    v = np.where(Y < 26, np.clip((26 - Y) / 26, 0, 1) if not p.night else 0, v)
    v = put(p, v, (X >= 60) & (X < 196) & (Y >= 40) & (Y < 140), .3, .14)
    disc = ellipse(116, 90, 44, 44)
    v = put(p, v, disc, 1, .03)
    rad = np.hypot(X - 116, Y - 90)
    v = np.where(disc & (rad.astype(int) % 5 == 0) & (rad > 17), .55 if not p.night else .35, v)
    v = put(p, v, ellipse(116, 90, 15, 15), 0, .8)
    for cx, cy in ((178, 124), (178, 108)):
        v = put(p, v, ellipse(cx, cy, 5, 5), .85, .6)
    arm = seg(176, 54, 172, 86, 1.6) | seg(172, 86, 149, 104, 1.6) | poly([(152, 99), (142, 106), (146, 112), (156, 104)])
    v = np.where(grow(arm, 2), 0, v)
    v = put(p, v, arm | ellipse(176, 54, 7, 7), 1, .85)
    p.ground(v)
    for q in range(12):
        y, x = grid(90, 90)
        a = q / 12 * 2 * np.pi
        label = ellipse(45 + 9 * np.cos(a), 45 + 9 * np.sin(a), 3, 3, y, x)
        shine = np.zeros(y.shape, bool)
        d, ang = np.hypot(x - 45, y - 45), np.arctan2(y - 45, x - 45)
        for off in (0, np.pi):
            shine |= (d > 20) & (d < 41) & (np.abs(np.angle(np.exp(1j * (ang - a - off)))) < .16) & (d.astype(int) % 3 == 0)
        p.over(label, shine & ~label if not p.night else None, 71, 45, turns(2, 12, q)) if not p.night else p.over(shine, label, 71, 45, turns(2, 12, q))
    y, x = grid(13, 11)
    note = ellipse(3, 10, 3, 2.4, y, x) | seg(5.5, 10, 5.5, 1, .7, y, x) | seg(5.5, 1, 9, 4, 1, y, x)
    for col, ph in ((70, 0), (86, .33), (176, .66)):
        rise(p, note, col, 66, 6, 8, ph, sway=3)


write(__file__, 'Ink Record', 'A record turning under its arm.', ['music', 'still life'], paint, 24)
