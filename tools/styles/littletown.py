"""A Little Town: every app has the building of its trade, told by roof and outline. Drawn with masonry.py. Needs numpy and Pillow."""
import math, pathlib, sys
sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1]), str(pathlib.Path(__file__).resolve().parent)]
import numpy as np
from masonry import *

CREAM, WHITE, RED, GREEN, TEAL, SKY, SUN, OAK, DARK, IRON, BRASS, STONE = "#EBD9B8", "#F6EFE1", "#C23B2C", "#2F7350", "#2F8583", "#6FAFCB", "#F0B23C", "#A8703F", "#5A3826", "#3C444C", "#E2AC43", "#D9CBB0"
TILE = shingle("#C9553A", "#A83F2E"); SLATE = shingle("#5F7486", "#4A5C70"); PATINA = copper(); GOLD = metal(BRASS); STEEL = metal("#A9B4BC"); BLACK = metal("#30343C", .5)
LOOK = math.atan2(EYE[1], EYE[0]); trim = plain(WHITE); dark = plain("#3A2A26", .02)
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
    f = -r; tel = plain("#CF3A2C", .35); black = plain("#2B2A30", .5); b.solid([(-13, f - 4, 8), (13, f - 4, 8), (10.4, f - 4, 38), (-10.4, f - 4, 38)], (0, 5, 0), tel); b.bar((0, f - 3.9, 22), (0, f - 5.2, 22), 9.4, plain(WHITE, .3), m=40); b.bar((0, f - 5.1, 22), (0, f - 5.9, 22), 3.7, tel, m=30)
    for q in range(8): b.bar((6.6 * math.cos(q * .7 + .5), f - 5.1, 22 + 6.6 * math.sin(q * .7 + .5)), (6.6 * math.cos(q * .7 + .5), f - 5.3, 22 + 6.6 * math.sin(q * .7 + .5)), 1.2, black, m=10, casts=False)
    b.bar((-18, f - 7, 42.5), (18, f - 7, 42.5), 3.5, black); [b.bar((x, f - 7, 45.4), (x, f - 7, 34.6), 5.4, black, r2=6.6) for x in (-18, 18)]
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
    bird(b, 27, -19, 44, 1.4); L = lambda p, q, o=0: (p, -26 - o, q); b.bar((16.6, -19.8, 47), (17.8, -26.4, 39), .6, plain(RED), m=8, casts=False); b.solid([L(29, 38), L(8, 41), L(6, 26.6), L(27, 23.6)], (0, .8, 0), plain("#FFF6DE"), casts=False); b.path([L(29, 38, .1), L(17.4, 31, .1), L(8, 41, .1)], .55, plain("#C9AE86"), m=8, casts=False); b.bar(L(17.5, 32, .1), L(17.5, 32, 1.2), 3.1, plain(RED, .3), casts=False); return b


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
    b = Building(); n = 8; R = 25; t = [LOOK + math.radians(45 * i) for i in range(n)]
    b.sides(0, 0, n, R + 3, R + 3, 0, 3, stone(STONE), math.degrees(LOOK)); b.face([((R + 3) * math.cos(q), (R + 3) * math.sin(q), 3) for q in t], stone(STONE)); b.sides(0, 0, n, R, R, 3, 11, wood(WHITE, 5), math.degrees(LOOK)); b.face([(R * 1.05 * math.cos(q), R * 1.05 * math.sin(q), 11) for q in t], wood("#C08A54", 4))
    P = lambda q, r, z: (r * math.cos(q), r * math.sin(q), z); posts = sorted(t, key=lambda q: np.array(P(q, 1, 0)) @ EYE); pm = plain(WHITE, .15)
    back = [q for i, q in enumerate(t) if i % 2 == 1 and np.array(P(q, 1, 0)) @ EYE < 0]; front = [q for i, q in enumerate(t) if i % 2 == 1 and np.array(P(q, 1, 0)) @ EYE >= 0]
    for q in back: b.bar(P(q, R - 1.6, 11), P(q, R - 1.6, 42), 1.3, pm)
    drum(b, 0, 0, 11)
    for q in front: b.bar(P(q, R - 1.6, 11), P(q, R - 1.6, 42), 1.3, pm)
    b.sides(0, 0, n, R + 1, R + 1, 40, 45, plain(TEAL, .1), math.degrees(LOOK)); b.sides(0, 0, n, R + 4, R + 4, 45, 46.6, trim, math.degrees(LOOK))
    prof = [(R + 4, 46.6), (R - 4, 51), (14, 56), (9, 62), (7, 67)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): b.sides(0, 0, n, r0, r1, z0, z1, [copper("#5FB39F", w=5), copper("#4F9F8D", w=5)] * 4, math.degrees(LOOK))
    b.sides(0, 0, n, 7, 7, 67, 69, trim, math.degrees(LOOK)); dome(b, 0, 0, 69, 6.6, 7, copper()); b.ball((0, 0, 78), 2, GOLD); return b


def drum(b, x, y, z, r=17.5, h=19):
    b.turn(x, y, [(r, z), (r, z + h)], stripes("#F2553F", "#F6644C", 200, .3)); [b.turn(x, y, [(r + .8, z + q), (r + .8, z + q + 3)], plain("#FFD15A", .4), lid=plain("#FFD15A", .4) if q else None) for q in (0, h - 2.4)]; b.round(x, y, z + h + .7, r - .8, plain("#FFFDF2", .1, .02), shade=False)
    f = lambda a, k: (x + (r + .4) * math.cos(a), y + (r + .4) * math.sin(a), z + k)
    for i in range(8):
        p = math.radians(i * 45 + 8)
        for u, v in ((p, p + .39), (p + .785, p + .39)):
            if np.array([math.cos(u), math.sin(u), 0]) @ EYE > .1: b.bar(f(u, 3), f(v, h - 2.6), .95, plain("#FFFDF2"), m=8, casts=False)
    b.bar((x - 12, y - 6, z + h + 1.6), (x + 9, y + 3, z + h + 4), 1.1, wood(OAK), casts=False); b.ball((x + 9, y + 3, z + h + 4), 2, wood(OAK), casts=False)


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


# ---- Small helpers for the rest of the town
def around(a, r, z, x=0, y=0): return np.array([x + r * math.cos(a), y + r * math.sin(a), z])


def belt(b, x0, x1, y0, y1, z, h, mat, out=.8):
    """A ledge around a house, on the two sides one sees."""
    b.box(x0 - out, x0, y0 - out, y1, z, z + h, mat); b.box(x0 - out, x1 + out, y0 - out, y0, z, z + h, mat)


def leaf(b, x, y, z, r, c="#5C9A48"): [b.ball((x + dx * r, y + dy * r, z + dz * r), r * k, grass(c)) for dx, dy, dz, k in ((.6, .5, .3, .7), (-.5, .3, .2, .7), (0, 0, .75, .75), (.45, -.35, .1, .65), (-.3, -.45, .05, .7))]


def crate(b, x0, x1, y0, y1, z, h, color, r=2.3, n=3):
    """A wooden crate heaped with fruit."""
    b.box(x0, x1, y0, y1, z, z + h, wood("#C08A50", 4, across=True)); w = (x1 - x0) / n; d = y1 - y0
    for j in (1, 0):
        for i in range(n): b.ball((x0 + w * (i + .5), y0 + d * (.28 + .44 * j), z + h + r * .35), r, plain(color, .35, .05))
    for i in range(n - 1): b.ball((x0 + w * (i + 1), y0 + d * .5, z + h + r * 1.4), r, plain(color, .35, .05))


def dial(b, side, k, c, z, r, face="#FFF9EA", hours=12):
    b.disc(side, k, c, z, r + 1.4, 1.2, GOLD); b.disc(side, k - 1.2, c, z, r, .3, plain(face, .1, .02)); g = 1 if side == "front" else -1; ink = plain("#2B2A30", .2); P = lambda a, q, o=1.8: b.on(side, k, c + g * q * math.sin(a), z + q * math.cos(a), o)
    for i in range(hours): a = math.tau * i / hours; b.bar(P(a, r * .80), P(a, r * .93), .42 if i % 3 else .7, ink, m=6, casts=False)
    b.bar(P(-1.05, -.1 * r, 2), P(-1.05, r * .52, 2), .85, ink, m=8, casts=False); b.bar(P(1.05, -.1 * r, 2.4), P(1.05, r * .74, 2.4), .6, ink, m=8, casts=False); b.disc(side, k - 2, c, z, 1.3, 1, GOLD, m=16)


def auto(b, x, y, z, color, s=1.):
    """A small round car that comes toward us."""
    P = lambda px, py, pz: (x + px * s, y + py * s, z + pz * s); m = plain(color, .5, .02); g = pane(z + 9 * s, z + 17 * s, cold=.9); w = 8.2; black = plain("#26272C", .2)
    for q in (-w + .6, w - .6):
        for r_ in (12, -8): b.bar(P(q - 1.6, r_, 3.4), P(q + 1.6, r_, 3.4), 3.4 * s, black, m=24)
    body = [(-14, 3), (18, 3), (18, 9), (14, 10.5), (-7, 10.5), (-13.4, 9)]; b.solid([P(-w, a, c) for a, c in body], (2 * w * s, 0, 0), m)
    top = [(-6.6, 10.5), (13.6, 10.5), (11, 17.4), (-2.6, 17.4)]; b.solid([P(-w + 1.2, a, c) for a, c in top], ((2 * w - 2.4) * s, 0, 0), m)
    b.face([P(-w + 1.1, a, c) for a, c in ((11.6, 11.2), (-4.6, 11.2), (-1.8, 16.4), (10, 16.4))], g, casts=False, edge=0); u = [(-6.8, 11.2), (-2.9, 16.6)]; b.face([P(-w + 2.4, u[0][0], u[0][1]), P(w - 2.4, u[0][0], u[0][1]), P(w - 3, u[1][0], u[1][1]), P(-w + 3, u[1][0], u[1][1])], g, casts=False, edge=0)
    b.box(*[q for a, c in zip((x, y, z), ((-w - .6, w + .6), (-15.4, -13.6), (2.2, 4.4))) for q in (a + c[0] * s, a + c[1] * s)], STEEL)
    for q in (-5.6, 5.6): b.bar(P(q, -13.4, 7.2), P(q, -15, 7.2), 2.1 * s, plain("#FFF0B0", .5, 0, .5), m=20)


def fence(b, x0, x1, y, h, n, mat=None, z=0):
    for q in (.3, .72): b.box(x0, x1, y, y + .8, z + h * q, z + h * q + 1.2, mat or trim)
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; b.solid([(x - 1.2, y - .1, z), (x + 1.2, y - .1, z), (x + 1.2, y - .1, z + h), (x, y - .1, z + h + 1.6), (x - 1.2, y - .1, z + h)], (0, -.8, 0), mat or trim, end=mat or trim)


def curved(b, x, y, z, w, d, h, roof, lift=2.5, n=5, inx=.55, iny=.9, edge_=None):
    """A wide roof that swings outward at its foot."""
    k = lambda t: 1 - (1 - (1 - t) ** 1.9); prof = [(1 - t, h * t ** 1.55) for t in np.linspace(0, 1, n + 1)]
    b.box(x - w, x + w, y - d, y + d, z - 1.4, z, edge_ or wood(DARK, 4))
    for (a, za), (c, zc) in zip(prof, prof[1:]):
        A = (w * (1 - inx * (1 - a)), d * (1 - iny * (1 - a))); B = (w * (1 - inx * (1 - c)), d * (1 - iny * (1 - c))); f = lambda s, g, q, zz: (x + s * q[0], y + g * q[1], z + zz)
        for u, v in (((1, 1), (-1, 1)), ((1, -1), (1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, -1))): b.face([f(*u, A, za), f(*v, A, za), f(*v, B, zc), f(*u, B, zc)], roof, edge=.3)
    b.box(x - w * (1 - inx) - 1, x + w * (1 - inx) + 1, y - d * (1 - iny) - .8, y + d * (1 - iny) + .8, z + h - .6, z + h + 1.8, edge_ or wood(DARK, 4))


# ---- Maps to travel
def maps():
    b = Building(); w_ = wood("#D29A54", 3); rail = plain("#B97C3C"); green = shingle("#5E9A55", "#457D44", 4.2, 3.6); f = lambda z: 16 - 6 * z / 52
    b.turn(0, 0, [(26, 0), (25, 2)], grass(), lid=grass()); leg = lambda sx, sy: b.bar((sx * f(0), sy * f(0), 1), (sx * f(52), sy * f(52), 52), 1.7, w_)
    leg(1, 1); leg(-1, 1); leg(1, -1)
    for z in (17, 34):
        q = f(z); b.box(-q, q, -q, q, z, z + 1.6, w_)
    for i, (z0, z1) in enumerate(((2, 17), (18.6, 34), (35.6, 51))):                              # one flight on each floor, turned each time
        q = f(z0) - 1; x0, x1 = (-q, q) if i % 2 == 0 else (q, -q); y = -f(z0) + 1; n = 7
        b.solid([(x0, y, z0), (x1, y, z1), (x1, y, z1 + 1.8), (x0, y, z0 + 1.8)], (0, 1, 0), rail)
        for k in range(n): t = (k + .5) / n; x = x0 + (x1 - x0) * t; z = z0 + (z1 - z0) * t; b.box(x - 1.5, x + 1.5, y - 4.4, y, z + .6, z + 1.8, w_)
        b.solid([(x0, y - 4.4, z0), (x1, y - 4.4, z1), (x1, y - 4.4, z1 + 1.8), (x0, y - 4.4, z0 + 1.8)], (0, -.8, 0), rail, end=rail); b.bar((x0, y - 5, z0 + 7), (x1, y - 5, z1 + 6), .6, plain(WHITE), m=8)
    leg(-1, -1); z = 52; b.box(-15, 15, -15, 15, z, z + 2.4, w_)
    for x, y in ((12, 12), (-12, 12), (12, -12)): b.box(x - 1, x + 1, y - 1, y + 1, z + 2.4, z + 18, rail)
    b.box(-4, 4, -4, 4, z + 2.4, z + 9, wood("#8A5A34", 3)); b.bar((-3, -4, z + 13), (-13, -17, z + 17), 1.9, GOLD, r2=2.6)
    for q in (z + 5.6, z + 8.4): b.box(-14, 14, -14.6, -13.4, q, q + 1.3, plain(WHITE)); b.box(-14.6, -13.4, -14, 14, q, q + 1.3, plain(WHITE))
    b.box(-13, -11, -13, -11, z + 2.4, z + 18, rail); b.hip(-13, 13, -13, 13, z + 18, 11, green, 15, 15, over=3); return b


def clock():
    b = Building(); wall = plaster("#E9A93C"); w = 12.5; wh = plain("#FBF0DA"); blue = shingle("#4A78B8", "#3A629C", 3.8, 3.4); y = -w
    b.box(-w - 4, w + 4, y - 4, w + 4, 0, 3, stone(STONE)); b.box(-w - 1.4, w + 1.4, y - 1.4, w + 1.4, 3, 9, wh); b.box(-w, w, y, w, 9, 58, wall)
    for x, q in ((-w - .6, y - .6), (w - 2.4, y - .6), (-w - .6, w - 2.4)): b.box(x, x + 3, q, q + 3, 9, 58, wh)
    belt(b, -w, w, y, w, 31, 2.4, wh, 1.2); b.door("front", y, 0, 3, 9, 16, 1., wood("#2C6A74", 3), out=2); b.window("left", -w, 0, 15, 6, 11, 1., bars=(2, 2)); dial(b, "left", -w, 0, 45.6, 9.2); dial(b, "front", y, 0, 45.6, 9.2)
    b.box(-w - 3, w + 3, y - 3, w + 3, 58, 61, wh); b.hip(-w, w, y, w, 61, 12, blue, 9, 9, over=1.6, top=blue); b.box(-5.4, 5.4, -5.4, 5.4, 74, 77, wh); b.hip(-5, 5, -5, 5, 77, 8, blue, 6, 6, over=1.2); b.ball((0, 0, 87), 1.8, GOLD); return b


def video():
    b = Building(); wall = plaster("#5B4B9A"); deep = plaster("#46397F"); w = 25; d = 13; y = -d; bulb = plain("#FFF2B8", .4, 0, .7)
    b.box(-w, w, y, d, 0, 38, wall, top=plain("#3A3560")); b.box(-w - 1, w + 1, y - 1, d + 1, 36, 38.6, GOLD, top=plain("#3A3560")); b.box(-15, 15, y - 2, d, 0, 48, wall, top=plain("#3A3560")); b.box(-9.6, 9.6, y - 4, d - 2, 0, 57, deep, top=plain("#3A3560"))
    for x in (-14, 14): b.box(x - 1.2, x + 1.2, y - 4, y, 20, 52, GOLD)
    b.box(-10.6, 10.6, y - 5, d - 1, 56, 58.6, GOLD, top=plain("#5B4B9A"))
    f = y - 4; c = 41; b.disc("front", f, 0, c, 12, 1.4, GOLD); b.disc("front", f - 1.4, 0, c, 10.4, .6, plain("#E9EDF0", .5))                       # a round window like a reel
    for k in range(5): a = math.tau * k / 5 + .3; b.disc("front", f - 2, 6.1 * math.sin(a), c + 6.1 * math.cos(a), 2.6, .2, plain("#2A2448"), m=24, casts=False)
    b.disc("front", f - 2, 0, c, 1.6, .3, plain("#2A2448"), m=16, casts=False)
    b.box(-17, 17, f - .4, f + 2, 0, 18, pane(0, 22, bars=(0, 0, 5.7, 40), frame="#C23B2C", width=1.1), left=deep); [b.box(x - 5.5, x + 5.5, y - .8, y, 5, 19, GOLD) for x in ()]
    z = 19; m = [(-22, f + 3), (-19, f - 7), (-9, f - 11), (9, f - 11), (19, f - 7), (22, f + 3)]; b.solid([(*q, z) for q in m], (0, 0, 7.4), plain("#D8402F", .2), side=plain("#FFF9EA", .1, .02), end=plain("#D8402F", .2))
    for (x0, y0), (x1, y1) in zip(m, m[1:]):
        for q in np.arange(.5, max(2, round(math.hypot(x1 - x0, y1 - y0) / 3.6))) / max(2, round(math.hypot(x1 - x0, y1 - y0) / 3.6)):
            for h in (.6, 6.6): b.ball((x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, z + h), 1.15, bulb, casts=False)
    return b


