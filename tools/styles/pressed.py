"""Pressed Flowers: things laid from dried plants, as on a page of an old collection. Every part is a whole part of a plant with its true outline: a leaf, a petal, a stem, a twig, a pod, a seed, a piece of bark. The parts are in plants.py."""
import functools
from plants import *

GREEN, DEEP, SAGE, GOLD, RUST, COPPER, OAK = ("#64843F", "#B3A04C"), ("#2F6146", "#5E7A45"), ("#8A9C62", "#C2AE68"), ("#CB9E30", "#DDBB58"), ("#A5472A", "#C27A3C"), ("#6A2F2C", "#8A4A38"), ("#8A5A2C", "#A8743A")
RED, CREAM = ("#BE3B2C", "#7E1F1E"), ("#EFE4C8", "#D8CB9C")
blunt = lambda t: np.clip(t * (1 - t) * 4, 0, 1) ** .30
round_ = lambda t: np.clip(t * (1 - t) * 4, 0, 1) ** .46
JOBS = {}


def icon(f): JOBS[f.__name__.rstrip("_")] = f; return f
def arc(cx, cy, r, a0, a1, n=30, ry=None): return [(cx + r * math.sin(math.radians(a)), cy - (ry or r) * math.cos(math.radians(a))) for a in np.linspace(a0, a1, n)]
def twig(p, x0, y0, x1, y1, w=5., color=TWIG, ends=True): return p.stem([(x0, y0), ((x0 + x1) / 2 + (y1 - y0) * .008, (y0 + y1) / 2 + (x1 - x0) * .008), (x1, y1)], w, color, .92, twig=True, ends=ends)


@icon
def phone(p):
    p.leaf_(p.bow(97, 11, 73, 271, 179, 18), 13.5, "laurel", *DEEP, prof=lambda t: .70 + .30 * np.abs(2 * np.clip(t, 0, 1) - 1) ** 1.5, veins=11)
    p.petal(6, 22, 84, 37, 20, "poppy", *RED); p.petal(86, 102, 6, 37, 20, "poppy", *RED); p.strip(45, 63, -45, 31, 4.6)


@icon
def messages(p):
    p.stem(curve((88, 60), (96, 68), (103, 80)), 2.2, "#A8842E"); p.leaf(89, 62, 42, 4, 29, "aspen", *GOLD, age=.45)
    p.stem(curve((20, 86), (12, 94), (5, 105)), 2.2, GRASS); p.leaf(18, 88, 82, 36, 33, "aspen", *GREEN, age=.12)
    for x, y in ((33, 63), (48, 62), (63, 61)): p.berry(x, y, 4.4, 4.8, 20, "#F0E4C0", .2)


@icon
def mail(p):
    p.leaf(3, 55, 60, 55, 37, "poplar", *SAGE, age=.55); p.leaf(105, 55, 48, 55, 37, "poplar", *SAGE, age=.55); p.leaf(54, 96, 54, 44, 50, "poplar", "#B79A4E", "#D2B872", age=.5); p.leaf(54, 13, 54, 67, 51, "poplar", *GREEN, age=.2); p.berry(54, 64, 8.2, 8.2, 0, "#B22A22", .8); p.berry(54, 64, 1.9, 1.9, 0, "#3A2016", 0, lift=.1)


@icon
def camera(p):
    p.leaf(37, 38, 71, 12, 12, "beech", *OAK, prof=round_); p.stem([(20, 36), (20, 22)], 2.6, GRASS); p.berry(20, 19, 6.4, 7, 0, "#B22A22")
    for y, w, c in ((44, 19, COPPER), (84, 19, COPPER), (64, 19, ("#7E4030", "#A06A46"))): p.leaf(3, y, 105, y + 1, w, "beech", *c, prof=lambda t: np.clip(t * (1 - t) * 4, 0, 1) ** .17, veins=12)
    p.flower(54, 63, 31, "round", 9, "#6C74B6", "#D9DCEC", w=11.4, eye="#4A4466", eye_r=.34)
    for i in range(26): p.berry(*at(54, 63, 13 + (i % 2) * 1.6, i * 13.85), 1.1, None, 0, "#2A2440", .3, lift=.2)


@icon
def photos(p):
    p.bark([(12, 16), (96, 16), (96, 92), (12, 92)], marks=.55); p.flower(73, 39, 14, "round", 5, "#E3B02E", "#B9791C", eye="#A86E18"); p.leaf(38, 94, 38, 34, 24, "birch", *DEEP); p.leaf(74, 95, 72, 56, 21, "birch", *GREEN)
    for a in ((3, 15, 105, 16), (3, 93, 105, 92), (13, 3, 14, 105), (95, 3, 94, 105)): twig(p, *a, 6.4)
    for x, y in ((13.5, 15.5), (94.5, 15.5), (13.5, 92.5), (94.5, 92.5)): p.stem([(x - 5, y - 5), (x + 5, y + 5)], 1.7, "#C9AE62", 1); p.stem([(x + 5, y - 5), (x - 5, y + 5)], 1.7, "#C9AE62", 1)


