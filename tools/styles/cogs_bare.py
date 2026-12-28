"""Cogs and Springs, new: bare works of brushed brass and steel, as behind the dial of a large clock. A sample of 12. Wheels that touch really fit; enamel only on small parts."""
from functools import lru_cache
from metal import *

JOBS = {}
def icon(f): JOBS[f.__name__] = f; return f
RED, GREEN, NAVY, DARK, BRONZE = "#B4232A", "#2E6B4E", "#2B3F6E", "#3A332C", "#7A5B32"


@icon
def phone(b):
    # the ringer of an old telephone under its receiver: two bells, a hammer between them, two coils that pull it to and fro
    b.plate([(38, 34), (70, 34), (78, 48), (101, 88), (101, 99), (7, 99), (7, 88), (30, 48)], BRONZE, ("pearl", 6.5)); b.coil(33, 47, 52, 47, 5.6, 7); b.coil(56, 47, 75, 47, 5.6, 7)
    for x in (30, 78): b.dish(x, 76, 21.5, GOLD, 2.4); b.screw(x, 76, 4, 30 if x < 50 else 120)
    b.rod(54, 47, 54, 60, 2.4); b.ball(54, 61.5, 4.4, STEEL); b.screw(54, 47, 2.6, 80, STEEL)
    b.lathe(2, 101, 106, 101, [(0, 2.6), (1.5, 4), (102.5, 4), (104, 2.6)], BRASS)
    b.lathe(54, 24, 54, 38, [(0, 4), (3, 4), (5, 3), (10, 3), (11, 7), (14, 7)], BRASS)
    for m in (-1, 1): b.tube(bend((54, 29), (54 + m * 12, 28), (54 + m * 19, 23), (54 + m * 20, 9)), 4, BRASS)
    b.lathe(20, 13, 88, 13, [(0, 4), (12, 4.2), (16, 6), (19, 4.6), (49, 4.6), (52, 6), (56, 4.2), (68, 4)], STEEL)
    for x in (15, 93): b.lathe(x, 4, x, 31, [(0, 5), (1.5, 7), (12, 7), (14, 8.4), (18, 10), (22, 13), (25.5, 13), (27, 12)], BRASS); b.lathe(x, 26.5, x, 31, [(0, 13.2), (3.6, 13.2), (4.5, 12)], DARK)


@icon
def messages(b):
    # the key of a telegraph: press the knob, the contact closes; its dots and dashes stand on the foot
    b.plate(box(2, 84, 106, 103, 4), BRASS, ("line", 90), bevel=2.2); b.screw(9.5, 93.5, 3, 20); b.screw(98.5, 93.5, 3, 75); b.grave([(23, 93.5), (24, 93.5)], [(32, 93.5), (44, 93.5)], [(52, 93.5), (53, 93.5)], [(61, 93.5), (73, 93.5)], [(81, 93.5), (82, 93.5)], wide=3.4)
    b.lathe(20, 70, 20, 84, [(0, 2.6), (3, 2.6), (3, 5), (8, 5), (9, 7.5), (14, 7.5)], STEEL); b.helix(76, 55, 76, 84, 5.4, 5, 2.6)
    b.plate([(47, 84), (51, 44), (55, 40), (61, 40), (65, 44), (69, 84)], STEEL, ("line", 0), bevel=2.)
    b.plate([(8, 53), (12, 49), (46, 47), (70, 47), (102, 49), (105, 52), (105, 56), (102, 59), (70, 60), (46, 60), (12, 59), (8, 57)], GOLD, ("line", 90), bevel=2.6)
    b.lathe(20, 59, 20, 66, [(0, 4), (4, 4), (4, 2.6), (7, 2.6)], STEEL); b.screw(58, 53.5, 5.2, 40)
    b.lathe(94, 30, 94, 82, [(0, 6), (1, 7), (7, 7), (8, 6), (8, 3), (30, 3), (31, 3), (31, 5.5), (35, 5.5), (35, 3), (43, 3), (52, 2.4)], STEEL, knurl=0); b.lathe(94, 29, 94, 38, [(0, 6), (1, 7.4), (8, 7.4), (9, 6)], BRASS, knurl=16)
    b.lathe(20, 14, 20, 50, [(0, 8), (1.5, 13), (4, 15.5), (8, 15.5), (11, 12), (15, 7), (20, 5), (28, 5), (28, 8), (33, 8), (35, 6)], RED, enamel=True); b.lathe(20, 42, 20, 50, [(0, 6.5), (1, 8.5), (6.5, 8.5), (8, 7)], BRASS)


