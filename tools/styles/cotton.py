"""White Thread, drawn anew: small things sewn from dark blue linen, stitched all over in white cotton, with cord, buttons and one red thread. Drawn with needle.py. Needs numpy and Pillow."""
from needle import *


def phone():
    b = Sewn(); b.cord("M88 92C98 98 106 90 101 82C96 76 90 84 97 88", 2.4)
    b.cloth("M36 34C40 30 68 30 72 34C76 50 92 66 96 88C97 98 92 102 84 102L24 102C16 102 11 98 12 88C16 66 32 50 36 34Z", net(16, 14, 2, 3), bend=(54, 70, 54, None))
    b.cloth(disc(54, 72, 19), None, color=DEEP, puff=3, w=1.8); [b.knot(54 + 12.4 * math.cos(math.radians(a)), 72 + 12.4 * math.sin(math.radians(a)), 2.5) for a in range(-250, 71, 40)]; b.button(54, 72, 5.4, RED, COTTON, 20)
    b.cloth("M6 30C2 12 22 4 54 4C86 4 106 12 102 30C101 40 80 42 78 33C77 26 68 24 54 24C40 24 31 26 30 33C28 42 7 40 6 30Z", full, puff=5, at=(54, 18)); return b


def messages():
    b = Sewn(); b.cloth("M70 56L104 40L106 52L98 56L104 64L76 74Z", zig(8, 4, 2), ang=-10, puff=3)
    b.cloth("M22 30C28 12 52 8 62 24C70 38 82 44 88 56C94 78 74 96 50 94C26 92 14 72 18 50C19 42 20 36 22 30Z", net(14, 12, 2, 2), puff=9, bend=(52, 56, 48, 50))
    b.cloth("M44 48C62 42 82 54 90 74C74 82 46 80 40 62C38 56 40 50 44 48Z", full, ang=18, puff=4); b.cloth(disc(40, 29, 5.6), None, color=DEEP, puff=2, w=1.3); b.knot(39.4, 28.6, 2.2); b.cloth("M22 27L5 32L20 40Z", full, cw=1.2, ch=1.9, puff=2, w=1.6, margin=.6); b.cord("M7 33C2 44 12 52 8 62C4 72 12 78 9 86", 2.4, RED); b.fray(9, 86, 90, 6, 9, 1., RED); [b.cord([(x, 94), (x - 1, 104), (x - 7, 104)], 2) for x in (46, 60)]; return b


def mail():
    b = Sewn(); b.cloth("M6 26L102 26C104 26 104 28 104 30L104 88C104 91 102 92 100 92L8 92C5 92 4 91 4 88L4 30C4 28 4 26 6 26Z", zig(12, 6, 2), puff=5, at=(54, 61))
    b.cloth("M4 28C4 24 8 22 12 22L96 22C100 22 104 24 104 28L60 64C56 67 52 67 48 64Z", full, puff=4, at=(54, 40)); b.cord("M54 58C30 70 34 90 54 88C74 90 80 72 54 58", 2.2, RED); b.cord("M54 60C46 74 50 90 44 101", 2.2, RED); b.fray(44, 100, 100, 6, 7, 1., RED); b.button(54, 58, 7.5, thread=RED, ang=-20); return b


def camera():
    b = Sewn(); b.cord("M12 44C-2 14 34 2 54 4C74 2 110 14 96 44", 3.4); b.cloth("M32 36L38 24C39 22 40 21 42 21L66 21C68 21 69 22 70 24L76 36Z", full, puff=3, w=1.8); b.cloth("M80 34L80 29C80 27 82 26 84 26L92 26C94 26 95 27 95 29L95 34Z", None, color=RED, puff=2, w=1.5, thread=RED)
    b.cloth("M12 34L96 34C102 34 104 37 104 42L104 90C104 97 101 100 95 100L13 100C7 100 4 97 4 90L4 42C4 37 6 34 12 34Z", spots(8, 12, 2), puff=5, at=(54, 67)); b.cloth(disc(54, 66, 27), full, puff=5, w=2.2); b.cloth(disc(54, 66, 17.5), None, color=DEEP, puff=4, w=1.7); c = [(54 + q * math.cos(math.radians(a)), 66 + q * math.sin(math.radians(a))) for q, a in ((4, 0), (12.6, 0))]
    [b.line([(54 + 6.5 * math.cos(a), 66 + 6.5 * math.sin(a)), (54 + 13 * math.cos(a), 66 + 13 * math.sin(a))], 1.5) for a in np.arange(12) * math.pi / 6]; b.button(54, 66, 5); return b


