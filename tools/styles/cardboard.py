"""Cardboard: things a child and a patient grown-up built from old boxes. Drawn with corrugated.py. Needs numpy and Pillow."""
from corrugated import *


def phone():
    """The receiver from the side: both cups point the same way as the hollow of the handle, so their faces show as narrow ovals."""
    a = -50; b = Board(1, 11, .90); t = lambda p: turned(path(p), a, (54, 56)); b.string("M36 92C44 108 56 96 66 101C77 106 86 96 102 102", 2.4, "#F4E6C6")
    for x in (18, 90):
        A, B = t([(x, 50), (x, 69)]); b.roll(A, B, 14, 18, NAVY, flat=.36, cap=NAVY); ax = (B - A) / np.hypot(*(B - A)); n = np.array([-ax[1], ax[0]]); oval = lambda u, v, r: np.array([B + n * (u + r * math.cos(q)) + ax * .36 * (v + r * math.sin(q)) for q in np.radians(range(0, 360, 20))])
        for u, v in [(0, 0)] + [(9.6 * math.cos(q), 9.6 * math.sin(q)) for q in np.radians(range(0, 360, 60))]: b.wall(oval(u, v, 2.5))
    b.slab(t("M0 48C4 28 24 21 54 21C84 21 104 28 108 48L108 54C108 58 105 60 101 60L80 60C76 60 74 58 73 54L71 48C62 41 46 41 37 48L35 54C34 58 32 60 28 60L7 60C3 60 0 58 0 54Z"), RED, ply=2, th=6, ang=-60)
    return b


def messages():
    b = Board(); b.slab(box(48, 60, 58, 108), None, th=5, flute=0); b.tape([(46, 91), (61, 88)], 7)
    b.slab("M24 16C40 11 70 11 84 16C97 20 99 30 98 46C98 62 95 70 82 73C72 75 62 76 52 76L30 94L33 75L25 73C12 70 8 62 8 46C8 30 10 20 24 16Z", YELLOW, ply=2, th=5.6)
    for x, c in ((29, RED), (53, BLUE), (77, RED)): b.slab(disc(x, 45, 8.6), c, th=4.6)
    return b


def camera():
    b = Board(); b.string("M12 38C6 8 92 -4 98 30", 2.2); b.slab(rr(26, 20, 58, 44, 4), NAVY, th=6); b.slab(disc(82, 32, 8), RED, th=9, wrap=RED); b.slab(rr(6, 34, 100, 98, 9), TEAL, ply=2, th=6.4); b.slab(rr(6.5, 60, 99.5, 72, 1), WHITE, th=1.4, lift=.6, thin=.8)
    b.slab(rr(80, 42, 95, 53, 2), YELLOW, th=3); b.slab(disc(50, 68, 25), WHITE, th=17, wrap=ORANGE, rib=True, lift=5); b.slab(disc(50, 68, 18.5), NAVY, th=3.4); b.slab(disc(50, 68, 10.5), PALE, th=2.6, thin=.6); return b


def browser():
    b = Board(0, 6); b.slab(ribbon(arc(52, 47, 45.5, -62, 128), 7.5), ORANGE, th=6); b.slab(box(50, 86, 60, 100), ORANGE, th=6); b.slab(rr(24, 97, 82, 107, 5), ORANGE, ply=2, th=5); b.slab(disc(50, 48, 36), BLUE, ply=2, th=6)
    b.slab("M22 28C28 18 40 14 50 15C54 20 48 24 46 29C42 33 40 38 34 40C36 46 30 46 26 41C20 38 18 34 22 28Z", GREEN, th=3.6, thin=.8); b.slab("M37 49C46 45 55 50 57 56C56 64 50 68 48 76C42 80 40 70 38 64C34 58 33 53 37 49Z", GREEN, th=3.6, thin=.8); b.slab("M62 24C70 22 78 30 81 38C84 46 82 56 76 62C70 62 72 54 68 50C62 48 60 42 64 38C60 34 58 28 62 24Z", GREEN, th=3.6, thin=.8); return b


def mail():
    b = Board(0, 6); b.slab(box(46, 76, 60, 110), BROWN, ply=2, th=5, flute=0); b.slab(box(90, 18, 96, 60), YELLOW, th=4); b.slab("M90 14L113 14L107 23L113 32L90 32Z", YELLOW, th=4)
    b.slab(joined([(12, 86), (12, 46)], arc(47, 46, 35, 180, 360), [(82, 46), (82, 86)]), BLUE, th=16, wrap="#2566B8", lift=4); b.slab(joined([(17, 81), (17, 47)], arc(47, 47, 30, 180, 360), [(77, 47), (77, 81)]), BLUE, th=4.6); b.slab(rr(25, 60, 69, 67, 2), BLACK, th=1.2, lift=0, thin=.3)
    q = lambda p: turned(p, -9, (47, 48)); b.slab(q(box(29, 34, 66, 63.5)), WHITE, th=2.6, thin=.7, creases=[q([(29, 35), (47.5, 51), (66, 35)])]); b.slab(rr(22, 63.5, 72, 70, 2), RED, th=3.4); b.slab(disc(47, 77.5, 3.6), YELLOW, th=3.4); return b


def photos():
    b = Board(); b.slab(box(16, 26, 92, 92), PALE, th=5); b.slab(disc(66, 44, 11), YELLOW, th=4); b.slab("M14 74C24 54 34 46 44 56C54 66 62 60 74 50C82 46 90 54 94 60L94 94L14 94Z", TEAL, th=4.6); b.slab("M14 84C30 66 48 72 60 80C70 84 84 74 94 76L94 96L14 96Z", GREEN, th=4.6)
    b.slab(rr(4, 14, 100, 104, 4), VIOLET, ply=2, th=5.4, holes=[box(19, 29, 85, 89)], lift=5); b.tape([(0, 28), (19, 10)], 10); b.tape([(86, 108), (104, 90)], 10, no=4); return b


def number(b, x, y, z, text, color):
    q = {"1": "M-9 -11L2 -19L8 -19L8 14L13 14L13 20L-9 20L-9 14L-1 14L-1 -9L-6 -5Z", "7": "M-12 -19L13 -19L13 -12L2 20L-7 20L4 -11L-12 -11Z"}[text]; b.slab(path(q) * z + (x, y), color, th=3.4, thin=.8)


def calendar():
    b = Board(0, 4); b.slab(rr(12, 12, 98, 70, 9), GREEN, ply=2, th=5); [b.slab(ribbon(arc(x, 14, 6.5, 0, 330), 3.8), RED, th=2.4) for x in (35, 75)]; b.slab(rr(3, 90, 97, 106, 3), GREEN, th=16, wrap="#3F8A38"); b.box(7, 45, 48, 90, 13, WHITE, "#E9DDC4"); b.box(51, 45, 92, 90, 13, WHITE, "#E9DDC4"); number(b, 27, 67, .92, "1", RED); number(b, 71, 67, .92, "7", RED); return b


