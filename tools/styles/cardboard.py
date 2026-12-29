"""Cardboard: things a child and a patient grown-up built from old boxes. Drawn with corrugated.py. Needs numpy and Pillow."""
from corrugated import *


def phone():
    b = Board(); t = lambda p: turned(path(p), -42, (54, 56)); b.string("M26 88C12 96 16 106 30 104C46 101 50 108 64 104C78 100 84 106 96 100", 2.2, "#F4E6C6")
    b.slab(t("M2 50C10 28 98 28 106 50L106 58C106 62 103 64 99 64L82 64C78 64 76 62 76 58L75 54C62 49 46 49 33 54L32 58C32 62 30 64 26 64L9 64C5 64 2 62 2 58Z"), RED, ply=2, th=6, ang=-50)
    for x in (17, 91): c = t([(x, 62)])[0]; b.slab(disc(*c, 16.5), NAVY, th=6, lift=3); [b.punch(*polar(c, 7.6, k * 60), 1.9) for k in range(6)]; b.punch(*c, 1.9)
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
    b.slab(joined([(12, 86), (12, 46)], arc(47, 46, 35, 180, 360), [(82, 46), (82, 86)]), RED, th=16, wrap="#C23226", lift=4); b.slab(joined([(17, 81), (17, 47)], arc(47, 47, 30, 180, 360), [(77, 47), (77, 81)]), RED, th=4.6); b.slab(rr(25, 60, 69, 67, 2), BLACK, th=1.2, lift=0, thin=.3)
    q = lambda p: turned(p, -9, (47, 48)); b.slab(q(box(29, 34, 66, 63.5)), WHITE, th=2.6, thin=.7, creases=[q([(29, 35), (47.5, 51), (66, 35)])]); b.slab(rr(22, 63.5, 72, 70, 2), "#C23226", th=3.4); b.slab(disc(47, 77.5, 3.6), YELLOW, th=3.4); return b


def photos():
    b = Board(); b.slab(box(16, 26, 92, 92), PALE, th=5); b.slab(disc(66, 44, 11), YELLOW, th=4); b.slab("M14 74C24 54 34 46 44 56C54 66 62 60 74 50C82 46 90 54 94 60L94 94L14 94Z", TEAL, th=4.6); b.slab("M14 84C30 66 48 72 60 80C70 84 84 74 94 76L94 96L14 96Z", GREEN, th=4.6)
    b.slab(rr(4, 14, 100, 104, 4), VIOLET, ply=2, th=5.4, holes=[box(19, 29, 85, 89)], lift=5); b.tape([(0, 28), (19, 10)], 10); b.tape([(86, 108), (104, 90)], 10, no=4); return b


def number(b, x, y, z, text, color):
    q = {"1": "M-9 -11L2 -19L8 -19L8 14L13 14L13 20L-9 20L-9 14L-1 14L-1 -9L-6 -5Z", "7": "M-12 -19L13 -19L13 -12L2 20L-7 20L4 -11L-12 -11Z"}[text]; b.slab(path(q) * z + (x, y), color, th=3.4, thin=.8)


def calendar():
    b = Board(0, 4); b.slab(rr(12, 12, 98, 70, 9), RED, ply=2, th=5); [b.slab(ribbon(arc(x, 14, 6.5, 0, 330), 3.4), YELLOW, th=2.4) for x in (35, 75)]; b.slab(rr(3, 90, 97, 106, 3), RED, th=16, wrap="#B92F23"); b.box(7, 45, 48, 90, 13, WHITE, "#E9DDC4"); b.box(51, 45, 92, 90, 13, WHITE, "#E9DDC4"); number(b, 27, 67, .92, "1", BLUE); number(b, 71, 67, .92, "7", BLUE); return b


def music():
    b = Board(2, 4); c = 50; R = 39; rim = lambda y, col: b.roll((c, y), (c, y - 8), R + 2, R + 2, col, flat=.30, rib=False, sleeve=True, lift=1.5)
    b.roll((c, 90), (c, 44), R, R, BLUE, flat=.30, hollow=False); q = [(c + R * math.sin(math.radians(a)), (84 if k % 2 else 52) + .30 * R * math.cos(math.radians(a))) for k, a in enumerate(range(-84, 85, 21))]; b.string(q, 2.6, "#FFF3D2"); rim(92, YELLOW); rim(50, YELLOW)
    b.slab(disc(c, 42, R + 2, (R + 2) * .30), WHITE, th=2.4, lift=0, ang=-8)
    for A, B in (((44, 45), (14, 13)), ((60, 47), (96, 18))): b.slab(ribbon([A, B], 5.6), ORANGE, th=4, lift=3); b.slab(disc(*A, 6.6), RED, ply=1, th=5, lift=2.5)
    return b


