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


def maps(s):
    for p, m in (([(6, 24), (41, 13), (41, 101), (6, 112)], waves(-17, 6.4, 4.3, 1.8, 18)), ([(41, 13), (76, 24), (76, 112), (41, 101)], wide(17, .12)), ([(76, 24), (112, 13), (112, 101), (76, 112)], hatch(72, 6., 4.2))): s.piece(p, m)
    r = "M18 88C26 66 40 86 50 66C58 48 74 66 90 46"; s.stroke(r, 9, True, False); s.stroke(r, 4., thin=False)
    for q in ([(86, 28), (102, 44)], [(102, 28), (86, 44)]): s.stroke(q, 10, True, False)
    for q in ([(86, 28), (102, 44)], [(102, 28), (86, 44)]): s.stroke(q, 5.2, thin=False)


def clock(s):
    s.piece(disc(59, 13, 10), rings(59, 13, 6, 4), holes=[disc(59, 13, 4)]); s.piece(rr(51, 18, 67, 28, 2), hatch(90, 4.6, 3.2)); s.piece(disc(59, 68, 45), rays(59, 68, 48, .62, inner=36)); s.piece(disc(59, 68, 36.5), wide(-35, .12))
    for a in range(0, 360, 30): s.stroke([polar((59, 68), 32, a), polar((59, 68), 26 if a % 90 == 0 else 28.6, a)], 4. if a % 90 == 0 else 2.4, True, False)
    s.stroke([(59, 68), polar((59, 68), 17, -150)], 5.4, True, False); s.stroke([(59, 68), polar((59, 68), 26, -58)], 4., True, False); s.dot(59, 68, 5., True).dot(59, 68, 2.2)


def video(s):
    s.piece("M50 76C74 80 84 100 112 92L112 111C84 118 66 104 50 95Z", waves(10, 40, 1, 0)); p = even(path("M58 84C78 86 88 104 112 100"), 1.)
    for i in range(3, len(p) - 6, 12): t = p[i + 5] - p[i]; a = math.degrees(math.atan2(t[1], t[0])); s.piece(turned(rr(-4.4, -4.2, 4.4, 4.2, 1.2) + p[i + 2], a, p[i + 2]), wide(a, .08), gap=.4)
    c = (50, 52); s.piece(disc(*c, 46), rings(*c, 5.4, 3.8)); s.piece(disc(*c, 36.5), wide(-30, .10)); [s.piece(disc(*polar(c, 22.5, a), 8.8), hatch(0, 9, .1), gap=.2) for a in range(-90, 270, 60)]; s.piece(disc(*c, 7.4), rings(*c, 5.4, 3.8))


def files(s):
    for x in (20, 86): s.piece([(x, 100), (x + 12, 100), (x + 10, 113), (x + 2, 113)], wide(90))
    s.piece(rr(10, 14, 108, 104, 3), hatch(90, 5., 3.4)); s.piece(rr(5, 6, 113, 18, 3), wide(0, .1))
    for y, m in ((22, waves(0, 5.6, 3.8, 2., 46)), (49, wide(0, .16)), (76, waves(0, 5.6, 3.8, 2.4, 34))): s.piece(rr(17, y, 101, y + 24, 2.4), m); s.piece(disc(59, y + 12, 7), rings(59, y + 12, 5, 3.6))


def store(s):
    s.piece(ribbon("M34 33C18 34 6 24 14 12C22 4 40 8 42 18", 6), wide(20, .06)); s.piece("M22 28L52 18C56 17 59 18 62 21L108 70C111 73 111 77 108 80L78 109C75 112 71 112 68 109L22 60C19 57 18 54 18 50L18 34C18 31 19 29 22 28Z", hatch(-44, 9.4, 6.8)); s.piece(disc(35, 36, 9.8), wide()); s.dot(35, 36, 4.6, True); q = turned(star(70, 72, 23, 10.6), 46, (70, 72)); s.piece(q, wide(-40, .08), gap=2.)


def notes(s):
    s.piece(ribbon("M84 44C70 58 58 66 50 82", 6), wide(125, .06)); s.piece("M108 6C112 28 104 52 76 64L68 66C82 44 94 26 108 6Z", hatch(12, 5.4, 3.8)); s.piece("M108 6C84 8 60 26 60 50C60 58 62 62 68 66C82 44 94 26 108 6Z", hatch(76, 5.4, 3.8))
    s.piece("M34 76L62 76C64 84 84 88 86 104C86 110 83 113 78 113L18 113C13 113 10 110 10 104C12 88 32 84 34 76Z", waves(0, 6.8, 4.9, 1.8, 19)); s.piece(rr(27, 66, 69, 79, 3), wide(0, .08))


def calculator(s):
    s.piece(rr(11, 2, 107, 116, 9), follow(9.4, 5.6)); s.piece(rr(18.4, 9.4, 99.6, 111.8, 4), gap=.2); s.piece(rr(20, 11, 98, 35, 3), wide(-3, .10)); f = (wide(-30, .05), hatch(45, 5.4, 4.2), wide(60, .05), wide(10, .05), wide(80, .05), hatch(0, 5.4, 4.2), hatch(90, 5.4, 4.2), wide(40, .05)); n = 0
    for y in (38, 56.4, 74.8, 93.2):
        for x in (20, 39.8, 59.6, 79.4): s.piece(rr(x, y, x + 18.6, y + 17.2, 3), rings(x + 9.3, y + 8.6, 5, 4.) if x > 70 else f[n % 8], gap=.1); n += 1


