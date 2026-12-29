"""Office Blue: 32 by 32 dots in a grid of 36, many tones in small steps, an edge in the dark of its own color, things tilted to the right, a dotted shadow on the ground.

  python3 tools/styles/officeblue.py        writes icons/office-blue/
"""
import math, pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from beige import Pic as Base, mix, rgb
import icons as I
NV, BU, SK, CR, SV, WD, RD, GD, GN = "#1F3C78", "#4F7FC4", "#A9C8EA", "#F4ECD4", "#C4CCD8", "#B98A56", "#B8483E", "#DDB455", "#6E9E74"
class Pic(Base):
    def part(s, m, c, line=True, bevel=True, fall=.30, steps=7):
        base = rgb(c); q = np.pad(m, 1); inn = m & q[:-2, 1:-1] & q[2:, 1:-1] & q[1:-1, :-2] & q[1:-1, 2:]; ys, xs = np.nonzero(m)
        if not len(ys): return m
        t = xs * .75 + ys; lo, hi = t.min(), t.max(); p = np.pad(inn, 1)
        for y, x, v in zip(ys, xs, t):
            k = round((v - lo) / max(1, hi - lo) * steps) / steps; col = mix(mix(base, (255, 255, 255), fall * 1.3), mix(base, (20, 34, 84), fall), k)
            if line and not inn[y, x]: col = mix(base, (14, 24, 66), .88 if k > .4 else .80)
            elif bevel and (not p[y, x + 1] or not p[y + 1, x]): col = mix(base, (255, 255, 255), .72)
            s.c[y, x] = (*col, 255)
        return m
    def deep(s):
        """The outermost dot is dark enough for a middle ground, in its own color, wherever a lighter one stands behind it."""
        a = s.c[..., 3] > 0; q = np.pad(a, 1); was = s.c.copy(); far = lambda c: (max(light(c), MIDDLE) + .05) / (min(light(c), MIDDLE) + .05) >= I.LEAST
        for y, x in np.argwhere(a):
            behind = [(y + v, x + u) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)) if not q[y - v + 1, x - u + 1] and q[y + v + 1, x + u + 1]]
            if not behind or sum(light(was[b][:3]) >= .115 for b in behind) * 2 < len(behind): continue
            own = c = tuple(int(v) for v in was[y, x, :3]); t = 0
            while not far(c) and t < 1: t += .05; c = mix(own, (10, 18, 50), t)
            s.c[y, x, :3] = c
    def ground(s, dx=2, dy=1):
        """The dotted shadow, under everything that is there: as much of it as leaves the thing clear on a light, a middle and a dark ground. It goes away from the top down."""
        s.deep(); was = s.c.copy(); a = was[..., 3] > 0; b = np.zeros_like(a); b[dy:, dx:] = a[:-dy, :-dx]; yy, xx = np.mgrid[:36, :36]; b &= ~a & ((yy + xx) % 2 == 0) & (yy + xx < 70)
        for top in range(9, 36):
            s.c = was.copy(); s.put(b & (yy > top), "#5A6A8C")
            if all(I.seen_dots(s.big(), 36, g) >= I.CLEAR + 1 for g in I.GROUNDS.values()): return
    def tube(s, *pts, c, w=4): s.part(s.mask("l", pts, w), c, bevel=False)
light = lambda c: float(I.light(np.asarray(c, float)[None])[0]); MIDDLE = light(I.GROUNDS["middle"])
def T(pts, a=12, c=(17, 18)):
    """Points turned to the right."""
    a = math.radians(a); return [(c[0] + (x - c[0]) * math.cos(a) - (y - c[1]) * math.sin(a), c[1] + (x - c[0]) * math.sin(a) + (y - c[1]) * math.cos(a)) for x, y in pts]
D = {}
def job(f): D[f.__name__] = f; return f
E_ = lambda p, a, c, **k: p.part(p.mask("e", a), c, **k)
R_ = lambda p, a, c, **k: p.part(p.mask("r", a), c, **k)
P_ = lambda p, a, c, **k: p.part(p.mask("p", a), c, **k)
def ring(p, a, w, c): x0, y0, x1, y1 = a; p.part(p.mask("e", a) & ~p.mask("e", (x0 + w, y0 + w, x1 - w, y1 - w)), c)
@job
def phone(p):
    p.line((9, 29), (12, 32), (18, 33), (23, 31), (26, 27), (30, 25), (33, 26), c="#4F5F86", w=2); m = p.mask("p", [(8, 24), (22, 5), (27, 9), (13, 28)]); p.part(m, CR); p.part(p.mask("e", (2, 19, 15, 31)), CR); p.part(p.mask("e", (19, 2, 32, 14)), CR); p.foval(5, 22, 11, 27, "#8A94AC"); p.foval(23, 5, 28, 10, "#8A94AC"); p.dots(NV, (7, 24), (9, 24), (8, 26), (10, 26), (25, 7), (27, 7), (26, 9))
@job
def messages(p):
    p.poly((2, 15), (33, 3), (19, 21), c=CR); p.poly((14, 19), (33, 3), (15, 30), c="#7E9CCB", bevel=False); p.poly((18, 20), (33, 3), (28, 29), c=SK)
    p.line((3, 27), (6, 25), c=BU, w=2); p.line((4, 32), (9, 28), c=BU, w=2)
