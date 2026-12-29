"""Pastel Shelf, drawn anew: things carved from bars of soap. Drawn with whittle.py. Needs numpy and Pillow."""
from whittle import *


def rr(x0, y0, x1, y1, r): return joined(arc(x0 + r, y0 + r, r, 180, 270), arc(x1 - r, y0 + r, r, 270, 360), arc(x1 - r, y1 - r, r, 0, 90), arc(x0 + r, y1 - r, r, 90, 180))
def at(p, c, a=0, k=1.): return turned(path(p) * k + c, a, c)
BIG = dict(cut=36, tilt=.62, rough=1.1)              # a large face: three to five broad cuts
STEEL, INK = "#A9B8D6", "#6F6AAE"
def polar(c, r, a): return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def phone():
    b = Soap(); r = lambda p: turned(p, -44, (54, 48)); b.cord("M92 40C108 56 96 66 86 70C76 76 86 90 98 86", 4.4)
    b.bar(r("M10 42C26 30 82 30 98 42C102 48 100 60 92 62L74 60C70 54 68 53 62 53L46 53C40 53 38 54 34 60L16 62C8 60 6 48 10 42Z"), ROSE, cut=13)
    for x in (18, 90): b.bar(r(rr(x - 16, 48, x + 16, 74, 7)), ROSE, high=1.1, cut=10); b.bar(r(rr(x - 13, 70, x + 13, 81, 4)), CREAM, high=.9, cuts=[(r([(x + q, 74.5), (x + q, 75.5)]), 2.4) for q in (-6, 0, 6)])
    b.foam([(58, 98), (76, 99)], 9, (3, 6.5), 4); return b


def coffee():
    b = Soap(); b.dish(4, 104, 92, 11); b.bar(disc(84, 62, 17), PEACH, holes=[disc(84, 62, 8)]); b.bar("M8 42L86 42C87 66 78 84 64 93L30 93C16 84 7 66 8 42Z", PEACH, cut=18)
    b.bar(turned(disc(47, 70, 15, 10.5), -28, (47, 70)), OAT, high=.8, cut=9, cuts=[(turned(path("M34 71C40 63 52 78 60 69"), -28, (47, 70)), 2.2)]); b.foam([(14, 43), (80, 43)], 26, (3, 7), 5); b.foam([(32, 35), (62, 35)], 9, (3.5, 7), 3); return b


def pets():
    b = Soap(); b.bar("M80 70C96 70 104 58 98 50C108 58 106 84 84 88Z", BUTTER); b.bar("M30 58C22 74 18 90 24 100L86 100C94 84 88 64 72 54Z", BUTTER); b.bar("M26 80L42 80L44 102L20 102Z", BUTTER, high=.8)
    b.bar("M22 30C22 14 36 8 50 8C66 8 78 16 78 32C78 42 74 50 68 56C60 64 40 64 32 56C26 50 22 42 22 30Z", BUTTER, cuts=[([(40, 33), (40, 34.5)], 5.4), ([(60, 33), (60, 34.5)], 5.4)]); b.bar("M38 44C38 38 62 38 62 44C64 56 58 62 50 62C42 62 36 56 38 44Z", CREAM, cuts=[("M50 48L50 54C48 57 45 57 43 55", 1.8), ("M50 54C52 57 55 57 57 55", 1.8)]); b.bar(disc(50, 44, 5.4, 4), "#8A6A7A", deep=5)
    b.bar("M26 16C12 16 6 34 12 50C16 56 26 52 28 42Z", PEACH); b.bar("M74 16C88 16 94 34 88 50C84 56 74 52 72 42Z", PEACH); b.foam([(36, 12), (64, 12)], 14, (3.5, 7.5), 4); b.foam([(12, 102), (96, 102)], 26, (3, 6.5), 8); return b


def messages():
    b = Soap(); b.bar("M22 98L18 104L34 104L32 88Z", PEACH, deep=6); b.bar("M44 98L42 104L58 104L54 88Z", PEACH, deep=6)
    b.bar("M4 58C10 62 16 60 20 54C30 46 50 46 60 56C68 68 62 92 42 96C22 98 8 82 4 58Z", SKY); b.bar("M50 74C44 58 48 46 54 38C58 30 52 26 50 20C46 8 62 2 72 8C80 14 76 26 72 36C68 48 72 60 66 72C62 80 54 82 50 74Z", SKY)
    b.bar("M68 24C78 28 88 33 100 36C96 54 74 58 68 40Z", PEACH, high=.9)
    b.bar("M12 62C24 54 42 58 48 70C44 84 26 88 18 80C14 74 12 68 12 62Z", CREAM, cuts=[("M22 72C28 74 34 74 40 71", 2.2), ("M24 79C29 80 33 79 37 77", 2.2)]); b.bar(at(box(-15, -11, 15, 11), (92, 47), 10), CREAM, high=.6, cuts=[(at("M-12 -8L0 3L12 -8", (92, 47), 10), 2.6)]); b.bar("M72 13C86 16 98 22 107 31C108 35 104 37 99 36L71 25Z", PEACH, high=.8); b.bar(disc(63, 14, 3), "#4A4070", glow=0, tilt=0, deep=4, shade=0); return b


def mail():
    b = Soap(); b.bar(rr(4, 20, 104, 92, 9), SKY, **BIG); [b.bar(q, "#6FA8E2", high=.35, shade=.25, cut=20) for q in ("M9 88L9 38L42 62Z", "M99 88L99 38L66 62Z")]; b.bar("M6 24C10 19 98 19 102 24C98 36 68 62 60 66C56 69 52 69 48 66C40 62 10 36 6 24Z", "#8CC0F0", high=.9, cut=30, tilt=.6)
    b.cord([(3, 60), (105, 60)], 3.6, COTTON); b.cord([(54, 19), (54, 93)], 3.6, COTTON); b.bar(disc(54, 60, 14), ROSE, cut=8, cuts=[(at("M0 6C-9 0 -7 -7 -2.6 -6C-1 -5.6 0 -4 0 -3C0 -4 1 -5.6 2.6 -6C7 -7 9 0 0 6Z", (54, 60)), 1.8)]); return b


def camera():
    b = Soap(); b.cord("M12 44C-4 12 34 4 54 6C74 4 112 12 96 44", 4); b.bar("M34 40L40 24L68 24L74 40Z", LILAC); b.bar(rr(80, 27, 95, 42, 4), ROSE, high=.9); b.bar("M16 35C40 32 72 34 90 34C100 34 105 42 104 54L103 88C102 97 96 101 86 100L20 101C9 101 4 95 4 85L5 50C5 40 8 36 16 35Z", LILAC, CREAM, **BIG); b.bar(disc(54, 67, 28), CREAM); b.bar(disc(54, 67, 19), SKY, high=1.1, cut=9); b.bar(disc(54, 67, 9.5), "#6F6AAE", cut=7); b.drop(46, 59, 4.4, 1.15); b.drop(90, 88, 3.2, 1.3); return b


