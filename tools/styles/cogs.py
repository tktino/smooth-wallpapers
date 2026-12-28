"""Cogs and Springs: bare works of brushed brass and steel, as behind the dial of a large clock. Each thing is a true mechanism or instrument; wheels that touch really fit; enamel only on small parts."""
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
def fitness(b):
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
    b.plate(box(4, 69, 105, 78, 1.5), IRON, ("line", 90)); b.plate([(3, 71), (14, 71), (14, 86), (-3, 98)], IRON, ("line", 20)); b.lathe(13, 78, 32, 78, [(0, 6), (1, 7.4), (18, 7.4), (19, 6)], STEEL)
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


def glass(b, x, y, r, c="#22324E", m=.55):
    """A lens: dark or colored glass with a window of light in it."""
    here = b.part(ring(x, y, r)); X, Y = (b.x[here] - x) / r, (b.y[here] - y) / r; q = np.hypot(X, Y); k = lin(c) * (.65 + .7 * np.clip(X * .5 + Y * .7, 0, 1))[..., None] + (m * np.exp(-((X + .38) ** 2 + (Y + .42) ** 2) / .05) + m * .35 * np.exp(-((q - .74) / .09) ** 2) * (X + Y > .3))[..., None]; b.put(here, b.mask(here, [ring(x, y, r)]), k)


def turned(p, x, y, a, size=1.):
    """Points of a drawing around 0, 0, turned by a and set at x, y."""
    c, s = math.cos(ANG(a)) * size, math.sin(ANG(a)) * size; return [(x + u * c - v * s, y + u * s + v * c) for u, v in p]


@icon
def mail(b):
    # a letter balance: the letter presses the pan down, the pointer tells its weight
    b.lathe(54, 60, 54, 107, [(0, 3), (22, 3), (24, 6), (30, 7), (36, 17), (39, 28), (46, 28), (47, 26)], IRON); b.plate(arc(54, 95, 31, -62, 62, 40) + arc(54, 95, 21, 62, -62, 40), STEEL, ("ring", 54, 95), bevel=1.6); b.grave(*[[at(54, 95, 24 if i % 2 else 22.6, a), at(54, 95, 29, a)] for i, a in enumerate(range(-54, 55, 12))], wide=1.1)
    b.bar([at(54, 95, 0, 0), at(54, 95, 30, 26)], 2.4, RED, 1.6, 1.); b.screw(54, 95, 3.6, 30); b.rod(54, 52, 54, 66, 5, STEEL)
    b.lathe(54, 50, 54, 58, [(0, 38), (1, 41), (3, 41), (5, 34), (6, 9), (8, 7)], BRASS)
    b.plate(box(18, 3, 90, 50), GOLD, ("line", 90), bevel=1.8, soft=.6); b.plate([(18, 50), (47, 25), (61, 25), (90, 50)], BRASS, ("line", 0), bevel=1.6, soft=.3); b.plate([(18, 3), (90, 3), (57, 31), (51, 31)], "#EBC677", ("line", 90), bevel=1.8, soft=.8, lift=2.2); b.disc(54, 28, 6.4, RED, 0, 1.4, 2.); b.disc(54, 28, 3.4, RED, 0, .4, 1.)


@icon
def photos(b):
    # picture plates that turn on one screw
    for a, c in ((-30, IRON), (-15, BRASS), (30, COPPER), (15, STEEL)): b.plate(turned(box(-27, -84, 27, 8, 4), 54, 96, a), c, ("line", a), bevel=1.6)
    P_ = lambda *p: turned(p, 54, 96, 0); b.plate(P_(*box(-30, -90, 30, 9, 4)), GOLD, ("line", 0), bevel=2.2, lift=2.4); w = box(26.5, 11, 81.5, 76, 2); b.plate(w, "#5F86C9", ("line", 90), lift=0, bevel=.8); b.disc(68, 27, 7.4, GOLD, 0, 1.2, 1.6)
    b.plate([(26.5, 60), (42, 34), (54, 52), (60, 60), (60, 76), (26.5, 76)], STEEL, ("line", 60), bevel=1.6, soft=.3); b.plate([(40, 76), (64, 45), (81.5, 63), (81.5, 76)], GREEN, ("line", 120), bevel=1.6, soft=.3); b.screw(54, 93, 5, 40)


@icon
def maps(b):
    # dividers step along the way on an engraved map
    b.plate([(3, 62), (34, 55), (70, 64), (105, 55), (105, 97), (70, 106), (34, 97), (3, 104)], "#C98A5C", ("line", 90), bevel=2., soft=.3); b.grave([(34, 56), (34, 96)], [(70, 65), (70, 105)], wide=1., deep=.5)
    b.grave(bend((4, 76), (16, 72), (24, 80), (40, 74), (52, 82), (66, 78), (84, 86), (104, 78)), bend((50, 60), (54, 70), (48, 82), (56, 101)), wide=1.1, deep=.45); b.grave(*[[p, q] for p, q in zip(bend((21, 90), (34, 88), (48, 94), (62, 92), (74, 95), (86, 90), n=4)[::2], bend((21, 90), (34, 88), (48, 94), (62, 92), (74, 95), (86, 90), n=4)[1::2])], wide=2.2, deep=1., ink="#1E2C6E")
    b.bar([(39, 47), (69, 47)], 3., BRASS, 1.4, 1.2); b.lathe(51, 47, 57, 47, [(0, 4), (1, 5), (5, 5), (6, 4)], BRASS, knurl=14)
    for m in (-1, 1): b.plate([(54 - m * 4, 14), (54 + m * 5, 12), (54 + m * 22, 60), (54 + m * 14.5, 62)], GOLD, ("line", 0), bevel=2., soft=.5); b.lathe(54 + m * 18, 60, 54 + m * 31, 91, [(0, 4.2), (4, 4.4), (6, 2.8), (33.6, .4)], STEEL)
    b.disc(54, 15, 11, BRASS, 0, 2, 2.2); b.screw(54, 15, 5, 35); b.lathe(54, 0, 54, 6, [(0, 2), (1, 3), (6, 3)], STEEL, knurl=10)


@icon
def calendar(b):
    # date drums: a turn of the knob brings up the next day
    b.lathe(54, 90, 54, 105, [(0, 30), (2, 44), (5, 50), (13, 50), (15, 48)], IRON)
    for m in (-1, 1): b.plate([(54 + m * 34, 18), (54 + m * 46, 18), (54 + m * 48, 97), (54 + m * 32, 97)], BRASS, ("line", 0), bevel=2., soft=2)
    b.lathe(1, 50, 107, 50, [(0, 6), (1, 9), (7, 9), (8, 6), (8, 3), (98, 3), (98, 6), (99, 9), (105, 9), (106, 6)], STEEL, knurl=18)
    for x, c, o, u in ((23.5, "2", "1", "3"), (54.5, "8", "7", "9")): b.lathe(x, 50, x + 30, 50, [(0, 31), (1.5, 34), (28.5, 34), (30, 31)], "#E6CB8F"); b.digit(c, x + 15, 50, 17, 28, 4.4); b.digit(o, x + 15, 24.500, 13, 7, 1.8, .5); b.digit(u, x + 15, 75.5, 13, 7, 1.8, .5)
    for m in (-1, 1): b.disc(54 + m * 39.5, 50, 6, BRASS, 0, 1.6, 1.8); b.screw(54 + m * 39.5, 50, 3.4, 50 * m)


@icon
def browser(b):
    # an armillary sphere: the rings of the sky around the earth
    x, y = 54, 44; ell = lambda r, q, a, s, e: turned([(r * math.sin(ANG(t)), -r * q * math.cos(ANG(t))) for t in np.linspace(s, e, 50)], x, y, a)
    b.lathe(54, 84, 54, 107, [(0, 3), (3, 6), (6, 4), (11, 5), (14, 14), (17, 24), (22, 24), (23, 22)], BRASS); b.tube(ell(39, .30, -24, -90, 90), 3.6, BRASS); b.tube(ell(38, .34, 66, -90, 90), 3., IRON); b.rod(*at(x, y, 44, 24), *at(x, y, 44, 204), 2.6, STEEL)
    here = b.part(ring(x, y, 14)); b.ball(x, y, 14, "#2F5FB0", 2, 1, True); m = b.mask(here, [bend((44, 38), (50, 32), (56, 35), (52, 42), (55, 48), (49, 52), (45, 46)), bend((58, 44), (64, 38), (66, 46), (61, 54))], soft=.6) * b.mask(here, [ring(x, y, 13.4)]); b.lay(here, m, GOLD, ("line", 90), .3, .9)
    b.tube(ell(38, .34, 66, 90, 270), 4., STEEL, 2.4); b.tube(ell(39, .30, -24, 90, 270), 5., GOLD, 2.4); b.disc(x, y, 43.5, BRASS, 37.5, 2.4, 2.); b.grave(*[[at(x, y, 39, a), at(x, y, 42, a)] for a in range(0, 360, 10)], wide=.8, deep=.6); [b.ball(*at(x, y, 43, a), 3.6, STEEL) for a in (24, 204)]


@icon
def files(b):
    # a lever arch: press the lever and the two arches open
    for l, r, t, c in ((62, 92, 5, COPPER), (36, 66, 11, GOLD), (11, 41, 17, STEEL)): b.plate([(l, t), (r, t), (r + 3, t + 9), (102, t + 9), (102, 100), (6, 100), (6, t + 9), (l - 3, t + 9)], c, ("line", 90), bevel=1.8, soft=.8, lift=2.4)
    b.plate(box(16, 74, 92, 90, 4), IRON, ("line", 90), bevel=1.6); [b.screw(x, 82, 2.6, x) for x in (22, 86)]
    for x in (35, 73): b.dark(ring(x, 50, 4)); b.tube(bend((x, 82), (x - 1, 66), (x, 50)), 4.4, STEEL, 2); b.ball(x, 82, 4, BRASS, 1)
    b.tube([(35, 82), (73, 82)], 4, STEEL, 1.2); b.tube(bend((54, 82), (60, 66), (74, 60), (100, 58)), 5.4, STEEL, 2.4); b.ball(101, 58, 5, RED, 2, 1, True); b.disc(54, 82, 6, BRASS, 0, 1.4, 1.6); b.screw(54, 82, 3.2, 20)


@icon
def settings(b):
    # the wheel itself, driven by a small one
    w = (47, 49, 26, 3.3, 4); b.wheel(w, GOLD, 6, .24, .74, .085, 2.4); q = next_to(w, 9, 132); b.disc(*w[:2], 11.6, BRASS, 0, 1.6, 2.); b.wheel(q, STEEL, 0, lift=2.6); b.ruby(*w[:2], 5.4); b.disc(*q[:2], 7.6, BRASS, 0, 1, 1.6); b.screw(*q[:2], 4.6, 30)


