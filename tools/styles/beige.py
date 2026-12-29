"""Beige Desktop, all 61: 32 by 32 dots in a grid of 36, a dark line of one dot around every part, light from the upper left.

  python3 tools/styles/beige.py        writes icons/beige-desktop/
"""
import math, pathlib, numpy as np
from PIL import Image, ImageDraw
N = 36
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def mix(a, b, t): return tuple(round(x + (y - x) * t) for x, y in zip(a, b))
INK = rgb("#1A1A2E")
class Pic:
    def __init__(s): s.c = np.zeros((N, N, 4), np.uint8)
    def mask(s, kind, a, r=0):
        im = Image.new("1", (N, N)); d = ImageDraw.Draw(im)
        if kind == "p": d.polygon([tuple(map(round, p)) for p in a], fill=1, outline=1)
        if kind == "r": d.rounded_rectangle(a, r, fill=1) if r else d.rectangle(a, fill=1)
        if kind == "e": d.ellipse(a, fill=1)
        if kind == "l": d.line([tuple(map(round, p)) for p in a], fill=1, width=r or 1)
        return np.array(im)
    def put(s, m, col): s.c[m] = (*(rgb(col) if isinstance(col, str) else col), 255)
    def part(s, m, col, line=True, bevel=True, fall=.16):
        """One part: a dark line, a light dot row at the upper left, a dark one at the lower right, and a fall of light in between, dithered."""
        base = rgb(col); p = np.pad(m, 1); inner = m & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:] if line else m
        if line: s.put(m, INK)
        ys, xs = np.nonzero(inner)
        if not len(ys): return m
        q = np.pad(inner, 1); lo, hi = (xs + ys).min(), (xs + ys).max()
        for y, x in zip(ys, xs):
            t = (x + y - lo) / max(1, hi - lo); step = int(t * 3 + ((x + y) % 2) * .5 + .25); c = mix(mix(base, (255, 255, 255), fall), mix(base, (20, 10, 60), fall), min(step, 3) / 3)
            if bevel:
                ul = not q[y, x + 1] or not q[y + 1, x]; dr = not q[y + 2, x + 1] or not q[y + 1, x + 2]
                if ul and not dr: c = mix(base, (255, 255, 255), .55)
                elif dr and not ul: c = mix(base, (20, 10, 60), .35)
            s.c[y, x] = (*c, 255)
        return m
    def poly(s, *p, c, **k): return s.part(s.mask("p", p), c, **k)
    def rect(s, x0, y0, x1, y1, c, r=0, **k): return s.part(s.mask("r", (x0, y0, x1, y1), r), c, **k)
    def oval(s, x0, y0, x1, y1, c, **k): return s.part(s.mask("e", (x0, y0, x1, y1)), c, **k)
    def flat(s, x0, y0, x1, y1, c): s.put(s.mask("r", (x0, y0, x1, y1)), c)
    def fpoly(s, *p, c): s.put(s.mask("p", p), c)
    def foval(s, x0, y0, x1, y1, c): s.put(s.mask("e", (x0, y0, x1, y1)), c)
    def line(s, *p, c="#1A1A2E", w=1): s.put(s.mask("l", p, w), c)
    def dots(s, c, *p):
        for x, y in p: s.c[y, x] = (*rgb(c), 255)
    def rod(s, a, b, w, c, **k):
        """A bar from a to b, w dots thick."""
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); nx, ny = -dy / l * w / 2, dx / l * w / 2
        return s.poly((a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny), (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny), c=c, **k)
    def box(s, x, y, w, h, d, c, up=None, **k):
        """A box from the front, a little from above and from the right."""
        up = up or d; b = rgb(c); hx = lambda t: "#%02X%02X%02X" % t
        s.poly((x, y), (x + d, y - up), (x + w + d, y - up), (x + w, y), c=hx(mix(b, (255, 255, 255), .4)), bevel=False)
        s.poly((x + w, y), (x + w + d, y - up), (x + w + d, y + h - up), (x + w, y + h), c=hx(mix(b, (20, 10, 60), .3)), bevel=False)
        s.rect(x, y, x + w, y + h, c, **k)
    def text(s, x, y, rows, c):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r):
                if ch != ".": s.c[y + j, x + i] = (*rgb(c), 255)
    def rim(s, col="#8E8EA6"):
        """A gray dot all round, so the dark line is not lost on a dark ground."""
        q = np.pad(s.c[..., 3] > 0, 1); s.put((q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~q[1:-1, 1:-1], col)
    def big(s, k=12):
        return Image.fromarray(s.c).resize((N * k, N * k), Image.NEAREST)


G = "#C9C9D2"; W = "#F6F6F2"; R = "#DD3A3A"; B = "#4A76D8"; Y = "#F6C93A"; O = "#F0883A"; GR = "#3FA85A"; V = "#9A9AE0"; T = "#3AA6A6"; BR = "#A86A3A"; P = "#8A5AC8"; K = "#4A4A5C"; CR = "#EADFC0"
D = {}
def job(f): D[f.__name__] = f; return f
@job
def phone(p):
    p.poly((6, 17), (29, 17), (33, 31), (2, 31), c=CR); p.rect(3, 8, 32, 14, R, r=3); p.rect(2, 9, 10, 18, R, r=2); p.rect(25, 9, 33, 18, R, r=2); p.flat(10, 10, 25, 12, "#E45656"); p.flat(9, 10, 26, 10, "#F09A9A")
    for j in range(3):
        for i in range(3): p.flat(12 + i * 4, 20 + j * 3, 14 + i * 4, 21 + j * 3, "#5A5A78")
@job
def messages(p):
    p.rect(11, 3, 33, 18, B, r=4); p.poly((25, 16), (30, 16), (31, 23), c=B, bevel=False); p.flat(25, 15, 30, 17, "#3F69C8"); p.rect(2, 12, 24, 27, "#FFF3A0", r=4); p.poly((6, 25), (12, 25), (5, 33), c="#FFF3A0", bevel=False); p.flat(7, 24, 11, 25, "#F5E68E")
    for y, x in ((17, 20), (20, 18), (23, 14)): p.line((6, y), (x, y), c="#5A5A78")
@job
def mail(p):
    p.rect(2, 8, 33, 29, W); p.line((3, 28), (13, 18), c="#9A9AAE"); p.line((32, 28), (22, 18), c="#9A9AAE"); p.fpoly((4, 9), (31, 9), (18, 21), (17, 21), c="#FFFFFF"); p.line((3, 9), (16, 21)); p.line((32, 9), (19, 21)); p.line((16, 21), (19, 21)); p.rect(25, 22, 31, 27, R, bevel=False); p.flat(27, 24, 29, 25, Y)
@job
def camera(p):
    p.rect(11, 6, 23, 13, G); p.rect(2, 10, 33, 28, K, r=2); p.flat(3, 11, 32, 14, G); p.line((3, 15), (32, 15)); p.oval(10, 12, 25, 27, G); p.oval(13, 15, 22, 24, "#3A5AA8"); p.flat(15, 17, 16, 18, "#DDE8FF"); p.rect(26, 7, 31, 11, R); p.rect(4, 16, 8, 19, Y, bevel=False); p.flat(14, 8, 20, 10, "#A9D4F5")
@job
def photos(p):
    p.poly((10, 3), (32, 8), (28, 27), (6, 22), c=G); p.poly((3, 11), (26, 9), (29, 30), (5, 32), c=W); p.fpoly((6, 14), (24, 12), (26, 26), (8, 28), c="#7EC0F5"); p.fpoly((7, 25), (13, 18), (18, 23), (21, 20), (26, 26), (8, 28), c="#3FA85A"); p.fpoly((7, 25), (13, 18), (16, 21), (10, 28), (8, 28), c="#2E7F45"); p.foval(18, 14, 22, 18, Y)
@job
def maps(p):
    p.poly((2, 10), (12, 6), (12, 28), (2, 32), c="#CFE8B0"); p.poly((12, 6), (23, 10), (23, 32), (12, 28), c="#E8E2B8"); p.poly((23, 10), (33, 6), (33, 28), (23, 32), c="#CFE8B0")
    p.fpoly((3, 22), (11, 18), (11, 23), (3, 27), c="#8CC0F0"); p.fpoly((13, 18), (22, 22), (22, 27), (13, 23), c="#8CC0F0"); p.line((5, 15), (10, 14), (16, 18), (20, 17), c=R, w=2); p.oval(20, 2, 30, 12, R); p.poly((21, 10), (29, 10), (25, 19), c=R, bevel=False); p.flat(23, 8, 27, 11, "#DD3A3A"); p.foval(23, 5, 27, 9, "#FFFFFF")
@job
def calendar(p):
    p.poly((5, 8), (30, 8), (33, 32), (2, 32), c=W); p.poly((5, 6), (30, 6), (31, 14), (4, 14), c=R)
    for x in (10, 17, 24): p.rect(x, 3, x + 2, 9, G, bevel=False)
    for j in range(4):
        for i in range(6): p.flat(6 + i * 4, 17 + j * 4, 8 + i * 4, 18 + j * 4, "#DD3A3A" if (i, j) == (3, 1) else "#8A8AA0")
@job
def clock(p):
    p.oval(5, 3, 13, 11, Y); p.oval(22, 3, 30, 11, Y); p.rod((9, 28), (6, 33), 4, K); p.rod((26, 28), (29, 33), 4, K); p.oval(4, 5, 31, 32, T); p.oval(8, 9, 27, 28, W)
    p.line((17, 12), (17, 19), w=2); p.line((18, 19), (23, 22), w=2); p.dots("#DD3A3A", (17, 11), (18, 11), (25, 18), (25, 19), (17, 26), (18, 26), (10, 18), (10, 19))
@job
def music(p):
    p.oval(2, 2, 25, 25, G); p.fpoly((13, 13), (5, 6), (9, 4), c="#F7C8E0"); p.fpoly((13, 13), (3, 17), (6, 21), c="#BFE8F7"); p.oval(9, 9, 18, 18, W); p.foval(12, 12, 15, 15, INK)
    m = p.mask("r", (21, 7, 25, 28)) | p.mask("p", [(21, 7), (25, 7), (32, 13), (33, 20), (30, 20), (28, 16), (25, 14), (21, 14)]) | p.mask("e", (12, 22, 25, 33)); q = np.pad(m, 1); rim = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~m; p.put(rim & (p.c[..., 3] > 0), W); p.part(m, P)
@job
def video(p):
    p.poly((3, 14), (31, 14), (31, 32), (3, 32), c=K); p.poly((2, 8), (30, 2), (32, 8), (3, 14), c=W)
    for i in range(4): p.fpoly((6 + i * 7, 12 - i * 1.5), (9 + i * 7, 11.5 - i * 1.5), (7 + i * 7, 7 - i * 1.5), (4 + i * 7, 8 - i * 1.5), c=INK)
    p.flat(4, 15, 30, 17, W)
    for i in range(4): p.fpoly((5 + i * 7, 15), (8 + i * 7, 15), (10 + i * 7, 17), (7 + i * 7, 17), c=INK)
    p.poly((13, 19), (13, 30), (23, 25), c=Y)
@job
def browser(p):
    p.oval(2, 2, 29, 29, "#4A90E0")
    p.fpoly((7, 7), (13, 4), (17, 8), (13, 12), (14, 16), (9, 17), (5, 13), c=GR); p.fpoly((18, 13), (25, 11), (27, 17), (23, 24), (19, 20), c=GR); p.fpoly((9, 21), (14, 20), (15, 26), (12, 26), c=GR); p.line((8, 6), (12, 5), c="#CFE8FF"); p.line((5, 9), (5, 12), c="#CFE8FF")
    p.poly((17, 14), (17, 31), (21, 28), (24, 33), (28, 31), (25, 26), (31, 26), c=W, bevel=False)
@job
def files(p):
    p.poly((7, 14), (28, 14), (33, 9), (12, 9), c="#7A4A20", bevel=False)
    for i, (c, x) in enumerate(((W, 21), (Y, 14), (W, 8), (B, 17))): p.rect(8 + 3 - i, 6 + i * 2, 29 - i, 22, c, bevel=False); p.rect(x, 3 + i * 2, x + 6, 7 + i * 2, c, bevel=False); p.flat(x + 1, 6 + i * 2, x + 5, 8 + i * 2, c)
    p.box(2, 17, 26, 15, 5, "#B8784A"); p.rect(10, 20, 20, 25, W); p.line((12, 23), (18, 23), c="#8A8AA0"); p.rect(12, 27, 18, 29, Y, bevel=False)
@job
def weather(p):
    for a in (180, 225, 270, 315, 360): p.rod((21 + 9 * math.cos(math.radians(a)), 13 + 9 * math.sin(math.radians(a))), (21 + 13 * math.cos(math.radians(a)), 13 + 13 * math.sin(math.radians(a))), 4, O, bevel=False)
    p.oval(13, 5, 29, 21, Y); m = p.mask("e", (2, 18, 14, 30)) | p.mask("e", (8, 13, 23, 28)) | p.mask("e", (17, 18, 31, 31)) | p.mask("r", (8, 24, 25, 31)); p.part(m, "#EEF2FA")
@job
def settings(p):
    p.box(2, 8, 26, 23, 5, G)
    for i, (y, c) in enumerate(((10, R), (20, GR), (14, B))): x = 7 + i * 8; p.flat(x, 12, x + 1, 28, INK); p.rect(x - 2, y + 2, x + 3, y + 6, c)
@job
def store(p):
    p.rect(5, 14, 30, 32, CR); p.rect(8, 19, 17, 28, "#A9D4F5"); p.rect(20, 19, 27, 32, BR); p.dots("#F6C93A", (25, 26), (25, 25)); p.poly((6, 4), (29, 4), (33, 14), (2, 14), c=W)
    for i in range(3): p.fpoly((9 + i * 8, 5), (12 + i * 8, 5), (12 + (i - 1) * 9.5 + 9, 13), (8 + (i - 1) * 9.5 + 8, 13), c=R)
    for i in range(6): p.oval(2 + i * 5, 12, 8 + i * 5, 18, R if i % 2 else W, bevel=False)
@job
def notes(p):
    p.poly((4, 6), (27, 6), (27, 31), (4, 31), c="#E8C84A"); p.poly((2, 4), (25, 4), (25, 23), (19, 29), (2, 29), c="#FFEE8A"); p.poly((25, 23), (19, 29), (19, 23), c="#E8C84A", bevel=False)
    for i, x in enumerate((21, 22, 19, 14)): p.line((5, 9 + i * 4), (x, 9 + i * 4), c="#8A7A4A")
    p.poly((30, 9), (33, 13), (22, 27), (18, 23), c=O); p.poly((18, 23), (22, 27), (15, 31), c=CR, bevel=False); p.dots("#1A1A2E", (16, 29), (17, 29), (17, 28)); p.poly((30, 8), (33, 12), (31, 15), (27, 12), c="#F0A0B0", bevel=False)
@job
def calculator(p):
    p.box(5, 7, 21, 26, 4, G); p.rect(8, 10, 23, 15, "#B8D8A8", bevel=False); p.text(17, 12, ["##.#", "##.#"], "#2A4A2A")
    for j in range(4):
        for i in range(4): p.flat(8 + i * 4, 18 + j * 4, 10 + i * 4, 20 + j * 4, O if i == 3 else "#5A5A78"); p.dots("#E8E8F0", (8 + i * 4, 18 + j * 4))
@job
def games(p):
    p.box(3, 22, 24, 10, 5, K); p.oval(9, 17, 23, 24, "#2E2E3E"); p.rod((16, 21), (20, 9), 5, G); p.oval(14, 2, 26, 14, R); p.flat(17, 5, 19, 6, "#FFD0D0"); p.oval(23, 23, 29, 28, Y, bevel=False); p.flat(6, 26, 11, 28, "#9A9AB8")
@job
def health(p):
    m = p.mask("e", (2, 4, 18, 20)) | p.mask("e", (17, 4, 33, 20)) | p.mask("p", [(4, 17), (31, 17), (18, 32), (17, 32)]) | p.mask("r", (10, 11, 25, 18)); p.part(m, R); p.line((3, 17), (11, 17), (14, 10), (18, 24), (21, 15), (23, 18), (32, 18), c="#FFFFFF", w=2)
@job
def contacts(p):
    for i, c in enumerate((R, Y, GR)): p.rect(27, 7 + i * 7, 33, 13 + i * 7, c)
    p.rect(4, 3, 29, 32, T, r=2); p.rect(11, 8, 25, 25, W); p.foval(15, 10, 21, 16, "#E8B088"); p.fpoly((13, 24), (14, 19), (22, 19), (23, 24), c=B); p.fpoly((15, 12), (16, 10), (20, 10), (21, 12), c=BR)
    for y in (7, 14, 21, 28): p.rect(2, y - 1, 8, y + 1, G, bevel=False)
@job
def wallet(p):
    p.poly((6, 9), (27, 4), (30, 17), (9, 20), c="#8CCB8C"); p.oval(14, 7, 21, 14, "#CFE8C0", bevel=False); p.rect(2, 12, 31, 31, BR, r=3); p.line((4, 15), (29, 15), c="#D8A070"); p.rect(22, 18, 33, 25, "#8A5228", r=2); p.oval(24, 19, 29, 24, Y, bevel=False)
@job
def bank(p):
    p.poly((2, 13), (17, 3), (18, 3), (33, 13), c=W); p.rect(4, 13, 31, 16, G); p.rect(5, 16, 30, 28, "#7A8AB8", bevel=False)
    for x in (5, 12, 19, 26): p.rect(x, 16, x + 4, 28, W)
    p.rect(3, 27, 32, 30, G); p.rect(2, 30, 33, 33, G); p.oval(15, 6, 20, 11, Y, bevel=False)
@job
def shopping(p):
    p.poly((5, 12), (25, 12), (27, 32), (3, 32), c=B); p.poly((25, 12), (31, 9), (33, 29), (27, 32), c="#35549E", bevel=False); p.poly((5, 12), (11, 9), (31, 9), (25, 12), c="#8AA8F0", bevel=False)
    p.line((10, 16), (10, 6), (13, 3), (17, 3), (20, 6), (20, 16), w=2); p.line((11, 15), (11, 7), c=W); p.flat(5, 23, 25, 26, Y)
@job
def food(p):
    p.oval(8, 6, 28, 30, W); p.oval(11, 10, 25, 26, "#E4E8F4"); p.foval(13, 12, 21, 20, O); p.foval(14, 13, 17, 15, "#FFD08A"); p.foval(18, 17, 23, 23, GR)
    m = p.mask("r", (2, 4, 8, 14)) | p.mask("r", (4, 13, 6, 33)); m[4:10, 3] = m[4:10, 5] = m[4:10, 7] = False
    q = np.pad(m, 1); rim = (q[:-2, 1:-1] | q[2:, 1:-1] | q[1:-1, :-2] | q[1:-1, 2:]) & ~m; p.put(rim, INK); p.put(m, "#D8D8E2"); p.flat(4, 14, 4, 33, "#FFFFFF"); p.flat(6, 14, 6, 33, "#9A9AAE"); p.flat(1, 3, 9, 3, INK)
    p.poly((29, 4), (33, 7), (33, 19), (29, 19), c=G); p.rect(29, 19, 33, 33, BR)
@job
def flights(p):
    def both(*a): m = p.mask("p", a); return m | m[:, ::-1]
    p.part(both((16, 11), (2, 21), (2, 26), (16, 22)), G); p.part(both((16, 25), (8, 30), (8, 33), (16, 32)), B)
    m = p.mask("r", (15, 5, 20, 33)) | p.mask("r", (16, 3, 19, 34)) | p.mask("r", (17, 2, 18, 34)); p.part(m, W); p.flat(16, 7, 19, 8, B); p.flat(16, 6, 16, 8, "#8AA8F0")
    for y in (12, 15, 18, 21, 24): p.dots("#4A76D8", (17, y), (18, y))
    p.flat(17, 28, 18, 33, B)
@job
def travel(p):
    p.line((12, 10), (12, 5), (22, 5), (22, 10), w=3); p.line((12, 9), (12, 5), (22, 5), (22, 9), c="#D8A070"); p.box(2, 12, 27, 19, 4, BR); p.rect(7, 12, 10, 31, "#7A4A20", bevel=False); p.rect(21, 12, 24, 31, "#7A4A20", bevel=False); p.oval(12, 14, 20, 22, Y); p.poly((13, 24), (20, 23), (20, 28), (13, 29), c=T); p.flat(8, 17, 9, 19, Y); p.flat(22, 17, 23, 19, Y)
@job
def car(p):
    p.poly((9, 8), (23, 8), (28, 17), (5, 17), c="#A9D4F5"); p.line((16, 8), (16, 17)); p.poly((2, 18), (5, 16), (28, 16), (33, 20), (33, 27), (2, 27), c=R); p.line((16, 17), (16, 26), c="#8A2020"); p.flat(12, 19, 14, 19, INK)
    for x in (4, 22): p.oval(x, 21, x + 9, 30, "#3A3A48"); p.foval(x + 3, 24, x + 6, 27, G)
    p.flat(30, 20, 32, 22, Y)
@job
def train(p):
    p.rect(3, 6, 14, 24, R); p.rect(5, 9, 11, 15, "#A9D4F5"); p.rect(2, 3, 16, 7, K); p.rect(13, 13, 31, 24, GR); p.rect(23, 5, 28, 13, K); p.rect(21, 3, 30, 6, Y); p.oval(16, 9, 21, 14, Y); p.rect(29, 15, 33, 21, G); p.rect(2, 23, 32, 27, K); p.poly((29, 25), (33, 32), (28, 32), c=R, bevel=False)
    for x, r in ((3, 9), (13, 6), (20, 6)): p.oval(x, 32 - r, x + r, 32, Y); p.foval(x + r // 2 - 1, 32 - r // 2 - 1, x + r // 2 + 1, 32 - r // 2 + 1, INK)
@job
def fitness(p):
    p.rect(2, 16, 33, 20, G); 
    for x, h, w, c in ((4, 14, 4, R), (8, 20, 5, K), (23, 20, 5, K), (28, 14, 4, R)): p.rect(x, 18 - h // 2, x + w, 18 + h // 2, c, r=1)
@job
def news(p):
    p.poly((7, 5), (33, 7), (31, 30), (6, 28), c=G); p.poly((3, 5), (28, 5), (28, 32), (3, 32), c=W); p.flat(6, 8, 25, 11, INK); p.flat(6, 14, 14, 22, "#7EA0D8"); p.fpoly((6, 22), (10, 17), (14, 22), c=GR)
    for y in (14, 17, 20): p.line((17, y), (25, y), c="#6A6A80")
    for y in (25, 28): p.line((6, y), (25, y), c="#6A6A80")
@job
def books(p):
    for x, y, w, c in ((3, 25, 25, B), (5, 17, 24, R), (2, 9, 24, GR)):
        p.poly((x, y), (x + 5, y - 5), (x + w + 5, y - 5), (x + w, y), c=c); p.poly((x + w, y), (x + w + 5, y - 5), (x + w + 5, y + 2), (x + w, y + 7), c=W, bevel=False); p.rect(x, y, x + w, y + 7, c); p.flat(x + 4, y + 2, x + 5, y + 5, Y); p.flat(x + 9, y + 3, x + 18, y + 4, Y)
@job
def recorder(p):
    p.rect(2, 7, 33, 29, "#3E3E50", r=2); p.rect(5, 10, 30, 22, CR); p.flat(6, 11, 29, 13, R); p.rect(9, 14, 26, 21, "#5A5A70", bevel=False); p.oval(10, 14, 17, 21, W, bevel=False); p.oval(18, 14, 25, 21, W, bevel=False); p.foval(12, 16, 14, 18, INK); p.foval(20, 16, 22, 18, INK); p.poly((9, 29), (11, 24), (24, 24), (26, 29), c=G)
@job
def podcasts(p):
    m = p.mask("e", (4, 3, 31, 34)) & ~p.mask("e", (8, 8, 27, 34)); m[21:] = False; p.part(m, G); p.rect(2, 17, 10, 31, B, r=3); p.rect(25, 17, 33, 31, B, r=3); p.rect(9, 18, 12, 30, K); p.rect(23, 18, 26, 30, K)
@job
def radio(p):
    p.line((24, 9), (31, 2), w=2); p.line((25, 9), (31, 3), c="#E8E8F0"); p.box(2, 13, 27, 18, 4, BR); p.oval(4, 15, 17, 28, "#6A4020"); 
    for y in (18, 20, 22, 24): p.line((7, y), (14, y), c=CR)
    p.rect(19, 15, 27, 20, "#FFE9A0"); p.line((24, 16), (24, 19), c=R); p.oval(19, 23, 24, 28, Y); p.oval(24, 23, 29, 28, Y)
@job
def tv(p):
    p.line((11, 2), (17, 8), w=2); p.line((24, 2), (18, 8), w=2); p.box(2, 9, 27, 20, 4, "#B8784A", up=3); p.rect(4, 11, 22, 27, G, r=3); p.rect(6, 13, 20, 25, "#4AB0C8", r=2, fall=.35); p.line((8, 16), (11, 15), c=W, w=2); p.oval(23, 12, 28, 17, Y, bevel=False); p.line((24, 21), (27, 21)); p.line((24, 23), (27, 23)); p.line((24, 25), (27, 25)); p.rect(5, 29, 9, 32, K); p.rect(22, 29, 26, 32, K)
@job
def translate(p):
    p.rect(13, 2, 33, 19, O, r=3); p.poly((24, 17), (29, 17), (30, 24), c=O, bevel=False); p.flat(24, 16, 29, 17, "#DC7C38"); p.rect(2, 13, 22, 29, W, r=3); p.poly((6, 27), (11, 27), (5, 33), c=W, bevel=False); p.flat(7, 26, 10, 28, "#E8E8E8")
    p.text(8, 16, ["...##...", "...##...", "..#..#..", "..#..#..", ".######.", ".#....#.", "#......#", "#......#"], "#2A4AA8")
    p.text(23, 5, ["...#...", "...#...", "#######", ".#...#.", "..#.#..", "...#...", "..#.#..", "##...##"], "#FFFFFF")
@job
def school(p):
    p.poly((8, 16), (27, 16), (27, 26), (18, 30), (8, 26), c=K); p.poly((2, 13), (17, 5), (33, 13), (18, 21), c="#5A5A88"); p.line((18, 13), (29, 17), (29, 26), c=Y, w=2); p.rect(27, 25, 31, 32, Y)
@job
def drawing(p):
    m = p.mask("e", (2, 7, 31, 31)) & ~p.mask("e", (19, 22, 25, 27)); p.part(m, "#E0B888")
    for x, y, c in ((5, 16, R), (10, 10, Y), (17, 9, GR), (6, 22, B), (12, 25, P)): p.oval(x, y, x + 5, y + 4, c, bevel=False)
    p.poly((29, 2), (33, 4), (24, 16), (20, 13), c=BR); p.poly((20, 12), (25, 16), (22, 20), (17, 16), c=G); p.poly((16, 16), (21, 20), (18, 23), (13, 24), c=B)
@job
def recipes(p):
    p.rect(2, 16, 8, 20, K, r=1); p.rect(27, 16, 33, 20, K, r=1); p.rect(5, 14, 30, 32, R, r=3); p.oval(4, 9, 31, 17, "#E87878"); p.oval(14, 5, 21, 11, K); p.flat(8, 18, 9, 27, "#FFC0C0"); p.flat(6, 21, 29, 22, "#B82C2C")
@job
def coffee(p):
    m = p.mask("e", (19, 15, 33, 28)) & ~p.mask("e", (23, 19, 29, 24)); p.part(m, W); p.poly((4, 13), (25, 13), (23, 31), (6, 31), c=W); p.oval(4, 10, 25, 17, W); p.foval(6, 12, 23, 15, "#6A3A1A"); p.flat(6, 20, 23, 24, B)
    for x in (9, 15, 21): p.line((x, 9), (x - 1, 7), (x + 1, 5), (x, 3), c="#1A1A2E", w=2)
@job
def tickets(p):
    p.poly((8, 4), (32, 12), (28, 23), (4, 15), c=Y); m = p.mask("p", [(2, 17), (30, 13), (33, 27), (5, 32)]); p.part(m, "#F07A90"); p.line((22, 15), (25, 28), c=W); p.fpoly((12, 18), (14, 21), (18, 21), (15, 24), (16, 28), (12, 25), (8, 28), (10, 24), (7, 22), (11, 21), c=W)
    p.c[21:25, 2:4] = 0; p.c[18:22, 32:34] = 0
@job
def flashlight(p):
    p.poly((17, 8), (27, 2), (33, 3), (33, 9), (28, 19), c="#FFF3A0", bevel=False); p.poly((2, 29), (12, 18), (18, 24), (7, 33), c=R); p.poly((11, 18), (13, 10), (26, 23), (18, 25), c=G); p.poly((12, 9), (16, 6), (30, 20), (26, 24), c=Y); p.line((9, 25), (11, 23), c="#FFFFFF", w=2)
@job
def compass(p):
    p.oval(14, 2, 21, 9, Y); p.oval(3, 6, 32, 33, Y); p.oval(7, 10, 28, 29, W); p.poly((24, 13), (20, 21), (15, 18), c=R, bevel=False); p.poly((11, 27), (15, 18), (20, 21), c=B, bevel=False); p.dots("#1A1A2E", (17, 12), (18, 12), (9, 19), (9, 20), (26, 19), (26, 20), (17, 27), (18, 27))
@job
def scanner(p):
    p.poly((7, 14), (30, 14), (33, 3), (11, 3), c=G); p.box(2, 21, 25, 8, 6, G, up=7); p.poly((6, 20), (11, 15), (30, 15), (26, 20), c="#A9E8C8", bevel=False); p.line((14, 19), (18, 16), c="#FFFFFF", w=2); p.flat(5, 25, 8, 26, GR); p.flat(19, 25, 24, 26, K); p.rect(2, 29, 29, 32, "#9A9AAA")
@job
def passwords(p):
    p.poly((9, 14), (13, 10), (32, 27), (32, 32), (27, 32), c=G); p.part(p.mask("e", (2, 3, 17, 18)) & ~p.mask("e", (6, 7, 11, 12)), G)
    p.rect(24, 23, 27, 29, Y); p.rect(29, 23, 32, 30, Y); p.rect(14, 20, 33, 24, Y); p.flat(25, 23, 26, 25, Y); p.flat(30, 23, 31, 25, Y); p.part(p.mask("e", (2, 15, 17, 30)) & ~p.mask("e", (6, 20, 11, 25)), Y)
@job
def security(p):
    p.poly((3, 6), (11, 6), (17, 3), (18, 3), (24, 6), (32, 6), (32, 18), (26, 28), (18, 33), (17, 33), (9, 28), (3, 18), c=B); p.fpoly((7, 9), (17, 7), (17, 29), (11, 25), (7, 17), c="#7EA0EC"); p.line((11, 17), (16, 22), (25, 12), w=5); p.line((11, 17), (16, 22), (25, 12), c=W, w=3)
@job
def assistant(p):
    p.line((17, 3), (17, 8), w=2); p.oval(14, 2, 21, 7, R); p.rect(2, 14, 6, 22, Y); p.rect(29, 14, 33, 22, Y); p.rect(5, 8, 30, 26, T, r=3); p.rect(8, 11, 27, 20, "#2A3A5A", r=2, bevel=False); p.foval(11, 13, 15, 17, "#FFF3A0"); p.foval(20, 13, 24, 17, "#FFF3A0"); p.flat(12, 23, 23, 23, INK); p.poly((10, 26), (25, 26), (28, 33), (7, 33), c=G); p.flat(15, 29, 16, 30, R); p.flat(19, 29, 20, 30, GR)
@job
def search(p):
    p.poly((3, 3), (19, 3), (25, 9), (25, 31), (3, 31), c=W); p.poly((19, 3), (19, 9), (25, 9), c=G, bevel=False)
    for y in (9, 13, 17, 21, 25): p.line((6, y), (16 if y < 12 else 21, y), c="#8A8AA0")
    p.rod((25, 24), (32, 32), 5, BR); p.oval(11, 10, 28, 27, Y); p.oval(14, 13, 25, 24, "#BFE4FA"); p.line((16, 18), (18, 15), c="#FFFFFF", w=2)
@job
def downloads(p):
    p.box(2, 21, 26, 11, 5, G); p.flat(6, 26, 21, 27, INK); p.flat(23, 29, 25, 30, GR); p.poly((12, 3), (22, 3), (22, 13), (28, 13), (17, 24), (6, 13), (12, 13), c=GR)
@job
def cloud(p):
    m = p.mask("e", (2, 13, 16, 28)) | p.mask("e", (8, 4, 25, 22)) | p.mask("e", (19, 10, 33, 27)) | p.mask("r", (9, 16, 26, 28)); p.part(m, "#B8D4F8"); p.poly((17, 12), (18, 12), (25, 19), (21, 19), (21, 32), (14, 32), (14, 19), (10, 19), c=O)
@job
def home(p):
    p.rect(24, 4, 28, 14, BR); p.rect(6, 16, 29, 32, CR); p.poly((2, 18), (17, 4), (18, 4), (33, 18), (28, 18), (18, 9), (17, 9), (7, 18), c=R); p.fpoly((9, 17), (17, 10), (18, 10), (26, 17), c=CR); p.rect(9, 20, 15, 26, "#8CC8F5", bevel=False); p.line((12, 21), (12, 25), c=W); p.rect(19, 20, 26, 32, GR); p.dots("#F6C93A", (24, 26))
@job
def people(p):
    p.poly((15, 32), (17, 21), (22, 18), (27, 18), (32, 21), (33, 32), c=GR); p.oval(18, 5, 30, 19, "#B87848"); p.fpoly((19, 11), (20, 6), (28, 6), (29, 11), (26, 9), (22, 9), c="#2A1A1A")
    p.poly((2, 33), (4, 23), (9, 20), (15, 20), (20, 23), (22, 33), c=B); p.oval(5, 7, 19, 22, "#F2C09A"); p.fpoly((6, 14), (7, 8), (12, 6), (17, 8), (18, 14), (14, 11), (9, 11), c="#C8782A")
@job
def pets(p):
    m = p.mask("e", (3, 6, 32, 32)); p.part(m, "#C8E8FA"); w = p.mask("e", (5, 8, 30, 30)); w[:15] = False; p.put(w, "#6AB4EC"); p.rect(9, 5, 26, 9, "#E4F4FF", r=1); p.poly((8, 17), (13, 21), (8, 26), c=O, bevel=False); p.oval(11, 16, 25, 26, O); p.flat(20, 19, 21, 20, INK); p.fpoly((15, 17), (19, 14), (20, 17), c=R); p.dots("#FFFFFF", (27, 18), (26, 16), (28, 21), (7, 13), (7, 12), (8, 11)); p.fpoly((9, 29), (26, 29), (23, 31), (12, 31), c=CR)
@job
def plants(p):
    p.line((17, 23), (17, 12), c="#2E7F45", w=3); p.poly((17, 17), (11, 15), (3, 8), (10, 6), (16, 10), c=GR); p.poly((18, 15), (20, 7), (28, 3), (32, 5), (28, 12), c="#5CC46A"); p.poly((18, 21), (23, 16), (31, 16), (26, 22), c=GR); p.poly((8, 24), (27, 24), (24, 33), (11, 33), c=O); p.rect(6, 21, 29, 25, O)
@job
def sleep(p):
    m = p.mask("e", (3, 4, 30, 31)) & ~p.mask("e", (13, 1, 34, 22)); p.part(m, Y)
    for x, y, r in ((24, 9, 5), (30, 19, 3)): p.poly((x, y - r), (x + 1, y - 1), (x + r, y), (x + 1, y + 1), (x, y + r), (x - 1, y + 1), (x - r, y), (x - 1, y - 1), c="#A8B8F8", bevel=False)
@job
def calm(p):
    p.poly((9, 25), (2, 15), (10, 14), (17, 24), c="#E878B0"); p.poly((26, 25), (33, 15), (25, 14), (18, 24), c="#E878B0"); p.poly((12, 26), (7, 9), (15, 12), (18, 24), c="#F498C4"); p.poly((23, 26), (28, 9), (20, 12), (17, 24), c="#F498C4"); p.poly((17, 27), (12, 13), (17, 4), (18, 4), (23, 13), (18, 27), c="#FBC4DC"); p.oval(3, 24, 32, 32, GR); p.oval(12, 21, 23, 27, Y)
@job
def sports(p):
    p.oval(3, 3, 32, 32, O); p.line((17, 4), (17, 31), w=2); p.line((4, 17), (31, 17), w=2); r = p.mask("e", (3, 3, 32, 32))
    for x in (-10, 24): m = p.mask("e", (x - 1, 5, x + 21, 30)) & ~p.mask("e", (x, 6, x + 20, 29)) & r; p.put(m, INK)
    p.line((9, 7), (12, 6), c="#FFD8A8")
@job
def work(p):
    p.line((12, 11), (12, 6), (23, 6), (23, 11), w=3); p.line((12, 10), (12, 6), (23, 6), (23, 10), c=G); p.box(2, 13, 27, 18, 4, "#7A4A2E", up=3); p.line((3, 21), (28, 21)); p.line((3, 22), (28, 22), c="#B88460"); p.rect(12, 18, 19, 25, Y); p.flat(15, 21, 16, 22, INK)
@job
def gifts(p):
    p.box(4, 16, 22, 16, 5, P); p.rect(13, 16, 17, 32, Y, bevel=False); p.fpoly((14, 15), (18, 12), (21, 12), (17, 15), c=Y); p.part(p.mask("e", (5, 4, 17, 14)) & ~p.mask("e", (9, 7, 13, 11)), Y); p.part(p.mask("e", (17, 4, 29, 14)) & ~p.mask("e", (21, 7, 25, 11)), Y); p.rect(15, 8, 20, 14, Y)
@job
def tasks(p):
    p.rect(4, 5, 31, 33, BR, r=2); p.rect(7, 9, 28, 30, W); p.rect(12, 3, 23, 10, G, r=2)
    for y in (13, 19, 25): p.rect(9, y, 13, y + 4, "#FFFFFF", bevel=False); p.line((17, y + 2), (25, y + 2), c="#6A6A80")
    for y in (13, 19): p.dots("#DD3A3A", *[(10 + i, y + 2 + min(i, 1) - max(0, i - 1)) for i in range(5)], *[(10 + i, y + 1 + min(i, 1) - max(0, i - 1)) for i in range(5)])
@job
def meetings(p):
    p.poly((24, 15), (33, 9), (33, 28), (24, 22), c=K); p.rect(2, 11, 26, 29, G, r=2); p.oval(4, 3, 14, 13, K); p.oval(14, 3, 24, 13, K); p.foval(7, 6, 11, 10, G); p.foval(17, 6, 21, 10, G); p.rect(6, 15, 19, 25, "#4AB0C8"); p.foval(10, 16, 15, 21, "#F2C09A"); p.fpoly((8, 24), (10, 21), (15, 21), (17, 24), c=B); p.flat(22, 15, 23, 16, R)


if __name__ == "__main__":
    out = pathlib.Path(__file__).resolve().parents[2] / "icons/beige-desktop"; out.mkdir(exist_ok=True)
    for name, f in D.items():
        p = Pic(); f(p); p.rim(); p.big().save(out / f"{name}.webp", lossless=True, exact=False, method=6)