@icon
def camera(b):
    # a leaf shutter: seven steel blades that open and close, the ring that sets them, the lever that lets them go
    b.plate([(38, 36), (42, 14), (66, 14), (70, 36)], STEEL, ("line", 90)); b.disc(54, 23, 7.4, GOLD, 0); b.ball(54, 23, 4.8, "#22324E", 0, 1, True)
    b.lathe(20, 18, 20, 38, [(0, 7), (1, 8.4), (8, 8.4), (9, 7), (9, 4), (20, 4)], STEEL, knurl=18); b.lathe(88, 20, 88, 38, [(0, 5), (2, 6.4), (6, 6.4), (7, 4), (18, 4)], RED, enamel=True)
    b.plate(box(2, 33, 106, 100, 9), BRASS, ("line", 90), bevel=2.4)
    for x, y, a in ((11, 43, 30), (97, 43, 80), (11, 90, 120), (97, 90, 15)): b.screw(x, y, 3.2, a)
    x, y = 54, 67; b.disc(x, y, 38, STEEL, 0, 3, 2.2); b.grave(*[[at(x, y, 32.6, a), at(x, y, 36.0 if a % 30 else 37, a)] for a in range(0, 360, 10)], wide=.8); b.disc(x, y, 31, GOLD, 0, 2, 2.4); blades(b, x, y, 25.5, 9.5)
    b.bar([at(x, y, 28, 52), at(x, y, 44, 52)], 4.6, STEEL); b.ball(*at(x, y, 44, 52), 3.8, BRASS)


def blades(b, x, y, R, gap, n=7, turn=12):
    here = b.part(ring(x, y, R)); X, Y = b.x[here] - x, b.y[here] - y; m = b.mask(here, [ring(x, y, R)]); d = [X * math.sin(ANG(turn + 360 / n * i)) - Y * math.cos(ANG(turn + 360 / n * i)) - gap for i in range(n)]; c = np.zeros(X.shape + (3,), F); r = np.hypot(X, Y)
    for i in range(n):
        a = ANG(turn + 360 / n * i + 90); v = X * math.cos(a) + Y * math.sin(a); here_ = (d[i] > 0) & (d[(i + 1) % n] <= 0); f = .74 + .20 * math.cos(2 * (a - .4)) + .07 * noise(d[i] * 5, v * .1, 40 + i) + .05 * np.sin(d[i] * .5); f = f + .55 * np.exp(-(d[i] / .55) ** 2); f = f * (1 - .72 * np.exp(d[(i + 1) % n] / 2.0)); c = np.where(here_[..., None], lin(STEEL) * f[..., None], c)
    inside = np.max(d, 0); w = np.clip(.5 - inside * b.k, 0, 1); q = np.hypot(X + 2.6, Y + 3.4); glass = lin("#141B30") * (.6 + 1.1 * np.clip(1 - r / gap, 0, 1))[..., None] + lin("#6E8FD8") * (.75 * np.exp(-(q / 2.3) ** 2) + .22 * np.exp(-((np.hypot(X - 1, Y - 1.5) - 6.2) / 1.0) ** 2) * (X + Y > 0))[..., None]; c = mix(c, glass, w); c = c * (1 - .55 * np.clip((r - R + 3) / 3, 0, 1))[..., None]; b.put(here, m, c)


@icon
def clock(b):
    # an escapement: the pendulum rocks the anchor, the anchor lets the wheel go on by one tooth
    x, y = 54, 44; b.disc(x, y, 43, BRASS, 32, 2, 2.4); b.rod(x, 16, x, 94, 3, STEEL); w = 21.5; n = 15; o = [at(x, y, r, 360 / n * (i + f) + 9) for i in range(n) for f, r in ((0, w), (.10, w - .2), (.32, w - 6), (.80, w - 6))]; here = b.part(o); b.lay(here, b.spokes(here, b.mask(here, [o]), x, y, w - 5.5, 5, .30, .74, .10, 20), GOLD, ("ring", x, y), 2, 1.2)
    q = [(4, 14.6), (13, 17), (21, 24.5), (22.5, 31), (15.4, 27.8), (14.5, 25.6), (10, 22.6), (4, 21.4)]; b.plate([(x + u, v) for u, v in q] + [(x - u, v) for u, v in q[::-1]], STEEL, ("line", 90), bevel=1.6, lift=2.2, soft=.4); b.screw(x, 18, 2.8, 60)
    b.disc(x, y, 40.6, "#DDE1E3", 34.2, .4, .8, .6); b.grave(*[[at(x, y, 35.4, a), at(x, y, 39.4, a)] for a in range(0, 360, 30)], wide=2.2)
    for a, long, wide in ((303, 21, 3.2), (57, 32, 2.6)): b.plate([at(x, y, 7, a + 180), at(x, y, wide, a + 270), at(x, y, long * .8, a - 4), at(x, y, long, a), at(x, y, long * .8, a + 4), at(x, y, wide, a + 90)], BLUE, None, lift=2, bevel=1.4, soft=.4)
    b.ruby(x, y, 3); b.lathe(x, 85, x, 91, [(0, 2.5), (1, 3.6), (5, 3.6), (6, 2.5)], BRASS); b.dish(x, 98, 12.5, GOLD)


