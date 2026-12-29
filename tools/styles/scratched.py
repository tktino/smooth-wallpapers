"""Rainbow Scratch: things cut from bright card under black wax, the drawing scratched out of it. Drawn with wax.py. Needs numpy and Pillow."""
from wax import *

ORDER = "phone messages mail camera photos maps calendar clock music video browser files weather settings store notes calculator games health contacts wallet bank shopping food flights travel car train fitness news books recorder podcasts radio tv translate school drawing recipes coffee tickets flashlight compass scanner passwords security assistant search downloads cloud home people pets plants sleep calm sports work gifts tasks meetings".split()


def phone(s):
    s.piece("M16 104C14 78 30 62 42 52L76 52C88 62 104 78 102 104Z", hatch(-52, 6., 4.2)); s.piece(disc(59, 78, 21), wide(-40, .1)); [s.piece(disc(*polar((59, 78), 14.4, a), 3.9), hatch(0, 9, .1), gap=.1) for a in range(-215, 80, 40)]; s.piece(disc(59, 78, 7.2), rings(59, 78, 5.2, 3.6)); s.piece(rr(44, 40, 52, 55, 2), wide(90)); s.piece(rr(66, 40, 74, 55, 2), wide(90))
    s.piece("M8 44C4 18 34 10 59 10C84 10 114 18 110 44C110 48 108 50 104 50L90 50C85 50 84 47 83 42C82 35 74 33 59 33C44 33 36 35 35 42C34 47 33 50 28 50L14 50C10 50 8 48 8 44Z", waves(0, 6.4, 4.4, 1.2, 30))


def messages(s):
    s.piece("M76 70L112 88L103 92L108 101L94 98L88 106L62 84Z", hatch(38, 5.2, 3.4)); s.piece("M22 38C28 24 48 24 54 38C64 48 84 56 90 72C84 92 54 98 38 80C28 70 26 58 24 50Z", scales(13, 30, 4)); s.piece("M20 46C16 28 34 18 46 26C52 32 52 42 46 50C36 60 24 58 20 46Z", wide(60, .12)); s.piece([(22, 38), (6, 47), (23, 49)], wide()); s.dot(33, 37, 4.2, True).dot(33, 37, 2.4)
    s.piece("M46 62C40 34 58 14 100 8C101 18 97 24 91 28C97 29 98 34 95 38C90 41 86 42 82 43C86 46 85 51 81 54C72 62 60 66 46 62Z", hatch(-38, 6.2, 4.2, long=40), light=.6); q = lambda p: turned(p, 12, (18, 62)); s.piece(q(rr(5, 50, 37, 71, 1.5)), wide(15, .12)); s.stroke(q([(6.5, 51.5), (21, 63), (35.5, 51.5)]), 1.8, True, False)


def mail(s):
    q = lambda p: turned(p, -8, (59, 60)); s.piece(q(rr(8, 24, 110, 96, 4)), waves(-8, 6.4, 4.2, 1.8, 22)); s.piece(q("M10 25L108 25L64 68C61 71 57 71 54 68Z"), wide(-20, .14)); c = q([(59, 66)])[0]; s.piece(gear(*c, 17, 12, 2.4, 0), rings(*c, 50, 1)); s.piece(disc(*c, 14), wide(40, .1)); [s.stroke(p, 2.4, True) for p in ([polar(c, 8, a), polar(c, 8, a + 180)] for a in (0, 60, 120))]


def camera(s):
    s.piece("M36 36L42 20L76 20L82 36Z", hatch(90, 5.4, 3.6)); s.piece(rr(88, 24, 104, 38, 2), wide(0)); s.piece(rr(6, 32, 112, 100, 9), dots(8.2, 3.1)); s.piece(rr(6, 32, 112, 48, 7), wide(-4, .15)); c = (59, 68); s.piece(disc(*c, 30), rays(*c, 26, .64, inner=22)); s.piece(disc(*c, 22.5), rings(*c, 6.4, 4.2)); s.piece(disc(*c, 11.5), wide(-40, .12)); s.piece(disc(20, 40, 5), wide(), gap=1.2); s.stroke(arc(*c, 7, 190, 290), 2.4, True)


