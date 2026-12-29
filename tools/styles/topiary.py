"""Topiary: things clipped from living hedge, with flowers for the second color. Drawn with shears.py. Needs numpy and Pillow."""
from shears import *


def rr(x0, y0, x1, y1, r): return joined(arc(x0 + r, y0 + r, r, 180, 270), arc(x1 - r, y0 + r, r, 270, 360), arc(x1 - r, y1 - r, r, 0, 90), arc(x0 + r, y1 - r, r, 90, 180))
def polar(c, r, a): return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def phone():
    b = Hedge(); b.bush("M36 40L72 40C76 54 92 66 98 82C101 96 98 103 90 103L18 103C10 103 7 96 10 82C16 66 32 54 36 40Z", BOX, plane=9, cuts=[("M22 95L86 95", 1.8)])
    b.bush("M3 32C6 8 32 5 54 5C76 5 102 8 105 32C106 42 102 47 92 47C82 47 79 43 78 35C76 28 68 26 54 26C40 26 32 28 30 35C29 43 26 47 16 47C6 47 2 42 3 32Z", COPPER, plane=8, twigs=1); b.bush(disc(54, 70, 20), YEW, high=.7, plane=4); b.ring(54, 70, 14, 9, 5, "daisy", WHITE); b.bloom(54, 70, 6.4, "rose", PINK, 1); return b


def messages():
    b = Hedge(); b.stem([(60, 56), (60, 96)], 6.5); b.pot(60, 88, 107, 34); b.bush("M20 4L88 4C98 4 104 10 104 20L104 46C104 57 98 63 88 63L48 63L24 84L28 63L20 63C10 63 4 57 4 46L4 20C4 10 10 4 20 4Z", PRIVET, plane=8); [b.bloom(x, 33.5, 10.4, "rose", RED, k) for k, x in enumerate((27, 54, 81))]; return b


def camera():
    b = Hedge(); b.bush("M30 36L40 15L68 15L78 36Z", YEW, plane=6); b.bush(rr(82, 21, 98, 38, 2), COPPER, plane=4); b.bush(rr(4, 31, 104, 99, 6), YEW, plane=8, twigs=1); b.bush(disc(54, 65, 28), BOX, plane=7, high=1.2, bloom=("four", LAVENDER, 3.7, .95)); b.bush(disc(54, 65, 13), YEW, high=1.1); b.bloom(54, 65, 8.6, "rose", PINK, 2); b.bloom(18, 45, 5.6, "daisy", WHITE, 1); return b


def browser():
    b = Hedge(); b.stem([(54, 78), (54, 96)], 7); b.pot(54, 88, 107, 38); b.bush(disc(54, 44, 42), YEW, deep=42, bloom=("four", BLUE, 3.6, .94))
    for q in ("M18 28C28 10 50 4 56 12C58 22 46 26 44 34C40 44 32 40 28 48C20 50 12 40 18 28Z", "M36 54C48 50 56 58 52 68C48 78 44 84 38 82C32 76 30 62 36 54Z", "M66 22C78 14 88 26 91 40C92 54 86 66 79 70C71 68 75 58 68 52C58 46 58 30 66 22Z"): b.bush(q, BOX, plane=4, shade=.5)
    return b


def mail():
    b = Hedge(); b.stem([(54, 66), (54, 106)], 8); b.bush("M32 105C34 94 44 96 54 95C64 94 74 96 77 105Z", BOX, deep=8); b.bush("M26 17L82 17C97 17 105 28 105 44L105 73L26 73Z", COPPER, plane=9, twigs=1); b.bush("M3 73L3 41C3 26 12 17 26 17C40 17 49 26 49 41L49 73Z", COPPER, plane=5)
    b.bush(turned(rr(8, 40, 44, 64, 1), -5, (26, 52)), OLIVE, plane=3, bloom=("daisy", WHITE, 4.6, 1.4)); b.stem([(82, 50), (82, 3)], 3.6); b.bush("M83 1L107 1L107 25L83 25Z", BOX, plane=4, bloom=("rose", RED, 5.6, 1.4)); return b


def photos():
    b = Hedge(); b.stem([(30, 90), (24, 107)], 5); b.stem([(78, 90), (84, 107)], 5); b.bush(rr(4, 5, 104, 97, 4), OLIVE, plane=7, high=1.1, twigs=1); b.bush(box(19, 20, 89, 82), YEW, plane=2, high=.4, bloom=("four", "#7FB2F4", 3.6, .82)); b.bush("M19 82L19 63C31 47 43 48 52 60C62 42 78 42 89 58L89 82Z", BOX, deep=15); b.bush("M19 82C35 68 70 68 89 76L89 82Z", PRIVET, deep=9); [b.bloom(37, 36, 9.5, "rose", SUN, 1)]; return b


