"""A Little Town: every app has the building of its trade, told by roof and outline. Drawn with masonry.py. Needs numpy and Pillow."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
import numpy as np
from masonry import *

CREAM, WHITE, RED, GREEN, TEAL, SKY, SUN, OAK, DARK, IRON, BRASS, STONE = "#EBD9B8", "#F6EFE1", "#C23B2C", "#2F7350", "#2F8583", "#6FAFCB", "#F0B23C", "#A8703F", "#5A3826", "#3C444C", "#E2AC43", "#D9CBB0"
TILE = shingle("#C9553A", "#A83F2E"); SLATE = shingle("#5F7486", "#4A5C70"); PATINA = copper(); GOLD = metal(BRASS); STEEL = metal("#A9B4BC"); BLACK = metal("#30343C", .5)
trim = plain(WHITE); dark = plain("#3A2A26", .02)
quiet = dict(casts=False)


def steps(b, x0, x1, y0, n, w=3., h=2., mat=None, y1=None):
    """Steps before a door; gives back their height."""
    m = mat or stone(STONE, w=12, h=9)
    for i in range(n): b.box(x0 + i * w * .0, x1, y0 - (n - i) * w, y1 if y1 is not None else y0 + 1, i * h, (i + 1) * h, m)
    return n * h


def loaf(b, x, y, z, r=2.4): b.ball((x, y, z + r * .5), r, plain("#D08A3C", .1, .2), .62)


def phone():
    b = Building(); g = wood("#2E7A55", 5, gloss=.12); green = plain("#2E7A55", .15); r = 19.
    b.box(-r - 2.5, r + 2.5, -r - 2.5, r + 2.5, 0, 4, stone(STONE, w=13, h=9)); z0, z1 = 4, 48
    b.face([(r, r, z0), (-r, r, z0), (-r, -r, z0), (r, -r, z0)][::-1], wood(OAK, 4)); lamp = pane(z0 + 8, z1 + 4)
    b.face([(-r, -r + 1, z0), (r, -r + 1, z0), (r, -r + 1, z1), (-r, -r + 1, z1)], lamp, inset=4, casts=False, edge=0)
    b.face([(-r + 1, r, z0), (-r + 1, -r, z0), (-r + 1, -r, z1), (-r + 1, r, z1)], pane(z0 + 8, z1 + 4, bars=(0, z0 + 12, 13, 12, ), frame="#2E7A55", width=1.6), inset=3, casts=False, edge=0)
    b.box(-r, -r + 1, -r, r, z0, z0 + 12, g)
    # the telephone on its board
    b.box(-r + 2, r - 2, -r - .5, -r + 1, z0, z0 + 6, g)
    for x, y in ((-r, r - 3), (r - 3, -r), (-r, -r)): b.box(x, x + 3, y, y + 3, z0, z1, green)
    f = -r; tel = plain("#CF3A2C", .35); black = plain("#2B2A30", .5); b.solid([(-10, f - 4, 11), (10, f - 4, 11), (8, f - 4, 37), (-8, f - 4, 37)], (0, 5, 0), tel); b.bar((0, f - 3.9, 23.5), (0, f - 5.2, 23.5), 7.6, plain(WHITE, .3), m=40); b.bar((0, f - 5.1, 23.5), (0, f - 5.9, 23.5), 3, tel, m=30)
    for q in range(8): b.bar((5.3 * math.cos(q * .7 + .5), f - 5.1, 23.5 + 5.3 * math.sin(q * .7 + .5)), (5.3 * math.cos(q * .7 + .5), f - 5.3, 23.5 + 5.3 * math.sin(q * .7 + .5)), 1., black, m=10, casts=False)
    b.bar((-11.6, f - 6, 41.6), (11.6, f - 6, 41.6), 2.7, black); [b.bar((x, f - 6, 43.6), (x, f - 6, 35.6), 4.2, black, r2=5) for x in (-11.4, 11.4)]
    b.box(-r - 1.5, r + 1.5, -r - 1.5, r + 1.5, z1, z1 + 5, green); b.box(-r - 3, r + 3, -r - 3, r + 3, z1 + 5, z1 + 7, green)
    dome(b, 0, 0, z1 + 7, r + 1.5, 12, copper("#C77B4B", "#B8653A", 6, .5)); b.ball((0, 0, z1 + 21), 2.4, GOLD); return b


def dome(b, x, y, z, r, h, mat, a=0, **k): b.turn(x, y, [(max(r * math.cos(t), .01), z + h * math.sin(t)) for t in np.linspace(0, math.pi / 2, 18)], mat, **k)


def bird(b, x, y, z, s=1.):
    """A blue pigeon that comes in from the right, a letter in its beak."""
    w = plain("#7FA0CC", .10, .03); shade = plain("#4F6FA0", .05, .03); P = lambda px, pz, d=0: (x + px * s, y + d * s, z + pz * s); feather = lambda q, d, m, k=1.: b.solid([P(a, c, d) for a, c in q], (0, k, 0), m, end=m, **quiet)
    feather(((3, 1), (5, 10), (10, 17), (15, 19), (14, 9), (10, 1)), 2.4, shade); feather(((10, 1.6), (21, 6), (22.4, 3), (21.6, 0), (19, -2.4), (11, -2.4)), 0, w)
    for c, q in (((8.6, .2), 4.), ((4.4, 0), 4.8), ((-1.8, 3.6), 3.3)): b.ball(P(*c), q * s, w, .84, **quiet)
    b.bar(P(-4.4, 3.4, -.6), P(-7.6, 2.2, -.6), 1.1 * s, plain("#E48A3A"), r2=.2, **quiet); b.ball(P(-3., 4.4, -2.7), .75 * s, plain("#2B2A30", .6), **quiet)
    feather(((2.4, -1), (1.6, 8), (4.6, 17), (10, 24), (13.4, 17), (12.6, 6), (9.6, -1)), -4, w); feather(((6, 2), (7.2, 9), (10, 17), (10.6, 16.6), (8.4, 9), (7.4, 2)), -4.3, shade, .2)


def messages():
    b = Building(); wall = plaster("#F3E6CC"); b.turn(0, 0, [(13, 0), (12, 3)], grass(), lid=grass()); b.bar((0, 0, 2), (0, 0, 24), 3.6, wood(OAK, 3), r2=3.2)
    for a in (-150, -60, 30): t = math.radians(a); b.bar((2 * math.cos(t), 2 * math.sin(t), 12), (13 * math.cos(t), 13 * math.sin(t), 23), 1.3, wood(OAK, 3))
    b.turn(0, 0, [(18, 23), (18, 25.5)], wood("#8A5A34", 4), lid=wood("#8A5A34", 4)); b.turn(0, 0, [(14.5, 25.5), (14.5, 47)], wall, under=[(40, 47, .55)])
    look = math.degrees(math.atan2(EYE[1], EYE[0]))
    for a in (-44, 0, 44):
        t = math.radians(look + a); c, s_ = math.cos(t), math.sin(t); o = np.array([c, s_, 0]); q = np.array([-s_, c, 0]); m = o * 14.7
        for grow, mat, out in ((1.2, plain(TEAL), .5), (0, dark, .55)): p = [m + q * x + [0, 0, z] for x, z in b.hole("front", 0, 0, 30, 6.6, 10, 1., grow)]; b.solid(p, o * out, mat, end=mat, casts=False)
        b.bar(m + [0, 0, 28.4], m + o * 5 + [0, 0, 28.4], .8, wood(OAK, 3))
    b.turn(0, 0, [(20.5, 45), (20.5, 46.2), (12, 55), (5, 66), (.01, 76)], shingle("#C9553A", "#A83F2E", 4.4, 3.9), wrap=17); b.ball((0, 0, 77), 1.9, GOLD)
    bird(b, 14, -19, 37, 1.35); L = lambda p, q, o=0: (p, -24 - o, q); b.solid([L(6.6, 40.6), L(-4.6, 38.6), L(-3.2, 30.6), L(8, 32.6)], (0, .6, 0), plain("#FFF6DE")); b.path([L(6.6, 40.6, .1), L(1, 35, .1), L(-4.6, 38.6, .1)], .35, plain("#C9AE86"), m=8); b.bar(L(1.2, 35.4, .1), L(1.2, 35.4, .9), 1.7, plain(RED, .3)); return b


def mail():
    b = Building(); wall = plaster("#4E8DB0"); w = 21; d = 13; y = -d; edge = stone("#F1E4CB", w=9, h=9)
    prof = [(-w, 0), (w, 0), (w, 36), (15.5, 36), (15.5, 43), (10, 43), (10, 50), (4.6, 50), (4.6, 57), (-4.6, 57), (-4.6, 50), (-10, 50), (-10, 43), (-15.5, 43), (-15.5, 36), (-w, 36)]
    b.box(-w + .5, w - .5, y + 3, d, 0, 32, wall); b.gable(-w + .5, w - .5, y + 3, d, 32, 20, TILE, wall, along="y", over=1.5)
    b.solid([(x, y, z) for x, z in prof], (0, 4, 0), wall, side=edge)
    for a, z in ((21, 36), (15.5, 43), (10, 50)):
        for g in (-1, 1): b.box(*sorted((g * a, g * (a - 6.4))), y - 1, y + 5, z, z + 1.7, edge)
    b.box(-5.6, 5.6, y - 1, y + 5, 57, 58.8, edge)
    b.window("left", -w + .5, 3, 12, 9, 13, .5, bars=(2, 3), sill=WHITE)
    b.door("front", y, -7, 2, 13, 20, .5, wood("#B87A42", 3.4), rim=1.8); b.box(-16, 2, y - 5, y, 0, 2, stone(STONE)); b.ball((-3, y - 1.4, 12), .9, GOLD)
    horn(b, 0, y - 2, 41, 1.12)
    # the letter box: iron, round on top, on a foot
    q = y - 11; red = plain("#CF3A2C", .3); b.box(8, 19, q, q + 8, 0, 1.6, BLACK); b.box(11.6, 15.4, q + 2, q + 6, 1.6, 8, BLACK); b.box(6.5, 20.5, q, q + 9, 8, 21, red); b.vault(13.5, q, q + 9, 21, 7, red, casts=True); b.face([(13.5 + 7 * math.cos(a), q, 21 + 7 * math.sin(a)) for a in np.linspace(0, math.pi, 24)], red)
    b.box(8.6, 18.4, q - .5, q, 18.6, 21, dark); b.solid([(8.2, q - .9, 19), (19.4, q - .9, 20.4), (18.4, q - .9, 29.4), (7.2, q - .9, 28)], (0, .4, 0), plain("#FFF9EA")); b.bar((13.3, q - .9, 24), (13.3, q - 1.6, 24), 2, plain(RED, .3)); return b


def horn(b, x, y, z, s=1.):
    """A post horn: one turn of brass pipe that opens into a bell."""
    P = lambda u, v, o=0.: (x + u * s, y - o, z + v * s); ring = [P(5.4 * math.cos(t), 5.4 * math.sin(t) + .4, .4 * math.sin(t)) for t in np.linspace(-math.pi / 2, 1.5 * math.pi, 33)]
    b.path(ring, 1.25 * s, GOLD); b.path([P(-11, 6.4), P(-7, 3.4), P(-3, -3.6, .5), P(0, -5, .5)], 1.05 * s, GOLD); b.bar(P(-11, 6.4), P(-12.2, 7.4), 1.7 * s, GOLD, r2=1.9 * s)
    b.path([P(0, -5, .6), P(4, -4.4, .6), P(8, -1, .6)], 1.3 * s, GOLD); b.bar(P(7.6, -1.4, .6), P(11, 2.6, .6), 1.4 * s, GOLD, r2=2.6 * s, ends=False); b.bar(P(11, 2.6, .6), P(13.6, 6, .6), 2.6 * s, GOLD, r2=5 * s, ends=False); b.bar(P(13.55, 5.9, .6), P(13.6, 6, .6), 4.7 * s, metal("#A8701F", .3))


def camera():
    b = Building(); wall = brick(); w = 27; d = 13; y = -d; wh = stone("#F1E4CB", w=9, h=9)
    b.box(-w - 1, w + 1, y - 1, d + 1, 0, 4, wh); b.box(-w, w, y, d, 4, 37, wall); b.box(-w - 1.5, w + 1.5, y - 1.5, d + 1.5, 37, 40.5, wh, top=plain("#8C97A0"))
    # the lantern of glass, and the chimney
    b.box(-9, 11, y + 4, d - 4, 40.5, 47, wood("#2C6A74", 4), top=dark); b.gable(-9, 11, y + 4, d - 4, 47, 7, pane(0, 14, cold=.55, bars=(1, 0, 5, 30), frame="#2C6A74", width=1), pane(47, 55), along="x", over=1, thick=1, trim=plain("#2C6A74"))
    b.box(16, 23, -3, 4, 40.5, 47, wall); b.box(15, 24, -4, 5, 47, 49, wh); b.bar((19.5, .5, 49), (19.5, .5, 52), 2.2, plain("#C9553A"))
    # the round bay: a lens
    c = (1, 0, 21)
    for r0, r1, a, e, m in ((16.4, 16.4, 0, 2.5, plain("#F1E4CB")), (14, 14, 2.5, 6.4, BLACK), (12.4, 12.4, 6.4, 8.5, GOLD)): b.bar((c[0], y - a, c[2]), (c[0], y - e, c[2]), r0, m, r2=r1, m=60)
    q = lambda r, o: [(c[0] + r * math.cos(t), y - o, c[2] + r * math.sin(t)) for t in np.linspace(0, math.tau, 60, False)]
    b.face(q(10.2, 8.55), lens(1, 21, 10.2), inset=1.5, edge=0, casts=False)
    b.door("left", -w, 0, 4, 10, 20, 0, wood("#2C6A74", 3), rim=1.6); b.window("front", y, 21.8, 25, 6.6, 7.4, 0, bars=(1, 1)); b.box(-w + 2, -w + 9, y + 3, y + 10, 40.5, 43, wh); b.bar((-w + 5.5, y + 6.5, 43), (-w + 5.5, y + 6.5, 47), 3, copper("#C77B4B", "#B8653A", 3, .5)); dome(b, -w + 5.5, y + 6.5, 47, 3, 1.6, copper("#C77B4B", "#B8653A", 3, .5)); return b


def lens(x, z, r):
    """Thick curved glass, dark and blue, the sky in its upper left."""
    def m(u, v):
        a, c = (u - x) / r, (v - z) / r; d = np.hypot(a, c); t = mix(flat("#3E7FB4", u), flat("#14203E", u), np.clip(d * 1.15, 0, 1)); t = mix(t, flat("#7A5CA8", u), step(.55, .2, np.hypot(a - .3, c + .42)) * .75); t = mix(t, flat("#0B1020", u), step(.36, .30, d) * .8)
        t = mix(t, flat("#F2FAFF", u), step(.30, .24, np.hypot((a + .36) * .8 + (c - .40) * .35, (c - .40) * 1.25 - (a + .36) * .4))); t = mix(t, flat("#BFE3F5", u), step(.11, .08, np.hypot(a - .42, c + .38)) * .9); return t, 0 * u, .6, .28
    return m


def picture(kind, x, z, w, h):
    """A small painting: land and sea, or a pear."""
    def m(u, v):
        a, c = (u - x) / w, (v - z) / h; t = mix(flat("#9CCFE4", u), flat("#F7E3B4", u), np.clip(1 - c * 1.3, 0, 1))
        if kind == "land":
            t = mix(t, flat("#F2A13A", u), step(.10, .08, np.hypot(a - .70, (c - .72) * h / w)));
            for col, f in (("#6D93B5", .46 + .16 * np.sin(a * 7 + .4)), ("#4F9266", .34 + .11 * np.sin(a * 5 + 2.4)), ("#2F6E50", .14 + .10 * np.sin(a * 6 + 5))): t = mix(t, flat(col, u), step(-.01, .01, f - c))
        else:
            t = mix(flat("#2F7F86", u), flat("#D8A44E", u), step(.01, -.01, c - .26)); p = np.minimum(np.hypot((a - .5) / .30, (c - .36) / .22), np.hypot((a - .5) / .17, (c - .56) / .2)); t = mix(t, flat("#E8C53C", u) * (1 - .35 * (a - .3))[..., None], step(1.03, .97, p)); t = mix(t, flat("#5A3826", u), step(.03, .02, np.abs(a - .52 - (c - .8) * .3)) * step(.70, .73, c) * step(.88, .85, c))
        return t * (1 + .12 * cloudy(u * 2, v * 4, 1, 3))[..., None], .15 * cloudy(u * 2, v * 4, 1, 3), .05, .5
    return m


def photos():
    b = Building(); wall = plaster("#E9E2D3"); w = 27; d = 13; y = -d; blue = plain("#2C6A8C", .1); glass = pane(0, 20, cold=.92, bars=(0, 0, 6.2, 40), frame="#2C6A8C", width=.9)
    b.box(-w - 1, w + 1, y - 1, d + 1, 0, 3, stone(STONE, w=12, h=9)); b.box(-w, w, y, d, 3, 34, wall)
    for x0, x1 in ((-w - 1, 0), (0, w + 1)):                                   # skylights like saw teeth
        t = [(x0, 34), (x1, 34), (x1, 37), (x0 + 6, 52), (x0, 37)]; b.solid([(p, y - 1, q) for p, q in t], (0, 2 * d + 2, 0), wall, side=[blue, blue, SLATE, glass, blue])
    b.window("front", y, 0, 7, 46, 23, 0, frame="#2C6A8C", rim=2, out=1.2, bars=None, inset=3)
    f = y - 1.3
    for k, x, z, pw, ph in (("land", -20, 10, 23, 16.5), ("pear", 8, 10, 12, 16.5)): b.solid([(x - 1.7, f, z - 1.7), (x + pw + 1.7, f, z - 1.7), (x + pw + 1.7, f, z + ph + 1.7), (x - 1.7, f, z + ph + 1.7)], (0, -1, 0), GOLD, end=GOLD); b.face([(x, f - 1.05, z), (x + pw, f - 1.05, z), (x + pw, f - 1.05, z + ph), (x, f - 1.05, z + ph)], picture(k, x, z, pw, ph), casts=False, edge=0, inset=.8)
    b.door("left", -w, 0, 3, 11, 21, 0, pane(3, 24, bars=(0, 3, 5.5, 30), frame="#2C6A8C"), frame="#2C6A8C"); return b


def calendar():
    b = Building(); wall = plaster("#F4EAD4"); w = 21; d = 12; y = -d; red = shingle("#C8402F", "#A93327", 4.2, 3.8)
    b.box(-w - 1, w + 1, y - 1, d + 1, 0, 3, stone(STONE)); b.box(-w, w, y, d, 3, 46, wall)
    for g in (-1, 1): b.box(g * 12 - 2.6, g * 12 + 2.6, 0, 5, 55, 71, brick()); b.box(g * 12 - 3.6, g * 12 + 3.6, -1, 6, 71, 73, trim)
    b.hip(-w, w, y, d, 46, 15, red, 5, 9, over=2.5)
    b.box(-12 - 2.6, -12 + 2.6, 0, 5, 63, 71, brick()) if 0 else None
    tones = ("#4FA3B5", "#F0A043", "#66AE6E", "#DD5B48", "#4FA3B5", "#F2C04A", "#DD5B48", "#66AE6E", "#F0A043", "#4FA3B5", "#DD5B48", "#F2C04A")
    for r in range(3):
        for c in range(4):
            x, z = -15 + 10 * c, 33 - 13 * r; f = y - .8
            if (r, c) == (1, 2): b.window("front", y, x, z, 7, 9.4, 0, bars=(2, 2), rim=.9, inset=1); [b.solid([(x + g * 3.9, f, z - .4), (x + g * 3.9, f, z + 9.8), (x + g * 7.4, f - 5, z + 9.8), (x + g * 7.4, f - 5, z - .4)], (g * -.3, -.6, 0), wood("#C8372B", 3), end=wood("#C8372B", 3)) for g in (-1, 1)]
            else: b.solid([(x + p, y, z + q) for p, q in ((-4.3, -.8), (4.3, -.8), (4.3, 10.2), (-4.3, 10.2))], (0, -.6, 0), trim, end=trim); b.solid([(x + p, y - .6, z + q) for p, q in ((-3.5, 0), (3.5, 0), (3.5, 9.4), (-3.5, 9.4))], (0, -.7, 0), wood(tones[r * 4 + c], 3.5, gap=.5), end=wood(tones[r * 4 + c], 3.5, gap=.5))
    for z in (9, 28): b.window("left", -w, 0, z, 8, 11, 0, bars=(2, 2), rim=1)
    return b


def music():
    b = Building(); n = 8; R = 25; t = [math.radians(22.5 + 45 * i) for i in range(n)]
    b.sides(0, 0, n, R + 3, R + 3, 0, 3, stone(STONE), 22.5); b.face([((R + 3) * math.cos(q), (R + 3) * math.sin(q), 3) for q in t], stone(STONE)); b.sides(0, 0, n, R, R, 3, 11, wood(WHITE, 5), 22.5); b.face([(R * 1.05 * math.cos(q), R * 1.05 * math.sin(q), 11) for q in t], wood("#C08A54", 4))
    P = lambda q, r, z: (r * math.cos(q), r * math.sin(q), z); posts = sorted(t, key=lambda q: np.array(P(q, 1, 0)) @ EYE); pm = plain(WHITE, .15)
    back, front = posts[:4], posts[4:]
    for q in back: b.bar(P(q, R - 1.6, 11), P(q, R - 1.6, 42), 1.3, pm)
    b.turn(0, 0, [(6, 11), (6, 13)], wood(DARK, 3)); drum(b, 0, 0, 13)
    for q in front: b.bar(P(q, R - 1.6, 11), P(q, R - 1.6, 42), 1.3, pm)
    b.sides(0, 0, n, R + 1, R + 1, 40, 45, plain(TEAL, .1), 22.5); b.sides(0, 0, n, R + 4, R + 4, 45, 46.6, trim, 22.5)
    prof = [(R + 4, 46.6), (R - 4, 51), (14, 56), (9, 62), (7, 67)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): b.sides(0, 0, n, r0, r1, z0, z1, [copper("#5FB39F", w=5), copper("#4F9F8D", w=5)] * 4, 22.5)
    b.sides(0, 0, n, 7, 7, 67, 69, trim, 22.5); dome(b, 0, 0, 69, 6.6, 7, copper()); b.ball((0, 0, 78), 2, GOLD); return b


def drum(b, x, y, z):
    b.turn(x, y, [(12, z), (12, z + 15)], stripes(RED, "#E8553E", 200, .3)); [b.turn(x, y, [(12.7, z + q), (12.7, z + q + 2.4)], GOLD, lid=GOLD if q else None) for q in (0, 12.6)]; b.round(x, y, z + 15.1, 11.4, plain("#FFF6E2"))
    for i in range(9): p, q = math.radians(i * 40 + 8), math.radians(i * 40 + 28); f = lambda a, k: (x + 12.4 * math.cos(a), y + 12.4 * math.sin(a), z + k); [b.bar(f(u, 2.4), f(v, 12.6), .7, plain(WHITE), m=8, casts=False) for u, v in ((p, q), (q, p + math.radians(40))) if np.array([math.cos(u), math.sin(u), 0]) @ EYE > .1]
    b.bar((x - 8, y - 5, z + 16), (x + 7, y + 3, z + 19), .8, wood(OAK)); b.bar((x + 9, y - 6, z + 16.4), (x - 5, y + 1, z + 18.4), .8, wood(OAK))


def browser():
    b = Building(); wall = stone("#E3D6BC", "#B09C7C", 9, 5); b.turn(0, 0, [(26, 0), (26, 3)], stone(STONE), lid=stone(STONE)); b.turn(0, 0, [(22, 3), (22, 27)], wall, under=[(20, 27, .5)])
    look = math.degrees(math.atan2(EYE[1], EYE[0]))
    def bent(a, z0, w, h, mats, r=22.2):
        t = math.radians(look + a); o = np.array([math.cos(t), math.sin(t), 0]); q = np.array([-math.sin(t), math.cos(t), 0])
        for grow, mat, out in mats: b.solid([o * r + q * x + [0, 0, z] for x, z in b.hole("front", 0, 0, z0, w, h, 1., grow)], o * out, mat, end=mat, casts=grow > 0)
    bent(0, 3, 9, 16, ((1.6, trim, .9), (0, wood("#2C6A74", 3), 1.))); [bent(a, 10, 6, 10, ((1.3, trim, .8), (0, pane(10, 20), .9))) for a in (-46, 46)]
    b.turn(0, 0, [(24, 27), (24, 30)], trim, lid=trim); b.turn(0, 0, [(22.6, 30), (22.6, 32.5)], BLACK)
    # the open dome: two shells with a dark gap, turned to the right of the viewer
    R = 23.2; z = 32.5; to = math.radians(look + 58); ax = np.array([math.cos(to), math.sin(to), 0]); sd = np.array([-ax[1], ax[0], 0]); shell = copper("#3F8FB8", "#2E6F95", 7.6, .6)
    b.turn(0, 0, [(max(R * math.cos(t), .01), z + R * math.sin(t)) for t in np.linspace(0, math.pi / 2, 20)], shell, m=120)
    g = 6.2; ph = np.linspace(math.radians(9), math.radians(104), 26); arc = lambda s, r: [ax * math.cos(p) * r + sd * s + [0, 0, z + math.sin(p) * r] for p in ph]; r0 = math.sqrt(R * R - g * g) + .5
    b.skin([[p, q] for p, q in zip(arc(-g, r0), arc(g, r0))], [[unit(ax * math.cos(p) + [0, 0, math.sin(p)])] * 2 for p in ph], [[(0, p * R), (2 * g, p * R)] for p in ph], pane(0, 40, warm="#3B3550", deep="#1B1E38"), casts=False)
    for s in (-g - .6, g + .6): b.path(arc(s, r0 + .3), 1.15, trim, m=10)
    p = math.radians(36); way = ax * math.cos(p) + np.array([0, 0, math.sin(p)]); c = np.array([0, 0, z]); b.bar(c + way * 18, c + way * 33, 4.4, plain(WHITE, .5), m=32); b.bar(c + way * 25.6, c + way * 28.4, 5, GOLD, m=32); b.bar(c + way * 33, c + way * 40, 5.6, plain("#C8372B", .4), m=32); b.bar(c + way * 39.9, c + way * 40.1, 4.6, pane(0, 200, warm="#9FD4EA", deep="#2E6F95"), m=32)
    return b


def weather():
    b = Building(); white = wood("#F4F1E8", 3.4, across=True, gap=.45); leg = plain("#F4F1E8"); w = 17; d = 13; z = 17
    b.turn(0, 0, [(26, 0), (25, 2)], grass(), lid=grass())
    for x, y in ((-w + 1, d - 1), (w - 1, d - 1), (-w + 1, -d + 1), (w - 1, -d + 1)): b.bar((x * 1.1, y * 1.1, 1), (x, y, z), 1.4, leg)
    b.bar((-w, -d, 3), (w - 1, -d, 15), .8, leg); b.bar((w - 1, -d, 3), (-w, -d, 15), .8, leg)
    b.box(-w - 1.5, w + 1.5, -d - 1.5, d + 1.5, z, z + 2.5, trim); b.box(-w, w, -d, d, z + 2.5, z + 25, white)
    for x in (-w - .4, w - 1.8): b.box(x, x + 2.4, -d - .6, -d + 1, z + 2.5, z + 25, leg)
    b.window("front", -d, 0, z + 7, 13, 13, 0, rim=1.8, frame=TEAL, bars=None, warm="#FFD27A"); b.bar((0, -d - 1.2, z + 11), (0, -d - 1.2, z + 18.6), .9, plain(WHITE, .3)); b.bar((0, -d - 1.6, z + 10.4), (0, -d - 1.6, z + 15), .8, plain(RED, .4)); b.ball((0, -d - 1.6, z + 9.8), 1.7, plain(RED, .5))
    b.gable(-w, w, -d, d, z + 25, 8, copper("#3F8FA8", "#2E6F85", 5), leg, along="x", over=3)
    # wind cups left, windsock right
    m = plain("#F4F1E8", .3); b.bar((-9, 0, z + 32), (-9, 0, z + 46), .9, m)
    for a in (200, 320, 80): t = math.radians(a); c = (-9 + 7.5 * math.cos(t), 7.5 * math.sin(t), z + 46); b.bar((-9, 0, z + 46), c, .6, m); b.ball(c, 3.6, plain("#C8372B", .35))
    b.ball((-9, 0, z + 46.6), 1.5, GOLD); b.bar((9, 0, z + 32), (9, 0, z + 53), 1, m); a = np.array([10, 0, z + 50.]); way = unit([1, -.12, -.10])
    for i in range(5): b.bar(a + way * 5.2 * i, a + way * 5.2 * (i + 1), 5 - .62 * i, plain((RED, WHITE)[i % 2], .05), r2=5 - .62 * (i + 1), m=28, ends=i == 4)
    b.ball((9, 0, z + 54), 1.5, GOLD); return b


def settings():
    b = Building(); st = stone("#CDBFA6", "#94846B", 8, 5); w = 17; d = 15; y = -d; wall = plaster("#FBEFD6"); beam = wood("#6E452B", 3)
    b.box(-w, w + 1, y, d, 0, 18, st); b.box(-w, w + 1, y, d, 18, 34, wall); b.box(-w - .6, w + 1.6, y - .6, d + .6, 17, 19.6, beam); b.box(-w - .6, w + 1.6, y - .6, d + .6, 32, 34, beam)
    for x in (-w - .3, -4, w - 1.6): b.box(x, x + 2.4, y - .6, y + 1, 19, 33, beam)
    b.gable(-w, w + 1, y, d, 34, 20, shingle("#4A7CC0", "#3C68A8"), wall, along="y", over=2.5); b.window("front", y, 0, 37, 6.5, 8, 0, bars=(2, 2)); b.window("left", -w, 2, 21, 10, 9, 0, bars=(2, 2)); b.door("left", -w, 3, 0, 9, 14, .5, wood("#2C6A74", 3))
    b.window("front", y, -10.4, 21.6, 6.4, 8, 0, bars=(2, 2))
    # the wheel turns before the front
    c = np.array([11., y - 5, 21]); R = 18.5; o = wood("#D9984F", 3); rim = plain("#C9843F", .06, .12); th = np.linspace(0, math.tau, 13)[:-1] + .13; P = lambda t, r, q: c + [r * math.cos(t), q, r * math.sin(t)]
    ring = np.linspace(0, math.tau, 73)
    def hoop(q):
        for t, t2 in zip(ring, ring[1:]): b.solid([P(t, R - 3.4, q), P(t2, R - 3.4, q), P(t2, R, q), P(t, R, q)], (0, -1.6, 0), rim, edge=0, casts=False)
    hoop(4.5)
    for t in sorted(th, key=lambda t: -math.cos(t) * 0 + math.sin(t)): b.solid([P(t - .02, R - 4, 5), P(t - .02, R + 4, 5), P(t + .10, R + 4, 5), P(t + .10, R - 4, 5)], (0, -9, 0), o)
    for t in th[::2]: b.solid([P(t - .10, 3, -2), P(t - .055, R - 3, -2), P(t + .055, R - 3, -2), P(t + .10, 3, -2)], (0, -1.5, 0), o)
    hoop(-3.6); b.stops.append(np.array([P(t, R, 0) for t in ring[:-1:4]])); b.bar(c, c + [0, -7, 0], 4.4, metal("#4A525A", .5)); b.bar(c + [0, -7, 0], c + [0, -8, 0], 2, GOLD); return b


def food():
    b = Building(); wall = plaster("#F6EDDA"); b.turn(0, 4, [(21, 0), (21, 3)], stone(STONE), lid=stone(STONE)); b.turn(0, 4, [(18, 3), (15.5, 20), (13.2, 42)], wall, under=[(36, 41, .5)]); look = math.degrees(math.atan2(EYE[1], EYE[0]))
    b.turn(0, 4, [(15.5, 41), (15.5, 43)], wood(DARK, 4), lid=wood(DARK, 4)); b.turn(0, 4, [(14.6, 43), (12, 50), (7, 55), (.01, 57.5)], shingle("#9C5A36", "#7C4327", 3.8, 3.4), wrap=13)
    t = math.radians(-90); f = 4 - 17.6
    b.door("front", f + .6, 0, 3, 9, 15, 1., wood("#C8372B", 3), rim=1.5, out=1.6)
    # the counter with bread
    b.box(9, 29, f - 7, f + 4, 0, 11, wood("#A8703F", 4)); b.box(8, 30, f - 8, f + 4, 11, 12.6, wood("#D29A5C", 5)); [loaf(b, x, f - q, 12.6 + k, 3.6) for x, q, k in ((14, -2, 0), (21, -2, 0), (12.6, 3.6, 0), (19, 3.6, 0), (25.4, 3.6, 0), (17, 1, 3.2), (22.5, 1, 3.2))]

    # the sails
    c = np.array([0, 4 - 19., 47]); b.bar((0, 4, 47), c, 2.6, wood(DARK, 3)); w_ = wood("#8A5630", 2)
    for a in (28, 118, 208, 298):
        t = math.radians(a); u = np.array([math.cos(t), 0, math.sin(t)]); v = np.array([-math.sin(t), 0, math.cos(t)]); p = lambda i, j, o=0.: c + u * i + v * j + [0, o, 0]
        b.solid([p(9, 1), p(34, 1), p(34, 10), p(9, 8)], (0, -.7, 0), stripes("#FFFBF0", "#FBEBCB", 4.), end=stripes("#FFFBF0", "#FBEBCB", 4.)); b.bar(p(0, 0, -.8), p(36, 0, -.8), 1.5, w_, r2=1.1, m=10); b.bar(p(9, 8.4, -.8), p(34, 10.4, -.8), .8, w_, m=8)
        for i in (9, 17.4, 25.7, 34): b.bar(p(i, 0, -.8), p(i, 8 + i * .07, -.8), .7, w_, m=8)
    b.bar(c + [0, 1, 0], c + [0, -3.4, 0], 3.4, wood(DARK, 3)); b.ball(c + [0, -3.6, 0], 2.4, GOLD); return b


def bank():
    b = Building(); st = stone("#E8DCC2", "#B7A584", 11, 6); m = plain("#EFE5CF", .08); w = 27; d = 14; y = -d
    for i in range(3): b.box(-w - 5 + 2 * i, w + 5 - 2 * i, y - 7 + 2.2 * i, d + 1, 2.4 * i, 2.4 * i + 2.4, plain("#DCCDB0"))
    z = 7.2; b.box(-w + 1, w - 1, y + 5, d, z, 40, st)
    # the steel door
    c = (0, y + 5, 22.4)
    b.bar((0, y + 5, c[2]), (0, y + 3.4, c[2]), 11.4, metal("#5A646E", .6), m=60); b.bar((0, y + 3.4, c[2]), (0, y + 1.4, c[2]), 9.8, STEEL, m=60); b.bar((0, y + 1.4, c[2]), (0, y + .6, c[2]), 7, metal("#8794A0"), m=60)
    for k in range(3): t = math.pi / 3 * k + .3; b.bar((-6 * math.cos(t), y - .6, c[2] - 6 * math.sin(t)), (6 * math.cos(t), y - .6, c[2] + 6 * math.sin(t)), .8, GOLD, m=12)
    b.bar((0, y + .4, c[2]), (0, y - 1.6, c[2]), 2.2, GOLD)
    for x in (-w + 3.4, -14.8, 14.8, w - 3.4):
        b.box(x - 4.1, x + 4.1, y - 3.8, y + 3.8, z, z + 2, m); b.turn(x, y + .2, [(3.7, z + 2), (3.6, z + 12), (3.1, z + 29)], flutes("#F1E8D4"), m=40, under=[(z + 24, z + 29, .4)]); b.box(x - 4.1, x + 4.1, y - 3.8, y + 3.8, z + 29, z + 32, m)
    b.box(-w - 1, w + 1, y - 4.4, d, 39.2, 45, m); b.box(-w - 2.6, w + 2.6, y - 6, d + 1, 45, 46.8, m)
    b.gable(-w - 1, w + 1, y - 4, d, 46.8, 15, copper("#5FA893", w=5), stone("#EFE5CF", "#CDBFA0", 60, 60), along="y", over=2, thick=2, trim=m); b.bar((0, y - 4, 52.6), (0, y - 5.4, 52.6), 4, GOLD, m=40); b.bar((0, y - 5.4, 52.6), (0, y - 5.9, 52.6), 2.9, metal("#F0C15C"), m=40); return b


def flutes(c):
    def m(u, v): return flat(c, u) * (1 + .05 * cloudy(u, v, 2, 1))[..., None], .28 * np.abs(np.sin(u * 2.4)), .06, 0
    return m


THINGS = {f.__name__: f for f in (phone, messages, mail, camera, photos, calendar, music, browser, weather, settings, food, bank)}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().paint(px)


STYLE = dict(name="A Little Town", has=JOBS, draw=draw, halo=.95)