def music():
    b = Board(2, 4); c = 50; R = 39; rim = lambda y, col: b.roll((c, y), (c, y - 8), R + 2, R + 2, col, flat=.30, rib=False, sleeve=True, lift=1.5)
    b.roll((c, 90), (c, 44), R, R, BLUE, flat=.30, hollow=False); q = [(c + R * math.sin(math.radians(a)), (84 if k % 2 else 52) + .30 * R * math.cos(math.radians(a))) for k, a in enumerate(range(-84, 85, 21))]; b.string(q, 2.6, "#FFF3D2"); rim(92, YELLOW); rim(50, YELLOW)
    b.slab(disc(c, 42, R + 2, (R + 2) * .30), WHITE, th=2.4, lift=0, ang=-8)
    for A, B in (((44, 45), (14, 13)), ((60, 47), (96, 18))): b.slab(ribbon([A, B], 5.6), ORANGE, th=4, lift=3); b.slab(disc(*A, 6.6), RED, ply=1, th=5, lift=2.5)
    return b


CLOUD = lambda x, y, z: np.concatenate([arc(x - 22 * z, y, 14 * z, 90, 250), arc(x - 6 * z, y - 13 * z, 17 * z, 190, 320), arc(x + 16 * z, y - 7 * z, 13 * z, 260, 370), arc(x + 27 * z, y + 3 * z, 11 * z, 290, 450)])


def weather():
    b = Board(3, 3); b.slab(gear(70, 40, 36, 10, 12, 6, .42), ORANGE, th=5, wave=3.7); b.slab(disc(70, 40, 24), YELLOW, th=5)
    for k, x in enumerate((24, 47, 70)): y = (97, 103, 95)[k]; b.string([(x, 66), (x, y - 12)], 1.6); b.slab(path("M0 -14C5 -6 9 -1 9 4C9 10 5 13 0 13C-5 13 -9 10 -9 4C-9 -1 -5 -6 0 -14Z") * .92 + (x, y - 3), BLUE, th=4.6)
    b.slab(CLOUD(46, 66, 1.24), WHITE, ply=2, th=5.6, lift=4); b.slab(CLOUD(41, 69, .74), PALE, th=4.4); return b


def settings():
    b = Board(0, 6); a = (40, 64); c = (87, 27); b.slab(gear(*c, 23, 7, 7.5, 12), BLUE, th=5.4, wave=3.6, holes=[disc(*c, 6.5)]); b.slab(disc(*c, 12), YELLOW, th=3.6, holes=[disc(*c, 5.4)])
    b.slab(gear(*a, 37, 8, 10, 4), ORANGE, ply=2, th=5.4, wave=4., holes=[disc(*a, 9)], lift=4); b.slab(disc(*a, 20), RED, th=5, holes=[disc(*a, 8)]); return b


def coffee():
    b = Board(0, 6); [b.slab(ribbon(f"M{x} 32C{x - 11} 22 {x + 11} 14 {x} 2", 7.4), PALE, th=4) for x in (39, 63)]; b.roll((54, 100), (54, 42), 25, 33, "#FCDD9C", flat=.20, rib=False, hollow=False); b.roll((54, 88), (54, 58), 27.8, 32.4, PINK, flat=.20, lift=1.2, sleeve=True); b.slab(rr(17, 37, 91, 47, 4), "#54301C", th=8, wrap="#54301C"); b.slab(rr(25, 28, 83, 38, 4), "#54301C", th=9, wrap="#54301C", lift=1); return b


def pets():
    b = Board(); b.string("M42 74C26 70 24 84 14 84C2 84 2 100 12 104", 2.2); [b.slab(ribbon([(x, 70), (x, 90)], 13), "#D9702A", th=5) for x in (40, 88)]; b.slab(ribbon("M86 52C98 48 102 36 98 26", 8, .25), ORANGE, th=5)
    b.slab("M36 48C54 44 78 44 90 50C96 58 96 70 92 80L78 80C74 73 56 73 50 80L34 80C30 68 30 56 36 48Z", ORANGE, ply=3, th=5); b.slab("M62 47C74 45 84 47 88 52C86 62 78 66 70 63C62 60 60 52 62 47Z", WHITE, th=2, lift=.8, thin=.8)
    [(b.slab(disc(x, 92, 13), BLUE, ply=2, th=4.6), b.slab(disc(x, 92, 5), YELLOW, th=3)) for x in (38, 83)]
    b.slab("M12 34C14 20 26 14 40 16C52 18 58 28 56 42C54 54 44 60 32 60L14 60C6 60 4 50 8 46C10 44 12 40 12 34Z", ORANGE, ply=2, th=5, lift=5); b.slab("M7 47C14 42 28 44 32 52C33 57 30 60 26 60L14 60C6 60 4 52 7 47Z", WHITE, th=3, thin=.8); b.slab(disc(9, 45, 5.4), BLACK, th=3.4, thin=.4); b.slab(disc(24, 33, 3.6), BLACK, th=2, thin=.2); b.slab("M42 17C54 18 62 32 58 50C54 56 46 52 44 44C42 34 38 24 42 17Z", BROWN, th=5); return b


def maps():
    b = Board(4, 5, .9); b.roll((50, 104), (50, 95), 38, 38, GREEN, flat=.30, rib=False, cap=GREEN); b.slab(disc(50, 95, 12, 3.6), BROWN, th=.8, lift=0, thin=.3); b.slab(joined([(50, 95)], arc(50, 40, 29, 152, 388)), VIOLET, ply=3, th=5, lift=4); b.slab(disc(50, 40, 13), YELLOW, th=4); return b


def clock():
    b = Board(4, 7, .9)
    for x, y in ((34, 106), (68, 100)): b.string([(x, 80), (x, y - 14)], 1.7); b.slab(path("M0 -14C6 -8 7 0 6 9L-6 9C-7 0 -6 -8 0 -14Z") + (x, y - 1), BROWN, th=5)
    b.slab([(18, 86), (18, 42), (51, 16), (84, 42), (84, 86)], GREEN, ply=2, th=6); b.slab(ribbon([(6, 50), (51, 12), (96, 50)], 9), BROWN, th=9, lift=3)
    b.wall(rr(43, 25, 59, 41, 2)); b.slab([(59, 25), (67, 21), (67, 38), (59, 41)], YELLOW, th=1.6, thin=.5); b.slab(disc(50, 34, 6.4), YELLOW, th=4); b.slab([(45, 33), (45, 37.6), (38, 36.5)], RED, th=2, thin=.3); b.punch(49, 32.4, .9)
    b.slab(disc(51, 63, 19), WHITE, th=4.4); [b.slab(disc(*polar((51, 63), 15, k * 90), 1.8), BROWN, th=1, thin=.2) for k in range(4)]; b.slab(ribbon([(51, 63), (51, 51)], 3.6), NAVY, th=1.8, thin=.3); b.slab(ribbon([(51, 63), (60, 68)], 3.6), NAVY, th=1.8, thin=.3); b.slab(disc(51, 63, 2.8), RED, th=2, thin=.3); return b


