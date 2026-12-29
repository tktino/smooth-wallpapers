"""Sixteen Colors: 32 by 32 dots in a grid of 36, only sixteen plain colors, flat faces, every thing at an angle of its own.
The edge lies inside the thing: gray at the top and left, black at the right and foot, one white line within, and nothing outside of it.

  python3 tools/styles/sixteen.py        writes icons/sixteen-colors/
"""
import math, pathlib, sys, numpy as np
from PIL import Image, ImageDraw
rgb = lambda h: tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
BK, MA, GN, OL, NA, PU, TE, SI, GY, RE, LI, YE, BL, FU, AQ, WH = "#000000 #800000 #008000 #808000 #000080 #800080 #008080 #C0C0C0 #808080 #FF0000 #00FF00 #FFFF00 #0000FF #FF00FF #00FFFF #FFFFFF".split()
class Pic:
    def __init__(s, n=32): s.n = n; s.c = np.zeros((n, n, 4), np.uint8)
    def mk(s, f): im = Image.new("1", (s.n, s.n)); f(ImageDraw.Draw(im)); return np.array(im)
    def P(s, *p): return s.mk(lambda d: d.polygon(list(p), fill=1, outline=1))
    def R(s, x0, y0, x1, y1): return s.mk(lambda d: d.rectangle((x0, y0, x1, y1), fill=1))
    def E(s, x0, y0, x1, y1): return s.mk(lambda d: d.ellipse((x0, y0, x1, y1), fill=1))
    def L(s, *p, w=1): return s.mk(lambda d: d.line(list(p), fill=1, width=w))
    def ink(s, m, c): s.c[m] = (*rgb(c), 255)
    def dot(s, c, *p):
        for x, y in p: s.c[y, x] = (*rgb(c), 255)
    def flat(s, c, x0, y0, x1, y1): s.ink(s.R(x0, y0, x1, y1), c)
    def part(s, m, c, tl=GY, br=BK, hi=WH, lo=GY):
        q = np.pad(m, 1); U, D, L, R = ~q[:-2, 1:-1], ~q[2:, 1:-1], ~q[1:-1, :-2], ~q[1:-1, 2:]; s.ink(m, c); d = m & (D | R); u = m & (U | L) & ~d; i = m & ~d & ~u
        if tl is None: i = i | u
        if br is None: i = i | d
        z = np.pad(i, 1); iu = i & (~z[:-2, 1:-1] | ~z[1:-1, :-2]); id_ = i & (~z[2:, 1:-1] | ~z[1:-1, 2:])
        if lo: s.ink(id_, lo)
        if hi: s.ink(iu & ~(id_ if lo else np.zeros_like(i)), hi)
        if tl: s.ink(u, tl)
        if br: s.ink(d, br)
        return m
    def rows(s, x, y, art, key):
        for j, r in enumerate(art):
            for i, ch in enumerate(r):
                if ch not in ". ": s.c[y + j, x + i] = (*rgb(key[ch]), 255)
    def tips(s, keep=()):
        """Takes away a dot that has only one neighbor, all eight counted: nothing stands out at a tip."""
        a = np.pad(s.c[..., 3] > 0, 1); n = sum(np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1) if i or j); f = sum(np.roll(a, q, (0, 1)) for q in ((0, 1), (1, 0), (0, -1), (-1, 0)))
        out = (a & ((n <= 3) & (f <= 1)))[1:-1, 1:-1]
        for x, y in keep: out[y, x] = False
        s.c[out] = 0; s.dot(BK, *getattr(s, 'late', ())); return s
    def im(s, k=7): return Image.fromarray(s.c).resize((s.n * k, s.n * k), 0)


def phone():
    p = Pic()          # a desk telephone, turned: the keys to the lower left, the handset across its back
    p.part(p.P((3, 19), (15, 25), (15, 30), (3, 24)), SI, tl=None, hi=None, lo=None); p.part(p.P((16, 25), (29, 18), (29, 23), (16, 30)), GY, tl=None, hi=None, lo=None); p.part(p.P((3, 19), (17, 12), (29, 18), (15, 25)), SI, tl=WH, br=SI, hi=None, lo=None)
    p.ink(p.P((7, 19), (15, 15), (22, 18), (14, 22)), WH)
    for r in range(4):
        for c in range(3): p.dot(BK, (10 + r * 2 + c * 2, 19 - r + c))
    p.ink(p.P((18, 13), (21, 12), (27, 15), (24, 17)), GY)
    h = p.P((4, 13), (4, 9), (8, 7), (19, 1), (23, 0), (27, 2), (28, 6), (25, 8), (22, 6), (11, 12), (11, 15), (7, 17)); p.part(h, SI)
    p.late = [(29, 7), (30, 8), (30, 9), (30, 10), (29, 11), (29, 12), (29, 13), (30, 14), (30, 15), (30, 16), (30, 17)]; p.dot(RE, (26, 19)); return p
def messages():
    p = Pic()          # two paper balloons with written lines
    b = p.E(12, 1, 30, 16) | p.P((22, 14), (28, 13), (29, 22)); p.part(b, WH, lo=SI); p.flat(GY, 17, 6, 25, 6); p.flat(GY, 21, 9, 27, 9)
    b = p.E(1, 9, 23, 26) | p.P((5, 23), (12, 24), (4, 31)); p.part(b, YE, lo=OL)
    for x0, x1, y in ((7, 17, 14), (5, 18, 17), (7, 14, 20)): p.flat(NA, x0, y, x1, y)
    return p
def mail():
    p = Pic()          # two letters, the front one straight, the other leaning out behind it
    p.part(p.P((7, 8), (27, 2), (31, 16), (11, 22)), SI, lo=None); p.ink(p.P((22, 6), (25, 5), (26, 9), (23, 10)), MA); p.ink(p.L((21, 6), (25, 5)), WH); p.ink(p.L((21, 6), (22, 10)), WH); p.ink(p.L((23, 11), (27, 10)), WH); p.ink(p.L((26, 5), (27, 9)), WH); p.ink(p.L((12, 9), (18, 7)), GY)
    p.part(p.R(1, 12, 27, 28), WH, hi=None, lo=SI); p.ink(p.L((2, 13), (14, 21), (26, 13)), GY); p.ink(p.L((3, 13), (14, 20), (25, 13)), SI); p.ink(p.L((2, 27), (10, 19)), SI); p.ink(p.L((26, 27), (18, 19)), SI); p.part(p.E(11, 18, 16, 23), RE, tl=MA, hi=None, lo=MA); p.dot(WH, (13, 20)); return p
def camera():
    p = Pic()          # from the front, a little from the right, with its strap
    p.part(p.P((26, 9), (30, 6), (30, 21), (26, 25)), GY, tl=None, hi=None, lo=None); p.part(p.P((2, 8), (6, 5), (30, 5), (26, 8)), SI, br=None, lo=None); p.part(p.P((9, 7), (11, 3), (19, 3), (21, 7)), SI, br=None); p.part(p.R(2, 8, 26, 25), BK, tl=GY, hi=None, lo=None); p.flat(SI, 3, 9, 25, 11); p.flat(WH, 3, 9, 25, 9); p.part(p.R(12, 8, 17, 10), TE, tl=BK, hi=AQ, lo=None)
    p.part(p.E(8, 10, 22, 24), SI, lo=GY); p.part(p.E(10, 12, 20, 22), BK, tl=BK, hi=None, lo=None); p.ink(p.E(12, 14, 18, 20), NA); p.dot(AQ, (13, 15), (14, 15), (13, 16), (14, 14)); p.dot(BL, (16, 19), (17, 18), (15, 19)); p.flat(RE, 4, 6, 7, 6); p.flat(GY, 4, 14, 6, 14); p.flat(GY, 4, 17, 6, 17); p.flat(GY, 4, 20, 6, 20); return p