def photos(s):
    c = (59, 59); s.piece(disc(*c, 53), rays(*c, 44, .60, inner=43)); s.piece(disc(*c, 43.5), wide(-40, .1)); s.piece(disc(*c, 38), rings(76, 42, 5.8, 3.8)); i = disc(*c, 36.6); s.piece(disc(76, 42, 9.4), wide(-30, .06), clip=i); s.piece("M10 84L44 38L62 62L74 50L108 88L108 100L10 100Z", hatch(58, 5.8, 4.), clip=i); s.piece("M34 52L44 38L55 53L49 56L44 51L39 57Z", wide(0, .04), clip=i, gap=1.); s.piece("M10 92C36 72 66 74 108 88L108 110L10 110Z", waves(8, 5.6, 3.9, 1.2, 20), clip=i)


def calendar(s):
    s.piece(rr(12, 16, 106, 108, 6), hatch(0, 5.6, 3.8)); s.piece(rr(12, 16, 106, 38, 6), wide(-3, .10)); [s.piece(rr(x - 5, 7, x + 5, 29, 4.6), wide(90, .1)) for x in (36, 82)]; o = joined(arc(59, 60, 15.5, 130, 410, 14), arc(59, 86, 20, -48, 228, 16)); s.piece(o, wide(-35, .08), holes=[disc(59, 60, 5.6, 4.8), disc(59, 85, 8.6, 7)])


def music(s):
    q = lambda p: turned((path(p) - 59) * .84 + (56, 57), 38, (59, 59)); s.piece(q(ribbon([(99, 4), (99, 106)], 6)), wide(128, .1))
    s.piece(q("M59 116C38 116 30 104 32 92C34 83 42 82 41 75C40 68 34 66 35 56C36 46 46 42 59 42C72 42 82 46 83 56C84 66 78 68 77 75C76 82 84 83 86 92C88 104 80 116 59 116Z"), hatch(128, 5.6, 3.9)); s.piece(q([(54, 0), (64, 0), (65, 70), (53, 70)]), wide(128, .12)); s.piece(q(rr(51, -9, 67, 6, 6)), rings(*q([(59, -2)])[0], 4.6, 3.2)); [s.piece(q(rr(x, y, x + 9, y + 5, 2)), wide()) for x, y in ((44, -4), (65, 2))]
    s.piece(q(rr(50, 83, 68, 88, 1)), wide()); s.piece(q([(53, 98), (65, 98), (62, 112), (56, 112)]), wide(20)); [s.stroke(q(p), 3., True) for p in ("M46 80C40 85 50 91 44 98", "M72 80C78 85 68 91 74 98")]; [s.stroke(q([(x, 4), (x, 100)]), 1., True, False) for x in (56.6, 59, 61.4)]


def browser(s):
    s.piece(ribbon(arc(59, 50, 50, -58, 122), 7), rings(59, 50, 3.2, 2.)); s.piece(rr(40, 100, 90, 111, 5), wide(0)); s.piece(rr(60, 92, 71, 103, 1), wide(90)); c = (56, 50); g = disc(*c, 40); s.piece(g, waves(-12, 6.2, 4., 1.4, 17)); k = dict(clip=disc(*c, 38.6))
    s.piece("M18 32C28 14 44 8 56 12C62 18 52 24 50 30C46 36 42 42 36 44C36 52 28 50 24 44C18 40 14 38 18 32Z", wide(-30, .06), **k); s.piece("M40 53C50 48 62 54 64 62C62 70 56 74 54 82C48 88 44 76 42 70C36 62 34 57 40 53Z", wide(-30, .06), **k); s.piece("M72 22C82 18 98 32 98 46C98 60 90 68 84 70C76 70 80 60 76 54C68 52 66 44 70 38C66 32 68 26 72 22Z", wide(-30, .06), **k)


