"""Blown Glass: things made at the flame from thick clear glass, two colors flowing in each. Drawn with furnace.py. Needs numpy and Pillow."""
from furnace import *
from scratched import ORDER


def bent(line, r=5):
    """A line with its corners rounded."""
    p = path(line); out = [p[0]]
    for a, b, c in zip(p, p[1:], p[2:]): u, v = a - b, c - b; t = np.linspace(0, 1, 9)[:, None]; g, h = b + u / np.hypot(*u) * r, b + v / np.hypot(*v) * r; out += list((1 - t) ** 2 * g + 2 * t * (1 - t) * b + t * t * h)
    return np.array(out + [p[-1]])


def phone(s):
    q = lambda p: (turned(p, -135, (59, 55)) - 59) * .93 + 59; near = lambda c, r: lambda x, y: step(r + 5, r - 5, np.hypot(x - q([c])[0][0], y - q([c])[0][1]))
    f = [(swirl(*q([c])[0], 3, 16, .9, a), near(c, 27)) for c, a in (((21, 76), 0), ((97, 76), 60))]
    s.blow(q("M3 80C0 40 28 24 59 24C90 24 118 40 115 80C115 94 106 98 95 98C84 98 77 92 77 80C76 64 70 56 59 56C48 56 42 64 41 80C41 92 34 98 23 98C12 98 3 94 3 80Z"), COBALT, AQUA, lambda x, y, n: sum(g(x, y, n) * h(x, y) for g, h in f))


def messages(s):
    p = rr(36, 4, 116, 66, 22); s.blow(joined(p[:47], "M109 60C108 70 114 78 112 83C109 88 94 82 84 66", p[57:]), AMBER, RUBY, bands(-20, 24, .8, 9, 38))
    p = rr(2, 32, 88, 98, 24); s.blow(joined(p[:57], "M48 98C40 108 26 116 16 115C10 112 18 104 12 93", p[67:]), SEA, COBALT, half(6, 74, 5, 44)); [s.blow(disc(x, 63, 7), MILK, milk=True, bubbles=0) for x in (24, 45, 66)]


def mail(s):
    s.blow(rr(2, 18, 116, 100, 13), AQUA, COBALT, half(-9, 92, 3, 60), flat=9.)
    s.blow("M10 18L108 18C117 18 119 25 113 31L69 66C62 72 56 72 49 66L5 31C-1 25 1 18 10 18Z", COBALT, flat=9., bubbles=2, see=.2); s.blow(disc(59, 64, 15), RUBY, ROSE, swirl(59, 64, 3, 22), bubbles=2)


def camera(s):
    s.blow(rr(38, 12, 80, 44, 9), VIOLET); s.blow(rr(2, 26, 116, 104, 19), VIOLET, ROSE, bands(-12, 70, .55, 8, 60, -56), flat=13.); s.blow(disc(100, 41, 5.5), HONEY, bubbles=0)
    c = (58, 66); s.blow(disc(*c, 32), SMOKE, bubbles=0); s.blow(disc(*c, 24.5), AQUA, COBALT, swirl(*c, 4, 20), see=0)


def photos(s):
    s.blow(rr(3, 3, 115, 115, 24), AMBER, flat=9., bubbles=0); w = rr(15, 15, 103, 103, 15)
    s.blow(w, AQUA, EMERALD, spot("M0 88C16 78 30 46 42 43C54 44 62 72 72 73C80 72 92 62 120 84L120 120L0 120Z"), flat=12., see=0); s.blow(disc(78, 39, 11.5), HONEY, AMBER, swirl(78, 39, 3, 26), see=0, bubbles=0)


def calendar(s):
    s.blow(rr(4, 14, 114, 115, 17), RUBY, HONEY, lambda x, y, n: 1 - half(0, 44, 2.2, 38)(x, y, n), flat=9., bubbles=4); [s.pull([(x, 5), (x, 27)], 9.5, COBALT) for x in (34, 84)]
    s.pull(bent([(37, 62), (80, 62), (55, 103)], 11), 10, MILK, milk=True)


def music(s):
    s.blow("M47 86L47 12C47 4 58 4 60 12C62 20 70 22 78 27C96 37 102 51 92 70C90 75 84 73 85 68C88 52 74 46 57 43L57 86Z", RUBY, AMBER, bands(40, 20, .8, 6, 26)); s.blow(turned(disc(34, 89, 25, 20), -22, (34, 89)), RUBY, AMBER, swirl(34, 89, 3, 18))