@icon
def store(b):
    # a cash register: the keys lift the numbers, the crank opens the drawer
    b.tube([(96, 62), (103, 62), (103, 44)], 4, STEEL); b.lathe(103, 30, 103, 46, [(0, 2), (3, 4.4), (10, 4), (16, 2.4)], RED, enamel=True)
    b.plate(box(20, 6, 86, 32, 5), BRASS, ("line", 90), bevel=2.2); b.plate(box(26, 11, 80, 28, 2), IRON, None, lift=0, bevel=.8)
    for x, c in ((36, "3"), (53, "6"), (70, "5")): b.plate(box(x - 7, 12.5, x + 7, 27, 1), "#EFE6D2", None, bevel=.8, lift=1.); b.digit(c, x, 19.8, 6.6, 10, 1.8)
    b.plate([(20, 32), (86, 32), (97, 80), (9, 80)], GOLD, ("line", 90), bevel=2.4); rows = ((43, 22.5, 5), (55, 26, 5), (67, 29.5, 5))
    for j, (y, h, n) in enumerate(rows):
        for i in range(n): x = 53 + h * (2 * i / (n - 1) - 1); b.disc(x, y, 5.2, STEEL, 0, 1.6, 1.4); b.disc(x, y, 3.7, RED if (i, j) == (4, 2) else "#EFE6D2", 0, .2, .8)
    b.plate(box(3, 80, 103, 104, 2.5), BRASS, ("line", 90), bevel=2.4); b.plate(box(9, 85, 97, 99, 1), "#D2A24C", ("line", 90), bevel=1.6, lift=.6); b.lathe(44, 92, 62, 92, [(0, 2), (2, 3.4), (16, 3.4), (18, 2)], STEEL)


@icon
def notes(b):
    # a typewriter: each key throws up its letter
    b.plate(box(26, 2, 82, 40), "#E2C283", None, bevel=1., soft=.3); b.grave([(33, 10), (74, 10)], [(33, 17), (70, 17)], [(33, 24), (52, 24)], wide=1.6, deep=.6)
    b.lathe(1, 36, 107, 36, [(0, 5), (1, 7), (6, 7), (7, 5), (7, 3), (13, 3), (13, 8.6), (93, 8.6), (93, 3), (99, 3), (99, 5), (100, 7), (105, 7), (106, 5)], IRON, knurl=0); b.tube(bend((14, 34), (8, 24), (3, 20)), 2.6, STEEL)
    b.plate([(18, 46), (90, 46), (104, 98), (98, 104), (10, 104), (4, 98)], BRASS, ("line", 90), bevel=2.4); b.dark(arc(54, 68, 26, -82, 82, 30, 20) + [(76, 70), (32, 70)], .82)
    for a in range(-66, 67, 12): b.bar([(54 + 6 * math.sin(ANG(a)), 69), (54 + 24 * math.sin(ANG(a)), 68 - 17 * math.cos(ANG(a)))], 1.7, STEEL, .8, .7)
    b.bar([(54, 69), (54, 42)], 2., GOLD, 1.4, .8); b.lathe(28, 70, 80, 70, [(0, 1.5), (1, 2.4), (51, 2.4), (52, 1.5)], STEEL)
    for y, n, h in ((78, 7, 32), (87, 7, 35), (96.5, 7, 38)):
        for i in range(n): x = 54 + h * (2 * i / (n - 1) - 1); b.disc(x, y, 4., STEEL, 0, 1.2, 1.1); b.disc(x, y, 2.8, "#EFE6D2", 0, .2, .6)


@icon
def calculator(b):
    # turn the crank once: every drum adds the number its lever is set to
    b.plate(box(6, 88, 96, 103, 3), IRON, ("line", 90), bevel=2.)
    for i, c in enumerate("73094"): x = 13 + 15.4 * i; b.lathe(x, 85, x + 13.4, 85, [(0, 9), (1, 10.6), (12.4, 10.6), (13.4, 9)], "#EFE2C2"); b.digit(c, x + 6.7, 85, 7, 11, 2.)
    b.lathe(4, 44, 98, 44, [(0, 26), (2, 30), (9, 30), (9.5, 28), (84.5, 28), (85, 30), (92, 30), (94, 26)], GOLD, 2.4)
    for i, v in enumerate((-.5, .35, -.1, .6, -.65)):
        x = 20.5 + 15.2 * i; b.plate(box(x - 1.7, 23, x + 1.7, 65), "#3A332C", None, lift=0, bevel=.3, soft=.8); b.grave(*[[(x + 3.4, 44 + 20 * math.sin(ANG(t))), (x + 5.4, 44 + 20 * math.sin(ANG(t)))] for t in range(-72, 73, 18)], wide=.8, deep=.6); b.lathe(x, 44 + 18 * v - 5, x, 44 + 18 * v + 5, [(0, 1.6), (1.5, 2.8), (8.5, 2.8), (10, 1.6)], STEEL)
    b.rod(98, 44, 104, 44, 7, STEEL); b.bar([(103, 44), (103, 18)], 5, STEEL); b.lathe(103, 5, 103, 19, [(0, 2.4), (2, 4.6), (9, 4.4), (14, 2.6)], RED, enamel=True); b.screw(103, 44, 2.6, 30)


@icon
def games(b):
    # a humming top: push the twisted rod down and it spins
    b.lathe(54, 1, 54, 12, [(0, 4), (2, 7.5), (6, 7.5), (9, 4), (11, 3)], RED, enamel=True); b.lathe(54, 10, 54, 44, [(0, 2.6), (34, 2.6)], STEEL); b.grave(*[[(51.6, 15 + 4.2 * i), (56.4, 12.4 + 4.2 * i)] for i in range(6)], wide=1., deep=.6)
    pr = [(0, 5), (4, 7), (4, 9)] + [(4 + 52 * t, 9 + 41 * math.sin(math.pi * min(1, t * 1.06 + .02)) ** .8 if t < .5 else 5 + 45 * math.sin(math.pi * t) ** .9) for t in np.linspace(.03, .97, 40)] + [(56, 6), (60, 4), (67, .8)]; b.lathe(54, 39, 54, 106, pr, GOLD, 2.)
    for y, h, c in ((59.5, 5.5, "#2E6B4E"), (71, 3, RED)): r0 = [float(np.interp(y + d - 39, [t for t, _ in pr], [r for _, r in pr])) for d in np.linspace(0, h, 6)]; b.lathe(54, y, 54, y + h, [(h * i / 5, r + .15) for i, r in enumerate(r0)], c, .0, enamel=True)
    [b.dark(ring(54 + 45 * math.sin(ANG(a)), 68, 1.5 + 1.1 * math.cos(ANG(a))), .85) for a in (-66, -40, -14, 14, 40, 66)]


@icon
def health(b):
    # the heart cam of a stopwatch: a lever presses on it and brings the hand back to zero
    x, y = 49, 60; h = []
    for t in np.linspace(0, 2 * math.pi, 120, endpoint=False): h.append((x + 2.55 * 16 * math.sin(t) ** 3, y - 2.55 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) - 2))
    b.wheel((x, y - 3, 34, 2.5, 0), BRASS, 0, lift=2.); b.plate(h, "#C8343A", ("ring", x, y), lift=3, bevel=3.4, soft=1.2); b.disc(x, y - 3, 13, GOLD, 0, 1.6, 2.); b.ruby(x, y - 3, 5.4)
    b.plate([(94, 6), (104, 10), (101, 26), (62, 33), (54, 32), (55, 25), (88, 19)], STEEL, ("line", 60), bevel=2., soft=1.4, lift=2.4); b.screw(97, 14, 4, 20); b.disc(52, 30, 6.4, BRASS, 0, 2, 1.8); b.screw(52, 30, 2.8, 70)


@icon
def contacts(b):
    # cards on a wheel: a turn of the knob brings up the next name
    for m in (-1, 1): b.plate([(54 + m * 34, 60), (54 + m * 42, 60), (54 + m * 52, 104), (54 + m * 38, 104)], IRON, ("line", 0), bevel=1.8)
    b.lathe(8, 100, 100, 100, [(0, 3), (1, 4), (91, 4), (92, 3)], IRON)
    for i in range(9, 0, -1): q = i / 9; b.plate(box(23 + 5 * q, 56 - 50 * math.sin(q * 1.45), 85 - 5 * q, 62), ("#D9DEE2", "#E3C98C")[i % 2], ("line", 90), lift=.8, bevel=1., soft=.4)
    for i in range(6, 0, -1): q = i / 6; b.plate(box(22 + 3 * q, 70, 86 - 3 * q, 88 + 10 * q), ("#D9DEE2", "#E3C98C")[i % 2], ("line", 90), lift=.8, bevel=1., soft=.4)
    b.plate(box(20, 40, 88, 89, 2), "#EFE6D2", ("line", 90), bevel=1.4, soft=.5, lift=2.2); b.disc(37, 55, 6.2, BRASS, 0, 1, 1.6); b.plate(arc(37, 77, 11.5, -90, 90, 24, 13.5), BRASS, ("line", 90), bevel=1.8, lift=1); b.grave([(56, 52), (80, 52)], [(56, 60), (76, 60)], [(56, 68), (80, 68)], wide=2., deep=.65)
    b.lathe(2, 64, 20, 64, [(0, 6), (1.5, 9.5), (10, 9.5), (11.5, 6), (11.5, 3.4), (18, 3.4)], GOLD, knurl=16); b.lathe(106, 64, 88, 64, [(0, 6), (1.5, 9.5), (10, 9.5), (11.5, 6), (11.5, 3.4), (18, 3.4)], GOLD, knurl=16)


