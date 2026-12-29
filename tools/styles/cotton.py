"""White Thread, drawn anew: small things sewn from dark blue linen, stitched in white cotton, with cord, buttons and one red thread. Each has one pattern at most and one quiet plain part. Drawn with needle.py. Needs numpy and Pillow."""
from needle import *


def rr(x0, y0, x1, y1, r): return joined(arc(x0 + r, y0 + r, r, 180, 270), arc(x1 - r, y0 + r, r, 270, 360), arc(x1 - r, y1 - r, r, 0, 90), arc(x0 + r, y1 - r, r, 90, 180))
def at(p, c, a=0, k=1.): return turned(path(p) * k + c, a, c)
def polar(c, r, a): return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def tassel(b, x, y, n=9, long=20, color=RED): b.fray(x, y + 1, 90, n, long, 1.9, color, 34); b.knot(x, y, 4.8, color)
def bow(b, x, y, k=1., w=2.8): [b.cord(at(f"M0 0C{s*8} -12 {s*20} -10 {s*18} -1C{s*16} 7 {s*6} 4 0 0", (x, y), 0, k), w, RED) for s in (1, -1)]; b.cord(at("M0 0C-3 6 -8 9 -11 14", (x, y), 0, k), w, RED); b.cord(at("M0 0C3 6 8 9 11 14", (x, y), 0, k), w, RED); b.knot(x, y, 4 * k, RED)


# ---- The dock and the first page
def phone():
    b = Sewn(); b.cloth("M36 34C40 30 68 30 72 34C76 50 92 66 96 88C97 98 92 102 84 102L24 102C16 102 11 98 12 88C16 66 32 50 36 34Z", net(24, 20, 2, 3), bend=(54, 70, 54, None))
    b.deep(disc(54, 71, 20.5)); [b.knot(*polar((54, 71), 13.4, a), 2.8) for a in range(-250, 71, 40)]; b.button(54, 71, 6, RED, COTTON, 20)
    b.white("M6 30C2 12 22 4 54 4C86 4 106 12 102 30C101 40 80 42 78 33C77 26 68 24 54 24C40 24 31 26 30 33C28 42 7 40 6 30Z", at=(54, 18)); return b


def messages():
    b = Sewn(); b.plain("M70 56L104 40L106 52L98 56L104 64L76 74Z", puff=3)
    b.cloth("M22 30C28 12 52 8 62 24C70 38 82 44 88 56C94 78 74 96 50 94C26 92 14 72 18 50C19 42 20 36 22 30Z", spots(12, 16, 2), puff=9, bend=(52, 56, 48, 50), at=(50, 62))
    b.white("M42 46C62 40 84 52 92 74C74 84 44 82 38 62C36 54 38 48 42 46Z", ang=18, puff=4); b.deep(disc(40, 29, 6), puff=2, w=1.4); b.knot(39.4, 28.6, 2.4); b.white("M22 26L5 32L20 41Z", cw=1.2, ch=1.9, puff=2, w=1.6, margin=.6)
    b.cord("M7 33C2 44 12 52 8 62C4 72 12 78 9 86", 3.2, RED); b.fray(9, 86, 90, 6, 9, 1.2, RED); [b.cord([(x, 94), (x - 1, 103), (x - 7, 103)], 2.6) for x in (46, 60)]; return b


def mail():
    b = Sewn(); b.plain(rr(4, 24, 104, 92, 4)); b.white("M4 28C4 24 8 22 12 22L96 22C100 22 104 24 104 28L60 64C56 67 52 67 48 64Z", puff=4, at=(54, 40)); b.cord("M54 58C28 70 32 92 54 89C76 92 82 72 54 58", 3.4, RED); b.cord("M54 60C46 74 50 90 44 99", 3.4, RED); b.fray(44, 98, 100, 6, 8, 1.4, RED); b.button(54, 58, 8.5, thread=RED, ang=-20); return b


def camera():
    b = Sewn(); b.cord("M12 44C-2 14 34 4 54 6C74 4 110 14 96 44", 3.8); b.white("M32 37L38 25C39 23 40 22 42 22L66 22C68 22 69 23 70 25L76 37Z", puff=3); b.red(rr(80, 25, 96, 38, 3), puff=2, w=1.6)
    b.cloth(rr(4, 34, 104, 100, 8), spots(14, 16, 2), at=(54, 61)); b.white(disc(54, 66, 28), w=2.4); b.deep(disc(54, 66, 18.5), puff=6); b.line(arc(54, 66, 11.5, 195, 262), 3.2); b.line(arc(54, 66, 11.5, 282, 292), 3.2); return b


def browser():
    b = Sewn(); b.cord("M54 13C44 6 49 3 54 3C59 3 64 6 54 13", 2.4); lands = ["M20 28C30 14 52 10 58 20C60 30 48 32 46 40C44 50 34 48 30 56C22 58 12 48 20 28Z", "M34 62C46 58 56 66 52 76C48 86 44 96 38 94C32 84 28 70 34 62Z", "M66 30C78 22 94 34 98 50C100 62 92 78 84 82C74 80 78 66 70 60C60 56 58 38 66 30Z"]
    b.cloth(disc(54, 58, 46), rows(1, 11), puff=11, bend=(54, 58, 47, 47), at=(54, 58), parts=[(q, full) for q in lands]); b.line([(78, 42), (92, 15)], 1.8); b.knot(92.5, 14, 7, RED); return b


def photos():
    b = Sewn(); b.white(turned(box(30, 12, 102, 74), 9, (62, 50)), ang=9, puff=2, high=.6); f = lambda p: turned(p, -5, (48, 62)); b.white(f(box(5, 28, 87, 99)), ang=-5, puff=2, high=.6); b.plain(f(box(15, 38, 77, 89)), ang=-5, puff=1.5, high=.4, shade=.3, parts=[(f("M15 78L34 58L46 69L60 50L79 74L79 89L15 89Z"), full)]); b.line(f("M16 77L34 57L46 68L60 49L76 71"), 2.2)
    b.red(f(disc(33, 50, 7.5)), w=.9, color=RED, puff=3); [b.fray(*f([q])[0], a, 5, 7, 1.2) for q, a in (((6, 98), 130), ((87, 98), 45))]; return b