CLOUD = lambda x, y, z: np.concatenate([arc(x - 22 * z, y, 14 * z, 90, 250), arc(x - 6 * z, y - 13 * z, 17 * z, 190, 320), arc(x + 16 * z, y - 7 * z, 13 * z, 260, 370), arc(x + 27 * z, y + 3 * z, 11 * z, 290, 450)])


def weather():
    b = Board(3, 3); b.slab(gear(70, 40, 36, 10, 12, 6, .42), ORANGE, th=5); b.slab(disc(70, 40, 24), YELLOW, th=5)
    for k, x in enumerate((24, 47, 70)): y = (97, 103, 95)[k]; b.string([(x, 66), (x, y - 12)], 1.6); b.slab(path("M0 -14C5 -6 9 -1 9 4C9 10 5 13 0 13C-5 13 -9 10 -9 4C-9 -1 -5 -6 0 -14Z") * .92 + (x, y - 3), BLUE, th=4.6)
    b.slab(CLOUD(46, 66, 1.24), WHITE, ply=2, th=5.6, lift=4); b.slab(CLOUD(41, 69, .74), PALE, th=4.4); return b


def settings():
    b = Board(0, 6); a = (40, 64); c = (87, 27); b.slab(gear(*c, 23, 7, 7.5, 12), BLUE, th=6, holes=[disc(*c, 6.5)]); b.slab(disc(*c, 12), YELLOW, th=3.6, holes=[disc(*c, 5.4)])
    b.slab(gear(*a, 37, 8, 10, 4), ORANGE, ply=2, th=6, holes=[disc(*a, 9)], lift=4); b.slab(disc(*a, 20), RED, th=5, holes=[disc(*a, 8)]); return b


def coffee():
    b = Board(0, 6); [b.slab(ribbon(f"M{x} 32C{x - 11} 22 {x + 11} 14 {x} 2", 7.4), PALE, th=4) for x in (39, 63)]; b.roll((54, 100), (54, 42), 25, 33, "#FCDD9C", flat=.20, rib=False, hollow=False); b.roll((54, 88), (54, 58), 27.8, 32.4, RED, flat=.20, lift=1.2, sleeve=True); b.slab(rr(17, 37, 91, 47, 4), "#54301C", th=8, wrap="#54301C"); b.slab(rr(25, 28, 83, 38, 4), "#54301C", th=9, wrap="#54301C", lift=1); return b


def pets():
    b = Board(); b.string("M42 74C26 70 24 84 14 84C2 84 2 100 12 104", 2.2); [b.slab(ribbon([(x, 70), (x, 90)], 13), "#D9702A", th=5) for x in (40, 88)]; b.slab(ribbon("M86 52C98 48 102 36 98 26", 8, .25), ORANGE, th=5)
    b.slab("M36 48C54 44 78 44 90 50C96 58 96 70 92 80L78 80C74 73 56 73 50 80L34 80C30 68 30 56 36 48Z", ORANGE, ply=3, th=5); b.slab("M62 47C74 45 84 47 88 52C86 62 78 66 70 63C62 60 60 52 62 47Z", WHITE, th=2, lift=.8, thin=.8)
    [(b.slab(disc(x, 92, 13), BLUE, ply=2, th=4.6), b.slab(disc(x, 92, 5), YELLOW, th=3)) for x in (38, 83)]
    b.slab("M12 34C14 20 26 14 40 16C52 18 58 28 56 42C54 54 44 60 32 60L14 60C6 60 4 50 8 46C10 44 12 40 12 34Z", ORANGE, ply=2, th=5, lift=5); b.slab("M7 47C14 42 28 44 32 52C33 57 30 60 26 60L14 60C6 60 4 52 7 47Z", WHITE, th=3, thin=.8); b.slab(disc(9, 45, 5.4), BLACK, th=3.4, thin=.4); b.slab(disc(24, 33, 3.6), BLACK, th=2, thin=.2); b.slab("M42 17C54 18 62 32 58 50C54 56 46 52 44 44C42 34 38 24 42 17Z", BROWN, th=5); return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("number", "draw", "CLOUD")}
JOBS = tuple(THINGS)


def draw(job, px, dark=0):
    b = THINGS[job](); y, x = np.nonzero(b.A > .1); room = min(x.min(), y.min(), N - 1 - x.max(), N - 1 - y.max()) / K
    if room < 1.5: raise ValueError(f"{job}: only {room:.1f} from the border")
    return b.picture(px)


STYLE = dict(name="Cardboard", has=JOBS, draw=draw, halo=.95)
