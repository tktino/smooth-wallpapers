"""Terrazzo: things cast from tinted cement with chips of marble, glass and brick, thin brass strips between the colors. Drawn with cement.py. Needs numpy and Pillow."""
from cement import *
from scratched import ORDER


def phone(s):
    q = lambda p: turned(p, -135, (59, 55)); s.cast(q("M4 78C2 40 28 26 59 26C90 26 116 40 114 78C114 82 112 84 108 84L84 84C80 84 78 82 77.5 78C76 62 70 57 59 57C48 57 42 62 40.5 78C40 82 38 84 34 84L10 84C6 84 4 82 4 78Z"), PINE)
    for x in (22, 96): s.field(q(box(x - 26, 58, x + 26, 100)), CREAM); s.field(q(box(x - 26, 70, x + 26, 100)), OCHRE)


def messages(s):
    s.cast(joined(rr(38, 6, 114, 66, 15)[:57], [(106, 82), (84, 66)], rr(38, 6, 114, 66, 15)[57:]), OCHRE); s.cast(joined(rr(4, 34, 90, 96, 16)[:57], [(48, 96), (18, 113), (25, 96)], rr(4, 34, 90, 96, 16)[57:]), BLUE)
    for x in (24, 47, 70): s.field(disc(x, 65, 8), CREAM)


def mail(s):
    s.cast(rr(3, 20, 115, 98, 7), CREAM); s.field([(-9, 12), (59, 66), (-9, 112)], SKY); s.field([(127, 12), (59, 66), (127, 112)], SKY); s.field([(-6, 14), (124, 14), (59, 72)], BLUE); s.cast(disc(59, 66, 14), CORAL); s.strip(disc(59, 66, 8), 2., True)


def camera(s):
    s.cast(rr(20, 22, 40, 40, 4), BRASS); s.cast(joined(arc(12, 40, 9, 180, 270), [(40, 31), (46, 17), (78, 17), (84, 31)], arc(106, 40, 9, 270, 360), arc(106, 95, 9, 0, 90), arc(12, 95, 9, 90, 180)), BLUSH); s.field(box(-9, 48, 127, 88), PINE); s.stud(100, 39.5, 4)
    c = (62, 67); s.cast(disc(*c, 31), NIGHT); s.field(disc(*c, 22), BLUE); s.field(disc(*c, 11), SKY)


def photos(s):
    s.cast(rr(5, 5, 113, 113, 15), BLUSH); w = rr(17, 17, 101, 101, 7); s.field(w, SKY); s.field(disc(76, 42, 13), OCHRE, clip=w); s.field("M10 74L42 42L78 82L78 110L10 110Z", PINE, clip=w); s.field("M10 92C36 70 70 72 108 88L108 110L10 110Z", SAGE, clip=w); s.strip(w, 2.2, True)


def calendar(s):
    s.cast(rr(7, 13, 111, 113, 10), CREAM); s.field(box(-9, 0, 127, 43), CORAL); s.field([(35, 54), (84, 54), (84, 66), (65, 105), (49, 105), (66, 68), (35, 68)], BLUE); [s.cast(rr(x - 4.5, 4, x + 4.5, 29, 4.5), BRASS) for x in (34, 84)]


def music(s):
    c = (71, 59); s.cast(disc(*c, 45), NIGHT); [s.strip(disc(*c, r), .9, True) for r in (39.5, 34, 28.5)]; s.field(disc(*c, 17), OCHRE)
    s.cast(rr(3, 13, 77, 105, 4), PLUM); s.field(disc(77, 105, 66), BLUSH); s.field(disc(77, 105, 44), CREAM); s.field(disc(77, 105, 22), CORAL)


def weather(s):
    c = (48, 48); s.cast(star(*c, 47, 31, 12), OCHRE)
    s.field(disc(*c, 25), CORAL); s.cast("M38 109C24 109 17 100 17 91C17 80 26 73 36 74C39 60 51 53 63 55C73 56 80 62 83 70C98 66 114 75 114 90C114 101 105 109 94 109Z", CREAM); s.field("M0 94C30 86 80 104 125 88L125 125L0 125Z", SKY)


def settings(s):
    c = (59, 59); s.cast(gear(*c, 55, 8, 13, 22.5, .5), PINE, [disc(*c, 13)])
    for a in range(0, 360, 90): s.field([c, *arc(*c, 75, a, a + 45)], SAGE)
    s.field(disc(*c, 27), CREAM)