def photos():
    b = Soap(); w = dict(wood=True, deep=6); b.bar("M60 8L66 6L92 102L84 104Z", OAT, **w); b.bar("M50 4L57 4L30 104L21 104Z", OAT, **w); b.bar("M51 4L58 4L88 104L79 104Z", OAT, **w); r = lambda p: turned(p, -7, (54, 52))
    b.bar(r("M14 17C40 14 74 16 94 15C99 16 100 20 99 26L100 80C100 87 97 89 91 88L16 89C9 89 8 85 8 78L9 24C9 19 10 17 14 17Z"), ROSE, **BIG); b.bar(r(rr(18, 26, 90, 78, 3)), SKY, high=.4, deep=14, cut=24); b.bar(r(disc(36, 40, 8.5)), BUTTER, cut=8); b.bar(r("M18 78L18 66C30 48 40 50 51 60C60 42 74 44 90 60L90 78Z"), MINT, high=.8, cut=14); b.bar(r("M30 78C42 67 72 65 90 71L90 78Z"), CREAM, high=.6); b.bar(rr(14, 87, 94, 95, 3), OAT, **w); return b


def calendar():
    b = Soap(); b.bar("M20 24L90 23C99 26 102 38 100 52C98 66 102 80 98 92C94 102 82 102 66 102C48 104 34 103 20 101C8 99 7 88 9 74C11 60 6 48 8 36C9 28 13 25 20 24Z", CREAM, high=.9, **BIG); b.bar("M22 13C46 10 68 12 88 13C100 15 104 24 101 34C98 42 86 41 72 40C54 38 40 42 24 41C10 41 5 34 7 25C9 16 14 14 22 13Z", ROSE, high=.95, cut=24, tilt=.6); [b.cord(f"M{x} 28C{x-9} 12 {x-4} 4 {x+1} 5C{x+7} 6 {x+5} 18 {x+1} 24", 3.4) for x in (32, 76)]
    for j in range(3):
        for i in range(3): x, y = 27 + i * 27, 52.5 + j * 18; hot = (i, j) == (1, 1); b.bar(disc(x, y, 8.6, 6.8) if not hot else disc(x, y, 10.5, 8.6), ROSE if hot else SKY, high=.7, shade=.45, cut=9)
    return b


def music():
    b = Soap(); b.dish(14, 100, 94, 10)
    for k in range(7): x = 32 + k * 8; b.line([(x, 26 + (k - 1.5) ** 2 * .9 if k else 24), (x + 1, 88 - k * 1.5)], 1.7)
    b.bar("M20 96C10 70 10 40 20 14C24 4 38 6 36 16C28 40 28 66 36 84L88 74C98 74 98 88 90 92Z", LILAC, CREAM); b.bar("M20 14C26 4 40 6 50 20C60 34 72 34 82 26C94 18 104 28 98 38C84 52 62 50 48 38C38 28 32 24 24 26Z", LILAC, CREAM); b.bar("M82 28C94 26 100 34 96 46L93 86C88 92 82 88 82 80Z", LILAC, high=.9); b.bar(disc(28, 15, 8), BUTTER, cut=7); return b


def browser():
    b = Soap(); b.bar("M34 92L74 92L82 104L26 104Z", OAT, wood=True, deep=10); b.bar(joined(arc(54, 50, 51, -70, 110), arc(54, 50, 46, 110, -70)), OAT, wood=True, deep=3); b.bar(disc(54, 50, 44), SKY, cut=13, deep=40)
    for q in ("M20 30C30 12 52 8 56 16C58 26 46 30 44 38C40 48 32 44 28 52C20 54 12 44 20 30Z", "M36 58C48 54 56 62 52 72C48 82 44 92 38 88C32 80 30 66 36 58Z", "M64 26C76 16 90 28 94 44C96 58 88 72 80 76C72 74 76 62 68 56C58 50 56 34 64 26Z"): b.bar(q, MINT, high=.55, deep=9, shade=.45)
    return b


def weather():
    b = Soap(); c = (68, 40); [b.bar(at("M-5 0L0 -13L5 0Z", polar(c, 27, a), a + 90), BUTTER, deep=5) for a in range(150, 420, 30)]; b.bar(disc(*c, 25), BUTTER)
    [b.white(x, y, r) for x, y, r in ((30, 62, 17), (50, 55, 20), (72, 62, 18), (16, 70, 12), (88, 70, 13), (34, 73, 12), (54, 73, 13), (73, 74, 12), (24, 77, 8), (44, 79, 7), (64, 80, 7), (84, 79, 7), (12, 77, 6), (95, 77, 6), (60, 66, 8), (40, 63, 7), (80, 66, 7), (27, 68, 6))]
    [b.bar(f"M{x} {y-8}C{x+4} {y-1} {x+7} {y+3} {x+7} {y+6}C{x+7} {y+14} {x-7} {y+14} {x-7} {y+6}C{x-7} {y+3} {x-4} {y-1} {x} {y-8}Z", SKY, cut=6) for x, y in ((28, 93), (54, 94), (80, 93))]; return b


def settings():
    b = Soap(); c = (46, 50); t = [polar(c, z, k * 45 + q + 10) for k in range(8) for q, z in ((-16, 31), (-10, 44), (10, 44), (16, 31))]; b.bar(t, MINT, CREAM, holes=[disc(*c, 12)], cut=24, tilt=.6)
    r = lambda p: turned(path(p), 38, (78, 60)); b.bar(r("M74 20C82 26 84 44 83 58L73 58L73 22Z"), STEEL, high=.5, cut=14); b.bar(r(rr(70.5, 56, 85.5, 106, 6)), OAT, wood=True, deep=7); [b.bar(at(joined(arc(0, 0, z, 20, 290), arc(1.5, -1, z * .52, 290, 20)), (x, y), a), MINT, cut=5, deep=5) for x, y, z, a in ((12, 97, 9, 0), (33, 101, 6.5, 120))]; return b


def maps():
    b = Soap(); b.bar("M5 32L37 20L37 88L5 100Z", MINT, cut=26); b.bar("M71 32L103 20L103 88L71 100Z", MINT, cut=26); b.bar("M36 20L72 32L72 100L36 88Z", CREAM, cut=26, tilt=.6)
    [b.bar(q, "#5D8FD0", high=.5, deep=4, shade=.2) for q in ("M12 80L20 72L23 76L15 84Z", "M26 66L34 62L36 67L28 71Z", "M43 64L51 68L49 73L41 69Z", "M56 74L64 72L65 77L58 79Z")]; b.bar("M74 74C68 60 54 48 54 32C54 18 63 9 74 9C85 9 94 18 94 32C94 48 80 60 74 74Z", ROSE, high=1.2); b.bar(disc(74, 31, 8), CREAM, cut=8); return b


def clock():
    b = Soap(); b.bar("M10 96C14 88 18 86 19 74C20 40 30 10 54 10C78 10 88 40 89 74C90 86 94 88 98 96Z", LILAC, cut=22); b.bar(rr(4, 92, 104, 103, 4), OAT, wood=True, deep=7); b.bar(disc(54, 48, 26), CREAM, high=.7, cut=30, cuts=[([polar((54, 48), 20, a), polar((54, 48), 22, a)], 3) for a in (0, 90, 180, 270)])
    b.bar(joined([(52, 50), (52, 32), (54, 28), (56, 32), (56, 50)]), INK, deep=3); b.bar(turned("M52 50L52 36L54 33L56 36L56 50Z", 118, (54, 48)), INK, deep=3); b.bar(disc(54, 48, 4), ROSE, deep=4); b.bar("M44 82L64 82L60 88L48 88Z", BUTTER, high=.6); return b