def die(s, x, y, r, top, left, right):
    c, h = r * .87, r * .5; T = [(x, y - r), (x + c, y - h), (x, y), (x - c, y - h)]; s.piece(T, wide(-28, .08)); s.piece([(x - c, y - h), (x, y), (x, y + r), (x - c, y + h)], hatch(30, 5.4, 3.7)); s.piece([(x, y), (x + c, y - h), (x + c, y + h), (x, y + r)], hatch(-30, 5.4, 3.7)); e = lambda o, a, b, p: [(o[0] + a[0] * u + b[0] * v, o[1] + a[1] * u + b[1] * v) for u, v in p]
    P = {1: [(.5, .5)], 2: [(.27, .27), (.73, .73)], 3: [(.24, .24), (.5, .5), (.76, .76)], 4: [(.27, .27), (.73, .73), (.27, .73), (.73, .27)], 5: [(.25, .25), (.75, .75), (.5, .5), (.25, .75), (.75, .25)]}
    for n, o, a, b, m in ((top, (x, y - r), (c, h), (-c, h), 0), (left, (x - c, y - h), (c, h), (0, r), 1), (right, (x, y), (c, -h), (0, r), 1)):
        for q in P[n]:
            u = path([(q[0] + .125 * math.cos(t), q[1] + .125 * math.sin(t)) for t in np.arange(20) * .314]); z = e(o, a, b, u); s.piece(z, *([wide(20, .02)] if m else [hatch(0, 9, .1)]), gap=1.1 if m else .1)


def games(s): die(s, 76, 38, 32, 3, 2, 1); die(s, 40, 78, 34, 5, 4, 1)


def health(s):
    h = path("M59 110C30 90 6 68 6 40C6 20 20 8 36 8C46 8 55 14 59 24C63 14 72 8 82 8C98 8 112 20 112 40C112 68 88 90 59 110Z"); s.piece(h, rays(59, 52, 54, .62, inner=28)); s.piece((h - (59, 52)) * .74 + (59, 51), waves(-20, 7., 5.2, 2., 26)); s.stroke([(10, 56), (38, 56), (46, 38), (58, 76), (68, 48), (74, 56), (108, 56)], 9., True, False); s.stroke([(16, 56), (38, 56), (46, 38), (58, 76), (68, 48), (74, 56), (102, 56)], 3.4, thin=False)


def contacts(s):
    s.piece("M8 112C8 88 28 78 46 76L72 76C90 78 110 88 110 112Z", scales(15, 0, 5)); s.piece("M45 62L73 62L74 80C68 90 50 90 44 80Z", wide(-30, .16)); s.piece("M35 36C35 18 83 18 83 36L82 50C80 66 68 74 59 74C50 74 38 66 36 50Z", wide(-50, .1))
    for x, y, r in ((27, 56, 9), (91, 56, 9), (25, 42, 10.5), (93, 42, 10.5), (32, 26, 12), (86, 26, 12), (46, 16, 11.5), (72, 16, 11.5), (59, 22, 12)): s.piece(disc(x, y, r), rings(x, y, 5., 3.4))


def wallet(s):
    s.piece("M22 44C6 62 4 84 14 100C22 112 96 112 104 100C114 84 112 62 96 44Z", scales(17, 0, 5)); s.piece(joined(arc(59, 46, 41, 180, 360), arc(59, 46, 31, 360, 180)), rays(59, 46, 40, .62)); s.piece(rr(14, 40, 104, 51, 4), wide(0, .08)); s.piece(joined(arc(59, 40, 31, 180, 360), [(28, 41)]), wide(-30, .5)); [s.piece(disc(x, 11, 8.4), rings(x, 11, 5.4, 3.8)) for x in (51, 67)]


def bank(s):
    s.piece("M14 50L14 30C14 12 26 6 38 6L80 6C92 6 104 12 104 30L104 50Z", hatch(90, 7.4, 5.2)); s.piece("M22 52L22 32C22 20 30 15 40 15L78 15C88 15 96 20 96 32L96 52Z", hatch(0, 30, .1))
    for x, y in ((40, 42), (78, 42), (59, 34), (28, 50), (90, 50), (50, 50), (69, 50)): s.piece(disc(x, y, 10.6), rings(x, y, 5.2, 3.8))
    s.piece(rr(8, 54, 110, 111, 3), waves(0, 7., 4.9, 2.2, 40)); s.piece(rr(8, 54, 110, 65, 3), wide(0, .08)); [s.piece(rr(x, 54, x + 11, 111, 1), wide(90, .08)) for x in (20, 87)]; s.piece(rr(47, 58, 71, 84, 4), wide(-30, .04)); s.dot(59, 68, 4.2, True); s.stroke([(59, 68), (59, 77)], 3.4, True, False)


