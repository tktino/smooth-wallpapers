#!/usr/bin/env python3
"""A tall clock whose pendulum keeps time. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    v = .08 + 0 * Y if not p.night else 0 * Y
    v = np.where(Y < 22, np.clip((22 - Y) / 22, 0, 1) if not p.night else 0, v)
    v = np.where(((X % 20 == 0) | ((X % 20 == 10) & (Y.astype(int) % 6 == 0))) & (Y < 134), .4 if not p.night else .14, v)
    v = put(p, v, Y >= 134, .5, .10)
    case = ((X >= 106) & (X < 150) & (Y >= 40) & (Y < 140)) | ellipse(128, 40, 24, 16) & (Y < 41)
    v = put(p, v, case, .85, .25)
    face = ellipse(128, 47, 15, 15)
    v = put(p, v, face, 0, .85)
    for a in range(0, 360, 30):
        v = np.where(ellipse(128 + 12 * np.sin(np.radians(a)), 47 - 12 * np.cos(np.radians(a)), .8, .8), 1 if not p.night else 0, v)
    v = np.where(seg(128, 47, 128, 38, .8) | seg(128, 47, 135, 50, 1), 1 if not p.night else 0, v)
    v = put(p, v, (X >= 112) & (X < 144) & (Y >= 68) & (Y < 130), 0, .03)
    v = put(p, v, (X >= 101) & (X < 155) & (Y >= 140) & (Y < 148), .95, .35)
    v = put(p, v, ellipse(78, 122, 9, 12) & (Y < 134), .6, .3)
    v = put(p, v, ellipse(70, 104, 6, 9) | ellipse(84, 100, 5, 11) | ellipse(77, 96, 4, 10), .85, .35)
    p.ground(v)
    for q in range(16):
        y, x = grid(54, 32)
        a = np.radians(13 * np.sin(q / 16 * 2 * np.pi))
        bx, by = 16 + 44 * np.sin(a), 2 + 44 * np.cos(a)
        m = seg(16, 2, bx, by, .7, y, x) | ellipse(bx, by, 6, 6, y, x)
        p.over(m & ~ellipse(bx - 2, by - 2, 1.5, 1.5, y, x), None, 112, 68, turns(2, 16, q))


write(__file__, 'Ink Pendulum', 'A tall clock whose pendulum keeps time.', ['clock', 'room'], paint, 24)
