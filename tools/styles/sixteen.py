"""Sixteen Colors: 32 by 32 dots in a grid of 36, only sixteen plain colors, a second shade only as a checkerboard of two. White at the left and top of every part, black at the right and foot.

  python3 tools/styles/sixteen.py        writes icons/sixteen-colors/
"""
import pathlib, numpy as np
from beige import Pic as Base
BK, MA, GN, OL, NA, PU, TE, SI, GY, RE, LI, YE, BL, FU, AQ, WH = "#000000 #800000 #008000 #808000 #000080 #800080 #008080 #C0C0C0 #808080 #FF0000 #00FF00 #FFFF00 #0000FF #FF00FF #00FFFF #FFFFFF".split()
class Pic(Base):
    def part(s, m, c, c2=None, hi=WH, lo=BK):
        """c, or c and c2 as a checkerboard; hi at the left and top, lo at the right and foot."""
        q = np.pad(m, 1); up = m & ~(q[:-2, 1:-1] & q[1:-1, :-2]); dn = m & ~(q[2:, 1:-1] & q[1:-1, 2:]); yy, xx = np.mgrid[:36, :36]
        s.put(m, c)
        if c2: s.put(m & ((yy + xx) % 2 == 1), c2)
        if hi: s.put(up, hi)
        if lo: s.put(dn, lo)
        return m
    def slab(s, x, y, w, h, d, c, c2=None, top=None, side=None):
        """A box of molded plastic, seen a little from the right and from above."""
        s.part(s.mask("p", [(x + 1, y - 1), (x + d, y - d), (x + w + d, y - d), (x + w, y - 1)]), top or WH, None if top else SI, lo=None); s.part(s.mask("p", [(x + w + 1, y), (x + w + d, y - d), (x + w + d, y + h - d), (x + w + 1, y + h)]), side or GY, hi=None)
        s.part(s.mask("r", (x, y, x + w, y + h)), c, c2)
    def rim(s):
        """What stands at the edge is white at the left and top and black at the right and foot, if it is not bright by itself; then one gray dot all round."""
        a = s.c[..., 3] > 0; q = np.pad(a, 1); up = a & ~(q[:-2, 1:-1] & q[1:-1, :-2]); dn = a & ~(q[2:, 1:-1] & q[1:-1, 2:]); plain = ~np.isin(s.c[..., 1], (255,)) & s.c[..., :3].any(-1)
        s.put(up & plain & ~dn, WH); s.put(dn & plain, BK); super().rim(GY)
D = {}
def job(f): D[f.__name__] = f; return f
R_ = lambda p, a, c, c2=None, **k: p.part(p.mask("r", a), c, c2, **k)
E_ = lambda p, a, c, c2=None, **k: p.part(p.mask("e", a), c, c2, **k)
P_ = lambda p, *a, **k: p.part(p.mask("p", list(a)), k.pop("c"), k.pop("c2", None), **k)
def globe(p, x, y, r=9):
    E_(p, (x, y, x + r, y + r), BL, hi=AQ); p.flat(x + 2, y + 2, x + 4, y + 4, LI); p.flat(x + 3, y + 4, x + 5, y + 6, GN); p.flat(x + 6, y + 5, x + 7, y + 7, LI)
@job
def phone(p):
    p.part(p.mask("r", (22, 2, 24, 12)), BK, hi=GY); p.slab(8, 12, 15, 21, 4, SI, side=GY); p.part(p.mask("r", (11, 14, 20, 18)), GN, LI, hi=BK, lo=WH)
    for j in range(4):
        for i in range(3): p.flat(11 + i * 4, 21 + j * 3, 12 + i * 4, 22 + j * 3, BK if (i, j) not in ((0, 0), (2, 0)) else (GN if i == 0 else RE))
@job
def mail(p):
    p.part(p.mask("r", (14, 23, 18, 34)), OL, hi=YE); m = p.mask("e", (3, 5, 17, 19)) | p.mask("r", (3, 12, 17, 24)); t = p.mask("p", [(10, 5), (24, 3), (30, 6), (32, 11), (32, 22), (17, 24), (17, 12), (15, 7)]); p.part(t, SI, WH); p.part(m, GY); p.part(p.mask("r", (5, 13, 15, 22)), WH, hi=GY); p.line((5, 13), (10, 18), (15, 13), c=BK)
    p.flat(26, 4, 26, 14, BK); p.part(p.mask("r", (25, 2, 32, 6)), RE, lo=MA, hi=None)
@job
def camera(p):
    p.part(p.mask("p", [(7, 25), (26, 25), (28, 34), (5, 34)]), WH, hi=SI); p.flat(9, 27, 24, 31, NA); p.fpoly((9, 31), (14, 28), (18, 31), c=GN); p.slab(3, 9, 25, 17, 5, SI); p.flat(4, 21, 27, 24, GY); p.part(p.mask("e", (9, 11, 20, 22)), BK, hi=GY); p.part(p.mask("e", (12, 14, 17, 19)), NA, BL, hi=AQ); p.part(p.mask("r", (22, 11, 26, 15)), YE, WH, hi=GY); p.flat(5, 11, 7, 13, RE)