def browser():
    b = Sewn(); b.cord("M54 12C44 4 50 0 54 0C58 0 64 4 54 12", 2.2); g = (54, 58, 47, 47); lands = ["M20 28C30 14 52 10 58 20C60 30 48 32 46 40C44 50 34 48 30 56C22 58 12 48 20 28Z", "M34 62C46 58 56 66 52 76C48 86 44 96 38 94C32 84 28 70 34 62Z", "M66 30C78 22 94 34 98 50C100 62 92 78 84 82C74 80 78 66 70 60C60 56 58 38 66 30Z"]
    b.cloth(disc(54, 58, 46), rows(1, 5), cw=1.5, ch=2.4, puff=11, bend=g, parts=[(q, full) for q in lands])
    b.line([(76, 44), (91, 15)], 1.3); b.knot(91.5, 14, 5.6, RED); return b


def photos():
    b = Sewn(); r = lambda p: turned(p, 9, (62, 50)); b.cloth(r(box(28, 14, 100, 74)), half, ang=9, puff=2, high=.6)
    f = lambda p: turned(p, -5, (48, 62)); b.cloth(f(box(6, 28, 88, 98)), full, ang=-5, puff=2, high=.7, w=2., cw=1.5, ch=2.4); w = f(box(15, 37, 79, 89)); hill = f("M15 78L34 56L46 68L60 48L79 72L79 89L15 89Z"); b.cloth(w, None, ang=-5, puff=1.5, high=.4, w=1.6, margin=1.2, shade=.3, ch=2.2, cw=1.4, parts=[(hill, zig(8, 4, 2)), (f(disc(32, 49, 8)), full, RED)])
    b.line(f("M15 78L34 56L46 68L60 48L79 72"), 1.7); [b.fray(*f([q])[0], a, 5, 7, 1.) for q, a in (((6, 98), 130), ((88, 98), 45))]; return b


def calendar():
    b = Sewn(); b.cord("M14 16L54 2L94 16", 2.2); b.cloth(box(10, 16, 98, 100), rows(1, 3), puff=2.5, at=(54, 58), high=.6, w=2.); b.cloth("M6 13L102 13C106 13 106 23 102 23L6 23C2 23 2 13 6 13Z", full, puff=3, w=1.7)
    for j in range(3):
        for i in range(3):
            x, y = 16 + i * 26.5, 29 + j * 23.5; hot = (i, j) == (1, 1)
            b.cloth(f"M{x} {y}L{x+23} {y}L{x+23} {y+16}C{x+23} {y+19} {x+21} {y+20} {x+19} {y+20}L{x+4} {y+20}C{x+2} {y+20} {x} {y+19} {x} {y+16}Z", None, color=RED if hot else DEEP, puff=2.5, w=1.8)
    return b


def music():
    b = Sewn(); [(b.line(q, 4.2), b.cloth(disc(*q[1], 8), full, puff=5, w=1.6, cw=1.3, ch=2)) for q in ([(46, 40), (12, 12)], [(62, 40), (96, 12)])]
    low = arc(54, 84, 42, 0, 180, 15); b.cloth(joined([(8, 44), (100, 44)], low), seeds, puff=4, bend=(54, 70, 50, None), at=(54, 72)); X = np.linspace(-80, 80, 8); a = [(54 + 43.5 * math.sin(math.radians(q)), 51 + 12 * math.cos(math.radians(q))) for q in X]; d = [(54 + 40 * math.sin(math.radians(q)), 80 + 14 * math.cos(math.radians(q))) for q in X]
    b.cord([d[k] if k % 2 else a[k] for k in range(8)], 2.4, RED); b.cord(low, 3.6); b.cloth(disc(54, 44, 46, 14), full, puff=4, cw=1.5, ch=2.1, w=3.); return b