def calendar():
    b = Sewn(); b.cord("M14 18L54 5L94 18", 2.6); b.white(box(9, 18, 99, 101), puff=2.5, high=.6); b.cloth(rr(3, 13, 105, 25, 5), None, puff=4)
    for j in range(3):
        for i in range(3): x, y = 14.5 + i * 27, 30 + j * 23.5; (b.red if (i, j) == (1, 1) else b.deep)(rr(x, y, x + 24, y + 20, 3), puff=2.5, w=1.6)
    return b


def music():
    b = Sewn(); [(b.line(q, 5), b.white(disc(*q[1], 9), w=1.8, cw=1.3, ch=2)) for q in ([(46, 40), (13, 13)], [(62, 40), (95, 13)])]
    low = arc(54, 84, 42, 0, 180, 15); b.plain(joined([(8, 44), (100, 44)], low), puff=4); X = np.linspace(-80, 80, 8); a = [(54 + 43.5 * math.sin(math.radians(q)), 51 + 12 * math.cos(math.radians(q))) for q in X]; d = [(54 + 40 * math.sin(math.radians(q)), 80 + 14 * math.cos(math.radians(q))) for q in X]
    b.cord([d[k] if k % 2 else a[k] for k in range(8)], 3.2, RED); b.cord(low, 4.4); b.white(disc(54, 44, 46, 14), puff=4, w=3.4); return b


def weather():
    b = Sewn(); c = (68, 41); [b.cord([polar(c, 27, a), polar(c, 37, a)], 4.2, RED) for a in range(210, 391, 30)]; b.white(disc(*c, 24), puff=8, bend=(*c, 26, 26))
    for x, y in ((28, 88), (52, 94), (76, 88)): b.line([(x, 74), (x, y)], 1.4); b.white(f"M{x} {y-7}C{x+4} {y} {x+7} {y+3} {x+7} {y+6}C{x+7} {y+14} {x-7} {y+14} {x-7} {y+6}C{x-7} {y+3} {x-4} {y} {x} {y-7}Z", cw=1.2, ch=2., puff=3, w=1.6, margin=.6)
    b.plain("M22 80C6 80 2 70 4 62C6 53 14 50 21 52C22 38 34 30 46 34C54 36 58 41 60 48C70 42 82 48 83 57C94 56 100 62 99 70C98 77 92 80 86 80Z", puff=8, w=2.4); b.run("M18 70L88 70", 5, 4, 2.4); return b


def settings():
    b = Sewn(); c = (50, 58); t = [polar(c, z, k * 45 + q) for k in range(8) for q, z in ((-17, 33), (-11, 46), (11, 46), (17, 33))]; b.plain(t, puff=8, w=2.4); b.white(disc(*c, 19), w=2.2); b.button(*c, 9.5, ang=30)
    for x, y, x2, y2, k in ((68, 34, 92, 9, RED), (76, 47, 101, 31, COTTON), (57, 28, 66, 8, COTTON)): b.line([(x, y), (x2, y2)], 1.9); b.knot(x2, y2, 6.4, k)
    return b


def home():
    b = Sewn(); b.cord("M54 12C45 5 50 3 54 3C58 3 63 5 54 12", 2.4); b.plain("M16 46L92 46L92 97C92 100 90 102 87 102L21 102C18 102 16 100 16 97Z"); b.red("M41 102L41 78C41 60 67 60 67 78L67 102Z", w=2.2); b.knot(62, 84, 2.4)
    [b.white(box(x, 62, x + 14, 77), cw=1.2, ch=2., puff=2, w=1.6, margin=.7) for x in (22, 72)]; b.cloth("M54 8C57 8 59 9 61 11L104 47C108 51 105 55 101 55L7 55C3 55 0 51 4 47L47 11C49 9 51 8 54 8Z", zig(16, 8, 4), at=(54, 34), w=2.4); return b


def passwords():
    b = Sewn(); r = lambda p: turned(p, 40, (54, 54)); b.white(r("M47 40L61 40L61 101C61 106 47 106 47 101L30 101L30 90L40 90L40 85L32 85L32 74L47 74Z"), ang=40, puff=4); b.plain(r(disc(54, 22, 25)), puff=7, w=3); b.white(r(disc(54, 22, 18.5)), ang=40, w=1.4, shade=0); h = r([(54, 22)])[0]; b.deep(disc(*h, 9), puff=1.5)
    b.cord(f"M{h[0]} {h[1]}C{h[0]+8} {h[1]+4} 90 44 89 64", 3.2, RED); tassel(b, 89, 67, 9, 24); return b


# ---- Maps to food
def maps():
    b = Sewn(); X = (4, 29, 54, 79, 104)
    for i in range(4): u, v = (24, 14) if i % 2 == 0 else (14, 24); q = [(X[i], u), (X[i + 1], v), (X[i + 1], v + 72), (X[i], u + 72)]; b.cloth(q, None if i % 2 == 0 else full, puff=2.5, high=.7, shade=.2)
    b.run("M15 80C20 58 36 78 44 60C52 42 62 70 72 54C78 44 84 40 91 38", 7, 3.6, 3.8, RED); b.knot(15, 82, 4.2, COTTON); b.knot(92, 36, 7, RED); return b


def clock():
    b = Sewn(); [b.line([(54 + s * 26, 88), (54 + s * 36, 103)], 6) for s in (1, -1)]; [b.white(at("M-15 6C-15 -12 15 -12 15 6Z", (54 + s * 29, 16), s * 38), w=2, cw=1.4, ch=2.1) for s in (1, -1)]; b.knot(54, 9, 5); b.line([(54, 10), (54, 20)], 3)
    b.plain(disc(54, 60, 40), puff=7, w=2.6); b.white(disc(54, 60, 30), puff=3, w=1.8); [b.knot(*polar((54, 60), 24, a), 2.8, DEEP) for a in range(0, 360, 90)]; b.line([(54, 60), (54, 42)], 4.4, DEEP); b.line([(54, 60), (68, 68)], 4.4, RED); b.knot(54, 60, 4, RED); return b


