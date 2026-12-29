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
    s.merlons(38, 80, 13, 4, 7, 9); s.pack(soften([(34, 32), (39, 13), (79, 13), (84, 32)], 1.4), 9); s.pack(rr(12, 19, 30, 34, 2), 6, wet=1); s.pack(soften(rr(3, 27, 115, 107, 8), 1.6), 9, edge=2.6, chew=[(2, 26, 17)]); s.carve([(-1, 45), (119, 45), (119, 88), (-1, 88)], 1.8)
    s.pack(disc(59, 66, 34), 15, low=6, edge=2.6); s.carve(disc(59, 66, 25), 7); s.glass(disc(59, 66, 20), SEA, 10, 8, .8); s.stone(rr(91, 31.5, 106, 39.5, 3), WHITE, 9.5, 1.5, .1); s.skirt(0, 118, 109, 11, 14, 7)


def calendar(s):
    s.merlons(5, 92, 20, 5, 8, 9); s.pack(soften(rr(5, 18, 113, 112, 5), 1.6), 9, edge=2.6, chew=[(114, 16, 20)]); s.carve([(12, 25), (99, 25), (103, 31), (106, 33), (106, 40), (12, 40)], 2.6)
    for x in (31, 72): s.pack(rr(x - 6, 3, x + 6, 34, 5), 13, low=4, swell=2)
    for j in range(3):
        for i in range(4):
            x, y = 13 + 24.2 * i, 47 + 19.2 * j; s.carve(soften(rr(x, y, x + 19, y + 13.5, 1.5), .5), 3)
            if (i, j) == (2, 1): s.paper([(x - 1.5, y - 1), (x + 20, y - 2), (x + 21, y + 14.5), (x - 1, y + 15.5)], RED, 10, (x, y, 40, 30, 1.1))
    s.skirt(0, 118, 114, 11, 13, 4)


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


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Sand(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Built of Sand", has=JOBS, draw=draw, halo=.95)
