"""Mended in Gold: things of thin porcelain under one deep glaze, broken once and joined again with lacquer and gold, after the Japanese craft of kintsugi. Drawn with porcelain.py. Needs numpy and Pillow."""
from porcelain import *
from scratched import ORDER


def phone(s):
    q = lambda p: (turned(p, -135, (59, 49)) - 59) * .93 + 59; s.ware(q(drawn("M19 54C20 34 36 28 59 28C82 28 98 34 99 54", 25, 22, 25)), INK, 40); s.seam(q("M43 10L49 20L51 31L47 44")); s.seam(q("M70 14L78 26L90 31L96 42L104 62"))
    for x in (19, 99): s.bare(q(rr(x - 15, 69, x + 15, 77, 3)), 3); s.ware(q(soften(rr(x - 18, 50, x + 18, 72, 8), 1)), INK, 9, gloss=.6)


def messages(s):
    s.ware(soften("M56 6L98 6C108 6 114 12 114 22L114 48C114 58 108 64 100 65L102 82L84 65L56 65C46 65 40 58 40 48L40 22C40 12 46 6 56 6Z", 1), MILK, 9, gloss=.6); s.seam("M76 4L80 16L92 26L98 40L114 52")
    s.ware(soften("M20 34L74 34C84 34 90 40 90 50L90 80C90 90 84 96 74 96L38 96L18 114L20 96C10 96 4 90 4 80L4 50C4 40 10 34 20 34Z", 1), CELADON, 9); s.seam("M1 74L18 79L36 80L46 98")
    for x in (26, 47, 68): s.ware(disc(x, 61, 6), MILK, 8, uneven=.1, cast=.4, gloss=.5)


def mail(s):
    s.ware(soften(rr(3, 20, 115, 98, 11), 1), MILK, 7); s.seam("M1 58L16 64L30 78L52 82L68 90L72 100"); s.ware(soften("M6 24C9 19 14 18 20 18L98 18C104 18 109 19 112 24C100 42 82 58 66 68C62 71 56 71 52 68C36 58 18 42 6 24Z", 1), MILK, 5, uneven=.2, cast=.65, gloss=.3); s.ware(disc(59, 66, 12), KAKI, 9, uneven=.3, cast=.5)


def camera(s):
    s.ware(soften("M40 32C42 16 46 9 54 9L66 9C74 9 78 16 80 32Z", 1), DARK, 8, gloss=.5); s.ware(rr(14, 18, 32, 32, 4), DARK, 5, gloss=.4); s.ware(soften(rr(3, 26, 115, 104, 15), 1), DARK, 9, foot=5, gloss=.8); s.seam("M88 22L90 36L102 48L118 54"); s.chip([(-2, 82), (5, 81), (12, 86), (16, 94), (22, 100), (23, 110), (-2, 110)])
    c = (59, 66); s.ware(disc(*c, 31), DARK, 8, holes=[disc(*c, 20)], gloss=.5); s.ware(disc(*c, 21), INK, 18, uneven=.1)


def photos(s):
    s.ware(rr(17, 21, 101, 97, 5), MILK, 3, uneven=0, cast=0, thin=0, gloss=.3); s.ware("M17 97L17 82C32 62 40 56 48 62C58 70 64 80 72 82C80 74 88 70 101 79L101 97Z", MOSS, 4, uneven=.2, cast=.35, gloss=.3); s.ware(disc(77, 44, 9), KAKI, 6, uneven=.2, cast=.35, gloss=.5)
    s.ware(soften(rr(3, 7, 115, 111, 11), 1), MOSS, 6, holes=[rr(22, 26, 96, 92, 2.5)], foot=4.5, grooves=[(joined(rr(17, 21, 101, 97, 4), rr(17, 21, 101, 97, 4)[:1]), .8, .5)]); s.seam("M1 40L10 36L16 40L26 38"); s.seam("M84 88L80 98L88 106L86 114"); s.chip([(98, 3), (99, 11), (106, 15), (109, 22), (120, 24), (120, 3)])


def calendar(s):
    s.ware(soften(rr(5, 14, 113, 112, 13), 1), KAKI, 7, foot=5); s.seam("M56 11L62 24L76 32L92 38L97 54L94 72L100 88L98 98L104 114")
    for x in (34, 84): s.ware(rr(x - 5, 3, x + 5, 27, 5), MILK, 8, uneven=.1, cast=.45, gloss=.5)
    s.ware(bar([(37, 50), (78, 50), (56, 96)], 11), MILK, 7, uneven=.2, cast=.5, gloss=.5)


def music(s):
    s.ware(drawn("M52 92L52 10", 9, 9), PLUM, 12, gloss=.3); s.ware("M48 6C52 3 56 4 58 8C64 26 98 30 102 56C104 70 98 80 90 88C94 70 88 58 74 50C64 45 54 42 50 34Z", PLUM, 8, gloss=.6); s.seam("M82 24L78 38L70 52"); s.ware(turned(disc(33, 92, 27, 20), -20, (33, 92)), PLUM, 30); s.seam("M20 72L28 88L20 110", "M28 88L44 92L62 86")