@icon
def wallet(b):
    # the coin changer of a conductor: each lever lets one coin out of its tube
    b.plate(box(4, 22, 104, 38, 4), IRON, ("line", 90), bevel=2.); cols = ((17, 11.5, GOLD), (42.5, 10, STEEL), (66, 11, GOLD), (90.5, 9, COPPER))
    for i, (x, r, c) in enumerate(cols):
        top = 6 + (0, 9, 4, 12)[i]; b.lathe(x, top, x, 84, [(0, r - 2), (1.5, r), (6, r), (6, r - 1), (72 - top, r - 1), (72 - top, r), (78 - top, r), (84 - top - 6, r - .5)], BRASS, 2); lo = (30, 42, 24, 50)[i]
        b.plate(box(x - r * .42, 19 + (0, 5, 3, 6)[i], x + r * .42, 74, 2.5), "#241F1A", None, lift=0, bevel=.4, soft=.6)
        for y in np.arange(lo, 73, 3.4): b.lathe(x, y, x, y + 3.2, [(0, r * .40), (.6, r * .44), (2.6, r * .44), (3.2, r * .40)], c, .3)
        b.lathe(x, 85, x, 90, [(0, r - .6), (1, r), (4, r), (5, r - .6)], c); b.plate([(x - 3, 78), (x + 3, 78), (x + 3.6, 98), (x + 5, 104), (x - 5, 104), (x - 3.6, 98)], STEEL, ("line", 0), bevel=1.5, lift=2)
    b.plate(box(2, 46, 106, 55, 3), IRON, ("line", 90), bevel=1.8); [b.screw(x, 50.5, 2.4, x * 2) for x in (30, 54.5, 78.5)]


@icon
def bank(b):
    # the door of a safe: the wheel draws the bolts
    for v in (28, 80): b.plate(box(0, v - 8, 24, v + 8, 2), IRON, ("line", 90), bevel=2.); b.lathe(4, v - 11, 4, v + 11, [(0, 4), (1, 5), (21, 5), (22, 4)], STEEL)
    for a in (45, 67.5, 90, 112.5, 135): b.lathe(*at(54, 54, 36, a), *at(54, 54, 53, a), [(0, 5.4), (15, 5.4), (17, 4.2)], STEEL)
    b.disc(54, 54, 45, IRON, 0, 2.4, 3.); b.disc(54, 54, 39, BRASS, 0, .8, 2.4); [b.ball(*at(54, 54, 42, a), 1.7, STEEL, .8) for a in range(0, 360, 20)]; b.disc(54, 54, 31, STEEL, 0, 1, 2.); b.grave(*[[at(54, 54, 26 if a % 45 else 24.5, a), at(54, 54, 29, a)] for a in range(0, 360, 9)], wide=.8)
    for a in range(18, 378, 72): b.lathe(54, 54, *at(54, 54, 31, a), [(0, 3), (22, 2.2), (23, 3.8), (29, 4.2), (31, 3)], GOLD, 2.4)
    b.dish(54, 54, 11, GOLD, 2); b.screw(54, 54, 4, 60)


@icon
def shopping(b):
    # a cart of bent wire on true wheels
    b.tube(bend((2, 13), (14, 13), (20, 17), (24, 34), (31, 66), (37, 76), (50, 78), (94, 78)), 4.4, STEEL); W = lambda u, v: (22 + 10 * v + (80 - 14 * v) * u, 26 + 40 * v)
    for i in range(1, 10): b.rod(*W(i / 10, 0), *W(i / 10, 1), 1.9, STEEL, .8)
    for v in (.25, .5, .75): b.rod(*W(0, v), *W(1, v), 1.9, GOLD, .8)
    b.tube([W(0, 0), W(1, 0), W(1, 1), W(0, 1), W(0, 0)], 3.6, GOLD, 1.6); b.lathe(1, 13, 16, 13, [(0, 2.4), (1.5, 3.8), (13.5, 3.8), (15, 2.4)], RED, enamel=True); b.rod(40, 66, 38, 78, 3, STEEL); b.rod(84, 66, 88, 78, 3, STEEL)
    for x in (43, 86): b.plate([(x - 5, 77), (x + 5, 77), (x + 3, 93), (x - 3, 93)], IRON, ("line", 0), bevel=1.4); b.reel(x, 94, 11, BRASS, 5, .34, .74, .12, x); b.disc(x, 94, 11.2, IRON, 8.8, .6, 1.2); b.screw(x, 94, 3, x)


@icon
def food(b):
    # travel cutlery that folds out of one handle
    S_ = lambda a, *p: turned(p, 54, 74, a)
    b.plate(S_(-34, (-5, 4), (-5, -40), (-6.5, -58), (-3, -70), (3, -72), (6, -64), (6, -40), (5, 4)), STEEL, ("line", -34), bevel=2., soft=.8)
    f = [(-3, 4), (-3, -30), (-8, -40), (-8.6, -72), (-6, -72), (-5.4, -50), (-3.4, -50), (-3, -72), (-1.4, -72), (-1.2, -50), (1.2, -50), (1.4, -72), (3, -72), (3.4, -50), (5.4, -50), (6, -72), (8.6, -72), (8, -40), (3, -30), (3, 4)]; b.plate(S_(0, *f), GOLD, ("line", 0), bevel=1.6, soft=.3, lift=2)
    b.plate(S_(34, (-3, 4), (-3, -42), (3, -42), (3, 4)), COPPER, ("line", 34), bevel=1.4, lift=2); c = S_(34, (0, -52))[0]; e = turned([(9.4 * math.sin(ANG(t)), -14.5 * math.cos(ANG(t))) for t in range(0, 360, 6)], *c, 34); here = b.part(e); q = ANG(34); X, Y = b.x[here] - c[0], b.y[here] - c[1]; u, v = (X * math.cos(q) + Y * math.sin(q)) / 9.4, (-X * math.sin(q) + Y * math.cos(q)) / 14.5; nx, ny = -(u * math.cos(q) - v * math.sin(q)), -(u * math.sin(q) + v * math.cos(q)); b.lay(here, b.mask(here, [e]), COPPER, ("line", 34), 2, 1.6); e2 = turned([(7.4 * math.sin(ANG(t)), -12.2 * math.cos(ANG(t))) for t in range(0, 360, 6)], *c, 34); b.solid(here, b.mask(here, [e2]), nx * .8, ny * .8, COPPER, 0, 0)
    b.plate([(44, 66), (64, 66), (66, 74), (63, 99), (59, 106), (49, 106), (45, 99), (42, 74)], RED, ("line", 0), bevel=2.8, soft=1.4, lift=2.6); b.plate([(43.4, 64), (64.6, 64), (66, 74), (65, 82), (43, 82), (42, 74)], GOLD, ("line", 90), bevel=2., soft=1.2, lift=.8); b.screw(54, 74, 4.6, 40); b.ball(54, 98, 2.2, GOLD, .8)


@icon
def flights(b):
    # an airplane with a star engine, seen from above
    P_ = lambda *p: turned(p, 54, 54, 45)
    for m in (-1, 1):
        b.plate(P_((m * 3, -22), (m * 47, -14), (m * 51, -8), (m * 48, -2), (m * 3, 4)), GOLD, ("line", 45), bevel=2., soft=1.6); b.grave(*[P_((m * u, -21 + u * .16), (m * u, 3 - u * .10)) for u in range(12, 47, 6)], wide=.9, deep=.5); b.rivets(P_(*[(m * u, -17 + u * .15) for u in range(15, 47, 6)]), .9, STEEL)
        b.plate(P_((m * 2, 37), (m * 19, 42), (m * 20, 47), (m * 2, 49)), GOLD, ("line", 45), bevel=1.6, soft=1.2)
    a, c = P_((0, -34), (0, 53)); b.lathe(*a, *c, [(0, 7), (3, 8.6), (30, 8.4), (60, 5.4), (84, 2.6), (87, 1)], COPPER, 2.2); d = P_((0, -8))[0]; b.plate(turned([(-4.4, 0), (0, -8), (4.4, 0), (3.6, 9), (-3.6, 9)], *d, 45), "#22324E", None, lift=.3, bevel=1.2, soft=1.2); b.plate(P_((-1.5, 34), (1.5, 34), (2, 50), (-2, 50)), RED, ("line", 45), bevel=1.2)
    q = P_((0, -37))[0]; b.lathe(*P_((-15, -34))[0], *P_((15, -34))[0], [(0, 2.8), (1, 3.8), (4, 3.8), (5, 3), (8, 3), (9, 5), (21, 5), (22, 3), (25, 3), (26, 3.8), (29, 3.8), (30, 2.8)], IRON, 1.6); b.lathe(*P_((0, -42))[0], *P_((0, -30))[0], [(0, 5), (2, 8), (12, 9)], GOLD); b.plate(P_((-24, -46), (-4, -45), (0, -47), (4, -45), (24, -46), (24, -43), (4, -42), (0, -41), (-4, -42), (-24, -43)), STEEL, ("line", 135), bevel=1.6, soft=.6); b.ball(*P_((0, -45))[0], 3.6, STEEL)


@icon
def travel(b):
    # an airship: ribs, a propeller, a rudder
    b.plate([(78, 26), (102, 8), (105, 14), (98, 36)], RED, ("line", 90), bevel=1.8); b.plate([(78, 50), (102, 70), (105, 64), (98, 40)], RED, ("line", 90), bevel=1.8); pr = [(104 * t, 27 * max(0, 1 - abs((t - .42) / (.42 if t < .42 else .60)) ** 2.3) ** .62 + .3) for t in np.linspace(0, 1, 50)]
    b.lathe(2, 38, 106, 38, pr, GOLD, 2.4); f = lambda x: float(np.interp(x - 2, [t for t, _ in pr], [r for _, r in pr]))
    for x in (16, 30, 45, 60, 75, 89): r = f(x); b.grave([(x + r * .10 * math.cos(ANG(t)), 38 + r * .97 * math.sin(ANG(t))) for t in range(-90, 91, 10)], wide=1.2, deep=.55)
    for q in (-.5, .5): b.grave([(x, 38 + q * f(x) * 1.0) for x in np.linspace(6, 100, 30)], wide=.8, deep=.45)
    b.lathe(99, 38, 107, 38, [(0, 5), (5, 3), (8, 1.6)], STEEL); b.plate([(88, 37), (104, 35), (106, 38), (104, 41), (88, 39)], STEEL, ("line", 90), bevel=1.4)
    for x0, x1 in ((30, 36), (46, 48), (66, 60)): b.rod(x0, 60, x1, 78, 1.8, STEEL, .8)
    b.plate([(24, 76), (74, 76), (70, 90), (64, 95), (34, 95), (27, 89)], BRASS, ("line", 90), bevel=2.2, soft=1.4); [(b.disc(x, 84.5, 4, STEEL, 0, .8, 1.2), glass(b, x, 84.5, 2.7)) for x in (35, 47, 59)]
    b.rod(72, 86, 82, 86, 4, STEEL); b.plate([(80.5, 84), (79, 72), (83, 72), (83, 84), (84.5, 100), (81, 100), (80.5, 88)], COPPER, ("line", 0), bevel=1.6); b.ball(82, 86, 3.4, STEEL)


