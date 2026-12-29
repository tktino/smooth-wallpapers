"""Topiary: things clipped from living hedge, with flowers for the second color. Drawn with shears.py. Needs numpy and Pillow."""
from shears import *


def rr(x0, y0, x1, y1, r): return joined(arc(x0 + r, y0 + r, r, 180, 270), arc(x1 - r, y0 + r, r, 270, 360), arc(x1 - r, y1 - r, r, 0, 90), arc(x0 + r, y1 - r, r, 90, 180))
def polar(c, r, a): return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def phone():
    b = Hedge(); b.bush("M34 42C36 34 72 34 74 42C78 54 94 66 98 84C100 96 96 102 88 102L20 102C12 102 8 96 10 84C14 66 30 54 34 42Z", BOX, cuts=[("M24 96L84 96", 2.2)])
    b.bush("M4 30C8 8 34 6 54 6C74 6 100 8 104 30C106 40 102 46 92 46C82 46 78 42 78 34C78 28 68 26 54 26C40 26 30 28 30 34C30 42 26 46 16 46C6 46 2 40 4 30Z", PLUM); b.bush(disc(54, 70, 20), YEW, twigs=0, high=.6); b.ring(54, 70, 14.5, 9, 4.9, "daisy", WHITE); b.bloom(54, 70, 6.4, "rose", PINK, 1); return b


def messages():
    b = Hedge(); b.stem([(58, 58), (58, 96)], 7); b.pot(58, 88, 107, 36); b.bush("M22 4L86 4C98 4 104 12 104 24L104 44C104 58 98 64 86 64L46 64L26 84L28 64L22 64C10 64 4 58 4 44L4 24C4 12 10 4 22 4Z", GOLD); [b.bloom(x, 34, 9.4, "rose", RED, k) for k, x in enumerate((28, 54, 80))]; return b


def camera():
    b = Hedge(); b.bush("M32 34L40 16C42 12 66 12 68 16L76 34Z", YEW); b.bush(rr(82, 20, 98, 36, 5), COPPER, twigs=0); b.bush(rr(4, 30, 104, 98, 13), YEW, deep=14); b.bush(disc(54, 64, 28), LIME, twigs=0, bloom=("four", LAVENDER, 3.5, 1.7)); b.bush(disc(54, 64, 14), YEW, twigs=0, high=1.2); b.bloom(54, 64, 8.4, "rose", PINK, 2); b.bloom(20, 44, 5.4, "daisy", WHITE, 1); return b


def browser():
    b = Hedge(); b.stem([(54, 78), (54, 96)], 7); b.pot(54, 88, 107, 38); b.bush(disc(54, 44, 42), BOX, deep=40, twigs=0, bloom=("four", BLUE, 3.5, 1.5))
    for q in ("M18 28C28 10 50 4 56 12C58 22 46 26 44 34C40 44 32 40 28 48C20 50 12 40 18 28Z", "M36 54C48 50 56 58 52 68C48 78 44 84 38 82C32 76 30 62 36 54Z", "M66 22C78 14 88 26 91 40C92 54 86 66 79 70C71 68 75 58 68 52C58 46 58 30 66 22Z"): b.bush(q, BOX, deep=9, twigs=1, shade=.4)
    return b


def mail():
    b = Hedge(); b.stem([(54, 66), (54, 106)], 8); b.bush("M34 104C36 94 44 96 54 95C64 94 72 96 76 104Z", BOX); b.bush("M26 16L82 16C98 16 105 30 105 48L105 72L26 72Z", COPPER, deep=16); b.bush("M3 72L3 42C3 26 12 16 26 16C40 16 49 26 49 42L49 72Z", "#D2714C", deep=12, high=.8)
    b.bush(turned(rr(8, 42, 44, 64, 2), -6, (26, 53)), OLIVE, twigs=0, deep=6, bloom=("daisy", WHITE, 3.9, 1.5)); b.stem([(83, 50), (83, 3)], 4); b.bush("M83 1L107 1L107 25L83 25Z", BOX, twigs=0, bloom=("rose", RED, 5.4, 1.7)); return b


def photos():
    b = Hedge(); b.stem([(30, 90), (24, 107)], 5); b.stem([(78, 90), (84, 107)], 5); b.bush(rr(4, 6, 104, 96, 9), OLIVE, deep=9, high=1.2); b.bush(box(18, 20, 90, 82), BOX, deep=8, high=.4, twigs=0, bloom=("four", "#8DBBF4", 3.3, 1.5)); b.bush("M18 82L18 62C30 46 42 48 52 60C62 42 78 42 90 58L90 82Z", BOX, deep=12, twigs=0); b.bush("M18 82C34 68 70 68 90 76L90 82Z", LIME, deep=8, twigs=0); b.bush(disc(37, 36, 11), GOLD, twigs=0, bloom=("four", SUN, 3.4, 1.8)); return b


