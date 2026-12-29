"""Built of Sand: things packed of damp sand on a beach and carved with a small knife, with one or two bright finds that do a job. Drawn with sandcut.py. Needs numpy and Pillow."""
from sandcut import *
from scratched import ORDER


def phone(s):
    q = lambda p: (turned(p, -45, (59, 59)) - 59) * .96 + 59 + np.array([2, 2.]); s.skirt(12, 62, 111.2, 4.4, 5, 3); s.pack(q(soften("M4 62C2 34 28 18 59 18C90 18 116 34 114 62L114 66L82 66L82 56C82 48 74 45 59 45C44 45 36 48 36 56L36 66L4 66Z", 2.)), 10, edge=2.6, swell=5, wide=12, chew=[(*q([(58, 16)])[0], 8)])
    for x in (3, 81): s.pack(q(soften(rr(x - 1, 57, x + 35, 70, 3), 1.2)), 12, wet=1); s.glass(q(soften([(x + 1, 69), (x + 33, 69), (x + 29, 77), (x + 5, 77)], 1)), GREEN, 7.5, 1.5)
    s.line(q("M20 44C28 34 36 31 44 30"), 3, 1.6); s.line(q("M74 30C82 31 90 35 97 43"), 3, 1.6)


def messages(s):
    s.pack(soften("M17 6L101 6C109 6 114 11 114 19L114 70C114 78 109 83 101 83L46 83L18 110L20 83L17 83C9 83 4 78 4 70L4 19C4 11 9 6 17 6Z", 1.8), 9, edge=2.6, chew=[(115, 5, 21)]); s.carve(soften(rr(14, 16, 104, 73, 6), 1.2), 3.4)
    for x in (33, 59, 85): s.shell(x, 44.5, 12, 6.5, (-8, 4, 10)[(x - 33) // 26], 8)
    s.skirt(-1, 40, 113, 9, 13, 5)


def camera(s):
    s.merlons(38, 80, 13, 4, 7, 9); s.pack(soften([(34, 32), (39, 13), (79, 13), (84, 32)], 1.4), 9); s.pack(rr(12, 19, 30, 34, 2), 6, wet=1); s.pack(soften(rr(3, 27, 115, 107, 8), 1.6), 9, edge=2.6, chew=[(2, 26, 17)], holes=gaps(59, 66, 26, 32.5, (-80, 20), (40, 140), (160, 260))); s.carve([(-1, 45), (119, 45), (119, 88), (-1, 88)], 1.8)
    s.pack(disc(59, 66, 27), 14, low=6, edge=2.6); s.carve(disc(59, 66, 20.5), 6); s.glass(disc(59, 66, 17.5), SEA, 10, 7, .8); s.stone(rr(91, 31.5, 106, 39.5, 3), WHITE, 9.5, 1.5, .1); s.skirt(0, 118, 109, 11, 14, 7)


def calendar(s):
    cell = lambda i, j: rr(13 + 24.2 * i, 47 + 19.2 * j, 32 + 24.2 * i, 60.5 + 19.2 * j, 1.5); s.merlons(5, 92, 20, 5, 8, 9); s.pack(soften(rr(5, 18, 113, 112, 5), 1.6), 9, edge=2., chew=[(114, 16, 20)], holes=[cell(i, j) for j in range(3) for i in range(4) if (i, j) != (2, 1)]); s.carve([(12, 25), (99, 25), (103, 31), (106, 33), (106, 40), (12, 40)], 2.6)
    for x in (31, 72): s.pack(rr(x - 6, 3, x + 6, 34, 5), 13, low=4, swell=2)
    x, y = 61.4, 66.2; s.paper([(x - 1.5, y - 1), (x + 20, y - 2), (x + 21, y + 14.5), (x - 1, y + 15.5)], RED, 10, (x, y, 40, 30, 1.1)); s.skirt(0, 118, 114, 9, 13, 4)


def music(s):
    s.paper("M50 4C56 22 84 26 95 46C102 60 98 74 88 84C90 68 82 56 68 50C61 47 55 46 49 46Z", RED, 6, (50, 20, 35, 34, 1.6)); s.pack(rr(40, 1, 55, 96, 3), 9, wet=1, chew=[(57, -1, 11)]); s.pack(turned(disc(33, 90, 30, 21), -18, (33, 90)), 8, edge=2, swell=11, lump=.6); s.skirt(-2, 74, 115, 14, 20, 6)


def pets(s):
    s.pack(drawn("M82 104C104 108 116 92 106 74C101 65 92 67 93 76", 15, 15, 13, 10), 6, swell=5)
    for a in ("M103 98L113 104", "M103 85L114 84"): s.line(a, 5, 1.2, 1)
    s.pack("M50 46C78 46 94 80 92 113L12 113C10 80 24 46 50 46Z", 7, swell=11, wide=30, lump=.8); s.line("M42 113L42 90", 3, 2.4); s.line("M60 113L60 90", 3, 2.4)
    s.pack(soften("M16 40C14 26 15 12 18 2C27 5 35 10 40 15C46 13 56 13 62 15C67 10 75 5 84 2C87 12 88 26 86 40C86 57 71 67 51 67C31 67 16 57 16 40Z", 1.3), 17, low=6, edge=2.2, swell=9, wide=24, lump=.8, chew=[(86, 0, 9)])
    for m in (-1, 1): s.carve([(51 + m * 27, 11), (51 + m * 16, 18), (51 + m * 29, 25)], 2.6); s.carve(disc(51 + m * 15, 38, 7.6), 2); s.glass(disc(51 + m * 15, 38, 6.4), GREEN, 23.5, 2, .7); s.stone(disc(51 + m * 15, 38.5, 1.7, 4.4), "#24160E", 26, .3, .05)
    for x in (43, 51, 59): s.line([(x, 17), (x, 25)], 3.6, 2, 1)
    s.carve(soften([(45, 47), (57, 47), (51, 54)], .5), 2.6); s.skirt(2, 114, 114, 11, 19, 8)


# ---- helpers
def slab(s, x0, y0, x1, y1, r, z, **q): return s.pack(soften(rr(x0, y0, x1, y1, r), 1.4), z, **{"edge": 2.4, **q})
def puffy(parts, base):
    """The outline of a cloud: every spot that lies in one of its balls or in its foot."""
    x0, y0, x1, y1 = base; c = ((x0 + x1) / 2, (y0 + y1) / 2 - 2); q = []
    for a in np.radians(np.arange(0, 360, 3)):
        d = np.arange(0, 90, .4); x, y = c[0] + d * np.cos(a), c[1] + d * np.sin(a); on = (x > x0) & (x < x1) & (y > y0) & (y < y1)
        for u, v, r in parts: on |= (np.hypot(x - u, y - v) < r) & (y < y1)
        i = np.flatnonzero(on)[-1]; q.append((x[i], y[i]))
    return soften(q, 1.)


def gaps(x, y, r0, r1, *spans): return [joined(arc(x, y, r1, a, b), arc(x, y, r0, b, a)) for a, b in spans]      # cut right through, between two rings


def feather(s, line, w, z):
    """A gull's feather with two splits, its quill bare at the lower end."""
    l = even(path(line), 1.); n = len(l); t = np.linspace(0, 1, n); g = np.gradient(l, axis=0); g /= np.hypot(*g.T)[:, None]; m = np.stack([-g[:, 1], g[:, 0]], 1); b = w * np.clip(t / .16, 0, 1) ** .6 * np.clip((.80 - t) / .10, 0, 1) ** .5
    a = b * (1 - .5 * np.exp(-((t - .34) / .018) ** 2)); c = b * .72 * (1 - .6 * np.exp(-((t - .55) / .02) ** 2)); s.stone(joined(l + m * (a + .9)[:, None], (l - m * (c + .9)[:, None])[::-1]), WHITE, z, 1.6, .05)
    for i in range(int(n * .10), int(n * .74), 4):
        for k, e in ((1, a), (-1, c)): q = l[i] + g[i] * 1.5; s.carve(drawn([tuple(q + m[i] * k * 1.2), tuple(q + m[i] * k * e[i] - g[i] * 4)], .7, .5), .5, 0)
    s.stone(drawn([tuple(v) for v in l[int(n * .12)::6]], .8, 1.9), "#C9B793", z + 1.6, .8, .1)


def person(s, x, y, r, color, w, foot, z=8, **q):
    """A pebble for the head, shoulders of sand."""
    top = y + r + 3; s.pack(soften(joined([(x - w, foot)], arc(x, top + w * .8, w, 180, 360, w * .8), [(x + w, foot)]), .8), z, edge=2.4, swell=3, **q); s.stone(disc(x, y, r), color, z + 1, r * .5, .4)


# ---- the others
def mail(s):
    s.pack(soften([(4, 28), (59, 76), (114, 28), (114, 110), (4, 110)], 1.2), 10, edge=2.6, chew=[(116, 30, 13)]); s.line([(8, 106), (44, 74)], 3.4, 2.4); s.line([(110, 106), (74, 74)], 3.4, 2.4)
    s.pack(soften([(4, 10), (114, 10), (114, 20), (59, 68), (4, 20)], 1.2), 12, edge=2.6, swell=2); s.shell(59, 66, 15, 15); s.skirt(-2, 86, 115, 9, 13, 11)


def photos(s):
    f = lambda p: turned(p, -6, (59, 60)); s.pack(f(soften(rr(2, 8, 116, 110, 4), 1.4)), 11, edge=2.8, holes=[f(rr(15, 20, 103, 88, 2))], chew=[(112, 6, 14)]); s.stone(f(disc(91, 33, 11.5)), WHITE, 9, 4, .3)
    s.glass(f(soften([(12, 91), (12, 72), (36, 42), (58, 70), (72, 54), (106, 82), (106, 91)], 1.2)), GREEN, 11, 3, .4); s.line(f([(40, 99), (78, 99)]), 4, 2.2); s.skirt(24, 124, 116, 8, 14, 12)


def maps(s):
    s.skirt(18, 100, 114, 13, 10, 5); s.pack(soften("M59 110C52 90 22 70 22 40C22 18 38 3 59 3C80 3 96 18 96 40C96 70 66 90 59 110Z", 1), 13, low=8, edge=3, swell=4, wide=14, chew=[(94, 24, 9)]); s.carve(disc(59, 40, 21.5), 5); s.glass(disc(59, 40, 17), SEA, 14, 6, .8); s.loose(44, 76, 113, 9, (.8, 1.9), no=4)


def clock(s):
    for m in (-1, 1): s.pack(drawn([(59 + m * 24, 94), (59 + m * 36, 113)], 11, 8), 7, wet=1); s.pack(turned(soften(arc(59 + m * 28, 20, 18, 180, 360, 17), 1.2), m * 34, (59 + m * 28, 20)), 9, swell=4, chew=[(90, 4, 7)] if m > 0 else ())
    s.pack(rr(54.5, 2, 63.5, 22, 2), 8, wet=1); s.pack(disc(59, 62, 45), 12, edge=3); s.carve(disc(59, 62, 37), 4, .0)
    for i in range(12): x, y = polar((59, 62), 30.5, i * 30); r = 3.9 if i % 3 == 0 else 2.2; s.stone(disc(x, y, r), WHITE, 9.5, r * .5, .3)
    s.line([(59, 62), (59, 39)], 6, 3.4, 1); s.line([(59, 62), (76, 71)], 6.6, 3.4, 1); s.stone(disc(59, 62, 4.6), WHITE, 11, 2, .3)
    s.skirt(2, 36, 118, 6, 8, 2); s.skirt(80, 118, 118, 6, 8, 3)


def video(s):
    s.pack(disc(33, 24, 23), 7, edge=2.4); s.pack(disc(77, 28, 18), 7, edge=2.4)
    for x, y, r in ((33, 24, 13), (77, 28, 10)):
        for i in range(5): s.carve(disc(*polar((x, y), r, i * 72 - 90), r * .33), 5)
    s.pack(soften([(88, 66), (120, 50), (120, 98), (88, 84)], 1.4), 8, wet=1); s.glass(soften(rr(114, 47, 123, 101, 3), .8), SEA, 11, 3, .7); slab(s, 4, 44, 95, 104, 6, 12, chew=[(3, 102, 11)]); s.carve(soften(rr(14, 55, 56, 76, 4), 1), 3); s.glass(soften(rr(17, 58, 53, 73, 3), .8), SEA, 11, 2, .6); s.line([(66, 60), (85, 60)], 3); s.line([(66, 70), (85, 70)], 3); s.skirt(18, 108, 108, 10, 14, 6)


def browser(s):
    s.pack(drawn(arc(57, 48, 53, -62, 118, n=24), 7, 9, 7), 6, wet=1); s.pack(rr(52, 94, 62, 108, 2), 7, wet=1); s.pack(soften([(34, 105), (80, 105), (88, 115), (26, 115)], 1.4), 10, edge=2.4); s.glass(disc(55, 47, 42), SEA, 8, 13, .7)
    for q, c in (("M22 24C32 10 46 8 56 12C58 20 48 22 50 30C44 40 34 36 32 46C24 46 16 36 22 24Z", 0), ("M60 40C70 32 84 36 90 44C92 58 84 70 76 78C68 76 72 64 64 60C56 56 54 46 60 40Z", 0), ("M28 60C38 56 46 62 46 70C44 78 40 82 36 82C28 76 22 68 28 60Z", 0)): s.pack(soften(q, 1.2), 21, low=15, edge=2, swell=2, lump=.6)
    s.skirt(6, 80, 119, 6, 11, 5)



def files(s):
    s.pack(soften("M2 14C2 8 5 5 10 5L36 5C42 5 43 9 46 17L98 17C103 17 106 20 106 25L106 100L2 100Z", 1.4), 6, wet=1, chew=[(3, 5, 7)]); s.paper(turned(rr(16, 27, 98, 80, 1.5), -2, (55, 60)), WHITE, 7.5, (18, 30, 40, 50, .4))
    s.pack(soften([(24, 45), (130, 45), (108, 111), (2, 111)], 2), 12, edge=2.8, chew=[(127, 46, 9)]); s.shell(66, 79, 14, 14); s.skirt(-6, 70, 115, 8, 14, 13)


def weather(s):
    c = (46, 44)
    for i in range(10): a = i * 36 - 90; s.pack(soften([polar(c, 31, a - 11), polar(c, 47, a), polar(c, 31, a + 11)], 1.2), 6)
    s.pack(disc(*c, 27), 8, swell=5, chew=[(24, 26, 8)]); s.pack(puffy([(50, 76, 16), (73, 62, 22), (99, 76, 16.5)], (50, 74, 99, 92.5)), 14, low=6, edge=3, swell=5, wide=14, wet=.75, lump=.8)
    for x, y in ((48, 98), (74, 102), (99, 98)): s.glass(soften(f"M{x} {y}C{x + 4} {y + 7} {x + 7} {y + 10} {x + 7} {y + 15}C{x + 7} {y + 24} {x - 7} {y + 24} {x - 7} {y + 15}C{x - 7} {y + 10} {x - 4} {y + 7} {x} {y}Z", .5), SEA, 9, 4, .8)


def settings(s):
    q = []
    for i in range(8): q += [polar((59, 59), r, i * 45 + a) for r, a in ((41, -16.5), (56, -10.5), (56, 10.5), (41, 16.5))]
    s.pack(soften(q, 1.4), 11, edge=2.8, chew=[(98, 18, 11)]); s.carve(disc(59, 59, 34), 2.4, 1, holes=[disc(59, 59, 23)]); s.carve(disc(59, 59, 16), 7); s.glass(disc(59, 59, 13.5), GREEN, 11, 5, .7)


def store(s):
    slab(s, 15, 36, 103, 110, 2, 8, holes=[rr(24, 60, 47, 104, 1), rr(57, 62, 94, 86, 1.5)]); s.pack(rr(54, 86, 97, 92, 1), 11)
    for i in range(6):
        a, b, u, v = 14 + 15 * i, 29 + 15 * i, -2 + 20.4 * i, 18.4 + 20.4 * i; p = joined([(a, 10), (b, 10), (v, 40)], arc((u + v) / 2, 41, 10.2, 0, 180, 12), [(u, 40)])
        s.paper(p, RED, 14, (a, 10, 90, 60, .8)) if i % 2 == 0 else s.pack(p, 14, low=8, edge=1.4)
    slab(s, 10, 0, 108, 14, 2, 15, chew=[(108, 0, 9)]); s.skirt(50, 122, 114, 8, 11, 9)


def notes(s):
    slab(s, 6, 12, 88, 113, 4, 9, chew=[(5, 112, 14)]); [s.pack(rr(x - 4, 3, x + 4, 24, 3.5), 12, low=5, wet=1) for x in (22, 39, 56, 73)]
    for y, x in ((42, 74), (58, 62), (74, 50), (90, 38)): s.line([(18, y), (x, y)], 5, 2.6, 1)
    feather(s, "M122 4C106 24 88 52 52 104", 14, 15)


def calculator(s):
    slab(s, 14, 2, 104, 114, 6, 11, holes=(plus := path([(33, 57), (39, 57), (39, 63), (45, 63), (45, 69), (39, 69), (39, 75), (33, 75), (33, 69), (27, 69), (27, 63), (33, 63)]), rr(72, 62.5, 92, 69.5, .5), turned(plus + np.array([0, 28.]), 45, (36, 94)), rr(72, 86, 92, 92, .5), rr(72, 97, 92, 103, .5)), chew=[(104, 3, 13)]); s.carve(soften(rr(23, 12, 95, 42, 3), 1), 4); s.glass(soften(rr(26, 15, 92, 39, 3), .8), GREEN, 10, 2.4, .6)
    s.line([(59, 50), (59, 110)], 2.4, 1.6); s.line([(20, 80), (98, 80)], 2.4, 1.6); s.skirt(6, 112, 117, 6, 13, 15)


def games(s):
    s.pack(soften("M30 28C44 28 46 34 59 34C72 34 74 28 88 28C108 28 118 62 118 84C118 102 102 104 94 92C86 80 80 78 59 78C38 78 32 80 24 92C16 104 0 102 0 84C0 62 10 28 30 28Z", 1.2), 11, edge=3, swell=4, wide=12, chew=[(20, 32, 8)]); s.carve(soften([(25, 40), (34, 40), (34, 48), (42, 48), (42, 57), (34, 57), (34, 65), (25, 65), (25, 57), (17, 57), (17, 48), (25, 48)], .5), 4)
    for x, y, c in ((88, 41, SEA), (88, 64, SEA), (76.5, 52.5, WHITE), (99.5, 52.5, WHITE)): s.stone(disc(x, y, 6.6), c, 16, 3, .5)
    s.line([(52, 52), (66, 52)], 4)


def health(s):
    s.pack(soften("M59 112C40 94 4 72 4 38C4 18 18 6 34 6C46 6 54 12 59 22C64 12 72 6 84 6C100 6 114 18 114 38C114 72 78 94 59 112Z", 1.4), 10, edge=3, swell=6, wide=16, chew=[(110, 24, 11)]); s.line([(18, 54), (38, 54), (47, 36), (60, 74), (69, 54), (78, 54)], 5.4, 3, 1); s.stone(disc(87, 54, 8), RED, 15, 4, .5)


def contacts(s):
    for y in (18, 42, 66, 90): s.pack(soften(rr(92, y - 8, 116, y + 10, 4), .8), 6, wet=1)
    slab(s, 8, 3, 102, 113, 5, 11, chew=[(101, 4, 14)]); s.carve([(19, 0), (22.5, 0), (22.5, 118), (19, 118)], 3); person(s, 62, 42, 14.5, WHITE, 26, 90, 14); s.skirt(0, 104, 116, 7, 13, 17)


def wallet(s):
    s.pack(soften("M22 38C6 54 0 78 6 96C10 110 24 112 59 112C94 112 108 110 112 96C118 78 112 54 96 38Z", 1.4), 9, edge=3, swell=9, wide=20, lump=.8, chew=[(9, 104, 10)]); s.pack(joined(arc(59, 45, 49, 180, 360, 22), arc(59, 48, 40, 360, 180, 14)), 13, wet=1, edge=2); s.line([(20, 46), (98, 46)], 2.6, 1.6)
    for x, a in ((51, -12), (67, 12)): s.pack(drawn([(x + a * .2, 26), (x, 12)], 6, 6), 12, wet=1)
    s.stone(disc(50, 11, 9), SEA, 14, 5, .6); s.stone(disc(68, 11, 9), SEA, 14, 5, .6); s.line("M38 58C36 66 35 74 35 84", 3, 1.6); s.line("M80 58C82 66 83 74 83 84", 3, 1.6); s.skirt(4, 114, 114, 8, 12, 18)


def bank(s):
    s.pack(soften([(2, 40), (59, 2), (116, 40)], 1.2), 13, edge=2.4, chew=[(112, 38, 9)]); s.pack(rr(6, 38, 112, 47, 1), 14, edge=1.6)
    for x in (18, 45.5, 72.5, 100): s.pack(rr(x - 6, 46, x + 6, 97, 1), 9, tube=(x, 6, 46, 6.3, 97)); s.pack(rr(x - 8, 46, x + 8, 51.5, 1), 13); s.pack(rr(x - 8, 91, x + 8, 97, 1), 13)
    s.pack(rr(6, 96, 112, 104, 1), 13, edge=1.6); s.pack(rr(-1, 104, 119, 114, 1.5), 16, edge=1.8); s.carve(disc(59, 26, 9.5), 4); s.glass(disc(59, 26, 8), GREEN, 13.5, 3, .6); s.skirt(-6, 44, 118, 7, 18, 10)


def shopping(s):
    s.pack(drawn("M38 46C36 4 82 4 80 46", 8, 8, 8), 5, wet=1); s.pack(soften([(14, 34), (104, 34), (113, 112), (5, 112)], 1.6), 11, edge=2.8, swell=3, chew=[(105, 36, 14)]); s.pack(drawn("M30 46C28 -10 90 -10 88 46", 8, 7, 8), 15, low=8); s.line([(12, 98), (106, 98)], 3, 1.6)
    s.paper(turned([(70, 50), (81, 44), (92, 50), (92, 84), (70, 84)], -10, (81, 44)), GREEN, 15, (70, 50, 60, 40, .8)); s.pack(turned(disc(81, 51.5, 2.4), -10, (81, 44)), 12, wet=1); s.skirt(-2, 120, 115, 8, 13, 19)


def food(s):
    s.stone(rr(57, 0, 60.2, 34, 1), "#8A6238", 10, 1, 0); s.paper("M60 0C70 -4 78 4 92 0C88 6 88 12 92 18C78 22 70 14 60 18Z", RED, 11, (60, 0, 12, 22, 1.2)); s.pack(soften("M8 58C8 34 30 22 59 22C88 22 110 34 110 58C110 63 106 64 102 64L16 64C12 64 8 63 8 58Z", 1.2), 12, low=5, edge=3, swell=7, wide=18, chew=[(104, 38, 8)])
    for x, y, a in ((30, 42, 20), (44, 33, -15), (72, 32, 12), (88, 44, -25), (60, 45, 5)): s.stone(turned(disc(x, y, 3.8, 2.3), a, (x, y)), WHITE, 20.5, 1, .2)
    t = np.linspace(3, 115, 60); s.glass(joined(np.stack([t, 64 + 0 * t], 1), np.stack([t, 74 + 4.5 * np.sin(t * .42)], 1)[::-1]), GREEN, 13, 2, .4); s.pack(soften(rr(8, 77, 110, 90, 6), .8), 13, wet=1, swell=3); s.pack(soften("M10 90L108 90C110 106 104 112 92 112L26 112C14 112 8 106 10 90Z", 1.2), 11, edge=3, swell=4, wide=12)


def flights(s):
    q = lambda p: turned(p, 45, (59, 59)); f = lambda p: np.array([118, 0.]) + path(p) * np.array([-1, 1.])
    w = "M52 40L52 62L-4 84L-4 74L30 48L52 36Z"; s.pack(q(soften(w, 1)), 7, edge=2); s.pack(q(soften(f(w)[::-1], 1)), 7, edge=2, chew=[(*q([(92, 72)])[0], 7)])
    for u in ("M55 96L55 108L34 120L34 112Z",): s.paper(q(u), RED, 9, (20, 90, 0, 40, .6)); s.paper(q(f(u)[::-1]), RED, 9, (60, 90, 0, 40, .6))
    for m in (-1, 1): s.pack(q(rr(59 + m * 27 - 4.5, 44, 59 + m * 27 + 4.5, 62, 4)), 9, wet=1, swell=1.4)
    s.pack(q(soften("M59 -8C66 -2 68 8 68 20L68 78C68 94 63 106 59 116C55 106 50 94 50 78L50 20C50 8 52 -2 59 -8Z", 1)), 9.5, low=7, edge=2.4, swell=2.5); s.carve(q(soften([(53, 12), (65, 12), (64, 5), (54, 5)], .8)), 3)


def travel(s):
    s.pack(joined(rr(34, -6, 84, 40, 5)), 5, holes=[rr(42, 2, 76, 40, 2)], wet=1)
    for x in (28, 90): s.pack(disc(x, 111, 7.5), 9, wet=1, edge=1.6)
    slab(s, 13, 24, 105, 108, 10, 12, edge=3, swell=3, chew=[(104, 27, 14)])
    for x in (30, 81): s.carve(rr(x, 20, x + 8, 112, .5), 3); s.glass(soften(rr(x - 3.5, 58, x + 11.5, 74, 3), .8), SEA, 15, 2.4, .6)
    for y in (42, 66, 90): s.line([(47, y), (72, y)], 3, 1.8)
    s.skirt(26, 120, 121, 7, 13, 12)



def car(s):
    s.pack(soften("M2 84C2 66 8 60 26 58C34 40 42 30 58 30C78 30 88 40 96 56C112 58 118 66 118 80C118 88 116 92 110 92L8 92C4 92 2 90 2 84Z", 1.4), 11, edge=3, swell=5, wide=14, chew=[(6, 62, 10)])
    for p in ([(56, 38), (56, 57), (36, 57), (45, 42)], [(63, 38), (63, 57), (86, 57), (77, 42)]): s.carve(soften(p, 1), 3); s.glass(soften((np.array(p, float) - np.mean(p, 0)) * .86 + np.mean(p, 0), 1), SEA, 14, 2, .8)
    for x in (31, 89): s.carve(disc(x, 92, 19), 6); s.pack(disc(x, 93, 15.5), 13, wet=1, swell=2, edge=2.4); s.pack(disc(x, 93, 6.5), 16)
    s.line([(60, 66), (60, 82)], 2, 1.2); s.line([(66, 68), (75, 68)], 3); s.stone(disc(112, 70, 4), WHITE, 14, 2, .4)
    s.skirt(-4, 122, 111, 5, 9, 13)


def train(s):
    s.pack(soften([(84, 48), (81, 16), (77, 8), (103, 8), (99, 16), (96, 48)], 1), 9); s.pack(joined(arc(66, 44, 8, 180, 360, 9), [(74, 50), (58, 50)]), 8, wet=1); s.pack(soften([(2, 8), (54, 8), (54, 17), (2, 17)], 1), 14, chew=[(2, 7, 9)]); s.pack(rr(7, 15, 49, 88, 1), 10); s.carve(rr(14, 25, 42, 50, 2), 4); s.glass(soften(rr(16.5, 27.5, 39.5, 47.5, 2), .6), GREEN, 11, 2, .6)
    s.pack(soften(rr(46, 42, 110, 82, 5), 1), 9, edge=3, swell=8, wide=30); s.line([(66, 44), (66, 80)], 3); s.line([(86, 44), (86, 80)], 3); s.pack(rr(4, 80, 112, 91, 1), 12); s.pack(soften([(108, 80), (122, 102), (104, 102)], .8), 8, wet=1); s.glass(disc(112, 56, 6), GREEN, 13, 3, .7)
    for x, r in ((25, 17), (62, 12.5), (90, 12.5)): s.pack(disc(x, 112 - r, r), 15, wet=1, edge=2.4); s.pack(disc(x, 112 - r, r * .42), 17.5)
    s.skirt(-4, 122, 116, 5, 17, 14)



def fitness(s):
    q = lambda p: turned(p, -32, (59, 59)); s.stone(q(rr(-4, 53, 122, 65, 5)), WHITE, 9, 4, .3)
    for m in (-1, 1): s.pack(q(soften(rr(59 + m * 42 - 7, 37, 59 + m * 42 + 7, 81, 4), 1)), 11, wet=1, edge=2.4); s.pack(q(soften(rr(59 + m * 27 - 8, 26, 59 + m * 27 + 8, 92, 5), 1)), 15, edge=2.8, swell=2, chew=[(*q([(94, 27)])[0], 10)] if m > 0 else ())


def news(s):
    text = [rr(18, 16, 90, 28, 1), *[rr(60, y, 90, y + 6, 1) for y in (42, 55, 68)], *[rr(12, y, 90, y + 6, 1) for y in (84, 97)]]; s.pack(soften(rr(92, 28, 118, 112, 4), 1.2), 6, wet=1, holes=[rr(106, 38, 111, 104, 1)]); slab(s, 2, 6, 100, 112, 3, 11, edge=2, holes=text, chew=[(3, 8, 11)]); s.paper(turned(rr(11, 40, 50, 76, 1), -2, (30, 58)), RED, 13.5, (12, 40, 50, 30, .9)); s.skirt(40, 126, 116, 6, 13, 21)


def books(s):
    s.paper("M20 100L30 100L30 126L25 120L20 126Z", RED, 5, (20, 100, 80, 20, .8)); slab(s, 4, 12, 38, 111, 3, 11, edge=3, swell=3, chew=[(5, 13, 10)]); slab(s, 38, 2, 66, 111, 3, 9, edge=3, swell=3, wet=1); q = lambda p: turned(p, -17, (74, 111)); s.pack(q(soften(rr(74, 22, 104, 111, 3), 1.2)), 12, edge=3, swell=3)
    for y in (26, 34, 94): s.line([(6, y), (36, y)], 3, 1.6)
    s.pack(rr(40, 18, 64, 24, .5), 14); s.pack(rr(40, 88, 64, 94, .5), 14); s.paper(q(rr(73.4, 40, 104.6, 58, .5)), RED, 16.5, (74, 40, 0, 26, .7))
    s.skirt(44, 124, 116, 8, 13, 15)


def recorder(s):
    s.pack(drawn("M24 50C24 100 94 100 94 50", 8, 8, 8), 7, wet=1); s.pack(rr(54.5, 84, 63.5, 108, 1), 8, wet=1); s.pack(soften([(34, 104), (84, 104), (90, 114), (28, 114)], 1.2), 12, edge=2.4); slab(s, 36, 0, 82, 78, 22.5, 12, low=4, edge=3.4, swell=7, chew=[(80, 10, 9)])
    for y in (16, 26, 36): s.line([(44, y), (74, y)], 4.4, 2.6, 1)
    s.stone(disc(59, 57, 9.5), RED, 20, 4, .5)
    s.skirt(14, 74, 118, 6, 14, 16)


def podcasts(s):
    s.pack(drawn("M16 70C12 -12 106 -12 102 70", 10, 14, 10), 10, swell=4, chew=[(84, 11, 7)])
    for m in (-1, 1): x = 59 + m * 40; s.glass(soften(rr(min(x - m * 14, x - m * 1), 62, max(x - m * 14, x - m * 1), 109, 6), .8), GREEN, 9, 5, .5); s.pack(soften(rr(min(x - m * 3, x + m * 15), 58, max(x - m * 3, x + m * 15), 113, 7), 1), 13, edge=3, swell=3); s.line([(x + m * 6, 72), (x + m * 6, 99)], 4, 2.2, 1)



def radio(s):
    s.stone(drawn([(88, 40), (112, -4)], 3.6, 2.6), WHITE, 7, 1.6, .3); s.stone(disc(112, -5, 4), WHITE, 9, 2, .3); s.pack(rr(20, 18, 78, 50, 6), 6, holes=[rr(28, 26, 70, 50, 3)], wet=1); slab(s, 2, 34, 116, 106, 8, 12, chew=[(3, 104, 14)]); s.carve(disc(33, 70, 24), 2.6)
    for i in range(5): y = 54 + i * 8; w = math.sqrt(max(20 ** 2 - (y - 70) ** 2, 1)); s.pack(drawn([(33 - w, y), (33 + w, y)], 3.6, 3.6), 12, low=8)
    s.shell(87, 76, 17, 14); s.carve(rr(66, 43, 107, 51, 2), 3); s.stone(rr(78, 41.5, 82, 52.5, 1), RED, 13, 1, .3); s.skirt(4, 118, 111, 9, 14, 22)


def tv(s):
    for a in ((57, 30, 34, -4), (61, 30, 88, -4)): s.pack(drawn([a[:2], a[2:]], 5, 4.4), 6, wet=1); s.pack(disc(a[2], a[3], 4.6), 9, swell=2)
    for x in (24, 86): s.pack(soften([(x, 96), (x + 9, 96), (x + (13 if x > 50 else 4), 114), (x + (5 if x > 50 else -4), 114)], .8), 7, wet=1)
    slab(s, 2, 24, 116, 104, 9, 12, chew=[(114, 26, 13)]); s.carve(soften(rr(10, 33, 84, 95, 10), 1), 4.4); s.glass(soften(rr(13.5, 36.5, 80.5, 91.5, 9), 1), SEA, 11, 5, .8); [s.pack(disc(100, y, 6.4), 15, wet=1) for y in (44, 63)]
    for y in (78, 85, 92): s.line([(94, y), (107, y)], 2.6)
    s.skirt(8, 112, 118, 7, 9, 19)



def translate(s):
    a = lambda p: np.array(p, float) * .92 + np.array([-6, -2.]); s.pack(a(soften([(-4, 72), (20, -2), (38, -2), (62, 72), (46, 72), (41.5, 57), (16.5, 57), (12, 72)], 1)), 12, edge=2.6, holes=[a([(29, 18), (38, 45), (20, 45)])], chew=[(-10, 63, 7)])
    for p in ("M72 65C78 87 94 101 126 107L120 118C86 111 68 93 61 67Z", "M112 65C106 89 90 105 60 118L54 108C80 98 94 83 100 63Z", [(56, 54), (129, 54), (129, 65), (56, 65)], [(85, 38), (96, 36), (101, 53), (90, 56)]): s.glass(soften(p, .8), SEA, 10, 2, .4)


def school(s):
    s.pack(soften("M46 6L72 6L72 44L108 100C112 108 108 113 100 113L18 113C10 113 6 108 10 100L46 44Z", 1.4), 9, edge=2.8, chew=[(108, 108, 10)]); slab(s, 40, 0, 78, 11, 3, 13); s.carve(soften([(35, 68), (83, 68), (101, 98), (99, 105), (19, 105), (17, 98)], 1.4), 5); s.glass(soften([(36.5, 71), (81.5, 71), (97.5, 97.5), (96, 102), (22, 102), (20.5, 97.5)], 1.2), GREEN, 10, 3, .6)
    for x, y, r in ((52, 56, 4), (65, 47, 3.2), (60, 32, 2.6)): s.glass(disc(x, y, r), GREEN, 11, 2, .6)
    for x, y, r in ((42, 90, 4), (62, 82, 5), (76, 93, 3.4)): s.pack(disc(x, y, r), 14)
    s.skirt(52, 124, 117, 8, 12, 20)



def drawing(s):
    s.pack(soften("M52 16C86 10 116 32 114 62C112 82 96 78 86 80C74 82 82 96 72 104C50 116 4 100 2 64C0 38 24 20 52 16Z", 1.4), 10, edge=3, holes=[disc(56, 86, 8)], chew=[(6, 44, 10)])
    for x, y, r, c in ((28, 48, 10, SEA), (54, 34, 10, GREEN), (82, 38, 10, RED), (27, 76, 10, WHITE)): s.stone(disc(x, y, r, r * .9), c, 12, 4, .5)
    s.pack(drawn([(118, 114), (84, 68)], 6, 8), 15, low=9, wet=1); s.pack(drawn([(86, 71), (79, 62)], 9.5, 10), 17); s.stone(soften([(83, 58), (75, 66), (58, 48), (56, 41), (64, 42)], 1), WHITE, 16, 3, .1)


def recipes(s):
    for x in (-2, 104): s.pack(rr(x, 50, x + 17, 72, 6), 8, holes=[rr(x + 5.5, 56, x + 11.5, 66, 2)], wet=1)
    s.pack(soften("M11 44L108 44L104 98C103 108 97 113 88 113L31 113C22 113 16 108 15 98Z", 1.4), 11, edge=3, swell=5, wide=22); s.pack(joined(arc(59.5, 38, 47, 180, 360, 18), [(106.5, 40), (12.5, 40)]), 12, low=6, edge=3, swell=4, chew=[(98, 26, 9)]); slab(s, 6, 36, 113, 47, 4, 16); s.stone(disc(59.5, 13, 9.5), RED, 16, 5, .6); s.line([(20, 60), (99, 60)], 3.4, 2, 1); s.skirt(8, 112, 116, 8, 13, 23)


def coffee(s):
    s.pack(drawn("M84 54C114 46 114 88 80 86", 10, 10, 10), 8, wet=1); s.pack(soften("M12 46L94 46C94 78 84 100 70 102L36 102C22 100 12 78 12 46Z", 1.2), 11, edge=3, swell=8, wide=30, chew=[(92, 47, 10)]); s.carve(rr(17, 49, 82, 53, 2), 3)
    s.shell(52, 76, 14, 18.5); s.pack(soften("M-2 101L108 101C104 111 96 115 84 115L22 115C10 115 2 111 -2 101Z", 1), 14, edge=2.4)
    for x in (36, 64): s.pack(drawn(f"M{x} 38C{x - 14} 26 {x + 12} 16 {x} -2", 3, 8, 6, 2.4), 7, swell=2)


def tickets(s):
    b = lambda p: turned(p, -24, (59, 59)); a = lambda p: turned(p, 4, (59, 64)); T = lambda x0, y0, x1, y1: joined([(x0, y0), (x1, y0)], arc(x1, (y0 + y1) / 2, 10, 270, 90), [(x1, y1), (x0, y1)], arc(x0, (y0 + y1) / 2, 10, 90, -90))
    s.pack(b(soften(T(4, 22, 114, 76), .8)), 6, wet=1); s.pack(a(soften(T(2, 46, 116, 106), .8)), 12, edge=2.4, chew=[(4, 44, 9)])
    for y in (52, 63, 74, 85, 96): s.carve(a(rr(82, y, 86, y + 5, .5)), 4)
    s.stone(a(soften([polar((47, 77), 21 if i % 2 == 0 else 10, i * 36 - 90) for i in range(10)], .8)), WHITE, 14, 3, .2)


def flashlight(s):
    q = lambda p: turned(p, -45, (59, 59)); s.pack(q(soften(rr(-6, 46, 50, 72, 5), 1)), 11, edge=2.4, swell=2.6, chew=[(*q([(-6, 47)])[0], 8)]); s.pack(q(soften([(48, 46), (70, 34), (70, 84), (48, 72)], 1)), 13, edge=2.4, swell=2, wet=.45); s.pack(q(rr(69, 31, 80, 87, 3)), 15); s.stone(q(rr(6, 55, 24, 63, 4)), RED, 15, 2, .4)
    for y, a, l in ((59, 0, 24), (36, -24, 21), (82, 24, 21)): s.stone(q(turned(rr(89, y - 4.4, 89 + l, y + 4.4, 4), a, (89, y))), WHITE, 9, 3, .4)


def compass(s):
    s.pack(rr(51, -10, 67, 16, 7), 8, wet=1, holes=[disc(59, -2, 3.4)]); s.pack(disc(59, 60, 48), 11, edge=3, holes=[disc(59, 60, 35.5)], chew=[(26, 24, 9)])
    for i in range(4): s.pack(turned(rr(56.6, 22, 61.4, 36, .8), i * 90, (59, 60)), 9, wet=1)
    q = lambda p: turned(p, 40, (59, 60)); s.paper(q([(59, 2), (71, 60), (47, 60)]), RED, 16, (59, 0, 0, 60, .5)); s.glass(q([(47, 60), (71, 60), (59, 118)]), SEA, 14, 3, .5); s.stone(disc(59, 60, 5), WHITE, 18, 2, .4)


def scanner(s):
    for i in range(4): s.pack(turned(soften([(2, 2), (34, 2), (34, 13), (13, 13), (13, 34), (2, 34)], 1), i * 90, (59, 59)), 11, edge=2.6, chew=[(114, 6, 8)] if i == 1 else ())
    for x, w in ((24, 8), (37, 5), (47, 11), (63, 5), (73, 9), (87, 7)): s.pack(rr(x, 24, x + w, 94, .8), 9, wet=1, edge=1.6)
    s.stone(rr(-4, 54.5, 122, 63.5, 4), RED, 14, 3, .5)


def passwords(s):
    q = lambda p: turned(p, -45, (59, 59)); s.pack(q(joined([(48, 52), (118, 52), (124, 59), (118, 66), (112, 66), (112, 82), (101, 82), (101, 66), (93, 66), (93, 77), (82, 77), (82, 66), (48, 66)])), 11, edge=2.6); s.pack(q(disc(24, 59, 31)), 12, edge=3, swell=2, chew=[(*q([(-4, 68)])[0], 9)]); s.carve(q(disc(24, 59, 19)), 6); s.glass(q(disc(24, 59, 16.5)), GREEN, 11, 5, .7); s.line(q([(60, 59), (112, 59)]), 2.6, 1.6)


def security(s):
    s.pack("M24 60L24 34C24 -12 94 -12 94 34L94 60L80 60L80 36C80 8 38 8 38 36L38 60Z", 8, wet=1, edge=3, swell=3); slab(s, 8, 48, 110, 113, 8, 13, edge=3, swell=2, chew=[(109, 50, 13)]); s.carve(disc(59, 80, 21), 4); s.glass(disc(59, 80, 18.5), SEA, 13, 3, .6); s.pack(joined(arc(59, 75, 7.5, 130, 410), [(65, 92), (53, 92)]), 12, low=10, wet=1, edge=.8); s.skirt(0, 118, 116, 7, 14, 24)


def assistant(s):
    s.pack(rr(55.5, 8, 62.5, 30, 1), 7, wet=1); s.stone(disc(59, 4, 8.5), RED, 9, 4, .6)
    for x in (-4, 108): s.pack(rr(x, 50, x + 14, 78, 4), 8, wet=1)
    slab(s, 6, 24, 112, 104, 14, 13, edge=3.2, swell=2, chew=[(109, 28, 13)]); s.carve(soften(rr(18, 38, 100, 74, 13), 1), 4)
    for x in (39, 79): s.glass(disc(x, 56, 12), SEA, 14, 5, .8)
    for x in (40, 52, 64, 76): s.line([(x + 1, 84), (x + 1, 94)], 5, 2.6, 1)
    s.skirt(-2, 78, 109, 10, 14, 25)


def search(s):
    s.pack(drawn([(76, 76), (112, 112)], 14, 19), 12, wet=1, swell=4); s.pack(disc(46, 46, 46), 13, edge=3, swell=2, chew=[(12, 14, 9)], holes=[joined(arc(46, 46, 35, -32, 122), arc(46, 46, 30.6, 122, -32)), joined(arc(46, 46, 35, 148, 302), arc(46, 46, 30.6, 302, 148))]); s.glass(disc(46, 46, 30), SEA, 10, 5, .8)


def downloads(s):
    s.pack(soften("M2 76L18 76L18 97L100 97L100 76L116 76L116 105C116 110 113 113 108 113L10 113C5 113 2 110 2 105Z", 1.4), 11, edge=3, chew=[(3, 77, 10)]); s.pack(soften([(47, -2), (71, -2), (71, 42), (47, 42)], 1.2), 10, edge=2.6, swell=2); s.paper([(24, 40), (94, 40), (59, 84)], RED, 12, (24, 40, 50, 36, 1.2))


def cloud(s):
    s.glass(puffy([(64, 36, 22), (96, 50, 19)], (50, 48, 96, 69)), SEA, 7, 6, .6); s.pack(puffy([(20, 85, 20), (50, 61, 29), (87, 81, 24)], (20, 80, 87, 105)), 15, low=6, edge=3.4, swell=9, wide=18, lump=.8, chew=[(4, 72, 8)])


def home(s):
    s.pack(rr(80, 6, 95, 44, 1), 7, wet=1); s.stone(rr(86, -8, 88.6, 10, .8), "#8A6238", 8, 1, 0); s.paper("M88.6 -8C97 -12 104 -4 116 -8C112 -2 112 2 116 8C104 12 97 4 88.6 8Z", RED, 9, (88, -14, 12, 20, 1.1)); s.pack(soften(rr(16, 48, 102, 112, 2), .8), 9); s.pack(soften([(59, 2), (118, 56), (109, 66), (59, 21), (9, 66), (0, 56)], 1), 14, edge=2.6, chew=[(4, 60, 9)]); s.pack([(59, 21), (100, 58), (100, 62), (18, 62), (18, 58)], 9)
    s.carve(joined([(30, 113), (30, 84)], arc(41, 84, 11, 180, 360), [(52, 113)]), 5); s.carve(rr(66, 70, 90, 92, 1.5), 4); s.pack(rr(76.5, 69, 79.5, 93, .5), 9); s.pack(rr(65, 79.5, 91, 82.5, .5), 9); s.skirt(56, 118, 114, 9, 11, 26)


def people(s):
    person(s, 21, 43, 13.5, SEA, 24, 106, 7, wet=1); person(s, 97, 43, 13.5, GREEN, 24, 106, 7, wet=1); person(s, 59, 26, 17.5, WHITE, 32, 113, 13, chew=[(92, 112, 11)])
    s.skirt(-4, 122, 117, 7, 15, 25)


def plants(s):
    for a, l, x in ((-68, 46, 57), (68, 46, 61), (-36, 58, 58), (36, 58, 60), (0, 66, 59)):
        p = "M0 0C-16 -.35 -15 -.75 0 -1C15 -.75 16 -.35 0 0Z"; q = path(p) * np.array([1, l]) + np.array([x, 70]); s.glass(turned(q, a, (x, 70)), GREEN, 8 + 3 * (a == 0), 4, .5); s.carve(drawn([tuple(v) for v in turned([(x, 64), (x, 70 - l * .84)], a, (x, 70))], 1.6, .8), 1, 0)
    s.pack(soften([(24, 74), (94, 74), (86, 113), (32, 113)], 1.2), 13, edge=3, swell=3, wide=16); s.pack(rr(18, 64, 100, 78, 3), 15, edge=2.6, chew=[(98, 65, 9)]); s.skirt(12, 106, 116, 8, 14, 27)


def sleep(s):
    s.pack(soften(joined(arc(48, 62, 50, 24, 269.5), arc(74, 45, 41, 231, 62)), 1.2), 11, edge=3, swell=6, wide=14, chew=[(6, 34, 9)])
    for x, y, r in ((18, 62, 6), (34, 90, 7.5), (27, 40, 4)): s.carve(disc(x, y, r), 2.6)
    for x, y, z in ((66, 38, 1.), (97, 2, .74)): s.glass(soften(np.array([(0, 0), (30, 0), (30, 9), (14, 26), (30, 26), (30, 35), (0, 35), (0, 26), (16, 9), (0, 9)]) * z + np.array([x, y]), .6), SEA, 11, 2, .4)


def calm(s):
    s.skirt(-2, 120, 115, 6, 9, 28); s.pack(soften("M4 92C4 78 26 72 60 72C96 72 114 80 114 92C114 106 92 112 58 112C24 112 4 106 4 92Z", 1), 9, low=6, edge=2.6, swell=6, wide=30); s.pack(soften("M18 58C18 46 36 42 58 42C84 42 98 48 98 60C98 72 82 76 58 75C32 75 18 70 18 58Z", 1), 10, low=7, edge=2.6, swell=5, wide=30, wet=.5); s.pack(soften("M34 31C34 21 46 18 60 18C76 18 84 23 84 32C84 42 74 46 58 45C42 45 34 40 34 31Z", 1), 11, low=8, edge=2.6, swell=5, wide=30, chew=[(82, 24, 7)]); s.shell(59, 8, 13, 17)


def sports(s):
    q = lambda p: turned(p, -40, (50, 50)); g = lambda x, y: ((x - 50) / 31) ** 2 + ((y - 40) / 39) ** 2 < 1; h = []
    for i in range(-3, 4):
        for j in range(-4, 5):
            x, y = 50 + i * 10, 40 + j * 10; c = [(x - 3.7, y - 3.7), (x + 3.7, y - 3.7), (x + 3.7, y + 3.7), (x - 3.7, y + 3.7)]
            if sum(g(*v) for v in c) >= 3: h.append(q(c))
    s.pack(q(disc(50, 40, 35, 44)), 8, holes=h, edge=1.6); s.pack(q(disc(50, 40, 40, 49)), 10.5, holes=[q(disc(50, 40, 32, 41))], edge=3, chew=[(*q([(86, 20)])[0], 8)]); s.pack(q(soften([(36, 84), (64, 84), (56, 101), (44, 101)], 1)), 12); s.pack(q(rr(43.5, 98, 56.5, 136, 5)), 14, wet=.5, swell=2); s.stone(disc(24, 100, 16), WHITE, 9, 9, .35); s.carve(drawn(arc(8, 92, 18, -20, 66), 1.8, 1.8), 1.2, 0)


def work(s):
    s.pack(rr(36, 4, 82, 44, 6), 7, holes=[rr(45, 13, 73, 44, 3)], wet=1); slab(s, 0, 24, 118, 108, 8, 11, edge=3, swell=2, chew=[(2, 27, 14)]); s.pack(soften("M3 28L115 28L115 58C100 68 80 70 59 70C38 70 18 68 3 58Z", 1), 15, edge=2); s.carve(soften(rr(46, 57, 72, 82, 3), .8), 3); s.glass(soften(rr(48.5, 59.5, 69.5, 79.5, 3), .8), GREEN, 17, 3, .6); s.skirt(0, 118, 113, 9, 13, 29)


def gifts(s):
    slab(s, 10, 50, 108, 113, 3, 9); slab(s, 3, 32, 115, 54, 3, 13, chew=[(114, 33, 10)]); s.paper(rr(49, 31, 69, 113.5, .3), RED, 15, (49, 30, 90, 46, .8))
    for m in (-1, 1): f = lambda p: np.array([59, 0]) + path(p) * np.array([m, 1.]); s.paper(f("M0 30C8 0 26 -10 38 0C50 14 30 30 0 34Z"), RED, 16, (59, 20, 60, 24, 1.4)); s.carve(f("M10 24C16 10 26 2 32 7C38 14 26 22 10 24Z"), 4, 0)
    s.stone(soften(rr(50, 21, 68, 38, 5), 1), RED, 19, 3, .1); s.skirt(0, 118, 116, 7, 11, 30)


def tasks(s):
    s.pack(disc(54, 64, 50), 11, edge=3, holes=[disc(54, 64, 36.5)], chew=[(14, 34, 10)]); s.glass(soften([(14, 60), (26, 47), (48, 68), (104, 4), (119, 17), (49, 98)], 1.6), GREEN, 14, 5, .6)


def meetings(s):
    s.pack(soften("M34 -4L84 -4C92 -4 98 2 98 10L98 32C98 40 92 46 84 46L68 46L59 60L50 46L34 46C26 46 20 40 20 32L20 10C20 2 26 -4 34 -4Z", 1.4), 11, edge=2.8, chew=[(96, 0, 10)])
    for y, x in ((14, 84), (28, 66)): s.line([(34, y), (x, y)], 6, 3, 1)
    person(s, 24, 68, 14, SEA, 25, 114, 9); person(s, 94, 68, 14, GREEN, 25, 114, 9, wet=1)


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Sand(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Built of Sand", has=JOBS, draw=draw, halo=.95)