@icon
def car(b):
    # an early car: the engine drives the rear wheel by a chain
    b.tube(bend((8, 72), (14, 66), (30, 68), (78, 68), (96, 66), (102, 72)), 4.4, IRON)
    b.plate([(66, 66), (66, 44), (72, 38), (96, 38), (100, 46), (100, 66)], GOLD, ("line", 90), bevel=2.4, soft=1.2); b.grave(*[[(x, 44), (x, 60)] for x in range(75, 96, 5)], wide=1.4, deep=.7); b.lathe(100, 36, 100, 66, [(0, 2), (1, 4), (29, 4), (30, 3)], STEEL); b.disc(103, 44, 6.4, BRASS, 0, 2, 1.8); glass(b, 103, 44, 4.4, "#E8C869", .5)
    b.plate([(8, 66), (4, 32), (9, 26), (16, 28), (19, 50), (44, 50), (47, 56), (47, 66)], RED, ("line", 90), bevel=2.6, soft=1.6); b.grave([(12, 32), (16, 52)], [(22, 56), (42, 56)], wide=1.2, deep=.5)
    b.rod(66, 62, 50, 32, 3, STEEL); b.lathe(*at(49, 31, 13, 62), *at(49, 31, 13, 242), [(0, 1.4), (2, 2.2), (24, 2.2), (26, 1.4)], IRON)
    for x, r in ((23, 22), (87, 19)): b.disc(x, 105 - r, r, IRON, r - 3.6, 2, 1.6); b.reel(x, 105 - r, r - 3.2, GOLD, 10, .26, .84, .06, 6); b.disc(x, 105 - r, 4.6, STEEL, 0, 1, 1.4); b.screw(x, 105 - r, 2.6, x)
    q = (57, 78, 9, 1.9, 0); b.tube([(23, 76.2), (57, 71)], 1.8, STEEL, .8); b.tube([(23, 90), (57, 86)], 1.8, STEEL, .8); b.wheel(q, STEEL, 0); b.screw(57, 78, 2.4, 40)


@icon
def news(b):
    # a hand press: the lever turns the screw, the plate comes down on paper and type
    b.lathe(54, 97, 54, 107, [(0, 36), (2, 46), (9, 46), (10, 44)], IRON)
    for x in (17, 91): b.lathe(x, 14, x, 98, [(0, 4), (3, 6.5), (8, 6.5), (10, 4.4), (74, 4.4), (76, 7), (84, 7)], BRASS)
    b.plate([(8, 22), (22, 12), (40, 6), (68, 6), (86, 12), (100, 22), (100, 34), (76, 30), (66, 36), (42, 36), (32, 30), (8, 34)], GOLD, ("line", 90), bevel=2.4, soft=1.); b.disc(54, 21, 8.4, STEEL, 0, 1.2, 1.8); b.screw(54, 21, 5, 25)
    b.lathe(54, 34, 54, 66, [(0, 5.4)] + [(1 + 2.4 * i + d, r) for i in range(9) for d, r in ((0, 4.2), (1.2, 5.4))] + [(24, 5), (25, 9), (32, 9)], STEEL); b.lathe(54, 50, 100, 43, [(0, 3.4), (28, 2.6), (30, 4.4), (43, 4.4), (46, 3)], RED, 2, enamel=True); b.lathe(54, 50, 82, 45.7, [(0, 3.4), (28, 2.6)], STEEL)
    b.plate(box(26, 64, 82, 73, 2), IRON, ("line", 90), bevel=2.); b.plate([(22, 78), (86, 78), (94, 90), (14, 90)], "#F1EAD9", None, bevel=1., soft=.3); b.grave([(28, 81), (80, 81)], [(25, 84.4), (52, 84.4)], [(57, 84.4), (83, 84.4)], [(23, 87.4), (52, 87.4)], [(57, 87.4), (85, 87.4)], wide=1.3, deep=.75); b.plate(box(8, 90, 100, 98, 2), BRASS, ("line", 90), bevel=1.8)


@icon
def books(b):
    # a book of metal leaves that turn on a hinge
    for m in (-1, 1):
        b.plate([(54, 24), (54 + m * 50, 16), (54 + m * 52, 90), (54, 100)], RED, ("line", 0), bevel=2.2, soft=.8)
        for i in range(4): b.plate([(54, 24 - i * .8), (54 + m * 22, 14 - i * 1.6), (54 + m * (48 - i * 1.2), 13 - i * 1.4), (54 + m * (49 - i * 1.2), 85 - i * 1.6), (54 + m * 24, 86 - i * 1.6), (54, 96 - i * .8)], "#E3C98C" if i % 2 else STEEL, ("line", 90), bevel=1.2, soft=.5, lift=1.)
    b.wheel((30, 40, 14, 2., 0), GOLD, 0, lift=1.); b.ruby(30, 40, 3); b.grave([(16, 64), (43, 66)], [(16, 71), (43, 73)], [(16, 78), (34, 79)], [(66, 28), (94, 22)], [(66, 36), (94, 31)], [(66, 44), (94, 40)], [(66, 52), (94, 49)], [(66, 60), (84, 58)], wide=1.7, deep=.55)
    b.plate([(74, 8), (81, 7), (81, 34), (77.5, 30), (74, 35)], RED, ("line", 0), bevel=1.2, soft=.3)
    b.lathe(54, 15, 54, 103, [(0, 1), (1, 3)] + [(3 + 16.4 * i + d, r) for i in range(5) for d, r in ((0, 3.2), (.6, 4), (15, 4), (15.6, 3.2))] + [(87, 3), (88, 1)], GOLD, 2)


@icon
def recorder(b):
    # a phonograph: the needle writes the voice into the wax of the turning cylinder
    b.plate(box(4, 84, 104, 104, 4), BRASS, ("line", 90), bevel=2.4); b.screw(13, 94, 3, 20); b.screw(95, 94, 3, 80); b.grave([(26, 94), (82, 94)], wide=1.4, deep=.5)
    for x in (16, 88): b.plate([(x - 4, 60), (x + 4, 60), (x + 6, 86), (x - 6, 86)], IRON, ("line", 0), bevel=1.6)
    b.lathe(8, 67, 102, 67, [(0, 2), (12, 2), (12, 5), (14, 5), (14, 13)] + [(14 + 1.5 * i + d, r) for i in range(34) for d, r in ((0, 12.6), (.7, 13.2))] + [(66, 13), (66, 5), (68, 5), (68, 2.4), (92, 2.4)], "#A8662E", 2, fine=.3); b.bar([(100, 67), (100, 82)], 4.6, STEEL); b.lathe(98, 82, 109, 82, [(0, 3), (2, 4.4), (9, 4.4), (11, 3)], RED, enamel=True); b.screw(100, 67, 2.4, 30)
    a = (40, 54); b.lathe(*a, 88, 8, [(0, 3), (4, 3), (12, 4), (24, 6), (36, 10), (46, 16), (53, 23), (57, 27), (59, 27.5)], GOLD, 2.6); d = (88 - 40, 8 - 54); L = math.hypot(*d); c = (40 + d[0] / L * 59, 54 + d[1] / L * 59); w = math.degrees(math.atan2(d[1], d[0])); e = lambda r, q: turned([(r * q * math.sin(ANG(t)), -r * math.cos(ANG(t))) for t in range(0, 360, 5)], *c, w)
    b.plate(e(27.5, .30), BRASS, ("line", 0), lift=.4, bevel=1.6, soft=.3); b.dark(e(24.6, .26), .72); b.disc(40, 54, 8, STEEL, 0, 2, 1.8); b.disc(40, 54, 5, BRASS, 0, .6, 1.4); b.screw(40, 54, 2.2, 70)


@icon
def podcasts(b):
    # a ring microphone: the capsule hangs in springs so that no step is heard
    x, y = 54, 40; b.lathe(54, 78, 54, 107, [(0, 4), (2, 6), (7, 6), (9, 4), (16, 4), (18, 8), (22, 20), (24, 26), (28, 26), (29, 24)], IRON); b.disc(x, y, 39.5, BRASS, 32.5, 2.4, 2.8); b.screw(x, 76, 2.4, 30)
    for a in range(0, 360, 45): b.helix(*at(x, y, 22, a), *at(x, y, 33, a), 2.4, 4, 1.4, STEEL); b.ball(*at(x, y, 35.6, a), 2.2, STEEL, 1)
    b.disc(x, y, 23.5, GOLD, 0, 2.6, 3.); b.disc(x, y, 17.6, IRON, 0, .3, 1.); [b.disc(x + u * 4.4 + (v % 2) * 2.2, y + v * 3.9, 1.35, GOLD, 0, .3, .5) for v in range(-4, 5) for u in range(-4, 5) if math.hypot(u * 4.4 + (v % 2) * 2.2, v * 3.9) < 15.4]; [b.ball(*at(x, y, 20.6, a), 1.3, STEEL, .6) for a in range(30, 390, 60)]


@icon
def radio(b):
    # a crystal set: the slider tunes the coil, the frame above it catches the waves
    P0 = lambda r: [at(54, 32, r, a) for a in (0, 90, 180, 270)]; b.lathe(54, 2, 54, 74, [(0, 1.6), (2, 2.8), (72, 2.8)], STEEL); b.rod(24, 32, 84, 32, 4, STEEL)
    for r in (30, 25.5, 21, 16.5): q = P0(r); [b.rod(*q[i], *q[(i + 1) % 4], 1.7, COPPER, .8) for i in range(4)]
    for i in (1, 3): b.ball(*P0(31)[i], 3, BRASS)
    b.ball(54, 2.6, 3.4, RED, 1, 1, True); b.plate(box(3, 90, 105, 105, 3), BRASS, ("line", 90), bevel=2.4); b.screw(10, 97.5, 2.6, 20); b.screw(98, 97.5, 2.6, 70)
    b.coil(8, 77, 60, 77, 9.5, 18); b.rod(8, 62.500, 60, 62.500, 2.6, STEEL); b.lathe(34, 60, 34, 69, [(0, 3), (1, 4.4), (5, 4.4), (9, 1)], GOLD)
    b.disc(84, 76, 15.5, STEEL, 0, 2, 2.); b.grave(*[[at(84, 76, 11.4, a), at(84, 76, 14, a)] for a in range(-120, 121, 24)], wide=1.); b.disc(84, 76, 8.4, GOLD, 0, 1.6, 2.4); b.bar([(84, 76), at(84, 76, 12, 36)], 2., RED, .8, .8)