def video():
    b = Sewn(); b.white("M78 62L101 48C103 47 105 48 105 51L105 91C105 94 103 95 101 94L78 80Z", ang=0, puff=3)
    b.cloth(rr(5, 46, 82, 98, 7), None, w=2.4); b.run([(14, 88), (74, 88)], 5, 4, 2.4)
    for x, y, q in ((27, 27, 21), (62, 25, 19)): b.white(disc(x, y, q), w=2.4); [b.deep(disc(*polar((x, y), q * .56, a), q * .2), puff=2, w=1.1) for a in range(-90, 270, 72)]
    b.red(disc(24, 67, 7.5), puff=4, w=1.6); return b


def files():
    b = Sewn(); b.plain("M8 24C8 20 10 18 14 18L38 18C41 18 42 19 44 22L48 28L94 28C98 28 100 30 100 34L100 80L8 80Z", puff=3); [b.white(turned(box(17 + k * 6, 26 + k * 6, 87 + k * 6, 70), -3 + k * 3, (54, 60)), puff=2, w=1.7) for k in (0, 1)]
    b.cloth("M4 48C4 44 6 42 10 42L98 42C102 42 104 44 104 48L100 92C100 96 97 98 94 98L14 98C11 98 8 96 8 92Z", None, w=2.4); b.cord([(5, 70), (102, 70)], 3.4, RED); bow(b, 54, 70, 1.05, 3.2); return b


def store():
    b = Sewn(); [b.line([(x, 40), (x, 72)], 4.4) for x in (15, 93)]; b.plain(box(8, 68, 100, 101), puff=4, w=2.4); X = np.linspace(5, 103, 7); u = np.linspace(16, 92, 7)
    for i in range(6): m = (X[i] + X[i + 1]) / 2; q = joined([(u[i], 6), (u[i + 1], 6), (X[i + 1], 40)], arc(m, 40, (X[1] - X[0]) / 2, 0, 180)); b.cloth(q, full if i % 2 == 0 else None, puff=3, w=2, shade=.2)
    b.cord([(8, 76), (100, 76)], 2.2); [b.red([(x - 7, 77), (x + 7, 77), (x, 92)], puff=2, w=1.5) for x in (22, 43.5, 65, 86)]; return b


def notes():
    b = Sewn(); b.white(rr(14, 10, 84, 102, 4), puff=2); b.cloth(rr(8, 5, 78, 98, 6), spots(14, 16, 2), at=(50, 36), w=2.4); b.white(box(8, 7, 24, 96), puff=3, w=1.8); b.plain(rr(33, 24, 69, 48, 3), puff=2, w=1.8)
    b.cloth([(86, 22), (99, 22), (99, 82), (92.5, 100), (86, 82)], None, color="#E9E2D0", puff=4, w=1.8); b.cloth([(88.6, 90), (96.4, 90), (92.5, 101)], None, color=DEEP, puff=1.5, edge=None); b.red(rr(84, 10, 101, 24, 4), puff=3, w=1.6); b.cord("M78 52C88 48 102 48 102 55C102 62 88 62 78 58", 3.4, RED); return b


def calculator():
    b = Sewn(); b.white(rr(5, 7, 103, 101, 7), puff=3, w=2.4); b.deep(rr(15, 17, 93, 91, 3), w=1.8, puff=2)
    for j, (n, q) in enumerate(((4, 0), (2, 1), (3, 0), (1, 1))):
        y = 26 + j * 18.7; b.line([(16, y), (92, y)], 1.7)
        for k in range(5): b.knot((23 if k < n else 30) + k * 13.6, y, 6.6, RED if (j, k) == (1, 2) else COTTON)
    return b


def games():
    b = Sewn(); c = (54, 54); b.white([(54, 6), (99, 28), (54, 51), (9, 28)], puff=4); b.plain([(9, 28), (54, 51), (54, 103), (9, 79)], puff=4, shade=0); b.deep([(99, 28), (54, 51), (54, 103), (99, 79)], puff=4, shade=0)
    p = lambda x, y, s, k=COTTON: b.cloth(disc(x, y, *s), None, color=k, puff=2, edge=None, shade=.3); p(54, 28.5, (9, 5.4), RED); [p(x, y, (4.6, 6.4)) for x, y in ((20, 46), (43, 85), (31.5, 65.5))]; [p(x, y, (4.6, 6.4)) for x, y in ((66, 58), (87, 72), (66, 83), (87, 47))]; return b


def health():
    b = Sewn(); h = "M54 30C44 4 4 6 5 40C6 68 36 84 54 102C72 84 102 68 103 40C104 6 64 4 54 30Z"; b.plain(h, puff=9, w=2.6); b.white("M54 30C44 4 4 6 5 40C6 68 36 84 54 102C46 86 60 74 52 62C46 50 52 42 54 30Z", puff=7, w=2.2, shade=.3)
    [b.line([(x - 8, y + 2), (x + 9, y - 2)], 3.8, RED) for x, y in ((52, 41), (49, 51), (52, 61), (55, 71), (53, 81))]; return b


def contacts():
    b = Sewn(); [b.cord([(54 + s * 14, 88), (54 + s * 16, 102)], 6) for s in (1, -1)]; [b.white(at("M0 -6L26 -5C32 -4 32 6 26 6L0 7Z", (54 + s * 14, 62), 28 if s > 0 else 152), cw=1.4, ch=2.1, w=1.8) for s in (1, -1)]
    b.cloth("M42 52L66 52L82 94L26 94Z", zig(16, 8, 4), w=2.2); [b.cord(f"M{54+s*4} 8C{54+s*30} 4 {54+s*32} 30 {54+s*(25+k*2)} {42+k*3}", 5, WASHED) for s in (1, -1) for k in (0, 1)]; b.cloth(disc(54, 29, 21), None, color="#F1E8D6", puff=8, w=1.6)
    [b.cord(f"M54 8C{54+s*14} 10 {54+s*21} 18 {54+s*21} 28", 5, WASHED) for s in (1, -1)]; [b.knot(54 + s * 8, 30, 2.6, DEEP) for s in (1, -1)]; b.line(arc(54, 34, 5.4, 35, 145), 1.6, RED); b.cord("M40 52C48 57 60 57 68 52", 6, RED); b.cord([(62, 55), (68, 72)], 5, RED); return b


