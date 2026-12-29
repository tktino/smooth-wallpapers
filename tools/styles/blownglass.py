"""Blown Glass: things made at the flame, one deep color and clear glass in each, light coming through them. Drawn with furnace.py. Needs numpy and Pillow."""
from furnace import *
from scratched import ORDER

DARK = "#2B1206"


def ring(cx, cy, rx, ry, w): return disc(cx, cy, rx + w / 2, ry + w / 2), [disc(cx, cy, rx - w / 2, ry - w / 2)]
def hoop(s, cx, cy, r, w, color, ry=None, **q): p, h = ring(cx, cy, r, ry or r, w); return s.part(p, color, holes=h, **{"size": (.08, .5), **q})
def slab(s, p, color, wall=5.5, **q): return s.part(p, color, wall=wall, **{"flat": 22., "size": (.09, .30), **q})
def soft(p, n=5): t = even(p, 1., True); return sum(np.roll(t, i, 0) for i in range(-n, n + 1)) / (2 * n + 1)


# ---- cobalt
def phone(s):
    s.ink = COBALT; q = lambda p: (turned(p, -135, (59, 52)) - 59) * .94 + 59
    for x in (19, 99):
        s.part(q(f"M{x - 15} 44C{x - 21} 52 {x - 25} 60 {x - 25} 68C{x - 25} 77 {x + 25} 77 {x + 25} 68C{x + 25} 60 {x + 21} 52 {x + 15} 44C{x + 9} 37 {x - 9} 37 {x - 15} 44Z"), COBALT, wall=5., much=.55, bubbles=1, size=(.09, .30), at=(-.5, -.5))
        s.part(q(disc(x, 69, 24.5, 6.4)), CLEAR, holes=[q(disc(x + a, 69 + b, 2.4, 1.15)) for a, b in ((-11, 0), (0, -2.4), (0, 2.4), (11, 0))], flat=5., much=1., shine=.4, uneven=.15, glow=.3)
    s.part(q(drawn("M19 52C21 34 38 29 59 29C80 29 97 34 99 52", 23, 28, 26, 28, 23)), COBALT, wall=6., much=.75, bubbles=3, size=(.08, .55), at=(-.45, -.62), fuse=.3)


def flights(s):
    q = lambda p: turned(p, 45, (59, 59)); s.ink = COBALT
    for e in (1, -1):
        m = lambda p: q([(59 + e * (x - 59), y) for x, y in path(p)]); s.part(m(soft([(60, 40), (68, 44), (114, 76), (113, 87), (68, 74), (60, 74)], 3)), CLEAR, wall=3.6, much=1.2, cloud=(COBALT, lambda x, y: .22 + 0 * x)); s.part(m(soft([(60, 95), (66, 96), (84, 109), (83, 115), (60, 110)], 2)), CLEAR, much=1.4)
        s.part(m(drawn("M83 53L83 67", 7.5, 8.5, 6)), COBALT, much=.8)
    s.part(q("M59 1C68 5 70 18 70 32L69 88C68 104 64 112 59 117C54 112 50 104 49 88L48 32C48 18 50 5 59 1Z"), COBALT, wall=4.6, much=1.1, bubbles=3, size=(.09, .5)); s.milk(q("M52 19C55 13 63 13 66 19L65 24C61 21 57 21 53 24Z"))


def browser(s):
    s.ink = COBALT; c = (56, 50); s.part(rr(48, 88, 64, 108, 4), CLEAR); s.part(rr(24, 102, 90, 116, 7), CLEAR, much=1.2, size=(.09, .8)); s.rod(arc(*c, 49, -64, 116), (6, 6.5, 6.5, 6), CLEAR, much=1.4)
    land = [inside(p, .5) for p in ("M18 40C22 22 36 10 52 8C60 14 54 22 48 24C50 32 40 34 38 42C32 46 26 44 18 40Z", "M34 58C44 52 56 58 58 66C54 76 50 88 44 92C36 84 36 70 34 58Z", "M68 26C78 18 90 22 104 34L106 58C96 62 92 54 84 52C74 52 66 40 68 26Z", "M76 66C84 62 92 66 92 72C88 80 80 82 76 78Z")]
    s.part(disc(*c, 42), CLEAR, wall=5.5, much=.6, cloud=(COBALT, lambda x, y: .16 + 1.15 * sum(f(x, y) for f in land)), bubbles=4)


def files(s):
    s.ink = COBALT; s.part(soft([(6, 18), (12, 13), (44, 13), (54, 25), (106, 25), (112, 31), (112, 100), (6, 100)], 3), COBALT, wall=4.6, flat=16., much=.8); slab(s, rr(18, 8, 100, 90, 7), CLEAR, 4., much=1.); [s.rod([(30, y), (70 + 10 * (y < 25), y)], 4., COBALT, much=.6) for y in (20, 32)]
    slab(s, soft([(2, 48), (6, 44), (112, 44), (116, 48), (111, 108), (106, 113), (12, 113), (7, 108)], 4), COBALT, much=.9, bubbles=4)


