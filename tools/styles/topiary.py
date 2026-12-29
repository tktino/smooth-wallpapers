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
    b = Hedge(); b.stem([(54, 78), (54, 96)], 7); b.stone(54, 87, 107, 40); b.bush(disc(54, 44, 42), YEW, deep=42, bloom=("four", BLUE, 3.6, .94))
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
    b = Hedge(); b.stem([(35, 80), (35, 30)], 7); b.stem([(93, 72), (93, 20)], 7); b.bush("M29 22L100 5L100 33L29 50Z", BOX, plane=7, twigs=1); [b.bush(turned(disc(x, y, 25, 20), -18, (x, y)), YEW, bloom=("four", LAVENDER, 3.8, 1.2)) for x, y in ((26, 83), (81, 74))]; return b


def weather():
    b = Hedge(); b.stem("M54 40L54 90C54 106 73 106 73 91", 5); b.stem([(54, 12), (54, 2)], 4)
    for q, c, h in (("M4 54C5 28 26 10 54 8C42 18 32 34 30 54C22 46 12 46 4 54Z", COPPER, 1.), ("M104 54C103 28 82 10 54 8C66 18 76 34 78 54C86 46 96 46 104 54Z", COPPER, 1.), ("M30 54C32 32 44 14 54 8C64 14 76 32 78 54C70 46 62 46 54 54C46 46 38 46 30 54Z", PRIVET, 1.)): b.bush(q, c, deep=13, high=h, shade=.5)
    for x, y, k in ((20, 77, 1.), (39, 88, .9), (90, 77, 1.05)): b.bush(path(f"M0 -17C6 -7 11.5 -1 11.5 5C11.5 16 -11.5 16 -11.5 5C-11.5 -1 -6 -7 0 -17Z") * k + (x, y), YEW, deep=12, bloom=("four", BLUE, 3.5, 1.4))
    return b


def settings():
    b = Hedge(); b.stem([(54, 64), (54, 96)], 7); b.tub(35, 73, 88, 106); c = (54, 42); t = [polar(c, z, k * 45 + q + 22.5) for k in range(8) for q, z in ((-15, 29), (-11.5, 41), (11.5, 41), (15, 29))]; b.bush(t, YEW, plane=6, holes=[disc(*c, 10)]); b.ring(*c, 19.5, 5, 6.4, "rose", ORANGE); return b


def coffee():
    b = Hedge(); [b.vine(q, 9, OLIVE) for q in ("M34 34C22 24 46 18 34 3", "M58 34C46 24 70 16 58 1")]; b.bush(disc(82, 58, 20), COPPER, holes=[disc(82, 58, 10)], deep=8); b.bush("M8 36L84 36C86 62 76 84 62 92L30 92C16 84 6 62 8 36Z", COPPER, deep=30); b.bush(disc(46, 37, 38, 9), YEW, plane=3, high=.6, bloom=("four", WHITE, 3.9, 1.4)); b.bush("M2 92C20 88 86 88 106 92C104 102 90 106 54 106C18 106 4 102 2 92Z", BOX, plane=5); return b


def pets():
    b = Hedge(); b.vine("M70 98C90 104 106 94 102 76C99 62 86 58 90 44C92 36 99 34 103 37", 12, BOX); b.bush("M34 42C28 54 30 66 32 78L30 103L78 103C92 100 94 78 84 62C76 50 64 46 58 38Z", BOX, deep=26); b.bush("M54 103C46 92 50 72 66 68C82 66 92 80 90 94C89 101 85 104 78 104Z", BOX, deep=18, shade=.45); b.bush("M30 62L43 62L41 96C42 103 39 105 34 105L22 105C17 104 18 98 26 97Z", BOX, deep=7, shade=.45)
    b.bush("M42 22L57 1L62 28Z", BOX, plane=4); b.bush("M22 22L27 1L42 16Z", BOX, plane=4); b.bush("M17 34C16 32 18 30 20 28C21 17 30 11 41 11C54 11 63 20 63 31C63 43 54 51 42 51C34 51 28 49 24 45C18 44 15 39 17 34Z", BOX, deep=19); b.bloom(38, 55, 6.6, "daisy", WHITE, 1); b.bloom(49, 53, 5.4, "daisy", WHITE, 3); return b

def gores(b, half, y0, y1, colors, x=54, dip=0, **k):
    """Stripes that run around something: half(t) is how wide it is at t, 0 above to 1 below."""
    n = len(colors); T = np.linspace(0, 1, 40); e = lambda i, t: x + half(t) * math.sin(math.pi * (i / n - .5)); order = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for i in order: l, r = [(e(i, t), y0 + (y1 - y0) * t) for t in T], [(e(i + 1, t), y0 + (y1 - y0) * t) for t in T]; m = ((l[-1][0] + r[-1][0]) / 2, y1 + dip * 1.6); c = colors[i]; b.bush(joined(l, *([[m]] if dip else []), r[::-1]), c[0], deep=9, bloom=c[1] if len(c) > 1 else None, shade=.4, **k)


def dots(b, line, gap, r, kind, color):
    """Flowers in a row along a line."""
    p = even(line, gap); [b.bloom(x, y, r, kind, color, i) for i, (x, y) in enumerate(p)]