def video():
    b = Board(0, 8); b.slab(rr(8, 44, 98, 104, 5), NAVY, ply=2, th=5.6); q = lambda p: turned(p, -13, (12, 38)); b.slab(q(rr(8, 24, 98, 39, 2)), NAVY, th=6)
    for k in range(4): b.slab(q([(17 + 21 * k, 24.6), (28 + 21 * k, 24.6), (21 + 21 * k, 38.4), (10 + 21 * k, 38.4)]), YELLOW, th=1.4, lift=.5, thin=.5); b.slab([(12 + 21 * k, 46), (23 + 21 * k, 46), (30 + 21 * k, 58), (19 + 21 * k, 58)], YELLOW, th=1.4, lift=.5, thin=.5)
    b.slab(disc(13, 40, 5), RED, th=4); [b.slab(rr(18, y, x, y + 6, 1), WHITE, th=1.6, lift=.7, thin=.5) for y, x in ((67, 86), (79, 70), (91, 50))]; b.slab(disc(80, 88, 9), RED, th=3.6); return b


def crate(b, color, y0=62, inside=()):
    """An open box: its back, what stands in it, then the front and the right side."""
    dark = "#" + "".join(f"{int(int(color[k:k + 2], 16) * .72):02X}" for k in (1, 3, 5)); b.slab(box(20, y0 - 20, 104, y0 + 20), dark, th=3); [f() for f in inside]; b.slab([(92, y0 + 1), (104, y0 - 20), (104, 84), (92, 105)], dark, th=.8, lift=1.5, thin=.8, rough=0); b.slab(box(6, y0, 92, 106), color, th=5, lift=3)


def files():
    b = Board(1, 6); card = lambda k, c: lambda: b.slab(path([(14, 96), (14, 36), (14 + 17 * k, 36), (17 + 17 * k, 27), (33 + 17 * k, 27), (36 + 17 * k, 36), (90, 36), (90, 96)]) + (3 + 3 * (3 - k) - 5, -3.6 * (3 - k) + 8), c, th=2.6, lift=2)
    crate(b, TEAL, 66, [card(k, c) for k, c in ((0, PINK), (1, YELLOW), (2, WHITE), (3, ORANGE))]); b.slab(rr(26, 78, 72, 93, 2), WHITE, th=2); b.slab(rr(34, 83.5, 64, 87.5, 1), NAVY, th=.8, lift=.3, thin=.3); return b


def store():
    b = Board(0, 6); [b.slab(box(x, 40, x + 7, 104), BROWN, th=5) for x in (10, 86)]; b.slab(box(14, 46, 90, 80), NAVY, th=2)
    b.slab(rr(6, 76, 98, 106, 2), YELLOW, th=14, wrap="#D99A10", lift=3); [b.slab(disc(x, 68, 8), c, th=5) for x, c in ((26, ORANGE), (45, GREEN), (64, ORANGE), (83, GREEN))]; [b.slab(box(x, 81, x + 4, 101), ORANGE, th=1.4, lift=.4, thin=.4) for x in (22, 42, 62, 82)]
    for k in range(6): x0, x1 = 4 + 16 * k, 20 + 16 * k; u = lambda x: 52 + (x - 52) * .80; b.slab(joined([(u(x0), 16), (u(x1), 16), (x1, 44)], arc((x0 + x1) / 2, 44, 8, 0, 180, 8)), RED if k % 2 == 0 else WHITE, th=5, lift=3, ang=80, thin=1.)
    return b


def notes():
    b = Board(0, 4); b.string("M28 104C36 94 44 114 54 104C62 96 70 112 82 100", 3.4, "#5C92E8"); b.roll((38, 72), (14, 96), 15, 1.6, None, rib=False, hollow=False); b.roll((22, 88), (13, 97), 5.6, .8, BLACK, rib=False, hollow=False); b.roll((36, 74), (84, 26), 15, 15, YELLOW, hollow=False); b.roll((78, 32), (88, 22), 15.6, 15.6, TEAL, rib=False); b.roll((87, 23), (96, 14), 14.4, 13, PINK, rib=False, cap=PINK); return b


def calculator():
    b = Board(0, 4); y = (38, 60, 82); [b.slab(box(14, v - 2, 92, v + 2), BROWN, th=2) for v in y]; b.slab(rr(4, 14, 100, 106, 6), BLUE, ply=2, th=5, holes=[rr(17, 27, 87, 93, 2)])
    for v, xs, c in zip(y, ((25, 36, 47, 77), (25, 57, 68, 79), (25, 36, 68, 79)), (RED, YELLOW, GREEN)): [b.slab(rr(x - 5, v - 9, x + 5, v + 9, 4), c, th=5, lift=2.5, thin=.9) for x in xs]
    return b


def games():
    b = Board(4, 11, .9); b.slab([(22, 6), (84, 6), (84, 28), (79, 34), (79, 62), (92, 74), (92, 84), (84, 88), (84, 106), (22, 106), (22, 88), (14, 84), (14, 74), (27, 62), (27, 34), (22, 28)], VIOLET, th=16, wrap="#6440A0", lift=4); b.slab(rr(26, 10, 80, 26, 2), YELLOW, th=2.4); b.slab(star(53, 18, 7, 3.2), RED, th=1.6, thin=.3)
    b.slab(rr(31, 33, 75, 61, 3), BLACK, th=2.4); b.slab([(38, 56), (45, 48), (52, 56)], GREEN, th=1.4, thin=.4); b.slab(disc(64, 42, 4.6), PINK, th=1.4, thin=.4); b.slab([(27, 67), (79, 67), (88, 80), (18, 80)], TEAL, th=4)
    b.slab(ribbon([(36, 76), (33, 62)], 4), BLACK, th=2.6); b.slab(disc(33, 60, 6.4), RED, th=5); [b.slab(disc(x, 74, 4.6), c, th=3, thin=.6) for x, c in ((58, YELLOW), (71, RED))]; b.slab(rr(41, 90, 65, 101, 1.5), BLACK, th=1.4); return b


def health():
    b = Board(0, 6); b.slab("M50 104C28 88 6 70 6 44C6 26 18 16 31 16C41 16 47 22 50 29C53 22 59 16 69 16C82 16 94 26 94 44C94 70 72 88 50 104Z", RED, ply=3, th=5.2); q = lambda p: turned(p, -32, (50, 56)); b.slab(q(rr(16, 45, 84, 67, 10)), "#FBD9A8", th=3, thin=.8); b.slab(q(rr(38, 46.5, 62, 65.5, 2)), WHITE, th=1.8, thin=.6)
    [b.punch(*q([(x, y)])[0], 1.2) for x in (23, 30, 70, 77) for y in (52, 60)]; return b


def bust(b, x, y, z, color, skin, hair, **k):
    p = lambda d: path(d) * z + (x, y); b.slab(p("M-34 46C-34 24 -20 15 0 15C20 15 34 24 34 46Z"), color, **{"ply": 2, "th": 4.6, **k}); b.slab(p("M-7 4L7 4L7 19C4 24 -4 24 -7 19Z"), skin, th=2.4); b.slab(p(disc(0, -8, 18)), skin, th=5, lift=2.5); b.slab(p(joined(arc(0, -9, 19.6, 176, 364), [(13, -15), (-12, -14)])), hair, th=3)