@job
def photos(p):
    p.poly((13, 12), (33, 15), (33, 28), (13, 25), c="#6B5A48"); 
    for i in range(5): p.dots("#F4ECD4", (15 + i * 4, 14 + i // 2), (16 + i * 4, 14 + i // 2), (15 + i * 4, 24 + i // 2), (16 + i * 4, 24 + i // 2))
    p.fpoly((17, 17), (23, 18), (23, 23), (17, 22), c="#C8A878"); p.fpoly((25, 18), (31, 19), (31, 24), (25, 23), c="#A9C8EA"); p.part(p.mask("r", (3, 7, 17, 31)) | p.mask("e", (3, 26, 17, 33)), BU); p.fpoly((4, 14), (16, 14), (16, 22), (4, 22), c=CR); p.line((5, 17), (13, 17), c=NV); p.line((5, 19), (10, 19), c=NV); p.part(p.mask("e", (2, 4, 18, 11)), SV); p.part(p.mask("e", (7, 2, 13, 7)), "#8796B4")
@job
def maps(p):
    p.poly((2, 23), (17, 15), (33, 22), (18, 32), c="#C9B98C"); p.poly((3, 22), (17, 14), (32, 21), (18, 29), c=GN); p.fpoly((9, 19), (13, 17), (26, 23), (22, 26), c=SK); p.line((16, 27), (24, 18), c=CR, w=2)
    p.poly((13, 13), (23, 13), (18, 24), c=RD, bevel=False); p.part(p.mask("e", (11, 2, 25, 16)), RD); p.foval(15, 6, 20, 11, "#FFFFFF")
@job
def calendar(p):
    p.poly(*T([(3, 7), (32, 7), (32, 29), (3, 29)], 8), c=NV); p.poly(*T([(5, 6), (17, 7), (17, 27), (5, 26)], 8), c=CR); p.poly(*T([(18, 7), (30, 6), (30, 26), (18, 27)], 8), c=CR)
    for i in range(5): p.line(*T([(7, 11 + i * 3), (14, 11 + i * 3)], 8), c="#8FA0C0"); p.line(*T([(20, 11 + i * 3), (27, 11 + i * 3)], 8), c="#8FA0C0")
    p.line(*T([(20, 14), (25, 14)], 8), c=RD, w=2)
    for y in (9, 14, 19, 24): p.line(*T([(16, y), (19, y)], 8), c="#5A6888", w=2)
@job
def clock(p):
    p.poly(*T([(12, 1), (23, 1), (24, 12), (11, 12)], 18), c=WD); p.poly(*T([(11, 24), (24, 24), (23, 35), (12, 35)], 18), c=WD); p.part(p.mask("e", (6, 7, 28, 29)), SV); p.part(p.mask("e", (9, 10, 25, 26)), "#FBF8EE", fall=.12); p.poly((28, 19), (31, 20), (30, 23), (27, 22), c=GD, bevel=False)
    p.line((17, 18), (19, 12), c=NV, w=2); p.line((17, 18), (22, 20), c=NV, w=2); p.dots(RD, (17, 18), (18, 18)); p.dots(NV, (17, 11), (24, 18), (17, 24), (10, 17))
@job
def music(p):
    p.poly((18, 17), (28, 5), (31, 7), (21, 20), c="#7A5638"); p.poly((27, 5), (30, 2), (34, 5), (31, 9), c="#5E4430"); m = p.mask("e", (2, 17, 18, 33)) | p.mask("e", (11, 12, 24, 25)); p.part(m, WD); p.part(p.mask("e", (11, 17, 18, 24)), "#5A3C28"); p.line((9, 26), (29, 6), c="#F4ECD4"); p.line((6, 24), (11, 29), c="#5A3C28", w=2)
@job
def video(p):
    p.poly((17, 27), (33, 25), (34, 30), (18, 33), c="#4E5C7C", bevel=False); p.part(p.mask("e", (2, 3, 31, 32)), SV)
    for a in range(5): x, y = 16.5 + 8.6 * math.sin(a * 1.2566), 17.5 - 8.6 * math.cos(a * 1.2566); p.part(p.mask("e", (round(x - 3), round(y - 3), round(x + 3), round(y + 3))), "#5C6E94", bevel=False)
    p.part(p.mask("e", (13, 14, 20, 21)), BU)
@job
def browser(p):
    p.part(p.mask("e", (9, 29, 27, 34)), WD); p.poly((16, 26), (20, 26), (20, 31), (16, 31), c=GD, bevel=False); m = p.mask("e", (3, 1, 32, 30)) & ~p.mask("e", (3, 1, 29, 27)); p.part(m, GD, bevel=False); p.part(p.mask("e", (4, 3, 27, 26)), "#5F92D2")
    p.fpoly((8, 8), (13, 5), (17, 7), (15, 11), (11, 12), (12, 16), (8, 15), c="#C8D49A"); p.fpoly((18, 12), (24, 11), (25, 16), (21, 21), (18, 17), c="#C8D49A"); p.fpoly((11, 19), (15, 19), (15, 23), (12, 22), c="#C8D49A"); p.dots("#FFFFFF", (9, 6), (10, 5), (8, 7))
@job
def files(p):
    for x, c in ((3, NV), (13, CR), (22, BU)):
        a = [(x, 5), (x + 9, 5), (x + 9, 32), (x, 32)]; a = T(a, 10, (x + 5, 32)) if x == 22 else a; a = [(u - (2 if x == 22 else 0), v) for u, v in a]; p.poly(*a, c=c)
        if x < 22: p.rect(x + 2, 9, x + 7, 16, "#FFFFFF" if c != CR else SK, bevel=False); p.part(p.mask("e", (x + 2, 23, x + 7, 28)), SV, bevel=False)
        else: p.poly(*[(u - 2, v) for u, v in T([(24, 9), (29, 9), (29, 16), (24, 16)], 10, (27, 32))], c="#FFFFFF", bevel=False); p.part(p.mask("e", (23, 23, 28, 28)), SV, bevel=False)
@job
def mail(p):
    P_(p, T([(5, 14), (30, 14), (30, 31), (5, 31)]), NV); P_(p, T([(8, 3), (27, 3), (27, 24), (8, 24)]), "#FBF6E6")
    for i, w in enumerate((8, 14, 14, 11)): p.line(*T([(11, 7 + i * 3), (11 + w, 7 + i * 3)]), c="#4C5C84")
    P_(p, T([(5, 15), (18, 24), (30, 15), (30, 31), (5, 31)]), "#7FA9DE"); p.line(*T([(6, 30), (15, 23)]), c="#2F4F8C"); p.line(*T([(29, 30), (20, 23)]), c="#2F4F8C")
@job
def camera(p):
    P_(p, T([(21, 4), (30, 4), (30, 10), (21, 10)], 8), RD); P_(p, T([(4, 4), (13, 4), (13, 10), (4, 10)], 8), "#FFF3C4"); P_(p, T([(2, 8), (33, 8), (33, 28), (2, 28)], 8), SV); P_(p, T([(4, 20), (31, 20), (31, 25), (4, 25)], 8), "#7E95C2", line=False, bevel=False); E_(p, (10, 9, 27, 26), "#B4C1D8"); E_(p, (13, 12, 24, 23), "#12264F"); E_(p, (16, 15, 21, 20), BU, line=False); p.dots("#FFFFFF", (15, 14), (16, 14), (15, 15))
@job
def weather(p):
    p.line((17, 4), (17, 1), c=NV, w=2); m = p.mask("e", (2, 4, 33, 34)); m[19:] = False; p.part(m, BU); 
    for a in ((7, 5, 15, 34), (13, 4, 22, 34)): q = p.mask("e", a); q[19:] = False; q &= m; p.part(q, SK if a[0] == 7 else CR, bevel=False)
    for x in (4, 11, 18, 25): c = p.mask("e", (x - 1, 17, x + 6, 22)); c &= m; p.c[c] = 0
    a = p.c[..., 3] > 0; e = a.copy(); e[:-1] &= ~a[1:]; e[:14] = False; p.put(e, "#23376A")
    R_(p, (16, 16, 19, 30), WD); p.tube((17, 30), (19, 32), (22, 30), c=WD)
    for x, y in ((5, 24), (9, 29), (26, 25)): P_(p, [(x + 1, y - 1), (x + 3, y + 2), (x + 1, y + 4), (x - 1, y + 2)], SK, bevel=False)
@job
def settings(p):
    m = p.mask("e", (3, 3, 24, 24))
    for a in range(0, 360, 45): x, y = 13.5 + 11 * math.cos(math.radians(a)), 13.5 + 11 * math.sin(math.radians(a)); m |= p.mask("e", (round(x - 2), round(y - 2), round(x + 2), round(y + 2)))
    m &= ~p.mask("e", (9, 9, 18, 18)); p.part(m, "#9FB0CC"); P_(p, [(16, 20), (20, 16), (33, 29), (29, 33)], BU); w = p.mask("e", (10, 10, 22, 22)) & ~p.mask("p", [(8, 8), (15, 8), (17, 16), (8, 15)]); p.part(w, BU)
@job
def store(p):
    p.line((20, 9), (27, 2), (32, 5), (28, 11), c="#8A6A44", w=2); P_(p, [(2, 18), (18, 5), (27, 7), (30, 16), (15, 32)], CR); E_(p, (21, 9, 26, 14), "#8796B4", bevel=False); p.line((9, 19), (17, 26), c=RD, w=2); p.line((13, 15), (21, 22), c=BU, w=2)
@job
def notes(p):
    P_(p, T([(4, 3), (26, 3), (26, 31), (4, 31)]), "#FBF6E6")
    for i in range(6): p.line(*T([(8, 8 + i * 4), (22 if i < 5 else 14, 8 + i * 4)]), c="#93A6CC")
    P_(p, [(28, 3), (33, 7), (22, 21), (17, 17)], NV); P_(p, [(17, 17), (22, 21), (19, 26), (13, 28), (14, 22)], GD); p.line((14, 27), (18, 21), c="#5A3C28"); p.line((25, 8), (28, 11), c=GD, w=2)
@job
def calculator(p):
    P_(p, [(8, 1), (25, 1), (25, 14), (8, 14)], "#FBF6E6"); 
    for y in (4, 7, 10): p.flat(15, y, 22, y, "#6C7CA4")
    P_(p, [(6, 11), (28, 11), (33, 33), (2, 33)], "#B9C4D8"); P_(p, [(8, 13), (26, 13), (27, 18), (7, 18)], "#3C5E54", bevel=False); p.flat(20, 15, 24, 16, "#C9EBC8")
    for j in range(4):
        for i in range(4): x = 6 + i * 6 - j // 2; p.flat(x, 21 + j * 3, x + 3, 22 + j * 3, NV if i == 3 else "#FFFFFF"); p.dots("#6C7CA4", (x + 3, 22 + j * 3))
@job
def games(p):
    P_(p, [(4, 15), (13, 11), (22, 15), (13, 20)], "#FFFFFF"); P_(p, [(4, 15), (13, 20), (13, 32), (4, 27)], CR); P_(p, [(13, 20), (22, 15), (22, 27), (13, 32)], "#C9D2E2"); P_(p, [(17, 6), (25, 2), (33, 6), (25, 10)], "#8CB4E8"); P_(p, [(17, 6), (25, 10), (25, 21), (17, 17)], BU); P_(p, [(25, 10), (33, 6), (33, 17), (25, 21)], "#35589C")
    for x, y in ((12, 15), (6, 20), (10, 26), (16, 22), (19, 25), (16, 28), (19, 20)): p.flat(x, y, x + 1, y + 1, NV)
    for x, y in ((25, 6), (19, 10), (23, 16), (28, 12), (30, 14)): p.flat(x, y, x + 1, y + 1, "#FFFFFF")
@job
def health(p):
    p.tube((6, 4), (4, 9), (7, 16), (12, 18), (18, 16), (21, 9), (19, 4), c=BU); p.tube((12, 19), (12, 27), (17, 32), (24, 31), (27, 25), c=BU); R_(p, (3, 1, 8, 5), CR); R_(p, (17, 1, 22, 5), CR); ring(p, (20, 13, 33, 26), 0, SV) if 0 else E_(p, (20, 13, 33, 26), SV); p.part(p.mask("e", (22, 16, 27, 21)) | p.mask("e", (26, 16, 31, 21)) | p.mask("p", [(22, 19), (31, 19), (27, 24), (26, 24)]), RD, line=False)
@job
def contacts(p):
    P_(p, T([(5, 6), (32, 6), (32, 24), (5, 24)], 6), SK); P_(p, T([(2, 11), (30, 11), (30, 30), (2, 30)], 6), "#FBF6E6"); P_(p, T([(5, 14), (14, 14), (14, 26), (5, 26)], 6), BU, bevel=False); E_(p, (8, 13, 12, 18), "#EBC09A", line=False, bevel=False); P_(p, [(5, 24), (7, 20), (12, 20), (14, 25)], NV, line=False, bevel=False)
    for y, x in ((16, 27), (20, 24), (24, 26)): p.line(*T([(17, y), (x, y)], 6), c="#5C6E9A")
@job
def wallet(p):
    P_(p, T([(6, 3), (32, 3), (32, 20), (6, 20)], 10), GD); P_(p, T([(3, 12), (30, 12), (30, 30), (3, 30)], 10), BU); P_(p, T([(3, 15), (30, 15), (30, 18), (3, 18)], 10), "#14264E", line=False, bevel=False); P_(p, T([(6, 21), (12, 21), (12, 25), (6, 25)], 10), GD, bevel=False); p.line(*T([(16, 26), (26, 26)], 10), c="#DCE8FA")
@job
def bank(p):
    for x, h, c in ((3, 10, SK), (11, 16, "#7FA9DE"), (19, 23, BU)): R_(p, (x, 28 - h, x + 6, 28), c)
    p.line((3, 14), (12, 8), (17, 9), (27, 2), c=RD, w=2); P_(p, [(24, 1), (31, 1), (29, 7)], RD, bevel=False)
    for i in range(4): E_(p, (19, 28 - i * 3, 33, 34 - i * 3), GD)
@job
def shopping(p):
    p.line((8, 15), (14, 3), (21, 3), (27, 15), c="#5C6E94", w=3); R_(p, (9, 7, 15, 17), RD); E_(p, (14, 8, 23, 18), GN); R_(p, (21, 6, 26, 17), CR); P_(p, [(2, 14), (33, 14), (29, 32), (6, 32)], BU)
    for x in (10, 16, 22, 28): p.line((x - 1, 18), (x - 2 if x < 17 else x - 3, 29), c="#C4DAF6")
    p.line((5, 23), (30, 23), c="#C4DAF6")
@job
def food(p):
    m = p.mask("e", (3, 4, 32, 28)); m[17:] = False; p.part(m, "#D49A56"); p.part(p.mask("e", (2, 15, 14, 22)) | p.mask("e", (11, 15, 24, 23)) | p.mask("e", (21, 15, 33, 22)), GN, bevel=False); R_(p, (3, 20, 32, 25), "#7A4A34"); P_(p, [(4, 19), (30, 19), (24, 23), (18, 20)], GD, bevel=False); p.part(p.mask("r", (4, 25, 31, 31)) & ~p.mask("r", (4, 31, 4, 31)), "#D49A56")
    for x, y in ((10, 9), (15, 7), (20, 9), (25, 11), (13, 12)): p.flat(x, y, x + 1, y, "#FBF0D4")
@job
def flights(p):
    P_(p, T([(2, 9), (33, 9), (33, 27), (2, 27)], 8), "#FBF6E6"); P_(p, T([(2, 9), (33, 9), (33, 13), (2, 13)], 8), BU, bevel=False)
    for i in range(4): p.dots("#6C7CA4", *[tuple(map(round, q)) for q in T([(25, 15 + i * 3)], 8)])
    m = p.mask("p", [(4, 21), (19, 21), (22, 23), (19, 25), (4, 25)]) | p.mask("p", [(10, 22), (6, 15), (9, 15), (16, 22)]) | p.mask("p", [(10, 24), (6, 30), (9, 30), (16, 24)]) | p.mask("p", [(4, 22), (2, 18), (4, 18), (7, 22)]); p.put(m, NV)
    for y in (17, 20, 23): p.line(*T([(27, y), (31, y)], 8), c="#5C6E9A")
@job
def travel(p):
    P_(p, T([(6, 2), (28, 2), (28, 32), (6, 32)], 10), NV); ring(p, (11, 9, 24, 22), 2, GD); p.line((17, 10), (16, 21), c=GD); p.line((12, 15), (23, 16), c=GD); p.line(*T([(12, 26), (22, 26)], 10), c=GD, w=2); p.line(*T([(9, 4), (9, 30)], 10), c="#5F7FC0")
@job
def car(p):
    P_(p, [(2, 12), (6, 8), (22, 8), (28, 15), (33, 18), (33, 27), (2, 27)], BU); P_(p, [(20, 10), (22, 10), (27, 16), (20, 16)], "#D8ECFC", bevel=False); P_(p, [(12, 10), (18, 10), (18, 16), (12, 16)], "#D8ECFC", bevel=False); p.line((19, 9), (19, 26), c="#274680"); p.line((3, 20), (32, 20), c="#C4DAF6")
    for x in (5, 23): E_(p, (x, 22, x + 8, 30), "#39445E"); E_(p, (x + 3, 25, x + 5, 27), SV, line=False)
    p.flat(31, 19, 32, 21, "#FFF3C4")
@job
def train(p):
    P_(p, [(2, 9), (18, 9), (27, 13), (33, 21), (33, 26), (2, 26)], "#E6EBF2"); P_(p, [(2, 20), (31, 20), (33, 23), (33, 26), (2, 26)], BU, bevel=False); P_(p, [(20, 11), (25, 13), (29, 18), (22, 17)], NV, bevel=False)
    for x in (4, 9, 14): R_(p, (x, 12, x + 3, 16), "#4F6EA4", line=False)
    for x in (5, 12, 22): E_(p, (x, 25, x + 5, 30), "#4E5C7C")
    p.flat(1, 31, 34, 32, "#6C7A98"); p.line((4, 22), (28, 22), c="#DCE8FA")
@job
def fitness(p):
    P_(p, [(3, 11), (10, 9), (13, 13), (18, 11), (26, 19), (32, 21), (33, 26), (3, 26)], BU); P_(p, [(3, 24), (33, 24), (33, 29), (3, 29)], "#FBF6E6"); P_(p, [(3, 11), (9, 9), (9, 22), (3, 22)], RD, bevel=False)
    for i in range(4): p.line((14 + i * 3, 18 + i * 2), (16 + i * 3, 15 + i * 2), c="#FFFFFF", w=2)
    p.line((6, 27), (30, 27), c="#A9B6CC")
@job
def news(p):
    P_(p, [(2, 8), (17, 5), (17, 29), (2, 32)], "#FBF6E6"); P_(p, [(17, 5), (33, 9), (33, 33), (17, 29)], "#E4E6E4"); p.line((4, 11), (15, 9), c=NV, w=2); P_(p, [(4, 15), (10, 14), (10, 21), (4, 22)], BU, line=False, bevel=False)
    for i in range(4): p.line((12, 14 + i * 3), (15, 13 + i * 3), c="#7484A8"); p.line((19, 10 + i * 5), (31, 13 + i * 5), c="#7484A8")
    p.line((4, 26), (15, 24), c="#7484A8"); P_(p, [(20, 21), (31, 24), (31, 29), (20, 26)], RD, line=False, bevel=False)
@job
def books(p):
    P_(p, T([(9, 5), (30, 5), (30, 33), (9, 33)], 8), "#FBF6E6"); P_(p, T([(5, 3), (26, 3), (26, 30), (5, 30)], 8), RD); p.line(*T([(9, 4), (9, 29)], 8), c="#7E2C2C", w=2); P_(p, T([(13, 8), (23, 8), (23, 15), (13, 15)], 8), GD, bevel=False); p.line((24, 32), (24, 35), c=NV, w=3)
@job
def recorder(p):
    P_(p, [(3, 28), (16, 14), (21, 19), (8, 33)], "#3E5284"); E_(p, (12, 2, 33, 23), SV); 
    yy, xx = np.mgrid[:36, :36]; g = p.mask("e", (14, 4, 31, 21)) & (((xx + yy) % 3 == 0) | ((xx - yy) % 3 == 0)); p.put(g, "#6E7FA4"); P_(p, [(12, 13), (22, 23), (19, 25), (10, 16)], GD, bevel=False); p.flat(9, 25, 10, 26, RD)
@job
def podcasts(p):
    m = p.mask("e", (4, 2, 31, 34)) & ~p.mask("e", (7, 6, 28, 34)); m[20:] = False; p.part(m, "#5C6E94"); E_(p, (2, 14, 12, 28), BU); E_(p, (23, 14, 33, 28), BU); E_(p, (5, 17, 9, 25), "#274680", bevel=False); p.line((27, 28), (24, 32), (18, 32), c="#5C6E94", w=2); E_(p, (12, 29, 19, 34), "#3A4664")
@job
def radio(p):
    P_(p, [(16, 13), (19, 13), (25, 33), (10, 33)], SV); p.fpoly((17, 17), (18, 17), (19, 20), (16, 20), c="#35588F"); p.fpoly((15, 23), (20, 23), (21, 27), (14, 27), c="#35588F"); p.line((14, 31), (17, 29), (21, 31), c="#35588F"); E_(p, (14, 9, 21, 16), RD)
    for r, c in ((8, BU), (14, SK)): yy, xx = np.mgrid[:36, :36]; h = np.hypot(xx - 17.5, yy - 12.5); p.part((h < r + 1.6) & (h > r - 2) & (abs(xx - 17.5) > abs(yy - 12.5) * 1.15), c, bevel=False)
    E_(p, (14, 9, 21, 16), RD)
@job
def tv(p):
    P_(p, [(2, 5), (31, 3), (33, 23), (4, 26)], "#4A5876"); p.fpoly((5, 7), (29, 6), (30, 20), (6, 22), c="#8CC0F0"); p.fpoly((6, 17), (14, 11), (20, 16), (25, 13), (30, 17), (30, 20), (6, 22), c=GN); E_(p, (22, 7, 26, 11), "#FFF3C4", line=False, bevel=False); P_(p, [(13, 25), (23, 24), (25, 29), (11, 30)], SV); P_(p, [(26, 24), (30, 23), (34, 33), (29, 34)], CR); p.dots(RD, (28, 26), (29, 26)); p.dots(NV, (29, 29), (31, 28), (30, 31), (32, 31))
@job
def translate(p):
    P_(p, T([(14, 2), (32, 2), (32, 23), (14, 23)], 12, (23, 12)), BU); P_(p, T([(3, 11), (20, 11), (20, 33), (3, 33)], -8, (11, 22)), "#FBF6E6")
    p.text(8, 17, ["...##...", "...##...", "..#..#..", "..#..#..", ".######.", ".#....#.", "#......#", "#......#"], NV); p.text(22, 6, ["...#...", "...#...", "#######", ".#...#.", "..#.#..", "...#...", "..#.#..", "##...##"], "#FFFFFF")
@job
def school(p):
    P_(p, T([(5, 10), (31, 10), (31, 26), (5, 26)], 14), "#FBF3DC"); E_(p, (2, 5, 9, 20), CR); E_(p, (26, 13, 33, 29), CR); E_(p, (28, 17, 31, 25), "#A08A60", line=False, bevel=False)
    for y in (13, 16): p.line(*T([(12, y), (26, y)], 14), c="#8A9AC0")
    P_(p, [(13, 22), (18, 23), (17, 34), (14, 31), (10, 33)], RD); E_(p, (11, 17, 20, 26), GD)
@job
def drawing(p):
    R_(p, (15, 1, 20, 7), WD); P_(p, [(8, 26), (13, 26), (7, 34), (2, 34)], WD); P_(p, [(22, 26), (27, 26), (33, 34), (28, 34)], WD); R_(p, (4, 5, 31, 25), "#FBF6E6"); p.flat(7, 8, 28, 22, "#C9E0F6"); p.fpoly((7, 22), (14, 13), (20, 22), c=BU); p.fpoly((14, 22), (22, 15), (28, 21), (28, 22), c="#35589C"); E_(p, (21, 9, 25, 13), RD, line=False, bevel=False); R_(p, (3, 25, 32, 28), WD)
@job
def recipes(p):
    m = p.mask("e", (3, 5, 16, 19)) | p.mask("e", (10, 2, 25, 18)) | p.mask("e", (19, 5, 32, 19)) | p.mask("p", [(7, 15), (28, 15), (27, 25), (8, 25)]); p.part(m, "#FBFAF4"); R_(p, (8, 24, 27, 32), SK); 
    for x in (13, 18, 23): p.line((x, 16), (x, 22), c="#A8B4CC")
@job
def coffee(p):
    E_(p, (2, 19, 33, 33), "#EEF2F8"); E_(p, (8, 22, 27, 30), "#C2CDE0", line=False, bevel=False); ring(p, (23, 12, 33, 22), 3, "#EEF2F8"); p.part(p.mask("e", (5, 9, 26, 28)) & ~p.mask("r", (0, 0, 35, 13)) | p.mask("e", (5, 8, 26, 17)), "#EEF2F8"); E_(p, (7, 9, 24, 15), "#6E4428", bevel=False); p.line((6, 19), (25, 19), c=BU, w=2); p.line((13, 6), (15, 4), (13, 2), c="#6A7CA0", w=2); p.line((19, 6), (21, 4), (19, 2), c="#6A7CA0", w=2)
@job
def tickets(p):
    P_(p, T([(4, 5), (31, 5), (31, 17), (4, 17)], -14), BU); P_(p, T([(4, 16), (32, 16), (32, 30), (4, 30)], 8), "#F7E7B8"); 
    for i in range(5): p.dots("#8A6A34", *[tuple(map(round, q)) for q in T([(25, 18 + i * 3)], 8)])
    p.line(*T([(8, 20), (20, 20)], 8), c=RD, w=2); p.line(*T([(8, 24), (17, 24)], 8), c="#8A7444"); p.line(*T([(8, 27), (20, 27)], 8), c="#8A7444")
@job
def flashlight(p):
    ring(p, (9, 0, 26, 15), 4, SV); P_(p, [(12, 7), (23, 7), (26, 12), (9, 12)], BU); R_(p, (10, 12, 25, 27), "#FFF1B8", fall=.18); E_(p, (14, 15, 21, 25), "#FFFFFF", line=False, bevel=False); P_(p, [(17, 15), (20, 21), (18, 25), (15, 21)], GD, line=False, bevel=False); p.line((10, 12), (10, 27), c=NV, w=2); p.line((25, 12), (25, 27), c=NV, w=2); P_(p, [(8, 27), (27, 27), (29, 33), (6, 33)], BU)
@job
def compass(p):
    E_(p, (10, 1, 33, 17), GD); E_(p, (13, 3, 30, 14), "#A8864A", line=False, bevel=False); E_(p, (2, 11, 30, 34), GD); E_(p, (5, 14, 27, 31), "#FBF8EE", fall=.12); P_(p, [(21, 16), (18, 24), (14, 21)], RD, bevel=False); P_(p, [(11, 29), (14, 21), (18, 24)], BU, bevel=False); p.dots(NV, (16, 15), (7, 22), (25, 22), (16, 30))
@job
def scanner(p):
    P_(p, T([(7, 2), (29, 2), (29, 33), (7, 33)], 8), "#FBF6E6")
    for i in range(7): p.line(*T([(11, 6 + i * 4), (25 if i % 3 else 20, 6 + i * 4)], 8), c="#8A9AC0")
    P_(p, [(1, 15), (34, 18), (34, 22), (1, 19)], "#6FC0F0", bevel=False); p.line((2, 17), (33, 20), c="#FFFFFF")
@job
def passwords(p):
    ring(p, (2, 2, 19, 19), 5, GD); P_(p, [(14, 17), (17, 14), (33, 30), (30, 33)], GD); P_(p, [(24, 27), (27, 30), (23, 34), (20, 31)], GD); P_(p, [(19, 22), (22, 25), (19, 28), (16, 25)], GD); P_(p, [(19, 3), (33, 6), (31, 16), (20, 12)], BU); p.dots("#FFFFFF", (23, 8), (26, 9), (29, 10), (24, 8), (27, 9), (30, 10))
@job
def security(p):
    P_(p, [(3, 5), (17, 2), (32, 5), (31, 19), (25, 28), (17, 34), (9, 28), (4, 19)], SV); P_(p, [(7, 8), (17, 6), (28, 8), (27, 18), (23, 25), (17, 30), (11, 25), (8, 18)], BU); E_(p, (13, 11, 21, 19), "#F4F7FC", line=False, bevel=False); p.fpoly((16, 17), (19, 17), (21, 25), (14, 25), c="#F4F7FC")
@job
def assistant(p):
    E_(p, (2, 26, 33, 34), "#5C6E94"); m = p.mask("e", (4, 9, 31, 42)); m[29:] = False; p.part(m, GD); p.line((9, 17), (12, 13), c="#FFFBE8", w=2); R_(p, (15, 6, 20, 10), "#8796B4"); E_(p, (12, 2, 23, 7), GD)
    for a, b in (((3, 6), (6, 9)), ((32, 6), (29, 9)), ((1, 13), (3, 14)), ((34, 13), (32, 14))): p.line(a, b, c=BU, w=2)
@job
def search(p):
    P_(p, [(19, 22), (23, 18), (34, 29), (30, 34)], NV); ring(p, (2, 2, 25, 25), 0, SV) if 0 else E_(p, (2, 2, 25, 25), "#A9B6CC"); E_(p, (5, 5, 22, 22), "#CFE6FA"); p.line((8, 13), (9, 9), (13, 8), c="#FFFFFF", w=2)
@job
def downloads(p):
    P_(p, [(3, 16), (17, 11), (33, 16), (18, 22)], "#8A6238", bevel=False); P_(p, [(14, 1), (22, 1), (22, 9), (27, 9), (18, 19), (9, 9), (14, 9)], BU); P_(p, [(3, 16), (18, 22), (18, 34), (3, 28)], "#D0A268"); P_(p, [(18, 22), (33, 16), (33, 28), (18, 34)], "#B4844C"); p.line((7, 25), (12, 27), c="#7A5638", w=2)
@job
def cloud(p):
    m = p.mask("e", (2, 14, 15, 28)) | p.mask("e", (7, 5, 25, 25)) | p.mask("e", (19, 11, 33, 28)) | p.mask("r", (8, 18, 26, 28)); p.part(m, "#8FB6E8"); E_(p, (19, 19, 33, 33), GN); p.line((22, 26), (25, 29), (30, 23), c="#FFFFFF", w=2)
@job
def home(p):
    P_(p, [(16, 14), (31, 12), (31, 28), (16, 33)], "#D9D3C2"); P_(p, [(3, 14), (10, 7), (16, 14), (16, 33), (3, 29)], "#FBF3DC"); P_(p, [(9, 4), (25, 2), (34, 13), (17, 16)], BU); p.line((2, 15), (9, 5), (17, 16), c=NV, w=2); P_(p, [(7, 20), (12, 21), (12, 31), (7, 30)], RD, bevel=False); P_(p, [(20, 19), (27, 18), (27, 24), (20, 25)], "#FFE9A0", bevel=False); p.line((23, 18), (23, 24), c="#8A6A34")
@job
def people(p):
    for x, y, c, f in ((3, 7, "#7E9CCB", "#C08A62"), (21, 7, GN, "#E8BC94"), (11, 9, NV, "#F2CDAA")): b = 0 if x != 11 else 2; P_(p, [(x - 1, 33), (x, y + 13), (x + 3, y + 10), (x + 8, y + 10), (x + 11, y + 13), (x + 12 + b, 33)], c); E_(p, (x + 1, y - 2, x + 10 + b // 2, y + 10), f); p.fpoly((x + 2, y + 3), (x + 3, y - 1), (x + 8 + b // 2, y - 1), (x + 9 + b // 2, y + 3), c="#5A3C28" if x != 21 else "#A8743C")
    P_(p, [(17, 23), (19, 23), (20, 30), (18, 33), (16, 30)], RD, line=False, bevel=False)
@job
def pets(p):
    P_(p, [(29, 31), (32, 25), (30, 18), (33, 16), (34, 25), (32, 33)], "#6E7C98", bevel=False); m = p.mask("e", (9, 14, 29, 40)); m[34:] = False; p.part(m, "#8E9BB6"); P_(p, [(6, 4), (11, 7), (18, 7), (23, 4), (24, 14), (20, 19), (9, 19), (5, 14)], "#8E9BB6"); p.dots(GD, (10, 12), (11, 12), (18, 12), (19, 12)); p.dots(NV, (10, 13), (19, 13)); p.dots("#E8A8A0", (14, 15), (15, 15)); p.part(p.mask("e", (11, 20, 19, 31)), "#E6EBF2", line=False, bevel=False); p.line((9, 19), (20, 19), c=RD, w=2)
@job
def plants(p):
    p.line((17, 21), (17, 12), c="#4E7A54", w=2); P_(p, [(17, 20), (10, 18), (6, 12), (13, 13)], GN); P_(p, [(18, 20), (25, 19), (30, 13), (22, 14)], GN)
    for a in range(0, 360, 60): x, y = 17.5 + 5 * math.cos(math.radians(a)), 7.5 + 4.5 * math.sin(math.radians(a)); E_(p, (round(x - 3), round(y - 2), round(x + 3), round(y + 3)), "#F6F3EA", bevel=False)
    E_(p, (15, 5, 20, 10), GD, bevel=False); P_(p, [(12, 20), (23, 20), (22, 23), (26, 28), (24, 34), (11, 34), (9, 28), (13, 23)], BU)
@job
def sleep(p):
    m = p.mask("e", (6, 2, 28, 24)) & ~p.mask("e", (14, 0, 32, 18)); p.part(m, "#F3DC94"); c = p.mask("e", (2, 21, 14, 32)) | p.mask("e", (8, 17, 23, 32)) | p.mask("e", (18, 21, 30, 32)) | p.mask("r", (8, 25, 25, 32)); p.part(c, "#8FB6E8"); p.put(p.mask("p", [(27, 5), (28, 8), (31, 9), (28, 10), (27, 13), (26, 10), (23, 9), (26, 8)]), "#6E8FD0"); p.flat(31, 15, 32, 16, "#6E8FD0")
@job
def calm(p):
    E_(p, (1, 20, 34, 34), "#7FA9DE"); E_(p, (6, 22, 29, 32), "#B9D4F2", bevel=False); E_(p, (11, 24, 24, 30), "#7FA9DE", bevel=False); p.part(p.mask("e", (11, 11, 24, 25)) | p.mask("p", [(17, 1), (18, 1), (24, 16), (11, 16)]), BU); p.line((14, 18), (15, 21), c="#FFFFFF", w=2)
@job
def sports(p):
    ring(p, (2, 5, 13, 17), 3, GD); ring(p, (22, 5, 33, 17), 3, GD); P_(p, [(8, 3), (27, 3), (26, 14), (20, 21), (15, 21), (9, 14)], GD); P_(p, [(16, 20), (19, 20), (20, 27), (15, 27)], GD, bevel=False); R_(p, (9, 27, 26, 33), NV); p.flat(14, 29, 21, 30, GD); p.fpoly((17, 6), (19, 10), (23, 10), (20, 12), (21, 16), (17, 14), (14, 16), (15, 12), (12, 10), (16, 10), c="#FFF6D4")
@job
def work(p):
    P_(p, [(11, 2), (25, 1), (27, 17), (12, 18)], BU); P_(p, [(6, 18), (26, 17), (30, 23), (9, 24)], "#6C97D8"); p.tube((5, 11), (5, 18), (9, 20), c=SV); p.tube((31, 10), (31, 17), (28, 19), c=SV); R_(p, (16, 23, 20, 30), SV); P_(p, [(6, 30), (16, 27), (20, 27), (31, 30), (31, 33), (18, 31), (6, 33)], SV)
    for x, y in ((7, 32), (17, 33), (28, 32)): p.flat(x, y, x + 2, y + 1, "#2A3450")
@job
def gifts(p):
    E_(p, (3, 19, 32, 34), SV); R_(p, (3, 16, 32, 26), SV, line=False, bevel=False); p.line((3, 16), (3, 26), c="#6C7A98"); p.line((32, 16), (32, 26), c="#6C7A98"); E_(p, (2, 7, 33, 23), "#E8EDF6"); p.line((5, 12), (30, 19), c=BU, w=4); p.line((29, 11), (7, 20), c=BU, w=4); P_(p, [(17, 14), (7, 4), (4, 11)], "#6C97D8"); P_(p, [(18, 14), (28, 3), (31, 10)], "#6C97D8"); E_(p, (14, 10, 21, 17), BU); p.flat(16, 25, 19, 33, BU)
@job
def tasks(p):
    P_(p, T([(4, 2), (28, 2), (28, 33), (4, 33)], 6), "#FBF6E6"); P_(p, T([(4, 2), (28, 2), (28, 7), (4, 7)], 6), BU, bevel=False)
    for i in range(4): p.line(*T([(14, 12 + i * 6), (24, 12 + i * 6)], 6), c="#7484A8"); (u, v) = map(round, T([(6, 11 + i * 6)], 6)[0]); i < 3 and p.dots("#2F7F4C", (u, v + 1), (u + 1, v + 2), (u + 2, v + 1), (u + 3, v), (u + 4, v - 1), (u, v + 2), (u + 1, v + 3), (u + 2, v + 2), (u + 3, v + 1), (u + 4, v))
    x, y = map(round, T([(7, 28)], 6)[0]); R_(p, (x, y - 1, x + 4, y + 3), "#FFFFFF")
@job
def meetings(p):
    p.line((8, 26), (4, 34), c="#5C6E94", w=2); p.line((26, 26), (30, 34), c="#5C6E94", w=2); R_(p, (3, 3, 32, 25), "#FBFAF4"); R_(p, (2, 2, 33, 5), "#5C6E94")
    for x, h, c in ((7, 6, SK), (12, 10, "#7FA9DE"), (17, 8, BU)): p.flat(x, 22 - h, x + 3, 22, c)
    p.line((7, 13), (14, 9), (20, 11), (28, 8), c=RD, w=2); E_(p, (21, 13, 29, 22), "#EBC09A"); P_(p, [(17, 34), (19, 25), (22, 22), (28, 22), (31, 25), (33, 34)], NV); p.fpoly((22, 16), (23, 13), (27, 13), (28, 16), c="#5A3C28")

if __name__ == "__main__":
    out = pathlib.Path(__file__).resolve().parents[2] / "icons/office-blue"; out.mkdir(exist_ok=True)
    for name, f in D.items():
        p = Pic(); f(p); p.ground(); p.big().save(out / f"{name}.webp", lossless=True, exact=False, method=6)