def video():
    b = Soap(); b.bar(rr(8, 46, 100, 101, 8), SKY, cut=32, tilt=.6); r = lambda p: turned(p, -17, (12, 40))
    for up, q in ((0, lambda p: p), (1, lambda p: turned(path(p) * (.96, 1) - (0, 12), -11, (12, 38)))):
        b.bar(q(rr(8, 36, 100, 51, 3)), CREAM, high=.7, cut=20); [b.bar(q([(x, 50), (x + 11, 50), (x + 11 + (6 if up else -6), 37), (x + (6 if up else -6), 37)]), INK, high=.5, deep=4, shade=.3, cut=8) for x in (16, 38, 60, 82)]
    b.bar(disc(14, 42, 4.5), BUTTER, deep=4); b.bar(rr(20, 62, 62, 70, 3), CREAM, high=.6, deep=4); b.bar(rr(20, 80, 48, 88, 3), CREAM, high=.6, deep=4); b.bar(rr(70, 62, 90, 88, 4), ROSE, high=.6); return b


def files():
    b = Soap()
    for x, y, c in ((56, 12, LILAC), (30, 26, BUTTER), (10, 40, ROSE)): b.bar(f"M14 {y+10}L{x} {y+10}L{x+3} {y}L{x+27} {y}L{x+30} {y+10}L94 {y+10}L94 96L14 96Z", c, cut=26)
    b.bar("M4 60L104 60L98 102L10 102Z", OAT, wood=True, deep=8); b.bar(rr(36, 71, 72, 89, 3), CREAM, high=.6, cuts=[("M44 80L64 80", 2.2)]); return b


def store():
    b = Soap(); b.bar(rr(14, 38, 94, 98, 4), CREAM, **BIG); b.bar(rr(6, 94, 102, 104, 3), OAT, wood=True, deep=6); b.bar("M22 96L22 62C22 50 48 50 48 62L48 96Z", SKY, high=.8, cuts=[([(42, 76), (42, 77)], 4)]); b.bar(rr(56, 56, 86, 80, 4), "#6FA8E2", high=.5); b.bar(rr(53, 79, 89, 86, 2), OAT, wood=True, deep=4)
    for i in range(5): x = 3 + i * 20.4; k = 14 + i * 16.; b.bar(f"M{k} 10L{k+16} 10L{x+20.4} 38C{x+20.4} 52 {x} 52 {x} 38Z", ROSE if i % 2 == 0 else CREAM, high=.9, cut=14)
    return b


def notes():
    b = Soap(); b.bar("M16 12C26 8 32 14 42 11C52 8 60 14 70 11C80 9 86 12 87 18C85 28 90 38 87 48C84 60 90 70 87 82C86 96 84 100 74 99C64 97 56 102 46 99C36 97 28 102 18 99C10 98 9 92 11 82C14 70 8 60 11 48C14 36 8 28 11 18Z", BUTTER, cuts=[("M25 32L72 31", 3), ("M25 47L72 46", 3), ("M25 62L54 62", 3)], **BIG)
    r = lambda p: turned(p, 40, (78, 66)); b.bar(r(rr(71, 28, 86, 92, 2)), SKY, high=1.1, cut=16); b.bar(r(rr(71, 20, 86, 31, 5)), ROSE); b.bar(r("M71 91L86 91L79.5 108L77.5 108Z"), OAT, wood=True, deep=6); b.bar(r("M76 102L81 102L79 109L78 109Z"), INK, deep=3, shade=0); return b


def calculator():
    b = Soap(); w = dict(wood=True, deep=5)
    for j, (n, k) in enumerate(((2, 3), (4, 1), (1, 3))):
        y = 28 + j * 26; b.bar(rr(8, y - 2, 100, y + 2, 1), OAT, **w)
        for i in range(n): b.bar(disc(21 + i * 12, y, 6.8, 11), (ROSE, MINT, LILAC)[j], cut=10)
        for i in range(k): b.bar(disc(87 - i * 12, y, 6.8, 11), (ROSE, MINT, LILAC)[j], cut=10)
    b.bar(rr(3, 3, 105, 13, 4), OAT, **w); b.bar(rr(3, 95, 105, 105, 4), OAT, **w); b.bar(rr(3, 5, 13, 103, 4), OAT, **w); b.bar(rr(95, 5, 105, 103, 4), OAT, **w); return b


def games():
    b = Soap(); b.bar("M32 46L76 46C74 64 78 78 84 90L24 90C30 78 34 64 32 46Z", MINT, cut=18); b.bar("M22 8L36 9L36 18L46 18L46 8L62 8L62 18L72 18L72 9L86 8L84 40C80 48 28 48 24 40Z", MINT, high=1.1, cut=16); b.bar(rr(24, 44, 84, 53, 4), CREAM, high=.9); b.bar("M22 86C40 84 68 84 86 86C94 90 96 98 95 104L13 104C12 98 14 90 22 86Z", MINT, high=1.1, cut=18); b.bar("M46 74C46 62 62 62 62 74L62 84L46 84Z", "#4F9A80", high=.5, shade=.2); return b


def health():
    b = Soap(); b.cord("M44 32C30 0 78 0 64 32", 4.4); b.bar("M54 104C30 90 4 70 5 44C6 26 20 18 34 20C44 21 51 27 54 35C57 27 64 21 74 20C88 18 102 26 103 44C104 70 78 90 54 104Z", ROSE, CREAM, cut=26, tilt=.55)
    b.bar("M54 82C42 74 28 64 29 51C30 42 42 40 48 45C51 47 53 50 54 53C55 50 57 47 60 45C66 40 78 42 79 51C80 64 66 74 54 82Z", "#F9B3C2", high=.6, shade=.4, cut=14); return b


def contacts():
    b = Soap(); b.bar(disc(54, 54, 44, 50), LILAC, **BIG); [b.bar(disc(*p, 5.2), CREAM, cut=5, deep=5, shade=.4) for p in [(54 + 43 * math.cos(math.radians(a)), 54 + 49 * math.sin(math.radians(a))) for a in range(0, 360, 20)]]
    b.bar("M36 88C38 78 46 76 48 68C40 62 36 54 38 44C40 30 54 24 64 30C70 34 72 40 71 45L76 53C76 56 73 56 72 57C73 62 71 66 64 66C62 70 64 76 72 80C76 82 77 86 77 88C66 95 46 95 36 88Z", CREAM, high=.9, cut=16); b.bar("M64 28C54 20 38 26 35 40C32 52 38 62 46 62C52 58 50 48 56 44C62 42 70 40 64 28Z", PEACH, high=.8, cut=12); b.bar(disc(33, 38, 9), PEACH, cut=8); return b