@icon
def music(b):
    # a music box: the pins of the cylinder lift the teeth of the comb, long ones sing low, short ones high
    for x in (4, 87): b.plate(box(x, 22, x + 8, 100, 2.5), BRASS, ("line", 0))
    b.lathe(8, 40, 91, 40, [(0, 4), (6, 4), (6, 21), (7, 22), (10, 22), (10, 20), (73, 20), (73, 22), (76, 22), (77, 21), (77, 4), (83, 4)], GOLD, 2.4); g = np.random.RandomState(4); N = 14; px = [21 + 4.35 * i for i in range(N)]
    for i, x in enumerate(px):
        for a in g.choice(np.arange(-66, 66, 16), 4, replace=False): b.ball(x + .4, 40 + 20 * math.sin(ANG(a)), 1.25, STEEL, .9)
    b.plate([(12, 92)] + [(x_, y_) for i, x in enumerate(px) for x_, y_ in ((x - 1.6, 88 - 1.1 * i), (x - 1.2, 57), (x + 1.2, 57), (x + 1.6, 88 - 1.1 * i))] + [(87, 74), (87, 104), (12, 104)], STEEL, ("line", 0), bevel=1., soft=.25, lift=1.8)
    for x, y in ((24, 97), (50, 94), (76, 90)): b.screw(x, y, 3.4, x * 3)
    b.lathe(91, 40, 99, 40, [(0, 5), (8, 5)], STEEL); b.bar([(98, 40), (98, 14)], 5.6, STEEL); b.screw(98, 40, 2.6, 30); b.lathe(97, 14, 112, 14, [(0, 3), (2, 3), *[(9 - 7 * math.cos(ANG(t)), 2.4 + 4.4 * math.sin(ANG(t))) for t in range(0, 181, 12)]], RED, enamel=True)


@icon
def settings(b):
    # a governor: the faster it turns, the farther the balls fly out and the more they hold it back
    b.lathe(54, 6, 54, 104, [(0, 1), (2, 3), (4, 3), (6, 2.4), (98, 2.4)], STEEL)
    for m in (-1, 1): b.bar([(54 + m * 4, 18), (54 + m * 37, 49)], 4.4, STEEL); b.bar([(54 + m * 20, 33), (54 + m * 7, 62)], 3.6, BRASS); b.ball(54 + m * 39, 51, 13.5, GOLD, 2.4); b.screw(54 + m * 20.5, 33.5, 2.6, 40 + 50 * m); b.lathe(54 + m * 39, 62, 54 + m * 39, 69, [(0, 3), (2, 3.6), (5, 3), (7, 1.4)], STEEL)
    b.lathe(54, 11, 54, 24, [(0, 4), (2, 7), (10, 7), (13, 5)], BRASS); b.screw(48.5, 18, 2, 20, STEEL); b.screw(59.5, 18, 2, 100, STEEL)
    b.lathe(54, 55, 54, 76, [(0, 6), (1, 9.5), (6, 9.5), (6, 6.5), (11, 6.5), (11, 9.5), (17, 9.5), (17, 7), (21, 7)], BRASS); b.screw(47.5, 62, 2, 70, STEEL); b.screw(60.5, 62, 2, 10, STEEL)
    b.edge_on(54, 82, 32, 9.5, 24, GOLD, 2.4); b.lathe(54, 87, 54, 106, [(0, 10), (4, 10), (6, 13), (10, 25), (12, 28), (18, 28), (19, 27)], IRON)