def files():
    b = Building(); wall = brick("#A65A3A", "#D9BE9C"); w = 15; d = 14; y = -d; g = wood("#3E8A5C", 3.2); wh = plain("#FBF0DA")
    b.box(-w - 1, w + 1, y - 1, d + 1, 0, 3, stone(STONE)); b.box(-w, w, y, d, 3, 48, wall); b.gable(-w, w, y, d, 48, 14, shingle("#8A4A78", "#6F3A62"), wall, along="y", over=2)
    for z in (17.4, 32.6): belt(b, -w, w, y, d, z, 1.4, wh)
    for k, z in enumerate((4, 20, 35)):
        b.slab("front", y, b.hole("front", 0, 0, z, 13, 11.6, .5, 1.3), .7, wh, casts=False)
        if k == 1:
            b.face([b.on("front", y, a, c, .75) for a, c in b.hole("front", 0, 0, z, 13, 11.6, .5)], pane(z, z + 12), inset=2, edge=0, casts=False)
            for i, c in enumerate(("#E8553E", "#F2C04A", "#4FA3B5", "#66AE6E")): b.box(-6 + 3 * i, -3.3 + 3 * i, y - 2.4, y - .8, z, z + 7.4 + (i % 2), plain(c)); b.box(-5.4 + 3 * i, -3.9 + 3 * i, y - 2.7, y - 2.4, z + 3.6, z + 5.6, plain(WHITE), casts=False)
            for q in (-1, 1): b.solid([(q * 6.7, y - .9, z), (q * 6.7, y - .9, z + 9), (q * 11.6, y - 6, z + 9), (q * 11.6, y - 6, z)], (q * -.3, -.7, 0), g, end=g)
        else: b.slab("front", y, b.hole("front", 0, 0, z, 13, 11.6, .5), 1.4, g, casts=False); b.box(-.4, .4, y - 1.7, y - 1.4, z, z + 11.4, dark, casts=False)
    for z in (8, 23, 38): b.window("left", -w, 0, z, 8, 8, .5, bars=(2, 2), rim=1)
    b.box(-1.3, 1.3, y - 13, y + 1, 54, 56.6, wood(DARK, 3)); b.bar((-1.1, y - 11, 53), (1.1, y - 11, 53), 2.6, BLACK); b.bar((0, y - 12, 52), (0, y - 12, 49), .5, plain("#E9D9B0"), m=8); b.box(-5, 5, y - 17, y - 8, 41, 47.6, wood("#D29A54", 3.4)); b.path([(-5, y - 17.2, 47.6), (0, y - 12, 51), (5, y - 17.2, 47.6)], .45, plain("#E9D9B0"), m=8)
    for i in range(3): b.box(-3.4 + 2.4 * i, -1.6 + 2.4 * i, y - 15, y - 9, 47.6, 50 - i % 2, plain(WHITE))
    return b


def store():
    b = Building(); iron = plain("#2C7A63", .2); glass = pane(0, 30, cold=.75, bars=(0, 0, 4.6, 7), frame="#2C7A63", width=.9); d = 15; y = -d; r = 10; z = 22
    b.box(-31, 31, y - 2, d + 1, 0, 2, stone(STONE)); stalls = (("#E8553E", "#F2C04A"), ("#66AE6E", "#F08A3C"), ("#F2C04A", "#B9483A"))
    for i in (2, 1, 0):
        x = -20 + 20 * i; b.face([(x - r, d - 6, 2), (x + r, d - 6, 2), (x + r, d - 6, z), (x - r, d - 6, z)], pane(2, 24), casts=False, inset=2)
        if i == 0: b.face([(x - r, d, 2), (x - r, y, 2), (x - r, y, z), (x - r, d, z)], pane(2, 24, bars=(0, 2, 7.5, 40), frame="#2C7A63", width=1.4))
        crate(b, x - 7.4, x + 7.4, y + 1, y + 7, 2, 5.4, stalls[i][0], 2.4); b.solid([(x - 9, y - 1.4, z - 2.6), (x + 9, y - 1.4, z - 2.6), (x + 9, y + 6, z + 1), (x - 9, y + 6, z + 1)], (0, 0, .7), stripes(stalls[i][1], WHITE, 3), end=stripes(stalls[i][1], WHITE, 3))
        for q in ((x + r,) if i < 2 else (x + r,)): b.bar((q, y, 2), (q, y, z), 1.3, iron)
        b.vault(x, y, d, z, r, glass, high=14); a = [(x + r * math.cos(t), z + 14 * math.sin(t)) for t in np.linspace(0, math.pi, 28)]; e = [(x + (r - 2) * math.cos(t), z + 12 * math.sin(t)) for t in np.linspace(math.pi, 0, 28)]
        b.face([(p, y - .1, q) for p, q in a], pane(z, z + 15, bars=(x, z, 5, 30), frame="#2C7A63", width=1.), casts=False, inset=1); b.solid([(p, y - .2, q) for p, q in a + e], (0, -1.6, 0), iron, end=iron); b.box(x - r, x + r, y - 1.8, y, z - 1, z + 1, iron); b.ball((x, y - 1, z + 16), 1.7, GOLD)
    b.bar((-30, y, 2), (-30, y, z), 1.3, iron); return b


def notes():
    b = Building(); wall = wood("#4E86C4", 3.6, across=True); w = 20; d = 12; y = -d
    b.box(-w - 4, w + 4, y - 11, d + 1, 0, 2, grass()); b.box(-w, w, y, d, 2, 25, wall); b.gable(-w, w, y, d, 25, 15, shingle("#F0BE4C", "#D99C34", 4, 3.6), wall, along="x", over=3); b.box(9, 15, 0, 6, 32, 46, brick()); b.box(8, 16, -1, 7, 46, 48, trim)
    b.window("front", y, -3.6, 8, 25, 13, 0, bars=None, rim=1.6, inset=2.4); f = y - 1.1; b.box(-16, 8.6, f - 2.4, f, 7.4, 9, wood("#A8703F", 6))                 # the desk stands at the window
    b.solid([(-11, f - .4, 9), (3, f - .4, 9), (4, f - .2, 19.4), (-10, f - .2, 19.4)], (0, -.5, 0), plain("#FFFDF4", .05, .02), casts=False); [b.box(-8.4 + .1 * i, (0, 1, -2, -4)[i], f - 1.1, f - .9, 17 - 2.3 * i, 17.8 - 2.3 * i, plain("#6C7C94"), casts=False) for i in range(4)]
    b.bar((1, f - 1.6, 10), (7, f - 1.8, 19), 1.05, plain("#E8553E", .2), m=12, casts=False); b.bar((1, f - 1.6, 10), (.2, f - 1.6, 8.9), 1.05, plain("#F3D9A8"), r2=.1, m=12, casts=False); b.door("front", y, 14.6, 2, 7.4, 16, .5, wood("#C8452F", 3)); b.window("left", -w, 0, 9, 9, 10, 0, bars=(2, 2))
    for i, c in enumerate(("#E8553E", "#F2C04A", "#66AE6E", "#8A5FB0", "#F08A3C", "#4FA3B5", "#E8553E")):                                                      # a fence of pencils
        x = -21 + 4.4 * i; q = y - 9; b.bar((x, q, 2), (x, q, 9 + i % 2), 1.6, plain(c, .2), m=16); b.bar((x, q, 9 + i % 2), (x, q, 12.4 + i % 2), 1.6, plain("#F3D9A8"), r2=.5, m=16); b.bar((x, q, 12 + i % 2), (x, q, 13.4 + i % 2), .7, plain(c), r2=.05, m=10)
    return b


def calculator():
    b = Building(); wall = plaster("#E07B4A"); w = 23; d = 12; y = -d; wh = plain("#FBF0DA"); b.box(-w - 2, w + 2, y - 8, d + 1, 0, 3, stone(STONE)); b.box(-w, w, y, d, 3, 40, wall); b.box(-w - 1.4, w + 1.4, y - 1.4, d + 1.4, 38, 41, wh); b.hip(-w, w, y, d, 41, 13, shingle("#4E5F8E", "#3E4C76"), 12, 11, over=2.4); b.ball((0, 0, 57), 1.8, GOLD)
    b.door("front", y, 0, 3, 34, 31, .5, dark, frame="#FBF0DA", rim=2, out=1.2, inset=4); b.window("left", -w, 0, 14, 9, 13, .5, bars=(2, 2), sill=WHITE); f = y - 5
    b.bar((0, f, 3), (0, f, 30), 1.7, GOLD, r2=1.3); b.turn(0, f, [(6, 3), (5, 5), (2, 6.4)], GOLD); b.ball((0, f, 31), 2.4, GOLD); t = .10
    for s in (1, -1):
        e = (s * 12.6, f, 28 - s * 1.7); b.bar((0, f, 28), e, 1.3, GOLD, r2=.9); q = 12 - s * 1.7
        for a in (.5, 2.6, 4.7): b.bar(e, (e[0] + 6.6 * math.cos(a), f + 6.6 * math.sin(a), q), .3, GOLD, m=6, casts=False)
        b.turn(e[0], f, [(2.6, q - 2.6), (6, q - 1.4), (7.4, q + .4)], GOLD, lid=metal("#B9832C", .3))
        if s > 0: b.turn(e[0], f, [(3.8, q + .4), (3.8, q + 5)], BLACK, lid=STEEL); b.turn(e[0], f, [(1.4, q + 5), (1.8, q + 7)], BLACK, lid=STEEL)
        else: [b.ball((e[0] + a, f + c, q + 2.2 + h), 2.5, plain("#E8402F", .4)) for a, c, h in ((2.4, 1.6, 0), (-2.4, 1.6, 0), (0, -2, 0), (0, .4, 3.4))]
    return b


def games():
    b = Building(); H = 54; rad = lambda z: 14 - 5 * z / H; slide = plain("#FFC93A", .4, .02); lip = plain("#F08A2C", .3, .02)
    def stripe(u, v): a = u / 14; k = step(-.02, .02, np.sin(a * 6) * .3); return mix(flat("#FFF6E2", u), flat("#8A63C4", u), k) * (1 + .06 * cloudy(u, v, 2, 1))[..., None], .1 * cloudy(u, v, 2, 2), .1, 0
    b.turn(0, 0, [(27, 0), (26, 2.4)], grass(), lid=grass()); n = 78; seg = []
    for i in range(n):
        a0, a1 = (LOOK - .25 + math.tau * 2.35 * q / n for q in (i, i + 1.06)); z0, z1 = (4 + 42 * q / n for q in (i, i + 1.06)); seg.append((math.cos((a0 + a1) / 2 - LOOK), a0, a1, z0, z1))
    def put(s):
        _, a0, a1, z0, z1 = s; r0, r1 = rad(z0) - .6, rad(z0) + 9; P = lambda a, r, z: around(a, r, z); b.solid([P(a0, r0, z0), P(a0, r1, z0), P(a1, r1, z1), P(a1, r0, z1)], (0, 0, 1.4), slide, side=lip, end=slide, edge=0, shade=False); b.solid([P(a0, r1, z0 - .8), P(a0, r1 + 1, z0 - .8), P(a1, r1 + 1, z1 - .8), P(a1, r1, z1 - .8)], (0, 0, 4), lip, end=lip, edge=0, casts=False, shade=False)
    for s in sorted([s for s in seg if s[0] < 0], key=lambda s: s[0]): put(s)
    b.turn(0, 0, [(14, 2.4), (rad(H), H)], stripe)
    t = LOOK - .75; o = around(t, 1, 0)
    for s in sorted([s for s in seg if s[0] >= 0], key=lambda s: s[3]): put(s)
    b.turn(0, 0, [(14, H), (14, H + 2)], wood("#C08A50", 4), lid=wood("#C08A50", 4)); [b.bar(around(LOOK + a, 9.5, H + 2), around(LOOK + a, 9.5, H + 13), 1, trim) for a in (3.1, 2.1, -2.1)]; b.turn(0, 0, [(6.5, H + 2), (6.5, H + 13)], pane(H, H + 14)); [b.bar(around(LOOK + a, 10, H + 2), around(LOOK + a, 10, H + 13), 1, trim) for a in (1.1, .1, -1.1)]
    b.turn(0, 0, [(14.5, H + 12.6), (14.5, H + 13.6), (6, H + 20), (.01, H + 29)], stripes("#E8503C", "#F2705A", 5), wrap=14); b.bar((0, 0, H + 28), (0, 0, H + 38), .6, trim); b.solid([(0, 0, H + 38), (0, 0, H + 31), (13, 0, H + 34.5)], (0, -.5, 0), plain("#FFC93A"), end=plain("#FFC93A")); return b


def health():
    b = Building(); m = plain("#FDF8EC", .15, .03); R = 21; n = 8; ps = [LOOK + math.radians(22.5 + 45 * i) for i in range(n)]; ps.sort(key=lambda a: math.cos(a - LOOK))
    b.turn(0, 0, [(29, 0), (29, 2.6)], plain("#DCEBE2"), lid=plain("#E7F1EA")); b.turn(0, 0, [(26, 2.6), (26, 5.2)], plain("#E6F1EA"), lid=stone("#CFE3D8", "#9DBDB0", 9, 9))
    col = lambda a: (b.turn(*around(a, R, 0)[:2], [(3, 5.2), (3, 7)], m, m=30), b.turn(*around(a, R, 0)[:2], [(2.2, 7), (1.9, 33)], m, m=30), b.turn(*around(a, R, 0)[:2], [(2, 33), (3, 35.4)], m, m=30))
    for a in ps[:4]: col(a)
    water = plain("#58C3DC", .7, .10, .15); b.turn(0, 0, [(12, 5.2), (13, 11)], plain("#3FA68C", .3), lid=water); b.turn(0, 0, [(13.6, 11), (13.6, 12.4)], m); b.round(0, 0, 11.6, 12, water, casts=False); b.turn(0, 0, [(2.4, 11), (1.8, 19), (6.6, 22)], plain("#3FA68C", .3), lid=water)
    for a in np.arange(7) * math.tau / 7: b.path([around(a, 7 * q, 22 + 9 * q - 20 * q * q) for q in np.linspace(.0, .98, 7)], .75, plain("#C9F1F8", .8, .02, .3), m=8, casts=False)
    b.bar((0, 0, 22), (0, 0, 28), 1.4, plain("#DDF7FB", .8, .02, .3), r2=.6, casts=False)
    for a in ps[4:]:
        if abs(math.sin(a - LOOK)) > .5: col(a)
    b.turn(0, 0, [(24.5, 35.4), (25.5, 40)], m, lid=m)
    def green(u, v): k = np.abs(u / 9.2 - np.round(u / 9.2)) * 9.2; e = step(1.0, .8, k); s = step(.55, .75, np.sin(u * .5 + v * .3)) * .22; return mix(mix(mix(flat("#8FE0A4", u), flat("#2FA06E", u), np.clip((v - 40) / 26, 0, 1)), np.ones(u.shape + (3,), F), s), flat("#FDF8EC", u), e), .5 * e, .7, .22 * (1 - e)
    dome(b, 0, 0, 40, 23.5, 18, green); b.turn(0, 0, [(4, 57.4), (4, 60)], m, lid=m); b.ball((0, 0, 62.4), 2.6, plain("#3FA68C", .6)); return b


def contacts():
    b = Building(); wall = plaster("#EE8FA0"); w = 17; d = 13; y = -d; wh = plain("#FFF6EA"); b.box(-w - 2, w + 2, y - 3, d + 1, 0, 3, stone(STONE)); b.box(-w, w, y, d, 3, 37, wall); b.hip(-w, w, y, d, 37, 15, shingle("#3E8F96", "#2F757C"), 13, 12, over=4); b.ball((0, 0, 55), 2, GOLD)
    b.window("front", y, 0, 17, 19, 16, .4, bars=None, rim=1.8, inset=2); f = y - 1.2                                                                           # the porter looks out
    b.solid([(-8, f, 17), (8, f, 17), (6.6, f, 21.4), (3, f, 23), (-3, f, 23), (-6.6, f, 21.4)], (0, -1.6, 0), plain("#2F5F9E"), end=plain("#2F5F9E"), casts=False); b.ball((0, f - 1.4, 26), 4.6, plain("#EDB48C", .1, .02), 1.05, casts=False)
    b.turn(0, f - 1.4, [(4.6, 29.4), (5.4, 32.4)], plain("#2F5F9E"), lid=plain("#2F5F9E"), m=40, casts=False); b.turn(0, f - 1.4, [(4.75, 29), (4.85, 30.2)], GOLD, m=40, casts=False); b.solid([(-4.4, f - 4.8, 29.2), (4.4, f - 4.8, 29.2), (3.2, f - 7.2, 29), (-3.2, f - 7.2, 29)], (0, 0, .7), BLACK, casts=False)
    for q in (-1.7, 1.7): b.ball((q, f - 5.9, 26), .85, plain("#33261E", .4), casts=False)
    b.path([(-1.6, f - 5.8, 23.8), (0, f - 6, 23.3), (1.6, f - 5.8, 23.8)], .3, plain("#A8443A"), m=6, casts=False); b.box(-11.6, 11.6, f - 4, f + 1, 15, 17, wood("#C08A50", 5))
    for i in range(4): x = -13.4 + 7 * i; b.box(x, x + 5.8, y - 1.6, y, 5, 12.4, (GOLD, STEEL)[i % 2]); b.box(x + 1.2, x + 4.6, y - 1.9, y - 1.6, 9.8, 10.7, dark, casts=False)
    b.door("left", -w, 0, 3, 10, 20, .5, wood("#2C6A74", 3)); b.bar((20, y - 7, 0), (20, y - 7, 13), 2.2, plain("#FFF6EA"))
    a = unit([.50, 0, 1]); o = np.array([20, y - 7, 11.]); [b.bar(o + a * 5.6 * i, o + a * 5.6 * (i + 1), 1.5, plain((RED, "#FFF6EA")[i % 2], .1), m=16) for i in range(7)]; b.ball(o, 2.8, plain(RED, .2)); return b