def wallet():
    b = Soap(); b.bar("M20 38C8 50 2 66 6 82C10 98 32 103 54 103C76 103 98 98 102 82C106 66 100 50 88 38Z", ROSE, CREAM, cut=22, cuts=[(q, 2.4) for q in ("M54 52L54 88", "M40 52L32 86", "M68 52L76 86", "M27 52L15 78", "M81 52L93 78")])
    b.bar("M16 40C16 30 26 27 54 27C82 27 92 30 92 40C92 46 82 45 54 45C26 45 16 46 16 40Z", BUTTER, cut=16); b.bar(disc(45, 19, 10), BUTTER, cut=9); b.bar(disc(64, 18, 10), BUTTER, cut=9); return b


def bank():
    b = Soap()
    for x, n in ((28, 5), (80, 3)):
        for k in range(n): y = 98 - k * 13; q = x + (dice(k, x) - .5) * 5; b.bar(rr(q - 24, y - 7, q + 24, y + 6, 6), BUTTER if k % 2 == 0 else PEACH, cut=14)
    b.bar(disc(74, 38, 27), BUTTER, high=.8, **BIG); b.bar("M72.5 56L75.5 56L76 36L72 36Z", "#5FBF95", deep=3); b.bar("M74 47C58 48 54 36 56 25C68 26 76 34 74 47Z", MINT, high=.9, cut=9); b.bar("M74 47C74 34 82 26 94 27C94 40 88 48 74 47Z", MINT, high=.9, cut=9); return b


def shopping():
    b = Soap(); b.cord("M22 50C28 -6 80 -6 86 50", 4.4); b.bar(turned(rr(16, 42, 50, 84, 8), -12, (33, 63)), PEACH, cut=18); b.bar(turned(rr(56, 40, 92, 82, 8), 14, (74, 61)), SKY, cut=18); b.bar(rr(33, 56, 76, 98, 9), ROSE, cut=20)
    for k in range(-3, 4): x = 54 + k * 15; b.line(f"M{x-10} 50C{x-4+k*2} 66 {54+k*8+10} 86 {54+k*5+8} 101", 1.5); b.line(f"M{x+10} 50C{x+4+k*2} 66 {54+k*8-10} 86 {54+k*5-8} 101", 1.5)
    b.cord("M10 50C4 76 18 102 54 103C90 102 104 76 98 50", 3.4); b.cord("M9 50C30 55 78 55 99 50", 4.4); return b


def food():
    b = Soap(); h = [disc(76, 26, 9), disc(89, 32, 9), disc(100, 40, 10), disc(108, 30, 14)]; r = lambda p: turned(p, -10, (54, 50)); b.bar(r(joined([(2, 34), (106, 34)], arc(54, 34, 52, 0, 180, 60))), MINT, holes=h, cut=14); b.bar(r(joined([(10, 32), (98, 32)], arc(54, 32, 44, 0, 180, 51))), CREAM, holes=h, high=.6, shade=.2); b.bar(r(joined([(15, 31), (93, 31)], arc(54, 31, 39, 0, 180, 45))), ROSE, holes=h, high=1., cut=20)
    [b.bar(at("M0 -5C4 0 3 4 0 4C-3 4 -4 0 0 -5Z", p, a), INK, deep=3, shade=.2) for *p, a in ((30, 48, 20), (46, 44, 0), (62, 46, -10), (40, 62, 10), (57, 64, -10), (74, 54, -30))]; return b


def flights():
    b = Soap(); r = lambda p: turned(p, 42, (54, 54)); b.bar(r("M46 40L4 66C0 70 2 78 6 78L46 68Z"), CREAM, cut=18); b.bar(r("M62 40L104 66C108 70 106 78 102 78L62 68Z"), CREAM, cut=18); b.bar(r("M50 84L30 98C28 102 30 106 34 105L54 100L74 105C78 106 80 102 78 98L58 84Z"), ROSE, cut=12); b.bar(r("M54 0C64 6 67 22 66 44C65 68 62 90 54 106C46 90 43 68 42 44C41 22 44 6 54 0Z"), SKY, high=1.1, cut=16)
    b.bar(r("M54 12C60 14 62 20 62 24C58 27 50 27 46 24C46 20 48 14 54 12Z"), INK, high=.6, shade=.2); [b.bar(r(disc(x, 66, 5, 8)), ROSE, cut=6) for x in (24, 84)]; return b


def travel():
    b = Soap(); b.bar(rr(52, 8, 68, 44, 3), BUTTER, cut=14); b.bar(rr(50, 14, 70, 22, 2), ROSE); b.bar(rr(24, 36, 88, 62, 4), CREAM, cut=20); [b.bar(disc(x, 48, 4.6), INK, high=.5, deep=4, shade=.2) for x in (34, 46, 78)]; b.bar("M4 58L104 56C102 76 96 90 88 96L18 96C10 88 6 74 4 58Z", ROSE, cut=24, tilt=.6)
    b.bar(disc(60, 74, 21), OAT, wood=True, deep=6, holes=[disc(60, 74, 14)]); [b.bar(turned(rr(58, 54, 62, 94, 1), a, (60, 74)), OAT, wood=True, deep=3) for a in (0, 45, 90, 135)]; b.bar(disc(60, 74, 5), BUTTER, cut=5); b.foam([(8, 99), (102, 99)], 34, (3, 7), 3); return b


def car():
    b = Soap(); b.bar("M20 58C22 30 38 20 56 20C76 20 88 32 92 56Z", MINT, cut=20); b.bar("M31 55C32 38 40 31 51 31L51 55Z", CREAM, high=.6); b.bar("M58 55L58 31C70 31 78 40 81 55Z", CREAM, high=.6); b.bar("M4 76C4 60 14 54 28 53L84 52C98 54 105 62 104 78C104 86 98 88 92 88L14 88C8 88 4 84 4 76Z", MINT, cut=24, tilt=.6)
    [(b.bar(disc(x, 87, 14), INK, cut=12), b.bar(disc(x, 87, 7), CREAM, cut=6)) for x in (28, 82)]; b.bar(disc(99, 68, 5), BUTTER, deep=5); b.bar(rr(47, 62, 58, 66, 2), CREAM, deep=3); b.foam([(36, 21), (76, 22)], 16, (3.5, 8), 6); return b


def train():
    b = Soap(); b.bar(rr(50, 8, 58, 24, 2), OAT, wood=True, deep=4); b.bar(rr(34, 5, 74, 11, 2), OAT, wood=True, deep=4); b.bar(rr(6, 26, 102, 92, 12), PEACH, **BIG); b.bar("M10 30C14 18 94 18 98 30L100 36L8 36Z", CREAM, high=.9, cut=20); [b.bar(rr(x, 43, x + 23, 64, 4), "#6FA8E2", high=.55, shade=.3) for x in (14, 42.5, 71)]; b.bar(rr(6, 71, 102, 78, 2), CREAM, high=.6, deep=4)
    [(b.bar(disc(x, 94, 10.5), INK, cut=9), b.bar(disc(x, 94, 4.6), CREAM, deep=4)) for x in (28, 80)]; return b