def browser(s):
    c = (54, 50); s.bare(rr(30, 106, 80, 113, 3), 3); s.ware("M46 92L64 92L70 102C78 104 86 106 86 110L24 110C24 106 32 104 40 102Z", INK, 9, gloss=.4); s.ware(drawn(arc(*c, 53, -58, 112), 6, 7, 6), INK, gloss=.4); s.ware(disc(*c, 43), INK, uneven=.15, gloss=.9)
    for l in ("M17 38C18 23 31 12 47 11C54 14 50 22 41 24C33 26 35 34 30 41C27 47 18 47 17 38Z", "M36 58C46 53 58 58 58 67C54 76 50 84 44 87C38 80 34 68 36 58Z", "M72 28C80 24 88 32 91 44C90 56 84 60 77 54C70 46 66 36 72 28Z"): s.ware(l, MILK, 2.2, uneven=.4, cast=.4, keep=True, gloss=0)
    s.glint(); s.seam("M53 5L62 17L63 32L70 46L68 60L71 72L64 84L60 95")


def weather(s):
    c = (46, 44); ray = [[polar(c, 33, a - 12), polar(c, 46, a - 2.5), polar(c, 46, a + 2.5), polar(c, 33, a + 12)] for a in range(-180, 180, 36)]; s.ware(soften(np.concatenate(ray), 1.1), KAKI, 7, grooves=[(joined(disc(*c, 29.5), disc(*c, 29.5)[:1]), 1.4, 1.2)]); s.chip([polar(c, 35, -53), polar(c, 38, -42), polar(c, 36, -28), polar(c, 50, -26), polar(c, 52, -52)]); s.seam("M12 38L25 37L35 28L46 30L56 18L58 8")
    s.ware("M34 111C6 111 4 78 30 76C34 50 72 46 80 70C104 62 124 92 104 107C100 110 96 111 90 111Z", MILK, 15, gloss=.6); s.seam("M88 66L84 80L92 92L88 114")


def settings(s):
    c = (59, 59); s.ware(soften(gear(*c, 57, 8, 14), 1.9), CELADON, 7, holes=[disc(*c, 17)], grooves=[(joined(disc(*c, 28), disc(*c, 28)[:1]), 1.3, .9)]); s.seam("M46 47L38 36L40 24L34 12"); s.chip([(88, 100), (90, 91), (96, 88), (100, 80), (114, 84), (112, 112), (90, 112)])


def health(s):
    s.ware("M59 110C40 94 4 70 4 38C4 18 18 7 33 7C46 7 54 14 59 24C64 14 72 7 85 7C100 7 114 18 114 38C114 70 78 94 59 110Z", KAKI, 14); s.seam("M92 4L94 20L104 30L119 34", w=2.8); s.ware(bar([(17, 58), (38, 58), (48, 36), (63, 80), (73, 58), (101, 58)], 7.2), MILK, 7, uneven=.1, cast=.5, gloss=.4)


def coffee(s):
    for x, e in ((38, 1), (58, -1)): s.ware(drawn(f"M{x} 25C{x - 9 * e} 18 {x + 8 * e} 11 {x - e} 3", 4, 6, 3), MILK, uneven=0, cast=0, gloss=.4)
    s.ware(drawn("M82 54C104 44 116 56 108 72C102 84 90 88 76 88", 10, 10, 10), MOSS, gloss=.5); s.bare(rr(30, 104, 68, 113, 3), 4); s.ware("M6 40L92 40C93 70 86 96 66 107L32 107C12 96 5 70 6 40Z", MOSS, 60); s.seam("M66 38L70 56L62 74L68 92L60 110", "M62 74L50 82L36 86L25 92L15 93"); s.ware(disc(49, 40, 44, 11), MOSS, 3, uneven=.25, cast=.25, thin=1.08, gloss=.4); s.pool(disc(49, 40.5, 38, 7.6), "#1A0C08", "#7A4220"); s.now[:] = s.U; s.chip([(57, 48.6), (61, 54), (67, 55.6), (72, 53), (77, 46.4), (67, 48.)], w=1.6)


def pets(s):
    s.ware(drawn("M84 104C104 108 114 90 106 74C101 64 92 66 92 74", 13, 13, 11, 8), DARK, gloss=.4); s.ware("M50 48C76 48 92 82 90 114L14 114C10 82 26 48 50 48Z", DARK, 30, foot=4, gloss=.6); s.seam("M64 58L72 69L74 82L80 94L76 105L77 116"); s.ware("M18 40C16 26 17 12 20 3C28 6 36 11 40 16C46 14 56 14 62 16C66 11 74 6 82 3C85 12 86 26 84 40C84 56 70 66 51 66C32 66 18 56 18 40Z", DARK, 28); s.seam("M88 24L74 26L66 12", w=2.8)
    for x in (37, 65): s.ware(disc(x, 39, 5, 6), CELADON, uneven=.05, cast=0); s.pool(disc(x + .4, 39.4, 1.9, 4.2), "#0A0606", "#0A0606", glint=0)
    s.ware([(47, 49), (55, 49), (51, 53.5)], KAKI, uneven=.1, cast=0, gloss=0)