def wallet():
    b = Building(); reed = lambda c: (lambda u, v: (flat(c, u) * (1 + .08 * cloudy(u, v, 4, 2))[..., None], .75 * np.abs(np.sin(u * 1.55)), .75, 0)); gold, cop, sil = "#E9B23E", "#CF7A4A", "#B9C3CB"
    z = 0
    for i, (r, h, c, dx, dy) in enumerate(((25, 9, gold, 0, 0), (25, 9, sil, 1.6, -.8), (23.5, 9, gold, -1.2, .6), (23.5, 9, cop, 1.4, 1), (22, 9, gold, 0, 0))):
        m = metal(c, .6); b.turn(dx, dy, [(r - .9, z), (r, z + .9)], m); b.turn(dx, dy, [(r, z + .9), (r, z + h - .9)], reed(c)); b.turn(dx, dy, [(r, z + h - .9), (r - .9, z + h)], m, lid=m); z += h
    b.turn(0, 0, [(22 - 3.4, z), (22 - 3.8, z + .9)], metal(gold, .7)); b.round(0, 0, z + .9, 18.2, metal("#F2C658", .5)); s = [(13.5 if k % 2 == 0 else 6.2, math.tau * k / 10 + LOOK) for k in range(10)]; b.solid([around(a, r, z + .9) for r, a in s], (0, 0, 1.2), metal("#C8742E", .4), end=metal("#C8742E", .4))
    o = around(LOOK, 1, 0); q = np.array([-o[1], o[0], 0]); P = lambda p, h, e=0: o * (25.2 + e) + q * p + [0, 0, h]
    for grow, m, e in ((1.8, plain("#FFF6EA"), 1.4), (0, wood("#7A3B2C", 3), 1.8)): b.solid([P(p, h) for p, h in b.hole("front", 0, 0, 0, 11, 16.6, 1., grow)], o * e, m, end=m, casts=grow > 0)
    b.ball(P(3.4, 7, 2.2), .9, GOLD)
    for a in (-.80, .80):
        e = around(LOOK + a, 1, 0); g = np.array([-e[1], e[0], 0]); [b.solid([e * 23.4 + g * p + [0, 0, h] for p, h in b.hole("front", 0, 0, 20, 5, 11, 1., grow)], e * u, m, end=m, casts=False) for grow, m, u in ((1.2, plain("#FFF6EA"), 2.4), (0, pane(20, 31), 2.6))]
    return b


def shopping():
    b = Building(); wall = plaster("#A58BC8"); w = 21; d = 12; y = -d; wh = plain("#FFF6EA"); b.box(-w - 1, w + 1, y - 13, d + 1, 0, 2, stone(STONE)); b.box(-w, w, y, d, 2, 42, wall); b.box(-w - 1.4, w + 1.4, y - 1.4, d + 1.4, 40, 43, wh, top=plain("#8A7A96")); b.solid([(x, y - 1.4, z) for x, z in ((-11, 43), (11, 43), (11, 46), (7, 49.5), (0, 51), (-7, 49.5), (-11, 46))], (0, 3, 0), wall, side=wh, end=wall)
    b.window("front", y, -8, 5, 20, 19, 0, bars=(2, 1), frame="#3C7A4C"); b.door("front", y, 12.4, 2, 9.4, 22, 0, pane(2, 26, bars=(12.4, 2, 4.7, 40), frame="#3C7A4C"), frame="#3C7A4C")
    [b.window("front", y, x, 33.4, 6, 4.6, 0, bars=None, rim=1) for x in (-13, 0, 13)]; b.window("left", -w, 0, 12, 9, 14, 0, bars=(2, 2)); g = stripes("#3F9A5A", "#FFF9EA", 3.5)
    for x0, x1, c in ((9.4, 20.4, "#8A4FA0"), (-2, 8.6, "#F08A2C"), (-14, -3, "#E8402F")): crate(b, x0 - 4.6, x1 - 4.6, y - 12, y - 5, 2, 6, c, 2.5)
    b.solid([(-w - 1.5, y - 13, 24), (w + 1.5, y - 13, 24), (w + 1.5, y, 32), (-w - 1.5, y, 32)], (0, 0, .9), g, end=g)
    for i in range(13): x = -w - 1.5 + 3.46 * i; b.solid([(x, y - 13.1, 24.8), (x + 3.46, y - 13.1, 24.8), (x + 3.46, y - 13.1, 22), (x + 1.73, y - 13.1, 20.6), (x, y - 13.1, 22)], (0, -.5, 0), plain(("#FFF9EA", "#3F9A5A")[(math.floor(math.sin((x + 1.7) / 3.5 * math.pi) * 9) >= 0) * 1]), end=plain(("#FFF9EA", "#3F9A5A")[(math.sin((x + 1.73) / 3.5 * math.pi) >= 0) * 1]), casts=False)
    return b


def plane(b, x, y, z, s=1., c="#E8402F"):
    m = plain(c, .4, .02); w = plain("#FFF9EA", .3, .02); d = unit([-1, -.25, .12]); q = unit(np.cross(d, [0, 0, 1])); u = np.cross(q, d); o = np.array([x, y, z]); P = lambda a, e, h=0: o + (d * a + q * e + u * h) * s; k = dict(casts=False)
    b.solid([P(4, 0, .4), P(0, -17, 1.4), P(-3.4, -17, 1.4), P(-3.4, 0, .4)], u * .9 * s, w, end=w, **k); b.solid([P(-12, 0, 0), P(-13, -6, 0), P(-15.4, -6, 0), P(-15, 0, 0)], u * .8 * s, w, end=w, **k)
    b.bar(P(-15, 0, .4), P(2, 0), 1.5 * s, m, r2=3.4 * s, **k); b.bar(P(2, 0), P(8, 0), 3.4 * s, m, r2=2.7 * s, **k); b.ball(P(8, 0), 2.7 * s, w, **k); b.solid([P(-11, 0, 1), P(-15.6, 0, 1), P(-16.6, 0, 8), P(-13.6, 0, 8)], q * .9 * s, m, end=m, **k)
    b.solid([P(4, 0, -.6), P(0, 17, .4), P(-3.4, 17, .4), P(-3.4, 0, -.6)], u * .9 * s, w, end=w, **k); b.solid([P(-12, 0, 0), P(-13, 6, 0), P(-15.4, 6, 0), P(-15, 0, 0)], u * .8 * s, w, end=w, **k); b.ball(P(3.6, 0, 2.4), 2.1 * s, pane(0, 99, cold=.9), **k)


def flights():
    b = Building(); wh = plain("#EFF3F6", .15); z = 40; b.box(-15, 17, -9, 12, 0, 12, plaster("#F0A23C"), top=plain("#7C93A4")); b.window("front", -9, 9.6, 3, 8, 6, 0, bars=(2, 1)); b.window("left", -15, 1.5, 3, 12, 6, 0, bars=(3, 1)); b.box(-16, 18, -10, 13, 11, 13, trim, top=plain("#4FB3A8"))
    b.turn(-1, 0, [(7.6, 12), (6, z)], lambda u, v: (mix(flat("#2F6CC0", u), flat("#4A8EE0", u), step(-.1, .1, np.sin((v - 12) / 5.6 * math.pi))) * (1 + .05 * cloudy(u, v, 2, 1))[..., None], 0 * u, .15, 0)); b.turn(-1, 0, [(6, z), (15.5, z + 5), (15.5, z + 7)], wh)
    n = 10; b.sides(-1, 0, n, 15, 18.6, z + 7, z + 18, pane(z + 5, z + 22, warm="#BDEBF5", deep="#2F86B0"), 9); [b.bar(around(LOOK + a, 15, z + 7, -1), around(LOOK + a, 18.6, z + 18, -1), .8, wh, m=8) for a in np.arange(-3, 4) * math.tau / 10 + .16 if math.cos(a) > .05]
    b.turn(-1, 0, [(20.6, z + 18), (20.6, z + 21)], plain("#F0A23C", .2), lid=plain("#F0A23C", .2)); b.turn(-1, 0, [(9, z + 21), (8, z + 25)], wh, lid=wh); b.bar((-1, 0, z + 25), (-1, 0, z + 40), .9, wh); b.ball((-1, 0, z + 40), 2, plain("#E8402F", .5, 0, .4)); b.bar((-1, 0, z + 29), (5, -4, z + 33), .7, wh); b.turn(5, -4, [(1, z + 32), (4.4, z + 34.6)], wh, lid=wh, m=30)
    plane(b, 25, -20, 27, 1.35); return b


def travel():
    b = Building(); wall = wood("#C8402F", 3.6); w = 18; d = 18; y = -d; water = lambda u, v: (mix(flat("#3FA3C4", u), flat("#8FDCEB", u), step(.12, .3, cloudy(u * .5, v * 1.6, 2.6, 3) + .3 * cloudy(u, v * 2, 1.4, 5))), .35 * cloudy(u * .5, v * 1.6, 2.2, 3), .7, .05); wh = plain("#FFF9EA")
    b.turn(0, -10, [(35, 0), (35, 2)], water, lid=water); b.box(-w, w, y, d, 2, 27, wall); b.gable(-w, w, y, d, 27, 19, shingle("#4C5A66", "#3A4652"), wall, along="y", over=2.6, trim=wh); [b.box(x, x + 2.4, y - .5, y + 1, 2, 27, wh) for x in (-w - .4, w - 2)]; b.door("front", y, 0, 2, 24, 22, .35, dark, rim=2, out=.8, inset=4)
    b.window("front", y, 0, 31.6, 7, 7, 1., bars=(2, 2)); b.window("left", -w, 0, 11, 10, 10, 0, bars=(2, 2))
    hull = [(-7.4, y - 1), (7.4, y - 1), (7.4, y - 13), (5.6, y - 19), (0, y - 25), (-5.6, y - 19), (-7.4, y - 13)]; low = plain("#2F6FA8", .3); b.solid([(x * .86, (q + 15 + d) * .92 - 15 - d, 1.8) for x, q in hull], (0, 0, 3), plain("#E8402F", .3), side=plain("#E8402F", .3)); b.solid([(x, q, 4.8) for x, q in hull], (0, 0, 4.6), low, side=wh, end=wood("#C98F54", 2.6))
    b.solid([(x, q, 9.4) for x, q in hull] , (0, 0, .9), low, side=low, end=wood("#D9A566", 2.6)); b.box(-4.6, 4.6, y - 9.4, y - 2, 10, 15.6, wh, top=low); b.face([(-4, y - 9.5, 11.4), (4, y - 9.5, 11.4), (4, y - 9.5, 14.8), (-4, y - 9.5, 14.8)], pane(10, 17, cold=.8), casts=False, edge=0); b.bar((0, y - 12, 10), (0, y - 12, 25), .7, wood(OAK)); b.solid([(0, y - 12, 25), (0, y - 12, 19), (9, y - 12, 22)], (0, -.5, 0), plain("#FFC93A"), end=plain("#FFC93A")); return b


# ---- Car to security
def smoke(b, x, y, z, s=1., n=4, way=(1, 0), c="#FFFDF6"): [b.ball((x + way[0] * s * q * 4.6, y + way[1] * q, z + s * (q * 3.6 + .6 * math.sin(q * 2))), s * (2.6 + .8 * q), plain(c, .0, .02), casts=False) for q in range(n)]


def car():
    b = Building(); yel = plain("#FFC93A", .3, .02); b.box(-27, 27, -20, 13, 0, 2, stone("#C9C2B4", "#A39C8E", 14, 12)); b.box(-12, 12, 6, 13, 2, 24, plaster("#3FA39A")); b.window("front", 6, 0, 7, 16, 11, 0, bars=(2, 1)); b.box(-3, 3, -1, 5, 2, 36, plain("#FFF9EA"))
    for x in (9,): b.box(x - 4, x + 4, -4, 2, 2, 5, plain("#FFF9EA")); b.box(x - 3.4, x + 3.4, -3.6, 1.6, 5, 21, plain("#E8402F", .35)); b.box(x - 2.4, x + 2.4, -4, -3.6, 13, 18.6, pane(8, 22)); b.path([(x + 3.6, -1, 16), (x + 6.6, -1, 13), (x + 6.6, -1, 8), (x + 4, -1, 7)], .7, BLACK, m=10); dome(b, x, -1, 21, 3.4, 3, plain("#FFF9EA", .4))
    auto(b, -11, -7, 2, "#4FBFC4", 1.12)
    pts = [(24 * abs(math.cos(a)) ** .6 * np.sign(math.cos(a)), 15 * abs(math.sin(a)) ** .6 * np.sign(math.sin(a)) - 2) for a in np.linspace(0, math.tau, 48, False)]; b.solid([(p * 1.2, q * 1.2, 36) for p, q in pts], (0, 0, 2), plain(WHITE), side=plain(WHITE), end=yel, edge=0); b.solid([(p * 1.24, q * 1.24, 38) for p, q in pts], (0, 0, 4), yel, side=yel, end=yel, edge=.3); b.solid([(p * .8, q * .8, 42) for p, q in pts], (0, 0, 2.4), plain("#E8402F", .2), side=plain("#E8402F", .2), end=plain("#E8402F", .2), edge=.3); return b


def train():
    b = Building(); iron = plain("#7A3B52", .2); r = 23; d = 18; y = -d; z = 17; wall = brick("#C2694A"); b.box(-r - 3, r + 3, y - 16, d, 0, 2, stone("#C9C2B4", "#A39C8E", 9, 9)); b.box(-r - 1.4, r + 1.4, y, d, 2, z, wall); [b.window("left", -r - 1.4, q, 5, 7, 9, 1., bars=(2, 1), rim=1) for q in (10, -1.5)]
    b.vault(0, y, d, z, r + 2, pane(0, 40, cold=.8, bars=(0, 0, 9.2, 9), frame="#7A3B52", width=1.3), high=22); a = lambda R, H, q: [(R * math.cos(t), z + H * math.sin(t)) for t in (np.linspace(0, math.pi, 32) if q else np.linspace(math.pi, 0, 32))]
    full = [(r + 1.4, 2)] + a(r + 1.4, 21, 1) + [(-r - 1.4, 2)]; b.face([(p, y - .1, q) for p, q in full], dark, casts=False); fan = a(r - 1, 18.6, 1)
    b.face([(p, y - .2, q) for p, q in fan], pane(z, z + 20), casts=False, inset=2)
    for t in np.linspace(0, math.pi, 8)[1:-1]: b.bar((8 * math.cos(t), y - .7, z + 6.6 * math.sin(t)), ((r - 1) * math.cos(t), y - .7, z + 18.6 * math.sin(t)), .75, iron, m=8)
    b.path([(8 * math.cos(t), y - .8, z + 6.6 * math.sin(t)) for t in np.linspace(0, math.pi, 14)], .8, iron, m=8); b.solid([(p, y - .2, q) for p, q in a(r + 2.4, 22.4, 1) + a(r - 1.6, 18, 0)], (0, -2, 0), iron, end=iron, edge=.3); b.box(-r - 2, r + 2, y - 2, y, z - 1.6, z + .8, iron); [b.box(q - 1.6, q + 1.6, y - 2.4, y, 2, z, wall) for q in (-r, r)]
    for q in (-6, 6): b.box(q - .7, q + .7, y - 15.6, y, 2, 3, STEEL)
    f = y - 10; g = plain("#2F7F56", .45, .02); [b.bar((q - 1.2, f + 4, 6.4), (q + 1.2, f + 4, 6.4), 4.2, plain("#D8402F", .3), m=30) for q in (-8, 8)]; b.box(-8.6, 8.6, f - 1, y, 6, 9, plain("#26272C", .3)); b.bar((0, y, 17), (0, f - 1, 17), 9.6, g, m=60); b.bar((0, f + 1.6, 17), (0, f - 1.4, 17), 10, GOLD, m=60); b.bar((0, f - 1.4, 17), (0, f - 2.6, 17), 8.8, plain("#33363E", .5), m=60); b.bar((0, f - 2.6, 17), (0, f - 3.4, 17), 1.8, GOLD, m=20)
    b.turn(0, f + 3, [(3, 25), (2.8, 31), (4.6, 34)], plain("#26272C", .4), lid=dark, m=40); b.bar((0, f - 1, 27), (0, f - 3.6, 27), 2.9, GOLD, m=30); b.bar((0, f - 3.6, 27), (0, f - 3.9, 27), 2.2, plain("#FFF2B8", .4, 0, .7), m=30); b.box(-10.6, 10.6, f - 5, f - 2.6, 5, 8.6, plain("#D8402F", .3)); [b.bar((q, f - 5, 6.8), (q, f - 7, 6.8), 2, STEEL, m=20) for q in (-7, 7)]; smoke(b, 1, f + 3, 36, .8, 3, (1, .4)); return b


def fitness():
    b = Building(); conc = plaster("#F2705A"); water = lambda u, v: (mix(flat("#35A9D6", u), flat("#9BE4F2", u), step(.16, .3, cloudy(u, v, 2.6, 3) + .4 * cloudy(u, v, 1.2, 5))), .3 * cloudy(u, v, 2, 3), .7, .08); tile = plain("#FFF9EA", .2, .02)
    b.box(-32, 20, -17, 15, 0, 6, courses("#4FB6C4", "#E8F6F6", 4, 3, .4, .1, .05, 0, gloss=.3), top=tile); b.face([(-29.6, -14.6, 6.05), (6, -14.6, 6.05), (6, 12.4, 6.05), (-29.6, 12.4, 6.05)], water, casts=False, inset=1.6)
    for q in (-6, 3): b.bar((-28, q, 6.6), (4, q, 6.6), .7, stripes("#E8402F", "#FFF9EA", 2.4), m=8, casts=False)
    b.box(9, 17, -4, 6, 6, 60, conc)
    for i, (z, L_) in enumerate(((24, 17), (40, 14), (57, 11))):
        b.box(9 - L_, 17.6, -5.4, 5.4, z, z + 2.4, tile); b.box(9 - L_ - 4, 9 - L_ + 3, -2.4, 2.4, z + 2.4, z + 3.6, plain("#2F6FB0"))
        for e in (-5, 5): b.bar((10 - L_ + 4, e, z + 8.6), (17, e, z + 8.6), .6, STEEL, m=8); [b.bar((q, e, z + 2.4), (q, e, z + 8.6), .5, STEEL, m=8) for q in (10 - L_ + 4, 17)]
        if z < 57: b.box(9, 17, -4, 6, z + 2.4, (40, 57, 60)[i], conc)
    for z in np.arange(8, 57, 3.4): b.bar((11, -5.6, z), (15, -5.6, z), .55, STEEL, m=8, casts=False)
    [b.bar((q, -5.6, 6), (q, -5.6, 63), .6, STEEL, m=8) for q in (11, 15)]
    skin = plain("#D99A6C", .1, .02); o = np.array([-14, -4, 45.]); u = unit([-.62, 0, -.78]); side = np.array([0, 1., 0]); k = dict(casts=False)                      # the diver, head down
    for s in (1, -1): b.bar(o - u * 13 + side * 1.5 * s, o - u * 3 + side * 1.4 * s, .9, skin, r2=1.5, **k); b.ball(o - u * 13.4 + side * 1.5 * s, 1, skin, **k)
    b.bar(o - u * 4, o + u * 5, 2.4, plain("#2F5FB0", .2), r2=2.9, **k); b.ball(o - u * 4, 2.4, plain("#2F5FB0", .2), **k); b.ball(o + u * 5, 2.9, skin, **k); b.ball(o + u * 9.6, 2.9, plain("#F2C04A", .3), **k); [b.bar(o + u * 5 + side * 2.6 * s, o + u * 15.6 + side * .7 * s, 1.1, skin, r2=.8, **k) for s in (1, -1)]; return b