@job
def photos(p):
    p.part(p.mask("p", [(22, 30), (32, 33), (32, 34), (18, 34)]), GY, hi=None); p.part(p.mask("r", (3, 3, 30, 31)), MA, OL, hi=YE); p.part(p.mask("r", (7, 7, 26, 27)), AQ, WH, hi=BK, lo=YE); p.flat(8, 21, 25, 26, GN); p.fpoly((8, 21), (13, 13), (18, 21), c=GY); p.fpoly((13, 13), (15, 17), (11, 17), c=WH); p.flat(20, 10, 23, 13, YE)
@job
def maps(p):
    p.part(p.mask("r", (15, 3, 19, 34)), GY); p.part(p.mask("p", [(6, 5), (26, 5), (32, 9), (26, 14), (6, 14)]), GN, hi=LI); p.part(p.mask("p", [(29, 16), (9, 16), (2, 20), (9, 25), (29, 25)]), NA, hi=BL); p.flat(9, 9, 22, 10, WH); p.flat(12, 20, 25, 21, WH)
@job
def calendar(p):
    p.slab(3, 9, 25, 24, 4, WH, side=SI); p.part(p.mask("r", (3, 7, 28, 14)), TE, hi=AQ)
    for x in (9, 20): p.flat(x, 4, x + 1, 10, BK); p.flat(x, 4, x, 9, WH)
    p.flat(9, 18, 10, 30, BK); p.flat(7, 19, 8, 20, BK)
    p.flat(15, 18, 23, 19, BK); p.flat(22, 18, 23, 23, BK); p.flat(20, 23, 22, 25, BK); p.flat(18, 25, 20, 30, BK)
@job
def clock(p):
    p.slab(2, 13, 27, 15, 5, GY, side=BK, top=SI); p.part(p.mask("r", (4, 15, 27, 24)), BK, hi=BK, lo=SI)
    seg = {"1": "..#/..#/..#/..#/..#/..#/..#", "0": "###/#.#/#.#/#.#/#.#/#.#/###", "4": "#.#/#.#/#.#/###/..#/..#/..#", "2": "###/..#/..#/###/#../#../###"}
    for x, ch in ((6, "1"), (11, "0"), (18, "4"), (23, "2")): p.text(x, 16, seg[ch].split("/"), RE)
    p.flat(16, 18, 16, 18, RE); p.flat(16, 21, 16, 21, RE); p.flat(5, 26, 9, 26, WH); p.flat(5, 29, 8, 30, BK); p.flat(23, 29, 26, 30, BK)
@job
def music(p):
    p.part(p.mask("r", (7, 5, 28, 7)), GY); p.flat(7, 7, 8, 12, BK); p.flat(27, 7, 28, 12, BK); p.slab(2, 14, 27, 17, 4, SI, side=GY)
    for x in (4, 19): p.part(p.mask("e", (x, 18, x + 9, 27)), BK, hi=GY); p.part(p.mask("e", (x + 3, 21, x + 6, 24)), GY, hi=WH)
    p.part(p.mask("r", (14, 19, 18, 23)), NA, hi=BK, lo=WH)
    for i, c in enumerate((RE, YE, LI)): p.flat(12 + i * 3, 16, 13 + i * 3, 16, c)
    p.flat(4, 16, 9, 16, BK); p.flat(14, 26, 18, 28, GY)
@job
def video(p):
    p.slab(2, 11, 27, 18, 4, BK, side=GY, top=GY); p.part(p.mask("r", (5, 13, 26, 21)), WH, hi=SI); p.flat(6, 14, 25, 15, FU); p.flat(6, 16, 25, 16, BL)
    for x in (8, 18): p.part(p.mask("r", (x, 18, x + 5, 25)), GY, hi=WH); p.flat(x + 2, 20, x + 3, 23, BK)
    p.flat(4, 27, 27, 27, GY)
@job
def files(p):
    p.slab(5, 8, 20, 25, 6, SI, side=GY)
    for y in (10, 18, 26): p.part(p.mask("r", (7, y, 23, y + 6)), SI, hi=WH, lo=GY); p.flat(12, y + 3, 18, y + 4, BK); p.flat(12, y + 1, 18, y + 1, YE)
@job
def messages(p):
    p.slab(2, 20, 24, 13, 4, GY, side=BK, top=SI); R_(p, (4, 22, 24, 27), TE, hi=BK, lo=WH); p.flat(6, 24, 13, 24, AQ); p.flat(15, 24, 21, 24, AQ)
    for x, c in ((5, RE), (12, SI), (18, SI)): p.flat(x, 29, x + 4, 31, c); p.flat(x, 31, x + 4, 31, BK)
    P_(p, (15, 14), (21, 14), (14, 24), c=WH, hi=BK); R_(p, (10, 2, 33, 15), WH, hi=BK); p.flat(16, 13, 19, 15, WH)
    for x in (15, 21, 27): p.flat(x, 8, x + 1, 9, NA)