def fitness():
    b = Soap(); b.bar("M30 46C18 14 34 4 54 4C74 4 90 14 78 46L64 46C74 24 66 17 54 17C42 17 34 24 44 46Z", SKY, cut=12); b.bar("M54 32C80 32 98 48 98 70C98 86 90 98 80 104L28 104C18 98 10 86 10 70C10 48 28 32 54 32Z", SKY, CREAM, cut=24, tilt=.6); b.bar([polar((54, 71), 19 if k % 2 == 0 else 9.4, k * 36 - 90) for k in range(10)], CREAM, high=.9, cut=9); return b


def news():
    b = Soap(); r = lambda p: turned(p, -32, (54, 54)); b.bar(r(rr(6, 32, 94, 76, 10)), CREAM, cut=26, tilt=.6, cuts=[(r([(24, y), (x, y)]), 2.2) for y, x in ((42, 40), (50, 36), (58, 40), (66, 34))] + [(r([(68, y), (82, y)]), 2.2) for y in (42, 50, 58, 66)])
    spiral = [(94 + (13 - k * .28) * .62 * math.cos(k * .42), 54 + (21 - k * .46) * math.sin(k * .42)) for k in range(44)]; b.bar(r(disc(94, 54, 13, 22)), "#F1D3AE", high=.5, cuts=[(r(spiral), 1.8)]); b.bar(r(rr(46, 30, 62, 78, 3)), ROSE, high=1., cut=14); return b


def books():
    b = Soap(); b.bar("M4 34L104 34L106 98C80 94 64 96 58 102L50 102C44 96 28 94 2 98Z", LILAC, cut=22); b.bar("M8 24C24 16 44 18 54 28L54 94C42 86 24 86 6 90Z", CREAM, cut=26, tilt=.6, cuts=[(f"M17 {y}C26 {y-4} 36 {y-3} 45 {y+1}", 2.2) for y in (42, 54, 66)]); b.bar("M100 24C84 16 64 18 54 28L54 94C66 86 84 86 102 90Z", CREAM, cut=26, tilt=.6, cuts=[(f"M63 {y+1}C72 {y-3} 82 {y-4} 91 {y}", 2.2) for y in (42, 54)])
    b.bar("M74 18L88 17L88 58L81 51L74 58Z", ROSE, high=.7, cut=10); return b


def recorder():
    b = Soap(); w = dict(wood=True, deep=6); b.bar(rr(49, 74, 59, 98, 2), OAT, **w); b.bar("M30 94L78 94L86 104L22 104Z", OAT, **w); b.bar(joined(arc(54, 48, 36, 0, 180), arc(54, 48, 28, 180, 0)), BUTTER, deep=5); b.bar(rr(33, 4, 75, 72, 21), SKY, cut=16); [b.bar(rr(33, y, 75, y + 5, 2), CREAM, high=.6, deep=3, shade=.4) for y in (22, 33, 44)]; return b


def podcasts():
    b = Soap(); b.bar("M4 100C10 90 30 88 50 88L74 86C82 80 78 62 82 52C86 42 104 44 104 58C104 78 100 94 88 101C70 105 20 105 4 100Z", BUTTER, cut=16); [(b.line(f"M{x} 48L{x2} 30", 3.4, "#E8C264"), b.bar(disc(x2, 29, 4.4), INK, deep=4)) for x, x2 in ((88, 82), (97, 102))]
    spiral = [polar((44, 58), 2 + k * .52, k * 17 + 20) for k in range(50)]; b.bar(disc(44, 58, 34), LILAC, cut=16, cuts=[(spiral, 3)]); b.bar(joined(arc(44, 54, 42, 172, 368), arc(44, 54, 35, 368, 172)), ROSE, deep=5, cut=10); [b.bar(rr(x - 9, 44, x + 9, 74, 8), ROSE, high=1.2, cut=10) for x in (7, 81)]; [b.bar(rr(x - 4, 47, x + 4, 71, 4), CREAM, deep=4) for x in (17, 71)]; return b


def radio():
    b = Soap(); b.cord("M22 34C24 2 84 2 86 34", 5); b.bar("M18 29C42 27 66 28 90 28C100 30 105 36 104 48L103 88C102 98 96 101 84 101L22 102C10 102 5 97 5 87L4 46C4 34 10 30 18 29Z", PEACH, **BIG); b.bar(disc(36, 66, 24), CREAM, high=.6, cut=20, cuts=[([polar((36, 66), q, a), polar((36, 66), q, a + .5)], 4.4) for q, a in [(0, 0)] + [(9, k * 60) for k in range(6)] + [(17, k * 30) for k in range(12)]]); b.bar(disc(82, 76, 14), SKY, high=1.2, cut=9, cuts=[([(82, 66), (82, 73)], 2.6)]); b.bar(rr(67, 40, 97, 54, 3), BUTTER, high=.5, cuts=[("M75 43L75 51", 2.4)]); return b


def tv():
    b = Soap(); w = dict(wood=True, deep=4); b.bar(turned(rr(52, -2, 56, 28, 1), -38, (54, 28)), OAT, **w); b.bar(turned(rr(52, 0, 56, 28, 1), 34, (54, 28)), OAT, **w); [b.bar(q, OAT, **w) for q in ("M22 92L32 92L26 106L20 106Z", "M76 92L86 92L88 106L82 106Z")]; b.bar("M20 26C44 23 66 24 88 25C100 26 105 34 104 46L103 82C102 94 96 97 84 96L22 97C10 97 4 92 5 80L4 46C4 34 9 27 20 26Z", LILAC, **BIG); b.bar(rr(13, 34, 76, 88, 17), "#6FA8E2", high=.7, cut=24, tilt=.6)
    b.bar("M13 74C28 62 40 80 54 72C62 68 70 70 76 74C76 84 70 88 60 88L30 88C20 88 13 84 13 74Z", MINT, high=.5, shade=.2); b.bar(disc(58, 50, 8), BUTTER, cut=7); b.bar(disc(90, 44, 7), CREAM, cut=6); b.bar(disc(90, 62, 7), ROSE, cut=6); return b


def translate():
    b = Soap()
    for f, c, d in ((lambda p: path(p), ROSE, SKY), (lambda p: path(p) * (-1, 1) + (108, 0), MINT, BUTTER)):
        b.bar(f("M2 66C8 70 14 70 20 68C30 64 30 60 30 54C26 40 42 32 48 44C52 52 48 58 48 66C50 88 42 98 26 98C8 98 2 82 2 66Z"), c, cut=16); b.bar(f("M47 47C51 48 54 51 54 54C52 57 49 57 46 57Z"), PEACH if c == ROSE else ROSE, deep=4); b.bar(f("M9 78C18 72 28 74 32 80C28 90 14 90 9 78Z"), CREAM, high=.7, cut=10); b.bar(f(disc(39, 48, 2.3)), "#4A4070", glow=0, tilt=0, deep=3, shade=0)
        b.bar(f("M10 6L42 6C48 6 50 10 50 14L50 24C50 30 46 32 42 32L38 32L38 40L29 32L10 32C5 32 3 28 3 24L3 14C3 9 6 6 10 6Z"), d, high=.8, cut=14, cuts=[(f(q), 2.6) for q in (("M12 15L40 15", "M12 23L30 23") if c == ROSE else (disc(14, 19, 2.6), disc(26, 19, 2.6), disc(38, 19, 2.6)))])
    return b