def shopping(s):
    for a, m in ((-16, 1), (-2, 0), (13, 1)): s.piece(turned("M34 50C30 34 30 16 36 6C42 16 44 34 42 50Z", a, (39, 56)), hatch(90 + a, 4.8, 3.4))
    s.piece(turned("M64 56L64 20C64 6 90 6 90 20L90 56Z", 12, (77, 56)), wide(100, .14)); [s.stroke(turned(path([(68, y + 5), (86, y)]), 12, (77, 56)), 3., True) for y in (18, 29, 40)]
    s.piece("M12 48L106 48L112 112L6 112Z", hatch(90, 13, 9.6)); s.piece(rr(10, 44, 108, 55, 1.5), wide(0, .08)); s.stroke("M42 56C40 90 78 90 76 56", 8.4, True, False); s.stroke("M42 56C40 90 78 90 76 56", 4.6, thin=False)


def food(s):
    s.piece("M12 30L106 30L62 113C60 116 58 116 56 113Z", wide(-60, .13)); s.piece("M6 26C22 0 96 0 112 26C114 34 106 40 98 36C74 26 44 26 20 36C12 40 4 34 6 26Z", rays(59, 120, 150, .62)); [s.piece(disc(x, y, r), rings(x, y, 5.4, 3.8)) for x, y, r in ((40, 48, 11), (72, 52, 12), (56, 78, 10.6))]
    for x, y in ((54, 37), (88, 42), (28, 40), (56, 60), (66, 70), (60, 98), (47, 63)): s.dot(x, y, 2.2, True)


def flights(s):
    q = lambda p: turned(p, 45, (59, 59)); s.piece(q("M53 46L4 74L4 84L54 72Z"), hatch(45, 6., 4.2)); s.piece(q("M65 46L114 74L114 84L64 72Z"), hatch(45, 6., 4.2)); s.piece(q("M54 92L32 106L32 113L56 107Z"), wide(20, .06)); s.piece(q("M64 92L86 106L86 113L62 107Z"), wide(20, .06))
    for x in (26, 85): s.piece(q(rr(x, 52, x + 8, 68, 4)), wide(135, .04))
    s.piece(q("M59 -4C67 4 69 16 69 30L67 90C66 104 62 114 59 118C56 114 52 104 51 90L49 30C49 16 51 4 59 -4Z"), wide(135, .12)); s.stroke(q("M52 15C56 11 62 11 66 15"), 3.6, True); s.stroke(q([(59, 84), (59, 112)]), 3., True); [s.stroke(q([(x, 26), (x, 78)]), 1.5, True) for x in (54.6, 63.4)]


def travel(s):
    s.piece("M40 32L40 20C40 12 44 8 50 8L68 8C74 8 78 12 78 20L78 32L70 32L70 20C70 17 69 16 67 16L51 16C49 16 48 17 48 20L48 32Z", wide(0, .06)); [s.piece(rr(x, 104, x + 12, 113, 3), wide(0)) for x in (18, 88)]; s.piece(rr(5, 28, 113, 107, 11), cross(9.4, 7.2)); [s.piece(rr(x, 28, x + 14, 107, 1), wide(90, .08)) for x in (22, 82)]; [s.piece(rr(x, 56, x + 20, 72, 2.4), wide(0, .04), holes=[rr(x + 6, 61, x + 14, 67, 1)]) for x in (19, 79)]


def car(s):
    s.piece("M5 88L5 40C5 26 14 20 26 20L88 20C100 20 105 28 108 44L113 66L113 88C113 92 111 94 107 94L11 94C7 94 5 92 5 88Z", wide(-3, .14)); s.piece("M5 60L112 60L113 88C113 92 111 94 107 94L11 94C7 94 5 92 5 88Z", waves(0, 6.8, 4.8, 1.8, 20)); s.piece(rr(18, 9, 80, 21, 4), hatch(90, 5.6, 4))
    for p in (rr(12, 30, 34, 52, 4), rr(39, 30, 61, 52, 4), rr(66, 30, 82, 52, 4), "M87 30L92 30C97 30 99 34 101 42L103 52L87 52Z"): s.piece(p, hatch(-50, 8, 3.2), gap=.6)
    s.stroke([(64, 58), (64, 90)], 2., True, False); s.piece(disc(107, 72, 4.6), wide(), gap=1.)
    for x in (30, 87): s.piece(disc(x, 94, 17), hatch(0, 40, .1), gap=.4); s.piece(disc(x, 94, 13.4), rays(x, 94, 14, .62, inner=6)); s.piece(disc(x, 94, 5), wide(), gap=.8)


def train(s):
    P = lambda p: path(p) + (54, -2); s.piece(P("M24 26C12 26 10 12 22 11C24 2 40 2 43 9C50 4 58 10 54 18C52 24 46 26 40 26Z"), rings(88, 18, 5.4, 3.8)); s.piece([(45, 8), (71, 8), (66, 34), (50, 34)], wide(90, .1)); c = (59, 58); s.piece(rr(12, 74, 106, 88, 2), wide(0, .1)); s.piece(disc(*c, 33), rays(*c, 40, .62, inner=24)); s.piece(disc(*c, 24.5), rings(*c, 6., 4.4)); s.piece(disc(*c, 8), wide(30, .04))
    s.piece(disc(59, 35, 6.6), wide(-30, .03)); [s.piece(disc(x, 81, 7.6), rings(x, 81, 5, 3.6)) for x in (21, 97)]; s.piece("M26 88L92 88L108 112L10 112Z", rays(59, 40, 74, .6)); s.piece(rr(6, 105, 112, 114, 2), wide(0, .06))