def paper(b, side_o, c, z, w, h):
    """A newspaper that hangs from a peg; side_o: the way it faces."""
    q = np.array([-side_o[1], side_o[0], 0]); P = lambda p, v, e=0: c + q * p + [0, 0, z + v] + side_o * e; b.solid([P(-w / 2, 0), P(w / 2, 0), P(w / 2, h), P(-w / 2, h)], side_o * .5, plain("#FFFDF4", .02, .02), end=plain("#FFFDF4", .02, .02), casts=False); B = lambda p0, p1, v0, v1, m: b.face([P(p0, v0, .55), P(p1, v0, .55), P(p1, v1, .55), P(p0, v1, .55)], m, n=side_o, casts=False, edge=0, shade=False)
    B(-w * .4, w * .4, h * .80, h * .92, plain("#3A4150")); B(-w * .4, w * .02, h * .42, h * .70, plain("#4FA3C5")); [B(w * .1, w * .4, h * v, h * v + h * .06, plain("#8791A0")) for v in (.62, .52, .42)]; [B(-w * .4, w * .4, h * v, h * v + h * .06, plain("#8791A0")) for v in (.28, .16)]


def news():
    b = Building(); n = 6; R = 17; tw = math.degrees(LOOK) + 30; navy = plain("#2F4F8E", .15); b.sides(0, 0, n, R + 3, R + 3, 0, 2.4, stone(STONE), tw); b.face([around(math.radians(tw + 60 * i), R + 3, 2.4) for i in range(n)], stone(STONE)); b.sides(0, 0, n, R, R, 2.4, 14, wood("#2F5FA8", 4), tw); b.sides(0, 0, n, R - .6, R - .6, 14, 38, pane(12, 42), tw)
    for i in range(n): p = around(math.radians(tw + 60 * i), R - .4, 0); (np.dot(p, EYE) > -8) and b.bar(p + [0, 0, 2.4], p + [0, 0, 38], 1.3, navy)
    ap = R * math.cos(math.pi / 6)
    for a in (-60, 60): o = around(LOOK + math.radians(a), 1, 0); [paper(b, o, o * (ap + .3) + np.array([-o[1], o[0], 0]) * k, 17, 6.6, 17) for k in (-4, 4)]
    o = around(LOOK, 1, 0); q = np.array([-o[1], o[0], 0]); P = lambda p, z, e: o * (ap + e) + q * p + [0, 0, z]; b.solid([P(-9, 13, 0), P(9, 13, 0), P(9, 13, 7), P(-9, 13, 7)], (0, 0, 1.6), wood("#D29A54", 5))
    for k, c in ((-5.4, "#E8553E"), (0, "#F2C04A"), (5.4, "#66AE6E")): [b.solid([P(k - 2.3, 14.6 + 1.1 * j, 1.4), P(k + 2.3, 14.6 + 1.1 * j, 1.4), P(k + 2.3, 14.6 + 1.1 * j, 6.4), P(k - 2.3, 14.6 + 1.1 * j, 6.4)], (0, 0, 1), plain("#FFFDF4"), side=plain("#E9E3D4"), end=plain(c if j == 3 else "#FFFDF4")) for j in range(4)]
    b.bar(P(-9, 35.6, 1), P(9, 35.6, 1), .5, GOLD, m=8); [paper(b, o, P(k, 0, 1), 23.6, 6.4, 12) for k in (-4.6, 4.6)]
    b.sides(0, 0, n, R + 4, R + 4, 38, 41, navy, tw); f = [copper("#F0A23C", "#E48A2C", 5, .6), copper("#F7B753", "#EC9838", 5, .6)] * 3; b.sides(0, 0, n, R + 5, R - 4, 41, 47, f, tw); b.sides(0, 0, n, R - 4, 5, 47, 56, f, tw); b.sides(0, 0, n, 5, 5, 56, 58, navy, tw); b.sides(0, 0, n, 6, 0, 58, 64, f, tw); b.ball((0, 0, 65), 1.7, GOLD); return b


def books():
    b = Building(); R = 23; b.turn(0, 0, [(R + 5, 0), (R + 5, 2.4)], stone(STONE), lid=stone(STONE)); b.turn(0, 0, [(R - 2, 2.4), (R - 2, 38)], pane(0, 42)); n = 20; col = ("#C8402F", "#2F6FA8", "#E9A93C", "#3E8A5C", "#7A4F9C", "#D9703C"); order = sorted(range(n), key=lambda i: math.cos(math.tau * i / n + .157))
    for i in order:                                                                                    # the pillars are the backs of books
        a = LOOK + math.tau * i / n + .157
        if math.cos(a - LOOK) < -.1 or abs(math.sin(a - LOOK)) < .28 and math.cos(a - LOOK) > 0: continue
        o = around(a, 1, 0); q = np.array([-o[1], o[0], 0]); h = 36; w = 2.9; c = col[i % 6]; P = lambda p, z, e: o * (R - 3 + e) + q * p + [0, 0, z]; arc = [(w * math.sin(s), 3 + 2 * math.cos(s)) for s in np.linspace(-math.pi / 2, math.pi / 2, 9)]
        base = [P(p, 2.4, e) for p, e in arc] + [P(w, 2.4, 0), P(-w, 2.4, 0)]; b.solid(base[::-1], (0, 0, h - 2.4), plain(c, .2), edge=.2)
        for z in (7, 10, 28, 31): b.solid([P(p * 1.06, z, e + .25) for p, e in arc][::-1] + [P(-w, z, 0), P(w, z, 0)], (0, 0, 1.2), GOLD, edge=0, casts=False)
    o = around(LOOK, 1, 0); q = np.array([-o[1], o[0], 0]); P = lambda p, z, e: o * (R + e) + q * p + [0, 0, z]
    for grow, m, e in ((2, plain("#FFF6EA"), 2), (0, wood("#7A3B2C", 4), 2.4)): b.solid([P(p, z, -2) for p, z in b.hole("front", 0, 0, 2.4, 10, 22, 1., grow)], o * (e + 2), m, end=m, casts=grow > 0)
    b.ball(P(3, 12, 3), .9, GOLD); wh = plain("#FBF0DA"); b.turn(0, 0, [(R + 2.6, 38), (R + 2.6, 41.6)], wh, lid=wh); b.turn(0, 0, [(R + .6, 41.6), (R + .6, 44)], wh); dome(b, 0, 0, 44, R, 15, copper("#8C6BB8", "#745299", 7.2, .6)); b.turn(0, 0, [(4.6, 58), (4.6, 63)], pane(56, 65), m=40); dome(b, 0, 0, 63, 5.6, 4, copper("#8C6BB8", "#745299", 4, .6)); b.ball((0, 0, 68.4), 1.6, GOLD); return b


def recorder():
    b = Building(); n = 5; col = ("#F2705A", "#FFE9C4", "#F59A5C", "#FFE9C4", "#F2705A"); b.turn(0, -4, [(32, 0), (32, 4)], wood("#A8703F", 5), lid=wood("#D9A05C", 5)); arc = lambda R, H, y, rev=0: [(R * math.cos(t), y, 4 + H * math.sin(t)) for t in (np.linspace(0, math.pi, 40) if not rev else np.linspace(math.pi, 0, 40))]
    b.vault(0, -8, 18, 4, 27.8, plain("#D8553F", .1), high=43); b.face(arc(10, 17, 8.5), pane(0, 24, warm="#FFE28A", deep="#F0903C"), casts=False)
    for i in range(n - 1, -1, -1): R = 28 - 4.2 * i; H = 43 - 6 * i; y = -10 + 4 * i; b.solid(arc(R, H, y + 4) + arc(R - 4.8, H - 7, y + 4, 1), (0, -4, 0), plain(col[i], .1), side=plain(col[i], .1), end=plain(col[i], .1), edge=.4, casts=i == 0)
    y = -19; b.turn(0, y, [(7, 4), (6, 5.6), (1.5, 6.6)], BLACK); b.bar((0, y, 6), (0, y, 19), 1.3, GOLD); b.path([(7.4 * math.cos(t), y, 25 + 7.4 * math.sin(t)) for t in np.linspace(-math.pi, 0, 16)], 1.1, GOLD)
    mesh = lambda u, v: (flat("#DDE3E8", u) * (1 - .45 * step(.1, -.3, np.sin(u * 3.6) * np.sin(v * 3.6)))[..., None], .3 * np.sin(u * 3.6) * np.sin(v * 3.6), .6, .1); b.turn(0, y, [(5.2, 21), (5.6, 25)], plain("#3A4150", .4)); b.turn(0, y, [(.01, 17.4), (4, 18.6), (5.2, 21)], plain("#3A4150", .4)); b.turn(0, y, [(5.8, 25), (5.8, 27.2)], GOLD); b.turn(0, y, [(5.4, 27.2), (5.6, 31), (4.2, 35), (.01, 37.2)], mesh, wrap=5.6); return b


def armchair(b, x, y, z, s, c):
    """s: 1 looks to the right, -1 to the left."""
    m = plain(c, .06, .06); lo = plain(c, .06, .06); b.box(x - 6, x + 6, y - 5.6, y + 5.6, z + 2, z + 7.6, m)
    if s > 0: b.box(x - 7.4, x - 3.4, y - 6.4, y + 6.4, z + 2, z + 20, m); b.box(x - 6, x + 6, y - 7.4, y - 4.4, z + 1.6, z + 11, m)
    else: b.box(x + 3.4, x + 7.4, y - 6.4, y + 6.4, z + 2, z + 20, m); b.box(x - 6, x + 6, y - 7.4, y - 4.4, z + 1.6, z + 11, m)


def podcasts():
    b = Building(); w = 28; d = 15; z = 4; b.box(-w, w, -d, d, 0, z, wood("#8A5A34", 5, across=True), top=wood("#D9A05C", 5)); b.box(-w + 2, w - 2, d - 5, d, z, 36, plaster("#F2B93C")); b.window("front", d - 5, 0, 13, 17, 15, 0, bars=(2, 1), rim=1.4); post = plain("#FFF6EA"); [b.bar((q, d - 4 if q > 0 else 6, z), (q, d - 4 if q > 0 else 6, 36), 1.5, post) for q in (w - 2, -w + 2)]
    y = -5; armchair(b, 16, y, z, -1, "#E8553E"); b.turn(0, y, [(5.6, z), (5, z + 1)], BLACK, lid=BLACK); b.bar((0, y, z + 1), (0, y, z + 10), 1.2, BLACK); b.turn(0, y, [(7, z + 10), (7, z + 11.4)], wood("#A8703F", 4), lid=wood("#C98F54", 4))
    for s in (1, -1): b.path([(s * 1.6, y, z + 11.4), (s * 2.2, y, z + 16), (s * 4.4, y, z + 19)], .6, STEEL, m=8); b.bar((s * 3.6, y, z + 18.2), (s * 7.4, y, z + 21.6), 2.1, plain("#33363E", .4), r2=2.6, m=24); b.ball((s * 7.4, y, z + 21.6), 2.6, plain("#C6CED6", .6))
    armchair(b, -16, y, z, 1, "#3E8FB8"); [b.bar((q, -d + 2, z), (q, -d + 2, 36), 1.5, post) for q in (w - 2, -w + 2)]; curved(b, 0, 0, 37, w + 4, d + 4, 17, shingle("#4FA86A", "#3C8C56", 4.2, 3.8), inx=.36, iny=.92, edge_=post); return b


def radio():
    b = Building(); H = 74; f = lambda z: 13 * (1 - z / H) + 1.6; red, wh = plain("#E8402F", .2), plain("#FFF9EA", .2); b.turn(0, 0, [(26, 0), (25, 2)], grass(), lid=grass()); z = [2, 16, 29, 41, 52, 62, 70]; cs = [(1, 1), (-1, 1), (1, -1), (-1, -1)]; P = lambda c, h: (c[0] * f(h), c[1] * f(h), h)
    for i, (a, c) in enumerate(zip(z, z[1:])):
        m = red if i % 2 == 0 else wh; k = 1.35 - .1 * i
        for u, v in (((1, 1), (-1, 1)), ((1, 1), (1, -1)), ((-1, 1), (-1, -1)), ((1, -1), (-1, -1))): b.bar(P(u, a), P(v, c), k * .5, m, m=8, casts=False); b.bar(P(v, a), P(u, c), k * .5, m, m=8, casts=False); b.bar(P(u, c), P(v, c), k * .6, m, m=8, casts=False)
        for q in cs: b.bar(P(q, a), P(q, c), k, m, m=12)
    b.box(-4.6, 4.6, -4.6, 4.6, 52, 53.6, wood(OAK, 3)); b.bar((0, -3, 60), (0, -5.4, 60), 6.4, wh, r2=7.4, m=40); b.bar((0, -5.4, 60), (0, -5.5, 60), 6.2, plain("#BFD0DC", .4), m=40); b.bar((0, -5, 60), (0, -9, 60), .6, red); b.ball((0, -9, 60), 1.3, red); b.bar((0, 0, 70), (0, 0, 82), .9, wh); b.ball((0, 0, 83), 2.6, plain("#FF4A38", .5, 0, .5))
    for r_, a in ((7.5, .8), (12, .8)): [b.path([(s * r_ * math.cos(t), 0, 83 + r_ * math.sin(t)) for t in np.linspace(-a, a, 9)], 1, plain("#FFC93A", .3, .02, .3), m=10, casts=False) for s in (1, -1)]
    b.box(-20, -4, -22, -10, 2, 13, plaster("#3E8FB8")); b.gable(-20, -4, -22, -10, 13, 7, shingle("#F0A23C", "#DB8A2C", 3.6, 3), plaster("#3E8FB8"), over=1.6, thick=1, along="x"); b.door("front", -22, -8.4, 2, 5, 9, 0, wood("#FFF6EA", 2.6), rim=.8); b.window("front", -22, -15.4, 5, 5, 5, 0, bars=(2, 1), rim=.8); return b


def tv():
    b = Building(); wh = plain("#F2EFE8", .2); vio = plain("#6A5BB0", .3); b.box(-22, 22, -14, 13, 0, 27, plaster("#6A5BB0"), top=plain("#8C80C4")); b.box(-23, 23, -15, 14, 25, 28, wh, top=plain("#8C80C4"))
    def screen(u, v):
        q = (u + 15) / 30; cols = np.stack([rgb(c) for c in ("#FFF9EA", "#F7C843", "#4FC3D0", "#5DBB63", "#D9599C", "#E8503C", "#3F6FC4")]); t = cols[np.clip((q * 7).astype(int), 0, 6)]; t = mix(t, np.ones_like(t), step(.5, .8, np.sin((u + v) * .22)) * .16); return t, 0 * u, .6, .55
    b.solid([(x, -14, z) for x, z in rounded_(-17.6, 17.6, 2.6, 23, 4)], (0, -2.4, 0), plain("#2B2A38", .4), end=plain("#2B2A38", .4)); b.face([(x, -16.45, z) for x, z in rounded_(-15, 15, 5, 20.6, 3)], screen, casts=False, inset=1); b.door("left", -22, 0, 0, 9, 17, 0, wood("#FFC93A", 3))
    b.turn(0, 0, [(5, 28), (3.4, 60)], wh); b.turn(0, 0, [(4, 44), (12.6, 48), (13, 49)], wh); b.turn(0, 0, [(13, 49), (13, 53.4)], pane(47, 55), m=60); b.turn(0, 0, [(13.4, 53.4), (12.8, 54.6), (4, 57.4)], vio); b.turn(0, 0, [(3, 60), (8.4, 62.6), (8.4, 65), (2, 68)], plain("#F2705A", .3)); b.bar((0, 0, 68), (0, 0, 76), 1.4, wh, r2=1.1); b.bar((0, 0, 76), (0, 0, 84), 1, plain(RED, .2), r2=.6); return b


def rounded_(x0, x1, z0, z1, r): return [(cx + r * math.cos(a), cz + r * math.sin(a)) for cx, cz, s in ((x1 - r, z0 + r, -90), (x1 - r, z1 - r, 0), (x0 + r, z1 - r, 90), (x0 + r, z0 + r, 180)) for a in np.radians(np.linspace(s, s + 90, 7))]


