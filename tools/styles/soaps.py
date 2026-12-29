"""Pastel Shelf, drawn anew: things carved from bars of soap. Drawn with whittle.py. Needs numpy and Pillow."""
from whittle import *


def rr(x0, y0, x1, y1, r): return joined(arc(x0 + r, y0 + r, r, 180, 270), arc(x1 - r, y0 + r, r, 270, 360), arc(x1 - r, y1 - r, r, 0, 90), arc(x0 + r, y1 - r, r, 90, 180))
def at(p, c, a=0, k=1.): return turned(path(p) * k + c, a, c)
def polar(c, r, a): return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def phone():
    b = Soap(); r = lambda p: turned(p, -44, (54, 48)); b.cord("M92 40C108 56 96 66 86 70C76 76 86 90 98 86", 4.4);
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
    b.bar("M12 62C24 54 42 58 48 70C44 84 26 88 18 80C14 74 12 68 12 62Z", CREAM, cuts=[("M22 72C28 74 34 74 40 71", 2.2), ("M24 79C29 80 33 79 37 77", 2.2)]); b.bar(at(box(-15, -11, 15, 11), (92, 47), 10), CREAM, ROSE, high=.6, cuts=[(at("M-12 -8L0 3L12 -8", (92, 47), 10), 2.6)]); b.bar("M72 13C86 16 98 22 107 31C108 35 104 37 99 36L71 25Z", PEACH, high=.8); b.bar(disc(63, 14, 3), "#5A4A6E", deep=4, shade=0); return b


def mail():
    b = Soap(); b.bar(rr(4, 20, 104, 92, 9), SKY, CREAM, high=.8, ang=-24, cuts=[("M10 86L40 58", 2.4), ("M98 86L68 58", 2.4)]); b.bar("M6 24C10 20 98 20 102 24C98 36 68 62 60 66C56 69 52 69 48 66C40 62 10 36 6 24Z", SKY, high=.9, cut=20)
    b.cord([(3, 60), (105, 60)], 3.6, COTTON); b.cord([(54, 19), (54, 93)], 3.6, COTTON); b.bar(disc(54, 60, 14), ROSE, cut=8, cuts=[(at("M0 6C-9 0 -7 -7 -2.6 -6C-1 -5.6 0 -4 0 -3C0 -4 1 -5.6 2.6 -6C7 -7 9 0 0 6Z", (54, 60)), 1.8)]); return b


def camera():
    b = Soap(); b.cord("M12 44C-4 12 34 4 54 6C74 4 112 12 96 44", 4); b.bar("M34 40L40 24L68 24L74 40Z", LILAC); b.bar(rr(80, 27, 95, 42, 4), ROSE, high=.9); b.bar(rr(4, 34, 104, 100, 13), LILAC, CREAM); b.bar(disc(54, 67, 28), CREAM); b.bar(disc(54, 67, 19), SKY, high=1.1, cut=9); b.bar(disc(54, 67, 9.5), "#6F6AAE", cut=7); b.drop(46, 59, 4.4, 1.15); b.drop(90, 88, 3.2, 1.3); return b


def photos():
    b = Soap(); b.bar(rr(4, 10, 104, 98, 9), ROSE, CREAM); b.bar(box(17, 23, 91, 85), SKY, high=.35, deep=14); b.bar(disc(37, 41, 10.5), BUTTER, cut=8); b.bar("M17 85L17 68C30 50 40 50 52 64C62 44 76 44 91 62L91 85Z", MINT, high=.8); b.bar("M30 85C40 72 74 70 91 76L91 85Z", CREAM, high=.6); return b


def calendar():
    b = Soap(); b.bar(rr(7, 20, 101, 103, 9), CREAM, high=.8); b.bar(rr(7, 14, 101, 40, 8), ROSE, high=.9); [b.cord(f"M{x} 28C{x-9} 12 {x-4} 4 {x+1} 5C{x+7} 6 {x+5} 18 {x+1} 24", 3.4) for x in (32, 76)]
    for j in range(3):
        for i in range(3): x, y = 27 + i * 27, 52.5 + j * 18; hot = (i, j) == (1, 1); b.bar(rr(x - 9.5, y - 6.6, x + 9.5, y + 6.6, 3), ROSE if hot else SKY, high=.8, shade=.6, cut=7)
    return b