def wallet():
    b = Sewn(); b.white(rr(16, 14, 92, 60, 3), puff=2); b.white(rr(10, 22, 86, 60, 3), puff=2); b.cloth(rr(4, 30, 100, 96, 8), zig(18, 10, 4), w=2.4, at=(40, 63)); b.plain(joined([(104, 50), (104, 76)], arc(76, 63, 13, 90, 270)), puff=4, w=2.4); b.button(78, 63, 7, RED, COTTON); return b


def bank():
    b = Sewn(); b.white("M30 6C38 14 44 4 54 9C64 4 70 14 78 6L70 30L38 30Z", puff=3); b.plain("M40 28L68 28C76 44 100 56 100 80C100 98 86 102 54 102C22 102 8 98 8 80C8 56 32 44 40 28Z", puff=9, w=2.4); b.white(disc(54, 72, 19.5), puff=4); b.deep([(54, 60.5), (65.5, 72), (54, 83.5), (42.5, 72)], puff=2, w=1.6)
    b.cord([(36, 30), (72, 30)], 4.6, RED); b.cord("M66 31C78 34 84 40 82 50", 3, RED); b.cord("M66 31C74 38 74 44 72 54", 3, RED); b.knot(66, 31, 4.6, RED); return b


def shopping():
    b = Sewn(); b.cord("M26 52C22 -2 78 -2 76 52", 4.8, RED); [b.plain(at(p, (70, 26), 14), color=WASHED, puff=3, w=1.7) for p in ("M-4 8C-16 -4 -14 -18 -10 -22C-4 -14 2 -4 2 8Z", "M4 8C16 -4 18 -14 16 -20C8 -14 -2 -4 -2 8Z")]; b.white(at("M-6 0L6 0L6 40L-6 40Z", (72, 30), 14), cw=1.3, ch=2., w=1.7)
    b.white(at("M-9 0C-9 -18 9 -18 9 0L9 34L-9 34Z", (38, 28), -10), w=2); b.cloth("M8 48L100 48L94 96C94 100 90 102 86 102L22 102C18 102 14 100 14 96Z", None, w=2.4); b.white([(8, 48), (100, 48), (98.6, 60), (9.4, 60)], puff=2, w=2, shade=0); b.run([(18, 88), (90, 88)], 5, 4, 2.4); return b


def food():
    b = Sewn(); [b.line(q, 4, RED) for q in ([(6, 30), (102, 16)], [(6, 20), (102, 27)])]; [b.white(at("M0 0C-10 -8 -26 -24 -36 -18C-42 -8 -22 6 0 6Z", (54, 34)) * (s, 1) + (0 if s > 0 else 108, 0), w=2.2) for s in (1, -1)]
    b.cloth("M10 62C10 48 34 36 54 34C74 36 98 48 98 62L98 90C98 98 94 101 88 101L20 101C14 101 10 98 10 90Z", None, w=2.4); b.white("M54 36C40 48 26 56 11 60L11 78C34 72 48 60 54 48C60 60 74 72 97 78L97 60C82 56 68 48 54 36Z", puff=3, shade=.3); b.knot(54, 35, 8.5); return b


# ---- Flights to coffee
def flights():
    b = Sewn(); r = lambda p: turned(p, 42, (54, 56)); b.white(r("M46 44L62 44L104 66C108 70 106 78 102 77L62 70L46 70L6 77C2 78 0 70 4 66Z"), ang=42, puff=4, w=2.2); b.white(r("M48 86L60 86L76 98C78 102 76 104 74 104L34 104C32 104 30 102 32 98Z"), ang=42, puff=3, w=2.); b.plain(r("M54 8C64 8 66 24 66 40L61 98C60 104 48 104 47 98L42 40C42 24 44 8 54 8Z"), puff=7, w=2.4)
    b.white(r(rr(47, 26, 61, 38, 5)), cw=1.2, ch=2, w=1.5); b.line(r([(34, 7), (74, 7)]), 5.5, RED); b.knot(*r([(54, 7)])[0], 5, COTTON); return b


def travel():
    b = Sewn(); b.cord("M36 28C34 2 74 2 72 28", 5); b.cloth(rr(4, 26, 104, 98, 9), spots(14, 14, 2), w=2.4, at=(54, 62)); [b.white(box(x, 26, x + 14, 98), puff=2.5, w=1.8, shade=.3) for x in (17, 77)]; [b.button(x + 7, 50, 6.4, ang=90) for x in (17, 77)]; b.line([(62, 26), (55, 44)], 1.7); b.red(at("M-9 -12L0 -19L9 -12L9 13L-9 13Z", (53, 62), 10), w=1.8); b.knot(54.6, 49, 1.8); return b


def car():
    b = Sewn(); b.white("M20 48L32 24C34 20 38 18 42 18L70 18C75 18 78 20 81 25L92 48Z", puff=5, w=2.4); [b.deep(p, puff=2, w=1.6) for p in ("M32 46L40 28L53 28L53 46Z", "M59 28L70 28C72 28 73 29 74 31L81 46L59 46Z")]
    b.plain("M4 60C4 50 10 46 18 46L90 46C100 46 104 52 104 62L104 78C104 82 102 84 98 84L10 84C6 84 4 82 4 78Z", w=2.4); b.run([(14, 58), (94, 58)], 5, 4, 2.4); b.cord([(5, 77), (103, 77)], 4, RED)
    for x in (28, 80): b.deep(disc(x, 84, 16.5), w=2.6); b.button(x, 84, 9)
    return b


def train():
    b = Sewn(); b.cord("M24 22C10 22 10 6 24 8C30 0 44 4 42 14C54 12 52 26 42 24", 4); b.white("M20 28L38 28L35 48L23 48Z", cw=1.3, ch=2., w=2); b.plain(rr(8, 44, 70, 78, 8), bend=(39, 61, None, 22), w=2.4); [b.white(box(x, 44, x + 9, 78), puff=2, w=1.5, cw=1.4, ch=2.2, shade=0) for x in (24, 46)]
    b.plain(box(64, 26, 98, 80), w=2.4); b.white(rr(72, 36, 91, 54, 2), w=1.7, cw=1.3, ch=2.1); b.white(rr(58, 18, 105, 29, 4), w=2, cw=1.4, ch=2.1); b.red([(4, 78), (100, 78), (100, 88), (4, 88)], w=1.8)
    for x, q in ((21, 11), (49, 11), (82, 15)): b.deep(disc(x, 103 - q, q), w=2.2); b.button(x, 103 - q, q * .56)
    return b


