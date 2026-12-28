"""Gray and Black: two solid parts per thing, of the same weight. Gray is the thing, black is the part that acts. Plump, very round corners, and a clean gap where the parts meet. At night black turns white and the gray turns dark."""
from four import *

g = lambda d, gap=3.6: ("g", F(d) if isinstance(d, str) else d, gap)
k = lambda d, gap=3.6: ("k", F(d) if isinstance(d, str) else d, gap)
x = lambda d: ("x", F(d) if isinstance(d, str) else d, 0)
l_ = lambda d, w: L(d, "a", w)
tilt = lambda a, *l, at=(54, 54), move=None, size=None: G([F(d) if isinstance(d, str) else d for d in l], turn=a, at=at, move=move, size=size)
FON = "M6 48C6 25 28 15 54 15S102 25 102 48V57C102 64 97 68 90 67L78 64C72 62 69 58 69 52V48C60 45 48 45 39 48V52C39 58 36 62 30 64L18 67C11 68 6 64 6 57Z"
CLOUDY = "M29 92C15 92 5 82 5 69S15 46 28 46C32 33 43 25 56 25C71 25 82 35 85 49C96 50 103 58 103 70S94 92 81 92Z"
HEARTY = "M54 99C24 80 5 61 5 38C5 21 17 10 32 10C42 10 50 15 54 23C58 15 66 10 76 10C91 10 103 21 103 38C103 61 84 80 54 99Z"
TWO = dict(
    phone=[g(tilt(-135, FON, at=(54, 44), move=(-9, 12))), k(l_("M66 11C84 13 95 24 97 42", 13)), k(l_("M64 34C70 35 73 38 74 44", 12))],
    messages=[g(rr(4, 6, 82, 62, 21)), g(l_("M20 60V78L36 64", 9), 0), k(rr(38, 42, 66, 48, 18), 4.4), k(l_("M90 80V98L74 86", 9), 0), x(disc(54, 66, 4.8)), x(disc(71, 66, 4.8)), x(disc(88, 66, 4.8))],
    mail=[g(rr(4, 16, 100, 78, 20)), k("M10 14H98C107 14 108 25 101 30L64 57C58 61 50 61 44 57L7 30C0 25 1 14 10 14Z", 4.6)],
    camera=[g(rr(4, 26, 100, 70, 20)), g("M30 32C33 14 37 11 45 11H63C71 11 75 14 78 32Z", 0), k(disc(54, 60, 23), 4.6), x(disc(46.5, 52.5, 5.4))],
    photos=[g(rr(5, 8, 98, 92, 24)), x(disc(72, 34, 9)), k("M5 78C18 58 28 47 36 47C46 47 54 66 60 72C66 64 71 60 77 60C86 60 95 70 103 82V80C103 95 95 100 80 100H28C13 100 5 95 5 80Z", 4.2)],
    maps=[g("M8 45C8 40 11 37 15 38L38 44L70 36L95 42C99 43 101 46 101 50V93C101 98 97 101 92 99L70 94L38 102L14 96C10 95 8 92 8 88Z"), k("M54 6C37 6 26 18 26 33C26 50 42 60 48 74C50 80 58 80 60 74C66 60 82 50 82 33C82 18 71 6 54 6Z", 4.6), x(disc(54, 33, 9.5))],
    calendar=[g("M6 46H102V78C102 94 95 101 80 101H28C13 101 6 94 6 78Z"), k("M6 45V36C6 22 14 15 28 15H80C94 15 102 22 102 36V45Z"), k(l_("M32 11V22M76 11V22", 12), 0), x(disc(34, 66, 6.4)), x(disc(54, 66, 6.4)), x(disc(74, 66, 6.4)), x(disc(34, 84, 6.4)), x(disc(54, 84, 6.4))],
    clock=[g(disc(54, 54, 48)), k(l_("M54 27V56L74 68", 13), 4)],
    music=[g("M33 27C33 19 36 16 43 14L88 5C95 4 99 7 99 14V74H84V40L48 47V84H33Z"), k(disc(29, 85, 20), 4), k(disc(80, 75, 20), 4)],
    weather=[k(disc(74, 34, 24)), g(tilt(0, CLOUDY, move=(-2, 9)), 4.6)],
    settings=[g(tilt(0, disc(54, 54, 39), l_("".join(f"M54 54L{f(54+42*math.sin(math.radians(a)))} {f(54-42*math.cos(math.radians(a)))}" for a in range(0, 360, 45)), 17))), k(disc(54, 54, 21), 5), x(disc(54, 54, 7))],
    store=[g("M15 52H93V84C93 96 87 102 76 102H32C21 102 15 96 15 84Z"), x("M42 108V84C42 70 66 70 66 84V108Z"), k("M22 8H86C92 8 95 11 97 16L105 38C107 58 80 60 72 48C66 60 42 60 36 48C28 60 1 58 3 38L11 16C13 11 16 8 22 8Z", 4.2)],
    health=[g(HEARTY), k(l_("M22 52H38L48 34L60 68L69 52H86", 11), 4)],
    food=[g(tilt(0, l_("M18 10V34C18 52 50 52 50 34V10M34 10V48", 10), l_("M34 50V94", 15))), k("M66 14C66 5 74 3 80 7C94 17 96 42 92 58C91 62 88 64 84 64V93C84 105 66 105 66 93Z")],
    home=[g("M17 54L54 26L91 54V84C91 95 85 101 74 101H34C23 101 17 95 17 84Z"), x("M43 108V82C43 68 65 68 65 82V108Z"), k(l_("M11 50L48 16.5C52 13 56 13 60 16.5L97 50", 17.5), 4)],
    pets=[g("M12 60H96C101 60 104 64 103 69L98 91C96 98 92 101 85 101H23C16 101 12 98 10 91L5 69C4 64 7 60 12 60Z"), k(tilt(-14, "M30 23H78V37H30Z", disc(27, 21, 11.5), disc(27, 39, 11.5), disc(81, 21, 11.5), disc(81, 39, 11.5), at=(54, 30), move=(0, -3.5)))])
TONES = (("#B3B5BA", "#0D0E12"), ("#474950", "#FFFFFF"))              # the thing and the part that acts, by day and at night


def parts(l, n, size=.94, r=1.5):
    """The two masks, soft at every corner."""
    u = n / 108; a, b = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for kind, d, gap in l:
        m = mask([G([d], size=size)], n)
        if kind == "x":
            a, b = a * (1 - m), b * (1 - m); continue
        free = 1 - (np.clip(around(m, gap * u), 0, 1) if gap else m); a, b = a * free, b * free
        if kind == "g":
            a = np.maximum(a, m)
        else:
            b = np.maximum(b, m)
    s = lambda m: np.clip((blur(m, r * u) - .5) * r * u * 2.2 + .5, 0, 1)
    return s(a), s(b)


def inked(l, tones, px, **q):
    n = 2 * px; a, b = parts(l, n, **q); t = (b / np.maximum(a + b, 1e-4))[..., None]
    return done(hx(tones[0]) * (1 - t) + hx(tones[1]) * t, np.maximum(a, b), px)


STYLE = dict(name="Gray and Black", halo=.95, has=tuple(TWO), draw=lambda job, px, dark: inked(TWO[job], TONES[bool(dark)], px))