def contacts():
    b = Board(0, 8); b.slab(rr(8, 92, 94, 106, 3), YELLOW, ply=2, th=5); bust(b, 50, 46, 1.14, TEAL, "#C98452", BROWN); b.slab(rr(4, 97, 98, 108, 3), YELLOW, th=5, lift=2); return b


def wallet():
    b = Board(0, 4); b.slab(turned(box(20, 16, 84, 60), -7, (52, 38)), GREEN, th=2.4); b.slab(turned(disc(52, 32, 9), -7, (52, 38)), WHITE, th=1.4, thin=.6); b.slab(rr(5, 36, 99, 104, 14), BROWN, ply=2, th=5.6); b.slab(joined([(5.5, 48)], arc(19, 50, 14, 190, 270), arc(85, 50, 14, 270, 350), [(98.5, 48)], arc(52, 50, 46, 4, 176, 27)), "#A8662E", th=4.6); b.slab(disc(52, 71, 7), YELLOW, th=4.4); return b


def bank():
    b = Board(0, 6); b.slab(box(14, 44, 90, 96), NAVY, th=4); [b.roll((x, 95), (x, 48), 7.4, 7.4, WHITE, flat=.24, lift=3) for x in (20, 41, 62, 83)]; b.slab(rr(8, 38, 95, 49, 1.5), WHITE, th=9, wrap="#E5D8BC"); b.slab([(3, 39), (51, 10), (100, 39)], BLUE, th=12, wrap="#2566B8"); b.slab(disc(51, 29, 7), YELLOW, th=3); b.slab(rr(8, 90, 95, 99, 1.5), PALE, th=8, wrap="#8FBCDA"); b.slab(rr(2, 98, 101, 108, 1.5), BLUE, th=10, wrap="#2566B8"); return b


def shopping():
    b = Board(0, 6); b.slab(ribbon(joined([(16, 62)], arc(52, 50, 38, 180, 360), [(88, 62)]), 7), GREEN, th=6); q = lambda p: turned(p, 24, (68, 40)); b.slab(q(rr(57, 14, 80, 74, 11)), "#D88A3A", ply=2, th=4.6); [b.slab(q(ribbon([(62, y), (75, y - 5)], 3)), "#8A4A1C", th=1, lift=.4, thin=.2) for y in (26, 37, 48)]; b.slab(disc(36, 48, 15), RED, ply=2, th=4.6); b.slab(path("M37 34C38 26 44 23 50 24C49 31 44 35 37 34Z"), GREEN, th=2.4, thin=.6)
    b.slab([(5, 58), (99, 58), (89, 106), (15, 106)], BROWN, ply=1, th=6)
    for j in range(3):
        for k in range(6): e = lambda x, y: (52 + (x - 52) * (1 - .0045 * (y - 58)), y); x, y = 8 + 15 * k, 67 + 13.4 * j; b.slab([e(x + 1, y), e(x + 14, y), e(x + 14, y + 11.6), e(x + 1, y + 11.6)], YELLOW if (j + k) % 2 else GREEN, th=2.4 if (j + k) % 2 else 1., lift=1., thin=.7, ang=0 if (j + k) % 2 else 90)
    b.slab(rr(2, 56, 102, 66, 3), YELLOW, th=5); return b


def food():
    b = Board(0, 4); b.slab(joined([(8, 88), (96, 88)], arc(84, 95, 12, 0, 90), arc(20, 95, 12, 90, 180)), "#E08A2C", th=12); b.slab(rr(6, 75, 98, 89, 6), "#6B3A20", th=12); b.slab([(8, 68), (96, 68), (100, 75), (84, 76), (74, 86), (62, 76), (8, 76)], YELLOW, th=11, thin=.8); b.slab(rr(10, 59, 94, 69, 4), RED, th=11); wav = [(x, 60 + 3.4 * math.sin(x * .42)) for x in range(3, 102, 2)]; b.slab(joined([(4, 50), (100, 50)], wav[::-1]), GREEN, th=11)
    b.slab(joined(arc(52, 48, 45, 180, 360, 36), arc(90, 48, 7, 0, 90), arc(14, 48, 7, 90, 180)), "#E08A2C", ply=2, th=6.5, lift=4); [b.slab(disc(x, y, 3.4, 2.4), "#FFE9B8", th=1.6, lift=.8, thin=.3) for x, y in ((28, 34), (44, 24), (52, 38), (64, 25), (76, 37))]; return b


def flights():
    b = Board(0, 4); b.slab([(44, 56), (68, 56), (92, 22), (72, 22)], ORANGE, th=4); b.slab([(82, 52), (98, 18), (109, 18), (104, 56)], ORANGE, th=4); b.slab("M12 58C14 46 24 42 38 41C60 40 88 46 107 52C110 56 108 62 102 64C84 72 58 80 36 80C20 80 11 72 12 58Z", WHITE, ply=2, th=5.4, lift=3); b.slab("M34 43C36 32 56 32 60 43Z", BLUE, th=4.6); b.slab([(86, 58), (107, 57), (98, 72), (82, 72)], ORANGE, th=4)
    [b.slab(disc(x, 56, 4), BLUE, th=2, thin=.6) for x in (68, 80)]; b.slab([(36, 64), (62, 64), (42, 108), (17, 108)], ORANGE, th=4.4, lift=4); b.slab(turned(rr(7, 34, 14, 86, 3.5), 14, (10, 60)), YELLOW, th=4); b.slab(disc(10, 60, 6), RED, th=5); return b


def travel():
    b = Board(0, 6); [b.string(p, 1.6) for p in ([(24, 60), (42, 90)], [(80, 60), (62, 90)])]
    drop = lambda w: joined(arc(52, 42, w, 180, 360, 34, 40), "M%f 42C%f 60 %f 68 56 78L48 78C%f 68 %f 60 %f 42Z" % (52 + w, 52 + w, 52 + w * .5, 52 - w * .5, 52 - w, 52 - w)); [b.slab(drop(w), c, ply=p, th=4.6, ang=88, lift=2) for w, c, p in ((41, TEAL, 2), (27, WHITE, 1), (12, TEAL, 1))]
    b.slab([(37, 88), (67, 88), (64, 107), (40, 107)], BROWN, th=9, wrap="#74421F"); b.slab(rr(35, 86, 69, 92, 2), YELLOW, th=9, wrap="#D99A10"); return b


def car():
    b = Board(0, 2); b.slab("M6 82L5 62C5 56 9 54 16 52L28 50C34 34 40 30 50 30L74 30C86 30 92 36 96 50C101 52 102 56 102 62L101 82Z", GREEN, ply=3, th=5.6); b.slab("M35 51C39 39 43 37 50 37L56 37L56 51Z", PALE, th=1.6, thin=.6); b.slab("M62 37L74 37C82 37 86 41 89 51L62 51Z", PALE, th=1.6, thin=.6); b.slab(rr(6, 66, 101, 72, 1), WHITE, th=1.6, lift=.6, thin=.6); b.slab(disc(12, 60, 5), YELLOW, th=3)
    [(b.slab(disc(x, 84, 15), BLACK, ply=2, th=4.4), b.slab(disc(x, 84, 7), WHITE, th=2.6)) for x in (28, 80)]; return b