def weather():
    b = Sewn(); c = (68, 41); [b.cord([(c[0] + 27 * math.cos(a), c[1] + 27 * math.sin(a)), (c[0] + 37 * math.cos(a), c[1] + 37 * math.sin(a))], 3.4, RED) for a in np.radians(np.arange(210, 391, 30))]; b.cloth(disc(*c, 24), full, puff=8, bend=(*c, 26, 26))
    for x, y in ((28, 88), (52, 95), (76, 88)): b.line([(x, 74), (x, y)], 1.2); b.cloth(f"M{x} {y-6}C{x+3} {y} {x+6} {y+3} {x+6} {y+6}C{x+6} {y+13} {x-6} {y+13} {x-6} {y+6}C{x-6} {y+3} {x-3} {y} {x} {y-6}Z", full, cw=1.2, ch=2., puff=3, w=1.4, margin=.6)
    b.cloth("M22 80C6 80 2 70 4 62C6 53 14 50 21 52C22 38 34 30 46 34C54 36 58 41 60 48C70 42 82 48 83 57C94 56 100 62 99 70C98 77 92 80 86 80Z", spots(10, 12, 2), puff=8, at=(52, 58)); return b


def settings():
    b = Sewn(); c = (50, 58); t = []
    for k in range(8):
        for q, z in ((-15, 35), (-10, 45), (10, 45), (15, 35)): a = math.radians(k * 45 + q); t.append((c[0] + z * math.cos(a), c[1] + z * math.sin(a)))
    b.cloth(t, net(14, 12, 2, 3), puff=8, at=c); b.cloth(disc(*c, 19), full, puff=5, w=2.); b.button(*c, 9, ang=30)
    for x, y, x2, y2, k in ((68, 34, 92, 8, RED), (76, 47, 101, 30, COTTON), (55, 28, 66, 6, COTTON)): b.line([(x, y), (x2, y2)], 1.5); b.knot(x2, y2, 5.4, k)
    return b


def home():
    b = Sewn(); b.cord("M54 10C46 2 50 0 54 0C58 0 62 2 54 10", 2.2); b.cloth("M16 46L92 46L92 97C92 100 90 102 87 102L21 102C18 102 16 100 16 97Z", spots(10, 12, 2), puff=5, at=(54, 74)); b.cloth("M42 102L42 78C42 62 66 62 66 78L66 102Z", None, color=RED, puff=3, w=2., thread=RED); b.knot(61, 84, 2.2)
    for x in (22, 73): b.cloth(box(x, 62, x + 13, 76), full, cw=1.2, ch=2., puff=2, w=1.5, margin=.7)
    b.cloth("M54 8C57 8 59 9 61 11L104 47C108 51 105 55 101 55L7 55C3 55 0 51 4 47L47 11C49 9 51 8 54 8Z", zig(10, 5, 3), puff=5, at=(54, 34)); return b


def passwords():
    b = Sewn(); r = lambda p: turned(p, 40, (54, 54)); b.cloth(r("M48 40L60 40L60 101C60 106 48 106 48 101L30 101L30 90L40 90L40 85L32 85L32 74L48 74Z"), full, ang=40, puff=4); b.cloth(r(disc(54, 22, 25)), half, ang=40, at=r([(54, 22)])[0], puff=7); b.cloth(r(disc(54, 21, 10)), None, color=DEEP, puff=1.5, w=2.)
    h = r([(54, 21)])[0]; b.cord(f"M{h[0]} {h[1]}C{h[0]+8} {h[1]+4} 90 44 89 64", 2.6, RED); b.fray(89, 68, 90, 9, 24, 1.8, RED, 34); b.knot(89, 67, 5, RED); b.cord([(84.6, 75), (93.4, 75)], 1.9); return b


THINGS = {f.__name__: f for f in (phone, messages, camera, browser, mail, photos, calendar, music, weather, settings, home, passwords)}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="White Thread", has=JOBS, draw=draw, halo=.95)