def fitness(s):
    s.piece("M8 34C16 40 26 40 34 28C44 44 58 56 78 62C98 66 112 70 112 86L112 92L6 92C6 72 2 54 8 34Z", dots(7., 2.8, 45)); s.piece("M8 34C16 40 26 40 34 28L42 38C36 52 38 74 30 92L6 92C6 72 2 54 8 34Z", hatch(80, 5.6, 4.)); s.piece("M78 62C98 66 112 70 112 86L112 92L80 92C76 82 76 72 78 62Z", wide(-20, .1)); s.piece("M4 90L113 90C114 100 110 106 102 106L14 106C6 106 3 100 4 90Z", waves(0, 6.6, 4.8, 1.2, 14)); [(s.stroke(p, 8, True, False), s.stroke(p, 4., thin=False)) for p in ([(x, y), (x + 9, y - 14)] for x, y in ((42, 57), (53, 64), (64, 70)))]


def news(s):
    s.piece("M30 74L46 74L54 106C55 110 52 113 48 113L40 113C37 113 35 111 34 108Z", hatch(0, 5.4, 3.8)); s.piece("M22 42L74 12L74 104L22 78C10 76 8 70 8 60C8 50 10 44 22 42Z", rays(-10, 60, 74, .62)); s.piece("M22 42L34 35L34 84L22 78C10 76 8 70 8 60C8 50 10 44 22 42Z", wide(90, .08)); s.piece(disc(74, 58, 9.6, 47), wide(90, .12)); s.piece(disc(75, 58, 5, 34), hatch(0, 30, .1), gap=.2)
    for y0, y1 in ((34, 24), (58, 58), (82, 92)): s.piece(ribbon([(92, y0), (111, y1)], 8), wide(0, .03))


def books(s):
    for e in (1, -1):
        q = lambda p: [(59 + e * (x - 59), y) for x, y in path(p)]; s.piece(q("M59 54C74 40 98 40 114 48L114 108C98 100 74 100 59 112Z"), wide(0, .12)); s.piece(q("M59 50C74 36 94 36 108 42L108 100C94 94 74 94 59 106Z"), waves(-10 * e, 7.4, 5., 1., 60)); s.piece(q("M66 34L74 16L82 20L72 38Z"), wide(-60 * e, .03)); s.piece(q("M80 38L98 24L102 31L84 42Z"), wide(-40 * e, .03))
    s.piece(star(59, 27, 22, 10), wide(-40, .06)); s.stroke([(59, 52), (59, 106)], 3.2, True, False)


def recorder(s):
    s.piece(joined(arc(59, 48, 40, 0, 180), arc(59, 48, 32, 180, 0)), rays(59, 48, 46, .62)); s.piece(rr(53, 84, 65, 106, 1), wide(90, .06)); s.piece(rr(26, 101, 92, 113, 5), wide(0, .1)); s.piece(rr(34, 5, 84, 78, 25), cross(7.4, 5.6)); s.piece(rr(32, 42, 86, 54, 2), wide(0, .08)); s.piece("M34 54L84 54C84 70 74 78 59 78C44 78 34 70 34 54Z", hatch(90, 5.8, 4.2)); [s.piece(disc(x, 48, 6.6), rings(x, 48, 5, 3.4)) for x in (20, 98)]


def podcasts(s):
    s.piece(joined(arc(59, 60, 52, 180, 360), arc(59, 60, 39, 360, 180)), rays(59, 60, 62, .62)); s.piece(joined(arc(59, 60, 38, 200, 340), arc(59, 60, 31, 340, 200)), wide(0, .1))
    for e in (1, -1): q = lambda p: [(59 + e * (x - 59), y) for x, y in path(p)]; s.piece(q(rr(76, 52, 92, 108, 7)), hatch(0, 5.6, 4.)); s.piece(q("M90 50C108 50 114 64 114 80C114 96 108 110 90 110Z"), rings(59 + e * 31, 80, 6., 4.4))


def radio(s):
    s.piece([(48, 78), (58, 78), (84, 118), (20, 118)], cross(9, 6.6)); s.piece(rr(12, 110, 92, 119, 2), wide(0, .06)); q = lambda p: turned(path(p) + (0, 7), -40, (52, 55)); s.piece(q("M4 40C10 78 94 78 100 40Z"), waves(-40, 6., 4.2, 1.2, 22)); s.piece(q(disc(52, 40, 49, 13)), wide(-40, .14)); s.piece(q(disc(52, 41, 34, 6.4)), hatch(-40, 30, .1), gap=.2); s.piece(q([(48.6, 42), (55.4, 42), (54.4, 14), (49.6, 14)]), wide(50, .03), gap=1.4); c = q([(52, 10)])[0]; s.piece(disc(*c, 7), wide(-40, .04))
    for r in (15, 25): s.piece(ribbon(arc(*c, r, -72, -2), 6), rings(*c, 40, .1), wide(50, .02))