def translate():
    b = Building(); water = lambda u, v: (mix(flat("#3FA3C4", u), flat("#8FDCEB", u), step(.12, .3, cloudy(u * .5, v * 1.6, 2.6, 3) + .3 * cloudy(u, v * 2, 1.4, 5))), .35 * cloudy(u * .5, v * 1.6, 2.2, 3), .7, .05); b.box(-38, 38, -12, 12, 0, 2, water)
    red, wall = plain("#D8402F", .2), plaster("#FFF3DC"); x = 25; b.box(x - 11, x + 11, -11, 11, 2, 8, stone("#B9B4C4", "#8D8799", 8, 6)); b.box(x - 9, x + 9, -9, 9, 8, 30, wall); b.window("front", -9, x, 12, 9, 12, 0, rim=1.2, frame="#D8402F", bars=(3, 3)); [b.bar((x + s * 9.4, y, 8), (x + s * 9.4, y, 31), 1.6, red) for s, y in ((1, -9.4), (-1, -9.4))]; b.box(x - 11, x + 11, -11, 11, 29, 32, red); curved(b, x, 0, 34, 16, 16, 15, shingle("#3E9A8C", "#2F8074", 3.4, 3), inx=.55, iny=.9, edge_=red)
    # the bridge: a stone bow, a roof over the way
    bow = [(16, 2), (12, 2)] + [(12 * math.cos(t), 2 + 10 * math.sin(t)) for t in np.linspace(0, math.pi, 24)][1:-1] + [(-12, 2), (-16, 2), (-16, 17), (16, 17)]; st = stone("#D9A066", "#A8743F", 7, 4); b.solid([(p, 7, q) for p, q in bow], (0, -14, 0), st, side=st, end=st, edge=.4); b.box(-16, 16, 5, 7, 17, 30, wood("#A8703F", 4))
    b.box(-16, 16, -7.6, -6.4, 17, 22, wood("#C98F54", 4)); [b.box(q - .9, q + .9, -7.8, -6.2, 17, 31, wood("#8A5A34", 4)) for q in (-14, -4.7, 4.7, 14)]; b.gable(-17, 17, -7, 7, 31, 8, shingle("#8A6A4C", "#735438", 3.6, 3), wood("#A8703F", 4), over=2)
    x = -25; w = 9.4; br = plaster("#4F78B8"); prof = [(-w, 8), (w, 8), (w, 34), (6.6, 34), (6.6, 39), (3.6, 39), (3.6, 44), (-3.6, 44), (-3.6, 39), (-6.6, 39), (-6.6, 34), (-w, 34)]; b.box(x - 11, x + 11, -11, 11, 2, 8, stone(STONE)); b.box(x - w, x + w, -8, 9, 8, 31, br); b.gable(x - w, x + w, -7, 9, 31, 10, TILE, br, along="y", over=1); b.solid([(x + p, -7, q) for p, q in prof], (0, -2.6, 0), br, side=plain("#FFF6EA"), end=br); b.window("front", -9.6, x, 13, 8, 13, 1., bars=(2, 3)); b.window("left", x - w, 0, 13, 7, 12, 1., bars=(2, 2), rim=1); return b


def school():
    b = Building(); wall = wood("#D8483A", 3.8, across=True); w = 26; d = 12; y = -d; wh = plain("#FFF9EA"); roof = shingle("#6A7A94", "#546480"); b.box(-w - 2, w + 2, y - 14, d + 1, 0, 2, grass()); b.box(-w, w, y, d, 2, 23, wall); b.gable(-w, w, y, d, 23, 14, roof, wall, over=2.4, trim=wh); [b.box(q, q + 2.2, y - .5, y + 1, 2, 19.4, wh) for q in (-w - .3, w - 1.9)]
    for q in (-17.5, 17.5): b.window("front", y, q, 7, 11, 11.6, 0, bars=(3, 2), sill=WHITE)
    b.box(-8, 8, y - 7, y + 2, 2, 25, wall); b.gable(-8, 8, y - 7, y + 8, 25, 9, roof, wall, along="y", over=1.8, trim=wh); b.door("front", y - 7, 0, 2, 9.4, 17, 0, wood("#2F6FA8", 4.7)); b.box(-6, 6, y - 11, y - 7, 0, 2, stone(STONE)); b.window("left", -w, 0, 8, 9, 10, 0, bars=(2, 2)); dial(b, "front", y - 7, 0, 26.6, 3.4) if 0 else b.disc("front", y - 7, 0, 26.4, 3, .8, wh, m=32)
    q = y - 9; b.bar((-20, q, 2), (-20, q, 30), 1.3, wh); b.path([(-20, q, 29), (-15, q, 31), (-12, q, 29.4)], .9, wh); b.turn(-12, q, [(6, 16), (5, 18), (3.6, 23), (2.6, 26), (.01, 27.6)], GOLD); b.bar((-12, q, 27), (-12, q, 29.4), .7, BLACK); b.ball((-12, q, 15.6), 1.7, BLACK); return b


def drawing():
    b = Building(); wall = plaster("#8C6BC0"); w = 18; d = 14; y = -d; h0, h1 = 23, 55; wh = plain("#FFF6EA"); side = [(y, 2), (y, h0), (4, h1), (d, h1 - 4), (d, 2)]; b.box(-w - 2, w + 2, y - 6, d + 1, 0, 2, stone(STONE)); b.solid([(-w, p, q) for p, q in side], (2 * w, 0, 0), wall, side=[wall, dark, wall, wall, wall]); n = unit([0, -(h1 - h0), 4 - y]); up = unit(np.array([0, 4 - y, h1 - h0])); L_ = math.hypot(4 - y, h1 - h0); P = lambda p, v, e=0: np.array([p, y, h0]) + up * v + n * e
    for (p0, p1, v0, v1) in ((-w - 1.6, w + 1.6, -1.6, 1.4), (-w - 1.6, w + 1.6, L_ - 1.6, L_ + 1.4), (-w - 1.6, -w + 1.4, 1.4, L_ - 1.6), (w - 1.4, w + 1.6, 1.4, L_ - 1.6)): b.solid([P(p0, v0), P(p1, v0), P(p1, v1), P(p0, v1)], n * 1.8, plain("#F08A2C", .1), end=plain("#F08A2C", .1))
    b.face([P(-w + 1.4, 1.4, .3), P(w - 1.4, 1.4, .3), P(w - 1.4, L_ - 1.6, .3), P(-w + 1.4, L_ - 1.6, .3)], pane(14, 60, warm="#FFC23C", deep="#EE8F34"), casts=False, inset=2)
    b.solid([P(-9, 5, .4), P(9, 5, .4), P(9, 27, .4), P(-9, 27, .4)], n * .8, wood("#A8703F", 3), end=wood("#A8703F", 3)); base = P(0, 0) @ ways(n)[1]
    def art(u, v):
        a, c = u / 8, (v - base - 16) / 10; t = flat("#FFF9EA", u)
        for x0, z0, r0, col in ((-.4, .35, .42, "#E8503C"), (.35, .1, .5, "#F7C843"), (-.15, -.45, .45, "#3F9FC4")): t = mix(t, flat(col, u), step(.03, -.03, np.hypot(a - x0, (c - z0) * 1.2) - r0) * .92)
        return t, .15 * cloudy(u, v * 2, 1, 3), .1, .0
    b.face([P(-8, 6, 1.25), P(8, 6, 1.25), P(8, 26, 1.25), P(-8, 26, 1.25)], art, casts=False, edge=0); [b.solid([P(q - .5, 1.4, .4), P(q + .5, 1.4, .4), P(q + .5, L_ - 1.6, .4), P(q - .5, L_ - 1.6, .4)], n * .8, wh, end=wh, casts=False) for q in (-12.6, 12.6)]
    b.door("front", y, 9.4, 2, 9, 16, .5, wood("#F08A2C", 3))
    for q, c, l in ((-15, "#E8503C", 11), (-11, "#F7C843", 16), (-7, "#66BE6E", 8), (-3, "#4FC3D0", 13), (1, "#F08AB0", 9)): b.solid([(q - 2.1, y, h0 - 1), (q + 2.1, y, h0 - 1)] + [(q + 1.9 * math.cos(t), y, h0 - l + 1.9 * math.sin(t)) for t in np.linspace(0, -math.pi, 10)], (0, -.8, 0), plain(c, .6, .02), end=plain(c, .6, .02), casts=False)
    b.window("left", -w, 5, 10, 8, 12, 0, bars=(2, 2)); b.lean(0, 0, -.05); return b


def recipes():
    b = Building(); wall = plaster("#6FA85C"); w = 13; clay = plaster("#F2A777"); b.box(-26, 26, -24, 14, 0, 2, stone("#D9B08A", "#A87C58", 11, 9)); b.box(8, 22, -4, 10, 2, 66, brick()); b.box(6.6, 23.4, -5.4, 11.4, 62, 66, brick("#C9644A")); [b.bar((q, 3, 66), (q, 3, 71), 2.8, plain("#D9703C")) for q in (11.4, 18.6)]; smoke(b, 14, 3, 75, .95, 3, (1, 0))
    b.box(-20, 8, -9, 12, 2, 28, wall); b.gable(-20, 8, -9, 12, 28, 15, shingle("#8A5A3C", "#70452C"), wall, over=2.4); b.door("left", -20, 1, 2, 9, 18, .5, wood("#C8402F", 3)); b.window("front", -9, -12.4, 11, 9, 11, 0, bars=(2, 2), sill=WHITE)
    x, y = 9, -13; b.turn(x, y, [(14.6, 2), (14.6, 10)], stone("#C9A07C", "#94694A", 6, 4), lid=clay); dome(b, x, y, 10, 13.6, 15, clay); o = around(LOOK + .06, 1, 0); q = np.array([-o[1], o[0], 0]); P = lambda p, z, e: np.array([x, y, 0]) + o * e + q * p + [0, 0, z]; b.solid([P(p, z, 6) for p, z in b.hole("front", 0, 0, 10, 13, 11.4, 1., 1.9)], o * 9, brick("#C9644A", w=3, h=2.4), end=brick("#C9644A", w=3, h=2.4)); b.solid([P(p, z, 6) for p, z in b.hole("front", 0, 0, 10.4, 13, 11, 1.)], o * 9.1, pane(8, 24, warm="#FFD84A", deep="#E8501E"), end=pane(8, 24, warm="#FFD84A", deep="#E8501E"), casts=False)
    for p, h, c in ((-2.6, 6, "#F2602C"), (2.8, 5.4, "#F2602C"), (0, 7.6, "#FFB02C")): b.solid([P(p - 2, 10.6, 15.2), P(p + 2, 10.6, 15.2), P(p + 1.7, 12.6, 15.2), P(p, 10.6 + h, 15.2), P(p - 1.7, 12.6, 15.2)], o * .2, plain(c, 0, .02, .6), end=plain(c, 0, .02, .6), casts=False)
    e = P(0, 9, 23); b.box(-1 + e[0] - 5, e[0] + 7, e[1] - 4, e[1] + 4, 2, 9, wood("#C98F54", 4)); [loaf(b, e[0] + a, e[1] + c, 9, 2.9) for a, c in ((-3, 1), (3.6, 1), (.4, -1.6))]; return b


def coffee():
    b = Building(); wall = brick("#8A5540", "#C9A888"); w = 21; d = 12; y = -d; cop = metal("#D9834E", .6); b.box(-w - 1, w + 1, y - 7, d + 1, 0, 2, stone(STONE)); b.box(-w, w, y, d, 2, 32, wall); b.box(-w - 1.4, w + 1.4, y - 1.4, d + 1.4, 31, 34, plain("#FFF0DA"), top=plain("#9A7A66"))
    [b.box(q - 1.4, q + 1.4, -7, 7, 34, 39, plain("#4A3428")) for q in (-13, 5)]; b.bar((9, 0, 45), (-17, 0, 45), 10, cop, m=60); [b.bar((q + 1, 0, 45), (q - 1, 0, 45), 10.5, GOLD, m=60) for q in (6, -4, -14)]; b.bar((-17, 0, 45), (-18.4, 0, 45), 6, plain("#4A3428", .3), m=40); b.bar((-18.4, 0, 45), (-19.4, 0, 45), 2, GOLD)
    b.path([(9, 0, 47), (16, 0, 47), (18, 0, 50), (18, 0, 64)], 3, cop); b.bar((18, 0, 62), (18, 0, 66), 4.2, GOLD); smoke(b, 18, 0, 69, 1., 3, (-1, 0))
    b.door("front", y, 13.6, 2, 9, 20, .5, wood("#2F7F78", 3)); b.window("front", y, -7, 11, 21, 14, 0, bars=(3, 1)); b.box(-20, 6, y - 6, y, 9, 11, wood("#D9A05C", 5)); wh = plain("#FFFDF6", .5, .02); cx, cy = -7, y - 4.6; b.turn(cx, cy, [(5, 11), (7.6, 12.2)], wh, lid=wh); b.path([(cx + 5.4 + 3.6 * math.sin(t), cy - 1, 18 + 3 * math.cos(t)) for t in np.linspace(0, math.pi, 12)], 1, wh, casts=False); b.turn(cx, cy, [(3.6, 12.4), (6, 15), (6.6, 21.4)], wh, lid=wh); b.round(cx, cy, 21.5, 5.8, plain("#5A3222", .4), casts=False, shade=False); b.window("left", -w, 0, 10, 9, 13, .5, bars=(2, 2)); return b


def tickets():
    b = Building(); n = 12; R = 25; tw = math.degrees(LOOK) + 15; red, cr = plain("#E0402F", .08), plain("#FFF1D0", .08); c = [red, cr] * 6; b.turn(0, 0, [(31, 0), (30, 2)], grass("#7DB04E"), lid=grass("#7DB04E")); b.sides(0, 0, n, R, R, 2, 20, c, tw, edge=.4); P = lambda a, r_, z: around(math.radians(tw) + a, r_, z)
    o = around(LOOK, 1, 0); q = np.array([-o[1], o[0], 0]); A = R * math.cos(math.pi / 12) + .2; Q = lambda p, z, e=0: o * (A + e) + q * p + [0, 0, z]; b.face([Q(-7, 2), Q(7, 2), Q(0, 24)], pane(0, 26, warm="#FFD36A", deep="#B8482C"), n=o, casts=False, inset=2)
    b.solid([Q(-7.4, 2, .4), Q(-3.2, 2, 2), Q(-4.4, 9, 1.2), Q(0, 23, .2), Q(-10, 20, .2), Q(-10, 9, .2)], o * .8, plain("#FFC93A", .1), end=plain("#FFC93A", .1)); b.solid([Q(3.2, 2, 2), Q(7.4, 2, .4), Q(10, 9, .2), Q(10, 20, .2), Q(0, 23, .2), Q(4.4, 9, 1.2)], o * .8, plain("#FFC93A", .1), end=plain("#FFC93A", .1))
    prof = [(R + 2.6, 20), (17, 27), (9, 37), (2.4, 53)]
    for (r0, z0), (r1, z1) in zip(prof, prof[1:]): b.sides(0, 0, n, r0, r1, z0, z1, c, tw, edge=.3)
    for i in sorted(range(n), key=lambda i: math.cos(math.radians(tw - math.degrees(LOOK) + 30 * i + 15))):
        a0, a1 = math.tau * i / n, math.tau * (i + 1) / n; m = c[(i + 1) % 2]; e0, e1 = P(a0, R + 2.7, 0), P(a1, R + 2.7, 0); f = lambda t, z: e0 + (e1 - e0) * t + [0, 0, z]; b.face([f(0, 20.4), f(1, 20.4), f(1, 17)] + [f(.5 + .5 * math.cos(t), 17 - 2.4 * math.sin(t)) for t in np.linspace(0, math.pi, 10)[1:-1]] + [f(0, 17)], m, n=around((a0 + a1) / 2 + math.radians(tw), 1, 0))
    b.bar((0, 0, 52), (0, 0, 66), .8, GOLD); b.solid([(0, 0, 66), (0, 0, 57.6), (15, 0, 61.8)], (0, -.5, 0), plain("#3F8FD0"), end=plain("#3F8FD0")); b.ball((0, 0, 67), 1.5, GOLD); return b


def flashlight():
    b = Building(); f = lambda z: 11.6 - 4.6 * (z - 8) / 46
    for x, y, r_ in ((8, 6, 9), (-9, 5, 9), (12, -5, 8), (0, -8, 10), (-11, -6, 8)): b.ball((x, y, 1), r_, stone("#8E8A9C", "#6F6B7E", 40, 40), .75)
    z = 4; b.turn(0, 0, [(12, 4), (12, 8)], stone("#B9B4C4", "#8D8799", 7, 5))
    for i in range(5): z0, z1 = 8 + 9.2 * i, 8 + 9.2 * (i + 1); b.turn(0, 0, [(f(z0), z0), (f(z1), z1)], plain(("#E0402F", "#FFF9EA")[i % 2], .15, .03))
    o = around(LOOK, 1, 0); q = np.array([-o[1], o[0], 0])
    for z0, w, h, r_ in ((8, 7, 12, 11.4), (31, 4, 6, 8.8)): [b.solid([o * r_ + q * p + [0, 0, z] for p, z in b.hole("front", 0, 0, z0, w, h, 1., g)], o * e, m, end=m, casts=False) for g, m, e in ((1.1, plain("#FFF6EA"), 1), (0, wood("#2F6FA8", 2.6) if z0 == 8 else pane(30, 38), 1.2))]
    b.turn(0, 0, [(7.4, 53), (11, 55), (11, 57)], BLACK, lid=plain("#5A6068")); glow = lambda u, v: (flat("#FFF0A0", u), 0 * u, 0, .55); far = lambda k: (lambda u, v: (flat(k, u), 0 * u, 0, .45)); c = np.array([0, 0, 64.])
    for s in (-1, 1): d = RIGHT * s + np.array([0, 0, .10]); [b.face([c + d * p0 + UP * h0, c + d * p0 - UP * h0, c + d * p1 - UP * h1, c + d * p1 + UP * h1], far(k), n=EYE, casts=False, edge=0, shade=False) for p0, p1, h0, h1, k in ((5, 17, 2.4, 5.4, "#FFC928"), (17, 30, 5.4, 8.8, "#FFDA58"))]
    [b.bar(around(LOOK + a, 10, 57), around(LOOK + a, 10, 62), .5, BLACK, m=8) for a in (-1.2, -.6, 0, .6, 1.2)]; b.turn(0, 0, [(6, 57), (6, 70)], glow, m=50); [b.bar(around(LOOK + a, 6.2, 57), around(LOOK + a, 6.2, 70), .6, BLACK, m=8) for a in (-1, 0, 1)]; b.path([around(LOOK + a, 10, 62) for a in np.linspace(-1.5, 1.5, 16)], .6, BLACK, m=8); b.turn(0, 0, [(8.4, 70), (8.4, 71.4)], BLACK); dome(b, 0, 0, 71.4, 7.8, 7, plain("#2F4F8E", .4)); b.ball((0, 0, 80), 1.5, GOLD); return b