def weather(s):
    for x, y in ((14, 22), (36, 13), (84, 14), (106, 25)): s.piece(path("M0 -9C4 -3 6 0 6 4C6 8 3 10 0 10C-3 10 -6 8 -6 4C-6 0 -4 -3 0 -9Z") + (x, y), wide(80, .1))
    s.piece(ribbon("M59 60L59 98C59 112 78 112 78 98", 7.4), wide(88, .1)); s.piece(rr(56, 15, 62, 28, 3), wide(90)); top = (59, 24); e = [6, 27, 48, 70, 91, 112]; f = [wide(-60, .1), dots(7.4, 2.9), hatch(90, 5.4, 3.8), waves(80, 5.8, 3.8, 1.4, 12), wide(60, .1)]
    for a, b, m in zip(e, e[1:], f): c = lambda x: 59 + (x - 59) * .84; s.piece(joined([top], path(f"M59 24C{c(a) + (59 - a) * .45} 26 {a} 44 {a} 68"), arc((a + b) / 2, 70, (b - a) / 2, 180, 360, 7), path(f"M{b} 68C{b} 44 {c(b) + (59 - b) * .45} 26 59 24")), m)


def settings(s):
    q = lambda p: turned(p, 45, (59, 59)); s.piece(q("M54 -4L64 -4L64 8L61.5 12L61.5 54L56.5 54L56.5 12L54 8Z"), wide(135, .1)); s.piece(q(rr(48, 52, 70, 118, 9)), hatch(135, 5.8, 4.)); s.piece(q(rr(46, 60, 72, 68, 3)), wide(45)); s.piece(q(rr(46, 102, 72, 110, 3)), wide(45)); r = lambda p: turned(p, -45, (59, 59))
    s.piece(r(joined(arc(59, 8, 18, 118, 246, n=16), [(51, 4), (55, 10), (63, 10), (67, 4)], arc(59, 8, 18, 294, 422, n=16), [(66, 92)], arc(59, 104, 15, -62, 242, n=26), [(52, 92)])), hatch(-45, 5.6, 4.), holes=[r(gear(59, 104, 7.4, 6, 1., 0))])


def coffee(s):
    [s.piece(ribbon(p, 7.4, .35), wide(80, .1)) for p in ("M44 42C32 34 54 24 42 12C36 6 28 10 32 16", "M70 42C58 34 80 24 68 10C62 4 54 8 58 14")]; s.piece(disc(56, 99, 50, 12), rings(56, 99, 5.6, 3.8, .24)); s.piece(ribbon("M88 56C112 48 116 80 82 84", 9), wide(30, .1)); s.piece("M16 48L96 48C96 74 88 100 56 100C24 100 16 74 16 48Z", waves(0, 7., 4.8, 2.6, 20)); s.piece(disc(56, 48, 40.5, 8.4), wide(0, .08)); s.piece(disc(56, 49, 33, 5), wide(0, .7))


def pets(s):
    s.piece("M84 104C108 104 112 74 98 66C90 62 84 70 90 76C96 82 90 92 78 92Z", hatch(30, 6., 4.)); s.piece("M34 108C24 84 34 60 54 54C78 52 94 72 92 108Z", waves(10, 6.8, 4.4, 1.6, 26)); s.piece("M42 108C38 90 44 74 54 70C64 74 68 92 64 108Z", wide(85, .14)); [s.piece(joined(arc(x, 104, 9, 180, 360), [(x + 9, 110), (x - 9, 110)]), wide(80, .08)) for x in (40, 62)]
    s.piece("M18 6L38 18C46 15 56 15 64 18L84 4C88 18 88 30 86 38C86 58 70 68 51 68C32 68 16 58 16 38C14 28 14 18 18 6Z", rays(51, 48, 34, .66, inner=14)); [s.stroke(p, 4.4) for p in ("M23 15L32 23", "M24 21L27 30", "M79 14L70 22", "M79 20L76 29")]; s.piece("M51 44C62 44 66 52 62 58C58 63 44 63 40 58C36 52 40 44 51 44Z", wide(0, .04), gap=1.)
    for x in (35, 67): s.piece(disc(x, 39, 8.4, 7), wide(-30, .02), gap=1.4); s.stroke([(x, 34.5), (x, 43.5)], 3.6, True)
    s.stroke([(46.5, 48), (55.5, 48), (51, 52.5), (46.5, 48)], 2.4, True); s.stroke("M51 52C51 58 44 59 42 56", 1.5, True); s.stroke("M51 52C51 58 58 59 60 56", 1.5, True)


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Sheet(tone=.92 + ORDER.index(job) * 10 / 61); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.open < .45: raise ValueError(f"{job}: only {s.open:.0%} scratched open")
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Rainbow Scratch", has=JOBS, draw=draw, halo=.95)