def tv(s):
    for a, b in (((55, 34), (30, 8)), ((63, 34), (90, 8))): s.piece(ribbon([a, b], 5.6), wide(45, .04)); s.piece(disc(*b, 5.4), wide())
    [s.piece([(x, 98), (x + 12, 98), (x + 10, 112), (x + 2, 112)], wide(90)) for x in (24, 82)]; s.piece(rr(5, 28, 113, 102, 11), hatch(0, 5.8, 4.)); s.piece(rr(13, 36, 89, 94, 7), hatch(0, 60, .1)); m = [wide(90, .04), hatch(-45, 5.4, 3.8), dots(6.4, 2.6), waves(90, 5.4, 3.8, 1., 10), hatch(0, 5.4, 3.8), wide(80, .2)]
    for i, f in enumerate(m): x = 16 + i * 11.8; s.piece(box(x, 39, x + 11.4, 91), f, gap=.1)
    s.piece(disc(101, 48, 6.4), rings(101, 48, 5, 3.6)); s.piece(disc(101, 66, 6.4), rings(101, 66, 5, 3.6))


def translate(s):
    s.piece("M16 6L62 6C68 6 72 10 72 16L72 52C72 58 68 62 62 62L34 62L18 78L20 62L16 62C10 62 6 58 6 52L6 16C6 10 10 6 16 6Z", wide(-24, .12)); [s.stroke(p, 6.4, True, False) for p in ([(24, 53), (39, 15), (54, 53)], [(30, 41), (48, 41)])]
    s.piece("M52 46L102 46C108 46 112 50 112 56L112 92C112 98 108 102 102 102L100 102L102 114L84 102L52 102C46 102 42 98 42 92L42 56C42 50 46 46 52 46Z", wide(-24, .06)); [s.stroke(p, 5.2, True, False) for p in ([(77, 51), (77, 60)], [(54, 63), (100, 63)], "M66 64C70 78 80 89 97 95", "M88 64C84 78 74 89 57 95")]


def school(s):
    q = lambda p: turned(p, 18, (59, 59)); s.piece(q(disc(59, 104, 9.4)), rings(*q([(59, 104)])[0], 5.4, 3.8)); s.piece(q("M50 36L50 14C50 2 68 2 68 14L68 36Z"), hatch(108, 5.6, 4.)); s.piece(q("M36 56C36 32 82 32 82 56C82 76 86 84 98 92L20 92C32 84 36 76 36 56Z"), waves(18, 7., 5., 2., 22)); s.piece(q(rr(14, 90, 104, 102, 5)), wide(18, .08)); s.piece(q(rr(44, 32, 74, 40, 3)), wide(18, .04))


def drawing(s):
    for a, x, m in ((-24, 59, hatch(45, 5.6, 4.)), (24, 59, waves(24, 5.8, 4.2, 1.4, 12)), (0, 59, wide(90, .12))):
        q = lambda p: turned(path(p) + (0, 6), a, (59, 104)); s.piece(q([(48, 25), (54, 4), (64, 4), (70, 25)]), wide(90 + a, .03)); s.piece(q(rr(45, 23, 73, 106, 2)), wide(a, .04)); s.piece(q(box(45, 38, 73, 94)), m)


def recipes(s):
    q = lambda p: turned(p, 24, (62, 60))
    s.piece(q(rr(56, -4, 68, 32, 5)), hatch(24, 5.4, 3.8)); w = "M62 30C40 44 40 66 52 86L72 86C84 66 84 44 62 30Z"; s.piece(q(w), hatch(0, 60, .1)); [s.stroke(q(p), 3.) for p in ("M61 34C44 46 44 66 54 84", "M61.4 34C54 48 54 66 58 84", "M62.6 34C70 48 70 66 66 84", "M63 34C80 46 80 66 70 84")]
    s.piece("M8 62L110 62C110 88 92 108 76 110L42 110C26 108 8 88 8 62Z", rings(59, 54, 7.4, 5.2)); s.piece(rr(4, 57, 114, 69, 6), wide(0, .08)); s.piece(rr(38, 105, 80, 114, 3), wide(0, .06))


def tickets(s):
    t = "M10 34L46 34C46 42 58 42 58 34L108 34L108 84L58 84C58 76 46 76 46 84L10 84Z"
    for a, dx, dy, m in ((-26, -2, -14, hatch(20, 8, 5.6)), (8, 1, 16, wide(8, .14))): q = lambda p: turned(path(p) + (dx, dy), a, (59 + dx, 59 + dy)); s.piece(q(t), m); s.stroke(q([(52, 44), (52, 76)]), 2.6, True, False)
    s.piece(q(star(82, 59, 18, 8)), hatch(0, 60, .1), gap=.1); s.piece(q(star(82, 59, 13, 6)), wide(-30, .03), gap=.6); [s.stroke(q([(x, 44), (x, 74)]), 4., True, False) for x in (20, 30, 40)]