def weather(s):
    c = (44, 46)
    for a in range(0, 360, 45): s.pull([polar(c, 24, a), polar(c, 41, a)], 11, AMBER, 7, see=0)
    s.blow(disc(*c, 29), HONEY, AMBER, swirl(*c, 4, 20)); s.blow("M34 113C16 113 7 102 8 89C9 77 20 69 32 72C35 53 50 45 65 48C77 50 85 58 87 68C104 64 117 75 116 91C115 105 105 113 91 113Z", AQUA, COBALT, half(-6, 92, 5, 42), see=.5)


def settings(s):
    c = (59, 59); g = gear(*c, 56, 8, 15, 22.5, .50); t = np.concatenate([np.linspace(g[i], g[(i + 1) % len(g)], 7)[:-1] for i in range(len(g))]); t = sum(np.roll(t, i, 0) for i in range(-2, 3)) / 5
    s.blow(t, EMERALD, HONEY, swirl(*c, 4, 12, .62, 10, 18), [disc(*c, 15)], flat=11.); s.blow(disc(*c, 21), HONEY, holes=[disc(*c, 12)], bubbles=0)


def browser(s):
    c = (57, 50); s.blow("M44 90C52 96 66 96 74 90L78 104L42 104Z", AMBER, bubbles=0); s.blow(rr(25, 102, 92, 115, 6.5), AMBER, bubbles=0); s.pull(arc(*c, 49, -64, 116), 6, AMBER, 6, ends=(5, 5))
    s.blow(disc(*c, 42), COBALT, LEAF, spot("M18 40C22 22 36 10 52 8C60 14 54 22 48 24C50 32 40 34 38 42C32 46 26 44 18 40Z", "M34 58C44 52 56 58 58 66C54 76 50 88 44 92C36 84 36 70 34 58Z", "M68 26C78 18 90 22 104 34L106 58C96 62 92 54 84 52C74 52 66 40 68 26Z", "M76 66C84 62 92 66 92 72C88 80 80 82 76 78Z"))


def coffee(s):
    [s.pull(f"M{x} 32C{x - 10} 24 {x + 10} 15 {x} 5", 5, MILK, 3, milk=True) for x in (38, 60)]
    s.pull("M82 54C106 46 116 58 110 72C105 84 90 88 78 86", 11, SEA, 9, ends=(8, 7)); s.blow("M8 42C8 38 12 36 18 36L80 36C86 36 90 38 90 42C91 74 78 101 49 101C20 101 7 74 8 42Z", SEA, HONEY, bands(0, 60, .72, 15, 22, -44, .5)); s.blow(rr(5, 34, 93, 44, 5), SEA, bubbles=0, see=.1); s.blow(rr(6, 101, 92, 113, 6), HONEY, bubbles=0)


def pets(s):
    s.pull("M82 100C104 106 116 88 108 72C102 60 92 66 97 75", 12, VIOLET, 8, ends=(0, 6)); s.blow("M52 40C78 40 92 78 92 97C92 109 86 114 74 114L30 114C18 114 12 109 12 97C12 78 26 40 52 40Z", VIOLET, ROSE, bands(-8, 23, .8, 10, 30)); [s.blow(turned(disc(x, 109, 13, 7.5), 0, (x, 109)), VIOLET, bubbles=0, see=.2) for x in (37, 67)]
    s.blow("M21 34C17 22 18 8 23 5C28 3 35 10 40 14C48 12 56 12 64 14C69 10 76 3 81 5C86 8 87 22 83 34C84 51 71 62 52 62C33 62 20 51 21 34Z", VIOLET, ROSE, spot("M52 60C40 60 36 52 44 46C49 42 55 42 60 46C68 52 64 60 52 60Z"), see=.1)
    [s.blow(disc(x, 35, 5.6), HONEY, bubbles=0, see=0) for x in (38, 66)]; [s.blow(disc(x, 35.4, 1.9, 4.2), SMOKE, bubbles=0, see=0, shine=0, drop=0) for x in (38, 66)]; s.blow("M48 45L56 45C57 47 54 50 52 50C50 50 47 47 48 45Z", SMOKE, bubbles=0, see=0, drop=.4)


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Glass(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Blown Glass", has=JOBS, draw=draw, halo=.95)