@icon
def tv(b):
    # the first television: a turning disc with a spiral of holes draws the picture line by line
    x, y = 42, 44; b.disc(x, y, 41, GOLD, 0, 2.4, 2.); b.grave(ring(x, y, 37) + ring(x, y, 37)[:2], wide=.7, deep=.5)
    for i in range(24): b.dark(ring(*at(x, y, 35 - i * .95, 15 * i + 40), 1.5), .88)
    b.disc(x, y, 12, STEEL, 0, 1.4, 2.); b.screw(x, y, 4.4, 30)
    b.plate(box(46, 24, 106, 78, 7), COPPER, ("line", 90), bevel=2.6, lift=3); b.plate(box(53, 31, 99, 71, 5), IRON, None, lift=0, bevel=1.); here = b.part(box(56, 34, 96, 68)); X, Y = (b.x[here] - 76) / 20, (b.y[here] - 51) / 17; m = b.mask(here, [box(56, 34, 96, 68, 5)], soft=1.); c = lin("#E39A4A") * (.55 + .7 * np.clip(1 - np.hypot(X * .7, Y * .8), 0, 1) + .10 * np.sin(b.y[here] * 3.1))[..., None] + (.45 * np.exp(-((X + .55) ** 2 / .10 + (Y + .6) ** 2 / .05)))[..., None]; b.put(here, m, c)
    b.lathe(54, 90, 54, 106, [(0, 34), (2, 46), (5, 50), (15, 50), (16, 48)], IRON); b.plate([(52, 78), (100, 78), (102, 92), (50, 92)], COPPER, ("line", 90), bevel=1.8); [(b.disc(u, 85, 4.4, STEEL, 0, 1.2, 1.4), b.grave([(u, 82), (u, 85)], wide=1.2)) for u in (64, 88)]; b.plate([(18, 82), (30, 82), (32, 92), (16, 92)], BRASS, ("line", 0), bevel=1.6)


@icon
def translate(b):
    # two type bars: one strikes with an A, the other with 文
    b.plate(arc(54, 96, 34, -64, 64, 30) + arc(54, 96, 12, 64, -64, 20), BRASS, ("ring", 54, 96), bevel=2.2); b.grave(*[[at(54, 96, 26, a), at(54, 96, 32, a)] for a in range(-54, 55, 12)], wide=1.6, deep=.7)
    for m, col in ((-1, STEEL), (1, STEEL)): b.bar([(54 + m * 7, 90), (54 + m * 17, 62), (54 + m * 26, 44)], 6.4, col, 2., 1.8); b.screw(54 + m * 7, 90, 4, 45 * m)
    b.plate(turned(box(-22, -25, 22, 25, 3), 27, 29, -7), GOLD, ("line", -7), bevel=3.); b.plate(turned(box(-23, -25, 23, 25, 3), 80, 29, 7), IRON, ("line", 7), bevel=3.)
    b.bar(turned([(-13, 17), (0, -17), (13, 17)], 27, 29, -7), 6., RED, 1.6, 1.8, ("line", -7)); b.bar(turned([(-7.5, 6.5), (7.5, 6.5)], 27, 29, -7), 5., RED, .2, 1.4, ("line", -7))
    T = lambda *p: turned(p, 80, 29, 7)
    for l in (T((-1.5, -19), (2, -13)), T((-17, -9), (17, -9)), T(*bend((9, -8), (4, 3), (-5, 12), (-16, 18))), T(*bend((-9, -8), (-4, 3), (5, 12), (16, 18)))): b.bar(l, 4.8, "#EBC677", 1.2, 1.5, ("line", 7))


@icon
def school(b):
    # a microscope: the knob moves the tube up and down on its rack
    b.plate([(16, 92), (60, 92), (96, 98), (102, 106), (6, 106), (8, 98)], IRON, ("line", 90), bevel=2.4, soft=1.); arm = bend((60, 22), (80, 28), (94, 46), (94, 68), (82, 84), (64, 94)); b.bar(arm, 11, BRASS, 2.4, 3.2, ("line", 30))
    b.plate(box(12, 70, 70, 77, 1.5), STEEL, ("line", 90), bevel=1.8, lift=2); b.plate(box(24, 66.500, 50, 70.500), "#9CC7D8", None, bevel=.8, lift=.6); b.rod(66, 74, 84, 74, 7, STEEL); b.disc(38, 87, 8, STEEL, 0, 1.6, 2.); glass(b, 38, 87, 6, "#9DB8D6", .7)
    a, c = (62, 2), (38, 64); b.lathe(*a, *c, [(0, 6), (1, 8.4), (6, 8.4), (8, 6), (13, 6), (13, 8), (42, 8), (43, 9.6), (47, 9.6), (49, 7.5), (54, 6), (56, 5), (62, 3.6), (66, 2.6)], GOLD, 2.4); b.lathe(*a, a[0] + (c[0] - a[0]) * .12, a[1] + (c[1] - a[1]) * .12, [(0, 6), (1, 8.8), (6.5, 8.8), (8, 7)], IRON, 0)
    b.disc(86, 42, 9.6, STEEL, 0, 2.2, 2.4); b.grave(*[[at(86, 42, 7.6, t), at(86, 42, 9.8, t)] for t in range(0, 360, 15)], wide=.9); b.screw(86, 42, 3.6, 30); b.disc(88, 64, 6.4, STEEL, 0, 1.8, 1.8); b.screw(88, 64, 2.8, 100)


@icon
def drawing(b):
    # a wheel rolls inside a toothed ring, the pen in it draws a flower of lines
    x, y, N, z = 50, 56, 42, 2.3; R = N * z / 2; b.disc(x, y, R + 3, "#F1EAD9", 0, .4, .6, .4)
    p2 = [(x + 25 * (1 - .42 * math.cos(8 * t)) * math.sin(t), y - 25 * (1 - .42 * math.cos(8 * t)) * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 260)]; p3 = [(x + 25 * (1 + .42 * math.cos(8 * t)) * math.sin(t), y - 25 * (1 + .42 * math.cos(8 * t)) * math.cos(t)) for t in np.linspace(0, 2 * math.pi, 260)]
    b.bar(p2, 1.8, "#A8262C", .2, .5, None); b.bar(p3, 1.8, BLUE, .2, .5, None)
    inner = [at(x, y, rr, 360 / N * (i + f)) for i in range(N) for f, rr in ((-.5, R + 1.1 * z), (-.30, R + 1.1 * z), (-.20, R - .2 * z), (-.12, R - .9 * z), (.12, R - .9 * z), (.20, R - .2 * z), (.30, R + 1.1 * z))]; here = b.part(ring(x, y, R + 9)); b.lay(here, b.mask(here, [ring(x, y, R + 8.4)], [inner]), BRASS, ("ring", x, y), 2.4, 1.8)
    w = 128; n = 16; c = at(x, y, z * (N - n) / 2, w); b.wheel((*c, n, z, w + (.5 - (w * N / 360) % 1) * 360 / n), STEEL, 0, lift=2.6)
    for a in range(0, 360, 60): b.dark(ring(*at(*c, 9, a), 2.3), .8)
    t = at(*c, 9, 330); b.lathe(*t, t[0] + 36, t[1] - 62, [(0, .5), (6, 2.2), (6, 3), (10, 4.4)], STEEL, 2.4); s0 = (t[0] + 36 / 71.7 * 10, t[1] - 62 / 71.7 * 10); b.lathe(*s0, t[0] + 36, t[1] - 62, [(0, 4.4), (1, 5.2), (46, 5.2), (46, 5.8), (50, 5.8), (50, 5), (57, 4)], RED, 2.6, enamel=True); s1 = (t[0] + 36 / 71.7 * 56, t[1] - 62 / 71.7 * 56); b.lathe(*s1, t[0] + 36, t[1] - 62, [(0, 5.8), (5, 5.8), (6, 5), (12, 3.6)], GOLD, 0)


@icon
def recipes(b):
    # an egg beater: one crank turns both whisks against each other
    b.lathe(54, 1, 54, 26, [(0, 6), (2, 9), (12, 9.6), (18, 6.5), (25, 5)], RED, enamel=True); b.plate([(48, 22), (60, 22), (62, 60), (46, 60)], STEEL, ("line", 0), bevel=2.)
    for m in (-1, 1):
        x = 54 + m * 15
        for h, back in ((13.5, 1), (13.5, 0), (5, 0)): b.tube(bend((x, 62), (x + h * .9, 70), (x + h, 84), (x + h * .55, 98), (x, 103), (x - h * .55, 98), (x - h, 84), (x - h * .9, 70), (x, 62)), 2.6 if not back else 2.2, STEEL if not back else IRON, 1.2)
        b.lathe(x, 54, x, 106, [(0, 3), (10, 3), (11, 1.4), (50, 1.4), (52, 1)], STEEL); b.edge_on(x, 55, 9, 7, 9, GOLD, 1.4)
    w = (54, 36, 30, 1.45, 3); b.wheel(w, GOLD, 5, .26, .74, .10, 2.4); b.bar([(54, 36), (89, 28)], 5, STEEL, 2.2); b.screw(54, 36, 4.2, 30); b.disc(89, 28, 6.6, RED, 0, 2.2, 3.); b.screw(89, 28, 2.6, 80, STEEL)


@icon
def coffee(b):
    # a coffee mill: the crank grinds, the drawer catches it
    b.plate(box(17, 56, 91, 98, 3), GOLD, ("line", 90), bevel=2.6); b.plate(box(11, 96, 97, 106, 2.5), BRASS, ("line", 90), bevel=2.2); b.plate(box(12, 51, 96, 59, 2.5), BRASS, ("line", 90), bevel=2.)
    b.plate(box(28, 68, 80, 92, 1.5), "#D2A24C", ("line", 90), bevel=2., lift=1.); b.ball(54, 80, 4.6, STEEL); [b.screw(x, y, 2.3, x + y) for x in (22, 86) for y in (65, 90)]
    here = b.part([(20, 24), (88, 54)]); beans = [(34, 29, 30), (44, 26, 100), (55, 28, 10), (66, 26, 70), (75, 29, 140), (39, 23, 60), (50, 21, 150), (61, 21, 30), (70, 23, 110)]
    for u, v, a in beans: e = turned([(5.2 * math.sin(ANG(t)), 3.7 * math.cos(ANG(t))) for t in range(0, 360, 12)], u, v, a); h2 = b.part(e); b.solid(h2, b.mask(h2, [e]), (b.x[h2] - u) / 5.4, (b.y[h2] - v) / 5.0, "#5A3018", 0, .8, .8); b.grave(turned([(-4.2, .3), (-1, -.5), (1, .5), (4.2, -.3)], u, v, a), wide=.9)
    b.lathe(54, 27, 54, 53, [(0, 31), (1, 33), (4, 33), (5, 30), (12, 27), (18, 18), (22, 13), (26, 14)], BRASS, 2.); b.lathe(54, 8, 54, 30, [(0, 3), (1, 4.6), (6, 4.6), (7, 2.8), (22, 2.8)], STEEL); b.tube(bend((54, 12), (70, 9), (82, 14), (96, 14)), 4.6, STEEL, 2); b.lathe(97, 1, 97, 17, [(0, 4), (2, 6.6), (7, 6.6), (12, 3.6), (16, 3.4)], RED, 1.6, enamel=True)