def fitness():
    b = Sewn(); b.cord("M25 40C28 74 88 66 88 88C88 108 20 108 20 88C20 66 80 74 83 40", 5)
    for x, a in ((23, -8), (85, 8)): r = lambda p: turned(p, a, (x, 28)); b.white(r(rr(x - 9, 6, x + 9, 48, 5)), w=2.2); b.plain(r(box(x - 9, 20, x + 9, 32)), puff=3, w=1.7, shade=0); b.red(r(rr(x - 11, 4, x + 11, 14, 4)), w=1.8); b.red(r(rr(x - 10, 42, x + 10, 50, 3)), w=1.7)
    return b


def news():
    b = Sewn(); r = lambda p: turned(p, -8, (54, 54)); pale = dict(color="#F6F0E0", ang=-8, thread=DEEP); b.cloth(r(box(16, 12, 100, 90)), None, puff=2, w=1.6, **pale); b.cloth(r(box(8, 18, 92, 98)), None, puff=3, w=2, **pale); b.deep(r(box(17, 26, 83, 39)), ang=-8, w=1.2, puff=1.5, edge=None, shade=0)
    b.cloth(r(box(17, 45, 47, 70)), None, ang=-8, w=1.6, puff=2, shade=0); [b.run(r([(x, y), (83, y)]), 5, 1.6, 2.6, DEEP) for x, y in ((53, 48), (53, 55.5), (53, 77), (53, 84.5), (17, 84.5), (17, 91.5), (53, 91.5))]; b.cord(r([(8, 70), (92, 70)]), 4.2, RED); bow(b, *r([(50, 70)])[0], 1.2, 3.6); return b


def books():
    b = Sewn()
    def book(x0, x1, y0, y1, f, c=INDIGO): b.cloth(box(x0 + 4, y0 + 4, x1 - 4, y1 - 4), None, color="#F6F0E0", puff=1.5, w=1.2); [b.line([(x0 + 8, y), (x1 - 5, y)], .8, "#B9C3DC") for y in np.arange(y0 + 9, y1 - 7, 3)]; b.cloth(joined([(x1, y0), (x1, y0 + 6), (x0 + 14, y0 + 6)], [(x0 + 14, y1 - 6), (x1, y1 - 6), (x1, y1)], arc(x0 + 8, (y0 + y1) / 2, 8, 90, 270, (y1 - y0) / 2)), f, color=c, puff=3, w=2.2, margin=1.)
    book(6, 100, 72, 102, None); book(14, 104, 42, 72, full); book(4, 92, 12, 42, None, WASHED); b.cord("M82 37C88 44 82 50 88 58C90 62 86 66 88 70", 4.6, RED); return b


def recorder():
    b = Sewn(); r = lambda p: turned(p, 34, (54, 54)); b.cord("M22 96C14 106 4 100 6 90C8 82 16 86 14 92", 3.4); b.plain(r("M42 44L66 44L61 104C60 108 48 108 47 104Z"), ang=34, puff=5, w=2.4); b.white(r(rr(33, -2, 75, 44, 19)), ang=34, puff=8, w=2.4); b.red(r(rr(35, 38, 73, 50, 5)), w=2); b.button(*r([(54, 64)])[0], 4.6); return b


def podcasts():
    b = Sewn(); c = (54, 54); b.white(joined(arc(*c, 49, 180, 360), arc(*c, 37, 360, 180)), w=2.4)
    b.cord("M20 88C20 104 44 90 46 102", 3.6, RED)
    for s, x in ((1, 17), (-1, 91)): b.white(rr(x - 6 + s * 9, 48, x + 6 + s * 9, 88, 6), w=1.8, cw=1.4); b.plain(rr(x - 12, 44, x + 12, 92, 11), puff=6, w=2.4); b.run([(x, 56), (x, 81)], 4, 3, 2.4)
    return b


def radio():
    b = Sewn(); b.cord("M26 36C26 4 82 4 82 36", 4.6); b.cloth(rr(4, 32, 104, 98, 12), None, w=2.6); b.white(disc(33, 66, 22), w=2.2); b.deep(disc(33, 66, 8), puff=2, w=1.6); b.white(rr(63, 43, 96, 62, 3), w=1.8, puff=2); b.line([(84, 44), (84, 61)], 3.4, RED); [b.button(x, 80, 7.4, ang=a) for x, a in ((70, 60), (89, 120))]; return b


def tv():
    b = Sewn(); [b.line([(54, 28), (x, 7)], 2.4) for x in (32, 78)]; b.knot(31, 7, 4.6); b.knot(79, 7, 4.6, RED); [b.line([(x, 88), (x2, 103)], 5) for x, x2 in ((24, 17), (84, 91))]; b.plain(rr(4, 26, 104, 93, 10), w=2.6); b.white(rr(13, 35, 78, 84, 8), w=2, puff=4); b.deep(rr(20, 42, 71, 77, 6), w=1.6)
    k = dict(cw=1.2, ch=1.9, w=1.4, margin=.5, puff=2); b.white("M47 46L62 64L47 64Z", **k); b.white("M43 50L43 64L32 64Z", **k); b.red("M29 66L64 66L58 74L35 74Z", w=1.4, puff=2); b.button(91, 45, 6, ang=40); b.button(91, 62, 6, ang=100); [b.line([(86, y), (96, y)], 1.8) for y in (74, 79, 84)]; return b


def translate():
    b = Sewn()
    for s in (1, -1):
        f = lambda p: path(p) * (s, 1) + (0 if s > 0 else 108, 0); b.line(f([(76, 104), (30, 6)]), 4.6); g = f("M33 10C22 18 14 6 2 14L18 50C30 42 38 54 50 47Z"); b.white(g, w=2.4) if s > 0 else b.cloth(g, None, w=2.4)
        if s < 0: b.run(f("M16 26C24 22 28 28 37 23"), 5, 3, 3); b.run(f("M20 37C28 33 34 40 43 35"), 5, 3, 3)
        b.knot(*f([(29, 5)])[0], 4.6)
    b.cord([(47, 58), (61, 58)], 4, RED); bow(b, 54, 59, 1.15, 3.6); return b