def maps():
    b = Hedge(); c = (54, 73); ell = lambda r: disc(*c, r, r * .64); b.bar(ell(51), "#DCC79A", wood=False, deep=3)
    for r, a0, a1 in ((47, -62, 242), (31, 100, 235), (31, 270, 425)): b.vine([(c[0] + r * math.cos(math.radians(a)), c[1] + r * .64 * math.sin(math.radians(a))) for a in range(a0, a1, 4)], 10.5, BOX)
    b.vine([(83, 81), (99, 86)], 9, BOX); b.vine([(38, 91), (35, 101)], 9, BOX); b.bush("M54 78C46 60 31 48 31 27C31 12 41 3 54 3C67 3 77 12 77 27C77 48 62 60 54 78Z", YEW, deep=18, bloom=("berry", RED, 3.7, 1.7)); b.bloom(54, 27, 9.5, "daisy", WHITE, 1); return b


def clock():
    b = Hedge(); b.stone(54, 90, 107, 54); c = (54, 47); b.bush(disc(*c, 46), YEW, plane=8); b.bush(disc(*c, 34.5), PRIVET, plane=3, high=.6); b.ring(*c, 40, 12, 5.2, "daisy", WHITE)
    for a, n, w in ((-150, 21, 9), (-62, 30, 7.5)): e = polar(c, n, a); b.vine([c, e], w, YEW, bloom=("four", LAVENDER, 3.2, 1.6))
    b.bloom(*c, 6.2, "rose", RED, 1); return b


def video():
    b = Hedge(); b.bush("M46 84L104 84L105 104L46 104Z", BOX, plane=4); [b.bloom(x, y, 2.9, "daisy", WHITE, x) for x in range(54, 104, 9) for y in (88.5, 99.5)]; c = (47, 52); b.bush(disc(*c, 44), COPPER, plane=8, holes=[disc(*polar(c, 25, k * 72 - 90), 9.6) for k in range(5)], twigs=1); b.bloom(*c, 7.5, "rose", PINK, 1); return b


def files():
    b = Hedge()
    for x, y, c in ((58, 6, COPPER), (34, 18, PRIVET), (8, 31, BOX)): b.bush(joined([(5, 80), (5, y + 14), (x, y + 14), (x + 3, y), (x + 37, y), (x + 40, y + 14), (103, y + 14), (103, 80)]), c, plane=4)
    b.bar(box(2, 62, 106, 104), "#A87446", wood=True, deep=5, ang=0); b.bar(box(9, 69, 99, 97), "#B98350", wood=True, deep=3, ang=0); b.bush(disc(54, 83, 9), YEW); b.bloom(54, 83, 6, "rose", ORANGE, 1); return b


def store():
    b = Hedge(); [b.stem([(x, 24), (x, 104)], 6) for x in (12, 96)]; b.bush(box(6, 76, 102, 105), BOX, plane=5, twigs=0); b.bar(box(3, 71, 105, 77), "#B98350", wood=True, deep=2, ang=0)
    for x, k, c in ((26, "rose", PINK), (54, "daisy", WHITE), (82, "rose", SUN)): b.pot(x, 62, 72, 15); b.bush(disc(x, 56, 10.5, 8.5), BOX); [b.bloom(x + u, 55 + v, 5, k, c, int(u) + 5) for u, v in ((-5.5, 1), (5, 1.5), (0, -3))]
    for i in range(5): x, u, v = 4 + i * 20, 13 + i * 16.4, 3; b.bush(joined([(u, v), (u + 16.4, v)], arc(x + 10, 34, 10, 0, 180, 1.0)), BOX, deep=7, shade=.5, bloom=("rose", PINK, 4.8, 1.5) if i % 2 == 0 else ("four", WHITE, 3.8, 1.8))
    return b


def notes():
    b = Hedge(); b.stem("M42 88C48 66 60 40 86 10", 3.6); b.bush("M44 79C24 62 28 32 54 14C70 4 90 1 102 2C105 18 102 34 94 47L85 46L88 55C82 64 74 70 65 73L58 68L58 76C54 78 49 79 44 79Z", OLIVE, plane=8, cuts=[("M46 78C54 58 68 36 96 8", 2.4)]); b.pot(40, 80, 106, 44); return b


def calculator():
    b = Hedge(); b.tub(10, 98, 84, 106); Q = ((30, 66), (78, 66), (30, 23), (78, 23))
    for (x, y), c in zip(Q, (BOX, PRIVET, PRIVET, BOX)): b.bush(disc(x, y, 22.5), c)
    f = lambda x, y, *l: [dots(b, [(x + p, y + q), (x + r, y + s)], 5.1, 3.7, "four", WHITE) for p, q, r, s in l]; f(30, 23, (-11, 0, 11, 0), (0, -11, 0, 11)); f(78, 23, (-11, 0, 11, 0)); f(30, 66, (-8, -8, 8, 8), (8, -8, -8, 8)); f(78, 66, (-11, 0, 11, 0)); [b.bloom(78, 66 + s * 10, 4.2, "four", WHITE, 2) for s in (-1, 1)]; return b


def games():
    b = Hedge(); b.stone(54, 86, 107, 66); b.bush("M26 90C28 70 46 62 49 48C42 53 34 53 28 59C22 65 9 59 10 50C12 41 24 32 29 21C32 13 38 9 44 8L49 1L56 9C80 14 91 38 87 64C86 76 82 82 84 90Z", YEW, deep=24, fall=.08); b.bush("M50 5C78 6 98 36 93 74C90 78 84 77 81 73C84 46 74 26 52 18Z", BOX, deep=9, shade=.5, bloom=("four", WHITE, 3.9, 1.7)); return b