@icon
def weather(b):
    # it counts the wind: three cups that turn, and an arrow that shows where it comes from
    b.lathe(54, 14, 54, 98, [(0, 2), (84, 3.2)], STEEL); b.lathe(54, 86, 54, 107, [(0, 5), (2, 5), (3, 7), (10, 9), (13, 22), (15, 27), (20, 27), (21, 26)], STEEL); b.edge_on(54, 83, 19, 7.5, 17, GOLD, 2)
    b.rod(18, 18, 90, 18, 3.4, STEEL); b.ball(15, 18, 14, GOLD, 2); here = b.part(ring(93, 18, 14)); X, Y = (b.x[here] - 93) / 14, (b.y[here] - 18) / 14; b.solid(here, b.mask(here, [ring(93, 18, 14)]), -X * .92, -Y * .92, BRASS, 0, 2, .5); b.disc(93, 18, 14.4, GOLD, 12.2, .6, 1.2)
    b.lathe(54, 7, 54, 25, [(0, 3), (2, 6), (5, 7), (13, 7), (18, 5)], BRASS); b.screw(54, 15, 3.2, 40); b.rod(54, 24, 54, 30, 4, STEEL)
    o = arc(51, 35, 13.5, 0, 180, 40); here = b.part(o); b.solid(here, b.mask(here, [o]), (b.x[here] - 51) / 13.5, (b.y[here] - 35) / 13.5, GOLD, 0, 2.4); b.plate(arc(51, 35, 2.6, 0, 360, 40, 13.6), BRASS, None, lift=.4, bevel=1, soft=.2); b.dark(arc(51.2, 35, 1.5, 0, 360, 40, 11.8), .72)
    b.lathe(12, 62, 96, 62, [(0, 1.6), (1, 2.2), (83, 2.2), (84, 1.6)], STEEL); b.lathe(54, 53, 54, 71, [(0, 4), (2, 6), (15, 6), (18, 4)], BRASS); b.plate([(1, 62), (22, 50.5), (18, 62), (22, 73.5)], GOLD, ("line", 90), bevel=2.2, soft=.4); b.plate([(76, 60), (86, 49.5), (107, 49.5), (99, 62), (107, 74.5), (86, 74.5), (76, 64)], RED, ("line", 90), bevel=2., soft=.5); b.rivets([(83, 62), (90, 62)], 1.5)


@icon
def passwords(b):
    # a lock of rings: only when every ring stands right do the notches let the bolt go
    b.tube([(17, 66), (17, 42)] + arc(54, 41, 37, -90, 90, 40, 34) + [(91, 42), (91, 66)], 10.5, STEEL, 2); y = 77
    for i, (c, o, u) in enumerate((("3", "2", "4"), ("8", "7", "9"), ("1", "0", "2"), ("6", "5", "7"))):
        x = 19.4 + 17.5 * i; b.lathe(x, y, x + 16.7, y, [(0, 21), (1.2, 23.5), (3, 23.5), (3.6, 22.5), (13.1, 22.5), (13.7, 23.5), (15.5, 23.5), (16.7, 21)], GOLD if i % 2 == 0 else "#CDA04A"); b.digit(c, x + 8.35, y, 8.6, 14, 2.1); b.digit(o, x + 8.35, y - 16.2, 7.6, 5.4, 1.1, .6); b.digit(u, x + 8.35, y + 16.2, 7.6, 5.4, 1.1, .6)
    for x, m in ((3, 1), (105, -1)): b.lathe(x, y, x + m * 16, y, [(0, 20), (2, 24.5), (12, 24.5), (13, 25.5), (15, 25.5), (16, 24)], STEEL, 2)
    b.plate([(8, y - 4), (17, y), (8, y + 4)], RED, None, lift=.4, bevel=1, soft=.3); b.plate([(100, y - 4), (91, y), (100, y + 4)], RED, None, lift=.4, bevel=1, soft=.3)