def maps(s):
    s.part(disc(59, 100, 45, 11), CELADON, 8, foot=4); s.ware("M59 102C46 78 23 64 23 39C23 18 39 4 59 4C79 4 95 18 95 39C95 64 72 78 59 102Z", KAKI, 20); s.seam("M21 50L34 55L42 68L56 74L64 90L76 92"); s.part(disc(59, 39, 14), MILK, 7, uneven=.2, cast=.5)


def clock(s):
    for x in (20, 78): s.bare(rr(x, 100, x + 20, 112, 4), 4)
    s.ware(soften("M12 105L12 56C12 26 33 6 59 6C85 6 106 26 106 56L106 105Z", 2), CELADON, 12); s.seam("M10 80L20 86L24 96L34 108"); s.chip([(88, 110), (90, 99), (97, 95), (100, 87), (111, 83), (111, 110)]); s.part(disc(59, 55, 33), MILK, 5, uneven=.2, cast=.4)
    s.part(bar([(59, 56), (59, 34)], 6), INK, 6, uneven=.1, cast=.35); s.part(bar([(59, 56), (75, 65)], 6), INK, 6, uneven=.1, cast=.35); s.part(disc(59, 56, 5), KAKI, 6, uneven=.1, cast=.2)


def video(s):
    for x, y, r in ((27, 27, 23), (72, 25, 21)): s.part(disc(x, y, r), MILK, 7, holes=[disc(*polar((x, y), r * .55, a), r * .24) for a in (-90, 30, 150)])
    s.part(soften([(76, 66), (113, 50), (113, 102), (76, 86)], 1.5), KAKI, 8); s.ware(soften(rr(4, 46, 84, 108, 9), 1), INK, 9, foot=4.5); s.seam("M2 82L16 77L28 86L44 80L58 91L70 88L78 110")


def files(s):
    s.part(soften("M6 24C6 18 10 15 15 15L44 15L54 26L102 26C108 26 112 30 112 36L112 96L6 96Z", 1.2), MOSS, 7); s.part(rr(15, 25, 100, 76, 3), MILK, 4, uneven=.2, cast=.4); s.ware(soften(rr(3, 43, 115, 105, 9), 1), MOSS, 8, foot=4.5); s.seam("M1 72L16 68L28 78L46 76L58 88L74 90L80 107")


def store(s):
    s.ware(rr(12, 44, 106, 111, 4), MILK, 7, foot=4.5, gloss=.5); s.seam("M56 50L58 66L52 80L58 94L54 114"); s.part(rr(20, 64, 48, 90, 3), INK, 5, cast=.5); s.part(rr(66, 62, 92, 111, 3), MOSS, 5, cast=.5)
    for i in range(5): a, b, c, d = 12 + 18.8 * i, 12 + 18.8 * (i + 1), 3 + 22.4 * i, 3 + 22.4 * (i + 1); s.ware(joined([(a, 7), (b, 7), (d, 42)], arc((c + d) / 2, 42, 11.2, 0, 180), [(c, 42)]), (KAKI, MILK)[i % 2], 7, gloss=1 if i == 0 else .4, cast=.35)


def notes(s):
    s.ware(soften(rr(10, 4, 92, 113, 9), 1), MILK, 8, foot=4.5); s.chip([(4, -2), (30, -2), (27, 8), (18, 11), (16, 19), (4, 24)])
    for y, x in ((34, 76), (54, 76), (74, 52)): s.part(bar([(28, y), (x, y)], 7.5), INK, 6, uneven=.1, cast=.35, thin=.35, gloss=.15)
    q = lambda p: turned(path(p), 32, (0, 0)) + (89, 72); s.part(q([(-7, 22), (7, 22), (1.4, 37), (-1.4, 37)]), DARK, 6); s.ware(q(rr(-7.5, -38, 7.5, 23, 4)), KAKI, 9, gloss=.6)