def calendar():
    b = Hedge(); b.bush("M9 24L99 24L100 91L8 91Z", PRIVET, plane=6); b.bush("M6 13L102 13L103 41L5 41Z", BOX, plane=5, bloom=("rose", PINK, 5.8, 1.1)); b.trough(8, 100, 90, 106); [b.stem([(x, 3), (x, 24)], 6) for x in (30, 78)]
    [b.bloom(27 + i * 27, 51.5 + j * 14, 6 if (i, j) != (1, 1) else 8.2, "daisy" if (i, j) != (1, 1) else "rose", WHITE if (i, j) != (1, 1) else RED, i + j * 3) for i in range(3) for j in range(3)]; return b


def music():
    b = Hedge(); b.stem([(38, 84), (38, 24)], 5.5); b.stem([(94, 74), (94, 14)], 5.5); b.bush("M34 22L98 5L98 25L34 42Z", BOX, plane=6, twigs=1); [b.bush(turned(disc(x, y, 22, 17), -18, (x, y)), YEW, bloom=("four", LAVENDER, 3.7, .94)) for x, y in ((24, 86), (80, 76))]; return b


def weather():
    b = Hedge(); b.stem("M54 40L54 90C54 106 73 106 73 91", 5); b.stem([(54, 12), (54, 2)], 4)
    for q, c, h in (("M4 54C5 28 26 10 54 8C42 18 32 34 30 54C22 46 12 46 4 54Z", COPPER, 1.), ("M104 54C103 28 82 10 54 8C66 18 76 34 78 54C86 46 96 46 104 54Z", COPPER, 1.), ("M30 54C32 32 44 14 54 8C64 14 76 32 78 54C70 46 62 46 54 54C46 46 38 46 30 54Z", PRIVET, 1.)): b.bush(q, c, deep=13, high=h, shade=.5)
    for x, y, k in ((20, 77, 1.), (39, 88, .9), (90, 77, 1.05)): b.bush(path(f"M0 -17C6 -7 11.5 -1 11.5 5C11.5 16 -11.5 16 -11.5 5C-11.5 -1 -6 -7 0 -17Z") * k + (x, y), YEW, deep=12, bloom=("four", BLUE, 3.5, 1.4))
    return b


def settings():
    b = Hedge(); b.stem([(54, 64), (54, 96)], 7); b.pot(54, 88, 107, 36); c = (54, 42); t = [polar(c, z, k * 45 + q + 22.5) for k in range(8) for q, z in ((-15, 29), (-11.5, 41), (11.5, 41), (15, 29))]; b.bush(t, YEW, plane=6, holes=[disc(*c, 10)]); b.ring(*c, 19.5, 5, 6.4, "rose", ORANGE); return b


def coffee():
    b = Hedge(); [b.vine(q, 9, OLIVE) for q in ("M34 34C22 24 46 18 34 3", "M58 34C46 24 70 16 58 1")]; b.bush(disc(82, 58, 20), COPPER, holes=[disc(82, 58, 10)], deep=8); b.bush("M8 36L84 36C86 62 76 84 62 92L30 92C16 84 6 62 8 36Z", COPPER, deep=30); b.bush(disc(46, 37, 38, 9), YEW, plane=3, high=.6, bloom=("four", WHITE, 3.9, 1.4)); b.bush("M2 92C20 88 86 88 106 92C104 102 90 106 54 106C18 106 4 102 2 92Z", BOX, plane=5); return b


def pets():
    b = Hedge(); b.vine("M70 98C90 104 106 94 102 76C99 62 86 58 90 44C92 36 99 34 103 37", 12, BOX); b.bush("M34 42C28 54 30 66 32 78L30 103L78 103C92 100 94 78 84 62C76 50 64 46 58 38Z", BOX, deep=26); b.bush("M54 103C46 92 50 72 66 68C82 66 92 80 90 94C89 101 85 104 78 104Z", BOX, deep=18, shade=.45); b.bush("M30 62L43 62L41 96C42 103 39 105 34 105L22 105C17 104 18 98 26 97Z", BOX, deep=7, shade=.45)
    b.bush("M42 22L57 1L62 28Z", BOX, plane=4); b.bush("M22 22L27 1L42 16Z", BOX, plane=4); b.bush("M17 34C16 32 18 30 20 28C21 17 30 11 41 11C54 11 63 20 63 31C63 43 54 51 42 51C34 51 28 49 24 45C18 44 15 39 17 34Z", BOX, deep=19); b.bloom(38, 55, 6.6, "daisy", WHITE, 1); b.bloom(49, 53, 5.4, "daisy", WHITE, 3); return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("rr", "polar", "draw")}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="Topiary", has=JOBS, draw=draw, halo=.95)