@icon
def train(b):
    # an engine: the piston pushes the rod, the rod turns the wheels
    b.plate(box(70, 26, 101, 78), GREEN, ("line", 0), [box(77, 36, 94, 52)], bevel=1.6); b.plate([(64, 27), (67, 20), (104, 20), (107, 27)], BRASS, ("line", 90)); b.rivets([(73.5, y) for y in range(32, 75, 7)] + [(97.5, y) for y in range(32, 75, 7)], 1.1)
    b.lathe(18, 18, 18, 42, [(0, 7), (1, 9), (4, 9), (5, 6.4), (8, 5), (20, 5), (24, 8)], IRON); b.lathe(47, 26, 47, 42, [(0, 2), (1, 5), (4, 7.6), (9, 8), (12, 8), (16, 10)], GOLD)
    b.lathe(9, 52, 72, 52, [(0, 9), (1, 14), (2, 15.5), (16, 15.5), (16, 14.5), (63, 14.5)], BRASS, 2); b.lathe(9, 52, 25, 52, [(0, 9), (1, 14), (2, 15.8), (15, 15.8), (16, 15.2)], IRON); [b.lathe(x, 52, x + 2.6, 52, [(0, 15), (.6, 15.8), (2, 15.8), (2.6, 15)], GOLD, .8) for x in (38, 54)]
    b.plate(box(4, 69, 105, 78, 1.5), IRON, ("line", 90)); b.plate([(3, 71), (14, 71), (14, 86), (-3, 98)], IRON, ("line", 20)); b.lathe(6, 74, 6, 74.1, [(0, .1), (.1, .1)], BRASS); b.lathe(13, 78, 32, 78, [(0, 6), (1, 7.4), (18, 7.4), (19, 6)], STEEL)
    b.reel(24, 95, 10, IRON, 6, .30, .74, .10, 10); b.ball(24, 95, 2.6, GOLD)
    for x in (52, 85): b.reel(x, 89, 16, RED, 10, .28, .80, .055, 9); b.disc(x, 89, 16.3, STEEL, 13.4, .8, 1.2); b.disc(x, 89, 4.6, GOLD)
    b.bar([(52, 95), (85, 95)], 4.4, STEEL, 2); b.rod(30, 78, 42, 78, 2.6, STEEL); b.bar([(40, 78), (52, 95)], 3.6, GOLD, 2); [b.screw(x, 95, 2.6, a) for x, a in ((52, 30), (85, 100))]


@icon
def pets(b):
    # a mouse to wind up: the spring in the drum drives the wheels, and off it runs
    b.helix(86, 82, 107, 70, 2.6, 7, 1.7, STEEL); b.key(66, 38, .88, 14)
    body = bend((2, 80), (12, 66), (26, 52), (44, 41), (62, 37), (78, 42), (89, 56), (92, 74), (90, 88)) + [(12, 88), (4, 85)]; b.plate(body, BRONZE, ("pearl", 6.)); w = (69, 68, 26, 1.42, 4); q = next_to(w, 11, 254)
    b.wheel(w, GOLD, 0); b.spiral(69, 68, 4.5, 13, 4, 1.4); b.wheel(q, STEEL, 0); b.ruby(69, 68, 2.4); b.ruby(*q[:2], 1.9)
    hood = bend((1, 80), (12, 65), (26, 51), (44, 40), (62, 36), (79, 41), (91, 56), (94, 75), (93, 90)) + [(88, 90)] + bend((87, 75), (82, 58), (72, 48), (60, 47), (47, 52), (38, 62), (33, 76), (30, 90)) + [(12, 90), (4, 86)]; b.plate(hood, STEEL, ("line", 60), bevel=2.4, lift=2.6); b.rivets([(90.5, 82), (89.6, 68), (84, 54.500), (74, 44), (61, 41.500), (47, 46), (36, 56.500), (30, 70), (27.500, 84)], 1.3)
    b.dish(38, 40, 14.5, GOLD, 2.4); b.screw(38, 40, 3.2, 50); b.ball(17.5, 69, 3.4, "#16141C", .6, 1, True); b.ball(2.5, 81, 4, RED, 1, 1, True)
    for a in (-14, 4): b.rod(9, 80, 9 + 17 * math.cos(ANG(a)), 80 + 17 * math.sin(ANG(a)), .9, STEEL, .5)
    for x in (24, 76): b.disc(x, 93, 10.5, BRASS, 0, 2, 2); b.disc(x, 93, 6, STEEL, 0, 1); b.screw(x, 93, 2.6, x)