def coffee(s):
    [s.cast(bar(f"M{x} 36C{x - 9} 27 {x + 9} 18 {x} 8", 3.6), BRASS) for x in (37, 61)]
    s.cast(disc(90, 64, 20), SAGE, [disc(90, 64, 10.5)]); s.cast("M8 44L90 44C90 78 76 99 49 99C22 99 8 78 8 44Z", SAGE)
    for x in range(-2, 110, 20): s.field(disc(x, 54, 12.5), CREAM if x % 40 == 18 else CORAL)
    s.field(box(-9, 30, 127, 54), PINE); s.cast(rr(0, 98, 98, 109, 5.5), PINE)


def browser(s):
    c = (59, 50); s.cast(rr(54, 90, 64, 108, 2), BRASS); s.cast(rr(30, 103, 88, 114, 5.5), PLUM); s.cast(ribbon(arc(*c, 49, -62, 118), 5.), BRASS); s.cast(disc(*c, 42), BLUE)
    s.field("M18 40C22 22 36 10 52 8C60 14 54 22 48 24C50 32 40 34 38 42C32 46 26 44 18 40Z", SAGE); s.field("M34 58C44 52 56 58 58 66C54 76 50 88 44 92C36 84 36 70 34 58Z", SAGE); s.field("M68 26C78 18 90 22 104 34L106 58C96 62 92 54 84 52C74 52 66 40 68 26Z", SAGE); s.field("M76 66C84 62 92 66 92 72C88 80 80 82 76 78Z", SAGE)


def pets(s):
    s.cast(bar("M80 105C108 108 116 90 105 73", 12), OCHRE); s.cast("M24 113C18 82 34 56 57 56C80 56 96 82 90 113Z", OCHRE); s.field("M57 60C70 62 74 90 68 120L46 120C40 90 44 62 57 60Z", CREAM)
    s.cast("M22 6C30 8 38 14 43 19C52 16 62 16 71 19C76 14 84 8 92 6C95 18 95 28 92 38C92 56 76 66 57 66C38 66 22 56 22 38C19 28 19 18 22 6Z", OCHRE); s.field(disc(57, 56, 17, 12.5), CREAM); s.field("M57 0C64 10 62 20 57 30C52 20 50 10 57 0Z", CORAL)
    [s.field(disc(x, 35, 4.4), NIGHT, w=1.7, share=0) for x in (38, 76)]; s.field([(51, 47), (63, 47), (57, 54)], CORAL, w=1.6); s.strip("M57 54L57 59C55 63 50 63 48 60", 1.3); s.strip("M57 59C59 63 64 63 66 60", 1.3)


def maps(s):
    s.cast([(4, 22), (41, 9), (78, 22), (114, 9), (114, 97), (78, 110), (41, 97), (4, 110)], SAGE); s.field(box(41, -5, 78, 125), CREAM); s.field(box(78, -5, 130, 125), SKY); s.strip("M14 90C30 58 48 96 62 70C70 54 84 66 95 48", 3.6); s.field(disc(95, 41, 10), CORAL)


def clock(s):
    c = (59, 53); s.cast("M15 102L15 54C15 27 34 6 59 6C84 6 103 27 103 54L103 102Z", PLUM); s.cast(rr(4, 98, 114, 112, 5), BRICK); s.cast(disc(*c, 34), CREAM, high=2.4); s.strip(disc(*c, 29.5), 1.6, True); s.strip([c, (59, 32)], 4.6); s.strip([c, (75, 62)], 4.6); s.stud(*c, 4.4)


def video(s):
    s.cast(rr(6, 44, 112, 110, 7), NIGHT); s.field([(46, 58), (46, 98), (80, 78)], CORAL); q = lambda p: turned(p, -13, (10, 40)); s.cast(q(rr(6, 21, 113, 42, 4)), CREAM); [s.field(q([(x, 10), (x + 15, 10), (x + 1, 50), (x - 14, 50)]), CORAL) for x in (28, 59, 90)]; s.cast(disc(14, 40, 5.5), BRASS)