def train(s):
    s.ink = COBALT; [s.part(disc(x, y, a), CLEAR, much=1.) for x, y, a in ((57, 9, 7), (74, 14, 10))]
    s.part(soft([(83, 50), (81, 27), (77, 24), (77, 19), (101, 19), (101, 24), (97, 27), (95, 50)], 2), COBALT, much=.6); s.part(rr(34, 42, 112, 82, 17), COBALT, wall=5.5, much=.8, bubbles=3); s.part(disc(62, 41, 9), CLEAR, much=1.)
    s.part(soft([(8, 28), (2, 26), (3, 20), (50, 20), (51, 26), (45, 28), (45, 88), (8, 88)], 2), COBALT, wall=5., much=.8, holes=[rr(17, 36, 37, 56, 5)], bubbles=1); s.part(rr(2, 80, 113, 92, 6), COBALT, much=.55, size=(.08, .8))
    for x, r in ((25, 15), (62, 12), (92, 12)): s.part(disc(x, 116 - r, r), CLEAR, wall=4., much=1.2); s.part(disc(x, 116 - r, 4.5), COBALT, much=1.6)


def compass(s):
    s.ink = COBALT; hoop(s, 59, 12, 8, 5, CLEAR); c = (59, 67); s.part(disc(*c, 41), CLEAR, wall=5., much=.7); hoop(s, *c, 43, 14, COBALT, much=.9)
    for a in range(0, 360, 90): s.rod([polar(c, 27, a), polar(c, 33, a)], 4, COBALT, much=1.6, shine=0)
    q = lambda p: turned(p, 38, c); s.part(q([(59, 35), (68, 67), (50, 67)]), COBALT, much=2.6, uneven=0); s.milk(q([(50, 67), (68, 67), (59, 99)])); s.part(disc(*c, 5), COBALT, much=2.)


def lune(a, r, b, q):
    """What is left of a disc round a when a disc round b is taken away."""
    a, b = np.array(a, float), np.array(b, float); v = b - a; d = np.hypot(*v); z = (d * d + r * r - q * q) / 2 / d; h = math.sqrt(r * r - z * z); m = a + v / d * z; n = np.array([-v[1], v[0]]) / d * h; g = lambda c, p: math.degrees(math.atan2(*(p - c)[::-1])); i, j = m + n, m - n
    return joined(arc(*a, r, g(a, i), g(a, j) + 360 * (g(a, j) < g(a, i)), n=90), arc(*b, q, g(b, j), g(b, i) - 360 * (g(b, i) > g(b, j)), n=70))


def sleep(s):
    s.ink = COBALT; s.part(soft(lune((52, 62), 52, (76, 48), 42), 4), COBALT, wall=6., much=.95, bubbles=6, size=(.09, .40), at=(-.62, -.45))
    for x, y, z in ((62, 40, 30), (92, 8, 21)): v = z * .27; s.part(soft([(x, y), (x + z, y), (x + z, y + v), (x + v * 1.35, y + z - v), (x + z, y + z - v), (x + z, y + z), (x, y + z), (x, y + z - v), (x + z - v * 1.35, y + v), (x, y + v)], 1), CLEAR, much=1.1, cloud=(COBALT, lambda x_, y_: .30 + 0 * x_), size=(.09, .5))


def security(s):
    s.ink = COBALT; s.rod("M30 62L30 38C30 18 42 8 59 8C76 8 88 18 88 38L88 62", 13, CLEAR, much=1.1); slab(s, rr(10, 48, 108, 116, 17), COBALT, 6.5, much=.9, bubbles=5)
    s.milk(joined(arc(59, 75, 8.5, 118, 422), [(66, 99), (52, 99)]))


def scanner(s):
    s.ink = COBALT
    for e, f in ((1, 1), (-1, 1), (1, -1), (-1, -1)): s.rod(bent([(59 - e * 53, 59 - f * 28), (59 - e * 53, 59 - f * 53), (59 - e * 28, 59 - f * 53)], 13), 9, CLEAR, much=1.2, cloud=(COBALT, lambda x, y: .28 + 0 * x))
    for x, w in ((28, 9), (41, 5), (53, 11), (67, 5), (78, 5), (90, 9)): s.rod([(x, 28), (x, 90)], w, COBALT, much=1.1 if w > 5 else 1.8)
    s.milk([(11, 59), (107, 59)], pen=(3, 5.4, 3,))


def downloads(s):
    s.ink = COBALT; s.part(joined("M4 74C6 100 24 115 59 115C94 115 112 100 114 74", "M102 74C99 92 84 101 59 101C34 101 19 92 16 74"), CLEAR, much=1.1); s.part(soft([(44, 5), (74, 5), (74, 46), (94, 46), (59, 88), (24, 46), (44, 46)], 4), COBALT, wall=6., much=.95, bubbles=4)


# ---- amber
def coffee(s):
    s.ink = AMBER
    for x, e in ((37, 1), (59, -1)): s.rod(f"M{x} 24C{x - 7 * e} 19 {x + 6 * e} 12 {x - e} 3", (5.4, 4.8, 1.8), CLEAR, much=2., shine=.6)
    s.rod("M74 50C100 38 119 50 112 70C107 84 90 88 70 84", (13, 10, 9, 9, 13), AMBER, much=.55, size=(.09, .7), fuse=.4)
    body = joined(arc(48, 38, 41, 180, 360, 9.5), "M89 38C89 66 82 84 70 97L26 97C14 84 7 66 7 38"); s.part(joined(arc(48, 52, 36, 180, 360, 6.5), "M84 52C82 70 76 82 67 91L29 91C20 82 14 70 12 52"), DARK, much=.46, uneven=0, shine=0, glow=.5, bubbles=0)
    s.thread(arc(48, 52, 35.5, 176, 4, 6.5), 1.7, .85, "#FFD98A"); s.thread(arc(48, 52, 35.5, 184, 356, 6.5), 1., .55, "#FFD98A")
    s.part(body, AMBER, wall=3.8, much=lambda x, y: .74 - .30 * step(1.02, .95, np.hypot((x - 48) / 41, (y - 38) / 9.5)), bubbles=4, at=(-.55, -.45), size=(.10, .42), bend=.3)
    hoop(s, 48, 38, 39, 4.6, AMBER, 8.5, much=.8, size=(.10, .8), glow=.6); s.part(disc(48, 103, 27, 9), AMBER, much=.75, size=(.10, .4))