def health():
    b = Hedge(); b.stem([(54, 60), (54, 104)], 8); b.lawn(24, 84); b.bush("M54 88C36 72 4 56 4 30C4 12 17 3 30 3C42 3 50 9 54 18C58 9 66 3 78 3C91 3 104 12 104 30C104 56 72 72 54 88Z", BOX, deep=30, bloom=("rose", RED, 7, 1.8)); return b


def hat(b, x, y, w, band):
    """A straw hat."""
    s = "#DDB767"; b.round_(joined(arc(x, y, w / 2, 0, 180, .22 * 9), arc(x, y, w / 2, 180, 360, 5)), s); b.round_(joined([(x - w * .28, y + 1)], arc(x, y - w * .20, w * .26, 180, 360, w * .16), [(x + w * .28, y + 1)], arc(x, y + 1, w * .28, 0, 180, 3)), s, bands=((y - 3.5, 4.6, band),))


def contacts():
    b = Hedge(); b.stem([(33, 60), (33, 92)], 8); b.stem([(78, 60), (78, 92)], 8); b.bush(disc(76, 45, 22), PRIVET); hat(b, 76, 30, 58, "#4B78C8"); b.bush(disc(33, 50, 24), BOX); hat(b, 33, 32, 62, RED); b.bush(rr(3, 74, 105, 105, 5), YEW, plane=6); [b.bloom(x, 88 + 4 * (i % 2), 5, "daisy", WHITE, i) for i, x in enumerate((16, 35, 54, 73, 92))]; return b


def wallet():
    b = Hedge(); b.bush("M28 5C36 13 44 3 54 10C64 3 72 13 80 5C84 18 76 28 72 38L36 38C32 28 24 18 28 5Z", COPPER, deep=9); [b.bloom(x, y, 4.6, "berry", ORANGE, 1) for x, y in ((43, 15), (54, 18), (65, 15), (48, 22), (60, 22))]; b.bush("M38 36C10 46 -1 70 5 90C10 106 98 106 103 90C109 70 98 46 70 36Z", PRIVET, deep=34, twigs=0); b.stem("M34 36C44 40 64 40 74 36", 5.5); b.stem("M66 38C78 40 82 48 80 56", 3.4); b.stem("M62 39C66 46 66 52 62 58", 3.4); return b


def bank():
    b = Hedge(); [b.stem([(x, 38), (x, 88)], 11) for x in (18, 42, 66, 90)]; b.bush(box(3, 84, 105, 94), BOX, plane=3); b.bush(box(1, 94, 107, 105), BOX, plane=3); b.bush(box(5, 32, 103, 43), OLIVE, plane=3); b.bush("M2 34L54 2L106 34Z", OLIVE, plane=5, bloom=("four", WHITE, 4, 1.7)); return b


def shopping():
    b = Hedge(); b.stem([(100, 38), (70, 66), (24, 88)], 5); b.stem([(74, 72), (80, 104)], 5); b.bush("M12 46C16 22 36 12 50 14C68 8 84 24 86 46Z", BOX, deep=16)
    for x, y, r, k, c in ((26, 34, 9, "rose", PINK), (43, 22, 9.5, "rose", RED), (62, 21, 9, "daisy", WHITE), (76, 34, 9, "rose", SUN), (36, 42, 8, "daisy", WHITE), (53, 38, 10, "rose", ORANGE), (68, 45, 7, "four", BLUE), (19, 45, 6.5, "four", LAVENDER)): b.bloom(x, y, r, k, c, int(x))
    b.bush("M3 45L92 45L76 80L26 80Z", COPPER, plane=6); b.bush(disc(24, 88, 17), YEW, plane=5, holes=[disc(24, 88, 6.5)]); b.stem([(16, 88), (32, 88)], 3); return b


def food():
    b = Hedge(); b.bush("M54 105C30 96 8 66 8 42C8 26 24 18 54 20C84 18 100 26 100 42C100 66 78 96 54 105Z", BOX, deep=32, bloom=("rose", RED, 5.4, 2.0)); [b.bloom(x, y, 4.6, "daisy", WHITE, int(x)) for x, y in ((26, 46), (46, 52), (67, 47), (86, 45), (35, 67), (57, 70), (77, 65), (48, 86), (64, 87))]
    b.stem("M54 22C54 12 58 6 64 3", 5); b.bush("M54 12C64 14 82 10 94 18C88 26 78 30 72 28C70 36 64 40 60 42C56 38 54 34 53 30C49 36 44 40 38 41C36 36 35 32 36 28C28 30 18 26 13 19C26 10 44 14 54 12Z", BOX, deep=7); return b


def flights():
    q = lambda p: turned(path(p), 38, (54, 52)); b = Hedge(); b.bush(q("M47 58L30 104L54 76L78 104L61 58Z"), YEW, deep=6)
    for s in (0, 1): m = path("M50 20C28 16 8 30 -2 58C14 46 32 46 50 48Z"); m = m if not s else m * (-1, 1) + (108, 0); b.bush(q(m), YEW, deep=10, bloom=("four", BLUE, 3.8, 1.5))
    b.bush(q("M54 3C62 3 65 10 64 20C67 38 64 62 54 80C44 62 41 38 44 20C43 10 46 3 54 3Z"), OLIVE, deep=9); return b