def photos():
    p = Pic()          # two prints, the back one turned
    p.part(p.P((11, 5), (27, 1), (31, 17), (15, 21)), WH, hi=None, lo=SI); p.ink(p.P((14, 7), (25, 4), (28, 16), (17, 19)), OL); p.ink(p.P((14, 7), (25, 4), (26, 8), (15, 11)), YE)
    p.part(p.R(1, 9, 23, 28), WH, hi=None, lo=SI); p.flat(AQ, 3, 11, 20, 18); p.flat(BL, 3, 19, 20, 25); p.ink(p.P((12, 12), (12, 19), (17, 19)), WH); p.ink(p.P((10, 13), (10, 19), (7, 19)), RE); p.flat(BK, 11, 12, 11, 21); p.ink(p.P((6, 21), (18, 21), (16, 23), (8, 23)), MA); p.dot(AQ, (4, 23), (5, 24), (18, 24), (19, 23)); return p
def maps():
    p = Pic()          # a road map, half unfolded on the table, a compass-free red route
    for i, (c, x) in enumerate(((LI, 1), (GN, 8), (LI, 15), (GN, 22))):
        a, b = (9, 5) if i % 2 == 0 else (5, 9); p.part(p.P((x, a), (x + 7, b), (x + 7, b + 19), (x, a + 19)), c, tl=GY if i == 0 else None, br=BK, hi=WH if i % 2 == 0 else None, lo=None)
    p.ink(p.P((2, 20), (8, 16), (15, 21), (22, 18), (28, 21), (28, 26), (22, 22), (15, 26), (8, 22), (2, 26)), AQ); p.ink(p.L((3, 13), (8, 11), (12, 15), (15, 13), (19, 9), (22, 12), (27, 14), w=2), WH); p.ink(p.L((3, 13), (8, 11), (12, 15), (15, 13), (19, 9), (22, 12), (27, 14)), RE)
    p.dot(BK, (18, 20), (19, 20), (10, 20), (11, 20)); return p
def calendar():
    p = Pic()          # a desk calendar on its stand, leaning back
    p.part(p.P((25, 8), (30, 28), (25, 28)), GY, tl=None, hi=None, lo=None); p.part(p.P((5, 5), (24, 5), (27, 28), (2, 28)), WH, lo=SI); p.ink(p.P((5, 6), (23, 6), (24, 11), (5, 11)), RE); p.flat(MA, 4, 12, 24, 12)
    for x in (8, 13, 18): p.flat(BK, x, 3, x, 7); p.flat(WH, x + 1, 3, x + 1, 6)
    p.rows(8, 15, ("..##..#####", ".###..#...#", "#.##......#", "..##.....##", "..##....##.", "..##...##..", "..##..##...", "..##..##...", "..##..##..."), {"#": NA}); return p
def clock():
    p = Pic()          # an alarm clock with two bells, turned a little
    p.part(p.P((9, 27), (12, 25), (10, 31), (7, 31)), GY, hi=None, lo=None); p.part(p.P((22, 25), (25, 27), (27, 31), (24, 31)), GY, hi=None, lo=None); p.part(p.E(3, 2, 13, 11), YE, tl=OL, lo=OL); p.part(p.E(19, 2, 29, 11), YE, tl=OL, lo=OL); p.flat(BK, 16, 2, 16, 6); p.flat(SI, 14, 1, 18, 2); p.part(p.E(4, 6, 28, 29), RE, tl=MA, lo=MA); p.part(p.E(7, 9, 25, 26), WH, tl=BK, br=SI, hi=None, lo=None)
    for x, y in ((16, 11), (16, 24), (9, 17), (23, 17)): p.dot(BK, (x, y), (x, y))
    p.ink(p.L((16, 18), (16, 12), w=1), BK); p.ink(p.L((16, 18), (20, 20)), BK); p.dot(RE, (16, 18)); return p
def music():
    p = Pic()          # a small keyboard on its corner, a note above it
    p.part(p.P((1, 18), (25, 26), (25, 30), (1, 22)), SI, hi=None, lo=None); p.part(p.P((25, 26), (31, 20), (31, 24), (25, 30)), GY, tl=None, hi=None, lo=None); p.part(p.P((1, 18), (7, 12), (31, 20), (25, 26)), SI, tl=GY, br=None, hi=WH, lo=None)
    n = p.E(11, 11, 16, 15) | p.E(20, 11, 25, 16) | p.R(15, 3, 16, 13) | p.R(24, 2, 25, 14) | p.P((15, 3), (25, 1), (25, 4), (15, 6))
    for k in range(7):
        x, y = 3 + k * 3, 18 + k
        for v in range(5):
            p.dot(WH, (x + v, y - v), (x + 1 + v, y - v)); p.dot(GY, (x + 2 + v, y - v + 1))
            if v < 4: p.dot(WH, (x + 1 + v, y - v - 1 + 1))
    for k in (0, 1, 3, 4, 5): x, y = 5 + k * 3, 17 + k; p.dot(BK, (x + 1, y - 1), (x + 2, y - 1), (x + 2, y - 2), (x + 3, y - 2), (x + 3, y - 3))
    p.dot(LI, (29, 21)); front = p.c[..., 3] > 0; p.part(n & ~front, BL, tl=AQ, hi=None, lo=None); return p
def video():
    p = Pic()          # a video cassette, tilted, its two reels in the window
    p.part(p.P((4, 8), (28, 3), (31, 21), (7, 27)), GY, tl=None, br=BK, hi=None, lo=None); p.part(p.P((1, 8), (26, 3), (29, 20), (4, 26)), BK, tl=GY, hi=None, lo=None); p.ink(p.P((4, 10), (24, 6), (25, 10), (5, 14)), WH); p.ink(p.L((4, 10), (24, 6)), RE); p.ink(p.L((4, 11), (24, 7)), RE); p.ink(p.L((7, 13), (18, 11)), NA)
    p.part(p.P((6, 16), (25, 12), (26, 18), (7, 22)), GY, tl=GY, br=SI, hi=None, lo=None)
    for x, y in ((8, 15), (18, 13)): p.ink(p.E(x, y, x + 5, y + 5), WH); p.ink(p.R(x + 2, y + 2, x + 3, y + 3), BK)
    return p
def browser():
    p = Pic()          # a globe on its foot
    p.part(p.E(8, 26, 24, 31), OL, tl=YE, hi=None, lo=None); p.flat(OL, 15, 23, 17, 27); p.ink(p.E(2, 0, 28, 26) & ~p.E(4, 1, 25, 24) & ~p.R(0, 0, 13, 13), OL); p.part(p.E(3, 1, 25, 23), BL, tl=GY, hi=None, lo=NA)
    p.ink(p.P((8, 4), (14, 2), (16, 5), (13, 8), (14, 11), (10, 13), (6, 9)), LI); p.ink(p.P((11, 13), (15, 14), (16, 18), (13, 21), (11, 18)), GN); p.ink(p.P((19, 6), (23, 8), (23, 14), (20, 16), (18, 11)), GN); p.dot(WH, (8, 5), (9, 4), (7, 6), (10, 4), (8, 6)); p.dot(YE, (26, 3), (25, 2)); return p
def files():
    p = Pic()          # a cabinet nearly from the front, one drawer pulled out
    p.part(p.P((3, 4), (7, 1), (25, 1), (21, 4)), SI, br=None, lo=None); p.part(p.P((22, 4), (25, 1), (25, 27), (22, 30)), GY, tl=None, hi=None, lo=None); p.part(p.R(3, 4, 21, 30), SI)
    for y in (6, 23): p.part(p.R(5, y, 19, y + 6 - (y == 23)), SI, tl=GY, br=GY, lo=None); p.part(p.R(10, y + 2, 14, y + 3), BK, tl=None, br=None, hi=None, lo=None); p.flat(WH, 10, y + 4, 14, y + 4)
    p.flat(BK, 5, 13, 20, 20)
    for i, c in enumerate((WH, YE, WH)): p.part(p.P((6 + i, 13 - i % 2), (18 + i, 13 - i % 2), (21 + i, 18), (9 + i, 18)), c, hi=None, lo=None)
    p.part(p.R(8, 16, 26, 25), SI); p.part(p.P((27, 16), (22, 12), (22, 12), (27, 25)), GY, tl=None, hi=None, lo=None) if 0 else None; p.flat(GY, 14, 20, 20, 20); p.flat(BK, 14, 21, 20, 21); p.flat(WH, 13, 17, 21, 17); return p