def music():
    b = Soap(); b.dish(14, 100, 94, 10); 
    for k in range(7): x = 32 + k * 8; b.line([(x, 26 + (k - 1.5) ** 2 * .9 if k else 24), (x + 1, 88 - k * 1.5)], 1.7)
    b.bar("M20 96C10 70 10 40 20 14C24 4 38 6 36 16C28 40 28 66 36 84L88 74C98 74 98 88 90 92Z", LILAC, ROSE); b.bar("M20 14C26 4 40 6 50 20C60 34 72 34 82 26C94 18 104 28 98 38C84 52 62 50 48 38C38 28 32 24 24 26Z", LILAC, ROSE); b.bar("M82 28C94 26 100 34 96 46L93 86C88 92 82 88 82 80Z", LILAC, ROSE, high=.9); b.bar(disc(28, 15, 8), BUTTER, cut=7); return b


def browser():
    b = Soap(); b.bar("M34 92L74 92L82 104L26 104Z", OAT, wood=True, deep=10); b.bar(joined(arc(54, 50, 51, -70, 110), arc(54, 50, 46, 110, -70)), OAT, wood=True, deep=3); b.bar(disc(54, 50, 44), SKY, cut=13, deep=40)
    for q in ("M20 30C30 12 52 8 56 16C58 26 46 30 44 38C40 48 32 44 28 52C20 54 12 44 20 30Z", "M36 58C48 54 56 62 52 72C48 82 44 92 38 88C32 80 30 66 36 58Z", "M64 26C76 16 90 28 94 44C96 58 88 72 80 76C72 74 76 62 68 56C58 50 56 34 64 26Z"): b.bar(q, MINT, high=.55, deep=9, shade=.45)
    return b


def weather():
    b = Soap(); c = (68, 40); [b.bar(at("M-5 0L0 -13L5 0Z", polar(c, 27, a), a + 90), BUTTER, deep=5) for a in range(150, 420, 30)]; b.bar(disc(*c, 25), BUTTER)
    [b.white(x, y, r) for x, y, r in ((30, 62, 17), (50, 55, 20), (72, 62, 18), (16, 70, 12), (88, 70, 13), (34, 73, 12), (54, 73, 13), (73, 74, 12), (24, 77, 8), (44, 79, 7), (64, 80, 7), (84, 79, 7), (12, 77, 6), (95, 77, 6), (60, 66, 8), (40, 63, 7), (80, 66, 7), (27, 68, 6))]
    [b.bar(f"M{x} {y-8}C{x+4} {y-1} {x+7} {y+3} {x+7} {y+6}C{x+7} {y+14} {x-7} {y+14} {x-7} {y+6}C{x-7} {y+3} {x-4} {y-1} {x} {y-8}Z", SKY, cut=6) for x, y in ((28, 93), (54, 94), (80, 93))]; return b


def settings():
    b = Soap(); c = (46, 50); t = [polar(c, z, k * 45 + q + 10) for k in range(8) for q, z in ((-16, 31), (-10, 44), (10, 44), (16, 31))]; b.bar(t, MINT, CREAM, holes=[disc(*c, 12)]);
    r = lambda p: turned(path(p), 38, (78, 60)); b.bar(r("M74 20C82 26 84 44 83 58L73 58L73 22Z"), "#C9D2E2", high=.5, cut=14); b.bar(r(rr(70.5, 56, 85.5, 106, 6)), OAT, wood=True, deep=7); [b.bar(at(joined(arc(0, 0, z, 20, 290), arc(1.5, -1, z * .52, 290, 20)), (x, y), a), MINT, CREAM, cut=5, deep=5) for x, y, z, a in ((12, 97, 9, 0), (33, 101, 6.5, 120))]; return b


THINGS = {f.__name__: f for f in (phone, messages, camera, browser, mail, photos, calendar, music, weather, settings, coffee, pets)}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="Pastel Shelf", has=JOBS, draw=draw, halo=.95)