def files(s):
    s.cast("M6 100L6 28C6 23 9 20 14 20L42 20C46 20 48 22 50 25L54 31L104 31C109 31 112 34 112 39L112 100Z", BRICK); s.cast(rr(20, 11, 84, 74, 3), CREAM); s.strip([(29, 22), (74, 22)], 2.6); s.strip([(29, 31), (62, 31)], 2.6); s.cast(rr(34, 36, 100, 84, 3), SKY); s.cast(rr(4, 48, 114, 108, 8), OCHRE); s.field(rr(38, 68, 80, 88, 4), CREAM)


def store(s):
    s.cast(rr(14, 44, 104, 110, 4), CREAM); s.field(rr(24, 64, 50, 126, 3), PLUM); s.field(rr(60, 64, 94, 92, 3), SKY); s.cast(joined([(14, 10), (104, 10), (115.4, 46)], *[arc(104.2 - 22.4 * i, 46, 11.2, 0, 180) for i in range(5)]), CREAM)
    f = lambda i: (((14 + 18 * i) * 1.25 - (3 + 22.4 * i) * .25, 1), ((3 + 22.4 * i) * 1.6 - (14 + 18 * i) * .6, 67.6))
    for i in (0, 2, 4): (a, b), (c, d) = f(i), f(i + 1); s.field([(-30, 1) if i == 0 else a, (150, 1) if i == 4 else c, (150, 68) if i == 4 else d, (-30, 68) if i == 0 else b], PINE)


def notes(s):
    s.cast(rr(12, 8, 92, 112, 7), OCHRE); s.field(box(-9, 0, 127, 30), BRICK); [s.strip([(24, y), (78, y)], 2.6) for y in (46, 61, 76, 91)]; q = lambda p: turned(p, 38, (76, 70)); s.cast(q([(67, 18), (85, 18), (85, 88), (76, 108), (67, 88)]), BLUE); s.field(q(box(60, 88, 92, 112)), CREAM); s.field(q(box(60, 100, 92, 112)), NIGHT, w=.1); s.field(q(box(60, 10, 92, 30)), CORAL)


def calculator(s):
    s.cast(rr(15, 4, 103, 114, 11), PLUM); s.field(rr(27, 15, 91, 39, 5), SKY); [s.field(disc(x, y, 8), OCHRE if x > 80 else CREAM) for x in (35, 59, 83) for y in (54, 75, 96)]


def games(s):
    s.cast("M32 28L86 28C108 28 116 54 116 78C116 98 98 104 88 90L80 79L38 79L30 90C20 104 2 98 2 78C2 54 10 28 32 28Z", BLUE); x, y, a, b = 34, 54, 4.6, 13.5; s.field([(x - a, y - b), (x + a, y - b), (x + a, y - a), (x + b, y - a), (x + b, y + a), (x + a, y + a), (x + a, y + b), (x - a, y + b), (x - a, y + a), (x - b, y + a), (x - b, y - a), (x - a, y - a)], CREAM); s.field(disc(76, 62, 7.6), OCHRE); s.field(disc(93, 47, 7.6), CORAL)


def health(s):
    line = [(-9, 56), (32, 56), (43, 34), (57, 80), (70, 44), (77, 56), (127, 56)]; s.cast("M59 110C40 92 5 74 5 41C5 21 19 9 34 9C46 9 55 16 59 27C63 16 72 9 84 9C99 9 113 21 113 41C113 74 78 92 59 110Z", CORAL); s.field([*line, (127, 125), (-9, 125)], BLUSH, w=0); s.strip(line, 4.4)


def contacts(s):
    c = (59, 59); w = disc(*c, 45); s.cast(disc(*c, 55), PINE); s.field(w, SAGE); s.field(disc(59, 107, 35, 33), OCHRE, clip=w); s.field(disc(59, 47, 18.5), BLUSH, clip=w); s.strip(w, 2.5, True)


def wallet(s):
    s.cast(rr(16, 12, 98, 60, 4), SAGE); s.field(disc(57, 27, 10), PINE); s.cast(rr(4, 28, 112, 106, 11), BRICK); s.field(box(-9, 20, 127, 44), CORAL); s.cast(rr(76, 54, 117, 80, 9), OCHRE); s.cast(disc(91, 67, 6), BRASS)