@icon
def tickets(b):
    # the punch of a conductor: press the handles, and there is one more hole
    b.plate([(2, 14), (56, 2), (59, 14), (55.5, 17.5), (61, 23), (64, 36), (10, 48), (7, 35), (10.5, 31), (5, 26)], "#DDB670", ("line", 78), bevel=1.2, soft=.4); b.grave([(14, 21), (34, 16.6)], [(16, 29), (30, 26)], [(18, 37), (36, 33)], wide=2., deep=.65); [b.dark(ring(u, v, 2.6), .85) for u, v in ((44, 13), (47, 26))]
    b.helix(72, 74, 84, 62, 4.4, 4, 2.2, STEEL)
    b.plate([(34, 40), (31, 30), (36, 24), (46, 26), (60, 44), (70, 50), (90, 56), (104, 68), (106, 75), (100, 76), (88, 66), (68, 62), (56, 60), (42, 50)], STEEL, ("line", 120), bevel=2.6, soft=1.6, lift=2.4)
    b.plate([(28, 50), (26, 40), (30, 37), (40, 42), (58, 48), (64, 56), (70, 74), (80, 94), (80, 103), (73, 103), (62, 86), (52, 66), (40, 58)], GOLD, ("line", 145), bevel=2.6, soft=1.6, lift=2.6); b.disc(60, 56, 9, BRASS, 0, 1.4, 2.); b.screw(60, 56, 5, 35)


@icon
def flashlight(b):
    # a dynamo torch: each press of the lever spins the wheel that makes the light
    P1 = lambda t, s=0: (12 + t * .7071 + s * .7071, 98 - t * .7071 + s * .7071)
    b.bar([P1(12, 21), P1(30, 22), P1(58, 15), P1(63, 9)], 5.4, RED, 2., 2.); b.lathe(*P1(0), *P1(74), [(0, 7), (2, 10), (9, 10), (10, 9), (56, 9), (58, 11), (62, 11), (70, 14), (74, 16)], BRASS, 2.4); b.grave(*[[P1(t, -7), P1(t, 7)] for t in range(14, 34, 4)], wide=1.2, deep=.6)
    b.lathe(*P1(72), *P1(106), [(0, 14), (4, 18), (14, 25), (18, 27), (24, 27), (26, 25)], GOLD, 2.4); c = P1(97); e = lambda r, q, s=0: turned([(r * math.sin(ANG(t)), -r * q * math.cos(ANG(t))) for t in range(0, 360, 5)], *P1(97 + s), 45)
    b.plate(e(26, .34), STEEL, ("line", 135), lift=.6, bevel=1.6, soft=.3); el = e(22.4, .28); here = b.part(el); u = ((b.x[here] - c[0]) + (b.y[here] - c[1])) * .7071 / 22.4; v = ((b.x[here] - c[0]) - (b.y[here] - c[1])) * .7071 / 6.5; b.put(here, b.mask(here, [el]), lin("#FFD87A") * (.75 + .5 * np.exp(-(u * u + v * v) / .3))[..., None] + (.35 * np.exp(-((u + .5) ** 2 / .02 + v * v / .3)))[..., None])
    q = P1(46, 0); b.disc(*q, 12.5, IRON, 0, 1.4, 1.6); b.wheel((*q, 14, 1.5, 6), GOLD, 0, lift=1.4); b.ruby(*q, 3.2)


@icon
def compass(b):
    # the needle floats on a stone
    x, y = 54, 60; b.lathe(54, 0, 54, 14, [(0, 3), (2, 6.5), (8, 6.5), (10, 4), (14, 4)], STEEL, knurl=16); b.tube(arc(54, 6, 9, -150, 150, 30), 2.6, BRASS, 1.2); b.disc(x, y, 46, BRASS, 0, 2.4, 3.); b.disc(x, y, 40, GOLD, 0, .4, 1.6); b.disc(x, y, 37, "#EDE4CE", 0, 0, 1., .6)
    b.grave(*[[at(x, y, 31.5 if a % 90 else 29, a), at(x, y, 35, a)] for a in range(0, 360, 15)], wide=1.1, deep=.7)
    for a in range(45, 405, 90): b.plate([at(x, y, 24, a), at(x, y, 5, a + 45), (x, y), at(x, y, 5, a - 45)], STEEL, ("line", a), lift=.4, bevel=.8, soft=.1)
    for a in range(0, 360, 90): b.plate([at(x, y, 29, a), at(x, y, 7, a + 45), (x, y)], BRASS, ("line", a), lift=.6, bevel=.8, soft=.1); b.plate([at(x, y, 29, a), at(x, y, 7, a - 45), (x, y)], "#F0D08A", ("line", a), lift=.6, bevel=.8, soft=.1)
    b.plate([at(x, y, 32, 28), at(x, y, 6.5, 118), at(x, y, 6.5, 298)], RED, ("line", 28), lift=2.6, bevel=2., soft=.2); b.plate([at(x, y, 32, 208), at(x, y, 6.5, 118), at(x, y, 6.5, 298)], BLUE, ("line", 28), lift=2.6, bevel=2., soft=.2); b.ruby(x, y, 4)


@icon
def scanner(b):
    # a measuring bench: the screw moves the lens along the sheet, line by line
    b.plate([(14, 26), (94, 26), (94, 92), (14, 92)], "#F1EAD9", None, bevel=1.2, soft=.6); b.grave([(26, 36), (74, 36)], [(26, 44), (82, 44)], [(26, 78), (82, 78)], [(26, 85), (62, 85)], wide=2., deep=.6)
    for y in (13, 98): b.lathe(2, y, 106, y, [(0, 3), (1, 6), (9, 6), (9, 3.4), (95, 3.4), (95, 6), (103, 6), (104, 3)], STEEL)
    b.lathe(97, 6, 97, 107, [(0, 3), (2, 5), (8, 5)] + [(9 + 3 * i + d, r) for i in range(28) for d, r in ((0, 2.6), (1.5, 4))] + [(94, 5), (99, 5), (101, 3)], BRASS); b.lathe(11, 8, 11, 104, [(0, 2.6), (96, 2.6)], STEEL)
    here = b.part([(16, 54), (92, 75)]); g = np.exp(-((b.y[here] - 70.5) / 1.5) ** 2) * (np.abs(b.x[here] - 54) < 38); b.a[here] = mix(b.a[here], lin("#E8242C") * 1.1, g * .95 * b.m[here]); b.plate(box(3, 52, 105, 67, 3.5), BRASS, ("line", 90), bevel=2.4, lift=2.6); [b.screw(x, 59.5, 3, x) for x in (11, 97)]
    b.disc(54, 59.5, 14.5, IRON, 0, 2.4, 2.); b.disc(54, 59.5, 11.5, GOLD, 0, .4, 1.6); glass(b, 54, 59.5, 8.4)


@icon
def security(b):
    # a lever lock: the right key lifts all levers to one height, then the bolt can slide
    b.plate(box(72, 34, 107, 58, 3), STEEL, ("line", 90), bevel=2.8, lift=2.); b.grave([(94, 36), (94, 56)], wide=1.2, deep=.5)
    b.plate(box(4, 6, 84, 102, 6), IRON, ("line", 0), bevel=2.6); b.plate(box(80, 2, 88, 106, 2), BRASS, ("line", 0), bevel=2.); [b.screw(84, y, 2.4, y) for y in (12, 96)]; b.plate(box(30, 37, 80, 55, 2), STEEL, ("line", 90), bevel=2., lift=1.4)
    for i, (c, d) in enumerate(((COPPER, 9), (STEEL, 4.5), (GOLD, 0))): b.plate([(u, v - d) for u, v in bend((12, 27), (17, 18), (32, 17), (54, 18), (74, 22), (77, 30), (70, 37), (60, 46), (47, 56), (35, 47), (26, 38), (15, 36), (12, 27), n=6)], c, ("line", 95), bevel=1.6, soft=1.2, lift=1.6)
    b.screw(19, 27, 5, 30); b.disc(62, 47, 4.4, BRASS, 0, 1.4, 1.6); b.disc(46, 78, 17, BRASS, 0, 1.8, 2.4); b.grave(ring(46, 78, 13.6) + ring(46, 78, 13.6)[:2], wide=.8, deep=.5); b.dark(ring(46, 74, 4.6), .92); b.dark([(43.6, 75), (48.4, 75), (50, 88), (42, 88)], .92); [b.screw(x, y, 2.6, x + y) for x, y in ((13, 93), (71, 93))]


@icon
def assistant(b):
    # a figure to wind up: it bows, lifts its arm, and helps
    b.key(76, 62, .78, 90); b.lathe(54, 1, 54, 14, [(0, 1.5), (1.5, 3.6), (4, 3.6), (6, 1.5), (13, 1.5)], RED, enamel=True)
    for m in (-1, 1): b.lathe(54 + m * 13, 84, 54 + m * 13, 107, [(0, 4), (12, 4), (13, 5), (15, 6), (18, 10), (23, 10.5)], STEEL)
    b.tube(bend((32, 56), (17, 54), (12, 38), (12, 28)), 6, STEEL); b.tube(bend((74, 74), (88, 80), (92, 90)), 6, STEEL)
    b.tube(arc(12, 20, 6, 130, 410, 24), 3.6, BRASS); b.tube(arc(94, 95, 5.6, -30, 250, 24), 3.6, BRASS)
    b.lathe(54, 42, 54, 52, [(0, 6), (9, 6)], STEEL); b.lathe(54, 48, 54, 90, [(0, 14), (2, 21), (6, 24), (30, 27), (38, 27), (41, 24)], GOLD, 2.2); b.disc(54, 69, 14.5, IRON, 0, .6, 1.4); w = (49, 71, 12, 1.42, 0); b.wheel(w, BRASS, 0, lift=1.2); q = next_to(w, 8, 50); b.wheel(q, STEEL, 0, lift=1.2); b.ruby(49, 71, 2.6); b.screw(*q[:2], 2, 20); b.tube(ring(54, 69, 14.6) + ring(54, 69, 14.6)[:2], 2.6, STEEL, .8)
    b.lathe(54, 12, 54, 45, [(0, 10), (2, 17), (6, 20), (27, 20), (31, 17), (33, 13)], STEEL, 2.2)
    for m in (-1, 1): b.disc(54 + m * 9.5, 27, 7, BRASS, 0, 1.4, 1.8); glass(b, 54 + m * 9.5, 27, 4.8, "#7FB9E6", .7); b.lathe(54 + m * 20, 28, 54 + m * 26, 28, [(0, 5), (4, 5), (6, 3)], BRASS)
    b.grave([(46, 38.5), (62, 38.5)], wide=1.8)