@job
def browser(p):
    globe(p, 9, 2, 12); p.flat(11, 5, 14, 7, LI); p.flat(12, 8, 13, 11, GN); p.flat(17, 7, 19, 11, LI); p.line((27, 19), (33, 19), (33, 32), (23, 32), c=BK, w=2); p.slab(2, 17, 24, 9, 5, SI, side=GY)
    for i, c in enumerate((RE, RE, LI, RE, YE)): p.flat(5 + i * 4, 20, 6 + i * 4, 21, c); p.flat(5 + i * 4, 22, 6 + i * 4, 22, BK)
    R_(p, (15, 29, 23, 34), WH, SI); p.flat(12, 30, 14, 31, YE); p.flat(12, 33, 14, 33, YE)
@job
def weather(p):
    R_(p, (15, 13, 17, 34), GY); E_(p, (2, 1, 16, 15), YE, hi=WH, lo=OL); p.part(p.mask("e", (8, 9, 20, 20)) | p.mask("e", (16, 6, 28, 19)) | p.mask("e", (22, 10, 33, 20)) | p.mask("r", (13, 12, 28, 20)), WH, hi=SI, lo=GY)
    p.c[21:, 14:19] = 0
    for x, y in ((11, 23), (18, 23), (25, 23), (14, 28), (21, 28), (28, 28)): p.line((x, y), (x - 1, y + 3), c=AQ, w=3)
@job
def store(p):
    p.slab(4, 13, 22, 20, 5, SI, WH, side=GY); 
    for i in range(5): p.fpoly((2 + i * 5, 14), (6 + i * 5, 14), (9 + i * 4, 6), (6 + i * 4, 6), c=RE if i % 2 == 0 else WH)
    p.line((1, 15), (27, 15), c=BK); R_(p, (6, 19, 15, 26), AQ, WH, hi=BK, lo=BK); R_(p, (18, 19, 24, 33), MA, hi=RE); p.flat(22, 26, 23, 27, YE); R_(p, (7, 1, 23, 7), NA, hi=BL); p.flat(10, 4, 20, 4, YE)
@job
def notes(p):
    p.slab(3, 8, 22, 24, 4, WH, side=SI, top=SI); 
    for x in range(5, 25, 4): p.flat(x, 5, x + 1, 9, BK); p.flat(x, 5, x, 8, WH)
    for y in (13, 17, 21, 25, 29): p.flat(4, y, 24, y, AQ)
    p.flat(7, 10, 7, 31, RE)
    for y, x in ((12, 20), (16, 17), (20, 19)): p.flat(9, y, x, y, NA)
    P_(p, (29, 10), (33, 13), (22, 28), (18, 25), c=YE, c2=None, hi=WH, lo=OL); p.fpoly((18, 25), (22, 28), (16, 31), c=WH); p.flat(16, 30, 17, 31, BK)