def bank(s):
    s.cast(box(14, 44, 104, 102), NIGHT, high=1); [s.cast(rr(x - 7, 46, x + 7, 102, 2), CREAM) for x in (22, 46.7, 71.3, 96)]; s.cast(rr(4, 98, 114, 111, 3), SKY); s.cast([(2, 48), (2, 41), (59, 6), (116, 41), (116, 48)], SKY); s.field(disc(59, 31, 8), OCHRE)


def shopping(s):
    s.cast(bar(arc(59, 52, 40, 180, 360, 44), 6), BRASS); s.cast(disc(38, 44, 15), CORAL); s.cast(disc(66, 40, 16), OCHRE); s.cast(disc(88, 48, 11), PLUM); s.cast([(8, 54), (110, 54), (99, 110), (19, 110)], SAGE); s.field([(34, 40), (59, 40), (59, 125), (40, 125)], PINE); s.field([(84, 40), (127, 40), (120, 125), (78, 125)], PINE); s.cast(rr(2, 47, 116, 62, 6), CREAM)


def food(s):
    c = (59, 59); s.cast(disc(*c, 37), BLUE); s.strip(disc(*c, 30), 1.8, True); s.cast("M42 50C40 38 54 34 62 38C72 34 84 44 80 54C88 62 80 76 70 74C62 84 48 80 46 72C34 70 34 56 42 50Z", CREAM); s.cast(disc(60, 57, 10.5), OCHRE)
    s.cast(bar([(8, 50), (8, 104)], 6), BRASS); s.cast("M-2 16L1.6 16L2.4 32L6.2 32L6.4 16L9.6 16L9.8 32L13.6 32L14.4 16L18 16L18 42C18 52 12 56 8 56C4 56 -2 52 -2 42Z", BRASS); s.cast("M108 14C116 20 118 42 116 62L111 62L111 102C111 106 105 106 105 102L105 18C105 14 106 13 108 14Z", BRASS)


def flights(s):
    q = lambda p: turned(p, 42, (59, 59)); s.cast(q([(59, 88), (82, 104), (82, 113), (59, 107), (36, 113), (36, 104)]), CORAL); s.cast(q([(59, 38), (116, 76), (116, 88), (59, 73), (2, 88), (2, 76)]), SKY); [s.field(q([(59 + e * 40, 40), (59 + e * 70, 60), (59 + e * 70, 100), (59 + e * 40, 100)]), CORAL) for e in (1, -1)]
    s.cast(q("M59 0C66 4 69 14 69 26L68 86C67 100 63 112 59 114C55 112 51 100 50 86L49 26C49 14 52 4 59 0Z"), BLUE); s.field(q(box(40, 14, 78, 23)), CREAM)


def travel(s):
    s.cast(bar(bend([(41, 36), (41, 14), (77, 14), (77, 36)], 8), 7), BRASS); s.cast(rr(4, 28, 114, 106, 11), OCHRE); [s.field(box(x, 10, x + 14, 125), PLUM) for x in (24, 80)]; [s.cast(rr(x + 2, 60, x + 12, 74, 2), BRASS) for x in (24, 80)]


def car(s):
    s.cast("M2 88L2 68C2 60 7 57 15 55L28 52L41 31C43 28 46 26 51 26L78 26C84 26 87 28 90 32L103 53C112 55 116 60 116 69L116 88Z", SKY); s.field([(39, 53), (50, 35), (62, 35), (62, 53)], NIGHT); s.field([(69, 53), (69, 35), (81, 35), (92, 53)], NIGHT); s.field(box(-9, 68, 127, 125), CORAL); s.stud(109, 63, 4)
    for x in (31, 88): s.cast(disc(x, 88, 17), NIGHT); s.field(disc(x, 88, 8), CREAM)


def train(s):
    [s.cast(bar([(59, 18), (59 + e * 14, 4)], 3.4), BRASS) for e in (1, -1)]; s.cast(bar([(38, 3), (80, 3)], 4), BRASS); s.cast(rr(18, 14, 100, 106, 17), PINE); s.field(box(-9, 64, 127, 94), CREAM); s.field(rr(28, 28, 90, 56, 6), SKY); s.strip([(59, 28), (59, 56)]); s.field(disc(59, 79, 9.5), OCHRE); s.cast(rr(10, 98, 108, 111, 6), NIGHT)