def calendar():
    b = Hedge(); b.bush("M16 20C40 16 68 16 92 20C102 22 104 30 103 40L101 90L7 90L5 40C4 30 6 22 16 20Z", LIME, deep=12); b.bush("M14 16C40 11 68 11 94 16C104 18 106 26 104 34C102 42 94 42 54 42C14 42 6 42 4 34C2 26 4 18 14 16Z", BOX, twigs=1, bloom=("rose", PINK, 5., 1.4)); b.trough(8, 100, 90, 106); [b.stem([(x, 4), (x, 25)], 6) for x in (30, 78)]
    [b.bloom(27 + i * 27, 51 + j * 14.5, 5.8 if (i, j) != (1, 1) else 7.6, "daisy" if (i, j) != (1, 1) else "rose", WHITE if (i, j) != (1, 1) else RED, i + j) for i in range(3) for j in range(3)]; return b


def music():
    b = Hedge(); b.stem([(38, 84), (38, 24)], 5.5); b.stem([(94, 74), (94, 14)], 5.5); b.bush("M34 22L98 5L98 25L34 42Z", BOX); b.bush(turned(disc(24, 86, 21, 16), -18, (24, 86)), YEW, bloom=("four", LAVENDER, 3.5, 1.8)); b.bush(turned(disc(80, 76, 21, 16), -18, (80, 76)), YEW, bloom=("four", LAVENDER, 3.5, 1.8)); return b


def weather():
    b = Hedge(); b.stem("M54 40L54 88C54 106 74 106 74 90", 5); b.stem([(54, 12), (54, 2)], 4)
    a = "M4 56C4 26 28 8 54 8C80 8 104 26 104 56C97 48 87 48 79 56C72 48 62 48 54 56C46 48 36 48 29 56C21 48 11 48 4 56Z"; b.bush(a, COPPER, deep=24); b.bush("M29 56C30 32 42 14 54 9C66 14 78 32 79 56C72 48 62 48 54 56C46 48 36 48 29 56Z", GOLD, twigs=0, deep=18, shade=.4)
    for x, y in ((18, 74), (36, 86), (92, 78)): b.bush(f"M{x} {y-12}C{x+5} {y-4} {x+8} {y} {x+8} {y+4}C{x+8} {y+13} {x-8} {y+13} {x-8} {y+4}C{x-8} {y} {x-5} {y-4} {x} {y-12}Z", BOX, twigs=0, bloom=("four", BLUE, 3.1, 1.7))
    return b


def settings():
    b = Hedge(); b.stem([(54, 64), (54, 96)], 7); b.pot(54, 88, 107, 36); c = (54, 42); t = [polar(c, z, k * 45 + q + 22.5) for k in range(8) for q, z in ((-17, 28), (-11, 39.5), (11, 39.5), (17, 28))]; b.bush(t, YEW, deep=12, holes=[disc(*c, 9)], twigs=1); b.ring(*c, 18.5, 11, 5.5, "rose", ORANGE); return b


def coffee():
    b = Hedge(); [b.vine(q, 9, OLIVE, twigs=0, leaf=3) for q in ("M34 34C22 24 46 18 34 3", "M58 34C46 24 70 16 58 1")]; b.bush(disc(82, 58, 20), COPPER, holes=[disc(82, 58, 9.5)], deep=7); b.bush("M8 36L84 36C86 62 76 84 62 92L30 92C16 84 6 62 8 36Z", COPPER, deep=24); b.bush(disc(46, 37, 38, 8.5), BOX, twigs=0, deep=8, bloom=("four", WHITE, 3.6, 1.7)); b.bush("M2 92C20 88 86 88 106 92C104 102 90 106 54 106C18 106 4 102 2 92Z", BOX, deep=8); return b


def pets():
    b = Hedge(); b.bush("M72 98C98 100 106 84 98 66C94 56 98 48 104 44C92 40 82 52 86 66C90 78 84 84 72 82Z", BOX, deep=7); b.bush("M34 46C22 62 16 84 20 104L82 104C86 84 80 60 66 46Z", BOX, deep=22, cuts=[("M42 104L42 84", 2), ("M60 104L60 84", 2)]); b.bush("M20 3L38 14C46 12 54 12 62 14L80 3C82 14 84 26 80 35C76 48 62 54 50 54C38 54 24 48 20 35C16 26 18 14 20 3Z", BOX, deep=20)
    [b.bloom(x, 30, 5.4, "berry", "#F7C02E", 0) and b.bloom(x, 30.4, 2.6, "berry", "#1E2420", 0) for x in (37, 63)]; b.bloom(50, 39.5, 3, "berry", PINK, 0); [b.stem(q, 1.1, "#D8C48A") for q in ("M34 41L16 38", "M34 44L17 47", "M66 41L84 38", "M66 44L83 47")]; [b.bloom(50 + 22 * math.cos(math.radians(a)), 45 + 11 * math.sin(math.radians(a)), 3.8, "berry", RED, 0) for a in range(12, 180, 17)]; return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("rr", "polar", "draw")}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="Topiary", has=JOBS, draw=draw, halo=.95)