def weather(s):
    s.ink = COBALT; c = (43, 44)
    for i, a in enumerate(range(0, 360, 45)): s.rod([polar(c, 25, a), polar(c, 42 if i % 2 else 45, a + 2)], (12, 7, 5, 2.4), AMBER, much=.8)
    s.part(disc(*c, 27), AMBER, wall=5., much=.85, bubbles=3, fuse=.12)
    s.part("M34 113C16 113 7 102 8 89C9 77 20 69 32 72C35 53 50 45 65 48C77 50 85 58 87 68C104 64 117 75 116 91C115 105 105 113 91 113Z", CLEAR, wall=4.6, much=.9, cloud=(COBALT, lambda x, y: .75 * step(82, 116, y + 9 * cloudy(x, y, 22, 5))), bubbles=5, size=(.09, .26))


def home(s):
    s.ink = AMBER; s.part(rr(80, 16, 95, 50, 4), CLEAR, much=1.2); s.part(rr(17, 50, 101, 115, 9), AMBER, wall=5., flat=20., much=.6, holes=[rr(45, 78, 73, 122, 6)], bubbles=4); s.part(soft([(59, 4), (115, 53), (110, 62), (8, 62), (3, 53)], 4), AMBER, wall=6.5, flat=20., much=1.15, holes=[disc(59, 39, 9)], bubbles=2)


def radio(s):
    s.ink = AMBER; s.rod([(84, 34), (106, 5)], (5, 4, 3.4), CLEAR, much=1.6); [s.part(rr(x, 100, x + 15, 114, 5), CLEAR, much=1.2) for x in (18, 85)]; slab(s, rr(2, 27, 116, 107, 19), AMBER, 6., much=.75, bubbles=4)
    hoop(s, 41, 67, 24, 7, AMBER, much=1.); s.part(disc(41, 67, 20.5), AMBER, wall=4., much=1.); s.milk([(76, 47), (104, 47)], pen=(5,)); [s.part(disc(x, 81, 8.5), CLEAR, much=1.) for x in (79, 101)]


def recipes(s):
    s.ink = AMBER; [s.rod(f"M{59 - e * 46} 58C{59 - e * 62} 56 {59 - e * 62} 78 {59 - e * 46} 76", 7, CLEAR, much=1.3) for e in (1, -1)]
    s.part("M12 46L106 46C108 74 106 92 98 103C95 109 91 111 85 111L33 111C27 111 23 109 20 103C12 92 10 74 12 46Z", AMBER, wall=6., much=.8, bubbles=5); s.part(disc(59, 13, 8.5), CLEAR, much=1.1); s.part("M10 44C16 26 36 19 59 19C82 19 102 26 108 44C108 50 104 51 100 51L18 51C14 51 10 50 10 44Z", CLEAR, wall=4.6, much=1., cloud=(AMBER, lambda x, y: .2 + 0 * x))


def books(s):
    s.ink = AMBER; q = lambda p: turned(p, 13, (100, 113))
    slab(s, rr(4, 10, 35, 114, 6), AMBER, 5., much=1.15, bubbles=2); slab(s, rr(36, 24, 64, 114, 6), CLEAR, 4.4, much=1.); slab(s, q(rr(72, 17, 100, 113, 6)), AMBER, 5., much=.65, bubbles=2)
    for p in ([(12, 28), (27, 28)], [(12, 96), (27, 96)], q([(79, 34), (93, 34)]), q([(79, 97), (93, 97)])): s.milk(p, pen=(4.4,))
    [s.rod([(43, y), (57, y)], 4.4, AMBER, much=1.) for y in (40, 97)]


def assistant(s):
    s.ink = AMBER; s.part("M34 88C46 98 72 98 84 88C86 96 92 102 97 108C99 114 95 116 90 116L28 116C23 116 19 114 21 108C26 102 32 96 34 88Z", AMBER, wall=6., much=.95, bubbles=2)
    s.part(disc(59, 48, 46), CLEAR, wall=6., much=.7, cloud=(AMBER, lambda x, y: .95 * np.exp(-((x - 59 - 8 * np.sin(y / 9)) ** 2 / (2 * (4 + .30 * np.maximum(y - 12, 0)) ** 2))) * step(10, 52, y + 6 * cloudy(x, y * .5, 12, 12)) * step(45, 30, np.hypot(x - 59, y - 48))), bubbles=8, size=(.10, .34))


def flashlight(s):
    s.ink = AMBER; hoop(s, 59, 18, 14, 5.5, CLEAR); s.part(soft([(43, 27), (75, 27), (89, 42), (29, 42)], 3), AMBER, much=.7); s.part(rr(25, 38, 93, 102, 16), CLEAR, wall=4.6, much=.8, bubbles=2)
    s.part("M64 43C62 56 78 64 76 80C74 91 68 96 59 96C50 96 43 90 42 80C41 71 47 66 49 58C52 61 54 63 54 66C59 60 63 53 64 43Z", AMBER, much=.75, glow=2., bubbles=0, size=(.09, .3)); s.milk("M60 72C64 79 67 82 66 87C65 92 62 94 59 94C56 94 53 92 53 87C53 82 58 79 60 72Z", "#FFD45A"); s.part(rr(20, 97, 98, 114, 8), AMBER, much=.7, size=(.09, .8))