def fitness(s):
    q = lambda p: turned(p, -32, (59, 59)); s.cast(q(bar([(-4, 59), (122, 59)], 9)), BRASS); [s.cast(q(rr(*sorted((59 + e * 48, 59 + e * 62))[:1], 37, sorted((59 + e * 48, 59 + e * 62))[1], 81, 5)), OCHRE) for e in (1, -1)]; [s.cast(q(rr(min(59 + e * 25, 59 + e * 48), 22, max(59 + e * 25, 59 + e * 48), 96, 8)), PLUM) for e in (1, -1)]


def news(s):
    s.cast("M88 32L106 32C111 32 114 35 114 40L114 98C114 106 109 110 102 110L88 110Z", BLUSH); s.cast(rr(4, 10, 98, 110, 5), CREAM); s.field(rr(14, 20, 88, 37, 2), NIGHT); s.field(rr(14, 48, 50, 80, 2), BLUSH); [s.strip(l, 2.8) for l in ([(60, 51), (87, 51)], [(60, 64), (87, 64)], [(60, 77), (87, 77)], [(15, 94), (87, 94)])]


def books(s):
    s.cast(rr(6, 14, 36, 110, 4), PINE); s.field(box(-9, 26, 60, 42), CREAM); s.strip([(0, 98), (60, 98)]); s.cast(rr(36, 28, 62, 110, 4), CORAL); s.strip([(30, 40), (80, 40)]); s.strip([(30, 98), (80, 98)]); s.stud(49, 68, 6); q = lambda p: turned(p, -13, (66, 110)); s.cast(q(rr(66, 20, 93, 110, 4)), BLUE); s.field(q(box(50, 34, 120, 58)), OCHRE); s.strip(q([(50, 98), (120, 98)]))


def recorder(s):
    s.cast(bar(arc(59, 52, 34, -8, 188, 40), 6), BRASS); s.cast(rr(55.5, 84, 62.5, 106, 1), BRASS); s.cast(rr(32, 101, 86, 113, 6), NIGHT); s.cast(rr(37, 3, 81, 76, 22), CORAL); s.field(box(20, -9, 100, 42), CREAM); [s.strip([(30, y), (90, y)], 2.) for y in (15, 24, 33)]


def podcasts(s):
    s.cast(ribbon(joined([(14, 74)], arc(59, 56, 45, 180, 360, 46), [(104, 74)]), 11), NIGHT); [s.cast(rr(x, 58, x + 13, 102, 6), BLUSH) for x in (22, 83)]; [s.cast(rr(x, 52, x + 25, 108, 11), CORAL).field(rr(x + 6, 66, x + 19, 94, 6), OCHRE) for x in (1, 92)]


def radio(s):
    s.cast(bar([(88, 32), (108, 5)], 4), BRASS); s.cast(rr(4, 28, 114, 108, 11), OCHRE); c = (40, 68); s.field(disc(*c, 27), BRICK); [s.strip(disc(*c, r), 2., True) for r in (19, 11)]; s.field(rr(75, 42, 106, 60, 4), CREAM); s.strip([(95, 42), (95, 60)], 2.4); [s.cast(disc(x, 84, 7.5), BRASS) for x in (81, 101)]


def tv(s):
    [s.cast(bar(l, 6), BRASS) for l in ([(36, 90), (24, 113)], [(82, 90), (94, 113)])]; s.cast(rr(2, 10, 116, 96, 14), BRICK); w = rr(13, 21, 86, 85, 11); s.field(w, SKY); s.field(disc(50, 62, 18), OCHRE, clip=w); s.field(box(0, 62, 100, 100), BLUE, clip=w); s.strip(w, 2.5, True); [s.cast(disc(101, y, 6.5), BRASS) for y in (36, 56)]


def translate(s):
    ink = lambda p, w: s.cast(bar(p, w), CREAM, high=1.6, lift=.3, share=0)
    s.cast(rr(46, 46, 117, 117, 10), PINE); ink([(83, 56), (85, 62)], 6.4); ink("M96 73C91 90 80 101 60 109", 6); ink("M72 73C77 90 88 101 108 109", 6); ink([(59, 72), (109, 72)], 6)
    s.cast(rr(1, 1, 62, 62, 10), BLUE); ink([(23, 38), (40, 38)], 5.6); ink([(16, 50), (31.5, 13)], 6.4); ink([(47, 50), (31.5, 13)], 6.4)