def compass():
    b = Building(); R = 31; b.turn(0, 0, [(R, 0), (R, 3)], wood("#8A5A34", 4), lid=plain("#4FA3B5", .1)); b.round(0, 0, 3.1, R - 3.4, plain("#FFF6E2"), casts=False)
    for k in range(8):
        a = math.tau * k / 8; L_ = 27 if k % 2 == 0 else 17; w = 6 if k % 2 == 0 else 4.4; c = ("#E0402F", "#A82C22") if k == 6 else (("#2F4F8E", "#223B6E") if k % 2 == 0 else ("#F2B93C", "#CF942A"))
        for s, m in ((1, c[0]), (-1, c[1])): b.face([(0, 0, 3.2), *([around(a, L_, 3.2), around(a + s * math.pi / 8, w * 1.2, 3.2)][::s])], plain(m), n=(0, 0, 1), casts=False, edge=0)
    w = 14; wd = wood("#A8703F", 3); [b.box(x - 1.4, x + 1.4, y - 1.4, y + 1.4, 3, 31, wd) for x, y in ((w, w), (-w, w))]; b.bar((0, 0, 3), (0, 0, 12), 2.4, GOLD); b.turn(0, 0, [(9, 12), (9, 15)], GOLD, lid=plain("#FFF9EA", .3)); d = unit([.45, -.9, 0]); q = np.array([-d[1], d[0], 0]); b.solid([[0, 0, 15.6] + d * 7.4, [0, 0, 15.6] + q * 1.8, [0, 0, 15.6] - q * 1.8], (0, 0, .8), plain("#E0402F", .3)); b.solid([[0, 0, 15.6] - d * 7.4, [0, 0, 15.6] - q * 1.8, [0, 0, 15.6] + q * 1.8], (0, 0, .8), plain("#2F4F8E", .3))
    [b.box(x - 1.4, x + 1.4, y - 1.4, y + 1.4, 3, 31, wd) for x, y in ((w, -w), (-w, -w))]; e = w + 4; z = 31; H = 17; blue, red = shingle("#3F6FB8", "#315A9A"), shingle("#E0483A", "#C23A2E"); wh = plain("#FFF6EA"); b.box(-e, e, -e, e, z - 1.6, z, wh)
    # four gables: valleys from the corners to the middle
    top = (0, 0, z + H); C = [(-e, -e, z), (e, -e, z), (e, e, z), (-e, e, z)]; M = [(0, -e - 1, z + H), (e + 1, 0, z + H), (0, e + 1, z + H), (-e - 1, 0, z + H)]
    for i in (2, 1, 3, 0):
        m = red if i == 0 else blue; b.face([C[i], top, M[i]][::-1], m, n=np.cross(np.subtract(top, C[i]), np.subtract(M[i], C[i])) * -1 if 0 else None) if 0 else None
        for c_ in (C[i], C[(i + 1) % 4]):
            n = unit(np.cross(np.subtract(top, c_), np.subtract(M[i], c_))); n = n if n[2] > 0 else -n; b.face([c_, M[i], top], m, n=n)
        f = {0: (0, -1, 0), 1: (1, 0, 0), 2: (0, 1, 0), 3: (-1, 0, 0)}[i]; b.face([C[i], C[(i + 1) % 4], np.array(M[i]) - np.array(f)], wood("#D9A05C", 4), n=f)
        for c_ in (C[i], C[(i + 1) % 4]): (np.dot(f, EYE) > 0) and b.bar(np.array(c_) + f, M[i], 1.1, wh, m=10)
    b.ball((0, 0, z + H + 1.6), 2, GOLD); return b


def scanner():
    b = Building(); w = 22; d = 16; y = -d; wall = courses("#F2F6F6", "#9CC4C8", 6, 4, .35, .04, .04, 0, gloss=.3); teal = plain("#2FA39A", .3); b.box(-w - 3, w + 3, y - 20, d, 0, 2, stone("#C9A27C", "#94694A", 12, 10)); b.box(-w, w, y, d, 2, 36, wall); b.box(-w - 1.4, w + 1.4, y - 1.4, d + 1.4, 34, 43, teal, top=plain("#7FCFC8")); [b.box(-w - 1.7, w + 1.7, y - 1.7, y, q, q + 1.6, plain("#FFC93A", .3)) for q in (36,)]
    b.face([(-15, y - .1, 2), (15, y - .1, 2), (15, y - .1, 32), (-15, y - .1, 32)], plain("#1F3440", 0, .03, .1), casts=False, inset=3); brush = lambda c: (lambda u, v: (mix(flat(c, u), flat("#FFF9EA", u), step(-.2, .2, np.sin(v * .55 + u * .5))), .5 * np.sin(u * 3), .1, .1))
    for s in (1, -1): b.bar((s * 11.6, y - 2, 3), (s * 11.6, y - 2, 27), 4.4, brush("#3F8FE0"), m=30)
    auto(b, 0, y + .4, 2, "#F0603C", 1.16); b.face([(-w, y, 2), (-15, y, 2), (-15, y, 34), (-w, y, 34)], wall, casts=False)
    ray = lambda u, v: (flat("#46D880", u), 0 * u, 0, .25); b.box(-15.6, 15.6, y - 10.6, y - 9.4, 31.6, 34, plain("#26323C", .4)); b.face([(-14.6, y - 10, 2.2), (14.6, y - 10, 2.2), (14.6, y - 10, 31.6), (-14.6, y - 10, 31.6)], ray, clear=.24, casts=False, edge=0, shade=False); b.bar((-14.6, y - 10, 13), (14.6, y - 10, 13), 1.1, plain("#4CFF94", 0, 0, .7), m=8, casts=False)
    for s in (-1, 1): b.box(s * 16 - 1.6, s * 16 + 1.6, y - 12, y, 2, 34, teal)
    b.window("left", -w, 0, 12, 14, 12, 0, bars=(2, 1), frame="#2FA39A"); return b


def passwords():
    b = Building(); st = stone("#8273C0", "#5A4D94", 9, 6); R = 24; b.turn(0, 0, [(R + 4, 0), (R + 2, 4)], st, lid=st); b.turn(0, 0, [(R, 4), (R - 1.4, 34)], st); b.turn(0, 0, [(R - 1.4, 34), (R + 2, 38), (R + 2, 42)], st); b.round(0, 0, 42, R + 2, plain("#7467B0")); b.round(0, 0, 42.1, R - 2.4, plain("#463C78"), casts=False)
    n = 12; inner = lambda a: math.cos(a - LOOK)
    for a in sorted([LOOK + math.tau * (k + .5) / n for k in range(n)], key=inner):
        p = lambda t, r_: around(a + t, r_, 41.8); t = .155; arc = np.linspace(-t, t, 6); b.solid([p(s, R + 2) for s in arc] + [p(s, R - 2.6) for s in arc[::-1]], (0, 0, 8.4), st, side=st, end=plain("#A99BE0"), edge=.5)
    o = around(LOOK, 1, 0); q = np.array([-o[1], o[0], 0]); key = lambda g: [((7.6 + g) * math.cos(t), 24 + (7.6 + g) * math.sin(t)) for t in np.linspace(-.92, math.pi + .92, 34)] + [(-7.4 - g, 4), (7.4 + g, 4)]
    for g, m, e in ((2.4, GOLD, 2), (0, pane(2, 34, warm="#FFD060", deep="#E87A24"), 2.1)): b.solid([o * (R - 1.6) + q * p + [0, 0, z] for p, z in key(g)], o * (e + 1), m, end=m, casts=g > 0)
    for s in (-7, -3.5, 0, 3.5, 7): h = 24 + math.sqrt(max(7.6 ** 2 - s * s, 0)) if abs(s) < 5 else 11; b.bar(o * (R + 1.8) + q * s + [0, 0, 4], o * (R + 1.8) + q * s + [0, 0, h], .7, plain("#3A3D54", .4), m=8, casts=False)
    for z in (9, 25): b.bar(o * (R + 2) + q * -(6.4 if z < 20 else 7.4) + [0, 0, z], o * (R + 2) + q * (6.4 if z < 20 else 7.4) + [0, 0, z], .7, plain("#3A3D54", .4), m=8, casts=False)
    return b


def security():
    b = Building(); w = 11; y = -w; red = plaster("#C8362E"); wh = plain("#FFF6EA"); b.box(-w - 3, w + 3, y - 4, w + 3, 0, 2.4, stone(STONE)); b.box(-w, w, y, w, 2.4, 50, red); belt(b, -w, w, y, w, 22, 1.8, wh, .8)
    for x, q in ((-w - .5, y - .5), (w - 1.3, y - .5), (-w - .5, w - 1.3)): b.box(x, x + 1.8, q, q + 1.8, 2.4, 50, wh)
    b.door("front", y, 0, 2.4, 15, 17, 0, wood("#FFF6EA", 3.8, across=True), frame="#F2B93C", rim=1.4); b.window("left", -w, 0, 7, 8, 10, 0, bars=(2, 2)); b.window("left", -w, 0, 31, 6, 10, 1., bars=(2, 2)); W = w + 5; b.box(-W, W, -W, W, 50, 52.6, wood("#8A5A34", 4)); b.box(-w + 1, w - 1, y + 1, w - 1, 52.6, 66, pane(50, 69, bars=(0, 0, 5, 40), frame="#C8362E", width=1.2))
    for z in (55.6, 59): b.box(-W, W, -W, -W + 1, z, z + 1.1, wh); b.box(-W, -W + 1, -W, W, z, z + 1.1, wh)
    [b.box(x - .7, x + .7, q - .2, q + 1.2, 52.6, 60, wh) for x, q in ((-W + .8, -W), (0, -W), (W - .8, -W), (-W + .8, 0), (-W + .8, W - 1))]; b.hip(-w, w, y, w, 66, 11, copper("#5FC0A4", "#4FA88E", 5, .7), 14.6, 14.6, over=4); b.bar((0, 0, 77), (0, 0, 84), .8, GOLD); b.ball((0, 0, 85), 1.8, GOLD)
    x = 7.6; [b.bar((x + s, y - 7, 2.4), (x + s, y - 5.4, 51), .6, plain("#4A4F5C", .2), m=10) for s in (-2.2, 2.2)]; [b.bar((x - 2.2, y - 7 + 1.6 * (z - 2.4) / 48, z), (x + 2.2, y - 7 + 1.6 * (z - 2.4) / 48, z), .5, plain("#4A4F5C", .2), m=8, casts=False) for z in np.arange(5, 50, 4)]
    q = (-3, y - 6); b.path([(-3, y, 47), (-3, y - 6, 47)], 1, BLACK); b.turn(*q, [(5.4, 34.6), (4.6, 36.4), (3.4, 41), (2.2, 44), (.01, 45)], GOLD); b.bar((*q, 44), (*q, 47), .6, BLACK); b.ball((*q, 34.2), 1.5, BLACK); return b


# ---- Assistant to meetings
def assistant():
    b = Building(); w, d = 17, 12; y = -d; vio = brick("#7E62A8", "#CDBFE0"); wh = plain("#FFF6EA"); b.box(-w - 2, w + 2, y - 3, d + 1, 0, 2.4, stone(STONE)); b.box(-w, w, y, d, 2.4, 25, vio); b.door("front", y, 10, 2.4, 8, 16, .5, wood("#F2B93C", 3)); b.window("front", y, -6, 9, 9, 10, 1., bars=(2, 2)); b.window("left", -w, 0, 9, 8, 10, 1., bars=(2, 2))
    W, D = w + 4, d + 4; b.box(-W, W, -D, D, 25, 28, wh); lit = plain("#FFE9A8", 0, .02, .3); b.face([(-W + 1, D - 1, 28), (W - 1, D - 1, 28), (W - 1, D - 1, 51), (-W + 1, D - 1, 51)], lit, casts=False)
    b.box(-10, 15, 3, 8, 28, 34, wood("#8A5A34", 4)); [b.bar((q, 2, 33), (q + (3 if i % 2 else -2), 0, 45), .9, STEEL, m=10) or b.ball((q + (3 if i % 2 else -2), 0, 45), 1.9, plain(("#E8402F", "#3E8FB8", "#66AE6E", "#E8402F", "#F2B93C")[i], .4)) for i, q in enumerate((-7, -2, 3, 8, 13))]
    x, q = -12, -3; b.turn(x, q, [(4.6, 28), (4.2, 37), (2.4, 40)], plain("#2F5F9E")); b.bar((x + 2, q - 2, 37.4), (x + 8, q - 1, 42), 1.4, plain("#2F5F9E")); b.ball((x, q, 43), 3.8, plain("#EDB48C", .1, .02), 1.05); b.turn(x, q, [(3.9, 44.6), (4.5, 47.4)], plain("#D8402F"), lid=plain("#D8402F"), m=40); [b.ball((x + e, q - 3.7, 43.2), .6, plain("#33261E", .4), casts=False) for e in (-.6, 2)]
    for s, c, k in (("left", 0, -W + 1), ("front", 0, -D + 1)):
        L_ = D - 1 if s == "left" else W - 1; n = 3 if s == "left" else 4
        for i in range(n + 1): a = -L_ + 2 * L_ * i / n; e = b.on(s, k, a, 28); b.bar(e, b.on(s, k, a, 51), 1, wh, m=10)
        b.bar(b.on(s, k, -L_, 31), b.on(s, k, L_, 31), .8, wh, m=8)
        b.face([b.on(s, k, a, z, .3) for a, z in ((-L_, 28), (L_, 28), (L_, 51), (-L_, 51))][::1 if s == "front" else -1], plain("#C9F0F6", .8, .02, .3), clear=.16, casts=False, edge=0, shade=False)
    b.hip(-W, W, -D, D, 51, 10, shingle("#F08A3C", "#D9702C", 4.2, 3.6), 15, 13, over=2.6, top=plain("#D9702C")); b.bar((W + 3, 4, 26), (W + 3, 4, 78), 1.5, wh); b.solid([(W + 3, 2, 70), (W + 3, 2, 76), (W + 21, 2, 82), (W + 21, 2, 76)], (0, -1, 0), plain("#E8402F", .2), end=stripes("#E8402F", "#FFF6EA", 6)); b.ball((W + 3, 1, 72.6), 2.6, plain("#5DE08A", .5, .02, .5)); b.ball((W + 3, 4, 79), 1.7, GOLD); return b


def search():
    b = Building(); water = plain("#58C3DC", .6, .1, .05); R = 21; z = 7; d = unit([.62, -.78, 0]); q = np.array([-d[1], d[0], 0]); P = lambda a, e, h: d * a + q * e + [0, 0, h]
    b.solid([P(a, e, 0) for a, e in ((-27, -20), (-12, -28), (30, -14), (60, -11), (64, 0), (60, 11), (30, 14), (-12, 28), (-27, 20))], (0, 0, .8), water, side=water, end=water, edge=0)
    for a in (56, 44, 32): [b.bar(P(a, s * 4, 0), P(a, s * 4, z), 1.4, wood("#8A5A34", 3)) for s in (1, -1)]
    [b.bar(around(LOOK + e, R - 1, 0), around(LOOK + e, R - 1, z), 1.6, wood("#8A5A34", 3)) for e in (-1.4, -.7, 0, .7, 1.4)]
    b.turn(0, 0, [(R + 2, z), (R + 2, z + 2.6)], GOLD, lid=wood("#D9A05C", 5)); g = pane(z, z + 20, warm="#4FA9CC", deep="#2F7FA8", cold=0.); b.turn(0, 0, [(R - 2, z + 2.6), (R - 2, z + 14)], g)
    for k in range(18):
        a = math.tau * k / 18
        if math.cos(a) > .02: b.bar(around(LOOK + a, R - 1.8, z + 2.6), around(LOOK + a, R - 1.8, z + 14), .7, GOLD, m=8)
    top = z + 14; b.turn(0, 0, [(R - 1, top), (R + 2.6, top + 1), (R + 2.6, top + 4), (R - .6, top + 5)], GOLD); sky = lambda u, v: (mix(mix(flat("#3FA9D8", u), flat("#8FD8F0", u), np.clip((v + u) / 50 + .45, 0, 1)), np.ones(u.shape + (3,), F), step(.4, .6, np.sin((u - v) * .16 + 1)) * .4), 0 * u, .9, .0); b.round(0, 0, top + 4.6, R - .8, sky, casts=False)
    b.turn(0, 0, [(R - 1, top + 4.5), (R - .6, top + 5)], GOLD); L0, L1 = R + 1, 60; hand = wood("#C8402F", 4, across=True); b.solid([P(L0, -6, z), P(L1, -6, z), P(L1 + 4, 0, z), P(L1, 6, z), P(L0, 6, z)], (0, 0, 3), hand, side=hand, end=hand); b.solid([P(L0 - 1, -7, z), P(L0 + 5, -7, z), P(L0 + 5, 7, z), P(L0 - 1, 7, z)], (0, 0, 4.4), GOLD); return b


