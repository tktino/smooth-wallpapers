"""Chubby: every thing is one fat soft shape in one flat cheerful color. Signs are holes, parts are kept apart by a gap. No outline, no second color."""
from four import *

A = lambda d: ("a", F(d))                       # adds
AL = lambda d, w: ("a", L(d, "a", w))
X = lambda d: ("x", F(d))                       # takes away
XL = lambda d, w=6.6: ("x", L(d, "a", w))
heart_ = lambda x, y, s: f"M{f(x)} {f(y+s)}C{f(x-1.5*s)} {f(y)} {f(x-1.25*s)} {f(y-s)} {f(x-.55*s)} {f(y-s)}C{f(x-.2*s)} {f(y-s)} {f(x)} {f(y-.75*s)} {f(x)} {f(y-.5*s)}C{f(x)} {f(y-.75*s)} {f(x+.2*s)} {f(y-s)} {f(x+.55*s)} {f(y-s)}C{f(x+1.25*s)} {f(y-s)} {f(x+1.5*s)} {f(y)} {f(x)} {f(y+s)}Z"
beans = [("a", G([F("M0 -13C7 -13 10 -5 10 2S6 13 0 13S-10 9 -10 2S-7 -13 0 -13Z")], turn=t, at=(0, 0), move=(x, y))) for x, y, t in ((16, 47, -24), (39, 22, -8), (69, 22, 8), (92, 47, 24))]