def weather():
    p = Pic()          # the sun behind a cloud, rain in strokes
    for a, b in (((20, 0), (20, 1)), ((12, 1), (14, 3)), ((28, 1), (26, 3)), ((29, 10), (31, 10)), ((9, 8), (11, 8))): p.ink(p.L(a, b, w=2), YE)
    p.part(p.E(13, 4, 27, 17), YE, tl=OL, lo=OL); p.part(p.E(1, 12, 12, 23) | p.E(7, 8, 20, 22) | p.E(15, 12, 27, 23) | p.R(6, 17, 22, 23), WH, lo=SI)
    p.late = [];
    for x in (7, 13, 19): p.ink(p.L((x + 1, 25), (x - 1, 30)), BL); p.ink(p.L((x + 2, 25), (x, 30)), NA)
    return p
def settings():
    p = Pic()          # a switch plate, and the screwdriver that belongs to it
    p.part(p.R(2, 4, 19, 29), SI); p.part(p.R(7, 10, 14, 23), SI, tl=GY, br=WH, hi=BK, lo=None); p.part(p.P((8, 11), (13, 11), (13, 17), (8, 17)), WH, tl=None, br=None, hi=None, lo=SI); p.flat(GY, 8, 18, 13, 22); p.flat(BK, 8, 18, 13, 18)
    p.dot(GY, (10, 7), (11, 7)); p.dot(BK, (11, 8), (10, 8))
    p.ink(p.L((11, 28), (20, 17), w=3), SI); p.ink(p.L((12, 29), (21, 18)), BK); p.ink(p.L((10, 27), (19, 16)), WH); p.dot(BK, (10, 29), (11, 29), (9, 28))
    p.part(p.P((18, 15), (26, 4), (29, 3), (31, 5), (31, 8), (22, 19)), RE, tl=MA, hi=None, lo=MA); p.ink(p.L((21, 14), (27, 6)), WH); p.ink(p.L((23, 15), (29, 7)), MA); p.part(p.P((17, 15), (18, 14), (23, 18), (21, 20)), YE, tl=OL, hi=None, lo=None); return p
