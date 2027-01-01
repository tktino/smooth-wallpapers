#!/usr/bin/env python3
"""Two koi circling each other under still water. Drawn from shapes and noise, nothing else. Run it after changing anything here, then tools/build.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from inklive import *

def paint(p):
    n = p.night
    v = (.10 + .08 * np.sin(np.hypot(X - 128, (Y - 82) * 1.25) * .19) ** 8 * 3) if not n else .02 + .10 * np.sin(np.hypot(X - 128, (Y - 82) * 1.25) * .19) ** 8
    v = v + (.5 * np.clip((24 - Y) / 24, 0, 1) if not n else 0)
    for cx, cy, r in ((66, 44, 14), (196, 128, 20), (60, 138, 12), (202, 40, 9), (10, 90, 17), (246, 84, 13)):
        pad = ellipse(cx, cy, r, r * .9) & ~poly([(cx, cy), (cx + r * 1.2, cy - r * .35), (cx + r * 1.2, cy + r * .35)])
        v = np.where(ellipse(cx + 4, cy + 5, r, r * .9), .35 if not n else 0, v)
        v = np.where(grow(pad), 0, v)
        veins = np.zeros(Y.shape, bool)
        for a in range(30, 360, 45):
            veins |= seg(cx, cy, cx + r * .85 * np.cos(np.radians(a)), cy + r * .8 * np.sin(np.radians(a)), .5)
        v = np.where(pad, .72 if not n else .25, v)
        v = np.where(veins & pad, .1 if not n else .8, v)
    p.ground(v)
    SIZE, M, R = 84, 42, 24
    for q in range(24):                                        # half a turn, then the other fish stands where this one stood
        y, x = grid(SIZE, SIZE)
        ink, paper = np.zeros(y.shape, bool), np.zeros(y.shape, bool)
        for k in (0, 1):
            head = q / 24 * np.pi + k * np.pi
            body = np.zeros(y.shape, bool)
            pts = []
            for i in range(20):
                a = head - i * .072
                wig = 1.8 * (i / 19) ** 2 * np.sin(q / 24 * 2 * np.pi * 4 - i * .42)
                pts.append((M + (R + wig) * np.cos(a), M + (R + wig) * np.sin(a)))
            for i, (px, py) in enumerate(pts[:16]):
                rad = 1.2 * [4.2, 5.6, 6.5, 6.9, 7, 6.8, 6.4, 5.8, 5.1, 4.4, 3.6, 2.9, 2.3, 1.8, 1.4, 1.2][i]
                body |= ellipse(px, py, rad, rad, y, x)
            (ax, ay), (bx, by) = pts[15], pts[19]
            nx, ny = -(by - ay), bx - ax
            tail = poly([(ax, ay), (bx + nx * 1.1, by + ny * 1.1), ((ax + 3 * bx) / 4, (ay + 3 * by) / 4), (bx - nx * 1.1, by - ny * 1.1)], y, x)
            fins = np.zeros(y.shape, bool)
            fx, fy = pts[5]
            ux, uy = np.cos(head - .36), np.sin(head - .36)
            for s in (-1, 1):
                fins |= poly([(fx + ux * 5 * s, fy + uy * 5 * s), (fx + ux * 12 * s, fy + uy * 12 * s), (pts[9][0] + ux * 5 * s, pts[9][1] + uy * 5 * s)], y, x)
            soft = (tail | fins) & ~body
            patch = np.zeros(y.shape, bool)
            for i, rr in (((2, 3.6), (9, 4.4)) if k == 0 else ((5, 5.2), (12, 3))):
                patch |= ellipse(pts[i][0], pts[i][1], rr, rr, y, x)
            patch &= body
            eyes = np.zeros(y.shape, bool)
            ex, ey = pts[1]
            hx, hy = np.cos(head), np.sin(head)
            for s in (-1, 1):
                eyes |= ellipse(ex + hx * 2.8 * s, ey + hy * 2.8 * s, 1, 1, y, x)
            edge = grow(body) & ~body
            if not n:
                ink |= edge | patch | eyes | (soft & dither(np.full(y.shape, .4))) | (grow(soft) & ~soft & ~body)
                paper |= (body | soft) & ~patch & ~eyes
            else:
                ink |= (body & ~patch & ~eyes) | (patch & dither(np.full(y.shape, .3))) | (soft & dither(np.full(y.shape, .5)))
                paper |= edge | eyes | patch | soft
        paper &= ~ink
        p.over(ink, paper, 128 - M, 82 - M, turns(12, 24, q))
    for q in range(12):                                        # a bubble now and then
        for cx, cy, slot in ((104, 128, 0), (160, 52, 6)):
            if q < 5:
                y, x = grid(25, 25)
                rr = 2 + q * 2.3
                ring = ellipse(12, 12, rr, rr, y, x) & ~ellipse(12, 12, rr - 1.2, rr - 1.2, y, x)
                p.over(ring & ((x.astype(int) + y.astype(int)) % 2 == 0) if q > 2 else ring, None, cx - 12, cy - 12, turns(6, 12, (q + slot) % 12))


write(__file__, 'Ink Koi', 'Two koi circling each other under still water.', ['koi', 'fish', 'water'], paint, 24)