def train():
    b = Board(0, 6); b.roll((74, 50), (74, 24), 6, 9, BLACK, flat=.3); b.slab(CLOUD(60, 17, .56), WHITE, th=5); b.slab(rr(8, 34, 46, 88, 2), BLUE, th=16, wrap="#2566B8"); b.slab(rr(3, 27, 51, 37, 3), RED, th=16, wrap="#B92F23", lift=3); b.slab(rr(16, 43, 38, 60, 2), PALE, th=2); b.roll((40, 66), (92, 66), 19, 19, BLUE, flat=.26, cap=RED, lift=3); b.roll((56, 66), (63, 66), 19.8, 19.8, YELLOW, flat=.26, rib=False, sleeve=True, lift=1.)
    b.slab([(8, 84), (96, 84), (108, 99), (90, 99), (86, 92), (8, 92)], RED, th=5, lift=3); [(b.slab(disc(x, 95, r), BLACK, ply=2, th=4), b.slab(disc(x, 95, r * .45), YELLOW, th=2.4)) for x, r in ((24, 13), (53, 11), (77, 11))]; return b


def fitness():
    b = Board(10, 6, .88); t = lambda x: tuple(turned([(x, 56)], -26, (54, 56))[0]); z = lambda a, e, r, c, **k: b.roll(t(a), t(e), r, r, c, flat=.34, **k); z(4, 13, 22, ORANGE, rib=False, cap=ORANGE); z(13, 26, 32, NAVY, cap=NAVY); z(26, 78, 8, YELLOW, cap=YELLOW); z(74, 87, 32, NAVY, cap=NAVY); z(90, 99, 22, ORANGE, rib=False, cap=ORANGE); z(100, 105, 8, YELLOW, rib=False, cap=YELLOW); return b


def news():
    b = Board(0, 4); b.slab(rr(16, 14, 101, 98, 2), PALE, th=5); b.slab(rr(4, 18, 90, 106, 2), WHITE, ply=2, th=4.6); b.slab(rr(12, 26, 82, 38, 1), BLACK, th=2, thin=.7); b.slab(rr(12, 46, 47, 76, 1), BLUE, th=2, thin=.7); b.slab(disc(36, 56, 5.4), YELLOW, th=1.6, thin=.4); b.slab("M13 75L13 66C20 58 27 62 33 68C38 64 43 66 46 70L46 75Z", GREEN, th=1.8, thin=.4)
    [b.slab(rr(x0, y, x1, y + 4.6, .8), "#6E6A74", th=1., lift=.4, thin=.3) for x0, x1, y in ((54, 82, 47), (54, 82, 57), (54, 74, 67), (12, 82, 84), (12, 66, 94))]; return b


def books():
    b = Board(0, 2)
    for x0, x1, y, h, c, l, a in ((3, 99, 78, 24, TEAL, YELLOW, 0), (12, 95, 54, 22, YELLOW, RED, -2.5), (6, 86, 33, 19, VIOLET, WHITE, 3)): q = lambda p: turned(p, a, (52, y)); b.slab(q(rr(x0, y, x1, y + h, 3)), c, ply=3, th=6.4, lift=4, wave=4.4); [b.slab(q(rr(u, y + 1, u + 5, y + h - 1, .6)), l, th=1.4, lift=.5, thin=.4) for u in (x0 + 11, x1 - 17)]
    return b


def recorder():
    b = Board(0, 4); b.slab(rr(3, 24, 101, 94, 6), PINK, ply=2, th=5.6); b.slab(rr(12, 32, 92, 76, 4), WHITE, th=2.4); b.slab(rr(12, 64, 92, 71, .6), TEAL, th=1., lift=.4, thin=.5); b.slab(rr(24, 42, 80, 62, 9), NAVY, th=2.4)
    for x in (36, 68): b.wall(disc(x, 52, 5)); b.slab(disc(x, 52, 8.4), WHITE, th=2, thin=.5, holes=[gear(x, 52, 5.2, 6, 2)])
    b.slab([(27, 94), (33, 80), (71, 80), (77, 94)], "#D95F86", th=2.4); [b.punch(x, 88, 1.8) for x in (40, 64)]; return b


def podcasts():
    b = Board(4, 11, .9); b.string("M16 98C6 108 30 112 44 104C60 96 74 108 94 102", 2.4, "#5A5662"); b.roll((18, 98), (50, 56), 8, 13, TEAL, lift=0, hollow=False); c = (68, 34); g = [[(c[0] + r * 1.4 * (k / 1.) - 30, c[1] - 34), (c[0] + r * 1.4 * k + 30 - 0, c[1] + 34)] for r in (7,) for k in range(-4, 5)]; h = [[(2 * c[0] - x, y) for x, y in l] for l in g]; b.slab(disc(*c, 27), BLACK, ply=3, th=5, creases=g + h); b.roll((46, 61), (53, 52), 17, 19, YELLOW, rib=False, sleeve=True, flat=.24); b.slab(turned(rr(33, 66, 40, 78, 3), 37, (36.5, 72)), RED, th=2.4, thin=.5); return b


def radio():
    b = Board(0, 6); b.slab(ribbon([(84, 40), (100, 6)], 4), BLACK, th=3); b.slab(disc(101, 6, 4.4), RED, th=3); b.slab(ribbon(joined([(24, 42)], arc(50, 34, 26, 180, 360, 16), [(76, 42)]), 7), BLACK, th=5); b.slab(rr(4, 38, 100, 104, 9), YELLOW, ply=2, th=6); b.slab(disc(35, 72, 24), ORANGE, th=3); [b.punch(35 + 8 * i, 72 + 8 * j, 2.2) for i in range(-2, 3) for j in range(-2, 3) if i * i + j * j < 6]
    b.slab(rr(65, 48, 94, 60, 2), WHITE, th=2.4); b.slab(ribbon([(84, 49), (84, 59)], 2.6), RED, th=1.4, thin=.2); [b.slab(disc(x, 82, r), NAVY, th=4.6) for x, r in ((72, 7), (88, 7))]; return b


def tv():
    b = Board(0, 6); [b.slab(ribbon(p, 4), BLACK, th=3) for p in ([(48, 34), (28, 6)], [(56, 34), (78, 8)])]; [b.slab(disc(*c, 5), YELLOW, th=3.4) for c in ((28, 6), (78, 8))]; [b.slab([(x, 98), (x + 10, 98), (x + 8, 109), (x + 2, 109)], BROWN, th=5) for x in (16, 76)]
    b.slab(box(14, 42, 74, 92), PALE, th=2); b.slab("M12 94L12 78C24 66 36 72 46 78C56 70 66 72 76 78L76 94Z", GREEN, th=3, thin=.7); b.slab(disc(58, 58, 8), YELLOW, th=3); b.slab(rr(4, 32, 100, 101, 8), ORANGE, ply=2, th=6.5, holes=[rr(14, 42, 73, 91, 7)], lift=4); [b.slab(disc(87, y, 6.6), c, th=4) for y, c in ((50, WHITE), (68, TEAL))]; [b.slab(rr(80, y, 94, y + 3.4, 1), BROWN, th=1, lift=.4, thin=.3) for y in (80, 87)]; return b