def school(s):
    s.cast(rr(4, 10, 114, 108, 9), BLUE, [rr(18, 24, 100, 94, 3)])
    for y, n, c in ((37, 2, CORAL), (59, 4, OCHRE), (81, 3, PINE)):
        s.cast(bar([(17, y), (101, y)], 3.4), BRASS); [s.cast(disc(25.5 + 13.4 * i if i < n else 92.5 - 13.4 * (4 - i), y, 6.6, 9), c) for i in range(5)]


def drawing(s):
    s.cast("M60 6C96 6 116 32 113 58C110 82 90 76 81 82C72 89 84 100 73 108C58 117 4 104 4 56C4 26 30 6 60 6Z", CREAM, [disc(54, 85, 8.5)]); [s.field(disc(x, y, 10), c) for x, y, c in ((27, 66, BLUE), (28, 40, PINE), (50, 23, OCHRE), (76, 25, CORAL), (95, 44, PLUM))]
    q = lambda p: turned(p, -42, (84, 80)); s.cast(q("M80 72L88 72L87 128C86 132 82 132 81 128Z"), BRICK); s.cast(q(rr(79, 58, 89, 76, 1)), BRASS); s.cast(q("M79 59C76 48 80 42 84 34C88 42 92 48 89 59Z"), BLUE)


def recipes(s):
    [s.cast(bar(bend([(59 + e * 40, 56), (59 + e * 57, 56), (59 + e * 57, 74), (59 + e * 40, 74)], 6), 6), BRASS) for e in (1, -1)]; s.cast(joined([(14, 48), (104, 48)], arc(88, 94, 16, 0, 90), arc(30, 94, 16, 90, 180)), CORAL); s.field(box(-9, 66, 127, 84), CREAM); s.cast(disc(59, 16, 8), BRASS); s.cast("M8 50C8 30 32 21 59 21C86 21 110 30 110 50Z", SAGE); s.strip("M20 42C36 34 82 34 98 42", 2.4)


def tickets(s):
    q = lambda p: turned(p, -16, (59, 59)); s.cast(q(joined([(2, 30)], arc(82, 30, 7.5, 180, 0), [(116, 30), (116, 88)], arc(82, 88, 7.5, 0, -180), [(2, 88)])), PLUM); s.field(q(box(82, 0, 140, 120)), OCHRE); s.field(q(star(40, 60, 21, 9)), CREAM)


def flashlight(s):
    q = lambda p: turned(path(p) - (1, 0), -35, (59, 59)); s.cast(q([(70, 42), (111, 20), (111, 98), (70, 76)]), OCHRE); s.field(q([(60, 54), (130, 40), (130, 78), (60, 64)]), CREAM); s.cast(q(rr(-4, 46, 54, 72, 6)), PINE); s.cast(q([(44, 46), (68, 34), (76, 34), (76, 84), (68, 84), (44, 72)]), NIGHT); s.strip(q([(68, 28), (68, 90)]), 3.); s.cast(q(rr(18, 54, 34, 64, 5)), CORAL)


def compass(s):
    s.cast(disc(59, 10, 11), BRASS, [disc(59, 10, 5.5)]); c = (59, 66); s.cast(disc(*c, 49), BRASS); s.cast(disc(*c, 42), SAGE); [s.strip([polar(c, 33, a), polar(c, 38, a)], 3.4) for a in range(0, 360, 90)]; q = lambda p: turned(p, 38, c); s.cast(q([(59, 33), (69, 66), (59, 99), (49, 66)]), CORAL); s.field(q(box(30, 66, 90, 120)), CREAM); s.cast(disc(*c, 4.5), BRASS)


def scanner(s):
    for a in range(0, 360, 90): s.cast(turned(bar(bend([(6, 30), (6, 6), (30, 6)], 8), 8), a, (59, 59)), PLUM)
    s.cast(rr(20, 24, 98, 94, 5), CREAM); [s.field(box(x, 34, x + w, 84), NIGHT, w=0, share=.12) for x, w in ((29, 9), (43, 4), (52, 11), (68, 4), (77, 12))]; s.cast(bar([(8, 59), (110, 59)], 7), CORAL)