def downloads():
    b = Building(); m = lambda u, v: (flat("#C9D6DE", u) * (1 + .05 * cloudy(u, v, 3, 1))[..., None], .7 * np.sin(v * 1.5), .6, 0); x, y = -6, 5; R = 15.5; b.turn(x, y, [(R + 3, 0), (R + 3, 3)], stone(STONE), lid=stone(STONE)); b.turn(x, y, [(R, 3), (R, 52)], m)
    for z in (17, 36): b.turn(x, y, [(R + .7, z), (R + .7, z + 2.6)], plain("#2F6FB0", .4))
    b.turn(x, y, [(R + 1.4, 52), (R + 1.4, 54.6)], plain("#FFF6EA")); dome(b, x, y, 54.6, R + .6, 13, copper("#3F86CC", "#2F6CAE", 6, .6)); b.turn(x, y, [(3, 67), (3, 71)], plain("#FFC93A"), lid=plain("#FFC93A")); s = around(LOOK - .75, 1, 0)
    o = around(LOOK + .3, 1, 0); q = np.array([-o[1], o[0], 0]); k = np.array([x, y, 0]); P = lambda e, p, z: k + o * e + q * p + [0, 0, z]
    for g in np.arange(6, 50, 4): b.bar(k + s * (R + 2) + [-2.4, 0, g], k + s * (R + 2) + [2.4, 0, g], .6, plain("#FFC93A"), m=8)
    [b.bar(k + s * (R + 2) + [e, 0, 3], k + s * (R + 2) + [e, 0, 55], .7, plain("#FFC93A"), m=8) for e in (-2.4, 2.4)]
    gold = lambda u, v: (flat("#F5BE3C", u) * (1 + .22 * cloudy(u, v, .9, 3))[..., None], 1.1 * cloudy(u, v, .9, 3), .1, .05); red = plain("#E8402F", .3); c = P(R + 17, 0, 0); b.box(c[0] - 13, c[0] + 13, c[1] - 9, c[1] + 9, 5, 15, red, top=dark)
    for e in (-8, 8): b.bar((c[0] + e, c[1] - 9, 4.4), (c[0] + e, c[1] - 11, 4.4), 4.4, BLACK, m=36); b.bar((c[0] + e, c[1] - 11, 4.4), (c[0] + e, c[1] - 11.4, 4.4), 1.8, plain("#FFC93A"), m=20)
    b.bar((c[0] - 13, c[1] + 4, 4.4), (c[0] - 15, c[1] + 4, 4.4), 4.4, BLACK, m=36); b.turn(c[0], c[1], [(11.6, 14.6), (9.4, 18), (5, 22), (.01, 24.6)], gold); b.bar(P(R - 1, 0, 37), P(R + 13, 0, 28), 4.4, plain("#2F6FB0", .4)); b.bar(P(R + 13, 0, 28.4), P(R + 16, 0, 24), 4.8, GOLD); b.bar(P(R + 16, 0, 25), P(R + 17, 0, 19), 3, gold, r2=3.8, casts=False); return b


def cloud():
    b = Building(); m = lambda u, v: (flat("#A9D6F4", u) * (1 + .03 * cloudy(u, v, 5, 1))[..., None], .12 * cloudy(u, v, 6, 1), .45, .10); leg = plain("#F0803C", .2); b.turn(0, 0, [(27, 0), (26, 2)], grass(), lid=grass()); F_ = ((15, 9), (-15, 9), (15, -9), (-15, -9))
    for x, y in F_[:2]: b.bar((x * 1.15, y * 1.15, 1.6), (x * .9, y * .9, 40), 1.7, leg)
    b.bar((0, 0, 2), (0, 0, 42), 3.2, plain("#FFF6EA", .2))
    for x, y in F_[2:]: b.bar((x * 1.15, y * 1.15, 1.6), (x * .9, y * .9, 40), 1.7, leg)
    for (x0, y0), (x1, y1) in ((F_[1], F_[3]), (F_[3], F_[2])): b.bar((x0 * 1.1, y0 * 1.1, 9), (x1 * .97, y1 * .97, 29), .8, leg, m=8); b.bar((x1 * 1.1, y1 * 1.1, 9), (x0 * .97, y0 * .97, 29), .8, leg, m=8)
    for c, r_, s in (((13, 8, 52), 14, .9), ((-12, 9, 52), 13, .9), ((3, 5, 61), 17, .95), ((-22, 1, 46), 11.5, .86), ((23, -1, 46), 12, .86), ((-9, -5, 48), 15, .85), ((9, -7, 48), 15.5, .85)): b.ball(c, r_, m, s)
    x = -5; [b.bar((x + e, -20, 1.6), (x + e, -19.4, 46), .8, plain("#FFC93A"), m=8) for e in (-2.6, 2.6)]; [b.bar((x - 2.6, -20, z), (x + 2.6, -20, z), .7, plain("#FFC93A"), m=8, casts=False) for z in np.arange(5, 46, 4)]; b.bar((17, -17, 40), (17, -17, 28), 1.6, STEEL); b.bar((17, -17, 34), (20.6, -18.6, 34), 2.4, plain("#E8402F", .4)); b.ball((17, -17, 23), 2, plain("#4FB8E8", .8, .02, .1), 1.3); return b


def flower(b, x, y, z, c, r=1.5):
    b.bar((x, y, 0), (x, y, z), .45, plain("#4E8A3C"), m=6, casts=False); b.ball((x, y, z), r, plain(c, .1, .03), casts=False)


def home():
    b = Building(); wall = plaster("#F09AA8"); w = 19; d = 13; y = -d
    def straw(u, v): k = cloudy(u * 3.2, v * .35, 1.4, 3); e = np.abs(v % 9 - 4.5) < .5; return flat("#DDA94A", u) * (1 + .17 * k - .16 * e)[..., None], .7 * k, .08, 0
    b.solid([(-29, y - 17, 0), (28, y - 17, 0), (28, d + 3, 0), (-29, d + 3, 0)], (0, 0, 2), grass(), side=grass(), end=grass()); b.solid([(-3, y - 17, 2), (5, y - 17, 2), (5, y, 2), (-3, y, 2)], (0, 0, .3), stone("#E3CDA6"), end=stone("#E3CDA6", "#B0966C", 5, 4)); b.box(-w, w, y, d, 2, 23, wall)
    b.gable(-w, w, y, d, 23, 19, straw, wall, over=4, thick=3.4, trim=plain("#C08A3C", 0, .15)); b.bar((-w - 4, 0, 45), (w + 4, 0, 45), 2.2, plain("#C08A3C", 0, .15)); i, j = len(b.pieces), len(b.stops); b.box(7, 14, -2, 5, 36, 58, stone("#C98A6A", "#8E5A42", 4, 3)); b.box(6, 15, -3, 6, 57, 60, trim); b.lean(i, j, .13, 40); smoke(b, 13, 1, 65, .85, 3)
    b.window("front", y, -11, 9, 8, 9, 0, bars=(2, 2), sill="#3E8FB8"); b.window("front", y, 12, 9, 8, 9, 0, bars=(2, 2), sill="#3E8FB8"); b.door("front", y, 1, 2, 8.4, 16, 1., wood("#3E8FB8", 3)); b.ball((3.4, y - 1.6, 10), .8, GOLD); b.window("left", -w, 0, 9, 9, 9, 0, bars=(2, 2))
    for x, c in ((-16, "#E8402F"), (-12.6, "#FFC93A"), (-9, "#8A5FB0"), (-6, "#E8402F"), (8, "#FFC93A"), (11.4, "#E8402F"), (15, "#8A5FB0")): flower(b, x, y - 5, 6.6, c, 1.7)
    q = y - 15; fence(b, -28, -5, q, 8.4, 6, z=2); fence(b, 7, 27, q, 8.4, 5, z=2); [b.box(e - 1, e + 1, q - 1, q + 1, 2, 13, trim) for e in (-4, 6.4)]; return b


def people():
    b = Building(); b.box(-31, 31, -15, 13, 0, 2.4, stone(STONE)); rows = ((20, 9.4, 40, "#4F8FD0", -.05, "hip", shingle("#F0B63C", "#D9982C", 3.6, 3.2)), (0, 9.4, 49, "#F7C548", .015, "step", None), (-20, 9.4, 37, "#EE7358", .06, "gable", shingle("#3E8F7C", "#2F7566", 3.6, 3.2)))
    for x, w, h, c, k, kind, rf in rows:
        i, j = len(b.pieces), len(b.stops); wall = plaster(c); y = -10; b.box(x - w, x + w, y, 10, 2.4, h, wall)
        if kind == "hip": b.hip(x - w, x + w, y, 10, h, 12, rf, 9.6, 10, over=1.6); b.ball((x, 0, h + 15), 1.7, GOLD)
        elif kind == "gable": b.gable(x - w, x + w, y, 10, h, 13, rf, wall, along="y", over=1.6)
        else: prof = [(-w, h - 2), (w, h - 2), (w, h + 4), (5.6, h + 4), (5.6, h + 9), (2.8, h + 9), (2.8, h + 13), (-2.8, h + 13), (-2.8, h + 9), (-5.6, h + 9), (-5.6, h + 4), (-w, h + 4)]; b.gable(x - w, x + w, y + 1, 10, h, 10, shingle("#C8503C", "#A83E2E", 3.6, 3.2), wall, along="y", over=.6); b.solid([(x + p, y + 1, z) for p, z in prof], (0, -2, 0), wall, side=trim, end=wall)
        f = y - 1 if kind == "step" else y; f and b.door("front", f, x + 3.4 * (1 if kind != "gable" else -1), 2.4, 6.4, 13, .7, wood({"hip": "#D8402F", "step": "#2F6FA8", "gable": "#F2C04A"}[kind], 2.6), rim=1)
        for z in ((20, 31) if h < 45 else (20, 31, 42)): [b.window("front", f, x + e, z, 4.8, 6.8, .4, bars=(2, 2), rim=.9) for e in (-4, 4)]
        if kind == "gable": b.window("front", f, x, h + 1.6, 4.6, 4.6, round_=True, bars=None, rim=.9); [b.window("left", x - w, 0, z, 6, 7, .4, bars=(2, 2), rim=.9) for z in (9, 22)]
        b.lean(i, j, k, 2.4)
    return b


def pets():
    b = Building(); w = 17; d = 14; y = -d; wall = wood("#F7C040", 4.6, across=True); wh = plain("#FFF9EA"); b.box(-w - 5, w + 5, y - 14, d + 2, 0, 2, grass()); b.box(-w, w, y, d, 2, 29, wall); b.gable(-w, w, y, d, 29, 19, shingle("#3F86CC", "#2F6CAE", 5, 4.4), wall, along="y", over=3.4, thick=2.4, trim=wh)
    b.door("front", y, 0, 2, 20, 27, 1., dark, rim=2, out=1.2, inset=4); fur, pale, ink = plain("#B0713C", .05, .08), plain("#F6DDB4", .05, .06), plain("#2A211C", .5); f = y - 5; k = dict(casts=False)
    b.ball((0, f + 1, 9), 7.6, fur, 1.0); [b.ball((s * 4.6, f - 6, 4), 3, pale, .8) for s in (1, -1)]; b.ball((0, f - 2, 20), 7.8, fur, .95)
    for s in (1, -1): i, j = len(b.pieces), len(b.stops); b.ball((s * 7.8, f - 2.6, 19), 3, plain("#7A4624", .05, .08), 1.9)
    b.ball((0, f - 8, 17.4), 4.4, pale, .82, **k); b.ball((0, f - 12, 19.2), 1.7, ink, .8, **k); [b.ball((s * 3, f - 9, 22.4), 1.25, ink, **k) for s in (1, -1)]; b.solid([(x, f - 11.4, z) for x, z in ((-1.4, 14.6), (1.4, 14.6), (1.2, 11.6), (0, 10.8), (-1.2, 11.6))], (0, -.7, 0), plain("#F0708A", .3), end=plain("#F0708A", .3), **k)
    b.path([around(a, 7, 12.4, 0, f - .4) for a in np.linspace(-math.pi + .3, -.3, 12)], 1.1, plain("#E8402F", .2), m=10, **k); b.ball((0, f - 8.4, 11), 1.8, GOLD, **k); b.window("left", -w, 0, 11, 8, 8, round_=True, bars=(2, 2)); x, q = 16, y - 9; b.turn(x, q, [(5.6, 2), (4.6, 6.4)], plain("#E8402F", .4), lid=plain("#8A4E2C", 0, .4)); return b


def palm(b, x, y, z, h, s=1.):
    b.bar((x, y, z), (x + 1.5, y, z + h), 1.5 * s, wood("#8A5A34", 1.4, across=True), r2=1.0 * s, casts=False)
    for i, a in enumerate(sorted(np.arange(9) * math.tau / 9, key=lambda a: math.cos(a - LOOK))): p = [np.array([x + 1.5, y, z + h]) + around(a, 11 * s * t, 5 * s * math.sin(t * 2.5) - 5 * s * t * t) for t in np.linspace(0, 1, 6)]; [b.bar(c, e, (1.9 - .28 * k) * s, plain(("#3F9A4C", "#5CB85A")[i % 2], .1, .04), r2=(1.62 - .28 * k) * s, casts=False, m=10) for k, (c, e) in enumerate(zip(p, p[1:]))]


def plants():
    b = Building(); R = 24; wh = plain("#FFFDF4", .3); b.turn(0, 0, [(R + 4, 0), (R + 4, 2)], stone(STONE), lid=stone(STONE)); b.turn(0, 0, [(R, 2), (R, 9)], brick("#C2694A")); b.round(0, 0, 9, R, plain("#6A4A34", 0, .4)); z = 9; H = 24; T = z + H; hd = 20
    rib = lambda a: [around(LOOK + a, R, z), around(LOOK + a, R, T)] + [around(LOOK + a, max(R * math.cos(t), .5), T + hd * math.sin(t)) for t in np.linspace(.12, math.pi / 2, 12)]; ang = [math.tau * (k + .5) / 14 for k in range(14)]
    g = lambda u, v: (mix(flat("#A8E4E0", u), flat("#EDFDFB", u), step(.35, .6, np.sin(u * .22 + v * .1))), 0 * u, .8, .15); [b.path(rib(a), .7, plain("#B9DAD2"), m=6, casts=False) for a in ang if math.cos(a) < 0]
    palm(b, 7, 9, z, 28, 1.1); palm(b, -11, 6, z, 21, 1.05); leaf(b, 12, -3, z + 3, 6, "#3F9A4C"); palm(b, 3, -7, z, 14, .95); leaf(b, -10, -9, z + 3, 5.6, "#6FBF4E"); [b.ball((x, y, z + 5), 2, plain(c), casts=False) for x, y, c in ((-3, -15, "#F0708A"), (12, -12, "#FFC93A"), (2, -17, "#E8402F"))]
    b.turn(0, 0, [(R, z), (R, T)], g, clear=.20, shade=False, casts=False); b.turn(0, 0, [(max(R * math.cos(t), .01), T + hd * math.sin(t)) for t in np.linspace(0, math.pi / 2, 16)], g, clear=.24, shade=False, casts=False)
    for a in ang: (math.cos(a) > 0) and b.path(rib(a), .85, wh, m=8, casts=False)
    for h, r_, k in ((z + .4, R, 1.3), (z + 13, R, .8), (T, R + .4, 1.5), (T + hd * .7, R * .714, .9)): b.path([around(LOOK + a, r_, h) for a in np.linspace(-1.75, 1.75, 40)], k, wh, m=8, casts=False)
    b.turn(0, 0, [(6, T + hd - .8), (6, T + hd + 5)], wh, lid=wh); dome(b, 0, 0, T + hd + 5, 6.6, 4.4, copper("#5FC0A4", "#4FA88E", 3, .5)); b.ball((0, 0, T + hd + 10.6), 1.7, GOLD); o = around(LOOK, 1, 0); q = np.array([-o[1], o[0], 0]); P = lambda p, h, e: o * (R + e) + q * p + [0, 0, h]
    for grow, m, e in ((1.8, wh, 3), (0, wood("#3E8A5C", 3), 3.4)): b.solid([P(p, h, -2) for p, h in b.hole("front", 0, 0, 2, 10, 19, 1., grow)], o * (e + 2), m, end=m, casts=grow > 0)
    return b


def sleep():
    b = Building(); w = 24; d = 15; y = -d; wall = plaster("#B06A9C"); cols = [rgb(c) for c in ("#3A4C94", "#4A62B4", "#2F3F80", "#5A73C4")]
    def quilt(u, v):
        a, c = np.floor(u / 7), np.floor(v / 7); i = ((a * 3 + c * 5 + a * c) % 4).astype(int); t = np.stack(cols)[i]; f = np.minimum(np.abs(u / 7 - np.round(u / 7)), np.abs(v / 7 - np.round(v / 7))) * 7; e = step(.45, .3, f) * (np.sin((u + v) * 4) > -.2); star = step(1.35, 1.15, np.abs((u / 7 - a - .5) * 7) + np.abs((v / 7 - c - .5) * 7)) * (i == 1)
        return mix(mix(t, flat("#C9D6F4", u), e * .7), flat("#FFD65A", u), star), -1.5 * step(1.2, 0, f), .08, .03
    b.box(-w - 3, w + 3, y - 7, d + 1, 0, 2, grass("#5E8A5A")); b.box(-w, w, y, d, 2, 16, wall); prof = [(y - 5, 13), (y - 2.6, 19.6), (y + 2, 27), (y + 8, 33), (0, 36), (d - 8, 33), (d - 2, 27), (d + 3, 19), (d + 5, 13)]; ex = w + 4
    for x, s in ((-ex + 4, 1),): b.solid([(x, p, q) for p, q in prof], (2, 0, 0), wall)
    for (p0, q0), (p1, q1) in list(zip(prof, prof[1:]))[::-1]: b.solid([(-ex, p0, q0), (ex, p0, q0), (ex, p1, q1), (-ex, p1, q1)], (0, .4, 1.8), plain("#26336A"), end=quilt, edge=.2)
    for x in (12, -11):                                                                                 # dormers like tired eyes
        f = y - 1.6; arc = [(x + 8 * math.cos(t), 19 + 8.6 * math.sin(t)) for t in np.linspace(0, math.pi, 24)]; b.solid([(p, y + 9, q) for p, q in arc], (0, -10.6, 0), plain("#3F55A4"), side=plain("#3F55A4", .1), end=plain("#FFF6EA"), edge=.3)
        low = [(x + 6.4 * math.cos(t), 20 + 6.4 * math.sin(t)) for t in np.linspace(0, math.pi, 24)]; b.face([(p, f - .1, q) for p, q in low], pane(18, 28, warm="#FFD66A"), casts=False, edge=0); lid = [(x + 6.4 * math.cos(t), 20 + 6.4 * math.sin(t)) for t in np.linspace(.42, math.pi - .42, 20)]; b.solid([(p, f - .1, q) for p, q in lid], (0, -1, 0), plain("#8C9BD8", .1), end=plain("#8C9BD8", .1), casts=False); b.box(x - 7.6, x + 7.6, f - 2, f, 18, 19.8, plain("#FFF6EA"))
    b.door("front", y, 0, 2, 8.4, 11, .6, wood("#F2B93C", 3)); b.window("left", -w, 0, 5, 8, 7, .5, bars=(2, 1)); b.box(17, 22, 0, 6, 33, 43, brick("#8A5FA8", "#C9B4DC")); b.box(16, 23, -1, 7, 42, 44, trim); smoke(b, 19, 2, 48, .7, 3, c="#DCE4FA"); return b