def travel():
    b = Hedge(); [b.stem([(x, 60), (y, 90)], 2.4) for x, y in ((30, 41), (78, 67), (54, 54))]; h = lambda t: 43 * math.sin(math.pi * min(.07 + t * .60, 1)) ** .62 if t < .7 else 43 * math.sin(math.pi * .49) ** .62 * (1 - ((t - .7) / .3) ** 1.7 * .74)
    gores(b, h, 2, 78, [(PRIVET,), (BOX, ("daisy", WHITE, 4.6, 1.6)), (BOX, ("rose", ORANGE, 5, 1.7)), (BOX, ("daisy", WHITE, 4.6, 1.6)), (PRIVET,)]); b.round_([(39, 88), (69, 88), (66, 106), (42, 106)], "#B98350", stripes=13, bands=((90, 3, "#8A5A34"),)); return b


def car():
    b = Hedge(); b.bush("M3 82L4 62C10 53 22 52 29 50C34 30 44 22 60 22C76 22 82 34 87 50C99 52 105 58 105 68L105 82Z", BOX, deep=16, bloom=("rose", RED, 5.2, 1.9)); b.bush("M37 50C40 36 46 31 55 31L55 50Z", OLIVE, plane=3); b.bush("M61 50L61 31C71 31 75 38 78 50Z", OLIVE, plane=3); b.bloom(8, 66, 5.4, "rose", SUN, 1)
    for x in (27, 82): b.bush(disc(x, 83, 17), YEW, plane=6, high=1.2); b.bloom(x, 83, 7, "daisy", WHITE, x)
    return b


def train():
    b = Hedge(); [b.bush(disc(x, y, r), BOX, bloom=("four", WHITE, 4, 1.8)) for x, y, r in ((62, 13, 12), (42, 12, 9.5), (81, 11, 9))]; b.bush("M16 48L19 30L13 24L37 24L31 30L34 48Z", COPPER, plane=4); b.bush(rr(6, 42, 78, 78, 8), BOX, deep=17); b.bush(box(64, 32, 98, 80), COPPER, plane=5, holes=[box(73, 42, 89, 56)]); b.bush(box(58, 26, 104, 35), YEW, plane=3); b.bush(box(4, 76, 104, 86), YEW, plane=3); b.bloom(12, 58, 6, "rose", SUN, 1)
    for x, y, r in ((20, 92, 12.5), (46, 92, 12.5), (82, 88, 17)): b.bush(disc(x, y, r), COPPER, plane=4); b.bloom(x, y, r * .42, "daisy", WHITE, x)
    return b


def fitness():
    q = lambda p: turned(p, -24, (54, 54)); b = Hedge(); b.stem(q([(6, 54), (102, 54)]), 10)
    for s in (-1, 1): f = lambda x0, x1, h: q(rr(min(54 + s * x0, 54 + s * x1), 54 - h, max(54 + s * x0, 54 + s * x1), 54 + h, 4)); b.bush(f(36, 49, 20), YEW, plane=5); b.bush(f(18, 37, 33), COPPER, plane=6)
    return b


def news():
    b = Hedge(); b.stem([(54, 78), (54, 106)], 6); b.stem([(12, 92), (96, 92)], 5); b.bush("M2 92L18 82L18 102Z", YEW, plane=3); b.bush("M94 84L106 84L100 92L106 100L94 100Z", YEW, plane=3)
    for q in ("M70 62C84 58 92 34 78 8C100 14 112 44 88 72Z", "M66 58C76 50 78 28 62 12C84 12 94 40 82 66Z"): b.bush(q, YEW, deep=7, shade=.5)
    b.bush("M22 30C18 18 26 8 36 8C46 8 50 18 50 30C54 44 66 50 84 56C84 76 70 86 52 84C32 82 22 68 26 50C27 42 25 36 22 30Z", OLIVE, deep=20); b.bush("M44 56C56 54 70 58 78 64C70 76 54 78 46 68Z", OLIVE, deep=7, shade=.5, bloom=("four", WHITE, 3.8, 1.5)); b.bush("M22 22L9 28L22 32Z", PRIVET, plane=3, grow=.8); [b.bloom(x, y, 4.6, "berry", RED, 1) for x, y in ((26, 9), (33, 5), (41, 6), (47, 11), (20, 37), (23, 42))]; return b

def books():
    b = Hedge(); [b.stem([(x, 88), (x + s * 3, 107)], 7) for x, s in ((18, -1), (90, 1))]; b.bush(rr(9, 16, 33, 85, 2), YEW, plane=5, cuts=[("M10 30L32 30", 2), ("M10 70L32 70", 2)]); b.bush(rr(33, 6, 57, 85, 2), BOX, plane=4, bloom=("four", BLUE, 3.8, 1.5)); b.bush(turned(rr(61, 14, 84, 84, 2), -11, (72, 84)), COPPER, plane=5, cuts=[(turned(q, -11, (72, 84)), 2) for q in ([(62, 30), (83, 30)], [(62, 68), (83, 68)])])
    b.bloom(21, 50, 6.5, "daisy", WHITE, 1); b.bloom(*turned([(72.5, 49)], -11, (72, 84))[0], 6.5, "rose", SUN, 2); b.bar(box(3, 84, 105, 92), "#B98350", wood=True, deep=3, ang=0); return b


def recorder():
    b = Hedge(); b.bush("M36 84C46 76 44 62 26 46C14 36 8 30 6 24L92 6C96 14 90 22 82 32C68 50 60 66 58 84Z", YEW, deep=20); b.bush(turned(disc(50, 20, 47, 17), -11, (50, 20)), BOX, plane=4, bloom=("four", LAVENDER, 4, 1.7)); b.bar(box(16, 84, 86, 104), "#A87446", wood=True, deep=4, ang=0); b.bar(box(11, 80, 91, 87), "#B98350", wood=True, deep=2, ang=0); b.bloom(51, 95, 5.4, "rose", SUN, 1); b.stem([(84, 95), (98, 95), (98, 84)], 4); return b


