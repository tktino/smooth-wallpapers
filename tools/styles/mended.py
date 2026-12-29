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


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Ware(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Mended in Gold", has=JOBS, draw=draw, halo=.95)