def tickets(s):
    s.ink = AMBER; q = lambda p: turned(p, -16, (59, 59)); p = joined(arc(8, 34, 7, 180, 270), arc(110, 34, 7, 270, 360), arc(117, 59, 11, 270, 90), arc(110, 84, 7, 0, 90), arc(8, 84, 7, 90, 180), arc(1, 59, 11, 90, -90)); s.part((q(p) - 59) * .95 + 59, AMBER, wall=5.5, flat=20., much=.85, bubbles=3); s.milk(q(soft(star(48, 59, 18, 8.4), 2))); s.milk(q(drawn([(82, 36), (82, 82)], 2.6)))


def pets(s):
    s.ink = AMBER; s.rod("M80 100C104 106 116 88 108 72C102 60 92 66 97 75", (13, 11, 9, 8, 7), AMBER, much=.6); s.part("M52 40C78 40 92 78 92 97C92 109 86 114 74 114L30 114C18 114 12 109 12 97C12 78 26 40 52 40Z", AMBER, wall=6., much=.75, bubbles=5)
    [s.part(disc(x, 108, 13, 7.5), AMBER, much=.6, size=(.08, .5)) for x in (37, 67)]; s.part("M21 34C17 22 18 8 23 5C28 3 35 10 40 14C48 12 56 12 64 14C69 10 76 3 81 5C86 8 87 22 83 34C84 51 71 62 52 62C33 62 20 51 21 34Z", AMBER, wall=5., much=.85, bubbles=1, fuse=.4)
    [s.part(disc(x, 34, 3.4, 4.6), DARK, much=5., uneven=0) for x in (38, 66)]; s.part("M48 45L56 45C57 47 54 50 52 50C50 50 47 47 48 45Z", DARK, much=5., uneven=0, shine=0); [s.rod(l, 1.5, CLEAR, much=2, shine=0) for l in ([(30, 46), (8, 42)], [(30, 50), (9, 53)], [(74, 46), (96, 42)], [(74, 50), (95, 53)])]


# ---- bottle green
def settings(s):
    s.ink = BOTTLE; c = (59, 59); s.part(soft(gear(*c, 56, 8, 15, 22.5, .50), 2), BOTTLE, wall=5., flat=16., much=.85, holes=[disc(*c, 14)], bubbles=6); hoop(s, *c, 21, 8.5, CLEAR, much=1.1)


def plants(s):
    s.ink = BOTTLE; stem = lambda l: s.rod(l, (4.4, 3.6, 3), BOTTLE, much=1.3)
    stem("M59 100C60 70 58 40 60 22"); stem("M59 84C52 66 42 54 32 46"); stem("M60 78C68 62 78 52 88 44")
    for p in ("M60 34C50 26 50 10 61 1C71 10 71 26 60 34Z", "M38 53C24 56 10 48 5 32C22 29 36 36 38 53Z", "M82 51C82 34 95 24 113 26C111 43 98 54 82 51Z"): s.part(p, BOTTLE, wall=3.8, much=.95)
    s.part("M41 62L77 62C78 68 74 70 74 74C90 80 95 92 90 104C87 112 80 116 70 116L48 116C38 116 31 112 28 104C23 92 28 80 44 74C44 70 40 68 41 62Z", CLEAR, wall=5., much=.9, cloud=(BOTTLE, lambda x, y: .26 * step(87, 89, y)), bubbles=6); s.rod([(40, 61), (78, 61)], 6, CLEAR, much=1.3)


def maps(s):
    s.ink = BOTTLE; s.part(disc(59, 101, 45, 14), CLEAR, much=1., size=(.08, .5)); s.part("M59 104C54 84 22 66 22 38C22 17 38 3 59 3C80 3 96 17 96 38C96 66 64 84 59 104Z", BOTTLE, wall=6.5, much=.85, holes=[disc(59, 38, 14)], bubbles=5); s.part(disc(59, 38, 15), CLEAR, much=.7)


def wallet(s):
    s.ink = BOTTLE; [s.part(disc(x, 14, 8.5), CLEAR, much=1.1) for x in (52, 67)]; s.part("M24 34C8 52 2 72 6 90C9 106 22 114 40 114L78 114C96 114 109 106 112 90C116 72 110 52 94 34Z", BOTTLE, wall=6., much=.8, bubbles=6); s.rod("M20 38C32 22 86 22 98 38", (9, 9.5, 9), CLEAR, much=1.3); s.rod("M33 58C30 70 30 84 34 96", (2, 4, 2), BOTTLE, much=1.); s.rod("M85 58C88 70 88 84 84 96", (2, 4, 2), BOTTLE, much=1.)


def tasks(s): s.ink = BOTTLE; s.part(disc(59, 59, 56), BOTTLE, wall=7.5, flat=34., much=.85, bubbles=8); s.milk(bent([(33, 61), (51, 79), (87, 40)], 5), pen=(12, 13, 12,))


def notes(s):
    s.ink = BOTTLE; slab(s, rr(6, 4, 94, 114, 12), BOTTLE, much=.75, bubbles=4); [s.milk([(21, y), (x, y)], pen=(4.6,)) for y, x in ((27, 78), (43, 78), (59, 62))]
    q = lambda p: turned(p, 45, (84, 80)); s.part(q(rr(75, 34, 93, 106, 5)), CLEAR, much=1.); s.part(q([(75.5, 103), (92.5, 103), (84, 122)]), BOTTLE, much=1.3)