@icon
def downloads(b):
    # block and tackle: hand over hand the load comes down
    b.plate(box(12, 1, 96, 11, 2.5), IRON, ("line", 90), bevel=2.2); [b.screw(x, 6, 2.6, x) for x in (22, 86)]; b.lathe(54, 9, 54, 18, [(0, 5), (4, 4), (9, 3)], STEEL)
    for x in (39.5, 68.5): b.tube([(x, 25), (x, 58 if x > 50 else 66)], 2.8, "#D9B77A", 1.); [b.grave([(x - 1.2, v + 1.4), (x + 1.2, v)], wide=.7, deep=.45) for v in np.arange(30, 60, 2.6)]
    b.reel(54, 26, 16, BRASS, 5, .30, .70, .13, 0); b.disc(54, 26, 16.5, STEEL, 13.4, .6, 1.4); b.plate([(48, 13), (60, 13), (61, 40), (54, 45), (47, 40)], GOLD, ("line", 0), bevel=2., soft=1.4); b.screw(54, 26, 4, 30)
    b.ball(39.5, 67, 4, RED, 1.2, 1, True); b.lathe(68.5, 54, 68.5, 60, [(0, 2.6), (2, 4), (6, 4)], STEEL)
    b.tube(bend((68.5, 58), (73, 63), (70, 69), (65, 67)), 3, STEEL, 1.6); b.tube(arc(68.5, 72, 5, 0, 360, 24), 2.6, IRON, 1.2); b.lathe(68.5, 75, 68.5, 98, [(0, 4), (3, 5), (4, 11), (6, 13.5), (19, 15.5), (22, 15.5), (23, 14)], COPPER, 2.4); b.digit("5", 68.5, 87, 7, 9.5, 1.9)
    b.plate([(6, 82), (14, 82), (18, 100), (90, 100), (94, 82), (102, 82), (97, 107), (11, 107)], STEEL, ("line", 90), bevel=2.6, soft=1.2)


@icon
def cloud(b):
    # the cloud of an old theater: cranks below move its plates against each other
    def puff(ps, base, y0): here = b.part([(2, 2), (106, 84)]); m = b.mask(here, [ring(u, v, r) for u, v, r in ps] + [box(ps[0][0], y0 - 16, ps[-1][0], y0)]) * (b.y[here] < y0); return here, b.round(m, .5)
    b.lathe(54, 95, 54, 107, [(0, 30), (2, 40), (10, 40), (12, 38)], IRON)
    for x, dx in ((30, 6), (78, -6)): b.bar([(x + dx, 87), (x, 62)], 4.4, STEEL); b.disc(x, 88, 10.5, BRASS, 0, 2, 2.4); b.screw(x + dx, 83, 2.6, x); b.screw(x, 90, 2.6, 20, STEEL)
    b.rod(30, 88, 78, 88, 2.6, STEEL, .6)
    h, m = puff([(28, 38, 15), (45, 26, 20), (68, 24, 20), (86, 38, 15)], IRON, 56); b.lay(h, m, "#5E7FB4", ("line", 80), 2, 2.4); h, m = puff([(16, 58, 14), (34, 47, 17), (57, 42, 21), (78, 52, 16), (92, 60, 12)], STEEL, 72); b.lay(h, m, STEEL, ("line", 90), 3.4, 3.); b.rivets([(14, 66), (32, 66), (54, 66), (76, 66), (94, 66)], 1.8)
    b.grave(arc(37, 50, 10, -70, 60, 20), arc(60, 46, 13, -60, 70, 20), wide=1.1, deep=.35)


@icon
def home(b):
    # a cuckoo clock: two weights drive it, the bird tells the hour
    for x, y in ((38, 106), (70, 101)): [b.tube(ring(x, v, 1.7, 14) + ring(x, v, 1.7, 14)[:1], 1., GOLD, .4) for v in np.arange(74, y - 12, 3.2)]; b.lathe(x, y - 16, x, y + 2, [(0, 1.5), (2, 3), (5, 5.4), (10, 6), (14, 4.6), (18, 1)], IRON)
    b.rod(54, 72, 54, 92, 2, STEEL); b.dish(54, 95, 6.6, GOLD)
    b.plate([(22, 34), (54, 12), (86, 34), (86, 76), (22, 76)], BRASS, ("line", 0), bevel=2.4); b.plate(box(17, 73, 91, 80, 2), IRON, ("line", 90), bevel=2.)
    for m in (-1, 1): b.plate([(54, 1), (54 + m * 51, 36), (54 + m * 46, 45), (54, 14)], COPPER, ("line", 90 + m * 34), bevel=2.6, soft=.4, lift=2.6); b.screw(54 + m * 44, 36.5, 2.6, 40 * m)
    b.disc(54, 56, 16, STEEL, 0, 1.4, 2.2); b.grave(*[[at(54, 56, 11.4, a), at(54, 56, 14, a)] for a in range(0, 360, 30)], wide=1.3); b.bar([(54, 56), at(54, 56, 10.5, 60)], 2., BLUE, .8, .8); b.bar([(54, 56), at(54, 56, 7.5, 305)], 2.4, BLUE, .8, .8); b.ruby(54, 56, 1.7)
    b.plate(arc(54, 29, 8, -90, 90, 20) + [(62, 38), (46, 38)], "#2A231D", None, lift=0, bevel=.5); b.ball(53.5, 32, 4.4, "#5E7FB4", .6, 1, True); b.plate([(49.500, 31), (43, 33), (49.5, 34.5)], GOLD, None, lift=.8, bevel=.8, soft=.1); b.ball(52, 30.8, .9, "#16141C", 0)


@icon
def people(b):
    # two bell strikers: by turns they swing their hammers against the bell
    b.lathe(54, 95, 54, 107, [(0, 40), (2, 50), (10, 50), (12, 48)], IRON); b.lathe(54, 22, 54, 34, [(0, 2), (2, 4), (4, 2.4), (12, 2.4)], STEEL); b.tube(bend((38, 96), (38, 50), (42, 28), (54, 21), (66, 28), (70, 50), (70, 96)), 3.4, STEEL)
    b.lathe(54, 32, 54, 66, [(0, 4), (2, 8), (6, 10), (18, 11.5), (26, 15), (31, 19), (34, 19)], GOLD, 2.2); b.ball(54, 68.5, 4, STEEL)
    for m, c in ((-1, COPPER), (1, "#5E7FB4")):
        x = 54 + m * 35; b.lathe(x, 46, x, 97, [(0, 5), (2, 9), (6, 10.5), (18, 9), (24, 11), (44, 15.5), (50, 16)], c, 2.); b.lathe(x, 69, x, 74, [(0, 11.2), (1, 12), (4, 12.4), (5, 12)], GOLD, .6); b.rivets([(x, 82), (x, 89)], 1.5); b.lathe(x, 41, x, 48, [(0, 4), (7, 4)], STEEL); b.ball(x, 32, 11, STEEL, 2); b.lathe(x, 17, x, 29, [(0, 1), (2, 3), (5, 8), (9, 11.5), (12, 11.8)], BRASS, 1)
        h = (54 + m * 23.5, 47); b.bar([(x, 56), (54 + m * 28, 62), h], 4.6, STEEL, 1.6); b.lathe(h[0] - 5.4, h[1] - 1, h[0] + 5.4, h[1] - 1, [(0, 3.4), (1, 4.4), (9.8, 4.4), (10.8, 3.4)], IRON); b.screw(x, 56, 3, 40 * m)


@icon
def plants(b):
    # a clockwork flower: rods open its petals, a crank in the pot moves them
    b.lathe(54, 40, 54, 78, [(0, 2.6), (38, 2.6)], STEEL)
    for m in (-1, 1): b.plate([(54, 73)] + bend((54, 73), (54 + m * 18, 62), (54 + m * 42, 48), n=8) + bend((54 + m * 42, 48), (54 + m * 36, 68), (54 + m * 16, 76), (54, 76), n=8), GREEN, ("line", 60 * m), bevel=2., soft=.4); b.grave(bend((54 + m * 4, 73), (54 + m * 20, 66), (54 + m * 37, 53)), wide=1.1, deep=.5); b.rivets([(54 + m * 9, 71.5)], 1.6)
    for a, c in ((-62, COPPER), (62, COPPER), (-33, GOLD), (33, GOLD), (0, COPPER)): b.plate(turned([(0, 2), (-6, -8), (-11, -22), (-9.5, -32), (0, -41), (9.5, -32), (11, -22), (6, -8)], 54, 43, a), c, ("line", a), bevel=2.4, soft=1.2, lift=1.8); b.grave(turned([(0, -10), (0, -32)], 54, 43, a), wide=1., deep=.45)
    b.disc(54, 43, 9, BRASS, 0, 1.6, 2.2); b.ruby(54, 43, 3.6)
    b.lathe(54, 76, 54, 107, [(0, 24), (1, 26), (7, 26), (8, 23), (27, 16.5), (31, 17)], BRASS, 2.2); b.rod(75, 92, 86, 92, 3.6, STEEL); b.bar([(86, 92), (86, 101)], 3.6, STEEL); b.lathe(85, 101, 94, 101, [(0, 2.4), (2, 3.6), (7, 3.6), (9, 2.4)], RED, enamel=True); b.wheel((54, 94, 12, 1.2, 0), STEEL, 0, lift=1.2); b.screw(54, 94, 2.6, 30)