def flashlight(s):
    s.piece(joined(arc(59, 34, 30, 180, 360), arc(59, 34, 22.6, 360, 180)), rays(59, 34, 30, .64)); s.piece("M36 34C40 20 78 20 82 34Z", wide(0, .08)); s.piece(rr(28, 32, 90, 42, 3), wide(0, .06)); s.piece("M34 42L84 42C94 56 94 76 84 90L34 90C24 76 24 56 34 42Z", rays(59, 68, 26, .62, inner=20)); s.piece("M59 47C66 58 74 66 72 76C70 86 48 86 46 76C44 66 54 60 59 47Z", wide(90, .06)); s.piece("M59 64C62 70 65 73 64 78C62 82 56 82 54 78C53 73 57 70 59 64Z", hatch(0, 60, .1), gap=.1); s.piece(rr(26, 88, 92, 99, 3), hatch(90, 5.6, 4.)); s.piece(rr(16, 98, 102, 113, 5), wide(0, .1))


def compass(s):
    c = (59, 59); s.piece(disc(*c, 43), rays(*c, 54, .66), holes=[disc(*c, 31)])
    for R, w, o in ((40, 13, 45), (55, 16, 0)):
        for a in range(4): b = a * 90 + o - 90; t = polar(c, R, b); s.piece([c, polar(c, w, b - 45), t], wide(b, .04), gap=.4); s.piece([c, polar(c, w, b + 45), t], hatch(b + 60, 5., 3.9), gap=.4)
    s.piece(disc(*c, 7), rings(*c, 5, 3.6))


def scanner(s):
    for a in range(4): s.piece(turned("M5 34L5 14C5 8 8 5 14 5L34 5L34 15L18 15C16 15 15 16 15 18L15 34Z", a * 90, (59, 59)), wide(a * 90 + 40, .06))
    for x, w, m in ((21, 10, wide(90)), (33, 7, wide(90, .05)), (42, 13, hatch(0, 5.4, 3.8)), (57, 7, wide(90, .05)), (66, 11, hatch(45, 5.4, 3.8)), (79, 7, wide(90, .05)), (88, 9, wide(90))): s.piece(rr(x, 24, x + w, 94, 1.4), m, gap=1.)
    s.piece(rr(4, 53, 114, 65, 5), wide(0, .04), gap=2.4)


def passwords(s):
    q = lambda p: turned(p, 45, (59, 59)); c = (59, 26); C = q([c])[0]; s.piece(q([(76, 88), (76, 97), (64, 97), (64, 104), (80, 104), (80, 114), (54, 114), (54, 50), (64, 50), (64, 88)]), wide(135, .08)); s.piece(q(rr(50, 54, 68, 63, 3)), wide(45, .05)); s.piece(disc(*C, 34), rays(*C, 30, .64, inner=26), holes=[disc(*C, 11)]); s.piece(disc(*C, 25.5), wide(-40, .06), holes=[disc(*C, 11)])
    for a in range(30, 390, 90): u = polar(C, 18.6, a); s.stroke(arc(*u, 3.6, a - 60, a + 200), 2.6, True, False)


def security(s):
    h = path("M59 5C74 15 92 18 108 18C110 60 100 94 59 114C18 94 8 60 10 18C26 18 44 15 59 5Z"); s.piece(h, follow(8.6, 5.)); i = (h - (59, 58)) * .84 + (59, 58)
    for b, m in ((box(0, 0, 59, 56), scales(14, 0, 5)), (box(59, 0, 118, 56), wide(-40, .1)), (box(0, 56, 59, 118), hatch(-45, 6.2, 4.4)), (box(59, 56, 118, 118), waves(0, 6.4, 4.6, 1.8, 16))): s.piece(b, m, clip=i)


def assistant(s):
    s.piece("M34 92L84 92L98 108C99 112 97 114 94 114L24 114C21 114 19 112 20 108Z", hatch(90, 6., 4.4)); s.piece(rr(28, 84, 90, 96, 4), wide(0, .06)); c = (59, 48); s.piece(disc(*c, 43), waves(-24, 7., 4.8, 4., 46)); s.piece(disc(*c, 43), wide(-30, .1), clip="M8 70C30 50 50 84 74 62C92 48 98 62 110 56L110 100L8 100Z")
    for x, y, r in ((68, 34, 17), (38, 50, 10), (84, 56, 8)): s.piece(star(x, y, r, r * .46), wide(-40, .02), gap=1.8)
    s.stroke(arc(*c, 36, 190, 238), 4.4)


def search(s):
    c = (66, 46); o = lambda p: path(p) + (18, -2); q = lambda p: turned(p, 45, c); s.piece(q(rr(59, 84, 73, 126, 6)), hatch(45, 6., 4.4)); s.piece(q(rr(61, 77, 71, 90, 1)), wide(135)); s.piece(disc(*c, 43), rays(*c, 54, .62, inner=33)); s.piece(disc(*c, 33), hatch(-45, 7.4, 3.6)); s.piece(o("M20 72C14 40 40 18 76 22C80 56 56 80 26 72Z"), wide(-45, .08), clip=disc(*c, 32)); s.stroke(o([(20, 78), (70, 27)]), 3.6, True); [s.stroke(o(p), 2.4, True) for p in ([(32, 65), (30, 46)], [(42, 55), (40, 33)], [(53, 44), (52, 26)], [(32, 65), (51, 67)], [(42, 55), (63, 56)], [(53, 44), (72, 43)])]