def translate():
    b = Board(0, 6); b.slab(box(27, 60, 35, 104), BROWN, th=4); b.slab(rr(3, 10, 59, 66, 6), BLUE, th=6); w = lambda p, z=6.4, **k: b.slab(ribbon(p, z), WHITE, th=2.6, thin=.6, lift=1., **k); w([(10, 54), (23, 20), (36, 54)], 7); w([(15, 43), (31, 43)], 5.6); b.slab(box(70, 88, 78, 110), BROWN, th=4); b.slab(rr(43, 38, 103, 98, 6), PINK, th=6, lift=5); q = lambda p: path(p) + (73, 68); w(q([(-2, -22), (2, -14)]), 6); w(q([(-21, -10), (21, -10)]), 6); w(q("M10 -10C8 4 -4 16 -19 22"), 6); w(q("M-10 -10C-8 4 4 16 19 22"), 6); return b


def school():
    b = Board(0, 6); b.slab(ribbon(joined([(34, 32)], arc(51, 24, 17, 180, 360, 13), [(68, 32)]), 6.4), YELLOW, th=5); b.slab(rr(8, 28, 94, 104, 10), RED, th=16, wrap="#B92F23"); b.slab(rr(19, 72, 83, 98, 5), "#C23226", th=4); b.slab(joined(arc(18, 38, 13, 180, 270), arc(84, 38, 13, 270, 360), "M97 38L97 58C80 72 22 72 5 58Z"), RED, th=5, lift=3)
    for x in (28, 74): b.slab(rr(x - 5, 30, x + 5, 84, 3), YELLOW, th=2.4); b.slab(rr(x - 8, 64, x + 8, 77, 2), WHITE, th=2.6, holes=[rr(x - 4, 67.5, x + 4, 73.5, 1)])
    return b


def drawing():
    b = Board(4, 7, .9); pot = dict(flat=.26); b.roll((52, 104), (52, 60), 28, 32, BLUE, **pot)
    b.slab(turned(box(66, 10, 82, 74), 9, (70, 70)), YELLOW, th=4); [b.slab(turned(box(66.6, y, 66.6 + (8 if k % 2 == 0 else 5), y + 1.6), 9, (70, 70)), BROWN, th=.5, lift=0, thin=0) for k, y in enumerate(range(15, 56, 6))]
    for a, x, c, l in ((-16, 38, RED, 12), (0, 52, GREEN, 4)): q = lambda p: turned(p, a, (x, 70)); b.slab(q(box(x - 3, 34, x + 3, 72)), ORANGE, th=4); b.slab(q(path("M-6 0L-7 -12C-7 -20 -2 -24 1 -30C5 -24 8 -20 7 -12L6 0Z") + (x, 36)), c, th=4.6, ang=90); b.slab(q(rr(x - 6.6, 33, x + 6.6, 41, 1)), PALE, th=4, thin=.6)
    b.roll((52, 104), (52, 60), 28, 32, BLUE, sleeve=True, lift=1.5, **pot); b.roll((52, 92), (52, 82), 29.6, 31, WHITE, sleeve=True, rib=False, lift=1., **pot); return b


def recipes():
    b = Board(0, 6); q = lambda p: turned(p, 16, (90, 60)); b.slab("M22 74C2 70 0 40 20 36C20 16 46 8 56 22C72 10 92 24 86 42C98 52 88 74 74 74Z", WHITE, ply=2, th=6, creases=["M36 70C34 60 34 54 30 48", "M50 70C50 58 52 52 52 44", "M62 70C64 60 66 56 70 50"]); b.roll((48, 100), (48, 72), 27, 28, TEAL, flat=.18, sleeve=True, lift=3); b.slab(q(ribbon([(92, 108), (92, 62)], 6.4)), "#B0692F", th=4.6, lift=4); b.slab(q(disc(92, 50, 11, 15)), "#B0692F", th=4.6, lift=4); b.slab(q(disc(92, 50, 6.4, 9.6)), "#7C4520", th=.8, lift=0, thin=.4); return b


def tickets():
    b = Board(0, 6); b.slab(ribbon([(52, 24), (52, 2)], 3), BROWN, th=2.6); b.slab([(53, 1), (76, 7), (53, 14)], YELLOW, th=3); u = lambda x, z: 52 + (x - 52) * z
    for k in range(7): x0, x1 = 10 + 12 * k, 22 + 12 * k; b.slab([(x0, 54), (x1, 54), (x1, 104), (x0, 104)], RED if k % 2 == 0 else WHITE, th=5, lift=1, ang=90, thin=1.)
    b.wall([(52, 60), (66, 104), (38, 104)]); b.slab([(51, 58), (40, 104), (31, 104), (34, 80)], YELLOW, th=2.4, thin=.8); b.slab([(53, 58), (64, 104), (73, 104), (70, 80)], YELLOW, th=2.4, thin=.8)
    for k in range(6): x0, x1 = 2 + 16.7 * k, 18.7 + 16.7 * k; b.slab(joined([(u(x0, .05), 18), (u(x1, .05), 18), (u(x1, .52), 38), (x1, 58)], arc((x0 + x1) / 2, 58, 8.3, 0, 180, 7), [(u(x0, .52), 38)]), WHITE if k % 2 == 0 else RED, th=5, lift=3, ang=60 + 10 * k, thin=1.)
    return b


def flashlight():
    b = Board(-2, 4); b.slab([(52, 34), (74, 58), (112, 44), (80, 6)], "#FFDB5C", th=4.6, ang=-45); b.roll((14, 100), (48, 62), 12, 12, RED, cap=RED); b.roll((44, 66), (64, 44), 13, 24, NAVY, rib=False, cap=YELLOW, flat=.32); b.slab(turned(rr(27, 74, 35, 88, 3.4), 42, (31, 81)), WHITE, th=3); return b


def compass():
    b = Board(4, 11, .92); c = (50, 58); b.slab(ribbon(arc(50, 6, 8, 0, 350), 4.4), YELLOW, th=3.4); b.slab(disc(*c, 46), TEAL, ply=2, th=6); b.slab(disc(*c, 36), WHITE, th=2.6); b.slab(star(*c, 25, 9, 4, -45), NAVY, th=3.4, thin=.8); b.slab(star(*c, 35, 8.5, 4), ORANGE, th=4.4, thin=.9); b.slab(disc(*c, 5.4), YELLOW, th=3.4, thin=.6); return b