def travel(s):
    s.ink = BOTTLE; s.rod(bent([(40, 34), (40, 9), (78, 9), (78, 34)], 9), 7.5, CLEAR, much=1.3); [s.part(rr(x, 104, x + 13, 116, 5), CLEAR, much=1.3) for x in (18, 87)]; slab(s, rr(3, 27, 115, 109, 17), BOTTLE, 6., much=.8, bubbles=5); [s.part(rr(x, 26, x + 11, 110, 4), BOTTLE, much=.8, size=(.08, .8)) for x in (25, 82)]; [s.milk(rr(x, 50, x + 14, 61, 3)) for x in (23.5, 80.5)]


def photos(s):
    s.ink = BOTTLE; w = rr(14, 14, 104, 104, 13); f = inside("M0 88C16 78 30 46 42 43C54 44 62 72 72 73C80 72 92 62 120 84L120 120L0 120Z", .5); s.part(w, CLEAR, wall=4., flat=16., much=.7, cloud=(BOTTLE, lambda x, y: (.55 + .5 * step(60, 110, y)) * f(x, y)), bubbles=4); s.part(disc(79, 38, 10), CLEAR, much=1.2)
    s.part(rr(3, 3, 115, 115, 23), BOTTLE, holes=[rr(17, 17, 101, 101, 12)], much=1., size=(.09, .5))


def games(s):
    s.ink = BOTTLE; s.part("M30 27L88 27C104 27 110 42 114 66C118 88 114 100 103 100C93 100 87 91 80 82L38 82C31 91 25 100 15 100C4 100 0 88 4 66C8 42 14 27 30 27Z", BOTTLE, wall=6., much=.85, bubbles=5); [s.milk(p) for p in (soft([(30, 43), (39, 43), (39, 50), (46, 50), (46, 59), (39, 59), (39, 66), (30, 66), (30, 59), (23, 59), (23, 50), (30, 50)], 1),)]; [s.milk(disc(x, y, 6)) for x, y in ((78, 61), (92, 48))]


def school(s):
    s.ink = BOTTLE; s.part("M27 74L91 74C100 90 108 99 105 107C103 112 98 113 92 113L26 113C20 113 15 112 13 107C10 99 18 90 27 74Z", BOTTLE, much=.42, uneven=0, shine=0); s.thread([(27, 74), (91, 74)], 2., .8, "#D8F2C8"); s.part("M44 8L74 8L74 42C82 60 106 92 109 102C111 112 104 116 94 116L24 116C14 116 7 112 9 102C12 92 36 60 44 42Z", CLEAR, wall=4.4, much=.9, bubbles=3, bend=.3); s.rod([(41, 8), (77, 8)], 8, CLEAR, much=1.3)
    [s.part(disc(x, y, a), CLEAR, much=.8, glow=1.6) for x, y, a in ((48, 96, 6), (66, 86, 4.4), (74, 101, 5))]


# ---- ruby
def calendar(s):
    s.ink = RUBY; slab(s, rr(4, 14, 114, 115, 17), RUBY, 6., much=.62, bubbles=4); s.part(joined(arc(21, 31, 17, 180, 270), arc(97, 31, 17, 270, 360), [(114, 44), (4, 44)]), RUBY, much=.75, shine=0, flat=12.); [s.rod([(x, 6), (x, 29)], 9.5, CLEAR, much=1.3) for x in (34, 84)]; s.milk(bent([(38, 62), (80, 62), (56, 102)], 8), pen=(10,))


def messages(s):
    s.ink = RUBY; p = rr(36, 4, 116, 66, 22); s.part(joined(p[:47], "M109 60C108 70 114 78 112 83C109 88 94 82 84 66", p[57:]), CLEAR, wall=5., much=.9, cloud=(RUBY, lambda x, y: .16 * step(20, 80, y)), bubbles=3)
    p = rr(2, 32, 88, 98, 24); s.part(joined(p[:57], "M48 98C40 108 26 116 16 115C10 112 18 104 12 93", p[67:]), RUBY, wall=6., much=.75, bubbles=4); [s.milk(disc(x, 64, 6.6)) for x in (24, 45, 66)]


def health(s): s.ink = RUBY; s.part("M59 110C36 92 3 70 3 38C3 18 17 6 33 6C45 6 54 13 59 23C64 13 73 6 85 6C101 6 115 18 115 38C115 70 82 92 59 110Z", RUBY, wall=8., much=.75, bubbles=8, size=(.10, .30)); s.milk(bent([(20, 57), (42, 57), (51, 38), (64, 76), (73, 57), (98, 57)], 3), pen=(3, 5, 5, 5, 3,))


def food(s):
    s.ink = RUBY; s.rod("M32 78C32 48 48 22 76 8", (4, 4, 4.6, 6), CLEAR, much=1.6); s.rod("M86 74C88 50 84 26 76 8", (4, 4, 4.6, 6), CLEAR, much=1.6); s.part("M72 12C54 2 34 6 22 22C40 32 62 30 72 12Z", CLEAR, wall=3.6, much=1.2)
    s.part("M32 66C44 58 60 68 60 86C60 104 48 114 32 114C16 114 4 104 4 86C4 68 20 58 32 66Z", RUBY, wall=7., much=.85, bubbles=4); s.part("M87 62C99 54 115 64 115 82C115 100 103 110 87 110C71 110 60 100 60 82C60 64 75 54 87 62Z", RUBY, wall=7., much=.85, bubbles=3)