def podcasts():
    b = Hedge(); b.stem([(54, 82), (54, 104)], 8); b.lawn(26, 82); b.bush(disc(54, 57, 32), PRIVET, deep=32); b.bush(joined(arc(54, 53, 47, 184, 356), arc(54, 53, 35, 356, 184)), COPPER, deep=7)
    for s in (-1, 1): x = 54 + s * 40; b.bush(rr(x - 11, 41, x + 11, 81, 9), COPPER, plane=5); b.bush(rr(x - s * 11 - 5, 45, x - s * 11 + 5, 77, 4), YEW, deep=5); b.bloom(x + s * 1.5, 61, 7.4, "rose", ORANGE, s + 2)
    return b


def radio():
    b = Hedge(); b.stem([(78, 30), (98, 3)], 3); b.stem("M24 34C24 10 74 10 74 34", 5); b.stem([(20, 98), (17, 107)], 6); b.stem([(88, 98), (91, 107)], 6); b.bush(rr(3, 29, 105, 100, 13), COPPER, plane=8); b.bush(disc(36, 65, 24), YEW, plane=4, bloom=("daisy", ORANGE, 5.2, 1.6)); b.bush(rr(66, 42, 96, 58, 3), PRIVET, plane=3, high=.7); b.stem([(76, 43), (76, 57)], 2.4); [b.bloom(x, 78, 7, "daisy", WHITE, x) for x in (72, 90)]; return b


def tv():
    b = Hedge(); [b.stem([(54, 30), (x, 3)], 3.2) for x in (28, 78)]; [b.stem([(x, 84), (x + s * 7, 107)], 6) for x, s in ((22, -1), (86, 1))]; b.bush("M12 24C30 20 78 20 96 24C102 24 105 28 105 34C107 50 107 66 105 80C105 86 102 90 96 90C78 93 30 93 12 90C6 90 3 86 3 80C1 66 1 50 3 34C3 28 6 24 12 24Z", YEW, plane=8); b.bush("M18 34C34 31 58 31 74 34C77 48 77 66 74 80C58 83 34 83 18 80C15 66 15 48 18 34Z", BOX, plane=3, high=.7, bloom=("four", BLUE, 3.9, 1.7)); [b.bloom(90, y, 6.2, "rose", ORANGE, y) for y in (42, 58)]; [b.stem([(84, y), (96, y)], 2.2) for y in (70, 75, 80)]; return b


def translate():
    b = Hedge(); b.stem([(54, 100), (54, 78), (36, 38)], 6); b.stem([(54, 82), (74, 66)], 6); b.lawn(28, 80); b.bush(joined([(12, 2), (52, 2)], arc(54, 11, 9, 280, 360), [(63, 36)], arc(54, 37, 9, 0, 80), [(28, 46), (14, 60), (15, 46)], arc(11, 37, 9, 100, 180), arc(11, 11, 9, 180, 260)), BOX, plane=6)
    b.bush(joined([(56, 34), (96, 34)], arc(97, 43, 9, 280, 360), [(106, 64)], arc(97, 66, 9, 0, 80), [(96, 75), (98, 90), (82, 75)], arc(55, 66, 9, 100, 180), arc(55, 43, 9, 180, 260)), BOX, plane=5, bloom=("rose", PINK, 5.2, 1.8)); [b.bloom(x, 23, 5.6, "daisy", WHITE, x) for x in (17, 32, 47)]; return b


def school():
    b = Hedge(); [b.stem([(x, 14), (x, 104)], 8) for x in (13, 95)]; b.stem([(3, 14), (105, 14)], 9); b.stem([(54, 14), (54, 34)], 6); b.bush(disc(54, 88, 9), COPPER); b.bush("M54 26C70 26 76 38 77 54C78 66 82 74 88 82C80 88 28 88 20 82C26 74 30 66 31 54C32 38 38 26 54 26Z", PRIVET, deep=24, cuts=[("M27 72L81 72", 2.4)]); dots(b, [(33, 60), (77, 60)], 8.6, 4.6, "daisy", WHITE); [b.lawn(x - 11, x + 11, 107, 9) for x in (13, 95)]; return b


def drawing():
    b = Hedge(); q = lambda p: turned(path(p), 10, (54, 90)); b.bush(q("M37 27L71 27L58 4C56 1 52 1 50 4Z"), OLIVE, deep=9); b.bush(q("M44.5 15L63.5 15L57.5 3C56 0 52 0 50.5 3Z"), COPPER, deep=5, bloom=("four", RED, 3.6, 2.4)); [b.bush(q(box(*x)), c, deep=5, shade=.3) for *x, c in ((37, 25, 47, 88, BOX), (62, 25, 71, 88, BOX), (46, 24, 63, 88, PRIVET))]
    b.stem([(40, 88), (24, 40)], 4); b.bush("M24 44C12 36 12 18 20 8C30 16 34 32 28 44Z", BOX, deep=7, bloom=("four", BLUE, 4, 1.8)); b.pot(50, 76, 106, 52); return b