@job
def calculator(p):
    p.slab(3, 6, 22, 28, 5, SI, side=GY); R_(p, (6, 9, 22, 14), OL, hi=BK, lo=WH); p.text(9, 10, ["#.#.###.#.#", "###.##..#.#", "..#.###.###"], BK)
    for j in range(4):
        for i in range(4): R_(p, (6 + i * 4 + i // 3, 17 + j * 4, 9 + i * 4 + i // 3, 19 + j * 4), RE if (i, j) == (3, 0) else (NA if i == 3 else WH), hi=None if i < 3 else None)
@job
def games(p):
    m = p.mask("e", (2, 11, 15, 27)) | p.mask("e", (20, 11, 33, 27)) | p.mask("r", (8, 11, 27, 23)); p.part(m, SI, hi=WH); p.line((17, 11), (17, 6), (24, 6), (24, 2), c=BK, w=2); p.flat(5, 17, 13, 19, BK); p.flat(8, 14, 10, 22, BK)
    E_(p, (22, 16, 26, 20), RE, hi=FU); E_(p, (27, 14, 31, 18), RE, hi=FU); p.flat(15, 18, 16, 19, GY); p.flat(18, 18, 19, 19, GY)
@job
def health(p):
    p.slab(2, 13, 26, 18, 5, WH, side=SI, top=SI); R_(p, (12, 8, 21, 10), BK); p.part(p.mask("e", (7, 15, 16, 23)) | p.mask("e", (14, 15, 23, 23)) | p.mask("p", [(8, 21), (22, 21), (15, 29)]), RE, hi=FU, lo=MA)
@job
def contacts(p):
    p.slab(3, 26, 26, 7, 4, BK, side=GY, top=GY)
    for i in range(3): R_(p, (6 + i * 2, 12 - i * 4, 26 + i * 2, 26 - i * 4), WH, hi=SI)
    for x, y, c in ((7, 9, RE), (15, 5, YE), (23, 1, LI)): p.flat(x, y, x + 5, y + 3, c); p.flat(x + 5, y, x + 5, y + 3, BK)
    R_(p, (6, 12, 26, 26), WH, hi=SI); E_(p, (9, 14, 14, 19), OL, YE, hi=None); P_(p, (7, 24), (9, 20), (14, 20), (16, 24), c=BL, hi=None); p.flat(18, 16, 24, 16, NA); p.flat(18, 19, 24, 19, GY); p.flat(18, 22, 22, 22, GY); E_(p, (28, 24, 33, 31), SI)
@job
def wallet(p):
    R_(p, (6, 4, 29, 16), GN, LI, hi=LI); E_(p, (14, 6, 21, 13), WH, hi=GN); p.slab(2, 13, 26, 18, 3, OL, MA, side=MA, top=OL); R_(p, (18, 18, 28, 25), MA, hi=OL); E_(p, (20, 19, 24, 23), YE, lo=BK)
    for i in range(3): E_(p, (3 + i * 1, 29 - i * 3, 12 + i * 1, 33 - i * 3), YE, hi=WH, lo=OL)
@job
def bank(p):
    p.slab(3, 9, 22, 22, 5, GY, SI, side=BK, top=SI); R_(p, (6, 12, 22, 28), SI, hi=BK, lo=WH); E_(p, (8, 14, 18, 24), GY, hi=WH); p.line((13, 15), (13, 23), c=BK); p.line((9, 19), (17, 19), c=BK); E_(p, (11, 17, 15, 21), YE); R_(p, (20, 17, 21, 24), BK); p.flat(5, 32, 8, 34, BK); p.flat(20, 32, 23, 34, BK)
    for i in range(3): E_(p, (24, 28 - i * 3, 33, 33 - i * 3), YE, hi=WH, lo=OL)
@job
def shopping(p):
    p.line((2, 6), (7, 6), (11, 24), (28, 24), c=BK, w=2); p.part(p.mask("p", [(8, 9), (32, 9), (29, 21), (11, 21)]), SI, hi=WH)
    for x in (13, 17, 21, 25): p.line((x, 10), (x, 20), c=GY)
    for y in (13, 17): p.line((10, y), (30, y), c=GY)
    R_(p, (13, 4, 19, 11), RE, hi=FU, lo=MA); R_(p, (21, 2, 26, 11), GN, hi=LI)
    for x in (10, 25): E_(p, (x, 27, x + 5, 32), BK, hi=GY); p.dots(WH, (x + 2, 29))
@job
def food(p):
    p.part(p.mask("p", [(4, 14), (30, 10), (33, 20), (6, 33)]), YE, hi=WH, lo=OL); P_(p, (2, 14), (28, 6), (33, 10), (5, 18), c=OL, c2=MA, hi=YE)
    for x, y in ((9, 18), (17, 15), (24, 12), (13, 24), (21, 19)): E_(p, (x, y, x + 4, y + 4), RE, hi=None, lo=MA)
    p.dots(GN, (15, 21), (16, 21), (8, 24), (9, 24), (27, 17), (28, 17)); p.line((8, 32), (8, 34), c=YE, w=2)
@job
def flights(p):
    p.part(p.mask("p", [(2, 15), (26, 15), (33, 19), (31, 22), (6, 22)]), WH, hi=SI); P_(p, (2, 5), (7, 5), (12, 15), (4, 15), c=RE, hi=FU, lo=MA); P_(p, (12, 19), (21, 19), (14, 31), (9, 31), c=GY, hi=WH); P_(p, (14, 15), (19, 15), (15, 8), (12, 8), c=SI)
    for x in range(11, 25, 3): p.flat(x, 17, x + 1, 18, NA)
    p.flat(27, 17, 30, 18, BL); p.flat(4, 20, 29, 20, RE)
@job
def travel(p):
    p.line((11, 2), (11, 10), c=GY, w=2); p.line((21, 2), (21, 10), c=GY, w=2); p.flat(10, 2, 22, 3, BK); p.slab(5, 10, 20, 21, 5, TE, side=NA, top=AQ)
    for x in (10, 15, 20): p.flat(x, 13, x, 29, GN)
    p.flat(7, 32, 10, 34, BK); p.flat(20, 32, 23, 34, BK); R_(p, (12, 15, 20, 21), YE, hi=WH, lo=OL); p.fpoly((14, 19), (16, 16), (19, 19), c=RE)
@job
def car(p):
    P_(p, (8, 9), (24, 9), (28, 18), (4, 18), c=NA, hi=BL); p.fpoly((10, 11), (22, 11), (25, 17), (7, 17), c=AQ); R_(p, (2, 17, 31, 27), BL, hi=AQ, lo=NA); E_(p, (3, 19, 8, 24), YE, hi=WH); E_(p, (25, 19, 30, 24), YE, hi=WH); R_(p, (11, 20, 22, 24), BK, hi=GY); 
    for x in range(12, 22, 2): p.flat(x, 21, x, 23, SI)
    p.flat(2, 26, 31, 28, SI); p.flat(2, 28, 31, 28, BK); p.flat(4, 29, 9, 32, BK); p.flat(24, 29, 29, 32, BK); p.flat(13, 26, 20, 28, WH)
@job
def train(p):
    R_(p, (6, 3, 29, 28), YE, hi=WH, lo=OL); R_(p, (9, 7, 26, 15), NA, TE, hi=BK, lo=WH); p.flat(17, 7, 18, 15, YE); p.flat(6, 18, 29, 20, RE); E_(p, (8, 21, 12, 25), WH); E_(p, (23, 21, 27, 25), WH); R_(p, (14, 22, 21, 26), BK, hi=GY); R_(p, (12, 1, 23, 5), BK, hi=GY); p.flat(14, 3, 21, 3, LI); R_(p, (5, 28, 30, 30), GY); p.line((9, 31), (3, 34), c=BK, w=2); p.line((26, 31), (32, 34), c=BK, w=2); p.flat(5, 34, 31, 34, GY)
@job
def books(p):
    for x, w, h, c, c2 in ((2, 7, 27, MA, None), (10, 6, 23, GN, None), (17, 8, 29, NA, None)): p.slab(x, 33 - h, w, h, 3 if x == 17 else 1, c, c2, top=WH, side=BK); p.flat(x + 2, 36 - h, x + w - 2, 37 - h, YE); p.flat(x + 2, 27, x + w - 2, 28, YE)
    P_(p, (26, 12), (30, 10), (34, 32), (30, 33), c=TE, hi=AQ)
@job
def recorder(p):
    p.slab(5, 7, 19, 27, 5, GY, side=BK, top=SI); R_(p, (8, 10, 21, 18), BK, hi=BK, lo=WH); E_(p, (9, 11, 14, 16), WH, hi=None); E_(p, (15, 11, 20, 16), WH, hi=None); p.dots(BK, (11, 13), (12, 14), (17, 13), (18, 14)); R_(p, (8, 21, 14, 26), RE, hi=FU, lo=MA); R_(p, (16, 21, 21, 26), SI)
    for y in (29, 31): 
        for x in range(8, 22, 2): p.dots(BK, (x, y))
    E_(p, (25, 1, 32, 8), BK, hi=GY); p.line((28, 9), (28, 12), c=BK, w=2)
@job
def podcasts(p):
    E_(p, (11, 2, 24, 19), SI, GY, hi=WH); p.flat(11, 10, 24, 11, BK); p.line((8, 12), (8, 18), (12, 23), (23, 23), (27, 18), (27, 12), c=BK, w=2); R_(p, (16, 23, 19, 30), GY); R_(p, (9, 30, 26, 33), BK, hi=GY); R_(p, (25, 2, 33, 7), RE, hi=FU, lo=MA); p.flat(27, 4, 31, 5, WH)
@job
def radio(p):
    p.line((27, 12), (32, 2), c=BK, w=2); p.flat(31, 1, 33, 2, WH); E_(p, (2, 5, 30, 33), MA, hi=RE); R_(p, (2, 20, 30, 33), MA, hi=RE); R_(p, (6, 12, 26, 17), YE, WH, hi=BK, lo=WH); p.line((15, 13), (15, 16), c=RE); 
    for y in range(21, 32, 2): p.flat(6, y, 17, y, BK)
    E_(p, (20, 22, 27, 29), SI)
@job
def translate(p):
    p.slab(2, 9, 25, 24, 5, NA, side=WH, top=BL); p.flat(28, 12, 28, 30, SI); R_(p, (5, 12, 15, 24), WH, hi=BK); p.text(6, 14, ["...#...", "..#.#..", "..#.#..", ".#...#.", ".#####.", "#.....#", "#.....#"], NA)
    R_(p, (16, 18, 26, 30), YE, hi=BK, lo=OL); p.text(18, 20, ["...#...", "...#...", "#######", ".#...#.", "..#.#..", "...#...", "..#.#..", "##...##"], MA)
@job
def school(p):
    p.part(p.mask("e", (7, 3, 28, 24)) | p.mask("r", (7, 14, 28, 33)), RE, hi=FU, lo=MA); p.line((13, 4), (13, 1), (22, 1), (22, 4), c=BK, w=2); R_(p, (10, 20, 25, 30), MA, hi=RE); p.flat(17, 22, 18, 25, YE); R_(p, (12, 9, 23, 15), YE, hi=WH, lo=OL); p.text(14, 10, ["#.#..#..", "#.#.#.#.", "...#...#"], NA); R_(p, (3, 19, 7, 31), BL, hi=AQ, lo=NA); R_(p, (28, 19, 32, 31), BL, hi=AQ, lo=NA)
@job
def drawing(p):
    p.slab(5, 17, 17, 16, 4, SI, side=GY, top=BK)
    for x, y, c, d in ((6, 4, RE, MA), (12, 1, YE, OL), (18, 5, BL, NA)): R_(p, (x, y + 4, x + 4, 18), c, hi=WH, lo=d); p.fpoly((x, y + 4), (x + 4, y + 4), (x + 2, y), c=WH); p.dots(c, (x + 2, y), (x + 2, y + 1))
    R_(p, (5, 17, 22, 33), TE, hi=AQ); p.line((8, 27), (12, 22), (15, 28), (19, 23), c=YE, w=2)
@job
def recipes(p):
    p.slab(2, 21, 24, 12, 4, SI, side=GY, top=BK); 
    for x in (5, 12, 19): E_(p, (x, 25, x + 4, 29), BK, hi=GY); p.dots(WH, (x + 2, 25))
    E_(p, (5, 8, 24, 18), BK, hi=GY); E_(p, (8, 9, 21, 16), WH, hi=None, lo=SI); E_(p, (12, 10, 17, 14), YE, hi=WH, lo=OL); p.line((24, 12), (33, 7), c=MA, w=3)
@job
def coffee(p):
    P_(p, (8, 11), (25, 11), (23, 34), (10, 34), c=WH, hi=SI); R_(p, (6, 7, 27, 11), MA, hi=RE); R_(p, (9, 4, 24, 7), MA, hi=RE); P_(p, (8, 17), (25, 17), (24, 27), (9, 27), c=OL, c2=MA, hi=YE); E_(p, (14, 19, 20, 25), WH, hi=None); p.line((17, 20), (17, 24), c=MA)
@job
def tickets(p):
    m = p.mask("r", (2, 9, 33, 26)); m[14:21, 2:4] = m[14:21, 32:34] = False; p.part(m, YE, hi=WH, lo=OL); 
    for y in range(10, 26, 3): p.flat(24, y, 24, y + 1, RE)
    R_(p, (6, 12, 21, 23), RE, hi=MA, lo=WH); p.fpoly((13, 13), (15, 16), (19, 16), (16, 18), (17, 22), (13, 20), (10, 22), (11, 18), (8, 16), (12, 16), c=WH); p.flat(27, 13, 30, 14, MA); p.flat(27, 17, 30, 18, MA); p.flat(27, 21, 30, 22, MA)
@job
def flashlight(p):
    for a, b in (((25, 9), (33, 4)), ((26, 17), (34, 17)), ((25, 25), (33, 30))): p.line(a, b, c=YE, w=3)
    p.slab(2, 13, 13, 9, 2, RE, side=MA, top=FU); P_(p, (16, 12), (22, 7), (22, 27), (16, 22), c=GY, hi=WH); R_(p, (21, 6, 24, 28), YE, WH, hi=WH, lo=OL); p.flat(7, 15, 11, 16, WH); p.flat(7, 17, 11, 17, BK)
@job
def compass(p):
    p.slab(4, 5, 23, 27, 4, OL, side=BK, top=YE); E_(p, (6, 10, 25, 29), WH, hi=BK, lo=SI); p.fpoly((15, 11), (18, 19), (13, 19), c=RE); p.fpoly((16, 28), (18, 20), (13, 20), c=NA); p.flat(8, 19, 9, 20, BK); p.flat(22, 19, 23, 20, BK); p.flat(13, 6, 18, 7, WH)
@job
def scanner(p):
    p.part(p.mask("p", [(8, 3), (25, 3), (25, 19), (8, 19)]), WH, hi=SI); 
    for y, x in ((6, 21), (9, 18), (12, 21)): p.flat(11, y, x, y, GY)
    p.slab(2, 18, 24, 14, 5, SI, side=GY); p.flat(5, 21, 24, 22, BK); p.flat(5, 23, 24, 23, LI); p.flat(5, 28, 9, 29, RE); p.flat(12, 28, 24, 29, GY)
@job
def passwords(p):
    p.part(p.mask("e", (8, 2, 27, 24)) & ~p.mask("e", (12, 6, 23, 24)), SI); p.slab(4, 15, 23, 18, 4, YE, side=OL, top=WH)
    for x in (7, 13, 19): p.text(x, 20, ["#.#.#", ".###.", "#####", ".###.", "#.#.#"], BK)
    p.flat(7, 28, 23, 29, BK)
@job
def security(p):
    R_(p, (15, 24, 20, 34), GY); m = p.mask("p", [(10, 2), (25, 2), (33, 10), (33, 18), (25, 26), (10, 26), (2, 18), (2, 10)]); p.part(m, GN, hi=LI); p.line((10, 14), (15, 19), (26, 8), c=WH, w=4)
@job
def assistant(p):
    p.line((13, 1), (22, 1), c=GY); E_(p, (7, 2, 26, 21), YE, hi=WH, lo=OL); p.fpoly((11, 18), (22, 18), (20, 25), (13, 25), c=YE); p.line((13, 13), (15, 18), (17, 13), (19, 18), (21, 13), c=RE); R_(p, (12, 24, 21, 30), SI, GY); p.flat(12, 26, 21, 26, BK); p.flat(12, 28, 21, 28, BK); p.flat(14, 31, 19, 32, BK)
    for a, b in (((2, 4), (4, 6)), ((31, 4), (29, 6)), ((1, 13), (4, 13)), ((29, 13), (32, 13))): p.line(a, b, c=YE, w=2)
@job
def search(p):
    for x in (3, 19): P_(p, (x + 2, 8), (x + 9, 8), (x + 12, 26), (x - 1, 26), c=GY, hi=WH); R_(p, (x + 1, 4, x + 10, 9), BK, hi=GY); E_(p, (x - 1, 21, x + 12, 33), BK, hi=GY); E_(p, (x + 2, 24, x + 9, 30), BL, AQ, hi=NA, lo=WH)
    R_(p, (14, 12, 19, 18), SI)
@job
def downloads(p):
    m = p.mask("p", [(2, 3), (27, 3), (31, 7), (31, 32), (2, 32)]); p.part(m, NA, hi=BL); R_(p, (8, 3, 24, 12), SI); p.flat(19, 5, 21, 10, BK); R_(p, (6, 16, 27, 31), WH, hi=SI); p.fpoly((14, 17), (19, 17), (19, 23), (24, 23), (16.5, 30), (9, 23), (14, 23), c=GN); p.line((14, 17), (14, 23), c=LI)
@job
def cloud(p):
    p.part(p.mask("e", (2, 7, 14, 20)) | p.mask("e", (8, 2, 24, 18)) | p.mask("e", (19, 6, 32, 20)) | p.mask("r", (8, 12, 26, 20)), WH, AQ, hi=WH, lo=BL); p.line((17, 21), (17, 27), c=BK, w=2); p.slab(7, 27, 18, 6, 3, SI); p.flat(10, 30, 12, 30, LI); p.flat(15, 30, 22, 30, BK)
@job
def home(p):
    p.slab(5, 17, 17, 16, 6, WH, SI, side=GY); P_(p, (2, 18), (13, 5), (24, 18), c=WH, c2=SI, hi=None, lo=None); p.part(p.mask("p", [(13, 4), (21, 2), (33, 13), (25, 18)]), MA, RE, hi=RE); p.line((2, 18), (13, 5), (24, 18), c=BK, w=2); R_(p, (11, 24, 16, 33), GN, hi=LI); p.dots(YE, (15, 28)); R_(p, (11, 13, 15, 17), YE, hi=BK, lo=BK); p.flat(4, 34, 28, 34, GN)
@job
def people(p):
    for x, y, c, d, f in ((19, 4, RE, MA, OL), (3, 6, BL, NA, YE)): E_(p, (x, y, x + 11, y + 12), f, WH if f == YE else None, hi=None); p.flat(x + 2, y, x + 9, y + 3, BK); P_(p, (x - 2, 33), (x, y + 15), (x + 3, y + 13), (x + 8, y + 13), (x + 11, y + 15), (x + 13, 33), c=c, hi=WH, lo=d); p.flat(x + 4, y + 14, x + 7, y + 16, WH)
@job
def pets(p):
    P_(p, (2, 14), (17, 3), (18, 3), (33, 14), c=RE, hi=FU, lo=MA); R_(p, (6, 14, 29, 33), OL, YE, hi=YE); p.part(p.mask("e", (11, 17, 24, 30)) | p.mask("r", (11, 23, 24, 33)), BK, hi=MA); R_(p, (12, 8, 23, 12), WH, hi=SI); p.part(p.mask("e", (12, 29, 16, 32)) | p.mask("e", (19, 29, 23, 32)) | p.mask("r", (14, 30, 21, 31)), WH, hi=None, lo=SI)
@job
def plants(p):
    p.part(p.mask("e", (12, 3, 23, 30)) | p.mask("r", (12, 12, 23, 27)), GN, hi=LI, lo=BK); p.part(p.mask("r", (4, 11, 8, 19)) | p.mask("r", (4, 17, 13, 21)), GN, hi=LI, lo=BK); p.part(p.mask("r", (27, 8, 31, 16)) | p.mask("r", (22, 14, 31, 18)), GN, hi=LI, lo=BK)
    for x, y in ((15, 8), (19, 11), (15, 15), (19, 19), (15, 22)): p.dots(YE, (x, y), (x + 1, y))
    E_(p, (15, 1, 20, 5), FU, hi=WH); P_(p, (8, 26), (27, 26), (24, 34), (11, 34), c=MA, c2=RE, hi=RE); R_(p, (6, 23, 29, 27), MA, RE, hi=RE)
@job
def sleep(p):
    R_(p, (2, 9, 5, 32), MA, hi=RE); R_(p, (30, 16, 33, 32), MA, hi=RE); P_(p, (5, 18), (30, 18), (30, 27), (5, 27), c=BL, c2=NA, hi=AQ); R_(p, (6, 14, 14, 20), WH, hi=SI); R_(p, (5, 26, 30, 29), WH, hi=SI); p.text(18, 2, ["#####", "...#.", "..#..", ".#...", "#####"], AQ); p.text(26, 6, ["#####", "...#.", "..#..", ".#...", "#####"], AQ)
@job
def calm(p):
    p.part(p.mask("p", [(17, 2), (22, 9), (20, 15), (14, 15), (12, 9)]), YE, hi=WH, lo=RE); p.flat(16, 10, 18, 14, RE); p.flat(17, 15, 17, 18, BK); R_(p, (11, 18, 23, 28), WH, SI, hi=WH, lo=GY); p.flat(13, 18, 14, 22, WH); E_(p, (3, 25, 31, 34), TE, hi=AQ); R_(p, (11, 20, 23, 29), WH, SI, hi=WH, lo=GY)
@job
def sports(p):
    p.line((20, 20), (31, 33), c=MA, w=4); p.line((20, 19), (31, 32), c=RE); E_(p, (2, 2, 24, 24), BK, hi=RE); E_(p, (4, 4, 22, 22), WH, hi=MA)
    for i in range(6, 22, 3): p.line((i, 5 + abs(i - 13) // 3), (i, 21 - abs(i - 13) // 3), c=GY); p.line((5 + abs(i - 13) // 3, i), (21 - abs(i - 13) // 3, i), c=GY)
    E_(p, (23, 6, 32, 15), YE, LI, hi=WH, lo=OL)
@job
def work(p):
    p.slab(3, 5, 22, 28, 4, SI, side=GY)
    R_(p, (6, 9, 23, 13), WH, hi=BK); p.flat(8, 11, 20, 11, BK); E_(p, (9, 15, 19, 25), YE, OL, hi=None); P_(p, (7, 30), (10, 26), (19, 26), (22, 30), c=NA, hi=BL); p.flat(11, 15, 18, 17, BK); R_(p, (12, 2, 17, 6), RE, hi=FU, lo=MA); p.line((14, 0), (14, 2), c=RE, w=2)
@job
def gifts(p):
    p.slab(4, 15, 21, 18, 5, RE, side=MA, top=FU); p.flat(13, 15, 16, 32, YE); p.flat(4, 23, 25, 25, YE); p.fpoly((14, 14), (19, 10), (22, 10), (17, 14), c=YE); P_(p, (17, 9), (6, 3), (6, 13), c=YE, hi=WH, lo=OL); P_(p, (18, 9), (29, 3), (29, 13), c=YE, hi=WH, lo=OL); R_(p, (15, 6, 20, 12), OL, hi=YE)
@job
def tasks(p):
    p.slab(4, 5, 23, 28, 3, YE, side=OL, top=WH)
    for y, c in ((7, 1), (15, 1), (23, 0)): R_(p, (7, y, 13, y + 6), WH, hi=BK, lo=SI); p.flat(16, y + 3, 24, y + 4, NA); c and p.line((8, y + 3), (10, y + 5), (14, y - 1), c=RE, w=2)
@job
def meetings(p):
    E_(p, (4, 15, 31, 29), MA, OL, hi=YE); p.flat(16, 29, 19, 34, BK)
    for x, y, c, d in ((13, 1, RE, MA), (2, 7, GN, BK), (24, 7, BL, NA)): E_(p, (x + 1, y, x + 8, y + 7), YE, WH, hi=None); p.part(p.mask("p", [(x - 1, y + 15), (x + 1, y + 8), (x + 8, y + 8), (x + 10, y + 15)]), c, hi=WH, lo=d); p.flat(x + 2, y, x + 7, y + 2, BK)
    E_(p, (4, 19, 31, 30), MA, OL, hi=YE); R_(p, (14, 22, 21, 26), WH, hi=SI)
@job
def news(p):
    p.slab(4, 8, 21, 19, 6, BL, NA, side=BK, top=AQ); R_(p, (6, 10, 23, 20), WH, hi=BK, lo=SI); p.flat(8, 11, 21, 12, BK); p.flat(8, 13, 13, 18, GY); 
    for y in (13, 15, 17): p.flat(15, y, 21, y, GY)
    R_(p, (8, 22, 21, 25), SI, hi=WH); p.flat(6, 28, 8, 34, BK); p.flat(21, 28, 23, 34, BK); p.flat(28, 22, 29, 29, BK); p.flat(4, 33, 9, 34, BK); p.flat(20, 33, 25, 34, BK)
@job
def settings(p):
    p.slab(2, 8, 26, 24, 5, SI)
    for i, (c, u) in enumerate(((RE, 1), (YE, 0), (LI, 1))):
        x = 4 + i * 8; p.flat(x + 1, 11, x + 5, 12, c); R_(p, (x, 15, x + 6, 29), GY, hi=BK, lo=WH); R_(p, (x + 1, 16 if u else 22, x + 5, 22 if u else 28), WH, hi=WH, lo=BK); p.flat(x + 3, 18 if u else 24, x + 3, 20 if u else 26, BK)
@job
def tv(p):
    p.line((9, 2), (16, 8), c=BK, w=2); p.line((25, 2), (18, 8), c=BK, w=2); p.flat(8, 1, 9, 2, WH); p.flat(25, 1, 26, 2, WH); p.slab(2, 12, 26, 18, 5, MA, OL, side=MA, top=OL); E_(p, (4, 14, 20, 28), BL, AQ, hi=BK, lo=WH); R_(p, (6, 14, 18, 28), BL, AQ, hi=None, lo=None); P_(p, (10, 17), (10, 25), (16, 21), c=YE, hi=None, lo=OL)
    E_(p, (22, 14, 26, 18), SI); E_(p, (22, 20, 26, 24), SI); p.flat(22, 26, 27, 26, BK); p.flat(22, 28, 27, 28, BK); p.flat(5, 31, 7, 34, BK); p.flat(23, 31, 25, 34, BK)
@job
def fitness(p):
    m = p.mask("e", (6, 2, 30, 23)) | p.mask("r", (9, 12, 27, 25)); p.part(m, RE, hi=WH, lo=BK); p.part(p.mask("e", (2, 10, 14, 22)), RE, MA, hi=WH, lo=BK); p.line((14, 9), (23, 9), c=MA); p.line((14, 9), (14, 12), c=MA); p.flat(11, 5, 14, 6, WH); p.flat(10, 7, 11, 8, WH); p.flat(23, 14, 25, 23, MA)
    R_(p, (9, 25, 28, 33), WH, SI, hi=WH, lo=BK); p.flat(10, 28, 27, 29, BL); p.flat(17, 26, 19, 32, NA)

if __name__ == "__main__":
    out = pathlib.Path(__file__).resolve().parents[2] / "icons/sixteen-colors"; out.mkdir(exist_ok=True)
    for name, f in D.items():
        p = Pic(); f(p); p.rim(); p.big().save(out / f"{name}.webp", lossless=True, exact=False, method=6)