@icon
def maps(p):
    p.stem(curve((13, 88), (8, 95), (4, 104)), 2.4); p.leaf(11, 90, 101, 62, 34, "lime", *SAGE, age=.35, veins=6); q = curve((22, 77), (34, 87), (50, 94), (64, 88), (68, 73))
    for u, v in q[::9]: p.berry(u, v, 1.9, 2.4, 40, "#7A2A20", .2)
    p.petal(68, 72, 0, 70, 23, "drop", "#C4402E", "#8A2420", thin=.05); p.crown(68, 25, 9.5)


@icon
def calendar(p):
    p.bark([(10, 21), (98, 21), (97, 103), (11, 103)], marks=.35); twig(p, 2, 14, 106, 13, 6.4)
    for x in (29, 79): p.stem(arc(x, 17, 4.2, 0, 360, ry=11), 2.0, "#C2A65C", 1)
    for j in range(4):
        for i in range(5):
            if (i, j) not in ((0, 0), (1, 0), (3, 2), (4, 3)): p.berry(23 + 15.6 * i, 42 + 16.5 * j, 3.1, 4.3, 25 * i - 30 + 40 * j, SEED, .4)
    p.flower(69.8, 75, 10.5, "round", 5, "#5F7FC0", "#EFE9C8", turn=10)


@icon
def clock(p):
    p.dial(54, 54, 50, 50, *GREEN, n=12, turn=15)
    for i in range(12): b = i % 3 == 0; p.berry(*at(54, 54, 40, 30 * i), 2.7 if b else 1.8, 5.2 if b else 3.2, 30 * i, SEED, .4)
    p.leaf(56, 58, 33, 34, 6.4, "laurel", *RUST); p.leaf(51, 57, 80, 27, 5.0, "willow", *COPPER); p.berry(54, 55, 4.2, None, 0, "#C99A34")


@icon
def music(p):
    p.stem([(42, 86), (42, 26)], 5, "#6F7438", 1); p.stem([(93, 74), (93, 14)], 5, "#6F7438", 1); p.leaf(33, 32, 105, 10, 12, "beech", *DEEP, prof=round_); p.leaf(47, 80, 4, 98, 15.5, "aspen", *RUST); p.leaf(98, 67, 55, 86, 15.5, "aspen", *RUST)


@icon
def video(p):
    p.orange(31, 27, 24, 9); p.orange(76, 31, 19, 8, 12); p.bell(80, 77, 105, 76, 21, "#D9A83A", "#7A4A14", .42)
    for y, c in ((64, COPPER), (90, COPPER), (77, ("#7E4030", "#A06A46"))): p.leaf(3, y, 88, y, 15, "beech", *c, prof=lambda t: np.clip(t * (1 - t) * 4, 0, 1) ** .17, veins=11)


@icon
def browser(p):
    p.stem(curve((50, 50), (52, 80), (58, 106)), 3.2, "#8A8A4C"); p.puff(48, 50, 46)
    p.fluff(90, 26, 35, 13); p.fluff(94, 64, 60, 11)


@icon
def files(p):
    square = lambda t: np.clip(t * (1 - t) * 4, 0, 1) ** .20
    for x, a, top, c in ((71, 7, 8, GOLD), (37, -6, 4, RUST), (54, 0, 13, ("#D9C68E", "#C9A862"))): p.leaf(x, 92, x + a, top, 27, "beech", *c, prof=square, veins=9)
    p.leaf(1, 76, 107, 76, 27, "beech", *DEEP, prof=square, veins=11)
    for x in (51, 54.4): p.stem([(x, 48), (x + .4, 104)], 2.4, "#CDB46A", 1)
    p.stem([(54, 76), (54, 72)], 1, TWIG); twig(p, 44, 74, 62, 77, 5.6, "#C2A06A"); p.stem(arc(53, 75.5, 4, 0, 360, 20, 7), 1.8, "#D8C07A", 1)


@icon
def weather(p):
    p.flower(71, 37, 35, "daisy", 17, "#E2AE2C", "#C98A1C", w=6.4, eye="#A8681A", eye_r=.34)
    for x, y, r, c, t in ((88, 64, 17, "#8FA9D2", 20), (18, 68, 16, "#8FA9D2", 40), (33, 50, 19, "#A9BEDF", 10), (70, 55, 18, "#A9BEDF", 30), (52, 46, 18, "#C5D3E8", 0), (35, 71, 18, "#C5D3E8", 25), (70, 73, 17, "#B8C9E4", 5), (53, 66, 19, "#DCE4EE", 40)): p.flower(x, y, r, "round", 4, c, "#E9ECDC", w=r * .60, turn=t, eye_r=.12, brown=.4)
    for x in (30, 55, 80): p.petal(x + 4, 85, 195, 20, 6.2, "drop", "#5E82BE", "#3C5C98", brown=.4)


@icon
def settings(p):
    for i in range(8): a = 45 * i; p.ash(*at(54, 54, 20, a), a, 31, 11.4, ("#A9833F", "#B8924A")[i % 2])
    p.crown(54, 54, 31, n=14)


