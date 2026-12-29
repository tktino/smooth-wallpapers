"""Built of Sand: things packed of damp sand on a beach and carved with a small knife, with one or two bright finds that do a job. Drawn with sandcut.py. Needs numpy and Pillow."""
from sandcut import *
from scratched import ORDER


def phone(s):
    q = lambda p: (turned(p, -45, (59, 59)) - 59) * .98 + 59 + np.array([0, 14 * .7]); s.pack(q(soften("M4 62C2 34 28 18 59 18C90 18 116 34 114 62L114 66L82 66L82 56C82 48 74 45 59 45C44 45 36 48 36 56L36 66L4 66Z", 1.4)), 10, edge=1.4, swell=3, wide=8, chew=[(*q([(114, 40)])[0], 4)])
    for x in (3, 81): s.pack(q(soften(rr(x - 1, 57, x + 35, 70, 2), .8)), 12, wet=1); s.glass(q(soften([(x + 1, 69), (x + 33, 69), (x + 29, 77), (x + 5, 77)], 1)), GREEN, 7.5, 1.5)
    s.line(q("M22 40C32 31 44 29 59 29C74 29 86 31 96 40"), 3, 1.6)


def messages(s):
    s.pack(soften("M17 8L101 8C109 8 114 13 114 21L114 74C114 82 109 87 101 87L56 87L30 111L33 87L17 87C9 87 4 82 4 74L4 21C4 13 9 8 17 8Z", 1.2), 9, chew=[(113, 9, 5)]); s.carve(soften(rr(13, 17, 105, 78, 5), .8), 3.4)
    for x in (33, 59, 85): s.shell(x, 47.5, 11.5, 6.5, (-8, 4, 10)[(x - 33) // 26], 8)


def camera(s):
    s.pack(soften([(37, 30), (43, 11), (75, 11), (81, 30)], 1), 9); s.pack(rr(14, 18, 31, 32, 1.5), 6, wet=1); s.pack(soften(rr(3, 26, 115, 106, 7), 1), 9, chew=[(113, 104, 6)]); s.carve([(-1, 43), (119, 43), (119, 90), (-1, 90)], 1.8)
    s.pack(disc(59, 66, 34), 14, low=6, edge=1.4); s.carve(disc(59, 66, 26), 6); s.glass(disc(59, 66, 20), SEA, 10, 8, .8); s.stone(rr(91, 30.5, 106, 38.5, 3), WHITE, 9.5, 1.5, .1); s.loose(90, 119, 107, 10, (.9, 2.2))


def calendar(s):
    s.pack(soften(rr(5, 14, 113, 112, 6), 1), 9, chew=[(6, 112, 6)]); s.carve([(12, 22), (106, 22), (106, 40), (12, 40)], 2.6)
    for x in (34, 84): s.pack(rr(x - 6, 3, x + 6, 32, 5), 13, low=4, swell=2)
    for j in range(3):
        for i in range(4):
            x, y = 13 + 24.2 * i, 48 + 20.2 * j; s.carve(rr(x, y, x + 19, y + 14.5, 1.2), 3)
            if (i, j) == (2, 1): s.paper([(x - 1.5, y - 1), (x + 20, y - 2), (x + 21, y + 15.5), (x - 1, y + 16.5)], RED, 10, (x, y, 40, 30, 1.1))
    s.loose(-1, 26, 113, 10, (.9, 2.2))


def music(s):
    s.paper("M50 6C56 24 84 28 95 48C102 62 98 76 88 86C90 70 82 58 68 52C61 49 55 48 49 48Z", RED, 6, (50, 20, 35, 34, 1.6)); s.pack(rr(41, 3, 55, 96, 2), 9, wet=1, chew=[(54, 3, 3.5)]); s.pack(turned(disc(33, 91, 29, 20), -18, (33, 91)), 8, edge=1.6, swell=10); s.loose(4, 60, 112, 12, (.9, 2.2))


def pets(s):
    s.pack(drawn("M82 106C104 110 116 92 106 74C101 65 92 67 93 76", 14, 14, 12, 9), 6, swell=5)
    for a in ("M103 98L112 104", "M103 85L114 84"): s.line(a, 4.5, 1.2, 1)
    s.pack("M50 46C78 46 94 80 92 113L12 113C10 80 24 46 50 46Z", 7, swell=11, wide=30); s.line("M42 113L42 92", 2.4, 2); s.line("M60 113L60 92", 2.4, 2)
    s.pack(soften("M16 40C14 26 15 12 18 2C27 5 35 10 40 15C46 13 56 13 62 15C67 10 75 5 84 2C87 12 88 26 86 40C86 57 71 67 51 67C31 67 16 57 16 40Z", .7), 17, low=6, edge=1.4, swell=9, wide=24)
    for m in (-1, 1): s.carve([(51 + m * 28, 9), (51 + m * 17, 17), (51 + m * 30, 23)], 2.6); s.carve(disc(51 + m * 15, 38, 7.6), 2); s.glass(disc(51 + m * 15, 38, 6.4), GREEN, 23.5, 2, .7); s.stone(disc(51 + m * 15, 38.5, 1.7, 4.4), "#24160E", 26, .3, .05)
    for x in (43, 51, 59): s.line([(x, 17), (x, 25)], 3.4, 2, 1)
    s.carve(soften([(45.5, 47), (56.5, 47), (51, 53.5)], .5), 2.6); s.loose(2, 26, 113, 9, (.9, 2.2))


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Sand(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Built of Sand", has=JOBS, draw=draw, halo=.95)