def downloads(s):
    s.piece("M46 4L72 4L72 42L94 42L59 82L24 42L46 42Z", hatch(90, 6.6, 4.8)); s.piece("M6 66L24 66L24 92L94 92L94 66L112 66L112 104C112 110 108 113 103 113L15 113C10 113 6 110 6 104Z", wide(0, .14))


def cloud(s):
    p = "M26 100C8 100 2 86 6 74C9 64 17 60 24 60C20 42 32 30 46 30C50 30 54 31 57 33C62 18 78 14 90 22C100 28 103 40 100 50C112 54 118 66 114 80C111 92 102 100 90 100Z"; s.piece(p, wide(-12, .13))
    for x, y, r, a, e in ((78, 44, 15, 200, 1), (42, 56, 14, 20, 1), (90, 78, 12.5, 180, 1), (24, 80, 11, 10, 1), (58, 84, 10.5, 200, 1)): u = np.linspace(0, 1, 60); s.stroke([(x + r * (1 - .84 * v) * math.cos(math.radians(a + 560 * v)), y + r * (1 - .84 * v) * math.sin(math.radians(a + 560 * v))) for v in u], 3.4, True)


def home(s):
    s.piece([(80, 12), (94, 12), (94, 46), (80, 46)], hatch(0, 5.6, 4.)); s.piece(rr(16, 52, 102, 112, 1), hatch(0, 6.8, 5., long=17)); s.piece("M59 6L114 58L106 66L12 66L4 58Z", scales(15, 0, 5)); s.piece([(4, 58), (12, 66), (106, 66), (114, 58), (112, 74), (6, 74)], wide(0, .06)); s.piece("M28 112L28 90C28 78 50 78 50 90L50 112Z", hatch(90, 6, 4.4)); s.dot(45, 98, 2.4, True); s.piece(rr(62, 80, 92, 102, 1.4), wide(-30, .04), gap=2.); [s.stroke(p, 3., True, False) for p in ([(77, 80), (77, 102)], [(62, 91), (92, 91)])]


def people(s):
    def one(x, y, z, m, h): q = lambda p: path(p) * z + (x, y); s.piece(q("M-31 46C-31 22 -20 14 0 14C20 14 31 22 31 46Z"), m); s.piece(q(disc(0, -6, 17.4)), wide(-40, .08)); s.piece(q("M-18 -6C-20 -30 20 -30 18 -6C10 -14 -4 -16 -18 -6Z"), h)
    one(28, 58, .82, hatch(-45, 6., 4.2), hatch(20, 5, 3.4)); one(90, 58, .82, dots(7., 2.8), wide(20, .3)); one(59, 60, 1.12, waves(0, 6.8, 4.8, 1.8, 18), waves(20, 5, 3.4, 1, 10))


def plants(s):
    s.piece(ribbon("M59 62C61 82 58 98 59 113", 8), wide(90, .06)); s.piece("M60 104C64 84 84 78 104 82C98 102 80 110 60 104Z", hatch(60, 5.6, 4.)); s.piece("M58 108C50 90 34 84 14 90C22 106 40 114 58 108Z", hatch(-60, 5.6, 4.)); c = (59, 42)
    for n, r, o, m in ((12, 38, 15, wide(0, .22)), (12, 35, 0, wide(0, .04))):
        for a in range(n): b = a * 30 + o; s.piece(turned(path(f"M12 0C18 -11 {r - 6} -10 {r} 0C{r - 6} 10 18 11 12 0Z") + c, b, c), wide(b, .24 if o else .05), gap=1.)
    s.piece(disc(*c, 19), dots(5.8, 2.3))


def sleep(s):
    s.piece("M4 96C30 90 80 102 114 92L114 104C84 112 30 102 4 107Z", waves(0, 5.6, 4., 1.2, 40)); s.piece([(48, 96), (70, 96), (66, 114), (52, 114)], hatch(90, 5.4, 3.8)); s.piece("M59 6C82 6 96 22 96 50C96 80 80 98 59 98C38 98 22 80 22 50C22 22 36 6 59 6Z", scales(12, 0, 5)); s.piece("M22 48C16 70 24 88 40 96C48 80 44 58 22 48Z", hatch(60, 5.4, 4.)); s.piece("M96 48C102 70 94 88 78 96C70 80 74 58 96 48Z", hatch(120, 5.4, 4.)); s.piece("M59 34C64 14 82 6 98 4C98 40 86 56 72 56C64 56 60 50 59 44C58 50 54 56 46 56C32 56 20 40 20 4C36 6 54 14 59 34Z", wide(-60, .06))
    for x in (42, 76): s.stroke(arc(x, 34, 9.4, 15, 165), 4., True); [s.stroke([polar((x, 34), 9.4, a), polar((x, 34), 14.6, a)], 2., True) for a in (40, 90, 140)]
    s.piece([(54, 42), (64, 42), (59, 54)], wide(90, .02), gap=1.8); [s.piece(rr(x - 5, 90, x + 5, 102, 4), wide(90, .03)) for x in (47, 71)]