@icon
def store(p):
    for x in (14, 94): twig(p, x, 24, x, 106, 6)
    for x, y, r, c in ((26, 60, 7.5, "#B22A22"), (40, 59, 7.5, "#C8742A"), (33, 51, 7.5, "#B8362A"), (54, 60, 7, "#C9A02E"), (67, 60, 7, "#6E8A3C"), (81, 60, 7.2, "#55345E"), (74, 51, 7, "#6A3F70")): p.berry(x, y, r, r, 0, c, .7); p.stem([(x, y - r * .7), (x + 1.4, y - r - 2)], 1, TWIG)
    p.plait([(9, 67), (99, 67), (96, 99), (12, 99)], 9.4); twig(p, 5, 67, 103, 67, 5.4)
    for i in (0, 4, 1, 3, 2): p.petal(22 + 16 * i, 3, 180 - (i - 2) * 7, 47, 14.5, "poppy", *(RED if i % 2 == 0 else CREAM), thin=.05, brown=.7)


@icon
def notes(p):
    p.bark([(9, 7), (80, 5), (83, 101), (11, 104)], marks=.3)
    for i, x in enumerate((66, 66, 52, 44, 36)): y = 24 + 16 * i; p.stem(curve((21, y), ((21 + x) / 2, y - 1), (x, y + .4)), 2.4, "#5A5A2C", .8)
    p.stem([(62.5, 82), (55, 97)], 10, "#DDBF8A", .08); p.berry(56, 95, 1.7, 3.6, 27, "#1E1814", 0); twig(p, 100, 10, 62, 83, 10.5, TWIG); p.cut_end(100, 10, 27, 5)


@icon
def calculator(p):
    for j, (c, n) in enumerate((("#B22A22", 2), ("#C9A02E", 4), ("#5E7F3A", 1), ("#4E4A86", 3))):
        y = 26 + 19 * j; p.stem([(12, y), (96, y)], 2, "#B79C5A", 1)
        for i in range(5): p.berry(25 + 12.6 * i if i < n else 84 - 12.6 * (4 - i), y, 6.2, 8.2, 0, c, .6)
    for a in ((3, 9, 105, 10), (3, 99, 105, 98), (12, 3, 13, 106), (96, 3, 95, 106)): twig(p, *a, 7)


@icon
def games(p):
    for a in ((37, 3, 38, 105), (71, 4, 70, 105), (3, 38, 105, 37), (3, 70, 105, 71)): twig(p, *a, 5.6)
    for x, y in ((88, 20), (54, 54), (20, 88)): p.leaf(x - 13, y + 13, x + 13, y - 13, 4.6, "willow", *GREEN); p.leaf(x - 13, y - 13, x + 13, y + 13, 4.6, "willow", *GREEN)
    for x, y in ((20, 20), (88, 54), (54, 88)): p.chestnut(x, y, 12.5, 20 * x)


@icon
def health(p): p.petal(56, 104, -21, 104, 29, "drop", *RED, thin=.0); p.petal(52, 104, 21, 104, 29, "drop", *RED, thin=.18)