def school():
    b = Soap(); b.bar("M20 50C16 26 92 26 88 50C94 70 90 96 74 102L34 102C18 96 14 70 20 50Z", PEACH, cut=18); b.bar("M34 78C36 66 72 66 74 78C76 90 68 98 54 98C40 98 32 90 34 78Z", CREAM, high=.7, cuts=[(q, 2.2) for q in ("M46 80L50 84L54 80", "M56 80L60 84L64 80", "M50 89L54 93L58 89")]); [(b.bar(disc(x, 54, 14.5), CREAM, high=.8, cut=12), b.bar(disc(x, 54, 7), INK, cut=6)) for x in (39, 69)]; b.bar("M49 60L59 60L54 71Z", BUTTER, deep=5); [b.bar(q, "#E89A6C", cut=10) for q in ("M18 58C6 66 8 88 20 94C26 84 24 68 18 58Z", "M90 58C102 66 100 88 88 94C82 84 84 68 90 58Z")]
    b.bar("M32 26L76 26L78 40C64 35 44 35 30 40Z", LILAC, cut=14); b.bar("M54 2L102 18L54 34L6 18Z", LILAC, high=.8, cut=22, tilt=.6); b.cord("M54 17C74 18 88 20 92 24L92 42", 2.8, BUTTER); b.bar("M88 40L96 40L98 54L86 54Z", BUTTER, deep=4); return b


def drawing():
    b = Soap(); r = lambda p: turned(p, 38, (80, 40)); b.bar("M54 14C84 14 104 32 104 56C104 74 92 76 80 74C68 72 62 80 68 90C72 98 66 102 54 102C24 102 4 82 4 58C4 32 26 14 54 14Z", CREAM, holes=[disc(50, 80, 8)], **BIG)
    for x, y, c in ((24, 72, SKY), (22, 48, MINT), (39, 31, BUTTER), (62, 29, PEACH), (84, 48, ROSE)): b.bar(disc(x, y, 10, 9), c, high=1.1, cut=8)
    b.bar(r(rr(77, 28, 83, 84, 2)), OAT, wood=True, deep=4); b.bar(r(rr(75, 16, 85, 30, 2)), STEEL, deep=5); b.bar(r("M75 17C72 8 78 2 80 -6C82 2 88 8 85 17Z"), LILAC, cut=8); return b


def recipes():
    b = Soap(); r = lambda p: turned(p, -40, (46, 62)); b.bar(r(rr(80, 55, 124, 69, 6)), OAT, wood=True, deep=7); b.bar(disc(45, 62, 42), SKY, cut=16); b.bar(disc(45, 62, 33), "#5D8FD0", high=.4, cut=30, shade=.2); b.bar("M24 56C24 42 38 42 46 40C58 36 70 46 66 58C72 66 64 80 54 78C46 86 30 84 28 74C20 70 20 62 24 56Z", COTTON, high=.7, cut=16); b.bar(disc(45, 61, 11.5), BUTTER, high=1.2, cut=9); return b


def tickets():
    b = Soap(); f = lambda c, a: lambda p: turned(path(p), a, c); t = "M10 34L98 34C101 34 102 36 102 38L102 47C93 48 93 62 102 63L102 72C102 75 101 76 98 76L10 76C7 76 6 75 6 72L6 63C15 62 15 48 6 47L6 38C6 36 7 34 10 34Z"; r = f((54, 54), 16); b.bar(turned(path(t) - (0, 13), 16, (54, 42)) * .92 + (4, 0), BUTTER, cut=24); r = lambda p: turned(path(p) + (0, 12), -14, (54, 66)); b.bar(r(t), ROSE, cut=30, tilt=.6, cuts=[(r([(74, y), (74, y + .5)]), 3.4) for y in (41, 50, 59, 68)])
    b.bar(r([polar((40, 55), 15 if k % 2 == 0 else 7.4, k * 36 - 90) for k in range(10)]), CREAM, high=.9, cut=8); return b


def flashlight():
    b = Soap(); b.bar("M34 24L4 10L4 44L34 34Z", BUTTER, high=.5, cut=20, glow=1.3); b.bar("M74 24L104 10L104 44L74 34Z", BUTTER, high=.5, cut=20, glow=1.3); b.bar("M38 44L70 44L80 96L28 96Z", CREAM, cut=18); b.bar("M36.5 52L71.5 52L74 64L34 64Z", ROSE, high=.9, cut=14); b.bar("M32 75L76.5 75L79 87L29.5 87Z", ROSE, high=.9, cut=14); b.bar(rr(40, 18, 68, 42, 4), BUTTER, high=1.1, cut=10, glow=1.3); b.bar(rr(32, 39, 76, 47, 3), SKY, deep=5); b.bar("M36 20C40 8 50 4 54 2C58 4 68 8 72 20Z", SKY, cut=10); b.bar("M14 104C18 92 34 94 54 93C74 94 90 92 94 104Z", OAT, high=.9, cut=14); return b


def compass():
    b = Soap(); b.cord("M46 14C34 -2 74 -2 62 14", 4); b.bar(disc(54, 14, 8), BUTTER, holes=[disc(54, 13, 3)]); b.bar(disc(54, 60, 44), BUTTER, cut=18); b.bar(disc(54, 60, 34), CREAM, high=.5, cut=30, tilt=.5, cuts=[([polar((54, 60), 26, a), polar((54, 60), 29, a)], 3) for a in (0, 90, 180, 270)]); r = lambda p: turned(p, 34, (54, 60)); b.bar(r("M54 32L63 60L45 60Z"), ROSE, cut=9); b.bar(r("M54 88L63 60L45 60Z"), SKY, cut=9); b.bar(disc(54, 60, 5), INK, deep=5); return b


def scanner():
    b = Soap(); fl = lambda c, z, col, **k: ([b.bar(at(disc(0, -z * .62, z * .34, z * .46), c, a), col, **k) for a in range(0, 360, 72)], b.bar(disc(*c, z * .30), BUTTER, high=.7, shade=.2, cut=6)); b.bar(turned(rr(4, 58, 104, 104, 9), 0, (54, 80)), CREAM, **BIG)
    fl((76, 81), 21, "#F9B3C2", high=.5, shade=.2, cut=8); r = lambda p: turned(p, -16, (38, 40)); b.bar(r("M32 30C30 22 24 18 26 10C28 2 48 2 50 10C52 18 46 22 44 30Z"), OAT, wood=True, deep=8); b.bar(r(rr(14, 28, 62, 40, 4)), OAT, wood=True, deep=6); b.bar(r(rr(12, 38, 64, 54, 4)), ROSE, high=1.1, cut=16); return b