def video(s):
    s.ink = RUBY; [s.part(disc(x, 27, r), CLEAR, wall=4.6, much=1., bubbles=2) for x, r in ((28, 23), (70, 19))]; [s.part(disc(x, 27, 5.5), RUBY, much=1.) for x in (28, 70)]; s.part(soft([(80, 74), (112, 54), (117, 58), (117, 104), (112, 108), (80, 88)], 3), CLEAR, wall=4., much=1.2); slab(s, rr(2, 49, 90, 113, 15), RUBY, 6., much=.8, bubbles=4); s.milk(soft([(36, 66), (62, 81), (36, 96)], 2))


def gifts(s):
    s.ink = RUBY; [s.part([(59 + e * (x - 59), y) for x, y in path("M59 38C44 4 20 0 13 14C8 28 34 38 59 38Z")], CLEAR, wall=4.4, much=1.1) for e in (1, -1)]; s.part(rr(12, 54, 106, 115, 8), RUBY, wall=6., much=.75, bubbles=4); s.part(rr(4, 34, 114, 60, 7), RUBY, wall=5., much=1., bubbles=1); s.milk(rr(52, 43, 66, 114.5, 2)); s.part(disc(59, 37, 9), RUBY, much=.9)


def sports(s): s.ink = RUBY; s.part(disc(59, 59, 56), RUBY, wall=7., much=.7, bubbles=6); [s.milk(l, pen=(3.2,)) for l in ([(59, 4), (59, 114)], [(4, 59), (114, 59)], arc(-6, 59, 48, -57, 57), arc(124, 59, 48, 123, 237))]


def recorder(s):
    s.ink = RUBY; s.rod("M20 48L20 58C20 80 36 91 59 91C82 91 98 80 98 58L98 48", 8, CLEAR, much=1.3); s.rod([(59, 91), (59, 110)], 8.5, CLEAR, much=1.3); s.rod([(34, 111), (84, 111)], 9, CLEAR, much=1.3); s.part(rr(34, 3, 84, 80, 25), RUBY, wall=6., much=.85, bubbles=4); [s.milk([(a, y), (b, y)], pen=(3.6,)) for y, a, b in ((27, 45, 73), (38, 43, 75), (49, 43, 75))]


def car(s):
    s.ink = RUBY; s.part("M26 56C32 34 40 24 54 23L72 23C86 24 93 36 99 56Z", CLEAR, wall=4.4, much=1.); s.rod([(64, 25), (64, 56)], 5, RUBY, much=.8); s.part("M4 74C4 60 12 54 26 53L94 53C108 54 115 62 115 76L115 86C115 92 111 94 106 94L12 94C6 94 4 92 4 86Z", RUBY, wall=6., much=.85, bubbles=4); s.milk(disc(106, 68, 4.2, 5))
    for x in (30, 88): s.part(disc(x, 92, 16.5), RUBY, much=1.1); s.part(disc(x, 92, 7), CLEAR, much=1., bend=.3); s.milk(disc(x, 92, 5))


def translate(s):
    s.ink = RUBY; slab(s, rr(44, 44, 117, 117, 15), CLEAR, 4.6, much=.9); ink = lambda p, w: s.rod(p, w, RUBY, much=1.7, uneven=0); ink([(82, 53), (84, 60)], 6); ink("M95 71C91 89 80 101 59 109", 6); ink("M72 71C77 89 88 101 108 109", 6); ink([(58, 70), (109, 70)], 6)
    slab(s, rr(1, 1, 65, 65, 15), RUBY, 5., much=.85, bubbles=2); [s.milk(l, pen=(6.4,)) for l in ([(17, 51), (33, 15)], [(49, 51), (33, 15)], [(24, 40), (42, 40)])]


# ---- smoky violet
def camera(s):
    s.ink = SMOKE; s.part(rr(39, 10, 79, 42, 10), SMOKE, wall=4.2, much=.85, uneven=.2, size=(.08, .3)); s.part(rr(14, 19, 32, 36, 6), CLEAR, much=1.4, uneven=.2, shine=.6)
    s.part(rr(2, 27, 116, 106, 21), SMOKE, wall=6.5, flat=22., much=lambda x, y: .46 + .40 * step(70, 112, y) + .15 * step(60, 10, y), bubbles=4, size=(.09, .30), holes=[disc(60, 67, 22)])
    hoop(s, 60, 67, 27, 10, SMOKE, much=1.05); s.part(disc(60, 67, 23), CLEAR, wall=5., much=.6, cloud=(SMOKE, lambda x, y: .16 + .62 * step(2, 22, np.hypot(x - 64, y - 72))), size=(.17, .60), at=(-.46, -.52), shine=1.15, bubbles=1)


def podcasts(s):
    s.ink = SMOKE; s.rod("M20 72C14 28 34 9 59 9C84 9 104 28 98 72", (9, 10, 11, 10, 9), CLEAR, much=1.3, fuse=.3)
    for e in (1, -1): m = lambda p: [(59 + e * (x - 59), y) for x, y in path(p)]; s.part(m(rr(29, 62, 44, 111, 7)), CLEAR, much=1.2); s.part(m(rr(4, 58, 36, 115, 15)), SMOKE, wall=6., much=.8, bubbles=3)


def calculator(s):
    s.ink = SMOKE; slab(s, rr(12, 2, 106, 116, 16), SMOKE, 6., much=.6, bubbles=4); s.part(rr(24, 14, 94, 38, 7), SMOKE, much=.9, flat=7.); s.milk([(70, 26), (84, 26)], pen=(5,))
    [s.milk(disc(33 + 26 * i, 55 + 21 * j, 7.4)) for i in range(3) for j in range(3) if (i, j) != (2, 2)]; s.part(disc(85, 97, 8), SMOKE, much=1.9)