@icon
def sleep(b):
    # the moon of a watch: a toothed disc carries it past the opening, and it goes down behind the hills
    x, y = 54, 50; w = (x, y, 44, 2.1, 2); b.wheel(w, GOLD, 0, lift=2.); b.disc(x, y, 41, BRASS, 0, .6, 2.); b.disc(x, y, 36, "#22356E", 0, 0, 1.4)
    here = b.part(ring(x, y, 36)); b.put(here, b.mask(here, [ring(x, y, 35.4)]) * .55, lin("#101B44") * np.ones(b.x[here].shape + (1,), F))
    for u, v, r in ((33, 40, 3.4), (76, 32, 4), (80, 52, 2.8), (40, 24, 2.6), (62, 20, 2.)): b.plate([at(u, v, r * (1.35 if i % 2 == 0 else .5), 36 * i) for i in range(10)], GOLD, None, lift=.4, bevel=.8, soft=.1)
    b.ball(54, 45, 16.5, "#F0CF86", 2.4); [b.dark(ring(u, v, r), .22) for u, v, r in ((49, 41, 3.6), (59, 48, 4.4), (51, 52, 2.2), (58, 37, 2))]
    o = arc(x, y, 38, 98, 262, 50); b.plate(o + arc(34, 72, 17, -75, 62, 24) + arc(74, 72, 17, -62, 75, 24), STEEL, ("line", 90), bevel=2.6, soft=.5, lift=2.6); [b.screw(u, 72, 2.8, u) for u in (34, 74)]
    b.lathe(54, 92, 54, 107, [(0, 5), (3, 5), (5, 8), (9, 20), (13, 22), (15, 21)], BRASS)


@icon
def calm(b):
    # balls on threads: one falls, one flies, the others hang still
    b.lathe(54, 95, 54, 107, [(0, 40), (2, 49), (10, 49), (12, 47)], IRON); b.tube(bend((12, 96), (12, 40), (12, 14), (20, 6), (54, 6), (88, 6), (96, 14), (96, 40), (96, 96), n=8), 6, BRASS, 2)
    for i in range(4): x = 40.5 + 13 * i - 4; b.rod(x, 9, x, 62, 1.1, STEEL, .5); b.lathe(x, 58, x, 64, [(0, 1.4), (5, 2.4)], GOLD, .5); b.ball(x, 69, 6.6, STEEL, 2)
    c = at(23.5, 9, 60, 203); b.rod(23.5, 9, *at(23.5, 9, 53, 203), 1.1, STEEL, .5); b.lathe(*at(23.5, 9, 49, 203), *at(23.5, 9, 55, 203), [(0, 1.4), (5, 2.4)], GOLD, .5); b.ball(*c, 6.6, RED, 2, 1, True)


@icon
def sports(b):
    # a high wheel: one turn of the pedals, one turn of the large wheel
    x, y, r = 42, 66, 40; b.disc(x, y, r, IRON, r - 4, 2, 2.); b.disc(x, y, r - 3.6, GOLD, r - 6.4, .8, 1.4); [b.rod(*at(x, y, 6, a + 12), *at(x, y, r - 5.6, a), .95, STEEL, .5) for a in range(0, 360, 20)]
    u, v = 93, 91.500; b.disc(u, v, 14.5, IRON, 11.2, 2, 1.6); b.disc(u, v, 11.4, GOLD, 9.4, .6, 1.); [b.rod(u, v, *at(u, v, 10, a), .9, STEEL, .4) for a in range(0, 360, 36)]; b.disc(u, v, 3.6, BRASS)
    b.tube(bend((47, 18), (62, 19), (78, 34), (88, 60), (93, 91)), 4.6, STEEL, 2); b.lathe(44, 10, 42, 66, [(0, 3), (4, 3.4), (50, 2.6), (56, 3)], STEEL, 2); b.tube(bend((28, 20), (34, 13), (44, 11), (54, 13)), 3.4, STEEL); b.lathe(20, 24, 31, 17, [(0, 2.4), (2, 3.6), (10, 3.2), (13, 2.4)], RED, 1.4, enamel=True); b.plate([(52, 13), (56, 8), (66, 10), (80, 9), (83, 14), (72, 17), (58, 17)], "#7A4526", None, bevel=2.4, soft=1.2, lift=1.6); b.rod(66, 16, 66, 22, 3, STEEL)
    b.disc(x, y, 7.4, BRASS, 0, 1.6, 2.); b.bar([(x, y), (50, 81)], 4, STEEL, 1.8); b.lathe(44, 82, 58, 82, [(0, 2.4), (1, 3.4), (13, 3.4), (14, 2.4)], IRON); b.screw(x, y, 3.4, 30)


@icon
def work(b):
    # a bench vise: the screw closes the jaws on the work
    b.lathe(54, 88, 54, 107, [(0, 16), (3, 18), (8, 24), (10, 40), (12, 44), (18, 44), (19, 42)], IRON); [b.screw(x, 101.500, 2.8, x) for x in (22, 86)]
    b.lathe(4, 62, 80, 62, [(0, 5.4)] + [(1 + 3.1 * i + d, r) for i in range(15) for d, r in ((0, 4.6), (1.5, 6.2))] + [(50, 5), (76, 5)], STEEL)
    b.plate([(56, 24), (76, 24), (78, 40), (92, 46), (98, 58), (98, 74), (84, 90), (48, 90), (46, 76), (60, 72), (60, 48), (56, 42)], GOLD, ("line", 90), bevel=3., soft=1.8, lift=2.4); b.plate([(22, 24), (42, 24), (42, 42), (38, 48), (38, 72), (30, 78), (18, 72), (16, 50), (22, 42)], GOLD, ("line", 90), bevel=3., soft=1.8, lift=2.4)
    b.plate(box(36.5, 20, 43.5, 42, 1), STEEL, ("line", 0), bevel=1.4); b.plate(box(55, 20, 62, 42, 1), STEEL, ("line", 0), bevel=1.4); [b.grave([(l, v), (l + 7, v)], wide=.7, deep=.5) for l in (36.5, 55) for v in range(23, 41, 3)]
    b.wheel((49.2, 11, 10, 2.1, 18), COPPER, 0, lift=1.); b.plate(box(43.5, 11, 55, 38, .5), COPPER, ("line", 0), bevel=1.6, lift=.6); b.ruby(49.2, 11, 2.6); b.lathe(0, 62, 12, 62, [(0, 6), (2, 8), (10, 8), (12, 6)], BRASS); b.lathe(6, 38, 6, 86, [(0, 2), (1, 4), (5, 4), (6, 2.4), (42, 2.4), (43, 4), (47, 4), (48, 2)], STEEL, 2); b.disc(80, 62, 8, BRASS, 0, 1.4, 2.); b.screw(80, 62, 4.6, 40)


@icon
def gifts(b):
    # jack in the box: when the crank has turned far enough, the lid flies open
    b.plate([(16, 65), (3, 30), (11, 25), (26, 63)], GOLD, ("line", 0), bevel=2.2); b.helix(54, 40, 54, 73, 13, 4, 3.4, STEEL); b.ball(54, 26, 15.5, "#F0CF86", 2.4)
    b.lathe(54, 1, 54, 21, [(0, 1), (2, 4), (5, 4), (7, 2), (10, 6), (15, 12), (18, 16.500), (20, 16.500)], RED, 1.4, enamel=True); [b.ball(54 + m * 5.6, 27, 2.1, "#16141C", .3, 1, True) for m in (-1, 1)]; b.ball(54, 31.5, 2.6, RED, .6, 1, True); b.grave(arc(54, 29, 7.6, 130, 230, 16), wide=1.3); b.lathe(54, 39, 54, 45, [(0, 8), (2, 15), (4, 15), (6, 9)], GOLD, 1.2)
    b.plate(box(14, 68, 94, 107, 2), BRASS, ("line", 90), bevel=2.8); b.plate(box(10, 62, 98, 71, 2), GOLD, ("line", 90), bevel=2.2); b.rivets([(20, y) for y in (77, 88, 100)] + [(88, y) for y in (77, 88, 100)], 1.6); b.dark(box(24, 73, 84, 101, 3), .7); w = (66, 87, 14, 1.7, 4); b.wheel(w, GOLD, 0); q = next_to(w, 9, 262); b.wheel(q, STEEL, 0); b.ruby(66, 87, 3); b.screw(*q[:2], 2.6, 30)
    b.rod(94, 84, 102, 84, 4, STEEL); b.bar([(101, 84), (101, 70)], 4, STEEL); b.ball(101, 68, 4.4, RED, 1.4, 1, True)


@icon
def tasks(b):
    # three bell cranks: a lever that has gone over is done, the last one still waits
    b.plate(box(15, 2, 31, 106, 3), COPPER, ("line", 0), bevel=2.2)
    for i, y in enumerate((22, 56, 88)):
        done = i < 2; b.bar([(22, y + 6), (46, y)], 4, STEEL, 1.2) if done else None; b.lathe(38, y, 106, y, [(0, 2.4), (52, 2.4), (52, 4.6), (62, 4.6), (64, 3)], STEEL); b.ball(42, y + 1, 3.4, STEEL, 1); b.lathe(92, y, 106, y, [(0, 3), (2, 5.4), (11, 5.4), (13, 4)], GREEN if done else RED, enamel=True)
        if done: b.plate([(3, y - 5), (8, y - 9.5), (22, y + 2), (43, y - 21), (49, y - 16.5), (24, y + 13), (20, y + 13)], GOLD, ("line", 50), bevel=2.6, soft=.9, lift=2.4)
        else: b.plate([(18, y - 15), (28, y - 15), (28, y - 4), (42, y - 4), (42, y + 5), (18, y + 5)], GOLD, ("line", 50), bevel=2.6, soft=1.2, lift=2.4)
        b.screw(22, y + (6 if done else 0), 3.4, 30 + 50 * i)


@icon
def meetings(b):
    # a table bell: press the button, the hammer strikes from below
    b.lathe(54, 88, 54, 106, [(0, 34), (2, 44), (5, 50), (15, 50), (18, 47)], IRON); b.lathe(54, 80, 54, 92, [(0, 8), (12, 10)], STEEL); b.lathe(54, 10, 54, 32, [(0, 6), (2, 9.6), (6, 9.6), (8, 5), (22, 5)], STEEL)
    b.lathe(54, 26, 54, 84, [(0, 8), (3, 10), (3.1, 14)] + [(4 + 48 * t, 14 + 29 * math.sin(t * math.pi / 2) ** .9) for t in np.linspace(.02, 1, 24)] + [(53, 46), (57, 48), (58, 46)], GOLD, 2.4); b.screw(20, 98, 2.8, 20); b.screw(88, 98, 2.8, 70)


@lru_cache(4)
def bench(job): b = Bench(648); JOBS[job](b); return b
def draw(job, px, dark=False): return bench(job).picture(px)
STYLE = dict(name="Cogs and Springs", halo=.95, has=tuple(JOBS), draw=draw)