def recipes():
    b = Hedge(); b.bush("M28 62L80 62L78 104C62 107 46 107 30 104Z", OLIVE, deep=20, cuts=[("M42 66L43 92", 2), ("M54 66L54 92", 2), ("M66 66L65 92", 2)])
    for x, y, r in ((24, 40, 21), (84, 40, 21), (54, 26, 25), (54, 50, 20)): b.bush(disc(x, y, r), OLIVE, lift=.25, bloom=("four", WHITE, 4.4, 2.0), shade=.45)
    b.bush("M28 84C44 88 64 88 80 84L79 100C64 104 44 104 29 100Z", BOX, plane=4); [b.bloom(x, 93.5, 5.6, "rose", RED, x) for x in (37, 54, 71)]; return b


def tickets():
    b = Hedge(); [b.stem([(x, 50), (x, 98)], 5) for x in (14, 40, 68, 94)]; b.bush(disc(54, 98, 50, 9), BOX, plane=4); [b.bush(disc(x, y, 9), c) for x, y, c in ((27, 80, PRIVET), (54, 76, YEW), (81, 80, PRIVET))]; [b.bloom(x, y, 6, "rose", c, 1) for x, y, c in ((27, 80, PINK), (54, 76, ORANGE), (81, 80, PINK))]; b.stem([(54, 14), (54, 2)], 3)
    n = 5; T = np.linspace(0, 1, 24); e = lambda i, t: (54 + (4 + 47 * t ** 1.35) * math.sin(math.pi * (i / n - .5)), 9 + 38 * t)
    for i in sorted(range(n), key=lambda i: -abs(i - 2)): l, r = [e(i, v) for v in T], [e(i + 1, v) for v in T]; w = (r[-1][0] - l[-1][0]) / 2; b.bush(joined(l, arc(l[-1][0] + w, 47, w, 180, 0, 8)[1:-1], r[::-1]), COPPER if i % 2 == 0 else OLIVE, deep=6, shade=.4, bloom=None if i % 2 == 0 else ("four", WHITE, 3.8, 1.8))
    b.bloom(54, 8, 6, "rose", SUN, 1); return b


def flashlight():
    b = Hedge(); b.stem([(54, 70), (54, 104)], 8); b.lawn(26, 82); b.stem("M46 12C44 0 64 0 62 12", 3.4); b.bush("M34 28L74 28L68 74L40 74Z", BOX, plane=4, bloom=("rose", SUN, 6.6, 1.9)); [b.stem(q, 3.6) for q in ([(33, 27), (40, 76)], [(75, 27), (68, 76)])]; b.bush("M24 31C30 16 44 10 54 9C64 10 78 16 84 31Z", COPPER, deep=12); b.bush(rr(35, 71, 73, 80, 3), COPPER, plane=3); return b


def compass():
    b = Hedge(); c = (54, 54); b.bush(disc(*c, 37), YEW, plane=5, holes=[disc(*c, 26)]); [b.bloom(*polar(c, 31.5, 45 + 90 * k), 5, "daisy", WHITE, k) for k in range(4)]
    for k in range(4):
        a = k * 90
        for s in (1, -1): b.bush([c, polar(c, 20, a + 45 * s), polar(c, 52.5, a)], (PRIVET if s > 0 else BOX) if k != 3 else BOX, deep=7, shade=.3, bloom=("rose", RED, 4.4, 2.6) if k == 3 else None)
    b.bloom(*c, 7.5, "rose", ORANGE, 1); return b


def scanner():
    b = Hedge()
    for u, v in ((0, 0), (1, 0), (0, 1), (1, 1)): f = lambda p: (path(p) * (1 - 2 * u, 1 - 2 * v) + (108 * u, 108 * v)); b.bush(f("M4 42L4 12C4 7 7 4 12 4L42 4L42 21L21 21L21 42Z"), BOX, plane=5)
    b.bush(rr(33, 26, 75, 82, 4), OLIVE, plane=5); b.bloom(54, 38, 7, "rose", BLUE, 1); b.bush(rr(3, 46, 105, 62, 6), YEW, deep=6, bloom=("daisy", WHITE, 5.6, 2.2)); return b


def passwords():
    b = Hedge(); b.bush(joined([(46, 54), (62, 54), (62, 76), (80, 76), (80, 85), (72, 85), (72, 90), (80, 90), (80, 99), (62, 99)], arc(54, 98, 8, 0, 180, 3)), PRIVET, plane=5); b.bush(disc(54, 31, 29), PRIVET, plane=6, holes=[disc(54, 29, 12)]); b.ring(54, 30, 20.5, 9, 6, "rose", ORANGE); b.bush(rr(42, 58, 66, 66, 3), YEW, plane=3); return b


def security():
    b = Hedge(); b.bush("M22 58L22 36C22 -10 86 -10 86 36L86 58L70 58L70 38C70 14 38 14 38 38L38 58Z", OLIVE, deep=8); b.bush("M14 48C28 45 80 45 94 48C100 49 103 52 103 58C104 72 102 86 98 97C96 102 93 104 88 105C70 107 38 107 20 105C15 104 12 102 10 97C6 86 4 72 5 58C5 52 8 49 14 48Z", YEW, plane=9); b.bush("M54 60C62 60 66 66 64 72C63 75 61 77 60 79L64 94L44 94L48 79C47 77 45 75 44 72C42 66 46 60 54 60Z", BOX, plane=3, high=.6, bloom=("four", SUN, 3.7, 1.9)); return b