def store():
    p = Pic()          # a shopping basket is taken: a small shop on its corner
    p.part(p.P((3, 13), (16, 19), (16, 30), (3, 24)), WH, hi=None, lo=None); p.part(p.P((16, 19), (29, 13), (29, 24), (16, 30)), SI, tl=None, hi=None, lo=None); p.ink(p.P((5, 17), (9, 19), (9, 24), (5, 22)), AQ); p.ink(p.L((5, 17), (5, 22)), BK); p.ink(p.P((11, 20), (14, 22), (14, 28), (11, 27)), MA); p.ink(p.P((19, 21), (27, 17), (27, 22), (19, 26)), AQ); p.ink(p.L((19, 21), (27, 17)), BK); p.dot(WH, (21, 22), (22, 21), (23, 20))
    p.part(p.P((1, 11), (16, 4), (31, 11), (31, 14), (16, 21), (1, 14)), RE, tl=MA, hi=None, lo=None)
    for i in range(0, 15, 4): p.ink(p.P((1 + i, 11 + i // 2), (3 + i, 12 + i // 2), (3 + i, 15 + i // 2), (1 + i, 14 + i // 2)), WH); p.ink(p.P((18 + i, 18 - i // 2), (19 + i, 18 - i // 2), (19 + i, 20 - i // 2), (18 + i, 20 - i // 2)), WH)
    p.ink(p.L((3, 11), (16, 5), (29, 11)), WH) if 0 else None; return p
def notes():
    p = Pic()          # a pad seen from the side of the table, a pencil across
    p.part(p.P((2, 9), (19, 3), (28, 23), (11, 30)), SI, hi=None, lo=None); p.part(p.P((2, 7), (19, 1), (28, 21), (11, 28)), WH, hi=None, lo=None); p.ink(p.P((3, 7), (19, 2), (20, 5), (4, 10)), GN)
    for i in range(5): p.ink(p.L((6 + i, 14 + i * 3), (17 + i, 10 + i * 3)), AQ)
    p.part(p.P((27, 4), (30, 6), (18, 23), (15, 21)), YE, tl=OL, hi=None, lo=OL); p.ink(p.P((28, 2), (31, 4), (30, 6), (27, 4)), RE); p.ink(p.P((15, 21), (18, 23), (14, 26)), WH); p.dot(BK, (14, 26), (14, 25), (15, 25)); return p
def calculator():
    p = Pic()          # flat on the table, turned
    p.part(p.P((9, 3), (24, 1), (29, 25), (14, 29)), BK, tl=None, hi=None, lo=None); p.part(p.P((6, 3), (22, 0), (27, 24), (11, 28)), GY, tl=WH, hi=None, lo=None); p.part(p.P((8, 5), (20, 3), (21, 8), (9, 10)), LI, tl=BK, br=GN, hi=None, lo=None); p.ink(p.L((17, 5), (18, 7)), BK); p.ink(p.L((15, 5), (16, 8)), BK)
    for j in range(4):
        for i in range(4): x, y = 10 + i * 3 + j, 13 + j * 3 - i // 2 - (i % 2 == 1) * 0; p.dot(RE if i == 3 else WH, (x, y), (x + 1, y)); p.dot(MA if i == 3 else SI, (x, y + 1), (x + 1, y + 1))
    return p
def games():
    p = Pic()          # a die and two checkers on their corner
    p.part(p.P((4, 8), (14, 13), (14, 26), (4, 21)), WH, hi=None, lo=None); p.part(p.P((14, 13), (24, 8), (24, 21), (14, 26)), SI, tl=None, hi=None, lo=None); p.part(p.P((4, 8), (14, 3), (24, 8), (14, 13)), WH, br=GY, hi=None, lo=None); p.ink(p.E(12, 6, 16, 9), RE)
    for x, y in ((6, 13), (11, 21)): p.ink(p.R(x, y, x + 1, y + 2), BK)
    for x, y in ((16, 14), (19, 16), (21, 18), (16, 20), (21, 12)): p.ink(p.R(x, y, x + 1, y + 1), BK)
    p.part(p.E(15, 23, 30, 31), MA, tl=None, hi=None, lo=None); p.part(p.E(15, 20, 30, 28), RE, tl=MA, hi=None, lo=None); p.ink(p.E(18, 22, 27, 26) & ~p.E(19, 23, 26, 25), MA); return p
def health():
    p = Pic()          # a stethoscope over a heart
    h = p.E(2, 6, 16, 20) | p.E(12, 6, 26, 20) | p.P((3, 16), (25, 16), (14, 29)); p.part(h, RE, tl=MA, lo=MA); p.dot(WH, (6, 10), (7, 9), (8, 9), (6, 11))
    p.ink(p.L((18, 1), (16, 9), (20, 14), (25, 13), (29, 7), (28, 1), w=1), BK); p.ink(p.L((17, 1), (15, 9), (19, 15), (26, 14), (30, 7), (29, 1)), GY); p.ink(p.L((21, 15), (21, 22), (25, 25)), BK); p.ink(p.L((22, 15), (22, 21), (25, 24)), GY); p.part(p.E(24, 22, 31, 29), SI, lo=GY); p.dot(BK, (27, 25), (28, 25), (27, 26), (28, 26)); p.flat(SI, 16, 0, 18, 1); p.flat(SI, 28, 0, 30, 1); return p
def contacts():
    p = Pic()          # an address book with letters cut into its side
    p.part(p.P((5, 5), (25, 5), (28, 8), (28, 30), (8, 30), (5, 27)), WH, tl=None, hi=None, lo=SI)
    for i, c in enumerate((RE, YE, LI, AQ, FU)): p.part(p.R(25, 8 + i * 4, 30, 11 + i * 4), c, tl=None, hi=None, lo=None)
    p.part(p.R(3, 2, 24, 26), PU, tl=FU, hi=None, lo=None); p.flat(BK, 6, 3, 6, 25); p.part(p.R(9, 7, 20, 13), WH, tl=BK, br=SI, hi=None, lo=None); p.rows(11, 8, (".#..##.", "#.#.#.#", "###.##.", "#.#.#.#", "#.#.##."), {"#": NA}); return p
def wallet():
    p = Pic()          # open at the top, notes looking out
    p.part(p.P((5, 9), (24, 3), (27, 12), (8, 18)), GN, tl=LI, hi=None, lo=None); p.part(p.P((7, 11), (27, 6), (29, 14), (9, 19)), LI, tl=WH, br=GN, hi=None, lo=None); p.ink(p.E(15, 9, 20, 14), GN)
    p.part(p.P((2, 14), (28, 12), (30, 14), (30, 28), (4, 30), (2, 28)), MA, tl=RE, hi=None, lo=None); p.ink(p.L((4, 16), (28, 14)), OL); p.ink(p.L((5, 28), (28, 26)), OL); p.part(p.P((21, 18), (31, 17), (31, 23), (21, 24)), MA, tl=RE, hi=None, lo=None); p.part(p.R(23, 19, 25, 21), YE, tl=None, br=OL, hi=None, lo=None); return p
def bank():
    p = Pic()          # a small safe on its corner, the door ajar with coins before it
    p.part(p.P((17, 8), (28, 4), (28, 24), (17, 29)), GY, tl=None, hi=None, lo=None); p.part(p.P((2, 7), (13, 3), (28, 4), (17, 8)), SI, tl=GY, br=None, hi=WH, lo=None); p.part(p.P((2, 7), (17, 8), (17, 29), (2, 27)), TE, tl=GY, hi=AQ, lo=None); p.part(p.P((4, 10), (14, 11), (14, 26), (4, 25)), TE, tl=AQ, br=BK, hi=None, lo=None)
    p.part(p.E(6, 13, 12, 19), WH, tl=GY, hi=None, lo=SI); p.dot(BK, (9, 14), (9, 15), (9, 16)); p.flat(SI, 8, 22, 12, 22); p.flat(BK, 8, 23, 12, 23)
    for i in range(3): p.part(p.E(17, 25 - i * 2, 27, 30 - i * 2), YE, tl=OL, hi=None, lo=None)
    return p
def shopping():
    p = Pic()          # a wire basket with a bottle and a loaf
    p.part(p.P((8, 4), (10, 1), (13, 1), (14, 4), (15, 9), (15, 20), (8, 20)), GN, tl=LI, hi=LI, lo=None); p.flat(WH, 9, 11, 13, 15); p.part(p.P((15, 12), (24, 3), (28, 5), (29, 9), (20, 18)), OL, tl=YE, hi=YE, lo=None); p.dot(BK, (21, 8), (22, 9), (24, 6), (25, 7), (18, 11), (19, 12))
    p.part(p.P((1, 14), (30, 14), (26, 30), (5, 30)), RE, tl=None, hi=None, lo=None); p.flat(MA, 2, 14, 29, 15); p.flat(WH, 1, 14, 29, 14)
    for x in range(5, 27, 4): p.ink(p.R(x, 18, x + 1, 26), BK); 
    p.flat(MA, 4, 22, 27, 22); return p
def food():
    p = Pic()          # a plate seen from the table's edge, a fork laid on it, a cherry pie
    p.part(p.E(1, 13, 30, 29), WH, lo=SI); p.ink(p.E(5, 15, 26, 26) & ~p.E(6, 16, 25, 25), SI); p.part(p.P((6, 18), (22, 12), (24, 20), (13, 24)), OL, tl=None, hi=None, lo=None); p.part(p.P((6, 14), (22, 8), (24, 15), (13, 20)), YE, tl=OL, hi=None, lo=OL); p.ink(p.P((7, 17), (13, 21), (24, 17), (24, 18), (13, 23), (7, 19)), RE); p.part(p.E(14, 6, 20, 12), RE, tl=MA, hi=None, lo=MA); p.dot(WH, (16, 8)); p.ink(p.L((17, 6), (19, 2), (21, 1)), GN); return p
def flights():
    p = Pic()          # an airliner climbing to the right
    p.part(p.P((2, 13), (6, 12), (11, 17), (7, 19)), RE, tl=None, hi=None, lo=None); p.part(p.P((14, 13), (19, 11), (11, 3), (8, 4)), SI, hi=None, lo=None); p.part(p.P((5, 19), (8, 16), (24, 7), (29, 6), (31, 8), (28, 12), (10, 22), (6, 22)), WH, lo=SI); p.part(p.P((13, 19), (20, 15), (21, 29), (17, 31)), SI, hi=WH, lo=None); p.part(p.P((3, 20), (8, 20), (7, 26), (4, 26)), RE, tl=None, hi=None, lo=None)
    for i in range(6): p.dot(NA, (12 + i * 2, 17 - i))
    p.dot(BK, (27, 8), (28, 8), (29, 8)); p.ink(p.L((8, 21), (26, 12)), BL); return p
def travel():
    p = Pic()          # a suitcase on its corner with stickers
    p.part(p.P((22, 11), (30, 8), (30, 24), (22, 28)), OL, tl=None, hi=None, lo=None); p.part(p.P((2, 8), (10, 5), (30, 8), (22, 11)), YE, tl=OL, br=None, hi=None, lo=None); p.part(p.P((2, 8), (22, 11), (22, 28), (2, 25)), OL, tl=GY, hi=YE, lo=None)
    p.ink(p.L((12, 7), (12, 3), (20, 4), (20, 8), w=2), BK); p.ink(p.P((5, 12), (11, 13), (11, 18), (5, 17)), RE); p.ink(p.L((6, 14), (10, 15)), WH); p.ink(p.E(13, 17, 19, 23), AQ); p.ink(p.L((14, 20), (18, 20)), NA); p.ink(p.P((5, 20), (9, 21), (9, 24), (5, 23)), WH)
    for x, y in ((2, 8), (22, 11), (2, 24), (21, 27)): p.dot(WH, (x, y))
    return p
def car():
    p = Pic()          # a small car, three quarters from the front
    p.part(p.P((8, 12), (13, 5), (25, 5), (29, 11), (30, 14), (16, 16)), RE, tl=MA, hi=None, lo=None); p.ink(p.P((10, 12), (14, 7), (19, 7), (17, 14)), AQ); p.ink(p.P((21, 7), (25, 7), (27, 12), (20, 14)), TE); p.ink(p.L((12, 11), (15, 8)), WH)
    p.ink(p.E(3, 20, 8, 28), BK); p.ink(p.E(12, 22, 16, 28), BK)
    p.part(p.P((2, 15), (8, 12), (17, 14), (30, 12), (31, 21), (17, 26), (3, 24)), RE, tl=MA, hi=WH, lo=MA); p.ink(p.L((17, 15), (17, 25)), MA)
    p.part(p.E(3, 17, 7, 21), YE, tl=BK, hi=WH, lo=None); p.part(p.E(12, 18, 16, 22), YE, tl=BK, hi=WH, lo=None); p.flat(BK, 8, 19, 11, 21); p.flat(SI, 3, 23, 16, 24); p.flat(WH, 3, 23, 16, 23)
    for x, y in ((19, 19), (26, 16)): p.ink(p.E(x, y, x + 5, y + 8), BK); p.ink(p.E(x + 1, y + 2, x + 3, y + 5), SI)
    return p
def train():
    p = Pic()          # a locomotive coming round to the right
    p.part(p.P((14, 7), (30, 3), (30, 20), (14, 27)), GN, tl=None, hi=None, lo=None)
    for x in (17, 22, 27): p.ink(p.P((x, 11 - (x - 17) // 4), (x + 2, 10 - (x - 17) // 4), (x + 2, 14 - (x - 17) // 4), (x, 15 - (x - 17) // 4)), YE)
    p.part(p.P((2, 6), (18, 1), (30, 3), (14, 7)), SI, tl=GY, br=None, hi=WH, lo=None); p.part(p.P((2, 7), (14, 8), (14, 27), (2, 24)), LI, tl=GN, hi=None, lo=GN); p.ink(p.P((4, 10), (12, 11), (12, 16), (4, 15)), NA); p.ink(p.L((5, 11), (7, 11)), AQ); p.dot(AQ, (5, 12)); p.flat(YE, 3, 18, 13, 19)
    for x in (4, 11): p.flat(WH, x, 21, x + 1, 22)
    p.ink(p.L((1, 30), (30, 23)), GY); p.ink(p.L((1, 29), (30, 22)), BK); p.flat(BK, 3, 25, 6, 28); p.flat(BK, 11, 26, 14, 28); return p
def fitness():
    p = Pic()          # a dumbbell lying on the floor
    p.ink(p.L((8, 21), (24, 11), w=3), SI); p.ink(p.L((8, 20), (24, 10)), WH); p.ink(p.L((9, 23), (25, 13)), BK)
    for x, y in ((20, 4), (2, 14)):
        p.part(p.E(x + 3, y - 2, x + 9, y + 12), RE, tl=MA, hi=None, lo=None); p.part(p.E(x, y, x + 6, y + 14), RE, tl=MA, hi=WH, lo=MA); p.ink(p.E(x + 2, y + 5, x + 4, y + 9), WH)
    return p
def news():
    p = Pic()          # a folded paper lying on the table
    p.part(p.P((3, 11), (19, 5), (31, 18), (14, 26)), SI, tl=None, hi=None, lo=None); p.part(p.P((1, 9), (18, 2), (30, 16), (13, 24)), WH, tl=GY, hi=None, lo=SI); p.ink(p.P((5, 9), (17, 4), (19, 6), (7, 11)), BK); p.ink(p.P((8, 13), (14, 10), (18, 14), (12, 18)), RE); p.dot(YE, (12, 13), (13, 13), (12, 14), (13, 14))
    for i in range(4): p.ink(p.L((17 + i * 2, 10 + i * 2), (20 + i * 2, 8 + i * 2)), GY)
    p.ink(p.L((14, 20), (24, 15)), GY); p.ink(p.L((16, 21), (26, 17)), GY); p.ink(p.L((1, 10), (13, 25)), GY); p.ink(p.L((1, 12), (13, 27)), BK); return p
def books():
    p = Pic()          # three books, lying and leaning
    p.part(p.P((2, 23), (18, 27), (18, 31), (2, 27)), BL, tl=NA, hi=AQ, lo=None); p.part(p.P((18, 27), (30, 22), (30, 26), (18, 31)), WH, tl=None, hi=None, lo=SI); p.part(p.P((2, 23), (14, 18), (30, 22), (18, 27)), BL, tl=AQ, br=NA, hi=None, lo=None)
    p.part(p.P((5, 5), (11, 3), (16, 21), (10, 24)), RE, tl=MA, lo=MA); p.ink(p.L((7, 9), (12, 7)), YE); p.ink(p.L((10, 20), (15, 18)), YE); p.part(p.P((11, 3), (22, 1), (27, 18), (16, 21)), RE, tl=MA, hi=None, lo=MA); p.ink(p.P((15, 6), (20, 5), (22, 10), (17, 11)), YE); p.dot(MA, (18, 8), (19, 8)); return p
def recorder():
    p = Pic()          # a dictating machine lying on the table, one window, one red key
    p.part(p.P((26, 8), (28, 10), (15, 30), (13, 28)), BK, tl=None, hi=None, lo=None); p.part(p.P((15, 1), (26, 8), (13, 28), (2, 21)), SI, lo=GY); p.part(p.P((15, 5), (22, 9), (15, 20), (8, 16)), TE, tl=BK, br=WH, hi=None, lo=None); p.ink(p.E(13, 8, 18, 12), WH); p.ink(p.E(10, 13, 15, 17), WH); p.flat(BK, 15, 10, 16, 10); p.flat(BK, 12, 15, 13, 15)
    p.part(p.P((6, 18), (11, 21), (9, 24), (4, 21)), RE, tl=MA, hi=None, lo=MA); return p
def podcasts():
    p = Pic()          # a studio microphone on its table stand
    p.part(p.E(6, 25, 26, 31), GY, tl=GY, hi=SI, lo=None); p.part(p.R(15, 20, 17, 27), GY, tl=None, hi=SI, lo=None); p.ink(p.E(6, 4, 26, 23) & ~p.E(8, 3, 24, 21) & p.R(0, 13, 31, 31), GY); p.ink(p.L((8, 19), (13, 23), (19, 23), (24, 19)), BK); m = p.E(10, 0, 22, 11) | p.R(10, 6, 22, 15) | p.E(10, 10, 22, 21); p.part(m, SI, lo=GY)
    for y in (4, 6, 8): p.flat(BK, 12, y, 20, y); p.dot(WH, (12, y + 1), (13, y + 1))
    p.flat(RE, 11, 11, 21, 13); p.flat(MA, 12, 14, 21, 14); p.flat(BK, 16, 1, 16, 9); return p
def radio():
    p = Pic()          # a table radio with a round dial, turned to the left
    p.ink(p.L((22, 9), (29, 0)), WH); p.ink(p.L((23, 9), (30, 0)), BK); p.part(p.P((1, 11), (6, 8), (30, 8), (25, 11)), OL, tl=YE, br=None, hi=None, lo=None); p.part(p.P((25, 11), (30, 8), (30, 24), (25, 28)), MA, tl=None, hi=None, lo=None); p.part(p.R(1, 11, 25, 28), OL, tl=YE, hi=None, lo=MA)
    p.ink(p.R(3, 13, 12, 25), MA)
    for y in range(13, 26, 2): p.flat(YE, 3, y, 12, y)
    p.part(p.E(14, 13, 23, 22), WH, tl=BK, br=SI, hi=None, lo=None); p.ink(p.L((18, 18), (21, 15)), RE); p.dot(BK, (18, 18), (16, 16), (18, 15), (16, 20), (21, 19)); p.part(p.E(14, 23, 17, 26), SI, tl=BK, hi=WH, lo=None); p.part(p.E(20, 23, 23, 26), SI, tl=BK, hi=WH, lo=None); p.flat(BK, 3, 29, 6, 29); p.flat(BK, 21, 29, 24, 29); return p
def tv():
    p = Pic()          # a small set on its corner, a bright picture on the bulging glass
    p.ink(p.L((14, 7), (8, 0)), WH); p.ink(p.L((15, 7), (9, 0)), BK); p.ink(p.L((16, 7), (22, 1)), BK); p.part(p.P((21, 10), (30, 6), (30, 22), (21, 28)), BK, tl=None, hi=None, lo=None); p.part(p.P((1, 8), (11, 5), (30, 6), (21, 10)), SI, tl=GY, br=None, hi=WH, lo=None); p.part(p.P((1, 8), (21, 10), (21, 28), (1, 25)), PU, tl=GY, hi=FU, lo=None); p.part(p.P((3, 11), (16, 12), (16, 25), (3, 23)), AQ, tl=BK, br=SI, hi=None, lo=None); p.ink(p.P((4, 18), (15, 20), (15, 24), (4, 22)), LI); p.ink(p.E(6, 13, 10, 17), YE); p.ink(p.P((11, 20), (13, 15), (15, 20)), GN)
    p.part(p.R(18, 13, 19, 14), WH, tl=None, hi=None, lo=None); p.part(p.R(18, 17, 19, 18), WH, tl=None, hi=None, lo=None); p.dot(RE, (18, 23)); p.ink(p.R(23, 14, 28, 14), GY); p.ink(p.R(23, 17, 28, 17), GY); return p
def translate():
    p = Pic()          # a dictionary lying open, a letter of two scripts on its pages
    p.part(p.P((1, 10), (4, 7), (28, 7), (31, 10), (31, 28), (17, 28), (15, 29), (1, 28)), RE, tl=MA, hi=None, lo=None); p.part(p.P((3, 7), (8, 5), (15, 8), (15, 26), (8, 23), (3, 25)), WH, tl=GY, br=SI, hi=None, lo=None); p.part(p.P((16, 8), (23, 5), (29, 7), (29, 25), (23, 23), (16, 26)), WH, tl=SI, hi=None, lo=SI); p.flat(GY, 15, 8, 15, 27)
    p.rows(5, 9, ("..##...", "..##...", ".#..#..", ".#..#..", ".####..", "#....#.", "#....#."), {"#": BL}); p.rows(19, 9, ("...#....", "...##...", "########", ".#....#.", "..#..#..", "...##...", "..#..#..", "##....##"), {"#": RE})
    for y in (19, 21): p.flat(GY, 5, y, 12, y); p.flat(GY, 19, y, 26, y)
    return p
def school():
    p = Pic()          # a slate, an apple before it
    p.part(p.P((1, 5), (24, 2), (28, 23), (5, 27)), YE, tl=OL, hi=None, lo=OL); p.part(p.P((4, 8), (22, 5), (25, 20), (7, 24)), BK, tl=OL, br=YE, hi=None, lo=None); p.rows(8, 10, (".#......##.", "##..#..#..#", ".#.###...#.", ".#..#...#..", ".#.....####"), {"#": WH})
    a = p.E(14, 17, 23, 28) | p.E(20, 17, 29, 28) | p.E(17, 22, 26, 30); p.part(a, RE, tl=MA, hi=None, lo=MA); p.dot(WH, (17, 20), (17, 21), (18, 19)); p.ink(p.L((21, 18), (22, 14)), OL); p.ink(p.P((23, 16), (26, 13), (28, 13), (26, 16)), LI); return p
def drawing():
    p = Pic()          # a palette with three colors, a brush across
    p.part(p.E(1, 7, 27, 28), YE, tl=OL, lo=OL); p.part(p.E(16, 20, 21, 24), TE, tl=BK, br=WH, hi=None, lo=None); p.c[p.E(17, 21, 20, 23)] = 0
    for x, y, c, d in ((5, 14, RE, MA), (10, 10, BL, NA), (17, 10, LI, GN), (6, 20, WH, SI)): p.part(p.E(x, y, x + 4, y + 3), c, tl=None, br=d, hi=None, lo=None)
    p.part(p.P((26, 1), (30, 3), (19, 17), (16, 15)), BL, tl=AQ, hi=None, lo=NA); p.part(p.P((16, 14), (19, 17), (16, 20), (14, 18)), SI, tl=WH, hi=None, lo=None); p.part(p.P((13, 18), (16, 20), (13, 23), (9, 24)), RE, tl=MA, hi=None, lo=None); return p
def recipes():
    p = Pic()          # a pot with its lid lifted, steam under it
    p.flat(BK, 0, 18, 3, 20); p.flat(BK, 26, 18, 30, 20); p.part(p.E(3, 13, 26, 20) | p.R(3, 17, 26, 26) | p.E(3, 22, 26, 30), RE, tl=MA, lo=MA); p.part(p.E(4, 13, 25, 19), OL, tl=BK, br=WH, hi=None, lo=None); p.ink(p.E(8, 15, 13, 17), LI); p.ink(p.E(15, 14, 21, 17), RE); p.dot(YE, (14, 17), (15, 17), (7, 16), (22, 16)); p.ink(p.L((6, 21), (6, 25)), WH); p.part(p.P((3, 13), (5, 9), (22, 4), (28, 7), (29, 10), (9, 16)), SI, lo=GY); p.part(p.E(12, 2, 17, 7), BK, tl=GY, hi=None, lo=None); return p
def coffee():
    p = Pic()          # a cup seen from above, on its saucer
    p.part(p.E(1, 17, 28, 31), WH, lo=SI); p.ink(p.E(5, 20, 24, 29), SI); p.ink(p.E(21, 10, 30, 21) & ~p.E(23, 12, 28, 19), BL); p.ink(p.L((26, 20), (30, 17), (30, 13)), BK); p.part(p.E(4, 8, 24, 17) | p.P((4, 13), (24, 13), (20, 26), (9, 26)), BL, tl=NA, hi=AQ, lo=NA); p.part(p.E(4, 7, 24, 17), WH, tl=GY, br=GY, hi=None, lo=None); p.ink(p.E(6, 9, 22, 16), MA); p.ink(p.L((8, 11), (12, 10)), OL)
    for x in (10, 16): p.ink(p.L((x, 6), (x + 1, 4), (x, 2), (x + 1, 0)), SI); p.ink(p.L((x + 1, 6), (x + 2, 4), (x + 1, 2), (x + 2, 0)), WH)
    return p
def tickets():
    p = Pic()          # two tickets torn from a roll
    for q, c, d in ((((8, 14), (25, 3), (31, 12), (14, 23)), AQ, TE), (((1, 13), (23, 11), (24, 23), (2, 26)), RE, MA)): p.part(p.P(*q), c, tl=d, hi=WH, lo=d)
    for y in range(12, 24, 2): p.dot(WH, (18, y), (18, y))
    p.rows(6, 15, ("..#..", "..#..", "#####", ".###.", ".#.#."), {"#": YE}); p.flat(WH, 13, 16, 16, 16); p.flat(WH, 13, 19, 16, 19); p.c[p.E(0, 17, 2, 21)] = 0; p.c[p.E(23, 15, 25, 19)] = 0; return p
def flashlight():
    p = Pic()          # a flashlight, lit, seen from the side and a little from the front
    p.ink(p.P((17, 4), (27, 14), (31, 7), (28, 3), (24, 0)), YE); p.ink(p.P((21, 7), (24, 10), (30, 6), (28, 3), (25, 1)), WH); p.part(p.P((11, 12), (18, 19), (8, 30), (5, 30), (1, 26), (1, 23)), RE, tl=MA, lo=MA); p.part(p.P((14, 4), (17, 4), (27, 14), (27, 17), (17, 20), (11, 14)), SI, lo=GY); p.part(p.P((15, 3), (18, 3), (28, 13), (28, 16)), WH, tl=GY, hi=None, lo=None); p.part(p.P((9, 18), (11, 17), (13, 19), (11, 21)), BK, tl=GY, hi=None, lo=None); p.ink(p.L((3, 23), (10, 15)), WH); return p
def compass():
    p = Pic()          # a brass pocket compass with its lid open behind
    p.part(p.E(9, 0, 29, 14), OL, tl=YE, lo=None); p.ink(p.E(13, 3, 25, 11), YE); p.part(p.E(3, 11, 27, 31), OL, tl=YE, hi=None, lo=None); p.part(p.E(3, 9, 27, 27), YE, tl=OL, lo=OL); p.part(p.E(6, 11, 24, 25), WH, tl=BK, br=SI, hi=None, lo=None)
    p.ink(p.P((14, 17), (16, 19), (21, 13)), RE); p.ink(p.P((14, 17), (16, 19), (9, 23)), NA); p.dot(BK, (15, 12), (15, 24), (7, 18), (23, 18), (15, 13), (15, 23)); return p
def scanner():
    p = Pic()          # a flat scanner with the lid up, a page on the glass
    p.part(p.P((3, 15), (8, 1), (30, 1), (27, 15)), SI, hi=WH, lo=GY); p.part(p.P((1, 21), (5, 15), (29, 15), (26, 21)), GY, tl=WH, br=None, hi=None, lo=None); p.ink(p.P((5, 20), (8, 16), (26, 16), (24, 20)), AQ); p.ink(p.P((9, 20), (11, 16), (20, 16), (19, 20)), WH); p.ink(p.L((12, 17), (18, 17)), NA); p.ink(p.L((11, 19), (15, 19)), NA); p.ink(p.L((23, 16), (21, 20)), LI)
    p.part(p.R(1, 21, 26, 28), SI, tl=GY, lo=None); p.part(p.P((26, 21), (30, 15), (30, 22), (26, 28)), GY, tl=None, hi=None, lo=None); p.flat(LI, 4, 25, 5, 25); p.flat(BK, 16, 24, 23, 25); p.flat(WH, 16, 26, 23, 26); return p
def passwords():
    p = Pic()          # two keys on a ring
    p.ink(p.E(3, 1, 15, 13) & ~p.E(5, 3, 13, 11), GY); p.ink(p.L((4, 9), (4, 5), (8, 2)), WH)
    k = (p.E(8, 7, 17, 16) & ~p.E(11, 9, 14, 12)) | p.P((14, 13), (17, 12), (29, 26), (28, 29), (26, 28)) | p.P((24, 21), (27, 19), (28, 21), (26, 24)); p.part(k, YE, tl=OL, lo=OL)
    k = (p.E(1, 10, 10, 19) & ~p.E(4, 12, 7, 15)) | p.P((4, 18), (7, 18), (10, 30), (7, 31)) | p.P((8, 25), (12, 24), (12, 26), (9, 27)) | p.P((8, 21), (11, 20), (11, 22), (8, 23)); p.part(k, SI, lo=GY); return p
def security():
    p = Pic()          # a padlock, turned, its bow thick and bright
    b = (p.E(7, 1, 23, 19) & ~p.E(11, 5, 19, 16) & p.R(0, 0, 31, 12)) | p.R(7, 10, 10, 16) | p.R(20, 10, 23, 16); p.part(b, SI, lo=GY); p.part(p.P((25, 15), (29, 12), (29, 27), (25, 30)), OL, tl=None, hi=None, lo=None); p.part(p.P((4, 15), (8, 12), (29, 12), (25, 15)) & ~p.R(11, 0, 19, 11), YE, tl=OL, br=None, hi=None, lo=None); p.part(p.R(4, 15, 25, 30), YE, tl=OL, lo=OL); b2 = p.R(8, 11, 10, 13) | p.R(21, 11, 22, 13); p.ink(b2, SI)
    p.ink(p.E(12, 18, 16, 22) | p.R(13, 21, 15, 26), BK); p.flat(WH, 16, 22, 16, 26); return p
def assistant():
    p = Pic()          # a hotel bell on a counter, a card beside it that says yes
    p.part(p.E(2, 18, 27, 28), OL, tl=YE, hi=None, lo=None); p.part((p.E(5, 6, 24, 30) & p.R(0, 0, 31, 20)) | p.E(5, 17, 24, 23), YE, tl=OL, lo=OL); p.part(p.R(13, 3, 16, 7), SI, lo=None); p.ink(p.L((8, 16), (9, 12), (12, 9)), WH)
    for a, b in (((3, 6), (6, 9)), ((26, 6), (23, 9)), ((1, 12), (3, 13)), ((28, 12), (26, 13))): p.ink(p.L(a, b), WH)
    return p
def search():
    p = Pic()          # a page, a magnifying glass over it
    p.part(p.P((2, 2), (20, 1), (22, 25), (4, 27)), WH, lo=SI)
    for i in range(6): p.ink(p.L((6, 7 + i * 3), (17, 6 + i * 3)), GY)
    p.ink(p.L((21, 21), (29, 29), w=4), MA); p.ink(p.L((22, 20), (30, 28)), RE); p.ink(p.L((20, 23), (28, 31)), BK); p.part(p.E(8, 7, 24, 23), SI, tl=GY, hi=WH, lo=GY); p.part(p.E(10, 9, 22, 21), AQ, tl=BK, br=WH, hi=None, lo=None); p.ink(p.L((13, 16), (19, 15)), NA); p.ink(p.L((13, 18), (18, 18)), NA); p.ink(p.L((12, 13), (14, 11), (16, 11)), WH); return p
def downloads():
    p = Pic()          # an arrow into a drive with a disk in its slot
    p.part(p.P((1, 20), (6, 15), (30, 15), (26, 20)), SI, tl=GY, br=None, hi=WH, lo=None); p.part(p.P((26, 20), (30, 15), (30, 25), (26, 30)), GY, tl=None, hi=None, lo=None); p.part(p.R(1, 20, 26, 30), SI, lo=GY); p.flat(BK, 5, 24, 18, 25); p.flat(BL, 7, 23, 16, 24); p.flat(WH, 5, 26, 18, 26); p.flat(LI, 21, 27, 23, 27)
    p.part(p.P((12, 0), (19, 0), (19, 9), (24, 9), (15, 18), (7, 9), (12, 9)), GN, tl=LI, hi=LI, lo=None); return p
def cloud():
    p = Pic()          # a dish that talks to a far away store, its cable into a box of tapes
    p.ink(p.P((12, 17), (16, 17), (20, 27), (9, 27)), GY); p.ink(p.L((13, 18), (10, 27)), WH); p.ink(p.L((16, 18), (20, 27)), BK); p.part(p.P((3, 27), (24, 27), (26, 31), (1, 31)), SI, lo=None)
    p.part(p.P((5, 2), (9, 1), (24, 16), (23, 20), (16, 21), (8, 16), (4, 8)), GY, tl=GY, hi=None, lo=None); p.part(p.P((6, 1), (10, 1), (18, 7), (24, 15), (24, 18), (20, 17), (11, 10)), WH, tl=GY, br=GY, hi=None, lo=SI); p.ink(p.L((15, 10), (24, 5)), BK); p.ink(p.L((15, 9), (24, 4)), SI); p.part(p.E(22, 1, 28, 7), RE, tl=MA, hi=WH, lo=MA); p.dot(LI, (5, 29), (6, 29)); return p
def home():
    p = Pic()          # a cottage on its corner with a tree
    p.ink(p.E(21, 6, 31, 20), GN); p.ink(p.E(22, 7, 27, 12), LI); p.flat(MA, 26, 19, 27, 27); p.part(p.P((2, 15), (12, 19), (12, 30), (2, 25)), WH, tl=GY, hi=None, lo=None); p.part(p.P((12, 19), (24, 15), (24, 25), (12, 30)), YE, tl=None, hi=None, lo=None); p.ink(p.P((15, 21), (18, 20), (18, 27), (15, 28)), MA); p.ink(p.P((20, 19), (22, 18), (22, 21), (20, 22)), AQ); p.ink(p.P((5, 19), (9, 20), (9, 24), (5, 22)), AQ); p.ink(p.L((7, 19), (7, 23)), BK)
    p.part(p.R(17, 2, 20, 9), RE, tl=MA, hi=None, lo=None); p.part(p.P((0, 15), (7, 5), (18, 3), (26, 14), (12, 20)), RE, tl=MA, hi=None, lo=None); p.ink(p.P((7, 6), (12, 19), (1, 15)), MA); p.ink(p.L((8, 7), (13, 18)), WH); return p
def people():
    p = Pic()          # two persons, from the chest up, one before the other
    p.part(p.E(16, 14, 31, 36) & p.R(0, 0, 31, 27), GN, tl=LI, hi=None, lo=None); p.part(p.E(19, 3, 28, 14), YE, tl=OL, hi=None, lo=OL); p.ink((p.E(18, 1, 29, 12) & p.R(0, 0, 31, 6)) | p.R(27, 5, 29, 9), MA)
    p.part(p.E(1, 18, 21, 44) & p.R(0, 0, 31, 31), BL, tl=AQ, hi=None, lo=None); p.ink(p.P((8, 19), (14, 19), (11, 25)), WH); p.ink(p.P((10, 20), (12, 20), (12, 26), (11, 28), (10, 26)), RE); p.part(p.E(5, 6, 16, 20), YE, tl=OL, hi=None, lo=OL); p.ink((p.E(4, 4, 17, 17) & p.R(0, 0, 31, 9)) | p.R(4, 8, 5, 12), BK); return p
def pets():
    p = Pic()          # a bone and a ball beside a bowl
    p.part(p.E(17, 1, 30, 14), LI, tl=GN, lo=GN); p.ink(p.L((18, 9), (22, 10), (27, 7), (29, 4)), WH); b = p.P((6, 16), (17, 5), (20, 8), (9, 19)) | p.E(14, 2, 19, 7) | p.E(18, 6, 23, 11) | p.E(3, 13, 8, 18) | p.E(7, 17, 12, 22); p.part(b, WH, lo=SI)
    p.part(p.P((3, 19), (28, 19), (31, 30), (0, 30)), BL, tl=NA, hi=AQ, lo=NA); p.part(p.E(3, 16, 28, 23), BL, tl=AQ, hi=None, lo=None); p.ink(p.E(6, 17, 25, 21), MA); p.dot(OL, (9, 18), (12, 19), (15, 18), (18, 19), (21, 18), (10, 20), (16, 20)); p.rows(12, 25, ("#.....#", "#######", "#.....#"), {"#": WH}); return p
def plants():
    p = Pic()          # a potted plant with broad leaves and a flower
    for q, c in (((15, 17), (6, 14), (1, 6), (8, 7), (15, 13)), GN), (((16, 17), (24, 15), (30, 8), (23, 8), (16, 13)), GN), (((15, 16), (10, 8), (13, 0), (17, 6), (17, 15)), LI): p.part(p.P(*q), c, tl=LI if c == GN else GN, hi=None, lo=None)
    p.ink(p.L((16, 16), (21, 5)), GN); p.part(p.E(18, 0, 26, 8), RE, tl=MA, hi=None, lo=MA); p.flat(YE, 21, 3, 23, 5); p.part(p.P((6, 20), (25, 20), (22, 31), (9, 31)), OL, tl=YE, hi=None, lo=MA); p.part(p.R(4, 16, 27, 21), OL, tl=YE, hi=YE, lo=MA); return p
def sleep():
    p = Pic()          # a bed on its corner, the blanket turned back
    p.part(p.P((17, 2), (30, 8), (30, 25), (17, 18)), OL, tl=YE, hi=None, lo=None); p.part(p.P((1, 17), (12, 23), (12, 29), (1, 23)), OL, tl=YE, hi=None, lo=None); p.part(p.P((12, 23), (30, 14), (30, 20), (12, 29)), WH, tl=None, hi=None, lo=SI); p.part(p.P((1, 17), (18, 8), (30, 14), (12, 23)), WH, tl=GY, br=SI, hi=None, lo=None)
    p.part(p.P((1, 16), (12, 10), (23, 16), (12, 22)), BL, tl=AQ, br=None, hi=None, lo=None); p.part(p.P((12, 22), (23, 16), (23, 21), (12, 27)), NA, tl=None, hi=None, lo=None); p.ink(p.P((12, 10), (14, 9), (25, 15), (23, 16)), AQ); p.part(p.P((16, 7), (20, 5), (28, 9), (28, 12), (25, 13), (16, 9)), WH, tl=GY, br=GY, hi=None, lo=None); p.flat(BK, 2, 24, 3, 27); p.flat(BK, 11, 29, 12, 31); p.flat(BK, 29, 21, 30, 27); return p
def calm():
    p = Pic()          # a candle in its holder
    p.part(p.E(3, 22, 25, 31), YE, tl=OL, lo=OL); p.ink(p.E(22, 21, 31, 29) & ~p.E(24, 23, 29, 27), OL); p.part(p.R(10, 12, 18, 26), WH, tl=GY, hi=None, lo=SI); p.ink(p.P((10, 12), (18, 12), (18, 16), (16, 14), (14, 17), (12, 13)), SI); p.flat(BK, 14, 9, 14, 12); p.ink(p.E(10, 2, 18, 11) | p.P((12, 4), (14, 0), (16, 4)), YE); p.ink(p.E(12, 5, 16, 10), RE); p.ink(p.E(13, 7, 15, 10), WH); p.flat(BK, 14, 10, 14, 12); return p
def sports():
    p = Pic()          # a tennis racket and its ball
    p.ink(p.L((15, 18), (5, 29), w=4), RE); p.ink(p.L((14, 17), (4, 28)), WH); p.ink(p.L((16, 20), (7, 30)), BK); p.ink(p.E(10, 1, 29, 21), MA); p.ink(p.E(11, 1, 27, 19), RE); p.ink(p.E(13, 3, 26, 18), TE); m = p.E(13, 3, 26, 18); p.c[m] = 0
    yy, xx = np.mgrid[:32, :32]; p.ink(m & ((xx % 3 == 0) | (yy % 3 == 0)), WH); p.part(p.E(19, 19, 30, 30), LI, tl=GN, lo=GN); p.ink(p.L((21, 21), (24, 24), (24, 28)), WH); return p
def work():
    p = Pic()          # a briefcase, a little from the left
    p.part(p.P((1, 11), (5, 9), (5, 25), (1, 22)), BK, tl=GY, hi=None, lo=None); p.ink(p.L((12, 9), (12, 5), (22, 5), (22, 9), w=2), BK); p.ink(p.L((12, 5), (21, 5)), GY); p.part(p.R(4, 9, 30, 28), MA, tl=RE, hi=None, lo=None)
    p.ink(p.L((5, 14), (12, 18), (22, 18), (29, 14)), BK); p.ink(p.L((5, 15), (12, 19), (22, 19), (29, 15)), RE); p.part(p.R(14, 15, 20, 21), YE, tl=OL, hi=None, lo=OL); p.flat(BK, 17, 17, 17, 19); return p
def gifts():
    p = Pic()          # a parcel on its corner with a bow
    p.part(p.P((2, 12), (15, 18), (15, 31), (2, 25)), BL, tl=AQ, hi=None, lo=None); p.part(p.P((15, 18), (29, 12), (29, 25), (15, 31)), NA, tl=None, hi=None, lo=None); p.part(p.P((2, 12), (16, 6), (29, 12), (15, 18)), BL, tl=AQ, br=NA, hi=None, lo=None)
    p.ink(p.P((7, 14), (10, 16), (10, 28), (7, 26)), YE); p.ink(p.P((20, 16), (23, 14), (23, 27), (20, 29)), OL); p.ink(p.P((7, 14), (10, 16), (24, 10), (21, 8)), YE); p.ink(p.P((9, 9), (12, 7), (23, 14), (20, 16)), YE); p.part(p.P((15, 11), (6, 9), (5, 3), (10, 2)), YE, tl=OL, hi=None, lo=OL); p.part(p.P((16, 11), (18, 2), (24, 1), (26, 6)), YE, tl=OL, hi=None, lo=OL); p.part(p.E(13, 8, 18, 12), RE, tl=MA, hi=None, lo=None); return p
def tasks():
    p = Pic()          # a clipboard, tilted, two of three lines ticked
    p.part(p.P((3, 5), (24, 2), (28, 27), (7, 30)), OL, tl=YE, hi=None, lo=MA); p.part(p.P((6, 8), (22, 5), (25, 24), (9, 27)), WH, tl=GY, br=SI, hi=None, lo=None); p.part(p.P((9, 4), (12, 3), (12, 1), (16, 0), (17, 2), (20, 2), (20, 6), (10, 7)), SI, lo=GY)
    for i in range(3):
        y = 12 + i * 5; p.ink(p.L((14 + i // 2, y + 1), (20 + i // 2, y)), GY)
        if i < 2: p.ink(p.L((9 + i, y), (10 + i, y + 2), (13 + i, y - 2)), RE); p.ink(p.L((9 + i, y + 1), (10 + i, y + 3), (13 + i, y - 1)), RE)
        else: p.ink(p.R(10, y, 12, y + 2), GY); p.dot(WH, (11, y + 1))
    return p
def meetings():
    p = Pic()          # three people behind a table, from the front
    for x, y, c, d, h in ((0, 5, GN, LI, MA), (20, 5, PU, FU, OL), (10, 2, BL, AQ, BK)):
        p.part(p.E(x, y + 10, x + 11, y + 34) & p.R(0, 0, 31, 27), c, tl=d, hi=None, lo=None); p.part(p.E(x + 2, y, x + 9, y + 11), YE, tl=OL, hi=None, lo=OL); p.ink(p.E(x + 1, y - 1, x + 10, y + 9) & p.R(0, 0, 31, y + 2), h); p.flat(h, x + 1, y + 2, x + 2, y + 5)
    p.ink(p.P((14, 13), (17, 13), (16, 18), (15, 18)), WH); p.ink(p.R(15, 14, 16, 18), RE)
    p.part(p.P((3, 19), (28, 19), (31, 24), (0, 24)), OL, tl=YE, br=None, hi=None, lo=None); p.part(p.R(0, 25, 31, 30), MA, tl=None, hi=RE, lo=None); p.ink(p.P((13, 20), (18, 20), (19, 22), (12, 22)), WH); p.ink(p.P((5, 20), (9, 20), (8, 22), (4, 22)), WH); p.ink(p.P((22, 20), (26, 20), (27, 22), (23, 22)), WH); return p


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from icons import JOBS
    out = pathlib.Path(__file__).resolve().parents[2] / "icons/sixteen-colors"; out.mkdir(exist_ok=True)
    for name in JOBS:
        p = globals()[name]().tips(); a = Image.new("RGBA", (36, 36)); a.paste(Image.fromarray(p.c), (2, 2)); a.resize((432, 432), 0).save(out / f"{name}.webp", lossless=True, exact=False, method=6)