@icon
def search(b):
    # the glass of a clockmaker: the wheel behind it stands there large, tooth by tooth
    x, y = 42, 42; b.lathe(*at(x, y, 36, 135), *at(x, y, 92, 135), [(0, 4.4), (4, 4.4), (4, 7), (8, 7), (9, 5), (12, 5.4), (24, 8), (44, 9), (52, 8), (56, 4)], BRASS, 2); b.lathe(*at(x, y, 49, 135), *at(x, y, 84, 135), [(0, 6), (2, 7.6), (18, 9.4), (32, 9.8), (35, 8.4)], GREEN, enamel=True)
    here = b.part(ring(x, y, 38)); m = b.mask(here, [ring(x, y, 36)]); X, Y = b.x[here] - x, b.y[here] - y; keep = Bench(b.k * 108, b.o); keep.disc(x, y, 38, "#C9D6DC", 0, .1, .5, .5); keep.wheel((17, 71, 17, 5.1, 6), GOLD, 5, .30, .62, .13, 2.6); w = next_to((17, 71, 17, 5.1, 6), 8, 45); keep.wheel(w, STEEL, 0, lift=2.6); keep.ruby(*w[:2], 5.6); b.log = keep.log; c = keep.a[here] / np.maximum(keep.m[here], 1e-3)[..., None]; r = np.hypot(X, Y) / 36; c = c * (1 - .45 * np.clip((r - .72) / .28, 0, 1) ** 2)[..., None] + (.17 * np.exp(-((np.hypot(X - 4, Y - 6) - 34) / 2.6) ** 2) * (X + Y < -12) + .05)[..., None]; b.put(here, m, c)
    b.disc(x, y, 41.5, BRASS, 33.5, 2.4, 2.6, 1.1); b.grave(*[[at(x, y, 39.2, a), at(x, y, 41.8, a)] for a in range(0, 360, 5)], wide=.8, deep=.55); b.disc(x, y, 38.2, GOLD, 33.2, .6, 1.6)


@icon
def video(b):
    # a projector: the pin turns the star by one slot, the film goes on by one picture
    b.plate([(48, 44), (56, 34), (62, 34), (66, 44), (84, 62), (84, 70), (30, 70), (36, 56)], BRONZE, ("pearl", 6.)); b.bar([(30, 21), (62, 48), (84, 28)], 6, STEEL)
    for x, y, r, t in ((29, 23, 22, 10), (84, 27, 18, 30)): b.disc(x, y, r * .72, "#2C2622", 0, 1.4, 1, .5); b.grave(*[ring(x, y, r * q) for q in (.45, .55, .65)], wide=.4, deep=.4); b.reel(x, y, r, GOLD, 5, .30, .82, .12, t); b.screw(x, y, 3.2, t * 4)
    b.lathe(28, 76, 1, 76, [(0, 8), (6, 8), (6, 6.4), (12, 6.4), (12, 10), (24, 11.5), (26, 11.5), (27, 10.5)], STEEL); b.plate(box(24, 52, 98, 100, 4), BRASS, ("line", 90), bevel=2.2)
    for x, y, a in ((30, 58, 20), (92, 58, 70), (30, 94, 110), (92, 94, 40)): b.screw(x, y, 2.4, a)
    d = 24.; cx, cy, n = 46, 77, 6; px, py = cx + d, cy; R = d * math.cos(math.pi / n); pr = d * math.sin(math.pi / n); b.disc(px, py, 16.5, STEEL, 0, 1.4, 1.6); star = []
    for i in range(n):
        a = 90 + 60 * i; c = at(cx, cy, d, a + 30 + 0); star += [at(cx, cy, R, a - 21.5), *[q for q in [at(*at(cx, cy, d, a), pr - 4.6, t) for t in np.linspace(a + 180 + 74, a + 180 - 74, 13)]], at(cx, cy, R, a + 21.5)]; e, f = at(0, 0, 1.75, a + 30 - 90), at(0, 0, 1.75, a + 30 + 90); u, v = at(cx, cy, R, a + 30), at(cx, cy, R - pr + 1, a + 30); star += [(u[0] + e[0], u[1] + e[1]), (v[0] + e[0], v[1] + e[1]), (v[0] + f[0], v[1] + f[1]), (u[0] + f[0], u[1] + f[1])]
    b.plate(star, GOLD, ("ring", cx, cy), lift=2, bevel=1.2, soft=.3); b.ruby(cx, cy, 3); b.disc(px, py, pr - 4.9, BRASS, 0, 1.6); b.bar([(px, py), at(px, py, pr, 330)], 4, BRASS); b.ball(*at(px, py, pr, 330), 1.9, STEEL); b.screw(px, py, 2.6, 60); [b.lathe(x, 99, x, 106, [(0, 4), (3, 5), (6, 6), (7, 5)], IRON) for x in (34, 88)]


@lru_cache(4)
def bench(job): b = Bench(648); JOBS[job](b); return b
def draw(job, px, dark=False): return bench(job).picture(px)
STYLE = dict(name="Cogs and Springs", halo=.95, has=tuple(JOBS), draw=draw)