def assistant():
    b = Hedge(); [b.stem([(54, 60), q], 3) for q in ((20, 26), (38, 12), (58, 8), (76, 16), (92, 30))]
    for x, y, r, k, c in ((20, 28, 13, "four", BLUE), (90, 30, 13, "four", LAVENDER), (38, 13, 11, "four", BLUE), (76, 14, 11, "four", BLUE)): b.bush(disc(x, y, r), BOX, bloom=(k, c, 4.2, 1.8))
    b.bush(disc(54, 36, 24, 17), BOX); [b.bloom(x, y, r, k, c, x) for x, y, r, k, c in ((57, 12, 9, "daisy", WHITE), (42, 34, 9.5, "rose", PINK), (62, 31, 10, "rose", SUN), (54, 45, 8, "daisy", WHITE), (74, 42, 7, "daisy", WHITE), (32, 45, 6.5, "daisy", WHITE))]
    b.bush("M26 54L82 54C78 70 78 88 84 102C66 108 42 108 24 102C30 88 30 70 26 54Z", COPPER, deep=24); b.bush("M29.5 66C46 71 62 71 78.5 66L77.5 77C62 82 46 82 30.5 77Z", YEW, plane=3, bloom=("four", BLUE, 3.6, 1.2)); b.bush("M8 53C24 49 84 49 100 53C98 62 74 65 54 65C34 65 10 62 8 53Z", COPPER, plane=4); return b


def search():
    b = Hedge(); b.stem([(66, 66), (99, 99)], 14); b.bush(turned(rr(60, 63, 76, 77, 3), 45, (68, 70)), COPPER, plane=3); b.bush(disc(42, 42, 39), BOX, plane=8, holes=[disc(42, 42, 25)], twigs=1); b.ring(42, 42, 32, 8, 4.4, "daisy", WHITE); return b


def downloads():
    b = Hedge(); b.stem("M56 42C56 10 100 12 98 46C97 60 94 70 88 76", 6); b.bush("M44 90L42 74L24 42L14 46L10 34L30 24L36 34L32 39L54 66Z", BOX, plane=5); b.bush("M42 44L92 44L98 104L38 104Z", BOX, deep=24); b.bush(disc(67, 44, 27, 7), YEW, plane=3, high=.6); [b.bloom(x, y, 7, "daisy", WHITE, x) for x, y in ((56, 70), (76, 78), (60, 91))]
    for x, y, r in ((7, 52, 5), (17, 57, 5), (5, 67, 5.4), (15, 73, 5.4), (24, 69, 5), (8, 84, 5.6), (20, 89, 5.6), (10, 99, 5.6), (26, 102, 5)): b.bloom(x, y, r, "four", BLUE, x)
    return b


def cloud():
    b = Hedge(); b.stem([(54, 66), (54, 104)], 8); b.lawn(26, 82)
    b.bush("M24 72C8 72 2 62 3 53C4 42 14 36 24 37C26 18 40 8 54 8C70 8 80 18 82 32C96 31 105 42 105 53C105 65 96 72 84 72Z", OLIVE, deep=26, fall=.05, lift=.36, bloom=("four", "#FDFEFF", 4.8, 2.6)); return b


def home():
    b = Hedge(); b.bush(box(72, 8, 86, 40), COPPER, plane=3); b.bush("M16 104L16 50L54 14L92 50L92 104Z", BOX, plane=5); b.bush("M2 56L54 3L106 56L94 62L54 24L14 62Z", BOX, deep=10, bloom=("rose", RED, 5.4, 2.0)); b.bush("M24 104L24 80C24 68 48 68 48 80L48 104Z", COPPER, plane=4); b.bloom(43, 90, 3.6, "daisy", WHITE, 1); b.bush(disc(70, 77, 13), YEW, plane=4, holes=[]); b.bush(disc(70, 77, 9), OLIVE, high=.6, bloom=("four", SUN, 3.8, 1.8)); b.bush(disc(54, 45, 6), YEW); b.bloom(54, 45, 5, "daisy", WHITE, 2); return b


def people():
    b = Hedge(); [b.stem([(x, y), (x + s, 88)], 6) for x, y, s in ((54, 30, 0), (24, 56, 8), (84, 62, -8))]; b.bush(disc(54, 27, 25), BOX, deep=24); b.bush(disc(23, 53, 20), PRIVET); b.bush(disc(86, 59, 18), COPPER); b.tub(20, 88, 84, 106); b.bush(disc(54, 84, 32, 5), BOX, deep=4); [b.bloom(x, 83, 5, k, c, x) for x, k, c in ((34, "rose", PINK), (46, "daisy", WHITE), (62, "rose", ORANGE), (74, "daisy", WHITE))]; return b


def plants():
    b = Hedge(); b.bush("M40 50L68 50C66 70 70 86 76 101L32 101C38 86 42 70 40 50Z", OLIVE, deep=16); b.bush(disc(54, 57, 40, 8), OLIVE, deep=8); b.bush("M4 56C2 26 26 4 54 4C82 4 106 26 104 56C96 63 82 58 54 58C26 58 12 63 4 56Z", BOX, deep=30, bloom=("rose", RED, 5.6, 2.0)); [b.bloom(x, y, r, "daisy", WHITE, x) for x, y, r in ((26, 34, 8), (52, 20, 9), (80, 32, 8), (56, 44, 7.5), (16, 51, 6), (92, 50, 6.5), (36, 50, 5.6))]; b.lawn(12, 96, 107, 12); [b.bloom(x, 101, 4.4, "daisy", WHITE, x) for x in (22, 84)]; return b