@icon
def contacts(p):
    p.stem(arc(54, 54, 43, 0, 360, 60), 3, TWIG, 1, twig=True)
    for i in range(22):
        a = 180 + (i // 2 + .4) * 16 * (1 if i % 2 else -1); m = 1 if i % 2 else -1
        for z in (-1, 1): x, y = at(54, 54, 43, a); p.leaf(x, y, *at(x, y, 15, a + m * 90 + z * 30), 3.8, "laurel", *(DEEP if z > 0 else GREEN), stalk=False)
    p.leaf(54, 90, 54, 43, 25, "poplar", *RUST, bend=0); p.capsule(54, 39, 12.5)


@icon
def wallet(p):
    for a, l in ((-52, 27), (52, 27), (-27, 31), (27, 31), (0, 32)): p.leaf(44, 40, *at(44, 40, l, a), 9, "beech", *OAK)
    p.leaf(44, 34, 44, 108, 41, "aspen", *OAK, age=.3, veins=7, prof=lambda t: np.interp(t, [0, .06, .2, .45, .7, .88, 1], [.25, .33, .66, .97, 1, .74, .0]).astype(F)); p.tie(44, 39, 25, "#D8C07A", 3, 13)
    p.honesty(88, 76, 15, 17, 12, 4); p.honesty(77, 91, 14.5, 16, -30, 4)


@icon
def bank(p):
    for x in (17, 42, 66, 91): p.cane(x, 90, x, 40, 11.5, joints=4)
    p.leaf(54, 48, 54, 2, 53, "poplar", *GOLD, veins=6); twig(p, 2, 45, 106, 45, 6); p.bark([(7, 88), (101, 88), (101, 96), (7, 96)], color="#B08050", marks=.6); p.bark([(2, 96), (106, 96), (106, 104), (2, 104)], color="#9A6C40", marks=.6)


@icon
def shopping(p):
    twig(p, 0, 0, 1, 1, .1, ends=False); p.stem(arc(54, 52, 42, -92, 92, 34, 47), 6, TWIG, 1, twig=True); p.leaf(24, 54, 12, 32, 7, "rose", *GREEN); p.leaf(86, 54, 98, 33, 7, "rose", *GREEN); p.flower(35, 40, 17, "cosmos", 8, "#B9587F", "#74264C"); p.flower(76, 42, 16, "round", 5, "#6E82C0", "#E9E4C0"); p.flower(56, 36, 17, "daisy", 15, "#F1EAD8", "#E4DDB0", eye_r=.30)
    p.plait([(9, 54), (99, 54), (89, 101), (85, 104), (23, 104), (19, 101)], 9.4, colors=("#C39A58", "#A17440")); p.stem([(6, 54), (54, 55), (102, 54)], 7, "#8E6236", 1, twig=True)


@icon
def food(p):
    twig(p, 30, 64, 30, 105, 7.5)
    for x in (-15, -5, 5, 15): p.leaf(30 + x * .55, 50, 30 + x, 3, 3.9, "willow", *GREEN)
    p.leaf(30, 72, 30, 30, 17.5, "aspen", *DEEP); twig(p, 79, 66, 79, 105, 7.5); p.leaf(79, 76, 78, 2, 15, "laurel", *SAGE); p.strip(30, 86, 0, 19, 5); p.strip(79, 86, 0, 19, 5)


@icon
def flights(p):
    p.turned(45, 52, 56)
    for m in (-1, 1): p.leaf(54 + m * 2, 46, 54 + m * 53, 68, 12.5, "birch", *GREEN, bend=-m * .05); p.leaf(54, 88, 54 + m * 22, 101, 6.5, "birch", *GREEN)
    p.leaf(54, 108, 54, -2, 9.5, "laurel", *DEEP, prof=lambda t: np.interp(t, [0, .15, .5, .85, 1], [.25, .55, .95, .85, 0]).astype(F)); p.turned(0)


@icon
def travel(p):
    for a, l, c in ((-33, 66, RED), (33, 66, RED), (-17, 75, ("#E3B02E", "#B9791C")), (17, 75, ("#E3B02E", "#B9791C")), (0, 79, RED)): p.petal(54, 82, a, l, 18, "drop", *c, thin=.12, brown=.6)
    p.hairs([[(46, 74), (46, 93)], [(62, 74), (62, 93)], [(51, 80), (50, 93)], [(57, 80), (58, 93)]], .9, "#C2A65C"); p.cup(54, 91, 23)


@icon
def car(p):
    p.leaf(56, 88, 56, 14, 33, "aspen", *RUST, veins=6); p.honesty(43, 48, 9.5, 12, 14, 0); p.honesty(68, 48, 9.5, 12, -14, 0); p.pod(6, 71, 103, 71, 17, "#A5472A", "#8A3A24", 6); p.berry(101, 66, 3.6, 4.6, 0, "#E3B83C")
    for x in (28, 81): p.slice(x, 87, 16.5)


@icon
def train(p):
    for x, y, r in ((24, 18, 9), (38, 11, 9), (54, 8, 7)): p.flower(x, y, r, "round", 5, "#BCCEDF", "#E4E6D4", brown=.4, eye="#B9B060", eye_r=.14)
    p.bell(22, 48, 22, 26, 9.5, "#8A5A2C", "#3A2414", .5); p.leaf(85, 90, 85, 14, 18.5, "beech", *RUST, prof=blunt); p.honesty(85, 40, 9.5, 10.5, 0, 0); p.leaf(62, 18, 108, 17, 5.8, "laurel", *DEEP); p.reed([(17, 60), (62, 60)], 27); p.berry(48, 44, 5, 5, 0, "#C99A34"); twig(p, 3, 79, 105, 79, 6)
    for x in (20, 51, 84): p.slice(x, 91, 13.4, rings=5)


@icon
def fitness(p):
    p.turned(-35, 54, 54, .96)
    twig(p, -2, 54, 110, 54, 8)
    for m in (-1, 1): p.chestnut(54 + m * 45, 54, 11.5, m * 90); p.chestnut(54 + m * 29, 54, 18, m * 90)
    p.turned(0)


@icon
def news(p):
    p.turned(-32, 53, 56, .90); p.bark([(14, 57), (92, 57), (90, 91), (17, 92)], color="#DDBB88", marks=1.2, amp=.8); p.roll(6, 44, 98, 44, 19); p.stem(curve((50, 24.5), (53, 44), (50, 63)), 2.6, "#7C7A3C", 1); p.stem(curve((54, 24.5), (57, 44), (54, 63)), 2.6, "#8A8640", 1); p.turned(0)


@icon
def books(p):
    square = lambda t: np.clip(t * (1 - t) * 4, 0, 1) ** .16
    for m in (-1, 1): p.leaf(54, 70, 54 + m * 52, 62, 37, "beech", *RUST, prof=square, veins=9)
    for d in (6, 3, 0):
        for m in (-1, 1): p.leaf(54, 60 + d, 54 + m * 48, 51 + d, 33, "beech", "#D9C68E", "#C9A862", prof=square, veins=9, light=False, age=.3)
    p.petal(76, 18, 180, 40, 6, "tulip", *RED, thin=0); p.stem(curve((54, 24), (55, 62), (54, 106)), 4, TWIG, .9, twig=True)


@icon
def recorder(p):
    p.turned(28, 52, 56, .95)
    p.stem([(54, 54), (54, 107)], 12, "#6F7A42", .55)
    for a in (150, 210, 180, 125, 235): p.leaf(*at(54, 40, 18, a), *at(54, 40, 36, 180 + (a - 180) * .62), 4.6, "willow", *DEEP)
    p.globe(54, 32, 32); p.turned(0)


@icon
def podcasts(p):
    p.stem(arc(54, 52, 40, -96, 96, 40), 7.5, TWIG, 1, twig=True)
    for m in (-1, 1): p.petal(54 + m * 38, 42, 180 - m * 3, 56, 16.5, "drop", *RED, thin=0); p.petal(54 + m * 33, 44, 180 + m * 3, 48, 9.5, "drop", *RED, thin=.1)
    p.stem([(54, 74), (54, 104)], 2.6, "#8A7A3C", 1); p.reed([(54, 56), (54, 74)], 14)


@icon
def radio(p):
    p.turned(0, 54, 56, .94)
    for r, w in ((18, 3.6), (32, 4.6), (46, 5.4)):
        for a0, a1 in ((58, 132), (-58, -132)): p.leaf_(p.bow(54, 24, r, a0, a1, w), w, "grass", "#8E9E4C", "#CDB46A", prof=round_)
    twig(p, 54, 22, 27, 106, 6); twig(p, 54, 22, 81, 106, 6)
    for a in ((45, 50, 63, 50), (41, 64, 72, 88), (67, 64, 35, 88), (32, 90, 76, 90)): twig(p, *a, 3.4, ends=False)
    p.tie(54, 30, 9, "#C9AE62", 3); p.berry(54, 16, 7.4, 8.2, 0, "#B8281E", .9); p.berry(54, 8, 1.8, 1.5, 0, "#3A2016", 0); p.turned(0)


@icon
def tv(p):
    p.ear([(54, 32), (42, 16), (30, 3)], 6, 2.6); p.ear([(54, 32), (67, 17), (80, 4)], 6, 2.6); twig(p, 34, 88, 25, 106, 5); twig(p, 74, 88, 83, 106, 5); p.leaf(1, 61, 107, 61, 35.5, "beech", *RUST, prof=blunt, veins=9); p.honesty(44, 61, 25.5, 32, 90, 0); p.berry(91, 53, 5, None, 0, "#D9A83A"); p.berry(91, 69, 5, None, 0, "#D9A83A")


@icon
def translate(p):
    twig(p, 5, 78, 28, 6, 8, "#8A3A24"); twig(p, 51, 78, 28, 6, 8, "#8A3A24"); twig(p, 13, 54, 43, 54, 6.4, "#8A3A24"); g = "#4F6E38"
    p.stem(curve((79, 36), (81, 41), (83, 47)), 6, g, .8); p.stem(curve((53, 55), (79, 53), (106, 54)), 6, g, 1); p.stem(curve((94, 57), (84, 82), (55, 104)), 6, g, .7); p.stem(curve((66, 57), (78, 82), (105, 104)), 6, g, .8)


@icon
def school(p):
    p.leaf(20, 66, 88, 66, 24, "beech", *COPPER, prof=blunt); p.leaf(1, 40, 107, 40, 29, "birch", *DEEP, prof=lambda t: np.clip(1 - np.abs(2 * t - 1), 0, 1) ** .86); p.stem(curve((54, 40), (78, 42), (93, 48), (94, 62)), 2.4, "#C2A24C", 1); p.berry(54, 40, 3.6, 3, 0, "#C2A24C", .3); p.catkin(94, 62, 40, 11, 180, "#D2B04C")


@icon
def drawing(p):
    p.dial(50, 50, 47, 45, *SAGE, n=11, turn=-38, notch=.52, at_=(16, 20))
    for x, y, r, k, c, b in ((26, 40, 12, "round", "#B9382C", "#E9D8A0"), (47, 22, 12, "round", "#E3B02E", "#B9791C"), (72, 24, 12, "round", "#5F7FC0", "#EFE9C8"), (22, 65, 12, "round", "#8A5E9C", "#E9DFC4"), (42, 80, 12, "round", "#EFE9DC", "#D8D29C")): p.flower(x, y, r, k, 5, c, b, turn=x)
    p.turned(-38, 86, 66, .92); twig(p, 54, 48, 54, 100, 5); p.tie(54, 49, 7, n=4); p.leaf(54, 47, 54, 14, 6.4, "laurel", *RUST); p.turned(0)


@icon
def recipes(p):
    for a, l, w in ((-60, 50, 25), (60, 50, 25), (-31, 65, 25), (31, 65, 25), (0, 71, 25)): p.petal(54, 78, a, l, w, "poppy", "#F0E8D6", "#CFC290", thin=.03, brown=.5)
    p.bark([(25, 71), (83, 71), (81, 103), (27, 103)], marks=.7); p.stem(curve((24, 95), (54, 97), (84, 95)), 3.4, "#A83424", 1)


@icon
def coffee(p):
    for x, d in ((42, 0), (60, 3)): p.stem([(x + 3.4 * math.sin(i / 30 * 7.2), 35 + d - 31 * i / 30) for i in range(31)], 2.2, "#B9B48C", .5)
    p.stem(curve((72, 54), (92, 46), (103, 58), (95, 74), (76, 80)), 5, "#7E8A3E", .8); p.leaf(2, 97, 106, 96, 9, "laurel", *DEEP)
    for a, l, w in ((-27, 61, 22), (27, 61, 22), (0, 60, 27)): p.petal(50, 97, a, l, w, "tulip", "#8E2F3E", "#D2A25A", thin=.05)
    for x, y, a in ((83, 94, 70), (97, 90, 110)): p.berry(x, y, 5.4, 7.6, a, "#5A3420", .5); p.stem(curve(at(x, y, 6, a), at(x, y, 1.2, a + 90), at(x, y, 6, a + 180)), 1.2, "#26140C", 1, lift=.1)


@icon
def tickets(p):
    for a, x, y, c in ((16, 56, 40, "#D9B47C"), (-11, 52, 66, "#E9DFC8")):
        p.turned(a, x, y); q = [(6, 32), (100, 32), (100, 46), *arc(100, 54, 8, 0, -180, 9), (100, 76), (6, 76), (6, 62), *arc(6, 54, 8, 180, 0, 9), (6, 46)]; p.bark(q, a, c, .35, .5)
        for i in range(8): p.berry(76, 35.5 + 5.3 * i, 1.25, None, 0, "#5A4632", 0, lift=.02)
        p.stem([(20, 44), (38, 44), (28, 66)], 4.4, "#8A2E24", .9); p.stem([(46, 46), (68, 46)], 2, "#5A5A2C", 1); p.stem([(46, 55), (64, 55)], 2, "#5A5A2C", 1); p.stem([(46, 64), (68, 64)], 2, "#5A5A2C", 1)
    p.turned(0)


@icon
def flashlight(p):
    p.turned(38, 48, 60, .92)
    for a, l in ((-33, 50), (33, 50), (0, 55)): p.petal(*at(54, 50, 9, a), a, l, 12.5, "tulip", "#EBC04A", "#F6EBBC", thin=0, brown=.4)
    p.bell(54, 72, 54, 36, 25, "#8A5A2C", "#F6E08A", .40); p.cane(54, 112, 54, 63, 19, "#5E7F46", 3); p.berry(54, 82, 4.4, 5.4, 0, "#B22A22"); p.turned(0)


@icon
def compass(p):
    for a in (45, 135, 225, 315): p.leaf(*at(54, 54, 3, a), *at(54, 54, 40, a), 8.6, "laurel", *SAGE)
    for a in (90, 270, 180, 0): p.leaf(*at(54, 54, 2, a), *at(54, 54, 53, a), 11, "laurel", *(RUST if a == 0 else DEEP), prof=lambda t: np.interp(t, [0, .10, .26, .6, 1], [.4, .85, 1, .52, 0]).astype(F))
    p.crown(54, 54, 9.5, n=8)


@icon
def scanner(p):
    g = np.random.RandomState(4)
    for x, w, c in ((10, 8, 0), (21, 4, 1), (29, 4, 0), (39, 9, 1), (51, 4, 0), (59, 4, 1), (69, 9, 0), (80, 4, 1), (88, 4, 0), (98, 8, 1)): p.stem([(x, 9 + g.uniform(-4, 4)), (x + .5, 54), (x, 99 + g.uniform(-4, 4))], w, ("#4E4022", "#5E6A34")[c], 1)
    p.stem(curve((1, 55), (54, 53), (107, 54)), 4.6, "#BE3B2C", .9)


@icon
def passwords(p):
    p.turned(40, 51, 53, .92)
    twig(p, 54, 40, 54, 110, 8.5); twig(p, 55, 88, 73, 88, 7); twig(p, 55, 102, 78, 102, 7); p.flower(54, 24, 29, "poppy", 5, "#D9A02C", "#A8641C", w=17, eye="#8A5A1C", eye_r=.24); p.turned(0)


@icon
def security(p):
    q = [(54, 4), (76, 10), (99, 13), (98, 50), (86, 78), (54, 105), (22, 78), (10, 50), (9, 13), (32, 10), (54, 4)]
    hw = lambda y: np.interp(y, [0, 45, 70, 90, 104], [41, 41, 32, 17, 2])
    for j in range(6, -1, -1):
        y = 8 + 12.5 * j; n = 5 if j % 2 == 0 else 4
        for i in range(n):
            z = (i - (n - 1) / 2) / 2; x = 54 + z * hw(y + 8) * .84; tip = min(y + 27, 103); p.leaf(x, y - 3, 54 + z * hw(tip) * .86, tip, 10.5 if j < 5 else 7.5, "laurel", *((DEEP, GREEN)[(i + j) % 2]))
    p.stem(q, 5.4, TWIG, 1, twig=True); p.chestnut(54, 48, 14, 10)


@icon
def assistant(p):
    twig(p, 40, 62, 12, 38, 4.4); twig(p, 20, 45, 21, 30, 3, ends=False); twig(p, 68, 64, 96, 74, 4.4); twig(p, 47, 82, 38, 106, 4.6); twig(p, 61, 82, 70, 106, 4.6); p.chestnut(54, 70, 22, 0); p.berry(54, 36, 16, 15.5, 0, "#C08A4C", .5); p.stem([(54, 9), (56, 2)], 2.4, TWIG)
    p.turned(180, 54, 23); p.cup(54, 46, 34); p.turned(0)
    for x in (48, 60): p.berry(x, 37, 2.7, 3.3, 0, "#1E140E", .9)
    p.stem(curve((48, 44), (54, 47), (60, 44)), 1.5, "#4A2414", 1, lift=.1)


@icon
def search(p):
    twig(p, 69, 69, 103, 103, 11); p.honesty(42, 42, 34, 34, 0, 0); p.leaf(38, 64, 46, 20, 13, "birch", *GREEN); p.stem(arc(42, 42, 35.5, 0, 360, 60), 7, TWIG, 1, twig=True); p.tie(70, 70, 1, n=0)


@icon
def downloads(p):
    p.leaf(4, 79, 104, 79, 14, "lime", *DEEP, bend=-.17, veins=9); p.key(52, 62, -40, 76); p.key(56, 62, 40, 76, flip=-1)


@icon
def cloud(p):
    top = (54, 98); d = [(44, 36, 26), (18, 54, 19), (92, 53, 20), (74, 42, 20), (54, 60, 32)]; g = np.random.RandomState(2)
    for x in (6, 22, 38, 54, 70, 86, 102): p.stem(curve(top, (54 + (x - 54) * .42, 82), (x, 64)), 1.9, "#7E8A44", .8)
    pts = [(x + r * math.sqrt((i + .5) / 70) * math.sin(i * 2.4), y - r * math.sqrt((i + .5) / 70) * math.cos(i * 2.4)) for x, y, r in d for i in range(70)]; keep_ = []
    for q in sorted(pts, key=lambda q: g.uniform()):
        if q[1] < 69 and all(math.dist(q, o) > 6.7 for o in keep_): keep_.append(q)
    for i, (x, y) in enumerate(sorted(keep_, key=lambda q: -q[1])): p.flower(x, y, 6.9, "round", 5, ("#EDEFEA", "#DDE4E8", "#F3F1E2")[i % 3], "#C9CFA8", turn=i * 31, brown=.3, eye="#A9B060", eye_r=.17)


@icon
def home(p):
    twig(p, 82, 12, 82, 40, 12); p.bark([(54, 14), (90, 46), (90, 102), (18, 102), (18, 46)], color="#A8784A", rough=False, marks=0)
    for j in range(7): twig(p, 15, 49 + 8.7 * j, 93, 49 + 8.7 * j, 8.8, ("#8E6840", "#7E5A36")[j % 2])
    p.leaf(68, 107, 68, 56, 12, "beech", *DEEP, prof=blunt); p.honesty(39, 74, 10, 11, 0, 0); p.leaf(56, 8, 1, 60, 15, "beech", *RUST, prof=round_); p.leaf(52, 8, 107, 60, 15, "beech", *RUST, prof=round_); p.berry(54, 10, 4.6, 5, 0, SEED)


@icon
def people(p):
    p.leaf(77, 104, 77, 38, 29, "poplar", *DEEP); p.capsule(77, 33, 13.5, color="#C0A468"); p.leaf(37, 107, 37, 44, 35, "poplar", *RUST); p.capsule(37, 37, 17.5, color="#CDB47C")


@icon
def pets(p):
    p.leaf(32, 52, 12, 2, 17, "birch", *RUST); p.leaf(76, 52, 96, 2, 17, "birch", *RUST); p.leaf(54, 18, 54, 107, 48, "lime", "#C99A4C", "#D9B878", prof=round_, veins=7)
    for x, a in ((54, 0), (42, -8), (66, 8)): p.leaf(x, 48 if x == 54 else 44, x + a * .8, 22 if x == 54 else 27, 3.8, "laurel", *OAK)
    p.petal(54, 72, -118, 24, 13, "round", *CREAM); p.petal(54, 72, 118, 24, 13, "round", *CREAM); p.petal(54, 81, 0, 13, 7, "drop", *RED)
    for m in (-1, 1): p.berry(54 + m * 19, 58, 6.4, 8, 0, "#241812", 1.0); p.hairs([[(54 + m * 26, 76), (54 + m * 51, 70)], [(54 + m * 26, 80), (54 + m * 52, 80)], [(54 + m * 26, 84), (54 + m * 49, 91)]], 1.3, "#5A4A2A")


@icon
def plants(p):
    p.stem(curve((54, 74), (53, 40), (55, 10)), 3, GRASS, .5)
    for i, (y, l, w) in enumerate(((66, 44, 9.5), (52, 40, 9), (38, 32, 7.6), (25, 23, 5.8))):
        for m in (-1, 1): p.leaf(54, y, 54 + m * l, y - 15 + i * -1.5, w, "rose", *((GREEN, DEEP)[i % 2]), bend=m * -.10)
    p.leaf(55, 22, 55, 1, 5.4, "rose", *GREEN); p.bark([(24, 72), (84, 72), (76, 104), (32, 104)], color="#A56A42", marks=.8); p.stem([(20, 71), (54, 72), (88, 71)], 8.5, "#7A4E30", 1, twig=True)


@icon
def sleep(p):
    p.leaf_(p.bow(62, 54, 38, 24, -204, 20), 18, "laurel", *GOLD, veins=12, prof=lambda t: np.clip(np.sin(math.pi * np.clip(t, 0, 1)), 0, 1) ** .85)
    for x, y, r, t in ((78, 38, 18, 0), (92, 70, 12, 20)): p.flower(x, y, r, "tulip", 5, "#D8DFEE", "#A9B6D6", w=r * .42, turn=t, brown=.4)


@icon
def calm(p):
    for m in (-1, 1): p.leaf(54, 98, 54 + m * 50, 84, 8.5, "laurel", *DEEP, bend=-m * .10); p.leaf(54, 100, 54 + m * 42, 101, 7.5, "laurel", *GREEN, bend=m * .04)
    p.roll(54, 100, 54, 48, 17); p.petal(54, 47, 0, 45, 13, "drop", "#C4502A", "#E3A83A", thin=0); p.petal(54, 46, 0, 27, 7, "drop", "#F0C850", "#F6E6A8", thin=0); p.stem([(54, 50), (54, 40)], 2, "#241812", .7)
    for x, y in ((46, 97), (62, 97), (54, 101)): p.berry(x, y, 5.2, None, 0, "#B22A22")


@icon
def sports(p):
    p.turned(35, 50, 52)
    q = arc(54, 34, 27, 0, 360, 60, 33); p.hairs([[(x, 34 - 32 * math.sqrt(max(0, 1 - ((x - 54) / 27) ** 2))), (x, 34 + 32 * math.sqrt(max(0, 1 - ((x - 54) / 27) ** 2)))] for x in (33, 40, 47, 54, 61, 68, 75)], 1.1, "#DDCB98"); p.hairs([[(54 - 26.5 * math.sqrt(max(0, 1 - ((y - 34) / 33) ** 2)), y), (54 + 26.5 * math.sqrt(max(0, 1 - ((y - 34) / 33) ** 2)), y)] for y in (9, 17, 25, 33, 41, 49, 58)], 1.1, "#DDCB98"); twig(p, 40, 62, 53, 84, 5, ends=False); twig(p, 68, 62, 55, 84, 5, ends=False); p.stem(q, 6.4, TWIG, 1, twig=True); twig(p, 54, 78, 54, 112, 8.5); p.tie(54, 96, 10, "#C9AE62", 9); p.turned(0); p.head(88, 84, 16, "#E8BE3C", "#A8741C")


@icon
def work(p):
    p.stem(curve((36, 34), (36, 14), (54, 8), (72, 14), (72, 34)), 6.4, TWIG, 1, twig=True); p.plait([(5, 32), (103, 32), (103, 101), (5, 101)], 11.4, soft=2.2); p.leaf(54, 27, 54, 73, 51, "poplar", *COPPER, veins=7); twig(p, 44, 67, 64, 67, 5.4, "#C2A06A"); p.stem(arc(54, 67, 3.4, 0, 360, 20, 7), 1.7, "#D8C07A", 1)


@icon
def gifts(p):
    for a in (-8, 0, 8): p.stem([(54, 74), at(54, 74, 33, 180 + a)], 3, GRASS, .9)
    p.leaf(54, 78, 14, 8, 9, "fern", *GREEN); p.leaf(54, 78, 96, 10, 9, "fern", *GREEN); p.flower(32, 32, 19, "cosmos", 8, "#B9587F", "#74264C"); p.flower(77, 33, 19, "daisy", 16, "#F1EAD8", "#E4DDB0", eye_r=.30); p.flower(54, 20, 18, "round", 5, "#E3B02E", "#B9791C"); p.flower(55, 46, 17, "round", 5, "#6E82C0", "#E9E4C0")
    p.leaf(54, 90, 18, 40, 15, "lime", *DEEP, bend=.06); p.leaf(54, 90, 90, 40, 15, "lime", *DEEP, bend=-.06); p.leaf(54, 94, 54, 48, 15, "lime", *GREEN); p.tie(54, 82, 17, "#D8C07A", 4, 17)


@icon
def tasks(p):
    for y in (22, 54, 86): p.stem(curve((46, y), (76, y - 1.5), (105, y)), 5, "#6F7438", .75)
    for y in (22, 54): p.leaf(19, y + 13, 3, y - 5, 6, "laurel", *GREEN); p.leaf(18, y + 14, 41, y - 19, 8, "laurel", *DEEP)
    p.stem(curve((20, 103), (21, 96), (20, 92)), 2.4); p.leaf(20, 97, 20, 72, 7.5, "laurel", *SAGE)


@icon
def meetings(p):
    twig(p, 54, 60, 54, 100, 5); twig(p, 54, 6, 22, 107, 5.6); twig(p, 54, 6, 86, 107, 5.6); p.bark([(8, 15), (100, 15), (99, 79), (9, 79)], marks=.35); twig(p, 3, 14, 105, 14, 6)
    for x, h in ((29, 20), (54, 33), (79, 46)): p.reed([(x, 67), (x, 72 - h)], 11, "#7E4A26")
    p.stem([(15, 73), (54, 72.4), (93, 73)], 2.6, "#5A4A2A", 1)


@functools.lru_cache(4)
def page(job): p = Page(648, job, 9); JOBS[job](p); return p


draw = lambda job, px, dark: page(job).picture(px)
STYLE = dict(name="Pressed Flowers", halo=.95, has=tuple(JOBS), draw=draw)