def passwords():
    b = Soap(); r = lambda p: turned(p, 40, (54, 54)); b.cord("M57 25C44 -2 8 4 6 34C5 46 10 54 17 56", 3.8); b.bar(r(rr(48, 40, 60, 112, 3)), BUTTER, cut=12); b.bar(r("M58 84L78 84L78 93L70 93L70 98L78 98L78 108L58 108Z"), BUTTER, cut=10); q = [polar((54, 24), 14, a) for a in (-90, 30, 150)]
    b.bar(r(joined(arc(54, 4, 16, 170, 370), arc(74, 30, 16, -70, 130), arc(34, 30, 16, 50, 250))), BUTTER, cut=14, holes=[r(disc(54, 7, 6.5)), r(disc(70, 30, 6.5)), r(disc(38, 30, 6.5))]); b.bar(r(rr(43, 44, 65, 52, 3)), PEACH); b.cord("M57 25C48 24 40 28 34 36C28 46 26 58 17 56", 3.8); return b


def security():
    b = Soap(); b.bar("M24 56L24 36C24 14 38 4 54 4C70 4 84 14 84 36L84 56L71 56L71 36C71 24 64 17 54 17C44 17 37 24 37 36L37 56Z", CREAM, high=1.2, cut=12); b.bar("M16 47C40 44 70 46 92 46C101 48 102 54 101 62L100 90C100 100 94 104 84 103L22 104C12 104 7 100 7 90L6 62C6 52 8 48 16 47Z", MINT, **BIG); b.bar(disc(54, 70, 9.5), "#3F7F6C", high=.5, shade=0, cut=8); b.bar("M50 72L58 72L61 92L47 92Z", "#3F7F6C", high=.5, shade=0, cut=8); return b


def assistant():
    b = Soap(); [b.bar(disc(x, 40, 17), MINT, cut=12) for x in (26, 82)]; b.bar("M4 66C4 46 26 40 54 40C82 40 104 46 104 66C104 88 84 102 54 102C24 102 4 88 4 66Z", MINT, cut=22, tilt=.5, cuts=[("M24 72C36 88 72 88 84 72", 3)]); [(b.bar(disc(x, 38, 10.5), CREAM, cut=9), b.bar(disc(x, 39, 5.4), "#4A4070", glow=0, tilt=0, deep=5, shade=.2)) for x in (26, 82)]; [b.bar(disc(x, 72, 6, 4.4), ROSE, high=.5, shade=.1) for x in (15, 93)]
    b.bar("M36 42L32 14L44 25L54 7L64 25L76 14L72 42C60 46 48 46 36 42Z", BUTTER, cut=10); [b.bar(disc(x, y, 3.6), ROSE, deep=4) for x, y in ((32, 13), (54, 6), (76, 13))]; return b


def search():
    b = Soap(); r = lambda p: turned(p, -45, (43, 43)); b.bar(r(rr(36, 80, 50, 126, 6)), OAT, wood=True, deep=7); b.bar(r(rr(34, 74, 52, 86, 3)), ROSE); b.bar(disc(43, 43, 30), "#C4E6F6", high=1., cut=26, tilt=.5, cuts=[("M30 58C28 42 40 28 58 28C58 46 48 58 30 58Z", 2), ("M30 58L48 39", 2)]); b.bar(disc(43, 43, 39), LILAC, holes=[disc(43, 43, 28)], cut=13); b.drop(58, 57, 4, 1.2); b.drop(36, 32, 2.6, 1.2); return b


def downloads():
    b = Soap(); b.bar(rr(36, 4, 72, 14, 4), ROSE); b.bar(rr(50, 10, 58, 26, 2), STEEL, deep=4); b.bar("M4 22L20 22L20 26L62 24C82 24 92 34 92 54L74 54C74 48 70 46 62 46L20 46L20 50L4 50Z", SKY, cut=14); b.bar(rr(70, 50, 96, 58, 3), CREAM); b.bar("M83 59C89 67 93 71 93 77C93 83 89 87 83 87C77 87 73 83 73 77C73 71 77 67 83 59Z", "#6FA8E2", cut=9); b.bar("M44 83L108 83C108 97 100 104 90 107L62 107C52 104 44 97 44 83Z", PEACH, cut=16); b.white(60, 82, 7); b.white(70, 84, 4.6); b.white(97, 83, 6); return b


def cloud():
    b = Soap(); [b.bar(rr(x, 80, x + 10, 104, 4), INK, deep=5) for x in (30, 44, 66, 80)]; [b.white(x, y, r) for x, y, r in ((40, 36, 20), (64, 32, 21), (86, 46, 17), (28, 54, 18), (92, 64, 14), (30, 70, 15), (50, 74, 16), (72, 74, 16), (56, 54, 22), (78, 58, 16), (46, 44, 9), (70, 46, 9), (84, 72, 9), (60, 82, 8), (40, 82, 7), (92, 50, 7), (62, 66, 8), (74, 30, 8))]
    b.bar("M8 40C2 38 0 46 5 50L14 50Z", INK, deep=4); b.bar("M34 40C42 36 46 42 40 48L32 50Z", INK, deep=4); b.bar("M12 40C18 34 32 34 36 42C40 54 34 72 24 72C12 72 8 52 12 40Z", "#B4ACE4", cut=12, cuts=[("M21 65C23 67 26 67 28 65", 1.8), ([(18, 50), (18, 51.5)], 5.2), ([(30, 50), (30, 51.5)], 5.2)]); [b.white(x, y, r) for x, y, r in ((18, 36, 6), (26, 33, 8), (33, 37, 5))]; return b


def home():
    b = Soap(); b.foam([(80, 14), (92, 4)], 8, (3.5, 7), 3); b.bar(rr(72, 16, 86, 46, 2), PEACH, cut=12); b.bar("M16 48L54 20L92 48L92 102L16 102Z", CREAM, **BIG); b.bar("M2 54L54 12L106 54L98 62L54 28L10 62Z", ROSE, high=1.1, cut=16); b.bar("M42 102L42 74C42 62 66 62 66 74L66 102Z", SKY, high=.8, cut=14, cuts=[([(60, 84), (60, 84.5)], 4)]); b.bar(disc(54, 49, 7), "#6FA8E2", high=.5, cut=7); b.bar(rr(22, 72, 36, 88, 2), BUTTER, high=.6); b.bar(rr(72, 72, 86, 88, 2), BUTTER, high=.6); return b


def people():
    b = Soap()
    for x, y, k, c in ((79, 104, .90, MINT), (36, 104, 1.06, BUTTER), (61, 106, .64, PEACH)): q = lambda p: path(p) * k + (x, y); b.bar(q("M-2 -72C-3 -80 -1 -86 4 -90L8 -88C4 -84 3 -79 3 -72Z"), OAT, wood=True, deep=3); b.bar(q("M4 -80C10 -90 20 -88 24 -84C18 -76 10 -75 4 -80Z"), "#5FBF95", deep=4); b.bar(q("M0 -76C12 -76 14 -64 16 -54C20 -44 30 -36 30 -22C30 -6 18 0 0 0C-18 0 -30 -6 -30 -22C-30 -36 -20 -44 -16 -54C-14 -64 -12 -76 0 -76Z"), c, cut=16)
    return b