def school():
    b = Sewn(); b.cord("M36 24C36 2 72 2 72 24", 5); b.plain(rr(5, 22, 103, 100, 10), w=2.6); b.white("M5 34C5 26 9 22 16 22L92 22C99 22 103 26 103 34L103 48C103 60 96 64 86 64L22 64C12 64 5 60 5 48Z", w=2.4, puff=4)
    for x in (28, 80): b.plain(rr(x - 7, 44, x + 7, 80, 4), puff=2.5, w=1.8); b.button(x, 71, 5, ang=90)
    b.line([(54, 64), (54, 74)], 1.6); b.red("M54 76C48 72 41 75 42 83C43 91 49 95 54 93C59 95 65 91 66 83C67 75 60 72 54 76Z", w=1.7); b.line([(54, 76), (57, 70)], 1.8); return b


def drawing():
    b = Sewn()
    for x, h, k in ((19, 12, 0), (42, 4, 1), (65, 14, 2), (88, 8, 0)):
        b.cloth(box(x - 3.6, h + 26, x + 3.6, 70), None, color="#E9E2D0", puff=2.5, w=1.4); b.cloth(rr(x - 5.4, h + 18, x + 5.4, h + 32, 2), None, color=WASHED, puff=2, w=1.4); b.cloth(f"M{x-6} {h+20}C{x-11} {h+8} {x-3} {h+6} {x} {h-1}C{x+3} {h+6} {x+11} {h+8} {x+6} {h+20}Z", None if k == 1 else full, color=RED if k == 1 else INDIGO, cw=1.2, ch=2., puff=3, w=1.6, margin=.6)
    b.plain(rr(4, 58, 104, 102, 5), w=2.4); [b.run([(x, 62), (x, 99)], 4, 3, 2) for x in (30.5, 53.5, 76.5)]; b.white(box(4, 58, 104, 70), puff=2, w=1.8, shade=0); return b


def recipes():
    b = Sewn(); b.cord("M88 84C110 80 110 104 90 95", 4, RED); b.white("M36 76C28 62 8 56 7 42C7 32 20 30 28 42C28 16 38 5 58 5C80 5 90 22 90 44C90 58 88 68 86 78Z", puff=8, w=2.4, at=(54, 44)); b.cloth(rr(28, 72, 93, 100, 5), zig(12, 8, 3), at=(60, 86), w=2.4); return b


def coffee():
    b = Sewn(); b.cord("M80 44C112 36 112 84 80 82", 6.4); b.white("M26 60L10 38L3 42L14 80L30 88Z", w=2.2, cw=1.4); b.cloth("M20 96C16 66 22 34 54 32C86 34 92 66 88 96C88 100 84 102 80 102L28 102C24 102 20 100 20 96Z", net(24, 20, 2, 3), puff=8, w=2.4, at=(54, 68)); b.white("M34 38C36 22 72 22 74 38C64 42 44 42 34 38Z", cw=1.4, ch=2.1, w=2); b.knot(54, 17, 10, RED); return b


# ---- Tickets to meetings
def tickets():
    b = Sewn(); b.line([(54, 24), (54, 4)], 2.8); b.red([(55, 4), (78, 10), (55, 17)], puff=2, w=1.6); X = np.linspace(12, 96, 6); b.white("M12 54L96 54L92 101L16 101Z", w=2.4); b.deep("M54 54C52 72 46 88 38 101L70 101C62 88 56 72 54 54Z", puff=2, w=2)
    for i in range(5): q = lambda k: f"M54 20C{54+k*14} 34 {54+k*34} 42 {54+k*50} 50"; k0, k1 = i * .4 - 1, i * .4 - .6; e = joined(q(k0), arc(54 + 50 * (k0 + k1) / 2, 50, 10, 180, 0), path(q(k1))[::-1]); b.cloth(e, None if i % 2 == 0 else full, puff=3, w=2., shade=.2, cw=1.4, ch=2.2)
    b.knot(54, 20, 4); return b


def flashlight():
    b = Sewn(); b.cord("M36 20C36 -2 72 -2 72 20", 3.8); b.white("M54 20C92 20 102 38 102 57C102 76 92 94 54 94C16 94 6 76 6 57C6 38 16 20 54 20Z", puff=9, w=2.4, bend=(54, 57, 50, 39), parts=[("M54 34C62 46 70 52 70 64C70 82 38 82 38 64C38 52 48 48 54 34Z", full, RED)]); [b.cord(f"M{54-w} {y}C{54-w*.5} {y+d} {54+w*.5} {y+d} {54+w} {y}", 1.9, DEEP) for y, w, d in ((38, 41, 5), (57, 47, 7), (76, 41, 9))]
    b.plain(rr(34, 14, 74, 27, 4), w=2.2); b.plain(rr(34, 90, 74, 103, 4), w=2.2); return b


def compass():
    b = Sewn(); c = (54, 56); b.cord("M54 12C46 5 50 3 54 3C58 3 62 5 54 12", 2.4); b.plain([polar(c, 34 if k % 2 == 0 else 15, k * 45 + 45) for k in range(8)], w=2.2)
    for a in (0, 90, 180, 270): n = a == 270; p = [polar(c, 47, a), polar(c, 17, a + 45), c, polar(c, 17, a - 45)]; b.cloth(p, None if n else full, color=RED if n else INDIGO, puff=3, w=2.2, cw=1.5, ch=2.2, shade=.25)
    b.button(*c, 9, ang=45); return b