def calm(s):
    c = (54, 68); g = .175; f = math.radians(38); R = lambda t: 58 * math.exp(g * (t - 2 * math.pi)); P = lambda t, r: (c[0] + r * math.cos(t + f), c[1] - r * math.sin(t + f)); I = lambda t: R(t - 2 * math.pi); e = 2 * math.pi - 1.75
    def part(t0, t1, m, bow):
        z = np.linspace(t0, t1, 24); w = np.linspace(0, 1, 12)[1:-1]; side = lambda t: [P(t + bow * math.sin(math.pi * v), R(t) * (1 - v) + I(t) * v) for v in w]; s.piece([P(t, R(t)) for t in z] + side(t1) + [P(t, I(t)) for t in z[::-1]] + side(t0)[::-1], m, gap=.7)
    s.piece(disc(*c, 12)); T = [e]
    while T[-1] > -3.6: T.append(T[-1] - .52)
    for i, (b, a) in enumerate(zip(T, T[1:])): part(a, b, wide(20 * i, .05) if i % 2 or i > 6 else rings(*c, 5.4, 4.), -.22)
    part(e, 2 * math.pi, rays(*c, 40, .66, inner=16), -.22); s.dot(*c, 3.6)


def sports(s):
    c = (59, 59); D = disc(*c, 53); s.piece(D, wide(-35, .1)); g = [polar(c, 19, a) for a in range(-90, 270, 72)]; s.piece(g, hatch(0, 5.4, 2.2), gap=1.)
    for i, a in enumerate(range(-90, 270, 72)):
        u, v = polar(c, 37, a), polar(c, 39, a + 36); s.stroke([g[i], u], 3., True, False); L, Q = polar(c, 45, a - 15), polar(c, 45, a + 15); s.piece([u, Q, polar(c, 60, a + 13), polar(c, 60, a - 13), L], hatch(a, 5.4, 2.2), clip=D, gap=1.); s.stroke([Q, polar(c, 40.5, a + 36), polar(c, 45, a + 57)], 3., True, False); s.stroke([polar(c, 40.5, a + 36), polar(c, 40, a + 36)], 3., True, False)


def work(s):
    s.piece("M38 34L38 18C38 11 42 8 48 8L70 8C76 8 80 11 80 18L80 34L71 34L71 19C71 17 70 16 68 16L50 16C48 16 47 17 47 19L47 34Z", hatch(0, 5.2, 3.8)); s.piece(rr(5, 30, 113, 108, 8), cross(8.6, 6.4, 20)); s.piece("M5 38C5 33 8 30 13 30L105 30C110 30 113 33 113 38L113 60C96 72 78 74 59 74C40 74 22 72 5 60Z", wide(-4, .12)); s.piece(rr(48, 62, 70, 86, 4), wide(-30, .04), gap=2.); s.dot(59, 71, 3.6, True); s.stroke([(59, 71), (59, 79)], 3., True, False)


def gifts(s):
    s.piece(rr(12, 56, 106, 112, 2), dots(9.4, 3.8)); s.piece(rr(48, 56, 70, 112, 1), wide(90, .08)); s.piece(rr(5, 38, 113, 60, 3), hatch(-45, 7., 5.)); s.piece(rr(47, 38, 71, 60, 1), wide(90, .06))
    for e in (1, -1): q = lambda p: [(59 + e * (x - 59), y) for x, y in path(p)]; s.piece(q("M62 30C70 6 100 0 104 16C108 32 84 40 62 36Z"), rays(59, 32, 34, .62)); s.piece(q("M72 28C78 16 92 12 94 19C95 27 84 31 72 30Z"), hatch(0, 60, .1), gap=.1)
    s.piece(rr(50, 23, 68, 41, 5), wide(-30, .04))


def tasks(s):
    s.piece([(34, 70), (56, 78), (44, 114), (34, 102), (18, 106)], hatch(-70, 5.8, 4.2)); s.piece([(84, 70), (62, 78), (74, 114), (84, 102), (100, 106)], hatch(70, 5.8, 4.2)); c = (59, 48); s.piece(gear(*c, 44, 16, 4, 0, .5), rays(*c, 48, .62, inner=30)); s.piece(disc(*c, 31), wide(-35, .08)); s.stroke([(43, 48), (55, 61), (77, 34)], 9.4, True, False)


def meetings(s):
    s.piece(ribbon("M58 44C58 28 62 22 70 20", 6), wide(70, .04)); s.piece(turned(rr(66, 8, 90, 26, 8), -14, (78, 17)), cross(6.4, 4.8)); s.piece([(26, 56), (92, 56), (84, 104), (34, 104)], hatch(90, 6.6, 4.8)); s.piece([(16, 40), (102, 40), (110, 58), (8, 58)], wide(0, .1)); s.piece(rr(22, 101, 96, 113, 3), wide(0, .06)); s.piece(disc(59, 80, 14), rays(59, 80, 16, .64, inner=6)); s.piece(disc(59, 80, 6), wide())


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Sheet(w=134, h=134, o=8, tone=.92 + ORDER.index(job) * 10 / 61); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.open < .45: raise ValueError(f"{job}: only {s.open:.0%} scratched open")
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Rainbow Scratch", has=JOBS, draw=draw, halo=.95)