def scanner():
    b = Board(4, 10, .92); up = lambda x, y: (x + 24 * y, 78 - 41.6 * y); b.slab([(24, 36), (24, 0), (106, 0), (106, 36)], VIOLET, ply=1, th=6); b.slab([(31, 31), (31, 6), (99, 6), (99, 31)], WHITE, th=1.6, thin=.7); b.slab(rr(4, 78, 86, 102, 2), VIOLET, th=48, wrap="#6440A0", lift=3)
    b.slab([up(12, .12), up(78, .12), up(78, .86), up(12, .86)], PALE, th=.8, lift=0, thin=.8); b.slab([up(12, .40), up(78, .40), up(78, .60), up(12, .60)], RED, th=2.6, thin=.5); b.slab(rr(12, 85, 42, 95, 2), WHITE, th=1.6, thin=.6); [b.slab(disc(x, 90, 4.4), c, th=3, thin=.5) for x, c in ((60, YELLOW), (74, GREEN))]; return b


def passwords():
    b = Board(4, 11, .92); b.slab(ribbon(joined([(26, 60)], arc(50, 34, 24, 180, 360), [(74, 60)]), 12), "#7E97B4", ply=2, th=5); b.slab(rr(8, 48, 92, 106, 9), YELLOW, ply=3, th=5); b.slab(disc(50, 77, 19), ORANGE, th=2.6); b.wall(joined([(46, 90), (47.6, 78)], arc(50, 73, 6.4, 120, 420), [(54, 90)])); return b


def security():
    b = Board(0, 8); b.slab([(8, 106), (14, 40), (6, 40), (6, 14), (22, 14), (22, 24), (34, 24), (34, 14), (60, 14), (60, 24), (72, 24), (72, 14), (90, 14), (90, 40), (82, 40), (88, 106)], "#5F86C0", ply=2, th=6); b.slab(rr(2, 37, 94, 45, 2), "#3D5E96", th=4)
    b.slab(joined([(28, 106), (28, 78)], arc(48, 78, 20, 180, 360), [(68, 78), (68, 106)]), BROWN, th=3.4, creases=[[(x, 60), (x, 106)] for x in (38, 48, 58)]); [b.slab(rr(26, y, 70, y + 5, 1), YELLOW, th=1.6, thin=.5) for y in (76, 93)]; [b.slab(rr(x, y, x + 12, y + 6, 1.4), PALE, th=1.6, thin=.6) for x, y in ((17, 51), (74, 84), (14, 90), (66, 28))]; return b


def assistant():
    b = Board(8, 17, .84); b.slab(ribbon([(57, 6), (57, -8)], 3.6), BLACK, th=3); b.slab(disc(57, -8, 5.6), RED, th=4); [b.slab(ribbon(p, 9), YELLOW, th=5) for p in ("M20 74C8 74 4 84 6 94", "M80 74C94 72 98 62 98 52")]; b.slab(rr(24, 62, 76, 98, 4), TEAL, th=15, wrap="#1A7F7A"); [b.slab(rr(x, 96, x + 16, 107, 3), YELLOW, th=11, wrap="#D99A10") for x in (28, 57)]
    b.slab(rr(11, 12, 89, 63, 8), TEAL, th=15, wrap="#1A7F7A", lift=4); b.slab(rr(18, 19, 82, 56, 6), WHITE, th=2.4); [(b.slab(disc(x, 33, 7.4), BLUE, th=2.4, thin=.5), b.slab(disc(x, 33, 3), BLACK, th=1, lift=.2, thin=.1)) for x in (36, 64)]; b.slab(ribbon(arc(50, 38, 13, 30, 150), 3.6), RED, th=1.6, thin=.2); b.slab(disc(40, 79, 5.6), RED, th=3); b.slab(disc(56, 79, 5.6), YELLOW, th=3); return b


def search():
    b = Board(5, 6, .9); b.roll((102, 106), (72, 74), 9, 9, ORANGE, hollow=False); c = (44, 46); b.slab(disc(*c, 33), PALE, th=2, thin=.4); [b.slab(disc(x, y, r), q, th=t) for x, y, r, q, t in ((26, 34, 3.6, NAVY, 1.4), (34, 64, 3.6, NAVY, 1.4), (64, 62, 3.6, NAVY, 1.4), (48, 43, 14, RED, 5))]; b.slab(disc(*c, 41), BLUE, ply=2, th=5.4, holes=[disc(*c, 31)]); return b


def downloads():
    b = Board(7, 13, .86); arrow = lambda: b.slab([(42, 0), (66, 0), (66, 36), (84, 36), (54, 74), (24, 36), (42, 36)], ORANGE, ply=2, th=5.4, ang=88); crate(b, BLUE, 68, [arrow]); b.slab([(6, 68), (92, 68), (84, 84), (-1, 84)], "#5A98E4", th=2.4, lift=3); b.slab([(92, 68), (104, 48), (116 - 1, 58), (103, 80)], "#5A98E4", th=2., lift=2); return b


def cloud():
    b = Board(9, 6, .9); [b.string([(x, 6), (x, 40)], 1.8) for x in (30, 70)]; b.slab(rr(14, 6, 88, 14, 3), BROWN, th=5); b.string([(52, 70), (52, 92)], 1.8); b.slab(star(52, 96, 14, 6.4), YELLOW, th=5); b.slab(CLOUD(48, 56, 1.38), BLUE, th=6); b.slab(CLOUD(47, 60, 1.10), PALE, th=6); b.slab(CLOUD(46, 64, .78), WHITE, th=6); return b


def home():
    b = Board(5, 13, .88); b.slab(box(16, 14, 29, 48), "#A8662E", th=9, wrap=BROWN); b.slab([(12, 104), (12, 50), (44, 20), (76, 50), (76, 104)], WHITE, th=30, wrap=RED, rib=True); b.slab([(2, 56), (44, 14), (86, 56), (79, 62), (44, 28), (9, 62)], RED, th=6, lift=3); b.slab(joined([(22, 104), (22, 80)], arc(32, 80, 10, 180, 360), [(42, 80), (42, 104)]), BLUE, th=3); b.slab(disc(38, 90, 1.8), YELLOW, th=1.4, thin=.1); b.slab(rr(50, 68, 69, 87, 1.5), YELLOW, th=2.6); [b.slab(ribbon(p, 2.4), WHITE, th=1, lift=.4, thin=.1) for p in ([(59.5, 69), (59.5, 86)], [(51, 77.5), (68, 77.5)])]; b.slab(disc(44, 49, 6), YELLOW, th=2.4); return b


def people():
    b = Board(9, 8, .9); bust(b, 74, 40, .92, VIOLET, "#F0B987", "#5A3520", ply=1, th=6); bust(b, 28, 46, .92, YELLOW, "#7C4A2C", BLACK, ply=1, th=6); bust(b, 52, 62, 1., TEAL, "#C98452", "#A8431C", ply=2, lift=4); return b


def plants():
    b = Board(4, 11, .9); g = "#3C9A4A"; b.slab(ribbon("M52 62C76 66 84 58 82 36", 15), g, ply=2, th=4.6); b.slab(ribbon("M52 52C30 56 20 46 22 26", 15), g, ply=2, th=4.6); b.slab(joined([(37, 82), (37, 22)], arc(52, 20, 15, 180, 360), [(67, 82)]), g, ply=2, th=4.6); b.slab(joined([(47, 82), (47, 18)], arc(52, 16, 5, 180, 360), [(57, 82)]), "#6CC25A", th=9, wrap="#4FA246"); [(b.slab(disc(x, y, 8), PINK, th=3.4, thin=.7), b.slab(disc(x, y, 3.2), YELLOW, th=1.6, thin=.2)) for x, y in ((51, 6), (22, 19))]
    b.roll((52, 106), (52, 80), 20, 27, ORANGE, flat=.24, sleeve=True, lift=3); b.roll((52, 84), (52, 75), 30, 30, ORANGE, rib=False, flat=.22, sleeve=True); return b