def sleep():
    b = Hedge(); [b.stem([polar((54 + d, 54), r, a) for a in range(s, s + 361, 6)], 3.4) for d, r, s in ((0, 49, 0), (.6, 46, 40))]; b.stem([(58, 6), (58, 18)], 2); b.bush(joined(arc(56, 54, 38, -62, -298), arc(74, 54, 33, 246, 114)[::-1]), OLIVE, deep=13)
    for a, r, k, c in ((78, 6, "four", LAVENDER), (90, 7.4, "rose", LAVENDER), (102, 6, "four", LAVENDER), (66, 5.4, "daisy", WHITE), (114, 5.4, "daisy", WHITE)): b.bloom(*polar((54, 54), 47, a), r, k, c, a)
    return b


def calm():
    b = Hedge(); b.bush("M12 76C10 64 18 58 30 60C52 62 74 58 90 44C98 40 104 40 106 44C106 72 92 94 60 96C32 98 14 92 12 76Z", OLIVE, deep=22); b.vine("M26 78C8 66 40 46 34 26C31 14 18 12 13 22", 17, OLIVE); b.bush("M8 20C10 8 24 4 33 11C38 16 37 26 30 28C22 30 10 28 8 20Z", OLIVE, deep=9, shade=.3); b.bush("M11 17L1 27L13 27Z", COPPER, plane=3, grow=.8, bloom=("four", ORANGE, 3, 2)); b.bush("M38 66C46 42 68 28 98 22C102 36 100 50 90 62C70 74 50 76 38 66Z", OLIVE, deep=12); [b.bloom(x, y, 7.6, "rose", PINK, x) for x, y in ((50, 62), (62, 59), (74, 53), (85, 45))]; b.bush("M36 72C48 74 70 66 92 50C98 48 100 52 98 60C90 78 70 88 52 86C40 84 34 78 36 72Z", OLIVE, deep=12, shade=.5)
    b.lawn(6, 104, 107, 13); return b


def sports():
    b = Hedge(); b.bush("M30 84L78 84L70 95L84 107L24 107L38 95Z", BOX, deep=9); b.bush(disc(54, 46, 43), YEW, deep=43, bloom=("daisy", ORANGE, 5, 2.6)); [b.vine(q, 6, YEW) for q in ("M12 46L96 46", "M54 4L54 88", "M23 15C42 30 42 62 23 77", "M85 15C66 30 66 62 85 77")]; return b


def work():
    b = Hedge(); b.stem("M36 34C34 6 74 6 72 34", 7); b.bush(rr(3, 28, 105, 102, 9), COPPER, plane=8); b.bush("M4 38C4 31 8 28 14 28L94 28C100 28 104 31 104 38L102 58C80 68 28 68 6 58Z", COPPER, plane=6, shade=.8); [b.bush(rr(x - 6, 54, x + 6, 74, 3), PRIVET, plane=3) for x in (28, 80)]; [b.bloom(x, 66, 5, "rose", SUN, x) for x in (28, 80)]; return b


def gifts():
    b = Hedge(); b.bush(box(10, 50, 98, 105), BOX, plane=5, bloom=("rose", PINK, 5.6, 1.9)); b.bush(box(4, 34, 104, 54), YEW, plane=5); [b.bush(box(*q), BOX, deep=6, bloom=("four", WHITE, 4, 2.2), shade=.4) for q in ((47, 54, 61, 105), (47, 34, 61, 54))]
    for s in (-1, 1): m = path("M54 34C44 14 26 -2 14 8C4 20 24 36 54 36Z"); b.bush(m if s < 0 else m * (-1, 1) + (108, 0), BOX, deep=9, bloom=("four", WHITE, 4, 2.2))
    b.bush(disc(54, 32, 9), BOX, bloom=("four", WHITE, 4, 2.2)); return b


def tasks():
    b = Hedge(); [b.stem([(x, 90), (x + s * 4, 107)], 6) for x, s in ((24, -1), (84, 1))]; b.bar(box(8, 88, 100, 96), "#B98350", wood=True, deep=3, ang=0)
    for y, w, h in ((80, 86, 23), (61, 82, 23), (42, 68, 22), (24, 48, 22), (10, 24, 14)): b.bush(rr(54 - w / 2, y - h / 2, 54 + w / 2, y + h / 2, h * .46), PRIVET, deep=11, shade=.45)
    b.vine("M31 52L48 69L80 34", 15, YEW, bloom=("daisy", WHITE, 5.6, 2.4)); return b


def meetings():
    b = Hedge(); b.bush(rr(39, 3, 69, 44, 8), PRIVET, plane=5)
    for s in (-1, 1): f = lambda x0, y0, x1, y1, r: rr(min(54 + s * x0, 54 + s * x1), y0, max(54 + s * x0, 54 + s * x1), y1, r); [b.stem([(54 + s * x, 74), (54 + s * (x + 1), 98)], 4.4) for x in (30, 47)]; b.bush(f(40, 18, 52, 78, 5), COPPER, plane=4); b.bush(f(24, 66, 52, 78, 4), COPPER, plane=4)
    b.stem([(54, 60), (54, 92)], 9); b.bush(disc(54, 47, 42, 16), YEW, plane=5); b.ring(54, 46, 33, 12, 4, "daisy", WHITE, ry=10); [b.stem([(x, 90), (x, 106)], 4.4) for x in (42, 66)]; b.bush(rr(36, 66, 72, 95, 8), PRIVET, plane=5); return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("rr", "polar", "gores", "dots", "hat", "draw")}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="Topiary", has=JOBS, draw=draw, halo=.95)
