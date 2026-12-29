"""Terrazzo: things cast from tinted cement with chips of marble, glass and brick, thin brass strips between the colors. Drawn with cement.py. Needs numpy and Pillow."""
from cement import *
from scratched import ORDER


def phone(s):
    q = lambda p: turned(p, -135, (59, 55)); s.cast(q("M4 78C2 40 28 26 59 26C90 26 116 40 114 78C114 82 112 84 108 84L84 84C80 84 78 82 77.5 78C76 62 70 57 59 57C48 57 42 62 40.5 78C40 82 38 84 34 84L10 84C6 84 4 82 4 78Z"), CORAL)
    for x in (22, 96): s.field(q(box(x - 26, 58, x + 26, 100)), CREAM); s.field(q(box(x - 26, 70, x + 26, 100)), BLUE)


def messages(s):
    s.cast(joined(rr(38, 6, 114, 66, 15)[:57], [(106, 82), (84, 66)], rr(38, 6, 114, 66, 15)[57:]), PINE); s.cast(joined(rr(4, 34, 90, 96, 16)[:57], [(48, 96), (18, 113), (25, 96)], rr(4, 34, 90, 96, 16)[57:]), CORAL)
    for x in (24, 47, 70): s.field(disc(x, 65, 8), CREAM)


def mail(s):
    s.cast(rr(3, 20, 115, 98, 7), CREAM); s.field([(-9, 12), (59, 66), (-9, 112)], BLUSH); s.field([(127, 12), (59, 66), (127, 112)], BLUSH); s.field([(-6, 14), (124, 14), (59, 72)], CORAL); s.cast(disc(59, 66, 14), PINE); s.strip(disc(59, 66, 8), 2., True)


def camera(s):
    s.cast(rr(20, 22, 40, 40, 4), BRASS); s.cast(joined(arc(12, 40, 9, 180, 270), [(40, 31), (46, 17), (78, 17), (84, 31)], arc(106, 40, 9, 270, 360), arc(106, 95, 9, 0, 90), arc(12, 95, 9, 90, 180)), BLUSH); s.field(box(-9, 48, 127, 88), PINE); s.stud(100, 39.5, 4)
    c = (62, 67); s.cast(disc(*c, 31), NIGHT); s.field(disc(*c, 22), BLUE); s.field(disc(*c, 11), SKY)


def photos(s):
    s.cast(rr(5, 5, 113, 113, 15), CREAM); w = rr(17, 17, 101, 101, 7); s.field(w, SKY); s.field(disc(76, 42, 13), OCHRE, clip=w); s.field("M10 74L42 42L78 82L78 110L10 110Z", PINE, clip=w); s.field("M10 92C36 70 70 72 108 88L108 110L10 110Z", SAGE, clip=w); s.strip(w, 2.2, True)


def calendar(s):
    s.cast(rr(7, 13, 111, 113, 10), CREAM); s.field(box(-9, 0, 127, 43), CORAL); s.field([(35, 54), (84, 54), (84, 66), (65, 105), (49, 105), (66, 68), (35, 68)], BLUE); [s.cast(rr(x - 4.5, 4, x + 4.5, 29, 4.5), BRASS) for x in (34, 84)]


def music(s):
    c = (71, 59); s.cast(disc(*c, 45), NIGHT); [s.strip(disc(*c, r), .9, True) for r in (39.5, 34, 28.5)]; s.field(disc(*c, 17), OCHRE)
    s.cast(rr(3, 13, 77, 105, 4), CORAL); s.field(disc(77, 105, 66), BLUSH); s.field(disc(77, 105, 44), CREAM); s.field(disc(77, 105, 22), PINE)


def weather(s):
    c = (48, 48); s.cast(star(*c, 47, 31, 12), OCHRE)
    s.field(disc(*c, 25), CORAL); s.cast("M38 109C24 109 17 100 17 91C17 80 26 73 36 74C39 60 51 53 63 55C73 56 80 62 83 70C98 66 114 75 114 90C114 101 105 109 94 109Z", CREAM); s.field("M0 94C30 86 80 104 125 88L125 125L0 125Z", SKY)


def settings(s):
    c = (59, 59); s.cast(gear(*c, 55, 8, 13, 22.5, .5), PINE, [disc(*c, 13)])
    for a in range(0, 360, 90): s.field([c, *arc(*c, 75, a, a + 45)], SAGE)
    s.field(disc(*c, 27), CREAM)


def coffee(s):
    [s.cast(bar(f"M{x} 35C{x - 11} 27 {x + 11} 19 {x} 9", 7.4), SKY) for x in (36, 61)]
    s.cast(disc(90, 64, 20), CORAL, [disc(90, 64, 10.5)]); s.cast("M8 44L90 44C90 78 76 99 49 99C22 99 8 78 8 44Z", CORAL)
    for x in range(-2, 110, 20): s.field(disc(x, 54, 12.5), CREAM if x % 40 == 18 else OCHRE)
    s.field(box(-9, 30, 127, 54), BLUE); s.cast(rr(0, 98, 98, 109, 5.5), BLUE)


def browser(s):
    c = (59, 50); s.cast(rr(54, 90, 64, 108, 2), BRASS); s.cast(rr(30, 103, 88, 114, 5.5), PLUM); s.cast(ribbon(arc(*c, 49, -62, 118), 5.), BRASS); s.cast(disc(*c, 42), BLUE)
    s.field("M18 40C22 22 36 10 52 8C60 14 54 22 48 24C50 32 40 34 38 42C32 46 26 44 18 40Z", SAGE); s.field("M34 58C44 52 56 58 58 66C54 76 50 88 44 92C36 84 36 70 34 58Z", SAGE); s.field("M68 26C78 18 90 22 104 34L106 58C96 62 92 54 84 52C74 52 66 40 68 26Z", SAGE); s.field("M76 66C84 62 92 66 92 72C88 80 80 82 76 78Z", SAGE)


def pets(s):
    s.cast(bar("M80 105C108 108 116 90 105 73", 12), OCHRE); s.cast("M24 113C18 82 34 56 57 56C80 56 96 82 90 113Z", OCHRE); s.field("M57 60C70 62 74 90 68 120L46 120C40 90 44 62 57 60Z", CREAM)
    s.cast("M22 6C30 8 38 14 43 19C52 16 62 16 71 19C76 14 84 8 92 6C95 18 95 28 92 38C92 56 76 66 57 66C38 66 22 56 22 38C19 28 19 18 22 6Z", OCHRE); s.field(disc(57, 56, 17, 12.5), CREAM); s.field("M57 0C64 10 62 20 57 30C52 20 50 10 57 0Z", CORAL)
    [s.field(disc(x, 34, 5.6, 6.2), NIGHT, w=2.8, share=0) for x in (38, 76)]; s.field([(51, 47), (63, 47), (57, 54)], CORAL, w=1.6); s.strip("M57 54L57 59C55 63 50 63 48 60", 1.3); s.strip("M57 59C59 63 64 63 66 60", 1.3)


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Slab(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Terrazzo", has=JOBS, draw=draw, halo=.95)