def sleep():
    b = Board(2, 6); b.string([(82, 22), (82, 62)], 1.7); b.slab(star(82, 70, 15, 7), WHITE, th=5); b.slab("M54 12C24 14 6 36 8 62C10 90 34 108 62 104C74 102 84 96 90 86C70 90 52 82 46 64C40 46 44 26 54 12Z", YELLOW, ply=2, th=6); b.slab(ribbon(arc(29, 58, 7, 10, 160), 3.4), BROWN, th=1.6, thin=.2)
    b.slab("M12 40C18 14 44 -2 88 14C72 14 62 20 58 32Z", NAVY, th=6, lift=4); b.slab(turned(rr(6, 30, 62, 42, 6), -14, (34, 36)), WHITE, th=6); b.slab(disc(87, 17, 8), WHITE, th=5); return b


def calm():
    b = Board(7, 6, .9); wav = lambda y, o, h=7: [(x, y + h * .5 * math.cos((x + o) * 2 * math.pi / 26)) for x in range(0, 105, 2)]; row = lambda y, o, c: b.slab(joined(wav(y, o), [(104, 108), (0, 108)]), c, th=6, lift=3); row(74, 0, NAVY); b.slab(ribbon([(50, 76), (50, 4)], 4), BROWN, th=4); b.slab([(54, 8), (54, 64), (92, 64)], WHITE, ply=1, th=6); b.slab([(46, 18), (46, 64), (18, 64)], ORANGE, th=6); b.slab("M12 70L96 70C92 86 84 94 74 94L32 94C22 92 16 84 12 70Z", RED, ply=2, th=5.4, lift=4); row(86, 7, BLUE); row(96, 0, PALE); return b


def sports():
    b = Board(0, 8); b.slab(box(46, 62, 58, 108), BROWN, th=5); b.slab(rr(6, 10, 98, 72, 6), WHITE, ply=2, th=5.4); b.slab(rr(8, 12, 96, 70, 5), BLUE, th=1.4, holes=[rr(15, 19, 89, 63, 2)], lift=.6); c = (52, 66); [b.string([(c[0] + x, 68 + 4 * (1 - abs(x) / 24)), (c[0] + x * .45 + o, 98)], 1.7) for x in (-22, -11, 0, 11, 22) for o in (-7, 7)]
    b.slab(np.concatenate([disc(*c, 27, 9)]), ORANGE, th=4.4, holes=[disc(*c, 20.5, 5)], lift=3); b.slab(disc(52, 32, 20), ORANGE, ply=2, th=5, creases=[arc(52, 32, 19, 0, 360) * [0, 1] + [52, 0], arc(52, 32, 19, 0, 360) * [1, 0] + [0, 32], arc(26, 32, 17, -50, 50), arc(78, 32, 17, 130, 230)]); return b


def work():
    b = Board(0, 6); q = lambda p: turned(p, -12, (30, 50)); b.slab(q(box(26, 24, 34, 72)), "#B0692F", th=4); b.slab(q([(10, 12), (42, 12), (50, 18), (50, 22), (42, 28), (10, 28)]), "#7E97B4", ply=2, th=5); h = lambda p: turned(p, 16, (76, 50)); b.slab(h([(70, 72), (66, 14), (76, 14), (88, 72)]), PALE, th=2.4); b.slab(h(joined([(66, 24), (66, 6)], arc(76, 12, 9, 240, 400), [(80, 24)])), RED, th=5)
    b.slab(rr(5, 56, 97, 106, 4), GREEN, th=15, wrap="#3F8A38", lift=4); b.slab(rr(2, 52, 100, 65, 3), YELLOW, th=6); [b.slab(rr(x, 60, x + 13, 74, 2), WHITE, th=3) for x in (20, 69)]; b.slab(star(51, 86, 13, 6), YELLOW, th=3); return b


def gifts():
    b = Board(0, 8); b.slab(rr(12, 50, 90, 106, 2), PINK, th=16, wrap="#D95F86"); b.slab(box(43, 50, 59, 106), YELLOW, th=1.8, lift=.6); b.slab(rr(5, 38, 97, 55, 3), PINK, th=18, wrap="#D95F86", lift=4); b.slab(box(43, 38, 59, 55), YELLOW, th=1.8, lift=.6)
    for s in (-1, 1): m = lambda d: [(51 + s * x, y) for x, y in path(d)]; b.slab(m("M0 34C10 8 40 0 46 14C48 28 24 36 0 34Z"), TEAL, th=7, holes=[m("M14 28C20 17 34 11 37 17C37 24 26 28 14 28Z")])
    b.slab(rr(42, 23, 60, 40, 5), TEAL, th=7, lift=3); return b


def tasks():
    b = Board(8, 8, .9); b.slab([polar((50, 58), 48 + 2.4 * math.cos(math.radians(a * 12)), a) for a in range(0, 360, 3)], TEAL, ply=2, th=6); b.slab(disc(50, 58, 38), YELLOW, th=3); b.slab([(24, 58), (33, 49), (45, 61), (70, 31), (80, 40), (46, 80)], WHITE, ply=2, th=5, lift=3); return b


def meetings():
    b = Board(7, 8, .9); b.string([(52, 2), (52, 20)], 2.2); b.slab("M42 18L62 18L76 38L28 38Z", YELLOW, ply=2, th=5); b.slab(disc(52, 41, 6), WHITE, th=4)
    for s, c in ((-1, RED), (1, BLUE)): m = lambda p: [(52 + s * x, y) for x, y in p]; [b.slab(m(ribbon(l, 6)), c, th=5) for l in ([(46, 82), (46, 106)], [(30, 82), (30, 106)])]; b.slab(m(ribbon([(48, 84), (48, 46)], 8)), c, th=6); b.slab(m(rr(24, 78, 52, 87, 2)), c, ply=2, th=4.4)
    b.slab(box(47, 70, 57, 102), BROWN, th=6); b.slab(rr(34, 100, 70, 107, 2), BROWN, ply=2, th=4); b.slab(rr(20, 60, 84, 71, 3), "#C4793A", ply=2, th=6, lift=3); return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("number", "crate", "bust", "draw", "CLOUD")}
JOBS = tuple(THINGS)


def draw(job, px, dark=0):
    b = THINGS[job](); y, x = np.nonzero(b.A > .1); room = min(x.min(), y.min(), N - 1 - x.max(), N - 1 - y.max()) / K
    if room < 1.5: raise ValueError(f"{job}: only {room:.1f} from the border")
    return b.picture(px)


STYLE = dict(name="Cardboard", has=JOBS, draw=draw, halo=.95)