def passwords(s):
    q = lambda p: turned(p, 42, (59, 59)); t = np.radians(np.arange(0, 360, 4)); r = 27 + 4.5 * np.cos(4 * t); s.cast(q([(54, 50), (64, 50), (64, 122), (54, 122)]), BRASS); s.cast(q([(63, 92), (82, 92), (82, 101), (75, 101), (75, 107), (82, 107), (82, 117), (63, 117)]), BRASS)
    s.cast(q(np.stack([59 + r * np.cos(t), 24 + r * np.sin(t)], 1)), BLUE, [q(disc(59, 24, 9))]); s.strip(q(disc(59, 24, 15)), 2.4, True); s.cast(q(rr(47, 51, 71, 62, 4)), OCHRE)


def security(s):
    s.cast("M59 3C76 14 94 18 111 18L111 56C111 84 88 104 59 116C30 104 7 84 7 56L7 18C24 18 42 14 59 3Z", PLUM); s.field([(-9, 88), (59, 38), (127, 88), (127, 118), (59, 68), (-9, 118)], OCHRE)


def assistant(s):
    s.cast(bar("M111 30C101 21 119 12 109 2", 3.6), BRASS); s.cast(disc(17, 62, 17), BRASS, [disc(17, 62, 10)]); s.cast(rr(36, 100, 82, 112, 5), PINE); s.cast(rr(52, 86, 66, 104, 2), BRASS); s.cast("M37 52C37 38 47 32 59 32C71 32 81 38 81 52Z", SAGE); s.cast(disc(59, 27, 6), BRASS); s.cast("M20 52C44 47 74 52 86 48C96 44 100 36 116 36C114 52 108 72 90 84C78 93 46 93 34 84C24 76 20 64 20 52Z", PINE); s.field("M10 62C44 58 74 64 124 50L124 70C74 84 44 78 10 76Z", OCHRE)


def search(s):
    s.cast(bar([(76, 76), (107, 107)], 17), PLUM); s.cast(turned(rr(70, 66, 86, 90, 2), 45, (78, 78)), BRASS); c = (47, 47); s.cast(disc(*c, 43), OCHRE); s.field(disc(*c, 30), SKY); s.strip(arc(*c, 21, 190, 260), 4.)


def downloads(s):
    s.cast([(46, 4), (72, 4), (72, 42), (95, 42), (59, 82), (23, 42), (46, 42)], SAGE); s.field(box(59, -9, 127, 125), PINE); s.cast([(3, 68), (20, 68), (20, 95), (98, 95), (98, 68), (115, 68), (115, 113), (3, 113)], BLUSH)


def cloud(s):
    s.cast("M30 96C13 96 3 85 3 71C3 58 13 48 27 48C30 29 44 18 60 18C77 18 89 28 93 44C106 44 116 55 116 70C116 85 105 96 90 96Z", SKY); s.field(disc(94, 76, 31), BLUE); s.field(disc(26, 80, 31), CREAM); s.field(disc(58, 98, 28), BLUSH)


def home(s):
    s.cast(rr(80, 14, 96, 50, 2), CREAM); s.cast([(16, 52), (59, 14), (102, 52), (102, 110), (16, 110)], BLUSH); s.field(joined([(46, 125), (46, 84)], arc(59, 84, 13, 180, 360), [(72, 125)]), PINE); s.field(disc(59, 50, 10), SKY); s.cast([(59, 3), (116, 54), (107, 65), (59, 23), (11, 65), (2, 54)], BLUE)


def people(s):
    for x, y, z, c, h in ((25, 20, .84, PINE, BLUSH), (93, 20, .84, CORAL, OCHRE), (59, 2.4, 1, BLUE, BRICK)): f = lambda p: (path(p) - (59, 0)) * z + (x, y); s.cast(f("M30 110L30 80C30 60 42 50 59 50C76 50 88 60 88 80L88 110Z"), c); s.cast(f(disc(59, 28, 20)), h)