def bank(s):
    s.ink = SMOKE
    for x in (22, 46.7, 71.3, 96): s.rod([(x, 47), (x, 98)], (13, 11.5, 13), CLEAR, much=1.1); [s.rod([(x - 4.5, y + 5), (x + 4.5, y - 5)], 2.6, SMOKE, much=.9, shine=0) for y in (58, 71, 84)]
    s.part(rr(8, 40, 110, 53, 4), SMOKE, much=.8, size=(.08, .8)); s.part(soft([(59, 3), (113, 36), (113, 42), (5, 42), (5, 36)], 2), SMOKE, wall=5.5, much=.9, bubbles=3); s.part(rr(8, 94, 110, 105, 4), SMOKE, much=.8, size=(.08, .8)); s.part(rr(2, 103, 116, 115, 5), SMOKE, much=.9, size=(.08, .8))


def store(s):
    s.ink = SMOKE; [s.rod([(x, 44), (x, 112)], 7, CLEAR, much=1.3) for x in (14, 104)]; slab(s, rr(6, 76, 112, 115, 8), SMOKE, 5., much=.8, bubbles=3); s.part(rr(12, 5, 106, 19, 6), CLEAR, much=1.2)
    for i in range(5):
        a, b, c, d = 12 + 18.8 * i, 30.8 + 18.8 * i, 2 + 22.8 * i, 24.8 + 22.8 * i; s.part(joined([(a, 13), (b, 13), (d, 46)], arc((c + d) / 2, 46, 11.4, 0, 180)), CLEAR if i % 2 else SMOKE, wall=3.6, much=1. if i % 2 else 1., uneven=.1, size=(.08, .5))


def shopping(s):
    s.ink = SMOKE; s.rod("M38 48C36 14 46 5 59 5C72 5 82 14 80 48", 5.6, CLEAR, much=1.5); s.part(soft([(16, 34), (102, 34), (112, 108), (106, 115), (12, 115), (6, 108)], 4), SMOKE, wall=6.5, much=.72, bubbles=7); s.rod("M35 52C35 84 46 88 59 88C72 88 83 84 83 52", 5.6, CLEAR, much=1.2); [s.milk(disc(x, 50, 4)) for x in (35, 83)]


def fitness(s):
    s.ink = SMOKE; q = lambda p: turned(p, -35, (59, 59)); s.rod(q([(0, 59), (118, 59)]), 11, CLEAR, much=1.2, size=(.09, .8))
    for e in (1, -1):
        for x, w, h, m in ((14, 11, 19, .7), (27, 14, 31, .85)): x = 59 + e * (x - 59); s.part(q(rr(x - w / 2, 59 - h, x + w / 2, 59 + h, 5.5)), SMOKE, wall=4.6, much=m, bubbles=1, size=(.09, .5))


def music(s):
    s.ink = SMOKE; s.rod("M54 90L54 9", 9, CLEAR, much=1.3); s.part("M51 5C60 2 63 13 76 22C94 34 105 50 93 74C91 79 85 77 86 72C90 55 76 48 58 45C51 44 50 38 50 32Z", SMOKE, wall=5., much=.85, bubbles=2); s.part(turned(disc(35, 91, 26, 21), -22, (35, 91)), SMOKE, wall=6., much=.85, bubbles=4)


def passwords(s):
    s.ink = SMOKE; q = lambda p: turned(p, -45, (59, 59)); [s.part(q(rr(x, 64, x + 11, 85, 4)), SMOKE, much=.8) for x in (82, 101)]; s.rod(q([(44, 59), (115, 59)]), 12, CLEAR, much=1.2, size=(.09, .8)); s.part(q(disc(22, 59, 32)), SMOKE, wall=6., much=.8, holes=[q(disc(19, 59, 13))], bubbles=4)


def meetings(s):
    s.ink = SMOKE; s.rod([(59, 58), (59, 106)], 8, CLEAR, much=1.3); s.rod([(45, 110), (73, 110)], 9, CLEAR, much=1.3); s.part(rr(27, 48, 91, 61, 6), CLEAR, much=1.3, size=(.08, .8))
    for e in (1, -1): m = lambda p: [(59 + e * (x - 59), y) for x, y in path(p)]; [s.part(m(drawn(l, 6)), CLEAR, much=1.5) for l in ([(86, 80), (82, 112)], [(107, 80), (113, 112)])]; s.part(m(drawn([(106, 78), (112, 16)], 14, 12, 14)), SMOKE, much=.7); s.part(m(rr(75, 70, 114, 86, 7)), SMOKE, much=.7, size=(.08, .7))


# ---- sea green
def mail(s):
    s.ink = SEA; slab(s, rr(2, 18, 116, 102, 14), SEA, 6., much=.6, bubbles=5); s.part("M12 18L106 18C116 18 118 26 112 32L69 67C62 73 56 73 49 67L6 32C0 26 2 18 12 18Z", SEA, wall=5., flat=20., much=.75, bubbles=1); s.part(disc(59, 66, 13.5), CLEAR, much=1.); s.milk(disc(59, 66, 7.5))


def contacts(s):
    s.ink = SEA; f = inside("M14 128C14 90 34 76 59 76C84 76 104 90 104 128Z", .5); g = inside(disc(59, 43, 20), .5); s.part(disc(59, 59, 56), CLEAR, wall=6.5, much=.6, cloud=(SEA, lambda x, y: 1.35 * np.maximum(f(x, y), g(x, y)) + .05), bubbles=7)
    hoop(s, 59, 59, 52, 7, SEA, much=.9)