THINGS_ = dict(
    phone=("#12BF62", [("a", G([L("M22 52C22 24 86 24 86 52", "a", 25), F(rr(7, 40, 31, 27, 11)), F(rr(70, 40, 31, 27, 11))], turn=-135, at=(54, 46), move=(-5, 11))), AL("M68 8C86 10 98 22 100 40", 11), AL("M67 29C74 30 78 34 79 41", 10)]),
    messages=("#1E88FF", [A(rr(4, 8, 100, 74, 27)), A("M24 74H60C54 90 44 100 31 102C26 102 25 98 27 95C30 89 28 82 24 74Z"), X(disc(31, 45, 7)), X(disc(54, 45, 7)), X(disc(77, 45, 7))]),
    mail=("#FF8A1F", [A(rr(4, 18, 100, 74, 22)), XL("M4 30L43 58C50 63 58 63 65 58L104 30", 7), X(heart_(54, 78, 7))]),
    camera=("#7A4DFF", [A(rr(4, 24, 100, 70, 22)), A("M32 30C34 14 38 10 46 10H62C70 10 74 14 76 30Z"), X(disc(54, 59, 24)), A(disc(54, 59, 16.5)), X(disc(48, 53, 5)), X(disc(88, 40, 4.6))]),
    photos=("#FF3E9A", [("a", G([F(rr(28, 6, 72, 70, 18))], turn=10, at=(64, 40))), X(rr(-1, 19, 88, 86, 24)), A(rr(6, 26, 74, 72, 19)), X(disc(60, 46, 7.5)), X("M15 86C15 84 26 62 32 60C38 58 45 74 48 75C52 76 55 69 58 69C62 69 71 82 71 86C70 89 16 90 15 86Z")]),
    maps=("#F5423C", [A("M54 4C34 4 20 18 20 37C20 56 40 66 47 79C50 85 58 85 61 79C68 66 88 56 88 37C88 18 74 4 54 4Z"), X(disc(54, 37, 13)), AL("M27 80C10 86 14 98 54 98S98 86 81 80", 10)]),
    calendar=("#EF3E5B", [A(rr(6, 15, 96, 86, 24)), XL("M0 46H108", 6.4), XL("M32 6V25M76 6V25", 18.5), AL("M32 10V25M76 10V25", 10), *[X(disc(x, y, 5.6)) for x, y in ((31, 65), (54, 65), (77, 65), (31, 83), (54, 83))]]),
    clock=("#08AFC0", [A(disc(54, 60, 37)), AL("M26 90L18 99M82 90L90 99", 13), AL("M14 26L27 13M94 26L81 13", 19), XL("M4 46L46 7M104 46L62 7", 6), XL("M54 40V61L69 69", 8)]),
    music=("#C93BE8", [AL("M40 82V28L88 18V72", 15), A("M33 22C33 15 36 12 42 11L84 3C92 2 96 6 96 12V38L33 50Z"), A(disc(28, 84, 20)), A(disc(76, 74, 20)), XL("M46 33L84 25.5", 6.4)]),
    weather=("#FFA800", [A(disc(68, 38, 21)), AL("M68 7V8M91 15L90 16M100 38H99M45 15L46 16M91 61L90 60", 11), XL("M28 90C16 90 9 82 9 73S16 57 27 57C30 45 39 39 50 39C63 39 71 47 73 58C85 58 92 65 92 74S86 90 76 90Z", 15), A("M28 90C16 90 9 82 9 73S16 57 27 57C30 45 39 39 50 39C63 39 71 47 73 58C85 58 92 65 92 74S86 90 76 90Z"), AL("M28 90C16 90 9 82 9 73S16 57 27 57C30 45 39 39 50 39C63 39 71 47 73 58C85 58 92 65 92 74S86 90 76 90Z", 3)]),
    settings=("#5468FF", [A(disc(54, 54, 39)), AL("".join(f"M54 54L{f(54+43*math.sin(math.radians(a)))} {f(54-43*math.cos(math.radians(a)))}" for a in range(10, 360, 45)), 16), X(disc(54, 54, 19)), A(disc(54, 54, 9))]),
    store=("#7DB900", [A("M22 8H86C92 8 95 11 97 16L104 36C108 60 78 62 72 48C67 62 41 62 36 48C30 62 0 60 4 36L11 16C13 11 16 8 22 8Z"), A("M15 66C28 68 34 64 37 61C46 68 62 68 71 61C74 64 80 68 93 66V84C93 96 88 100 78 100H30C20 100 15 96 15 84Z"), X("M43 104V86C43 72 65 72 65 86V104Z"), XL("M39 8L36 34M69 8L72 34", 5.6)]),
    health=("#FF3355", [A("M54 100C24 82 4 62 4 38C4 20 17 8 32 8C42 8 50 13 54 21C58 13 66 8 76 8C91 8 104 20 104 38C104 62 84 82 54 100Z"), XL("M-4 52H30L42 35L57 69L66 52H112", 7.4)]),
    food=("#F2701D", [A("M6 40C6 16 28 4 54 4S102 16 102 40C102 44 99 46 95 46H13C9 46 6 44 6 40Z"), X("M31 29a5 4 0 1 1 0 .1zM51 20a5 4 0 1 1 0 .1zM70 30a5 4 0 1 1 0 .1z"), AL("M10 63C18 59 24 59 32 63S46 67 54 63S68 59 76 63S90 67 98 63", 9.5), A("M8 78H100C104 78 103 81 102 84C99 97 91 102 80 102H28C17 102 9 97 6 84C5 81 4 78 8 78Z")]),
    home=("#00B388", [A("M47 8C51 4 57 4 61 8L102 43C108 49 105 58 97 58H92V84C92 95 87 100 76 100H32C21 100 16 95 16 84V58H11C3 58 0 49 6 43Z"), A(rr(76, 10, 16, 32, 7)), X("M42 104V77C42 61 66 61 66 77V104Z")]),
    pets=("#A05A2C", [*beans, A("M54 46C68 46 74 58 82 66C94 78 88 98 71 97C64 97 60 94 54 94S44 97 37 97C20 98 14 78 26 66C34 58 40 46 54 46Z")]))


def soft(m, r):
    """The same shape with every corner, inside and outside, as round as if it were made of dough."""
    return np.clip((blur(m, r) - .5) * r * 2.2 + .5, 0, 1)


def chub(job, px, dark):
    n = 2 * px; color, l = THINGS_[job]; a = np.zeros((n, n), np.float32)
    for k, x in l:
        m = mask([G([x], size=.93)], n); a = np.maximum(a, m) if k == "a" else a * (1 - m)
    return done(np.ones((n, n, 3), np.float32) * hx(color), soft(a, 1.7 * n / 108), px)


STYLE = dict(name="Chubby", halo=.7, has=tuple(THINGS_), draw=chub)