def calculator(s):
    s.ware(soften(rr(15, 3, 103, 113, 12), 1), DARK, 9, foot=4.5); s.seam("M13 74L23 80L23 95L33 101L38 115"); s.part(rr(26, 14, 92, 38, 4), CELADON, 5, cast=.5)
    for i in range(9): s.part(disc(37 + 22 * (i % 3), 54 + 18.5 * (i // 3), 7.4), KAKI if i == 8 else MILK, 7, uneven=.15, cast=.45)


def games(s):
    s.ware(soften("M34 28L84 28C104 28 112 54 115 80C117 100 103 106 93 95L80 81L38 81L25 95C15 106 1 100 3 80C6 54 14 28 34 28Z", 1.5), PLUM, 13); s.seam("M64 25L58 38L62 52L55 66L60 84"); s.seam("M92 98L98 86L108 84L118 72")
    s.part(soften([(29, 42), (39, 42), (39, 50), (47, 50), (47, 60), (39, 60), (39, 68), (29, 68), (29, 60), (21, 60), (21, 50), (29, 50)], .6), MILK, 7, uneven=.1, cast=.5); s.part(disc(78, 62, 7), KAKI, 7, uneven=.1); s.part(disc(92, 47, 7), MILK, 7, uneven=.1)


def contacts(s):
    s.ware(soften(rr(9, 5, 109, 113, 13), 1), INK, 9, foot=4.5); s.seam("M111 58L101 65L102 80L96 90L99 101L88 115"); s.part("M27 95C27 76 41 68 59 68C77 68 91 76 91 95Z", MILK, 9, cast=.5); s.part(disc(59, 45, 18), MILK, 10, uneven=.2, cast=.5)


def wallet(s):
    s.ware("M20 38C8 56 3 72 6 88C10 106 26 111 59 111C92 111 108 106 112 88C115 72 110 56 98 38Z", DARK, 34, foot=4); s.seam("M36 42L30 58L40 72L34 88L44 100L42 114"); s.seam("M114 78L98 82L88 94L90 113"); s.part(rr(17, 30, 101, 45, 7), KAKI, 9); s.part(disc(50, 23, 9), KAKI, 9); s.part(disc(68, 23, 9), KAKI, 9)


def bank(s):
    for i in range(4):
        x = 15 + 25 * i; s.part(rr(x, 44, x + 14, 94, 2), MILK, 16, cast=.3)
        if i == 2: s.seam(f"M{x - 2} 60L{x + 5} 67L{x + 10} 64L{x + 16} 72")
    s.part(rr(9, 36, 109, 46, 2.5), MILK, 6); s.ware(soften([(59, 3), (113, 37), (5, 37)], 1.8), INK, 8); s.seam("M84 14L78 24L84 40"); s.part(disc(59, 25, 6), MILK, 6, uneven=.1); s.part(rr(8, 90, 110, 101, 2.5), MILK, 6); s.part(rr(3, 100, 115, 112, 2.5), INK, 6, foot=4.5)


def shopping(s):
    s.part(drawn("M38 46C36 -4 82 -4 80 46", 8, 8, 8), DARK); s.ware(soften("M15 36L103 36L111 111L7 111Z", 1.6), CELADON, 11, foot=4.5); s.seam("M34 33L40 50L34 66L42 82L36 114", "M34 66L22 72L8 70")


def food(s):
    s.ware("M59 28C90 20 115 38 114 67C113 95 90 112 59 112C28 112 5 95 4 67C3 38 28 20 59 28Z", KAKI, 44); s.seam("M88 24L84 40L94 54L90 72L98 86L92 106"); s.part(bar([(59, 30), (63, 10)], 8), DARK, 9)
    for a, z in ((0, 1), (-52, .8)):
        for m in (-1, 1): s.part([(59 + m * (x - 59), y) for x, y in turned((path("M59 33C50 20 32 16 18 26C30 42 48 44 59 33Z") - (59, 33)) * z + (59, 33), a, (59, 33))], MOSS, 7, cast=.5)


def flights(s):
    q = lambda p: (turned(path(p), 42, (59, 59)) - 59) * .98 + 59
    for m in (-1, 1): f = lambda p: q([(59 + m * x, y) for x, y in p]); s.part(f([(0, 92), (0, 105), (24, 114), (24, 107)]), INK, 7); s.part(f([(0, 40), (0, 64), (54, 84), (54, 75)]), INK, 8); s.seam(q("M22 50L30 60L26 68L30 80")) if m < 0 else None
    s.ware(q(drawn("M59 2L59 116", 7, 17, 17, 15, 5)), MILK, 12); s.part(q("M52 20C54 14 64 14 66 20L64 26L54 26Z"), INK, 5, cast=.2)


def travel(s):
    s.part(bar([(41, 36), (41, 14), (77, 14), (77, 36)], 9), DARK, 9); s.ware(soften(rr(4, 29, 114, 109, 12), 1), MOSS, 9, foot=4.5); s.chip([(97, 114), (99, 103), (106, 98), (108, 90), (119, 86), (119, 114)]); s.seam("M2 62L14 58L28 48L44 54L58 46L72 50L84 42L90 26")
    for x in (24, 82): s.part(rr(x, 28, x + 13, 110, 2), DARK, 5, cast=.4); s.part(rr(x - 1.5, 58, x + 14.5, 74, 3), MILK, 6)


def car(s):
    s.ware(soften("M5 82C4 66 12 60 26 57L38 36C41 30 46 28 54 28L74 28C82 28 86 32 90 38L100 57C110 59 115 66 114 82C114 90 110 93 104 93L14 93C8 93 5 90 5 82Z", 1), CELADON, 14); s.seam("M97 48L90 60L98 70L108 70L117 76")
    for l in ("M36 57L46 40C48 36 50 35 54 35L61 35L61 57Z", "M68 35L74 35C79 35 81 37 83 41L92 57L68 57Z"): s.part(l, MILK, 4, cast=.35)
    s.part(disc(9, 72, 5), KAKI, 7, uneven=.1)
    for x in (32, 88): s.part(disc(x, 92, 16), DARK, 10); s.part(disc(x, 92, 6.5), MILK, 7, uneven=.1)


def train(s):
    s.part(soften([(82, 50), (80, 24), (102, 24), (100, 50)], 1), DARK, 10); s.part(disc(87, 13, 7), MILK, 12, uneven=.2); s.part(disc(105, 8, 5), MILK, 12, uneven=.2)
    s.ware(rr(36, 42, 110, 84, 14), INK, 34); s.seam("M66 40L72 52L66 64L72 74L68 88"); s.part(rr(8, 24, 48, 88, 4), KAKI, 8); s.part(rr(3, 15, 54, 27, 5), DARK, 7); s.part(rr(17, 36, 39, 57, 3), MILK, 5); s.part(rr(5, 82, 113, 92, 3), DARK, 6)
    for x in (24, 57, 90): s.part(disc(x, 98, 13), DARK, 9); s.part(disc(x, 98, 5), KAKI, 7, uneven=.1)


def fitness(s):
    q = lambda p: turned(path(p), -32, (59, 59)); s.part(q(rr(1, 53, 117, 65, 5)), MILK, 20); s.seam(q("M52 51L57 58L54 63L60 68"))
    for x, y, z in ((9, 34, .5), (97, 34, .5), (23, 21, 1), (81, 21, 1)): s.ware(q(rr(x, y, x + 14, 118 - y, 5)), DARK, 9, gloss=1 if x == 23 else .4); s.seam(q("M79 74L87 80L97 76")) if x == 81 else None


def news(s):
    s.part(soften(rr(30, 20, 114, 110, 6), 1), MILK, 6); s.ware(soften(rr(4, 6, 98, 112, 7), 1), MILK, 7, foot=4.5); s.chip([(74, 116), (77, 105), (86, 102), (89, 92), (101, 88), (101, 116)]); s.part(bar([(18, 24), (84, 24)], 9), INK, 6, uneven=.1, cast=.35, thin=.35, gloss=.15); s.part(rr(14, 40, 48, 72, 3), KAKI, 6, cast=.4)
    for x, y, z in ((58, 45, 84), (58, 56, 84), (58, 67, 84), (18, 84, 76)): s.part(bar([(x, y), (z, y)], 6), INK, 5, uneven=.1, cast=.3, thin=.35, gloss=.15)


def books(s):
    q = lambda p: turned(path(p), -15, (94, 112)); s.part(rr(5, 22, 34, 112, 4), INK, 14, foot=4); s.seam("M20 20L16 36L24 50L18 64L4 70"); s.ware(rr(35, 6, 64, 112, 4), KAKI, 14, foot=4); s.seam("M33 78L44 84L54 80L66 88"); s.part(q(rr(80, 20, 107, 112, 4)), MOSS, 14); s.seam(q("M78 44L90 48L98 42L109 46"))
    for a, y in ((6, 36), (6, 94)): s.part(rr(a, y, a + 27, y + 6, 1), MILK, 4, cast=.3)
    s.part(rr(36, 24, 63, 42, 1), MILK, 4, cast=.3); s.part(q(rr(81, 78, 106, 86, 1)), MILK, 4, cast=.3)


def recorder(s):
    s.bare(rr(36, 104, 82, 113, 3), 4); s.part(bar([(59, 78), (59, 104)], 10), DARK, 14); s.part(rr(30, 95, 88, 108, 6), DARK, 9); s.part(drawn(arc(59, 44, 36, 0, 180), 8, 9, 8), DARK); s.ware(rr(36, 3, 82, 72, 23), PLUM, 44); s.seam("M34 28L46 32L56 42L70 42L84 52")
    for y in (56, 63): s.part(bar([(44, y), (74, y)], 3.6), MILK, 5, uneven=.1, cast=.3)


def podcasts(s):
    s.ware(drawn(arc(59, 60, 47, 176, 364), 11, 12, 11), INK, 40); s.seam("M66 5L62 13L68 22")
    for m in (-1, 1): f = lambda a, b, r, y0, y1: rr(min(59 + m * a, 59 + m * b), y0, max(59 + m * a, 59 + m * b), y1, r); s.part(f(22, 38, 6, 59, 107), MILK, 12); s.part(f(33, 56, 10, 54, 112), INK, 14, gloss=.6); s.seam("M1 74L12 80L18 92L28 96") if m < 0 else None


def radio(s):
    s.part(bar([(84, 42), (106, 8)], 5), DARK, 9); s.part(disc(106, 8, 5), KAKI, 9, uneven=.1); s.ware(soften(rr(4, 36, 114, 108, 11), 1), KAKI, 9, foot=4.5); s.chip([(-1, 31), (26, 31), (24, 41), (15, 44), (13, 54), (-1, 59)]); s.part(disc(39, 74, 22), MILK, 7, cast=.5); s.part(disc(39, 74, 8), DARK, 8, uneven=.1)
    for y in (56, 70, 84): s.part(bar([(74, y), (101, y)], 6), MILK, 6, uneven=.1, cast=.4)


def tv(s):
    for m in (-1, 1): s.part(bar([(59, 34), (59 + m * 27, 7)], 6), DARK, 9)
    for x in (20, 84): s.bare(rr(x, 100, x + 14, 112, 3), 5)
    s.ware(soften(rr(4, 28, 114, 106, 13), 1), DARK, 10, gloss=.5); s.seam("M116 82L102 86L92 95L82 94L76 109"); s.ware(soften(rr(14, 38, 84, 90, 13), 1.5), CELADON, 14, cast=.4); s.part(disc(99, 50, 7), MILK, 8, uneven=.1); s.part(disc(99, 69, 7), KAKI, 8, uneven=.1)


def translate(s):
    s.ware(soften(rr(3, 3, 72, 72, 9), 1), INK, 8); s.seam("M50 1L54 12L66 18L74 30"); s.part(bar([(15, 54), (31, 17), (47, 54)], 7.5), MILK, 7, uneven=.1); s.part(bar([(22, 42), (40, 42)], 6), MILK, 6, uneven=.1, cast=.25)
    s.part(soften(rr(47, 45, 115, 114, 9), 1), KAKI, 8, cast=.6); s.seam("M45 84L55 90L56 104L64 116")
    for l in ([(82, 54), (82, 60)], [(62, 67), (102, 67)], [(94, 67), (86, 84), (63, 104)], [(70, 67), (79, 85), (101, 104)]): s.part(bar(l, 6), MILK, 6, uneven=.1, cast=.35)


def school(s):
    s.ware(soften("M43 8L75 8L75 42L108 94C114 104 108 112 98 112L20 112C10 112 4 104 10 94L43 42Z", 1.5), CELADON, 18, foot=4); s.seam("M41 26L52 33L62 28L77 36"); s.part(soften("M32 70C44 65 54 76 68 71C75 68 80 67 86 70L102 95C106 102 103 105 97 105L21 105C15 105 12 102 16 95Z", 1), PLUM, 7, cast=.25); s.part(disc(50, 88, 5.5), MILK, 7, uneven=.1); s.part(disc(68, 94, 4), MILK, 7, uneven=.1); s.part(disc(70, 82, 3), MILK, 7, uneven=.1); s.part(rr(36, 3, 82, 15, 6), CELADON, 9); s.chip([(62, -1), (65, 7), (72, 10), (75, 18), (86, 18), (86, -1)])


def drawing(s):
    s.ware("M59 10C93 8 115 30 114 57C113 77 97 78 85 76C72 75 67 84 73 94C79 105 70 112 56 111C25 109 3 87 4 60C5 32 28 12 59 10Z", KAKI, 8, holes=[disc(47, 90, 8)]); s.seam("M66 6L68 18L62 30L68 44L62 58L50 64L44 80")
    for x, y, g in ((30, 42, INK), (48, 27, MILK), (86, 34, MOSS), (24, 68, PLUM)): s.part(disc(x, y, 10), g, 8, uneven=.3, cast=.45)
    q = lambda p: turned(path(p), -42, (0, 0)) + (88, 82); s.part(q(rr(-4.5, -16, 4.5, 38, 4)), DARK, 14); s.part(q("M-5 -14L5 -14C8 -24 4 -32 0 -40C-4 -32 -8 -24 -5 -14Z"), MILK, 9)


def recipes(s):
    for x in (3, 95): s.part(rr(x, 54, x + 20, 68, 6), MOSS, 9)
    s.ware(soften("M12 46L106 46L102 94C101 107 92 111 84 111L34 111C26 111 17 107 16 94Z", 1), MOSS, 34, foot=4.5); s.seam("M86 44L80 60L88 76L78 88L82 114"); s.part(soften("M9 48C11 28 32 20 59 20C86 20 107 28 109 48Z", 1.5), MOSS, 16, gloss=.6); s.seam("M36 20L40 32L34 40L38 51"); s.part(disc(59, 14, 9), KAKI, 12)


def tickets(s):
    q = lambda p: turned(path(p), -16, (59, 59)); s.ware(q(soften(rr(3, 30, 115, 88, 6), .8)), KAKI, 8, holes=[q(disc(82, y, 7)) for y in (30, 88)]); s.seam(q("M82 34L78 46L85 56L79 68L82 84")); s.part(q(soften([polar((41, 59), (19, 9)[i % 2], -90 + 36 * i) for i in range(10)], .8)), MILK, 7, uneven=.1); s.part(bar(q([(98, 47), (98, 71)]), 6), MILK, 6, uneven=.1)


def flashlight(s):
    q = lambda p: turned(path(p), -38, (52, 60)); s.ware(q(rr(-6, 44, 54, 76, 9)), INK, 34); s.seam(q("M16 42L22 53L16 64L20 78")); s.part(q(soften([(50, 43), (72, 28), (72, 92), (50, 77)], 1.5)), INK, 24, gloss=.6); s.part(q(rr(70, 26, 80, 94, 4.5)), MILK, 9); s.part(q(rr(28, 50, 42, 58, 4)), KAKI, 8)
    for l in ([(90, 60), (106, 60)], [(88, 38), (102, 28)], [(88, 82), (102, 92)]): p = q(l); s.part(bar(p, 8), MILK, 8, uneven=.1, cast=0)


def compass(s):
    s.part(disc(59, 13, 11), DARK, 9, holes=[disc(59, 12, 5)]); s.ware(disc(59, 66, 47), DARK, 12); s.seam("M96 30L88 40L92 50L108 54"); s.seam("M22 100L28 90L22 80L10 80"); s.part(disc(59, 66, 34), MILK, 5, uneven=.2, cast=.4); q = lambda p: turned(path(p), 38, (59, 66)); s.part(q([(59, 37), (67, 66), (51, 66)]), KAKI, 8, uneven=.1); s.part(q([(59, 95), (51, 66), (67, 66)]), INK, 8, uneven=.1); s.part(disc(59, 66, 4.5), MILK, 7, uneven=.1)


def scanner(s):
    for m in (-1, 1):
        for n in (-1, 1): s.part(bar([(59 + m * 50, 59 + n * 28), (59 + m * 50, 59 + n * 50), (59 + m * 28, 59 + n * 50)], 11), INK, 10, gloss=1 if m + n == -2 else .4); s.seam("M92 116L96 108L92 98") if m + n == 2 else None
    for x, w in ((28, 9), (42, 5), (53, 10), (68, 5), (80, 5), (91, 9)): s.part(rr(x - w / 2, 26, x + w / 2, 92, 2), DARK, 8, uneven=.15)
    s.part(bar([(14, 59), (104, 59)], 9), KAKI, 9, thin=.45, gloss=.2)


def passwords(s):
    q = lambda p: (turned(path(p), -42, (59, 59)) - 59) * 1.12 + 59
    for x, y in ((84, 82), (99, 77)): s.part(q(rr(x, 60, x + 10, y, 2.5)), KAKI, 8)
    s.part(q(rr(46, 52, 115, 66, 5)), KAKI, 20); s.seam(q("M64 50L70 58L66 68")); s.ware(q(disc(30, 59, 28)), KAKI, 13, holes=[q(disc(27, 59, 11.5))]); s.seam(q("M30 29L34 38L30 49"))


def security(s):
    s.part(drawn("M32 62L32 38C32 2 86 2 86 38L86 62", 13, 13, 13, 13), MILK); s.ware(soften(rr(11, 50, 107, 112, 12), 1), INK, 10, foot=4.5); s.seam("M9 84L22 86L30 96L28 114"); s.part(bar([(59, 76), (59, 94)], 8), MILK, 6, uneven=.1); s.part(disc(59, 74, 9), MILK, 7, uneven=.1)


def assistant(s):
    s.part(bar([(59, 26), (59, 12)], 6), DARK, 9); s.part(disc(59, 10, 8), KAKI, 12, uneven=.1)
    for x in (2, 102): s.part(rr(x, 54, x + 14, 82, 6), DARK, 9)
    s.ware(soften(rr(10, 24, 108, 112, 24), 1), PLUM, 14, foot=4.5); s.seam("M82 22L86 32L97 38L99 48L110 54"); s.part(rr(22, 44, 96, 84, 17), MILK, 6, cast=.5)
    for x in (43, 75): s.part(disc(x, 63, 7.5), INK, 8, uneven=.1, cast=.3)
    s.part(bar([(47, 94), (53, 98), (59, 99.3), (65, 98), (71, 94)], 5), MILK, 6, uneven=.1, cast=.35)


def search(s):
    s.part(drawn("M74 74L107 107", 13, 17, 17), DARK); s.seam("M84 100L90 92L96 90L102 82"); s.part(disc(47, 47, 32), MILK, 5, uneven=0, cast=0, thin=0); s.ware(disc(47, 47, 43), CELADON, 11, holes=[disc(47, 47, 29)]); s.seam("M4 62L14 62L22 70"); s.seam("M60 4L58 14L64 22")


def downloads(s):
    s.part(bar([(11, 74), (11, 105), (107, 105), (107, 74)], 14), INK, 13); s.seam("M2 86L10 92L20 90"); s.seam("M70 96L76 104L72 114"); s.ware(soften("M45 4L73 4L73 42L96 42L59 84L22 42L45 42Z", 1.6), CELADON, 11); s.seam("M43 20L54 24L62 18L75 26")


def cloud(s):
    a = path("M34 111C6 111 4 78 30 76C34 50 72 46 80 70C104 62 124 92 104 107C100 110 96 111 90 111Z"); s.ware((a - (60, 82)) * .80 + (74, 38), INK, 15); s.seam("M50 14L56 28L68 32L74 46"); s.part((a - (60, 82)) * .93 + (56, 82), MILK, 15, cast=.55); s.seam("M2 88L18 86L30 96L48 92L62 100L64 112")


def home(s):
    s.part(rr(82, 12, 97, 44, 2), DARK, 8); s.part(rr(17, 48, 101, 112, 3), MILK, 8, foot=4.5); s.ware(soften([(59, 4), (115, 58), (3, 58)], 2), KAKI, 10); s.seam("M72 12L66 26L76 36L74 48L84 62"); s.chip([(-2, 63), (-2, 46), (12, 42), (17, 49), (26, 51), (28, 63)]); s.part(rr(26, 70, 48, 92, 3), INK, 5, cast=.5); s.part(rr(68, 70, 90, 112, 3), MOSS, 5, cast=.5)


def people(s):
    for x, g in ((27, CELADON), (91, PLUM)): s.part(f"M{x - 24} 100C{x - 24} 72 {x - 13} 57 {x} 57C{x + 13} 57 {x + 24} 72 {x + 24} 100Z", g, 13, foot=4); s.seam("M112 78L102 82L100 92L90 102") if x == 91 else None; s.part(disc(x, 41, 14), g, 16)
    s.ware("M27 112C27 74 39 54 59 54C79 54 91 74 91 112Z", KAKI, 17, foot=4.5); s.seam("M48 56L53 70L65 77L67 89L79 95L93 92"); s.part(disc(59, 31, 19), KAKI, 22, gloss=.7)


def plants(s):
    for a, z, w in ((-64, .84, 0), (64, .84, 0), (-33, .95, 0), (33, .95, 0), (0, 1, 1)): s.ware(turned((path("M59 4C76 28 74 52 59 74C44 52 42 28 59 4Z") - (59, 74)) * z + (59, 74), a, (59, 74)), MOSS, 9, gloss=1 if w else .4, grooves=[(turned((path("M59 14L59 74") - (59, 74)) * z + (59, 74), a, (59, 74)), 1.2, .7)])
    s.part(soften("M28 76L90 76L83 106C82 111 79 112 76 112L42 112C39 112 36 111 35 106Z", 1), CELADON, 34, foot=4.5, gloss=.7); s.seam("M50 74L46 88L54 98L50 114"); s.part(rr(23, 67, 95, 82, 5), CELADON, 10); s.chip([(74, 63), (77, 73), (84, 76), (86, 85), (99, 85), (99, 63)])


def sleep(s):
    s.ware("M66 6C32 9 7 34 7 62C7 92 32 112 60 112C84 112 101 99 109 80C78 92 46 73 48 43C49 27 55 15 66 6Z", CELADON, 12); s.seam("M5 54L18 62L30 58L40 68L54 66"); s.seam("M70 114L74 102L86 98L94 86")
    s.part(bar([(68, 26), (90, 26), (69, 52), (92, 52)], 8), INK, 8); s.part(bar([(98, 6), (112, 6), (98, 23), (112, 23)], 6), INK, 7)


def calm(s):
    s.part(disc(59, 97, 55, 14), MOSS, 7); s.seam("M98 86L92 98L102 108")
    for a, z in ((-76, .74), (76, .74), (-50, .90), (50, .90), (-25, .99), (25, .99), (0, 1)): s.ware((lambda p: turned((path(p) - (59, 96)) * z + (59, 96), a, (59, 96)))("M59 10C77 38 77 72 59 98C41 72 41 38 59 10Z"), PLUM, 12, gloss=1 if a == 0 else .35, cast=.55); s.seam("M40 58L52 64L60 56L70 62L80 56" if a == 0 else "M84 26L90 38L84 48L96 60") if a in (0, 25) else None


def sports(s):
    s.ware(disc(59, 59, 55), KAKI); s.seam("M62 116L70 100L84 96L88 80L102 74L116 78"); c = (59, 59)
    for l in ([(59 + 6 * math.sin(math.pi * i / 24), 8.5 + 101 * i / 24) for i in range(25)], [(8.5 + 101 * i / 24, 59 + 7 * math.sin(math.pi * i / 24)) for i in range(25)], [(20.5 + 19.5 * math.sin(math.pi * i / 24), 27.5 + 63 * i / 24) for i in range(25)], [(97.5 - 18 * math.sin(math.pi * i / 24), 27.5 + 63 * i / 24) for i in range(25)]): s.part(bar(l, 4.4), DARK, 5, uneven=.1, cast=.25, gloss=.2)


def work(s):
    s.part(bar([(39, 38), (39, 15), (79, 15), (79, 38)], 9), KAKI, 9); s.ware(soften(rr(3, 32, 115, 109, 11), 1), DARK, 9, foot=4.5, grooves=[([(0, 66), (118, 66)], 1.2, .9)]); s.seam("M20 30L26 46L18 58L28 72L22 88L30 111"); s.part(rr(48, 56, 70, 77, 4), KAKI, 8)


def gifts(s):
    s.part(rr(12, 46, 106, 112, 4), CELADON, 9, foot=4.5); s.chip([(8, 117), (8, 90), (17, 92), (22, 99), (29, 102), (32, 117)]); s.part(rr(51, 48, 67, 107.5, 1.5), KAKI, 5, cast=.4); s.ware(rr(5, 34, 113, 56, 5), CELADON, 9); s.seam("M88 32L84 42L92 48L88 59"); s.part(rr(50, 33.5, 68, 56.5, 1.5), KAKI, 6, cast=.4)
    for m in (-1, 1): s.part([(59 + m * x, y) for x, y in path("M0 34C6 16 24 0 38 7C50 14 40 34 0 34Z")], KAKI, 10, holes=[[(59 + m * x, y) for x, y in path("M14 27C20 18 28 12 34 15C39 19 32 27 14 27Z")]])
    s.part(disc(59, 31, 9), KAKI, 10)


def tasks(s):
    s.ware(disc(59, 59, 55), MOSS, 13); s.seam("M2 72L16 74L24 86L38 90L40 113"); s.part(bar([(32, 60), (51, 79), (87, 40)], 14), MILK, 10, uneven=.15, cast=.5)


def meetings(s):
    s.ware(soften("M18 6L100 6C109 6 114 11 114 20L114 78C114 87 109 92 100 92L58 92L34 113L36 92L18 92C9 92 4 87 4 78L4 20C4 11 9 6 18 6Z", 1.2), CELADON, 9); s.seam("M88 4L92 16L104 22L106 32L116 38")
    for x, g in ((37, KAKI), (79, INK)): s.part(f"M{x - 19} 81C{x - 19} 62 {x - 11} 54 {x} 54C{x + 11} 54 {x + 19} 62 {x + 19} 81Z", g, 9, cast=.5); s.part(disc(x, 37, 12.5), g, 12, uneven=.2, cast=.5)


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Ware(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Mended in Gold", has=JOBS, draw=draw, halo=.95)
