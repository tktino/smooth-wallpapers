"""Blown Glass: things made at the flame, one deep color and clear glass in each, light coming through them. Drawn with furnace.py. Needs numpy and Pillow."""
from furnace import *
from scratched import ORDER


def ring(cx, cy, rx, ry, w): return disc(cx, cy, rx + w / 2, ry + w / 2), [disc(cx, cy, rx - w / 2, ry - w / 2)]


def phone(s):
    q = lambda p: (turned(p, -135, (59, 58)) - 59) * .92 + 59
    for x in (20, 98):
        p, h = ring(x, 84, 23, 6.5, 5); s.part(q(p), CLEAR, holes=[q(v) for v in h], much=2.4, shine=.5, cloud=(COBALT, lambda x_, y_: .25 + 0 * x_))
        s.part(q(f"M{x - 11} 50C{x - 13} 58 {x - 25} 64 {x - 25} 82C{x - 25} 93 {x + 25} 93 {x + 25} 82C{x + 25} 64 {x + 13} 58 {x + 11} 50C{x + 8} 42 {x - 8} 42 {x - 11} 50Z"), CLEAR, wall=4.4, much=1.2, cloud=(COBALT, lambda x_, y_, c=q([(x, 46)])[0]: .10 + 1.3 * np.exp(-((x_ - c[0]) ** 2 + (y_ - c[1]) ** 2) / 520)), bubbles=2, size=(.09, .30))
    s.part(q(drawn("M20 58C21 40 38 35 59 35C80 35 97 40 98 58", 17, 22, 19, 22, 17)), COBALT, wall=5., much=.85, bubbles=3, size=(.08, .55), at=(-.45, -.62))


def camera(s):
    s.part(rr(39, 10, 79, 42, 10), SMOKE, wall=4.2, much=1.1, uneven=.2, size=(.08, .3)); s.part(rr(14, 21, 32, 36, 6), CLEAR, much=1.4, uneven=.2, shine=.6)
    p, h = ring(56.5, 64, 23, 23, 3.4); s.part(p, SMOKE, holes=h, much=.8, shine=0, glow=.2, uneven=.15)                                # the back of the lens, seen through the body
    s.part(rr(2, 27, 116, 106, 21), SMOKE, wall=6.5, flat=22., much=lambda x, y: .58 + .50 * step(70, 112, y) + .20 * step(60, 10, y), bubbles=4, size=(.09, .30))
    p, h = ring(60, 68, 28, 28, 8); s.part(p, SMOKE, holes=h, much=1.25, size=(.08, .5)); s.part(disc(60, 68, 23), CLEAR, much=.5, size=(.10, .30), cloud=(SMOKE, lambda x, y: .34 * step(6, 23, np.hypot(x - 60, y - 68))), bubbles=1, bend=.35)


def coffee(s):
    for x, e in ((37, 1), (59, -1)): s.rod(f"M{x} 24C{x - 7 * e} 19 {x + 6 * e} 12 {x - e} 3", (5.4, 4.8, 1.8), CLEAR, much=2.6, shine=.6)
    s.rod("M74 50C100 38 119 50 112 70C107 84 90 88 70 84", (13, 10, 9, 9, 13), AMBER, much=.55, size=(.09, .7))
    s.part(joined(arc(48, 38, 41, 180, 360, 9.5), "M89 38C89 66 82 84 70 97L26 97C14 84 7 66 7 38"), AMBER, wall=3.8, much=lambda x, y: .80 + .60 * step(52, 100, y) - .30 * step(1.02, .95, np.hypot((x - 48) / 41, (y - 38) / 9.5)), bubbles=5, at=(-.55, -.45), size=(.10, .42))
    [s.thread(arc(48, 56 + 7 * i, 38.5 - 1.3 * i, 178, 2, 9), 1., .5) for i in range(1)]
    p, h = ring(48, 38, 39, 8.5, 4.6); s.part(p, AMBER, holes=h, much=.9, size=(.10, .8), glow=.6); s.part(disc(48, 103, 27, 9), AMBER, much=.75, size=(.10, .4))


def weather(s):
    c = (43, 44)
    for i, a in enumerate(range(0, 360, 45)): s.rod([polar(c, 21, a), polar(c, 42 if i % 2 else 45, a + 2)], (12, 7, 5, 2.4), AMBER, much=.8)
    s.part(disc(*c, 27), AMBER, wall=5., much=.85, bubbles=3)
    s.part("M34 113C16 113 7 102 8 89C9 77 20 69 32 72C35 53 50 45 65 48C77 50 85 58 87 68C104 64 117 75 116 91C115 105 105 113 91 113Z", CLEAR, wall=4.6, much=.9, cloud=(COBALT, lambda x, y: .75 * step(82, 116, y + 9 * cloudy(x, y, 22, 5))), bubbles=5, size=(.09, .26))


THINGS = {n: f for n, f in list(globals().items()) if n in ORDER and callable(f)}
JOBS = tuple(j for j in ORDER if j in THINGS)


def sheet(job): s = Glass(); THINGS[job](s); return s


def draw(job, px, dark=0):
    s = sheet(job); im = s.picture(px)
    if s.room < 1: raise ValueError(f"{job}: only {s.room:.1f} from the border")
    return im


STYLE = dict(name="Blown Glass", has=JOBS, draw=draw, halo=.95)