def plants():
    b = Soap(); b.bar("M51 40L57 40L58 80L50 80Z", MINT, deep=4); b.bar("M52 78C36 76 24 64 22 46C40 48 52 60 54 78Z", MINT, cut=12); b.bar("M56 78C72 76 84 64 86 46C68 48 56 60 54 78Z", MINT, cut=12); b.bar("M30 12C38 16 42 20 44 26L54 6L64 26C66 20 70 16 78 12C82 34 74 50 54 50C34 50 26 34 30 12Z", ROSE, cut=14); b.bar("M54 12C66 24 66 40 54 50C42 40 42 24 54 12Z", "#F9B3C2", high=.9, cut=12); b.bar("M28 80L80 80L73 104L35 104Z", PEACH, cut=16); b.bar(rr(23, 73, 85, 84, 4), PEACH, high=1.1); b.drop(33, 60, 2.8, 1.2); b.drop(72, 34, 2.8, 1.2); return b


def sleep():
    b = Soap(); b.bar("M66 4C38 0 12 18 12 48C12 78 36 96 64 92C78 90 88 82 94 72C74 78 50 66 48 42C47 26 54 12 66 4Z", BUTTER, high=1.1, cut=17); b.bar("M62 62C56 62 54 54 60 50C58 40 72 36 77 43C84 38 94 43 92 51C100 52 101 62 93 63Z", LILAC, high=.9, cut=11); b.dish(8, 100, 88, 14); return b


def calm():
    b = Soap(); b.bar("M8 88C8 76 28 72 54 72C82 72 100 77 100 88C100 99 80 104 52 104C24 104 8 99 8 88Z", LILAC, CREAM, cut=20); b.bar("M20 62C20 52 36 48 56 48C76 48 88 53 88 62C88 72 74 76 54 76C32 76 20 72 20 62Z", MINT, cut=18); b.bar("M32 40C32 32 42 28 56 28C68 28 76 33 76 40C76 48 66 52 54 52C40 52 32 48 32 40Z", PEACH, cut=14); b.bar("M52 30C38 26 32 14 34 4C48 6 56 16 54 30Z", "#7ED0AA", cut=9, cuts=[("M40 11L51 27", 1.6)]); b.drop(66, 38, 3.6, 1.1); b.drop(38, 60, 3, 1.1); return b


def sports():
    b = Soap(); c = (54, 54); b.bar(disc(*c, 46), CREAM, holes=[disc(*c, 20)], cut=17); [b.bar(joined(arc(54, 54, 46.6, a - 21, a + 21), arc(54, 54, 19.6, a + 21, a - 21)), ROSE, cut=16, shade=.2) for a in (45, 135, 225, 315)]
    for a in (0, 90, 180, 270): b.cord([polar(c, 47 + 6 * math.sin(math.pi * k / 12) ** .7, a + k * 7.5) for k in range(13)], 3.4)
    [b.bar(at(rr(-4, -16, 4, 16, 2), polar(c, 33, a), a + 90), BUTTER, high=.6, deep=4) for a in (0, 90, 180, 270)]; b.drop(30, 26, 3.2, 1.2); b.drop(82, 78, 3.2, 1.2); return b


def work():
    b = Soap(); b.bar("M20 16L88 16C96 18 100 24 100 32L98 98C96 103 90 104 84 104L24 104C16 104 11 102 10 96L8 32C8 24 12 18 20 16Z", SKY, **BIG); b.bar("M46 24L62 24L60 34L67 84L54 98L41 84L48 34Z", ROSE, cut=14); b.bar("M45 22L63 22L60 36L48 36Z", ROSE, high=1.1, cut=10); b.bar("M54 24L34 6C26 8 22 14 20 20L38 44Z", CREAM, cut=14); b.bar("M54 24L74 6C82 8 86 14 88 20L70 44Z", CREAM, cut=14); b.bar(rr(73, 56, 91, 60, 1), CREAM, high=.6, deep=3); [b.bar(disc(30, y, 3.4), CREAM, deep=4) for y in (62, 80)]; return b


def gifts():
    b = Soap(); b.bar(rr(12, 46, 96, 102, 5), MINT, CREAM, **BIG); b.bar(rr(46, 46, 62, 102, 1), ROSE, high=.7, cut=14); b.bar(rr(5, 32, 103, 52, 5), "#A3E2C6", high=1., cut=20); b.bar(rr(45, 31, 63, 53, 2), ROSE, high=1., cut=12); b.bar("M54 32C40 34 18 32 18 18C18 4 40 4 54 32Z", ROSE, cut=12, holes=[turned(disc(32, 18, 7, 4), 30, (32, 18))]); b.bar("M54 32C68 34 90 32 90 18C90 4 68 4 54 32Z", ROSE, cut=12, holes=[turned(disc(76, 18, 7, 4), -30, (76, 18))]); b.bar(disc(54, 30, 8), ROSE, high=1.2, cut=8); return b


def tasks():
    b = Soap(); b.bar(rr(12, 8, 96, 104, 7), OAT, wood=True, deep=8); b.bar(rr(20, 20, 88, 96, 4), CREAM, high=.7, cut=34, tilt=.55, cuts=[([(50, y), (x, y)], 3) for y, x in ((38, 78), (59, 72), (80, 78))]); b.bar("M36 6L46 6C46 0 62 0 62 6L72 6C75 6 76 8 76 11L76 20C76 23 74 24 72 24L36 24C34 24 32 23 32 20L32 11C32 8 33 6 36 6Z", LILAC, cut=14)
    [b.bar(rr(27, y - 7.5, 42, y + 7.5, 3), c, cut=9) for y, c in ((38, MINT), (59, MINT), (80, ROSE))]; [b.line(f"M30.5 {y}L34 {y+4}L41 {y-7}", 2.6, COTTON) for y in (38, 59)]; return b


def meetings():
    b = Soap(); b.bar(joined(arc(24, 50, 18, 90, 270), arc(24, 50, 10, 270, 90)), LILAC, deep=5); b.bar("M80 46C90 46 92 32 104 28L106 34C98 42 98 62 80 66Z", LILAC, cut=10); b.bar("M54 24C78 24 88 40 88 58C88 76 78 86 54 86C30 86 20 76 20 58C20 40 30 24 54 24Z", LILAC, cut=18); b.bar("M34 28C38 18 70 18 74 28C66 33 42 33 34 28Z", CREAM, high=.9); b.bar(disc(54, 14, 6), ROSE, cut=6)
    b.bar(rr(2, 94, 106, 104, 4), OAT, wood=True, deep=6); [(b.bar(disc(x + s * 14, 80, 6), c, holes=[disc(x + s * 14, 80, 2.6)]), b.bar(f"M{x-14} 70L{x+14} 70C{x+14} 84 {x+8} 95 {x+4} 95L{x-4} 95C{x-8} 95 {x-14} 84 {x-14} 70Z", c, cut=12)) for x, s, c in ((27, -1, PEACH), (81, 1, MINT))]; return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("rr", "at", "polar", "draw")}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="Pastel Shelf", has=JOBS, draw=draw, halo=.95)
