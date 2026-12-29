"""Office Blue: 32 by 32 dots in a grid of 36, clear full colors, their shade in steps mixed by fine dots.
The edge lies inside the thing: gray or a darker tone at the top and left, black at the right and foot, and no shadow. Books and machines stand on their corner, windows and paper lie flat.

  python3 tools/styles/officeblue.py        writes icons/office-blue/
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


B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 + 1 / 32
BLU = "#CCECFF #99CCFF #6699FF #3366FF #0033CC #003399 #000066".split()
GRN = "#CCFFCC #99FF66 #33CC33 #009933 #006633 #003300".split()
YEL = "#FFFFCC #FFFF66 #FFCC00 #FF9900 #996600 #663300".split()
PUR = "#E6CCFF #CC99FF #9966FF #6633CC #663399 #330066".split()
GRA = "#FFFFFF #EAEAEA #CCCCCC #B2B2B2 #868686 #4D4D4D".split()
PAP = "#FFFFFF #F1F1F1 #DDDDDD #C0C0C0".split()
REDS = "#FFCCCC #FF7C80 #FF3300 #CC0000 #800000".split()
class Fine(Pic):
    def face(s, m, ramp, a=0., b=1., way=(1, 1)):
        """Lays ramp steps over the mask, from a to b (0 the first step, 1 the last) along a direction."""
        if not m.any(): return m
        y, x = np.mgrid[0:s.n, 0:s.n]; t = x * way[0] + y * way[1]; lo, hi = t[m].min(), t[m].max(); t = np.clip((t - lo) / max(hi - lo, 1), 0, 1); v = (a + (b - a) * t) * (len(ramp) - 1)
        k = np.clip(np.floor(v + B4[y % 4, x % 4]).astype(int), 0, len(ramp) - 1); c = np.array([(*rgb(h), 255) for h in ramp], np.uint8); s.c[m] = c[k][m]; return m
    def body(s, m, ramp, a=0., b=1., way=(1, 1), tl=GY, br=BK, hi=None):
        s.face(m, ramp, a, b, way); q = np.pad(m, 1); U, D, L, R = ~q[:-2, 1:-1], ~q[2:, 1:-1], ~q[1:-1, :-2], ~q[1:-1, 2:]; d = m & (D | R); u = m & (U | L) & ~d
        if hi:
            i = np.pad(m & ~d & ~u, 1); s.ink(i[1:-1, 1:-1] & (~i[:-2, 1:-1] | ~i[1:-1, :-2]), hi)
        if tl: s.ink(u, tl)
        if br: s.ink(d, br)
        return m


SKIN = "#FFE0B8 #FFCC99 #E6A870 #A86C3C".split(); WOOD = YEL[2:]
def bust(p, x, y, hair, coat, tie=None, k=0):
    p.body(p.E(x - 8, y + 12, x + 8, y + 32) & p.R(0, 0, 31, min(y + 22, 31)), coat, .2, .75, (1, 1), tl=coat[-2]); p.ink(p.P((x - 3, y + 12), (x + 3, y + 12), (x, y + 18)), WH)
    if tie: p.ink(p.P((x - 1, y + 13), (x + 1, y + 13), (x + 1, y + 19), (x, y + 20), (x - 1, y + 19)), tie)
    p.body(p.E(x - 5, y, x + 5, y + 13), SKIN, .1, .7, (1, .4), tl=SKIN[3]); p.body((p.E(x - 6, y - 2, x + 6, y + 9) & ~p.E(x - 3, y + 3, x + 7, y + 16)) & p.R(0, 0, 31, y + (10 if k else 6)), hair, .2, .9, (1, 1), tl=hair[-1])
HB, HR, HY = "#996633 #663300 #331A00".split(), "#4D4D4D #262626 #000000".split(), "#FF9900 #CC6600 #7A3D00".split()
def phone():
    p = Fine()          # a pocket telephone lying turned, its front and its long right side
    p.body(p.P((22, 1), (24, 1), (24, 9), (21, 9)), BLU, .8, 1, (1, 0), tl=BLU[3])
    p.body(p.P((8, 28), (20, 5), (26, 8), (29, 11), (17, 31), (13, 31)), BLU, .75, 1, (1, 1), tl=None)
    p.body(p.P((4, 25), (14, 5), (18, 4), (26, 8), (26, 11), (16, 29), (12, 30), (5, 27)), BLU, .12, .72, (1, 1), tl=BLU[5], hi=BLU[0])
    p.body(p.P((14, 9), (22, 13), (19, 19), (11, 15)), GRN, .1, .5, (1, 1), tl=BK, br=GRN[0]); p.ink(p.L((14, 12), (18, 14)), GRN[5]); p.ink(p.L((13, 14), (16, 15)), GRN[5])
    p.ink(p.L((17, 7), (20, 8)), BLU[6])
    for r in range(3):
        for c in range(3): x, y = 9 + c * 3 - r, 18 + c + r * 3; p.flat(WH, x, y, x + 1, y); p.flat(BLU[6], x, y + 1, x + 1, y + 1)
    return p
def messages():
    p = Fine()          # a pad of notes with a pencil lying over it
    p.body(p.P((27, 5), (30, 7), (30, 29), (27, 30)), YEL, .7, 1, (0, 1), tl=None); p.body(p.R(2, 5, 27, 30), YEL, .02, .3, (1, 1), tl=YEL[4], hi=WH); p.body(p.R(2, 3, 27, 8), BLU, .3, .75, (0, 1), tl=BLU[5])
    for x in range(5, 26, 4): p.flat(BK, x, 1, x + 1, 5); p.flat(WH, x, 1, x, 4)
    for y, x in ((12, 23), (15, 20), (18, 23), (21, 12), (24, 10)): p.flat(BLU[3], 6, y, x, y)
    p.body(p.P((14, 26), (24, 12), (28, 15), (18, 28), (13, 29)), REDS, .3, .8, (1, .6), tl=REDS[3]); p.ink(p.P((14, 25), (18, 28), (13, 29)), YEL[0]); p.dot(BK, (13, 29), (13, 28), (14, 29)); p.body(p.P((24, 12), (26, 9), (30, 12), (28, 15)), GRA, .1, .6, (1, 0)); return p
def mail():
    p = Fine()          # an opened letter, straight from the front, the sheet halfway out
    p.body(p.P((1, 14), (13, 5), (18, 5), (30, 14), (30, 16), (1, 16)), YEL, .3, .6, (0, 1), tl=YEL[4], br=YEL[4])
    p.body(p.R(5, 1, 26, 24), PAP, 0, .22, (1, 1), tl=GY, br=BK); p.flat(BLU[4], 8, 4, 15, 5)
    for y, x in ((8, 23), (10, 21), (12, 23), (14, 18)): p.flat(BLU[2], 8, y, x, y)
    p.face(p.P((1, 14), (15, 23), (16, 23), (30, 14), (30, 30), (1, 30)), YEL, .02, .42, (0, 1))
    p.ink(p.L((2, 29), (12, 21)), YEL[3]); p.ink(p.L((29, 29), (19, 21)), YEL[3]); p.ink(p.L((2, 16), (15, 24)), WH); p.ink(p.L((16, 24), (29, 16)), WH); p.ink(p.L((1, 14), (15, 23)), YEL[4]); p.ink(p.L((16, 23), (30, 14)), YEL[4])
    p.flat(YEL[4], 1, 14, 1, 30); p.flat(BK, 1, 30, 30, 30); p.flat(BK, 30, 15, 30, 30); return p
def camera():
    p = Fine()          # a small camera turned a little, silver and blue
    p.body(p.P((26, 9), (30, 6), (30, 22), (26, 27)), GRA, .75, 1, (0, 1), tl=None); p.body(p.P((2, 9), (6, 6), (30, 6), (26, 9)), GRA, 0, .4, (1, 0), tl=GY, br=None); p.body(p.P((10, 6), (12, 3), (22, 3), (21, 6)), GRA, .3, .7, tl=GY); p.body(p.R(2, 9, 26, 27), GRA, .1, .6, (0, 1), tl=GY, hi=WH)
    p.face(p.R(3, 14, 25, 23), BLU, .45, .8, (1, 1)); p.body(p.R(4, 10, 8, 12), YEL, 0, .3, tl=BK); p.body(p.R(20, 10, 24, 12), BLU, .1, .9, (1, 0), tl=BK)
    p.body(p.E(8, 10, 21, 25), GRA, .1, .9, (1, 1), tl=GY); p.body(p.E(10, 12, 19, 23), BLU, 1, .45, (1, 1), tl=BK, br=BLU[2]); p.flat(WH, 12, 14, 13, 15); p.dot(WH, (14, 14)); p.flat(REDS[2], 24, 5, 26, 5); return p
def photos():
    p = Fine()          # a print of a lighthouse, flat, a strip of film standing out behind it
    p.body(p.R(9, 0, 31, 13), PUR, .7, 1, (1, 1), tl=PUR[3]); p.body(p.R(24, 8, 31, 20), PUR, .8, 1, (1, 1), tl=None)
    for x in range(11, 30, 3): p.flat(WH, x, 2, x + 1, 2)
    for x in (11, 17, 23): p.body(p.R(x, 4, x + 5, 12), YEL, .05, .5, (0, 1), tl=YEL[3], br=YEL[4])
    for x in range(26, 30, 3): p.flat(WH, x, 15, x + 1, 15)
    q = Fine()
    q.body(q.R(1, 7, 27, 30), PAP, 0, .18, (1, 1), tl=GY)
    q.face(q.R(4, 10, 24, 21), BLU, .45, .0, (0, 1)); q.face(q.R(4, 21, 24, 26), BLU, .5, .85, (0, 1)); q.ink(q.L((5, 23), (9, 23)), BLU[1]); q.ink(q.L((8, 25), (12, 25)), BLU[1])
    q.face(q.P((13, 27 - 1), (15, 21), (24, 20), (24, 26)), GRN, .3, .8, (0, 1))
    q.face(q.P((17, 14), (21, 14), (22, 22), (16, 22)), GRA, 0, .6, (1, 0)); q.face(q.P((17, 16), (21, 16), (21, 18), (17, 18)), REDS, .45, .85, (1, 0)); q.face(q.P((16, 20), (22, 20), (22, 21), (16, 21)), REDS, .45, .85, (1, 0))
    q.flat(BK, 16, 14, 22, 14); q.flat(YEL[1], 18, 12, 20, 13); q.flat(BK, 21, 12, 21, 13); q.flat(BK, 17, 12, 17, 13); q.flat(REDS[3], 17, 11, 21, 11); q.flat(REDS[3], 18, 10, 20, 10); q.ink(q.P((4, 11), (15, 12), (4, 14)), YEL[0]); a = np.roll(q.c, (1, -1), (0, 1)); a[0] = 0; m = a[..., 3] > 0; p.c[m] = a[m]; return p
def maps():
    p = Fine()          # a folded map standing open, a route on it
    for i, (x0, y0, y1) in enumerate(((1, 6, 3), (8, 3, 7), (16, 7, 3), (23, 3, 6))):
        x1 = x0 + 7; m = p.P((x0, y0), (x1, y1), (x1, y1 + 22), (x0, y0 + 22)); p.body(m, GRN if i != 2 else YEL, .05 + .18 * (i % 2), .3 + .18 * (i % 2), (0, 1), tl=GRN[4], br=BK if i == 3 else GRN[3])
        p.ink(p.L((x0, y0 + 22), (x1, y1 + 22)), BK)
    p.ink(p.L((2, 20), (8, 17), (16, 20), (23, 15), (29, 18), w=3), BLU[2]); p.ink(p.L((2, 21), (8, 18), (16, 21), (23, 16), (29, 19)), BLU[1])
    p.ink(p.L((5, 26), (7, 13), (13, 10), (18, 14), (21, 10), (26, 9)), REDS[3]); p.ink(p.L((6, 26), (8, 13)), REDS[2]); p.body(p.R(24, 7, 27, 10), REDS, .4, .7, tl=REDS[4]); p.body(p.R(4, 24, 7, 27), REDS, .4, .7, tl=REDS[4]); return p
def calendar():
    p = Fine()          # a tear-off block on a slanting stand
    p.body(p.P((25, 7), (30, 28), (30, 30), (25, 30)), BLU, .75, 1, (0, 1), tl=None); p.body(p.R(2, 3, 25, 30), PAP, 0, .3, (1, 1), tl=GY); p.body(p.R(2, 3, 25, 11), BLU, .3, .75, (0, 1), tl=BLU[5], hi=BLU[1], br=BLU[5]); p.ink(p.L((25, 3), (25, 30)), BK)
    for x in (7, 19): p.flat(BK, x, 1, x + 1, 6); p.flat(WH, x, 1, x, 5)
    p.rows(6, 14, (".##...#####", "###...#####", ".##......##", ".##.....##.", ".##.....##.", ".##....##..", ".##....##..", ".##....##..", "####...##.."), {"#": REDS[3]}); p.flat(GRA[3], 5, 25, 20, 25); p.flat(GRA[3], 5, 27, 15, 27); p.ink(p.P((20, 30), (25, 25), (25, 30)), GRA[2]); p.ink(p.L((20, 30), (25, 25)), GRA[4]); p.flat(BK, 2, 30, 25, 30); return p
def clock():
    p = Fine()          # a round wall clock with a blue rim
    p.body(p.E(1, 1, 30, 30), BLU, .2, .85, (1, 1), tl=BLU[5], hi=BLU[0]); p.body(p.E(5, 5, 26, 26), PAP, 0, .35, (1, 1), tl=BLU[6], br=BLU[1])
    for a in range(12): x, y = 15.5 + 8.6 * np.sin(a * np.pi / 6), 15.5 - 8.6 * np.cos(a * np.pi / 6); p.dot(BK if a % 3 == 0 else GRA[4], (int(x + .5), int(y + .5)))
    p.ink(p.L((15, 16), (15, 9), w=2), BK); p.ink(p.L((15, 16), (21, 19), w=2), BK); p.ink(p.L((13, 20), (20, 9)), REDS[2]); p.flat(REDS[3], 14, 15, 16, 17); return p
def music():
    p = Fine()          # a loudspeaker on its corner, a note beside it
    p.body(p.P((1, 5), (7, 1), (21, 1), (16, 5)), YEL, .5, .75, (1, 0), tl=YEL[4], br=None); p.body(p.P((16, 5), (21, 1), (21, 25), (16, 30)), YEL, .78, 1, (0, 1), tl=None); p.body(p.R(1, 5, 16, 30), YEL, .5, .8, (1, 1), tl=YEL[4], hi=YEL[2])
    p.face(p.R(3, 7, 14, 28), GRA, .84, 1, (1, 1)); p.body(p.E(6, 8, 11, 13), GRA, .1, .7, tl=BK, br=GRA[3]); p.flat(BK, 8, 10, 9, 11)
    p.body(p.E(3, 16, 14, 27), GRA, .35, .75, tl=BK, br=GRA[2]); p.body(p.E(5, 18, 12, 25), BLU, .85, .3, tl=BK, br=BLU[2]); p.body(p.E(7, 20, 10, 23), GRA, 0, .6, tl=WH, br=GRA[4])
    n = p.E(17, 23, 24, 29) | p.R(23, 8, 24, 26) | p.P((23, 7), (25, 8), (30, 13), (31, 17), (29, 20), (28, 16), (24, 13)); p.body(n, GRN, .2, .6, (1, 1), tl=GRN[4], hi=GRN[0]); return p
def video():
    p = Fine()          # a clapper board, turned a little
    p.body(p.P((2, 12), (27, 12), (30, 10), (30, 27), (27, 30), (2, 30)), BLU, .7, 1, (1, 1), tl=BLU[4]); p.body(p.R(2, 12, 27, 30), BLU, .45, .85, (1, 1), tl=BLU[5], hi=BLU[2])
    q = p.P((1, 7), (26, 0), (28, 5), (3, 12)); p.body(q, GRA, 0, .3, tl=GY)
    for x in (3, 10, 17, 24): p.ink(q & p.P((x, 12), (x + 3, 12), (x + 1, 0), (x - 2, 0)), BK)
    r = p.R(2, 12, 27, 16); p.body(r, GRA, 0, .3, tl=GY)
    for x in (4, 11, 18, 25): p.ink(r & p.P((x, 12), (x + 3, 12), (x + 5, 16), (x + 2, 16)), BK)
    p.flat(WH, 5, 20, 24, 20); p.flat(WH, 5, 25, 24, 25); p.flat(WH, 14, 20, 14, 27); p.flat(YEL[1], 6, 22, 11, 23); p.flat(YEL[1], 17, 22, 21, 23); p.flat(BLU[1], 6, 27, 10, 27); p.dot(BK, (4, 10)); return p
def browser():
    p = Fine()          # a globe with a sheet of paper before it
    m = p.E(1, 1, 27, 27); p.body(m, BLU, .15, .9, (1, 1), tl=BLU[5], hi=BLU[0])
    for q in (p.P((5, 6), (11, 3), (15, 5), (13, 9), (9, 10), (10, 13), (6, 14), (3, 10)), p.P((8, 15), (13, 16), (14, 20), (10, 25), (8, 21)), p.P((19, 5), (24, 8), (26, 14), (23, 18), (19, 14), (17, 9))): p.face(q & p.E(2, 2, 26, 26), GRN, .2, .8, (1, 1))
    p.body(p.P((14, 13), (26, 13), (30, 17), (30, 30), (14, 30)), PAP, 0, .25, (1, 1), tl=GY); p.body(p.P((26, 13), (26, 17), (30, 17)), PAP, .6, 1, tl=GY)
    p.flat(REDS[2], 17, 16, 23, 17)
    for y, x in ((20, 27), (22, 25), (24, 27), (26, 22)): p.flat(BLU[3], 17, y, x, y)
    return p
def files():
    p = Fine()          # three ring binders side by side, turned on their corner
    p.body(p.P((21, 11), (30, 5), (30, 22), (21, 28)), PUR, .62, 1, (1, 1), tl=None)
    p.body(p.P((1, 6), (11, 1), (30, 5), (21, 11)), PAP, .1, .5, (1, 1), tl=GY, br=None)
    for k in range(4): p.ink(p.L((4 + k * 2, 6 - k), (22 + k * 2, 10 - k)), GRA[3] if k % 2 else WH)
    for i, r in enumerate((BLU, GRN, PUR)):
        x, y = 1 + i * 7, 6 + i * 2 - (i == 2)
        p.body(p.P((x, y), (x + 6, y + 1), (x + 6, y + 19), (x, y + 18)), r, .15, .7, (1, 1), tl=r[-2], hi=r[0])
        p.ink(p.P((x + 2, y + 4), (x + 4, y + 4), (x + 4, y + 9), (x + 2, y + 9)), WH); p.flat(GRA[4], x + 2, y + 5, x + 4, y + 5); p.flat(GRA[4], x + 2, y + 7, x + 3, y + 7)
        p.flat(r[-1], x + 2, y + 12, x + 4, y + 14); p.dot(GRA[2], (x + 3, y + 13))
    return p
def weather():
    p = Fine()          # a sun half behind a cloud, straight rain lines
    for a in range(12): x, y = 20 + 11 * np.cos(a * np.pi / 6), 10.5 + 11 * np.sin(a * np.pi / 6); p.ink(p.L((20 + 7 * np.cos(a * np.pi / 6), 10.5 + 7 * np.sin(a * np.pi / 6)), (x, y), w=2), YEL[1])
    p.body(p.E(13, 4, 27, 17), YEL, .1, .55, (1, 1), tl=YEL[5]); c = p.E(1, 13, 12, 23) | p.E(6, 8, 19, 22) | p.E(15, 12, 27, 23) | p.R(6, 16, 21, 23); p.body(c, ["#FFFFFF", "#EEF6FF", "#CCE0FF", "#99B8E8", "#6688C0"], 0, .7, (.3, 1), tl=BLU[5])
    for x in (6, 12, 18, 24): p.ink(p.L((x, 25), (x - 2, 30)), BLU[5]); p.ink(p.L((x + 1, 25), (x - 1, 30)), BLU[2])
    return p
def settings():
    p = Fine()          # a tool box on its corner, a hammer and a wrench standing in it
    p.body(p.P((1, 16), (11, 11), (30, 16), (20, 21)), BLU, .85, 1, tl=BLU[5], br=BLU[3])
    w = p.L((17, 17), (23, 5), w=3) | p.E(19, 0, 28, 8); w &= ~p.P((23, 4), (24, -1), (28, -1), (26, 4)); p.body(w, GRA, 0, .8, (1, 1), tl=GY)
    p.body(p.P((13, 17), (9, 5), (12, 5), (16, 17)), YEL, .35, .75, (1, 0), tl=YEL[4]); p.body(p.P((2, 4), (4, 1), (14, 1), (15, 2), (15, 6), (6, 6), (4, 7)), GRA, .05, .8, (0, 1), tl=GY)
    p.body(p.P((1, 16), (20, 21), (20, 31), (1, 26)), BLU, .15, .7, (1, 1), tl=BLU[5], hi=BLU[0]); p.body(p.P((20, 21), (30, 16), (30, 26), (20, 31)), BLU, .72, 1, (1, 1), tl=None)
    p.body(p.P((6, 18), (9, 19), (9, 23), (6, 22)), YEL, .2, .6, tl=YEL[4]); return p
def store():
    p = Fine()          # a paper bag with string handles, turned
    p.ink(p.L((7, 10), (7, 4), (9, 2), (15, 2), (17, 4), (17, 10), w=2), REDS[4]); p.body(p.P((21, 9), (30, 6), (30, 26), (21, 31)), GRN, .65, 1, (0, 1), tl=None); p.body(p.R(2, 9, 21, 30), GRN, .15, .7, (1, 1), tl=GRN[5], hi=GRN[0]); p.ink(p.L((25, 8), (25, 28)), GRN[5]); p.flat(BK, 6, 11, 7, 12); p.flat(BK, 16, 11, 17, 12); p.ink(p.L((7, 11), (7, 9)), REDS[4]); p.ink(p.L((17, 11), (17, 9)), REDS[4])
    p.body(p.P((6, 18), (9, 15), (17, 15), (17, 25), (6, 25)), PAP, 0, .3, tl=GRN[5]); p.dot(BK, (9, 17)); p.flat(REDS[3], 9, 19, 15, 20); p.flat(BLU[3], 9, 22, 13, 22); return p
def notes():
    p = Fine()          # a fountain pen on a written sheet
    p.body(p.P((2, 2), (20, 2), (25, 7), (25, 30), (2, 30)), PAP, 0, .25, (1, 1), tl=GY); p.body(p.P((20, 2), (20, 7), (25, 7)), PAP, .6, 1, tl=GY)
    for y, x in ((6, 16), (10, 21), (13, 21), (16, 17), (19, 14), (22, 11)): p.flat(BLU[2], 5, y, x, y)
    p.body(p.P((14, 23), (26, 8), (28, 7), (31, 10), (30, 12), (18, 26)), PUR, .15, .85, (1, .8), tl=PUR[5]); p.body(p.P((11, 28), (14, 22), (18, 26)), YEL, .1, .6, (1, 0), tl=YEL[4]); p.dot(BK, (11, 28), (12, 27), (13, 26)); p.body(p.P((21, 15), (23, 12), (27, 15), (25, 18)), YEL, .1, .6, (1, 0), tl=YEL[4]); return p
def calculator():
    p = Fine()          # a pocket calculator on its corner
    p.body(p.P((21, 5), (27, 2), (30, 4), (30, 26), (24, 31), (21, 31)), GRA, .75, 1, (0, 1), tl=None); p.body(p.P((3, 4), (9, 1), (28, 1), (22, 4)), GRA, 0, .4, (1, 0), tl=GY, br=None); p.body(p.R(3, 4, 23, 30), GRA, .15, .65, (1, 1), tl=GY, hi=WH); p.body(p.R(5, 6, 21, 12), GRN, .2, .2, (1, 0), tl=BK, br=WH); p.flat("#99FF66", 6, 7, 20, 11); p.rows(8, 7, (".#..##..###", "##....#...#", ".#...#...#.", ".#..#...#..", "###.###.#.."), {"#": GRN[5]})
    for r in range(4):
        for c in range(4): k = REDS if (r, c) == (3, 3) else YEL if c == 3 else BLU; x, y = 6 + c * 4, 14 + r * 4; p.flat(BK, x, y, x + 2, y + 2); p.flat(k[2], x, y, x + 1, y + 1); p.dot(k[0], (x, y))
    return p
def games():
    p = Fine()          # a joystick on its base
    p.body(p.P((2, 21), (14, 16), (30, 20), (18, 26)), GRA, .05, .4, (1, 0), tl=GY); p.body(p.P((2, 21), (18, 26), (18, 31), (2, 26)), GRA, .3, .6, (1, 1), tl=GY); p.body(p.P((18, 26), (30, 20), (30, 25), (18, 31)), GRA, .75, 1, (1, 1), tl=None)
    p.body(p.E(10, 17, 20, 23), GRA, .8, 1, tl=GRA[4], br=BK); p.body(p.P((13, 20), (12, 8), (16, 8), (17, 20)), GRA, .3, 1, (1, 0), tl=GRA[4]); p.body(p.E(9, 1, 18, 11), REDS, .2, .85, (1, 1), tl=REDS[4]); p.flat(WH, 11, 3, 12, 4)
    p.body(p.E(22, 18, 26, 21), REDS, .35, .7, tl=REDS[4]); p.dot(GRN[1], (6, 23), (7, 23)); return p
def health():
    p = Fine()          # a heart with a line of the pulse
    h = p.E(1, 3, 16, 17) | p.E(15, 3, 30, 17) | p.P((2, 13), (29, 13), (16, 29), (15, 29)); p.body(h, REDS, .15, .9, (1, 1), tl=REDS[4]); p.face(p.E(4, 6, 8, 10), REDS, 0, .15); p.ink(p.L((1, 16), (9, 16), (12, 10), (16, 22), (19, 13), (21, 16), (30, 16), w=2) & h, WH); return p
def contacts():
    p = Fine()          # a card index in a tray, turned
    p.body(p.P((3, 14), (10, 9), (30, 13), (23, 19)), BLU, .85, 1, tl=BLU[5])
    for i, (c, x, y) in enumerate(((GRN, 9, 3), (YEL, 7, 6), (PAP, 5, 9))): p.body(p.P((x, y), (x + 5, y + 1), (x + 5 + 2, y + 1), (x + 18, y + 3), (x + 18, y + 13), (x, y + 10)), c, .02, .35, (1, 1), tl=GY if c is PAP else c[4])
    p.body(p.E(8, 11, 12, 15), YEL, .3, .5, tl=YEL[4]); p.ink(p.P((7, 18), (8, 16), (12, 16), (13, 18)), BLU[4]); p.ink(p.L((15, 14), (20, 15)), BLU[4]); p.ink(p.L((15, 17), (20, 18)), GRA[4])
    p.body(p.P((3, 17), (23, 21), (23, 31), (3, 26)), BLU, .15, .7, (1, 1), tl=BLU[5], hi=BLU[0]); p.body(p.P((23, 21), (30, 14), (30, 24), (23, 31)), BLU, .72, 1, (1, 1), tl=None); p.body(p.P((9, 21), (16, 22), (16, 26), (9, 25)), PAP, 0, .4, tl=GRA[4]); return p
def wallet():
    p = Fine()          # a purse with a clasp, a bank note and a card looking out
    p.body(p.P((6, 6), (26, 3), (28, 14), (8, 18)), GRN, .1, .5, (1, 0), tl=GRN[4]); p.body(p.E(14, 6, 20, 12), GRN, .5, .8, tl=GRN[5], br=GRN[5]); p.body(p.P((3, 10), (22, 8), (22, 16), (3, 18)), BLU, .1, .6, (1, 0), tl=BLU[5]); p.ink(p.L((5, 12), (20, 10)), WH)
    p.body(p.P((1, 13), (27, 13), (30, 16), (30, 28), (28, 30), (1, 30)), YEL, .62, .95, (.4, 1), tl=YEL[4], hi=YEL[3]); p.body(p.P((20, 18), (30, 18), (30, 24), (20, 24)), YEL, .55, .85, (0, 1), tl=YEL[5]); p.body(p.E(21, 19, 25, 23), YEL, 0, .5, tl=YEL[5]); p.ink(p.L((3, 27), (26, 27)) & (np.mgrid[0:32, 0:32][1] % 3 < 2), YEL[2]); return p
def bank():
    p = Fine()          # a building with columns, seen from the corner a little
    p.body(p.P((1, 10), (14, 2), (16, 2), (30, 10), (30, 12), (1, 12)), GRA, .0, .5, (.3, 1), tl=GY); p.ink(p.P((8, 9), (15, 5), (22, 9)), GRA[3]); p.flat(BLU[6], 3, 13, 28, 25); p.body(p.E(13, 6, 17, 9), YEL, .1, .5, tl=YEL[4], br=YEL[4])
    for x in (3, 10, 17, 24): p.body(p.R(x, 13, x + 4, 25), GRA, 0, .6, (1, 0), tl=GY); p.ink(p.R(x + 1, 14, x + 1, 24), WH)
    p.body(p.R(2, 25, 29, 27), GRA, .1, .3, tl=GY); p.body(p.R(0, 28, 31, 30), GRA, .2, .5, tl=GY); return p
def shopping():
    p = Fine()          # a wire cart, seen from the side and turned
    p.ink(p.L((1, 4), (6, 5), (13, 24), (28, 24), w=2), BK); p.ink(p.L((1, 3), (6, 4), (12, 23), (27, 23)), GRA[3]); p.ink(p.L((26, 19), (24, 24), w=2), GRA[4]); p.body(p.P((7, 8), (30, 8), (27, 20), (11, 20)), BLU, .05, .4, (1, 1), tl=BLU[5], br=BLU[6])
    for x in range(10, 30, 3): p.ink(p.L((x, 9), (x if x > 18 else x + 2, 19)), BLU[4])
    for y in (12, 16): p.ink(p.L((9 + (y - 8) // 4, y), (28 - (y - 8) // 4, y)), BLU[4])
    p.body(p.R(12, 2, 18, 9), REDS, .2, .7, tl=REDS[4]); p.flat(WH, 14, 4, 16, 6); p.body(p.E(19, 3, 26, 9), GRN, .1, .6, tl=GRN[4]); p.flat(BLU[4], 8, 8, 29, 8); p.flat(WH, 9, 9, 28, 9)
    for x in (11, 23): p.body(p.E(x, 25, x + 5, 30), GRA, .3, .9, tl=GRA[4]); p.dot(WH, (x + 2, 27))
    p.flat(REDS[3], 0, 2, 3, 4); return p
def food():
    p = Fine()          # a slice of pizza on a plate
    p.body(p.E(0, 12, 31, 30), GRA, 0, .4, (0, 1), tl=GY); p.body(p.E(5, 15, 26, 26), GRA, .25, .05, (0, 1), tl=GRA[3], br=WH); p.body(p.P((5, 9), (27, 7), (28, 11), (16, 26), (15, 26), (5, 13)), YEL, .5, .8, tl=YEL[4]); p.body(p.P((5, 9), (27, 7), (15, 23)), YEL, .1, .45, (1, 1), tl=YEL[4], br=YEL[4]); p.body(p.P((3, 8), (5, 5), (27, 3), (29, 5), (28, 9), (5, 11)), YEL, .5, .85, (0, 1), tl=YEL[5])
    for x, y in ((9, 11), (18, 10), (13, 16)): p.body(p.E(x, y, x + 5, y + 4), REDS, .35, .75, tl=REDS[4], br=REDS[4])
    p.flat(GRN[3], 15, 13, 16, 14); p.flat(GRN[3], 8, 15 - 1, 8, 14); p.dot(GRN[3], (19, 16), (18, 17), (12, 12)); return p
def flights():
    p = Fine()          # an airliner climbing to the right
    p.body(p.P((17, 13), (8, 1), (12, 1), (24, 11)), BLU, .15, .6, (1, 1), tl=BLU[5]); p.body(p.P((2, 20), (4, 27), (24, 15), (29, 9), (30, 5), (26, 5), (20, 8), (6, 20)), GRA, 0, .55, (.6, 1), tl=GY, hi=WH); p.body(p.P((2, 22), (0, 12), (3, 12), (9, 19)), BLU, .3, .8, (0, 1), tl=BLU[5])
    p.body(p.P((14, 17), (22, 13), (24, 30), (21, 30)), BLU, .1, .7, (1, 1), tl=BLU[5]); p.body(p.P((4, 24), (9, 22), (11, 28), (9, 28)), BLU, .3, .8, tl=BLU[5])
    for k in range(5): p.dot(BLU[5], (10 + k * 3, 19 - k * 2 + (k > 2)))
    p.ink(p.P((26, 7), (28, 6), (28, 8), (26, 9)), BLU[5]); return p
def travel():
    p = Fine()          # a suitcase on its corner, a label on the handle
    p.ink(p.L((8, 9), (8, 4), (17, 4), (17, 9), w=2), BK); p.ink(p.L((8, 8), (8, 4), (16, 4)), GRA[3]); p.body(p.P((24, 10), (30, 7), (30, 24), (24, 30)), PUR, .75, 1, (0, 1), tl=None); p.body(p.P((1, 10), (7, 7), (30, 7), (24, 10)), PUR, .1, .4, (1, 0), tl=PUR[4], br=None); p.body(p.R(1, 10, 24, 30), PUR, .25, .75, (1, 1), tl=PUR[5], hi=PUR[0])
    for x in (5, 18): p.body(p.R(x, 10, x + 2, 30), YEL, .2, .7, (0, 1), tl=YEL[4], br=YEL[5]); p.flat(WH, x, 15, x + 2, 15); p.flat(BK, x, 17, x + 2, 17)
    p.body(p.P((9, 17), (16, 15), (16, 22), (9, 24)), PAP, 0, .3, tl=GRA[4]); p.ink(p.L((11, 19), (14, 18)), REDS[3]); p.ink(p.L((11, 21), (14, 20)), BLU[3]); return p
def car():
    p = Fine()          # a small car from the front corner
    for x, y in ((3, 21), (15, 23), (25, 19)): p.body(p.E(x, y, x + 5, y + 7), GRA, .9, 1, tl=BK)
    p.body(p.P((6, 13), (9, 5), (21, 4), (27, 11), (27, 14), (18, 16)), BLU, .1, .6, (1, 1), tl=BLU[5]); p.body(p.P((8, 13), (10, 7), (17, 7), (18, 15)), GRA, 0, .4, (1, 1), tl=BLU[5], br=BLU[5]); p.body(p.P((20, 14), (19, 7), (22, 6), (26, 11), (26, 12)), GRA, .4, .7, tl=BLU[5], br=BLU[5])
    p.body(p.P((18, 15), (30, 11), (31, 14), (31, 22), (19, 27)), BLU, .55, .95, (0, 1), tl=BLU[4]); p.body(p.P((1, 14), (6, 12), (18, 15), (20, 18), (20, 27), (2, 25), (1, 22)), BLU, .1, .65, (0, 1), tl=BLU[5], hi=BLU[0])
    p.body(p.E(24, 17, 30, 25), GRA, .85, 1, tl=BK); p.body(p.E(26, 19, 29, 23), GRA, .1, .5, tl=GRA[4])
    for x, y in ((2, 17), (14, 19)): p.body(p.E(x, y, x + 4, y + 4), YEL, 0, .4, tl=BLU[6], br=BLU[6])
    p.flat(BLU[6], 8, 19, 12, 20); p.body(p.P((1, 23), (20, 25), (20, 27), (1, 25)), GRA, 0, .4, tl=GRA[4]); return p
def train():
    p = Fine()          # an express from its front corner
    p.body(p.P((15, 6), (30, 2), (30, 22), (15, 28)), BLU, .5, .8, (0, 1), tl=BLU[5]); p.ink(p.P((16, 9), (29, 5), (29, 11), (16, 16)), BLU[6])
    for x in (18, 23, 27): p.ink(p.P((x, 9 - (x - 18) // 4), (x + 2, 8 - (x - 18) // 4), (x + 2, 13 - (x - 18) // 3), (x, 14 - (x - 18) // 3)), YEL[1])
    p.ink(p.P((16, 19), (29, 14), (29, 16), (16, 21)), WH); p.body(p.P((5, 5), (12, 4), (16, 7), (17, 28), (3, 28), (2, 17)), GRA, 0, .5, (1, 1), tl=GY); p.body(p.P((5, 8), (14, 8), (15, 15), (4, 15)), BLU, .8, 1, (1, 1), tl=BLU[6], br=GRA[1]); p.ink(p.L((6, 13), (10, 9)), BLU[2]); p.face(p.R(4, 18, 15, 21), REDS, .4, .7); p.body(p.R(4, 23, 7, 25), YEL, 0, .4, tl=GRA[4]); p.body(p.R(12, 23, 15, 25), YEL, 0, .4, tl=GRA[4]); p.body(p.P((3, 28), (17, 28), (30, 23), (30, 25), (17, 31), (4, 31)), GRA, .8, 1, tl=None); return p
def fitness():
    p = Fine()          # a stop watch on a cord
    p.body(p.R(13, 1, 18, 7), GRA, .1, .7, (1, 0), tl=GY); p.body(p.P((23, 5), (26, 3), (29, 6), (26, 9)), GRA, .2, .7, tl=GY); p.body(p.E(3, 6, 28, 31), GRA, 0, .85, (1, 1), tl=GY, hi=WH); p.body(p.E(6, 9, 25, 28), PAP, 0, .3, tl=GRA[4], br=WH)
    for a in range(12): x, y = 15.5 + 8 * np.sin(a * np.pi / 6), 18.5 - 8 * np.cos(a * np.pi / 6); p.dot(BLU[4] if a % 3 else BK, (int(x + .5), int(y + .5)))
    q = p.E(8, 11, 23, 26); yy, xx = np.mgrid[0:32, 0:32]; p.face(q & (xx >= 16) & (yy - 18 <= (xx - 16) * .5), GRN, .1, .45, (1, 1)); p.ink(p.L((15, 18), (15, 11), w=2), BK); p.ink(p.L((15, 18), (22, 22)), REDS[2]); p.flat(REDS[3], 14, 17, 16, 19); return p
def news():
    p = Fine()          # a folded newspaper, turned
    p.body(p.P((4, 9), (24, 4), (30, 22), (30, 25), (10, 30), (9, 27)), PAP, .5, 1, (1, 1), tl=GY); p.body(p.P((2, 8), (22, 3), (29, 22), (9, 27)), PAP, 0, .3, (1, 1), tl=GY); p.ink(p.P((5, 9), (20, 5), (21, 8), (6, 12)), BLU[4]); p.face(p.P((7, 14), (14, 12), (16, 18), (9, 20)), GRN, .1, .7, (0, 1)); p.face(p.P((7, 14), (14, 12), (15, 15), (8, 17)), BLU, .4, .1, (0, 1))
    for k in range(4): p.ink(p.L((17 + k * .8, 12 + k * 2.2), (22 + k * .8, 10.7 + k * 2.2)), GRA[4])
    p.ink(p.L((10, 23), (24, 19)), GRA[4]); p.ink(p.L((11, 25), (22, 22)), GRA[4]); return p
def books():
    p = Fine()          # two books lying on each other, turned, one standing against them
    def lie(x, y, r, w=0): p.body(p.P((x, y), (x + 9, y - 5), (x + 26 + w, y - 1), (x + 17 + w, y + 5)), r, .1, .5, (1, 1), tl=r[-2], hi=r[0]); p.body(p.P((x, y), (x + 17 + w, y + 5), (x + 17 + w, y + 10), (x, y + 5)), PAP, .1, .6, (0, 1), tl=r[-2]); p.ink(p.L((x + 1, y + 3), (x + 16 + w, y + 7)), GRA[3]); p.ink(p.L((x, y + 5), (x + 17 + w, y + 10)), r[-2]); p.body(p.P((x + 17 + w, y + 5), (x + 26 + w, y - 1), (x + 26 + w, y + 4), (x + 17 + w, y + 10)), r, .6, .9, (1, 1), tl=None)
    lie(2, 20, BLU, 1); lie(4, 13, GRN); lie(1, 7, REDS); p.ink(p.P((9, 6), (13, 4), (19, 5), (15, 8)), YEL[1]); return p
def recorder():
    p = Fine()          # a tape machine from its corner, two reels on top
    p.body(p.P((1, 14), (12, 7), (31, 13), (20, 21)), GRA, .1, .5, (1, 1), tl=GY, hi=WH); p.body(p.P((1, 14), (20, 21), (20, 30), (1, 23)), GRA, .4, .7, tl=GY); p.body(p.P((20, 21), (31, 13), (31, 22), (20, 30)), GRA, .8, 1, (1, 1), tl=None)
    for x, y in ((4, 7), (15, 10)): p.body(p.E(x, y, x + 12, y + 7), BLU, .1, .6, (1, 1), tl=BLU[5]); p.body(p.E(x + 4, y + 2, x + 8, y + 5), PAP, 0, .5, tl=BLU[6], br=BLU[6])
    for k, r in enumerate((REDS, GRA, GRA, GRA)): x = 3 + k * 4; y = 17 + int(k * 1.5); p.body(p.P((x, y), (x + 3, y + 1), (x + 3, y + 5), (x, y + 4)), r, .1 if r is GRA else .35, .5, tl=r[-1])
    return p
def podcasts():
    p = Fine()          # a big microphone on a table stand
    p.body(p.E(5, 25, 26, 31), GRA, .3, .9, (0, 1), tl=GY); p.ink(p.R(14, 20, 17, 28), GRA[4]); p.flat(WH, 14, 21, 14, 26); p.flat(BK, 17, 20, 17, 27); p.body(p.E(7, 1, 24, 14) | p.R(7, 7, 24, 15) | p.P((7, 15), (24, 15), (20, 23), (11, 23)), BLU, .15, .85, (1, .4), tl=BLU[5]); q = p.E(8, 2, 23, 13) & p.R(0, 0, 31, 11)
    yy, xx = np.mgrid[0:32, 0:32]; p.face(q, GRA, 0, .8, (1, .4)); p.ink(q & ((xx + yy) % 3 == 0), GRA[4]); p.body(p.R(7, 12, 24, 15), YEL, .1, .7, (1, 0), tl=YEL[4]); p.flat(WH, 11, 17, 11, 20); p.body(p.R(16, 17, 18, 19), REDS, .3, .7, tl=REDS[4]); return p
def radio():
    p = Fine()          # a portable radio with a handle, turned
    p.ink(p.L((23, 9), (30, 1), w=2), GRA[5]); p.ink(p.L((5, 9), (5, 5), (20, 5), (20, 9), w=2), GRA[5]); p.body(p.P((25, 10), (31, 7), (31, 25), (25, 29)), REDS, .75, 1, (0, 1), tl=None); p.body(p.P((1, 10), (7, 7), (31, 7), (25, 10)), REDS, .1, .4, (1, 0), tl=BK, br=None); p.body(p.R(1, 10, 25, 28), REDS, .35, .75, (1, 1), tl="#400000", hi=REDS[1])
    p.body(p.E(3, 13, 14, 25), GRA, .6, 1, tl=BK, br=REDS[1]); yy, xx = np.mgrid[0:32, 0:32]; p.ink(p.E(4, 14, 13, 24) & (xx % 2 == 0) & (yy % 2 == 0), GRA[2]); p.body(p.R(16, 13, 23, 17), YEL, 0, .3, tl=BK, br=REDS[1]); p.ink(p.L((20, 14), (20, 16)), REDS[3])
    for x in (16, 20): p.body(p.E(x, 20, x + 3, 24), GRA, 0, .7, tl=GRA[4])
    return p
def tv():
    p = Fine()          # a set with a tube, turned, dark blue
    p.body(p.P((23, 5), (30, 9), (30, 22), (23, 27)), GRA, .75, 1, (0, 1), tl=None); p.body(p.P((2, 5), (8, 2), (26, 2), (23, 5)), GRA, .3, .6, tl=GY, br=None); p.ink(p.L((23, 5), (30, 9)), GRA[4]); p.body(p.R(2, 5, 24, 27), GRA, .35, .75, (1, 1), tl=GY, hi=GRA[1]); p.body(p.R(4, 7, 21, 21), BLU, .5, .1, (0, 1), tl=BK, br=GRA[1]); p.face(p.P((5, 20), (5, 17), (10, 14), (15, 17), (20, 15), (20, 20)), GRN, .2, .7, (0, 1)); p.body(p.E(14, 9, 18, 13), YEL, 0, .4, tl=None, br=None); p.ink(p.L((6, 12), (9, 9)), WH)
    for x in (5, 8, 11): p.flat(BK, x, 24, x + 1, 25)
    p.body(p.E(18, 23, 21, 26), GRN, .1, .5, tl=BK); p.body(p.P((6, 27), (22, 27), (24, 30), (4, 30)), GRA, .5, .9, tl=GY); return p
def translate():
    p = Fine()          # two dictionaries, one letter on each
    for x, y, r, g in ((12, 1, PUR, ("..##.", ".#..#", ".#..#", ".#.#.", ".#..#", ".#.##", ".#...")), (2, 10, BLU, (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"))):
        p.body(p.P((x + 14, y + 2), (x + 18, y), (x + 18, y + 18), (x + 14, y + 20)), PAP, .2, .8, (1, 0), tl=None); p.body(p.P((x, y + 2), (x + 4, y), (x + 18, y), (x + 14, y + 2)), PAP, 0, .4, tl=GY, br=None); p.body(p.R(x, y + 2, x + 14, y + 20), r, .35, .75, (1, 1), tl=r[-1], hi=r[1]); p.flat(r[-1], x + 2, y + 3, x + 2, y + 19); p.rows(x + 6, y + (7 if x == 2 else 3), g, {"#": WH})
    return p
def school():
    p = Fine()          # a ruler and a pencil crossed before an exercise book
    p.body(p.P((4, 3), (24, 1), (27, 26), (7, 29)), GRN, .15, .7, (1, 1), tl=GRN[5], hi=GRN[0]); p.body(p.P((10, 6), (20, 5), (21, 11), (11, 12)), PAP, 0, .3, tl=GRN[5]); p.ink(p.L((12, 9), (18, 8)), BLU[4])
    p.body(p.P((1, 25), (5, 21), (31, 25), (28, 30)), YEL, .1, .6, (1, 1), tl=YEL[4]); [p.dot(YEL[5], (x, 22 + (x - 5) // 7), (x, 23 + (x - 5) // 7)) for x in range(7, 30, 3)]
    p.body(p.P((27, 5), (31, 9), (17, 24), (12, 25), (13, 20)), REDS, .2, .85, (1, 1), tl=REDS[4]); p.ink(p.P((13, 21), (16, 24), (12, 25)), YEL[0]); p.dot(BK, (12, 25), (13, 25), (12, 24)); p.body(p.P((25, 7), (27, 5), (31, 9), (29, 11)), GRA, .1, .6, tl=GRA[4]); return p
def drawing():
    p = Fine()          # a tin of paints, a brush in front
    p.body(p.P((1, 12), (12, 5), (31, 11), (20, 19)), GRA, 0, .3, tl=GY, hi=WH); p.body(p.P((1, 12), (20, 19), (20, 25), (1, 18)), GRA, .3, .6, tl=GY); p.body(p.P((20, 19), (31, 11), (31, 17), (20, 25)), GRA, .7, 1, tl=None)
    for i, r in enumerate((REDS, YEL, GRN, BLU, PUR, REDS, BLU, GRN)): x = 5 + i % 4 * 4 + i // 4 * 5; y = 10 + i % 4 * 1.3 - i // 4 * 3; p.body(p.E(x, y, x + 4, y + 3), r, .35, .6, tl=r[-1], br=r[-1])
    p.body(p.P((6, 25), (28, 26), (31, 28), (28, 29), (6, 28)), REDS, .4, .8, (0, 1), tl=REDS[4]); p.body(p.R(5, 24, 9, 29), YEL, .1, .7, (0, 1), tl=YEL[4]); p.body(p.P((0, 27), (5, 24), (5, 29)), BLU, .4, .8, (0, 1), tl=BLU[5]); return p
def recipes():
    p = Fine()          # a mixing bowl with a whisk
    p.body(p.P((17, 14), (27, 1), (30, 3), (21, 16)), WOOD, .3, .9, (1, 1), tl=YEL[5]); p.body(p.E(9, 5, 20, 18), GRA, .1, .3, tl=GY); p.c[p.E(11, 7, 13, 16) | p.E(15, 7, 18, 16)] = 0; p.body(p.E(2, 11, 29, 19), PAP, 0, .4, tl=BLU[5]); p.body(p.E(5, 13, 26, 18), YEL, .05, .4, tl=GRA[3], br=WH); p.ink(p.L((11, 14), (12, 9)), GRA[4]); p.ink(p.L((14, 15), (14, 8)), GRA[4]); p.ink(p.L((17, 15), (17, 9)), GRA[4])
    m = p.P((2, 16), (6, 18), (15, 20), (25, 18), (29, 16), (27, 24), (21, 30), (10, 30), (4, 24)); p.body(m, BLU, .1, .8, (1, .5), tl=BLU[5]); p.ink(m & p.P((3, 20), (15, 24), (28, 20), (28, 22), (15, 26), (3, 22)), WH); return p
def coffee():
    p = Fine()          # a steaming mug, green
    for x in (8, 14, 20): p.ink(p.L((x, 9), (x + 2, 6), (x, 4), (x + 2, 1), w=2), GRA[2])
    h = p.E(19, 13, 30, 26) & ~p.E(22, 16, 27, 23); p.body(h, GRN, .4, .8, tl=GRN[5]); p.body(p.R(3, 13, 23, 27) | p.E(3, 23, 23, 31), GRN, .1, .8, (1, .2), tl=GRN[5]); p.body(p.E(3, 9, 23, 16), PAP, 0, .4, tl=GRN[5]); p.body(p.E(5, 10, 21, 15), "#CC9966 #996633 #663300 #331A00".split(), .3, .9, (1, 1), tl=YEL[5], br=GRA[2]); p.body(p.P((9, 20), (12, 18), (15, 20), (15, 25), (9, 25)), YEL, .05, .4, tl=GRN[5], br=GRN[5]); return p
def tickets():
    p = Fine()          # two tickets, one over the other
    for q, r in ((((6, 6), (28, 2), (31, 13), (9, 18)), BLU), (((1, 14), (27, 14), (27, 28), (1, 28)), YEL)): p.body(p.P(*q), r, .1, .45, (1, 1), tl=r[-2], hi=r[0])
    p.c[p.E(0, 19, 2, 23) | p.E(26, 19, 28, 23)] = 0; p.face(p.R(5, 17, 17, 19), REDS, .5, .75); p.flat(YEL[5], 5, 22, 16, 22); p.flat(YEL[5], 5, 24, 12, 24)
    for y in range(16, 28, 2): p.dot(YEL[4], (20, y))
    p.flat(BK, 23, 17, 24, 25); return p
def flashlight():
    p = Fine()          # a flashlight lying slanting, lit
    p.face(p.P((19, 3), (31, 0), (31, 20), (25, 15)), YEL, 0, .15, (1, 1)); p.body(p.P((1, 24), (14, 13), (19, 18), (8, 30), (4, 30), (1, 27)), BLU, .1, .85, (.7, 1), tl=BLU[5], hi=BLU[1]); p.body(p.P((13, 13), (15, 6), (19, 3), (27, 13), (25, 17), (18, 19)), GRA, 0, .8, (1, 1), tl=GY); p.body(p.P((18, 3), (20, 3), (27, 12), (27, 15), (25, 15)), YEL, 0, .3, tl=YEL[4], br=YEL[4]); p.body(p.P((9, 20), (12, 18), (13, 20), (10, 22)), REDS, .35, .7, tl=REDS[4]); return p
def compass():
    p = Fine()          # a flat compass on a cord, green dial
    p.ink(p.E(20, 0, 31, 11) & ~p.E(22, 2, 29, 9), REDS[3]); p.body(p.E(1, 5, 27, 31), YEL, .15, .8, (1, 1), tl=YEL[4], hi=YEL[0]); p.body(p.E(5, 9, 23, 27), PAP, 0, .3, tl=YEL[5], br=YEL[1])
    for x, y in ((14, 10), (14, 26), (6, 18), (22, 18)): p.dot(BK, (x, y), (x, y - 1 if y == 26 else y + 1) if x == 14 else (x + (1 if x == 6 else -1), y))
    p.body(p.P((19, 11), (16, 20), (12, 16)), REDS, .3, .8, tl=REDS[4]); p.body(p.P((9, 25), (12, 16), (16, 20)), BLU, .3, .8, tl=BLU[5]); p.body(p.R(13, 17, 15, 19), YEL, 0, .5, tl=YEL[5]); return p
def scanner():
    p = Fine()          # a flat scanner, its lid lifted, a sheet under it
    p.body(p.P((4, 14), (10, 1), (30, 5), (27, 17)), GRA, .2, .55, (0, 1), tl=GY, hi=WH); p.body(p.P((1, 17), (9, 12), (30, 17), (21, 23)), GRA, .1, .3, tl=GY); p.body(p.P((5, 17), (11, 14), (26, 17), (20, 21)), BLU, .7, .1, (1, 0), tl=BK, br=WH); p.ink(p.L((12, 19), (17, 15), w=2), GRN[1]); p.body(p.P((1, 17), (21, 23), (21, 30), (1, 24)), GRA, .25, .6, tl=GY); p.body(p.P((21, 23), (30, 17), (30, 24), (21, 30)), GRA, .75, 1, tl=None); p.body(p.P((4, 20), (7, 21), (7, 24), (4, 23)), GRN, .1, .5, tl=GRN[5]); p.ink(p.L((10, 23), (17, 25)), GRA[4]); return p
def passwords():
    p = Fine()          # two keys on a ring, gold and steel
    r = p.E(10, 0, 22, 12) & ~p.E(13, 3, 19, 9); p.body(r, GRA, 0, .8, tl=GY)
    a = p.E(1, 8, 13, 20) | p.R(5, 18, 8, 31) | p.R(8, 23, 12, 25) | p.R(8, 28, 13, 30); p.body(a, YEL, .15, .75, (1, 1), tl=YEL[4], hi=YEL[0]); p.c[p.E(5, 10, 8, 13)] = 0; b = p.E(18, 8, 30, 20) | p.R(23, 18, 26, 31) | p.R(18, 23, 23, 25) | p.R(20, 28, 23, 30); p.body(b, GRA, .1, .75, (1, 1), tl=GY, hi=WH); p.c[p.E(23, 10, 26, 13)] = 0; return p
def security():
    p = Fine()          # a padlock before a shield
    m = p.P((2, 4), (12, 1), (22, 4), (22, 14), (19, 22), (12, 27), (5, 22), (2, 14)); p.body(m, BLU, .15, .8, (1, 1), tl=BLU[5], hi=BLU[0]); i = p.P((5, 6), (12, 4), (19, 6), (19, 14), (17, 20), (12, 24), (7, 20), (5, 14)); p.body(i, BLU, .5, .05, (1, 1), tl=BLU[5], br=BLU[0]); h = p.E(15, 9, 28, 24) & ~p.E(18, 12, 25, 24) & p.R(0, 0, 31, 18); p.body(h, GRA, .0, .8, (1, 0), tl=GY); p.body(p.R(13, 17, 30, 30), YEL, .15, .65, (1, 1), tl=YEL[4], hi=YEL[0]); p.body(p.E(19, 20, 23, 24), GRA, 1, 1, tl=BK); p.flat(BK, 21, 23, 22, 27); return p
def assistant():
    p = Fine()          # a desk lamp bent over an open book
    p.body(p.P((1, 25), (8, 23), (15, 26), (23, 23), (30, 25), (30, 29), (23, 28), (15, 31), (8, 28), (1, 29)), PAP, 0, .4, (0, 1), tl=GY); p.ink(p.L((15, 26), (15, 30)), GRA[4]); p.ink(p.L((4, 26), (12, 27)), BLU[2]); p.ink(p.L((18, 27), (26, 26)), BLU[2]); p.face(p.P((4, 12), (17, 14), (18, 25), (2, 24)), YEL, 0, .12, (0, 1)); p.ink(p.L((26, 24), (28, 11), (19, 3), w=3), BLU[4]); p.ink(p.L((25, 24), (27, 11), (18, 3)), BLU[1]); p.body(p.P((14, 1), (19, 4), (19, 13), (17, 15), (2, 12), (4, 8)), GRN, .15, .8, (1, 1), tl=GRN[5], hi=GRN[0]); p.body(p.P((21, 22), (31, 22), (31, 25), (21, 25)), BLU, .4, .8, (1, 0), tl=BLU[5]); p.body(p.E(26, 8, 30, 12), GRA, .1, .7, tl=GY); return p
def search():
    p = Fine()          # a large lens over a sheet with lines
    p.body(p.P((2, 1), (18, 1), (23, 6), (23, 27), (2, 27)), PAP, 0, .3, (1, 1), tl=GY); [p.flat(BLU[2], 5, y, x, y) for y, x in ((5, 14), (8, 11), (11, 9), (17, 9), (20, 11), (23, 16))]; p.ink(p.L((23, 23), (29, 29), w=5), BK); p.ink(p.L((22, 22), (28, 28), w=3), YEL[3]); p.ink(p.L((22, 21), (28, 27)), YEL[1]); p.body(p.E(10, 8, 26, 24), GRA, 0, .8, tl=GY); p.body(p.E(12, 10, 24, 22), BLU, .0, .3, (1, 1), tl=GRA[4], br=WH); p.flat(BLU[4], 15, 14, 21, 15); p.flat(BLU[4], 15, 18, 20, 19); p.ink(p.L((14, 14), (16, 12)), WH); return p
def downloads():
    p = Fine()          # a green arrow going down into a paper tray
    p.body(p.P((1, 20), (9, 15), (30, 17), (22, 23)), GRA, .8, 1, tl=GY); p.body(p.P((6, 20), (11, 17), (25, 18), (20, 22)), PAP, 0, .4, tl=GRA[4]); p.body(p.P((11, 1), (19, 1), (19, 10), (24, 10), (15, 20), (6, 10), (11, 10)), GRN, .1, .7, (1, 1), tl=GRN[5], hi=GRN[0]); p.body(p.P((1, 20), (22, 23), (22, 31), (1, 28)), BLU, .15, .7, (1, 1), tl=BLU[5], hi=BLU[0]); p.body(p.P((22, 23), (30, 17), (30, 25), (22, 31)), BLU, .72, 1, tl=None); p.body(p.P((8, 23), (15, 24), (15, 27), (8, 26)), PAP, 0, .4, tl=BLU[6]); return p
def cloud():
    p = Fine()          # a dish on a roof edge, turned to the sky
    p.body(p.P((4, 26), (16, 22), (28, 26), (16, 31)), BLU, .3, .7, tl=BLU[5]); p.body(p.P((13, 16), (18, 18), (19, 27), (13, 27)), GRA, .3, .9, (1, 0), tl=GY); y, x = np.mgrid[0:32, 0:32]; u, v = (x - 13) * .77 + (y - 12) * .64, -(x - 13) * .64 + (y - 12) * .77; e = (u / 13.5) ** 2 + (v / 7.5) ** 2 < 1; p.body(np.roll(e, (2, -1), (0, 1)) | e, GRA, .5, .9, (1, 1), tl=GY); p.body(e, GRA, .5, 0, (1, 1), tl=GY, br=GRA[4]); p.ink(p.L((7, 13), (24, 5), w=2), GRA[4]); p.ink(p.L((18, 19), (24, 5), w=2), GRA[4]); p.body(p.E(22, 2, 27, 7), REDS, .2, .8, tl=REDS[4]); return p
def home():
    p = Fine()          # a small house from its corner
    p.body(p.R(20, 3, 23, 10), REDS, .5, .8, (1, 0), tl=REDS[4]); p.body(p.P((15, 15), (28, 13), (28, 25), (15, 30)), YEL, .15, .4, (0, 1), tl=YEL[4]); p.body(p.P((3, 16), (9, 9), (15, 16), (15, 30), (3, 27)), YEL, 0, .15, (0, 1), tl=YEL[4]); p.body(p.P((9, 6), (24, 4), (31, 13), (16, 16)), BLU, .3, .75, (1, 1), tl=BLU[5], hi=BLU[1]); p.ink(p.L((9, 6), (1, 16), w=3), BLU[5]); p.ink(p.L((9, 6), (16, 16), w=2), BK); p.ink(p.L((8, 6), (1, 15)), BLU[2]); p.body(p.P((7, 19), (11, 20), (11, 29), (7, 28)), REDS, .45, .8, tl=REDS[4]); p.body(p.P((18, 19), (24, 17), (24, 22), (18, 24)), BLU, .0, .3, tl=BK, br=WH); p.ink(p.L((21, 18), (21, 23)), BK); p.body(p.E(25, 20, 31, 27), GRN, .2, .8, tl=GRN[5]); p.body(p.E(0, 23, 6, 29), GRN, .2, .8, tl=GRN[5]); return p
def people():
    p = Fine()          # two heads and shoulders, one behind the other
    bust(p, 22, 3, HY, GRN, None, 1); bust(p, 10, 9, HR, BLU, REDS[3]); return p
def pets():
    p = Fine()          # a paw's friends: a ball, a bone, a bowl
    p.body(p.E(17, 2, 30, 15), REDS, .15, .85, (1, 1), tl=REDS[4]); p.ink(p.L((18, 6), (24, 9), (29, 12)) & p.E(18, 3, 29, 14), WH); b = p.L((5, 7), (15, 13), w=4) | p.E(1, 5, 6, 10) | p.E(3, 1, 8, 6) | p.E(12, 13, 17, 18) | p.E(14, 9, 19, 14); p.body(b, PAP, 0, .6, tl=GY); p.body(p.E(3, 14, 28, 22), GRA, .1, .4, tl=BLU[5]); p.body(p.E(5, 15, 26, 21), "#CC9966 #996633 #663300".split(), .1, .8, tl=BLU[6], br=WH); p.body(p.P((3, 18), (9, 21), (22, 21), (28, 18), (31, 28), (27, 31), (4, 31), (0, 28)), BLU, .15, .75, (1, 1), tl=BLU[5], hi=BLU[0]); p.ink(p.R(12, 25, 19, 26) | p.R(11, 24, 12, 27) | p.R(19, 24, 20, 27), WH); return p
def plants():
    p = Fine()          # a watering can and a sprout
    p.ink(p.L((17, 15), (17, 11), (20, 8), (26, 8), (28, 11), (28, 22), w=2), BLU[6]); p.body(p.P((12, 14), (3, 6), (1, 8), (11, 24)), BLU, .1, .6, tl=BLU[6]); p.body(p.P((0, 4), (6, 3), (5, 6), (1, 10)), YEL, .1, .7, tl=YEL[5]); p.body(p.R(11, 14, 26, 29) | p.E(11, 25, 26, 31), BLU, .1, .85, (1, .2), tl=BLU[6], hi=BLU[0]); p.body(p.E(11, 11, 26, 17), BLU, .9, .5, tl=BLU[6], br=BLU[1])
    p.body(p.E(-2, 27, 11, 34), WOOD, .5, .9, tl=YEL[5]); p.ink(p.L((4, 28), (4, 20), w=2), GRN[3]); p.body(p.P((4, 22), (0, 16), (0, 20), (3, 24)), GRN, .1, .7, tl=GRN[5]); p.body(p.P((5, 22), (10, 18), (9, 22), (5, 25)), GRN, .1, .7, tl=GRN[5]); p.body(p.P((15, 20), (18, 17), (22, 20), (18, 25)), YEL, .1, .5, tl=BLU[6], br=BLU[6]); return p
def sleep():
    p = Fine()          # a moon and three stars over a night cap of blue
    m = p.E(2, 2, 28, 28) & ~p.E(11, -2, 33, 20); p.body(m, YEL, .05, .6, (.4, 1), tl=YEL[4], hi=WH)
    for x, y, r in ((21, 8, 5), (27, 17, 3), (14, 12, 2)): s = p.P((x, y - r), (x + r / 3, y - r / 3), (x + r, y), (x + r / 3, y + r / 3), (x, y + r), (x - r / 3, y + r / 3), (x - r, y), (x - r / 3, y - r / 3)); p.body(s, BLU, .1, .6, tl=BLU[5], br=BLU[6] if r > 2 else BLU[4])
    return p
def calm():
    p = Fine()          # a water lily on its leaf
    p.body(p.E(0, 17, 31, 31), GRN, .15, .75, (1, 1), tl="#001A00"); PK = "#FFFFFF #FFE0F0 #FFB3D9 #FF66B2 #4D0A2E".split()
    for a, b in (((1, 13), (10, 25)), ((30, 13), (21, 25)), ((6, 6), (12, 25)), ((25, 6), (19, 25)), ((15, 2), (15, 26))):
        dx, dy = b[0] - a[0], b[1] - a[1]; l = np.hypot(dx, dy); nx, ny = -dy / l * 4.2, dx / l * 4.2; cx, cy = a[0] + dx * .5, a[1] + dy * .5; p.body(p.P(a, (cx + nx, cy + ny), b, (cx - nx, cy - ny)), PK, .55, .05, (0, 1), tl=PK[4], br=PK[4])
    p.body(p.E(11, 19, 20, 27), YEL, .1, .6, tl=YEL[4], br=YEL[4]); return p
def sports():
    p = Fine()          # a basketball and a whistle
    p.body(p.E(1, 1, 25, 25), "#FFCC99 #FF9933 #FF6600 #CC4400 #802B00".split(), .1, .85, (1, 1), tl="#802B00"); m = p.E(2, 2, 24, 24); p.ink(m & p.L((1, 13), (25, 13)), BK); p.ink(m & p.L((13, 1), (13, 25)), BK); y, x = np.mgrid[0:32, 0:32]
    for c in (-3, 29): r = np.hypot(x - c, y - 13); p.ink(m & (np.abs(r - 11) < .6), BK)
    p.body(p.E(17, 17, 29, 30) | p.P((12, 18), (24, 17), (24, 22), (12, 23)), BLU, .1, .8, (1, 1), tl=BLU[5], hi=BLU[0]); p.body(p.E(21, 21, 25, 26), BLU, 1, .7, tl=BK, br=BLU[1]); p.flat(BK, 18, 18, 20, 19); p.ink(p.L((28, 19), (31, 15), w=2), GRA[4]); return p
def work():
    p = Fine()          # a briefcase on its corner, black with steel corners
    p.ink(p.L((9, 9), (9, 4), (18, 4), (18, 9), w=2), BK); p.ink(p.L((9, 8), (9, 4), (17, 4)), GRA[3]); p.body(p.P((25, 10), (31, 7), (31, 23), (25, 28)), WOOD, .8, 1, (0, 1), tl=None); p.body(p.P((1, 10), (7, 7), (31, 7), (25, 10)), WOOD, .2, .5, tl=YEL[5], br=None); p.body(p.R(1, 10, 25, 28), WOOD, .45, .85, (1, 1), tl=YEL[5], hi=YEL[2]); p.flat(YEL[5], 2, 16, 24, 16); p.flat(YEL[2], 2, 17, 24, 17); p.body(p.R(11, 14, 15, 19), GRA, 0, .6, tl=GRA[4]); p.flat(BK, 13, 16, 13, 17)
    for x, y in ((1, 25), (22, 25), (1, 10), (22, 10)): p.body(p.R(x, y, x + 3, y + 3), YEL, .05, .5, tl=YEL[4])
    return p
def gifts():
    p = Fine()          # a parcel on its corner with a red bow
    p.body(p.P((1, 13), (12, 8), (30, 11), (20, 17)), PUR, .1, .35, tl=PUR[4]); p.body(p.P((1, 13), (20, 17), (20, 31), (1, 27)), PUR, .25, .7, (1, 1), tl=PUR[4], hi=PUR[0]); p.body(p.P((20, 17), (30, 11), (30, 25), (20, 31)), PUR, .75, 1, tl=None); p.ink(p.P((8, 14), (11, 15), (11, 29), (8, 28)), YEL[2]); p.ink(p.L((8, 15), (8, 28)), YEL[1]); p.ink(p.P((24, 15), (26, 13), (26, 27), (24, 28)), YEL[4]); p.ink(p.P((8, 14), (18, 9), (21, 10), (11, 15)), YEL[1]); p.ink(p.P((6, 11), (9, 9), (27, 13), (24, 15)), YEL[2])
    for q in (((15, 11), (6, 1), (4, 6), (7, 10)), ((16, 11), (26, 2), (28, 7), (24, 11))): p.body(p.P(*q), REDS, .2, .8, tl=REDS[4])
    p.body(p.E(12, 7, 19, 13), REDS, .3, .7, tl=REDS[4]); return p
def tasks():
    p = Fine()          # a check list on a board, a green tick
    p.body(p.R(2, 3, 25, 30), WOOD, .4, .8, (1, 1), tl=YEL[5]); p.body(p.R(5, 6, 22, 27), PAP, 0, .25, tl=YEL[5], br=GRA[3]); p.body(p.P((8, 6), (9, 3), (11, 3), (12, 1), (15, 1), (16, 3), (18, 3), (19, 6)), GRA, .1, .7, (1, 0), tl=GY)
    for y in (10, 15, 20): p.body(p.R(7, y, 10, y + 3), PAP, 0, .1, tl=BLU[5], br=BLU[5]); p.flat(BLU[2], 13, y + 1, 20, y + 1)
    p.body(p.P((14, 21), (17, 19), (20, 23), (28, 10), (31, 12), (21, 29), (19, 29)), GRN, .1, .7, (1, 1), tl=GRN[5]); return p
def meetings():
    p = Fine()          # a flip chart with a curve, two people before it
    p.ink(p.L((8, 20), (5, 30), w=2), GRA[4]); p.ink(p.L((23, 20), (26, 30), w=2), GRA[4]); p.body(p.R(4, 1, 27, 20), PAP, 0, .3, (1, 1), tl=GY); p.body(p.R(3, 0, 28, 3), BLU, .3, .7, (0, 1), tl=BLU[5]); p.ink(p.L((8, 13), (12, 10), (16, 11), (24, 5), w=2), REDS[2]); 
    for x, h, c in ((7, HY, GRN), (23, HR, BLU)): p.body(p.E(x - 7, 23, x + 7, 40), c, .2, .7, (1, 1), tl=c[-2]); p.body(p.E(x - 4, 13, x + 4, 23), h, .2, .9, (1, 1), tl=h[-1]); p.ink(p.R(x - 1, 22, x + 1, 23), SKIN[2])
    return p


if __name__ == "__main__":
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1])); from icons import JOBS
    out = pathlib.Path(__file__).resolve().parents[2] / "icons/office-blue"; out.mkdir(exist_ok=True)
    for name in JOBS:
        p = globals()[name]().tips(); a = Image.new("RGBA", (36, 36)); a.paste(Image.fromarray(p.c), (2, 2)); a.resize((432, 432), 0).save(out / f"{name}.webp", lossless=True, exact=False, method=6)