def plants(s):
    s.cast(bar([(59, 84), (59, 20)], 4), BRASS); L1 = "M59 74C66 50 88 44 112 46C108 68 88 80 59 74Z"
    for y, a, z, c in ((0, 0, 1, PINE), (-24, -18, .86, SAGE)):
        for e in (1, -1): g = lambda p: [(59 + e * (u - 59), v) for u, v in turned((path(p) - (59, 74)) * z + (59, 74 + y), a, (59, 74 + y))]; s.cast(g(L1), c if e > 0 else (SAGE if c == PINE else PINE)); s.strip(g("M62 73C76 70 90 62 104 52"), 2.2)
    s.cast("M59 44C46 32 48 14 59 2C70 14 72 32 59 44Z", SAGE); s.strip([(59, 40), (59, 14)], 2.2); s.cast([(32, 82), (86, 82), (79, 114), (39, 114)], CORAL); s.cast(rr(26, 74, 92, 88, 4), CREAM)


def sleep(s):
    c, r, d, q = np.array((56., 60.)), 54., np.array((80., 42.)), 42.; o = d - c; l = np.hypot(*o); w = math.degrees(math.atan2(o[1], o[0])); f = math.degrees(math.acos((l * l + r * r - q * q) / (2 * l * r))); g = math.degrees(math.acos((l * l + q * q - r * r) / (2 * l * q))); s.cast(joined(arc(*c, r, w + f, w + 360 - f, n=90), arc(*d, q, w + 180 + g, w + 180 - g, n=70)), NIGHT); s.field(star(27, 68, 13, 5.4), OCHRE); s.field(star(58, 97, 9, 3.8), OCHRE, w=2.); s.cast(star(86, 42, 17, 7), OCHRE)


def calm(s):
    P = "M59 100C36 78 42 36 59 14C76 36 82 78 59 100Z"; s.cast(disc(59, 100, 54, 12), PINE); [s.cast(turned((path(P) - (59, 100)) * z + (59, 100), a, (59, 100)), c) for a, z, c in ((-66, .78, BLUSH), (66, .78, BLUSH), (-40, .92, PLUM), (40, .92, PLUM), (-19, .98, BLUSH), (19, .98, BLUSH), (0, 1, CREAM))]; s.strip([(59, 88), (59, 42)], 2.4)


def sports(s):
    c = (59, 59); q = lambda p: turned(p, -20, c); s.cast(disc(*c, 55), OCHRE); s.field(q(disc(-8, 59, 42)), CORAL); s.field(q(disc(126, 59, 42)), CORAL); s.strip(q([(59, 0), (59, 118)]), 4.); s.strip(q([(0, 59), (118, 59)]), 4.)


def work(s):
    s.cast(bar(bend([(40, 38), (40, 15), (78, 15), (78, 38)], 9), 8), NIGHT); s.cast(rr(3, 30, 115, 108, 10), PINE); s.field([(-9, 20), (127, 20), (127, 56), (59, 78), (-9, 56)], SAGE); s.cast(rr(48, 62, 70, 86, 4), BRASS)


def gifts(s):
    s.cast(rr(12, 52, 106, 113, 4), SKY); s.field(box(48, 40, 70, 125), CORAL); s.cast(rr(4, 38, 114, 60, 4), BLUE); s.field(box(48, 30, 70, 70), CORAL)
    for e in (1, -1): q = lambda p: [(59 + e * (x - 59), y) for x, y in path(p)]; s.cast(q("M60 36C64 12 88 0 102 8C114 18 96 38 60 40Z"), CORAL); s.field(q("M72 31C76 19 88 13 95 16C99 22 88 31 72 31Z"), BRICK)
    s.cast(rr(50, 25, 68, 44, 6), OCHRE)


def tasks(s):
    c = (59, 59); s.cast(disc(*c, 55), CREAM); s.field(disc(*c, 43), PINE); s.cast([(30, 62), (39, 53), (53, 67), (81, 34), (91, 42), (54, 86)], BRASS, high=3)


def meetings(s):
    s.cast(rr(55, 58, 63, 104, 1), BRASS); s.cast(rr(42, 100, 76, 111, 5), NIGHT); s.cast(rr(28, 50, 90, 62, 5), CREAM)
    for e, c in ((1, BLUE), (-1, CORAL)): q = lambda p: [(59 + e * (x - 59), y) for x, y in path(p)]; [s.cast(q(bar(l, 5)), BRASS) for l in ([(88, 76), (84, 110)], [(108, 76), (113, 110)])]; s.cast(q(bar([(107, 68), (113, 18)], 11)), c); s.cast(q(rr(78, 68, 113, 81, 6)), c)


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Slab(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Terrazzo", has=JOBS, draw=draw, halo=.95)