def scanner():
    b = Sewn(); lines = lambda y0, y1, x0=30, x1=78: [b.run([(x0, y), (x1, y)], 6, 2, 2.8, DEEP) for y in np.arange(y0, y1, 7)]; pale = dict(color="#F6F0E0", puff=2, w=2)
    b.cloth(box(24, 4, 84, 46), None, **pale); lines(12, 34); b.cloth(box(24, 60, 84, 104), None, **pale); lines(84, 100); b.cord("M96 44L104 44L104 26", 4.4); b.knot(104, 24, 6, RED)
    b.white(rr(12, 34, 96, 54, 9), bend=(54, 44, None, 11), w=2.2); b.plain(rr(12, 55, 96, 75, 9), bend=(54, 65, None, 11), w=2.2); b.line([(24, 54.6), (84, 54.6)], 3, RED); [b.plain(rr(x, 28, x + 12, 82, 4), w=2.2) for x in (3, 93)]; [b.knot(x, y, 3) for x in (9, 99) for y in (44, 65)]; return b


def security():
    b = Sewn(); b.white(joined([(22, 54)], arc(54, 34, 32, 180, 360, 30), [(86, 54), (73, 54)], arc(54, 35, 19, 360, 180, 18), [(35, 54)]), w=2.4); b.cloth(rr(6, 46, 102, 103, 11), None, puff=8, w=2.6); b.white(disc(54, 74, 21), w=2); b.red(joined(arc(54, 69, 7.4, 125, 415), [(60, 87), (48, 87)]), w=1., puff=3) ; return b


def assistant():
    b = Sewn(); b.plain("M20 46L88 46L82 94C82 104 26 104 26 94Z", bend=(54, 70, 40, None), w=2.4); b.white("M22.6 66C40 74 68 74 85.4 66L84 80C68 88 40 88 24 80Z", puff=2, w=1.8, shade=0); b.white(disc(54, 46, 50, 14), puff=3, w=2.6); b.deep(disc(54, 45, 35, 8.4), puff=1.5, w=2)
    b.cord("M54 48C54 36 30 38 32 28C34 18 76 32 76 20C76 10 56 6 50 14", 4.2, RED); b.knot(49, 14, 5, RED); return b


def search():
    b = Sewn(); b.white(turned(rr(46, 76, 62, 124, 6), -45, (54, 54)) + (-3, -3), ang=45, w=2.4); c = (43, 43); b.white(disc(*c, 39), w=2.4, puff=4); b.plain(disc(*c, 28.5), color="#7F9BD6", puff=2, w=2)
    [b.cloth(disc(*polar(c, 11, a), 8), None, color=RED, puff=4, edge=None, shade=.3) for a in range(-90, 270, 72)]; b.knot(*c, 5.4); return b


def downloads():
    b = Sewn(); b.cord([(54, 4), (54, 28)], 4); [b.cord(f"M54 27C{54+s*16} 34 {54+s*40} 44 {54+s*44} 62", 3.4) for s in (1, -1)]; b.knot(54, 27, 5.4); b.red(disc(54, 55, 17), puff=8, w=2)
    b.plain("M8 64L100 64L88 98C87 101 85 102 82 102L26 102C23 102 21 101 20 98Z", w=2.4); [b.run([(54 + k * 15, 74), (54 + k * 12, 99)], 5, 3.4, 2.6) for k in (-2, -1, 0, 1, 2)]; b.white(rr(4, 59, 104, 71, 5), w=2.2, cw=1.5, ch=2.2); return b


def cloud():
    b = Sewn(); [b.cord([(54, 5), (x, 26)], 2.8) for x in (36, 72)]; b.knot(54, 6, 4); b.white("M24 78C8 78 2 68 5 57C7 48 16 44 24 47C26 28 40 18 56 21C68 23 76 31 78 43C92 40 104 49 103 62C102 72 94 78 84 78Z", puff=10, w=2.6, at=(54, 50)); b.plain(rr(38, 47, 70, 70, 4), puff=3, w=2); b.button(54, 58, 5.4); b.line([(54, 78), (54, 84)], 2.6, RED); tassel(b, 54, 86, 7, 17); return b


def people():
    b = Sewn()
    for x, k in ((21, 0), (87, 0), (54, 1)):
        y = 20 if k else 28; b.cloth(f"M{x-7} {y+14}L{x+7} {y+14}L{x+17} 101L{x-17} 101Z", None if not k else full, w=2.2, puff=4); b.cloth(disc(x, y, 13.5), None, color="#F1E8D6", puff=6, w=1.6); b.cord(arc(x, y, 12.6, 190, 350), 4.4, DEEP if k else WASHED); [b.knot(x + s * 5, y + 2, 1.7, DEEP) for s in (1, -1)]
    [b.cord(f"M{54+s*8} 40C{54+s*12} 60 {54+s*20} 60 {54+s*26} 48", 5.4) for s in (1, -1)]; b.cord("M46 36C50 40 58 40 62 36", 5.4, RED); b.cord([(58, 39), (62, 54)], 4.6, RED); return b


def pets():
    b = Sewn(); b.cord("M88 84C110 84 104 56 92 62", 6); b.white("M30 60C46 42 84 42 94 66C100 82 98 98 88 100L22 100C16 98 18 74 30 60Z", puff=9, w=2.4); b.plain("M8 18L22 28C30 24 42 24 50 28L64 18C68 34 68 44 64 54C58 70 14 70 8 54C4 44 4 34 8 18Z", puff=7, w=2.4)
    [b.line(arc(36 + s * 12, 42, 5, 20, 160), 2.4) for s in (1, -1)]; b.red([(32, 50), (40, 50), (36, 55)], puff=1.5, w=.8); [b.line([(36 + s * 14, 54 + k), (36 + s * 25, 52 + 3 * k)], 1.2) for s in (1, -1) for k in (0, 2)]; b.cord("M16 68C28 76 46 76 57 67", 5, RED); b.knot(37, 76, 4.6); return b


def plants():
    b = Sewn(); b.cloth("M32 54C18 56 10 48 11 34C12 25 24 25 24 34C24 42 28 42 34 41L34 54Z", None, w=2.2); b.cloth("M74 48C88 50 98 42 97 27C96 18 84 18 84 27C84 35 80 35 74 34Z", None, w=2.2); b.cloth("M34 76L34 34C34 10 74 10 74 34L74 76Z", None, puff=8, w=2.4); [b.run([(x, y), (x, 70)], 4.4, 4.4, 2.4) for x, y in ((44, 30), (54, 26), (64, 30))]
    [b.cloth(disc(*polar((54, 11), 6, a), 5), None, color=RED, puff=3, edge=None, shade=.2) for a in range(-90, 270, 72)]; b.knot(54, 11, 3); b.white("M22 78L86 78L80 102L28 102Z", w=2.2); b.white(rr(17, 68, 91, 82, 4), w=2.2, cw=1.5, ch=2.2); return b