def calm():
    b = Building(); water = lambda u, v: (mix(flat("#4FB0BC", u), flat("#9CDDE0", u), step(.2, .4, np.sin(np.hypot(u, v * 1.) * .8) * .6 + .3 * cloudy(u, v, 3, 2))), 0 * u, .8, .06); b.turn(0, -3, [(34, 0), (34, 3)], stone("#A9A4B8", "#7D788E", 6, 3), lid=stone("#A9A4B8", "#7D788E", 6, 6)); b.round(0, -3, 3.1, 30.6, water, casts=False); wd = wood("#7A4A34", 3); w, d = 15, 11; y = -d
    [b.bar((x, q, 3), (x, q, 13), 1.4, wd) for x, q in ((17, 12), (-17, 12), (17, -13), (0, -13), (-17, -13))]; b.box(-w - 5, w + 5, y - 5, d + 4, 12, 14.4, wood("#B9784A", 4)); lit = pane(8, 42, warm="#FFEDB4", deep="#F7C36A", bars=(0, 14.4, 5, 5.2), frame="#7A4A34", width=.7); b.box(-w, w, y, d, 14.4, 32, lit)
    [b.box(x - 1, x + 1, y - .8, y + 1, 14.4, 33, wd) for x in (-w, -5, 5, w)]; b.box(-w - .8, -w + 1, d - 1, d + 1, 14.4, 33, wd); b.face([(-4, y - .2, 14.4), (4, y - .2, 14.4), (4, y - .2, 30), (-4, y - .2, 30)], plain("#FFF2C4", 0, .02, .4), casts=False)
    b.solid([(-22, y - 5, 3.4), (-14, y - 5, 3.4), (-14, y - 11, 3.4), (-22, y - 11, 3.4)], (0, 0, 1), wood("#B9784A", 4)); curved(b, 0, 0, 33, w + 11, d + 10, 17, shingle("#7FA048", "#66863A", 4.4, 3.8), inx=.52, iny=.94, edge_=wd)
    for x, q, r_, c in ((17, -24, 4.6, 1), (8, -29, 3.6, 0), (24, -16, 3.4, 0), (-6, -29, 4, 1)):
        b.solid([around(a, r_, 3.3, x, q) for a in np.linspace(.4, math.tau - .1, 20)] + [(x, q, 3.3)], (0, 0, .5), plain("#4E9A4C"), end=plain("#5CAE56"))
        if c: [b.ball(around(a, 1.3, 5, x, q), 1.4, plain("#F59AB8", .1), 1.1, casts=False) for a in (2, .5, 3.6, 5.2)]; b.ball((x, q, 5.8), 1, plain("#FFD65A"), casts=False)
    return b


def sports():
    b = Building(); n = 7; b.box(-33, 33, -22, 24, 0, 3, stone("#D9C4A0")); gr = lambda u, v: (flat("#4FA84A", u) * (1 + .11 * np.sign(np.sin(u * math.pi / 6)) + .05 * cloudy(u, v, .8, 3))[..., None], .5 * cloudy(u, v, .7, 3), .02, 0); b.face([(-32, -21, 3.1), (32, -21, 3.1), (32, 2, 3.1), (-32, 2, 3.1)], gr, casts=False); wl = plain("#FFFFFF")
    for x0, x1, y0, y1 in ((-30, 30, -19.8, -19), (-30, 30, -.8, 0), (-30, -29.2, -19.8, 0), (29.2, 30, -19.8, 0), (-.4, .4, -19.8, 0)): b.face([(x0, y0, 3.2), (x1, y0, 3.2), (x1, y1, 3.2), (x0, y1, 3.2)], wl, casts=False, edge=0)
    b.path([(5 * math.cos(t), -10 + 5 * math.sin(t), 3.2) for t in np.linspace(0, math.tau, 28)], .35, wl, m=6, casts=False); col = ("#E8402F", "#F7C043", "#3F86CC", "#E8402F", "#F7C043", "#3F86CC", "#E8402F")
    [b.bar((x, 23, 3), (x, 25, 50), 1.5, plain("#F2EFE8")) for x in (28, 9, -9, -28)]
    for i in range(n - 1, -1, -1):
        y0 = 3 + 2.8 * i; z = 6 + 3.7 * (i + 1); b.box(-30, 30, y0, 24, 3, z, plaster("#E9DDC8")) if i == n - 1 else b.box(-30, 30, y0, y0 + 2.9, 3, z, plaster("#E9DDC8"))
        for k in range(12): x = -27.4 + 5 * k; b.box(x - 1.9, x + 1.9, y0 + .8, y0 + 2.6, z, z + 2.8, plain(col[(i + k // 4) % 3], .3)) if k not in (4, 7) else None
    prof = [(27, 47), (18, 50), (8, 51), (-2, 49)]; roof = plain("#F8F6F0", .2, .02); [b.solid([(-33, p0, q0), (33, p0, q0), (33, p1, q1), (-33, p1, q1)], (0, 0, 2), plain("#3F86CC"), end=stripes("#F8F6F0", "#DCE6EC", 6), edge=.2) for (p0, q0), (p1, q1) in list(zip(prof, prof[1:]))]
    x = -27; g = plain("#FFFFFF", .3); [b.bar((x, q, 3), (x, q, 12), .8, g) for q in (-5, -16)]; b.bar((x, -5, 12), (x, -16, 12), .8, g); b.ball((9, -15, 6.6), 3.4, plain("#FFF9EA", .3)); [b.ball((9 + e, -17.4 + abs(e) * .3, 6.8 + h), 1.15, plain("#2B2A30", .3), casts=False) for e, h in ((0, 0), (-1.8, 2), (1.8, 2), (-1.5, -2), (1.9, -1.6))]; return b


def work():
    b = Building(); b.box(-21, 21, -19, 17, 0, 2.4, stone(STONE)); fr, gl = "#3F7FC8", "#2F4F74"
    def lit(seed, cx, cz, nx, nz, on):
        def m(u, v):
            a, c = np.floor((u - cx) / 5), np.floor((v - cz) / 6); i = np.abs((u - cx) / 5 - a - .5); j = np.abs((v - cz) / 6 - c - .5); w_ = step(.36, .32, np.maximum(i, j)); h = np.modf(np.abs(np.sin(a * 12.99 + c * 78.23 + seed) * 43758.5))[0] < on; g = np.where(h[..., None], flat("#FFD66A", u), flat("#8FC7E4", u) * .8); return mix(flat(fr, u) * (1 + .05 * cloudy(u, v, 2, 1))[..., None], g, w_), -.8 * w_, .5 * w_ * ~h, .4 * w_ * h
        return m
    top = plain("#6FA8E0"); wh = plain("#F4F1E8")
    for k, (x0, x1, y0, y1, z0, z1) in enumerate(((-17.5, 17.5, -15, 15, 2.4, 28.4), (-12.5, 12.5, -10, 10, 30, 54), (-7.5, 7.5, -7.5, 5, 55.6, 73.6))): b.box(x0, x1, y0, y1, z0, z1, lit(k, x0, z0, 0, 0, .5), left=lit(k + 5, -y1, z0, 0, 0, .4), top=top); b.box(x0 - .9, x1 + .9, y0 - .9, y1 + .9, z1, z1 + 1.6, wh, top=top)
    b.bar((0, -1, 75), (0, -1, 90), 1, wh, r2=.5); b.ball((0, -1, 90), 1.6, plain("#FF4A38", .4, 0, .4)); leaf(b, 14.6, -12, 31, 2.6); leaf(b, -14.8, -12.6, 31, 2.6); b.box(-6, 6, -20, -15, 13, 15, plain("#F08A2C", .2)); b.door("front", -15, 0, 2.4, 9, 10, 0, pane(0, 14, bars=(0, 0, 4.5, 30)), rim=1); return b


def gifts():
    b = Building(); w = 18; y = -w; wall = plaster("#F28AB2"); band = plain("#F7C23C", .5, .03); b.box(-w - 2, w + 2, y - 3, w + 2, 0, 2.4, stone(STONE)); b.box(-w, w, y, w, 2.4, 33, wall); z = 35; e = w + 3; H = 18; b.box(-e, e, -e, e, 32, z, plain("#FFF6EA")); mg = plain("#C43A86", .2, .04); t_ = np.array([0, 0, z + H]); C = [np.array(c) for c in ((-e, -e, z), (e, -e, z), (e, e, z), (-e, e, z))]
    for i in (2, 1, 3, 0): p, q = C[i], C[(i + 1) % 4]; b.face([p, q, t_], mg); m = (p + q) / 2; s = unit(q - p) * 4; o = unit(np.cross(q - p, t_ - p)) * .8; k = 4 / e; b.face([m - s + o, m + s + o, m + s * .0 + (t_ - m) * (1 - 0) + o], band, casts=False, edge=0) if 0 else b.face([m - s + o, m + s + o, m + (t_ - m) * (1 - k) + s + o, t_ + o, m + (t_ - m) * (1 - k) - s + o], band, casts=False, edge=.4)
    b.box(-w - .9, -w, -4, 4, 2.4, 32.6, band); b.box(-4, 4, y - .9, y, 2.4, 32.6, band); b.box(-4, 4, -e - .8, -e, 32, z, band); b.box(-e - .8, -e, -4, 4, 32, z, band); b.door("front", y - .9, 0, 2.4, 7, 14, 1., wood("#C43A86", 2.4), rim=1.1)
    [b.window("front", y, x, 12, 6.6, 9, .5, bars=(2, 2)) for x in (-10.8, 10.8)]; [b.window("left", -w, x, 12, 6.6, 9, .5, bars=(2, 2)) for x in (-10.6, 10.6)]; h = z + H; c = np.array([0, 0, h + 1]); s = RIGHT
    for g in (1, -1):
        loop = lambda k: [c + s * g * (11 * k * (1 - math.cos(t)) * .75) + np.array([0, 0, 1]) * 7.4 * k * math.sin(t) * (.55 + .45 * (1 - math.cos(t)) / 2) + np.array([0, 0, 5 * k * (1 - math.cos(t)) / 2]) for t in np.linspace(0, math.tau, 40, False)]; b.solid(loop(1), EYE * 3, band, edge=.8); b.solid([p + EYE * 3.1 for p in [q_ * .55 + (c + s * g * 9.4 + [0, 0, 3.3]) * .45 for q_ in loop(1)]], EYE * .1, plain("#B9802A"), casts=False, edge=0, shade=False)
        b.solid([c + EYE * 2, c + s * g * 4 + EYE * 2, c + s * g * 13 + [0, 0, -9.6] + EYE * 5, c + s * g * 9.4 + [0, 0, -9.4] + EYE * 5, c + s * g * 7 + [0, 0, -12.4] + EYE * 5], EYE * .8, band, edge=.6)
    b.ball(c + EYE * 2.4 + [0, 0, .6], 3.6, band); return b


def tasks():
    b = Building(); br = brick("#C9583C"); w, d = 15, 12; X = -7; y = -d; yel = plain("#FFC21F", .2); pole = plain("#4F9A8C", .3); pl = wood("#D9A05C", 4); b.box(-28, 27, y - 7, d + 2, 0, 2, stone("#D9B98A", "#B08E5E", 14, 12)); m = 21
    for z0, z1 in ((2, 14), (14, 28), (28, 42), (42, 56), (56, 70)): [b.bar((m + e, 4 + f, z0), (m + e, 4 + f, z1), .9, yel, m=8) for e, f in ((2.6, 2.6), (-2.6, 2.6), (2.6, -2.6), (-2.6, -2.6))]; [b.bar((m - 2.6 * s, 1.4, z0), (m + 2.6 * s, 1.4, z1), .6, yel, m=8, casts=False) for s in (1, -1)]; b.bar((m - 2.6, 6.6, z0), (m - 2.6, 1.4, z1), .6, yel, m=8, casts=False)
    b.box(X - w, X + w, y, d, 2, 24, br); b.box(X - w - 1, X + w + 1, y - 1, d + 1, 23.4, 25.6, plain("#F4EAD6")); [b.box(X + x0, X + x1, y0, y1, 25.6, h, br) for x0, x1, y0, y1, h in ((-w, w, d - 3, d, 41), (w - 3, w, y, d, 36), (-w, -w + 3, y, d, 38), (-w, -4, y, y + 3, 33), (4, w, y, y + 3, 36))]
    b.door("front", y, X - 7, 2, 8, 15, .6, wood("#2F6FA8", 3)); b.window("front", y, X + 7, 8, 8, 10, .5, bars=(2, 2)); b.window("left", X - w, 0, 8, 8, 10, .5, bars=(2, 2)); f = y - 5
    for z in (27, 41): b.box(X - w - 3, X + w + 2, f, y - .4, z, z + 1.4, pl)
    [b.bar((X + x, f, 2), (X + x, f, 48), .9, pole, m=10) for x in (-w - 2, 0, w + 1)]; b.bar((X - w - 2, f, 28), (X, f, 41), .6, pole, m=8); b.bar((X, f, 28), (X + w + 1, f, 41), .6, pole, m=8); b.bar((X - w - 2, f, 46.6), (X + w + 1, f, 46.6), .7, pole, m=8)
    z = 70; b.box(m - 4.4, m + 4.4, -.6, 8, z, z + 7, yel); b.face([(m - 3, -.8, z + 1.4), (m + 3, -.8, z + 1.4), (m + 3, -.8, z + 6), (m - 3, -.8, z + 6)], pane(z, z + 8, cold=.8), casts=False, edge=0); tip = -31
    for e, g in ((1.8, 0), (-1.8, 0), (0, 3.6)): b.bar((tip, 4 + e, z + 7.8 + g), (m + 13, 4 + e, z + 7.8 + g), .8, yel, m=8)
    xs = np.linspace(tip, m + 13, 13); [b.bar((p, 2.2 if i % 2 else 4, z + (7.8 if i % 2 else 11.4)), (q, 4 if i % 2 else 2.2, z + (11.4 if i % 2 else 7.8)), .5, yel, m=8, casts=False) for i, (p, q) in enumerate(zip(xs, xs[1:]))]; b.box(m + 8, m + 14, 1, 7, z + 2, z + 8, plain("#8A8F9A")); h = -18
    b.bar((h, 4, z + 7), (h, 4, 60), .5, BLACK, m=8); b.box(h - 6, h + 6, -2, 9, 50, 56, wood("#C8402F", 3)); [b.bar((h + e, -1, 56), (h, 4, 61), .4, BLACK, m=6) for e in (-5, 5)]; return b


def meetings():
    b = Building(); wall = plaster("#EE8A70"); w = 23; d = 12; y = -d; wh = plain("#FFF6EA"); b.box(-w - 2, w + 2, y - 16, d + 1, 0, 2.4, stone(STONE)); b.box(-w, w, y, d, 2.4, 39, wall); belt(b, -w, w, y, d, 18.6, 1.8, wh, .8); roof = shingle("#2F6F56", "#235A45", 4, 3.6); b.hip(-w, w, y, d, 39, 14, roof, 12, 13, over=2.6)
    b.box(-8.6, 8.6, y - 2.4, y + 2, 2.4, 41, wall); b.gable(-9.4, 9.4, y - 2.4, y + 9, 41, 9, roof, wall, along="y", over=1.6, trim=wh); f = y - 2.4; b.disc("front", f, 0, 43.4, 2.8, .8, GOLD, m=32)
    for x in (-16, 16): b.window("front", y, x, 24, 7, 11, .5, bars=(2, 2)); b.window("front", y, x, 6, 7, 9, .5, bars=(2, 2))
    b.window("left", -w, 0, 24, 8, 11, .5, bars=(2, 2)); b.window("left", -w, 0, 6, 8, 9, .5, bars=(2, 2)); b.door("front", f, 0, 21, 9, 15, 1., pane(18, 40, bars=(0, 21, 4.5, 5))); b.door("front", f, 0, 10, 8.4, 9.4, 0, wood("#2F6F8E", 3)) ; b.box(-9.6, 9.6, f - 6, f, 20, 21.8, wh)
    for q in np.linspace(-8.6, 8.6, 8): b.bar((q, f - 5.4, 21.8), (q, f - 5.4, 26), .55, wh, m=8)
    b.box(-9.6, 9.6, f - 6.2, f - 4.8, 26, 27.4, wh); [b.bar((s * 8.4, f - 5, 2.4), (s * 8.4, f - 5, 20), 1.3, wh) for s in (1, -1)]; st = stone("#F3DDB4", "#C9AE80", 6, 2); y0, y1 = f - 12.4, f - 6.4; b.box(-6, 6, y1, f, 2.4, 10, st); n = 5
    for s in (1, -1):                                                                                   # a stair with two arms
        for i in range(n): a, c = 6 + 3 * i, 6 + 3 * (i + 1); h = 10 - 1.55 * (i + 1); b.box(*sorted((s * a, s * c)), y0 + 1, y1 + 1, 2.4, h, st)
    b.box(-6, 6, y0 + 1, y1 + 1, 2.4, 10, st)
    for s in (1, -1): b.solid([(s * 6, y0 + 1, 12.4), (s * 21, y0 + 1, 5.4), (s * 21, y0 + 1, 7.4), (s * 6, y0 + 1, 14.4)], (0, -1.2, 0), wh); b.ball((s * 21, y0 + .4, 8.6), 1.7, GOLD)
    b.box(-6, 6, y0 - .2, y0 + 1, 12.4, 14.4, wh); return b


THINGS = {f.__name__: f for f in (phone, messages, mail, camera, photos, calendar, music, browser, weather, settings, food, bank, maps, clock, video, files, store, notes, calculator, games, health, contacts, wallet, shopping, flights, travel, car, train, fitness, news, books, recorder, podcasts, radio, tv, translate, school, drawing, recipes, coffee, tickets, flashlight, compass, scanner, passwords, security, assistant, search, downloads, cloud, home, people, pets, plants, sleep, calm, sports, work, gifts, tasks, meetings)}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().paint(px)


STYLE = dict(name="A Little Town", has=JOBS, draw=draw, halo=.95)