def clock(s):
    s.ink = SEA; [s.rod([(59 - e * 28, 94), (59 - e * 39, 113)], (9, 11), CLEAR, much=1.3) for e in (1, -1)]; [s.part(turned(disc(59 - e * 33, 14, 17, 12), -e * 38, (59 - e * 33, 14)), CLEAR, wall=4., much=1.1) for e in (1, -1)]; c = (59, 61); s.part(disc(*c, 42), CLEAR, wall=5., much=.7, bubbles=3); hoop(s, *c, 42, 13, SEA, much=.85); [s.rod([polar(c, 28, a), polar(c, 32, a)], 4, SEA, much=1.6, shine=0) for a in range(0, 360, 90)]; s.rod([c, (59, 38)], 6.5, SEA, much=2.); s.rod([c, (76, 70)], 6.5, SEA, much=2.); s.part(disc(*c, 5.5), SEA, much=1.6)


def search(s):
    s.ink = SEA; s.rod([(76, 76), (109, 109)], (9, 15, 17), SEA, much=.75, size=(.09, .8)); s.part(disc(46, 46, 36), CLEAR, much=.45, size=(.10, .40), bubbles=2); hoop(s, 46, 46, 38, 12, SEA, much=.9)


def cloud(s):
    s.ink = SEA; q = lambda p, z, dx, dy: path(p) * z + (dx, dy); p = "M34 113C16 113 7 102 8 89C9 77 20 69 32 72C35 53 50 45 65 48C77 50 85 58 87 68C104 64 117 75 116 91C115 105 105 113 91 113Z"; s.part(q(p, .62, 45, -22), CLEAR, wall=4., much=1.); s.part(q(p, 1.02, -5, -12), SEA, wall=6., much=.8, bubbles=7)


def calm(s):
    s.ink = SEA; leaf = "M59 100C40 84 38 52 59 16C80 52 78 84 59 100Z"
    for a, c, z in ((-74, CLEAR, .98), (74, CLEAR, .98), (-48, SEA, 1.), (48, SEA, 1.), (-24, CLEAR, 1.04), (24, CLEAR, 1.04), (0, SEA, 1.1)): s.part((turned(leaf, a, (59, 97)) - (59, 97)) * z * .86 + (59, 93), c, wall=4., much=1. if c == CLEAR else .72, bubbles=1, size=(.08, .4), fuse=.35)
    s.part("M22 90C34 98 84 98 96 90C98 104 82 112 59 112C36 112 20 104 22 90Z", SEA, much=.6)


def people(s):
    s.ink = SEA; one = lambda x, y, z, c, m: (s.part((path("M0 36C22 36 31 58 31 80C31 88 27 90 20 90L-20 90C-27 90 -31 88 -31 80C-31 58 -22 36 0 36Z") * z) + (x, y), c, wall=5., much=m, bubbles=3), s.part(disc(x, y + 17 * z, 18 * z), c, wall=4.6, much=m, fuse=.3))
    one(26, 27, .84, CLEAR, 1.); one(92, 27, .84, CLEAR, 1.); one(59, 14, 1.12, SEA, .8)


def drawing(s):
    s.ink = SEA; q = lambda p: turned(p, 45, (59, 59)); s.part(q("M59 -18C64 -18 67 8 67 44L51 44C51 8 54 -18 59 -18Z"), CLEAR, much=.9); s.part(q(rr(49, 42, 69, 64, 4)), CLEAR, much=1.4); s.part(q("M49 62L69 62C76 78 74 90 68 100C64 108 61 114 59 126C57 114 54 108 50 100C44 90 42 78 49 62Z"), SEA, wall=6., much=.95, bubbles=2); s.part("M12 108C4 100 12 92 26 98C40 104 54 100 60 106C66 114 52 117 38 117C26 117 18 114 12 108Z", SEA, much=.8)


def tv(s):
    s.ink = SEA; [s.rod([(59 - e * 4, 32), (59 - e * 27, 5)], (5, 4, 4), CLEAR, much=1.5) for e in (1, -1)]; [s.rod([(59 - e * 30, 100), (59 - e * 38, 115)], (8, 6.5), CLEAR, much=1.4) for e in (1, -1)]; slab(s, rr(3, 27, 115, 105, 18), SEA, 5.5, much=.8, holes=[rr(15, 38, 86, 94, 13)], bubbles=2); slab(s, rr(13, 36, 88, 96, 14), CLEAR, 4., much=.8, cloud=(SEA, lambda x, y: .45 * step(66, 70, y + 3 * np.sin(x / 9)))); [s.milk(disc(100.5, y, 5)) for y in (50, 68)]


def work(s):
    s.ink = SEA; s.rod(bent([(40, 36), (40, 12), (78, 12), (78, 36)], 9), 8, CLEAR, much=1.3); slab(s, rr(3, 29, 115, 112, 15), SEA, 6., much=.7, bubbles=4); s.part("M5 40L113 40C113 60 96 70 59 72C22 70 5 60 5 40Z", SEA, flat=9., much=.6, shine=0); s.milk(rr(51, 62, 67, 80, 4))


def news(s):
    s.ink = SEA; s.part(rr(88, 34, 116, 112, 9), CLEAR, wall=4., much=1.2); slab(s, rr(2, 7, 98, 112, 11), SEA, 5.5, much=.62, bubbles=3); s.milk([(18, 27), (82, 27)], pen=(9,)); s.part(rr(14, 43, 48, 73, 5), SEA, much=1.1, flat=7.); [s.milk([(a, y), (82, y)], pen=(4.2,)) for y, a in ((47, 59), (58, 59), (69, 59), (84, 18), (96, 18))]


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Glass(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Blown Glass", has=JOBS, draw=draw, halo=.95)