def sleep():
    b = Sewn(); b.white("M66 16C34 10 10 32 12 60C14 90 48 110 82 94C60 90 46 76 46 56C46 40 54 26 70 24Z", puff=8, w=2.4, at=(40, 60)); b.plain("M24 34C30 12 50 2 66 8C82 12 94 30 96 54C86 42 76 36 70 34C60 40 44 44 30 42Z", puff=5, w=2.4); b.white(at("M-28 -6L26 -6C31 -6 31 7 26 7L-28 7C-33 7 -33 -6 -28 -6Z", (48, 36), -9), ang=-9, w=2, cw=1.4, ch=2.2); b.knot(96, 60, 8.4, RED); b.line(arc(29, 60, 5, 20, 160), 2.6, DEEP); return b


def calm():
    b = Sewn()
    for s, x in ((-1, 28), (1, 80)):
        r = lambda p: turned(path(p) * (s, 1) + (x, 0), s * 5, (x, 54)); b.white(r("M-2 4C14 2 22 14 22 32C22 48 18 56 18 72C18 92 12 103 0 103C-13 103 -18 92 -18 74C-18 58 -22 48 -21 32C-20 16 -14 5 -2 4Z"), w=2.4); b.red(r("M0 52C14 52 13 62 13 74C13 88 9 97 0 97C-9 97 -13 88 -13 74C-13 62 -14 52 0 52Z"), w=1.8); b.plain(r("M-2 4C14 2 22 14 22 32C22 44 20 50 19 58C8 48 -8 48 -19 58C-20 50 -22 44 -21 32C-20 16 -14 5 -2 4Z"), puff=6, w=2.4); b.run(r("M-14 40C-6 34 6 34 15 40"), 4.4, 3.4, 2.4)
    return b


def sports():
    b = Sewn(); c = (54, 54); g = lambda a: joined([c], arc(*c, 48, a, a + 45)); [b.cloth(g(k * 45 - 22), full if k % 2 else None, color=RED if k == 6 else INDIGO, puff=2, w=1.8, shade=0, bend=(*c, 50, 50)) for k in range(8)]; b.cord(disc(*c, 48), 3, close=True); b.white(disc(*c, 13), w=2.2, cw=1.4, ch=2.1); return b


def work():
    b = Sewn(); b.cord("M36 24C30 -2 78 -2 72 24", 4); [b.cord(f"M{54+s*34} 54C{54+s*50} 50 {54+s*42} 66 {54+s*49} 74", 4, RED) for s in (1, -1)]; b.plain("M34 20L74 20C74 36 80 46 92 50L92 96C92 100 90 102 86 102L22 102C18 102 16 100 16 96L16 50C28 46 34 36 34 20Z", w=2.6)
    b.cloth(box(66, 40, 77, 74), None, color="#E9E2D0", puff=2, w=1.5); [b.line([(67, y), (72, y)], 1.3, DEEP) for y in (46, 51, 56, 61)]; [b.cord(disc(x, 50, 6), 2.8, close=True) for x in (32, 45)]; b.line([(35, 55), (44, 74)], 3); b.line([(42, 55), (33, 74)], 3); [b.white(rr(x, 64, x + 31, 94, 5), w=2.2) for x in (22, 56)]; return b


def gifts():
    b = Sewn(); b.cloth(rr(11, 46, 97, 102, 4), None, w=2.4); b.white(rr(4, 32, 104, 51, 4), w=2.4); b.red(box(47, 32, 61, 102), w=1.6, puff=2, shade=0); 
    for s in (1, -1): f = lambda p: path(p) * (s, 1) + (54, 0); b.red(f("M0 30C8 10 34 -2 40 12C44 26 20 34 0 32Z"), w=2.2, puff=5); b.cloth(f("M9 26C16 16 28 10 32 15C33 22 20 27 9 26Z"), None, color=DEEP, puff=1.5, w=1.4)
    b.red(rr(46, 21, 62, 37, 5), w=2); return b


def tasks():
    b = Sewn(); b.white(rr(20, 22, 72, 88, 3), bend=(46, 55, 28, None), puff=5, w=2, cw=2.2, ch=2.9); [b.plain(rr(8, y, 84, y + 16, 6), bend=(46, y + 8, 42, None), w=2.4) for y in (8, 86)]; b.cord("M70 72C84 74 72 40 91 24", 3, RED)
    b.line([(96, 14), (84, 96)], 4.4, "#DDE4F2"); b.line([(84.5, 92), (83.4, 102)], 2, "#DDE4F2"); b.line([(94.4, 20), (93.2, 28)], 1.8, DEEP); b.cord("M93.8 24C100 30 104 40 98 50", 3, RED); b.fray(98, 49, 100, 5, 8, 1.3, RED); return b


def meetings():
    b = Sewn(); seats = [(x, y, 0) for x in (35, 73) for y in (19, 89)] + [(10, 54, 90), (98, 54, 90)]
    for x, y, a in seats: b.cloth(at(rr(-14, -9, 14, 9, 6), (x, y), a), None, puff=6, w=2.2)
    b.white(rr(18, 29, 90, 79, 12), puff=4, w=2.6); [b.plain(at(box(-7, -5, 7, 5), q, a), puff=1.5, w=1.4) for q, a in (((36, 40), 0), ((73, 41), 8), ((34, 68), -8), ((72, 68), 0))]; b.knot(53, 62, 5, RED); return b


THINGS = {f.__name__: f for f in (phone, messages, mail, camera, browser, photos, calendar, music, weather, settings, home, passwords, maps, clock, video, files, store, notes, calculator, games, health, contacts, wallet, bank, shopping, food, flights, travel, car, train, fitness, news, books, recorder, podcasts, radio, tv, translate, school, drawing, recipes, coffee, tickets, flashlight, compass, scanner, security, assistant, search, downloads, cloud, people, pets, plants, sleep, calm, sports, work, gifts, tasks, meetings)}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="White Thread", has=JOBS, draw=draw, halo=.95)
