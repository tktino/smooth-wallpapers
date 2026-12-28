"""Pastel Corner: small things as boxes, all seen from the same corner. Thin dark violet outline, three flat sides, one hard shadow to the right.
x runs along the front, y into the depth, and drawings on a side are made as on paper: 100 is the ground, smaller numbers are higher."""
from pen import *
from drawing import fill, stroke, over, solid, picture
from bag import disc, egg, box, rgb

I = np.eye(3)
INK, CREAM, MINT, ROSE, LILAC, BLUE, WHITE, CORAL, SUN = "#2B1F52", "#FDE9BC", "#9CF0DB", "#FBB4BA", "#E0B8FB", "#B4C6FB", "#FFF9EC", "#F98B98", "#FFD777"
FLAT = lambda x, y, z: np.array([.80 * x + .52 * y, .26 * x - .30 * y - z])
VIEW = np.array([.52, -.80, .375]); VIEW = VIEW / np.linalg.norm(VIEW)
front = lambda y=0: lambda u, v: (u, y, 100 - v)
right = lambda x: lambda u, v: (x, u, 100 - v)
top = lambda z: lambda u, v: (u, v, z)


def dense(d, step=2.5):
    out = []
    for p, closed in trace(d):
        q = np.array(p + p[:1] if closed else p, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.unique(np.r_[l, np.arange(0, l[-1], step)])
        q = np.c_[np.interp(t, l, q[:, 0]), np.interp(t, l, q[:, 1])]; out.append((q[:-1] if closed else q, closed))
    return out


class Corner:
    def __init__(s, px, size=.6, move=(54, 54)):
        s.px, s.k, s.size, s.move = px, px / 108, size, move; s.all = np.zeros((px, px, 4), np.float32); s.dark = np.zeros((px, px), np.float32); s.w = 1.75 * s.k; s.shade = []

    def to(s, pts): return [list((FLAT(*p) * s.size + s.move) * s.k) for p in pts]

    def fill(s, polys, c): s.all = over(s.all, solid(fill([(s.to(p), True) for p in polys], I, s.px), rgb(c))); return s

    def rule(s, lines, w=1.0, c=INK): s.all = over(s.all, solid(stroke([(s.to(p), z) for p, z in lines], s.w * w, I, s.px), rgb(c))); return s

    def cast(s, pts):
        """The shadow of one face: to the right along the ground, never longer than a short step."""
        q = [(x + .75 * min(z, 19), y + .10 * min(z, 19), 0) for x, y, z in pts]; s.shade.append((s.to(q), True)); return s

    def on(s, plane, d, c=None, line=0, ink=INK):
        """A drawing on a side."""
        p = [([plane(*v) for v in q], z) for q, z in dense(d)]
        if c: s.fill([q for q, _ in p], c)
        if line: s.rule(p, line, ink)
        return s

    def face(s, pts, c, shadow=True):
        s.fill([pts], c); s.rule([(pts, True)]); shadow and s.cast(pts); return s

    def push(s, d, axis, a, b, near, side, up, shadow=True, line=1):
        """A shape drawn on a side and pushed through the space from a to b. near is its own face, side and up are what one sees of its depth."""
        n = {"y": 1, "x": 0, "z": 2}[axis]
        put = {"y": lambda u, v, t: (u, t, 100 - v), "x": lambda u, v, t: (t, u, 100 - v), "z": lambda u, v, t: (u, v, t)}[axis]
        close, far = (a, b) if axis == "y" else (b, a); quads, caps = [], []
        rows = [(np.array(q, float), z) for q, z in trace(d)]; rows = [(q[np.hypot(*(q - np.roll(q, -1, 0)).T) > .02], z) for q, z in rows]; big = max(rows, key=lambda r: np.ptp(r[0][:, 0]))[0]
        turn = lambda q: np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]); way = np.sign(turn(big))
        for q, _ in rows:
            m = len(q); N = []
            for i in range(m):
                e = q[(i + 1) % m] - q[i]; o = np.array([e[1], -e[0]]) * way; o = o / max(1e-9, np.hypot(*o)); N.append(np.array(put(o[0], o[1], 0)) - np.array(put(0, 0, 0)))
            for i in range(m):
                if N[i] @ VIEW <= 1e-6: continue
                p, r = q[i], q[(i + 1) % m]; f3 = [put(*p, close), put(*r, close), put(*r, far), put(*p, far)]
                hard = [e for e, j in (((0, 3), (i - 1) % m), ((1, 2), (i + 1) % m)) if N[i] @ N[j] < .8]
                c = (up if N[i][2] > .62 else side) if axis == "y" else (up if N[i][2] > .62 else near[1]) if axis == "x" else (side if N[i][0] > -N[i][1] else near[1])
                quads.append((np.mean(f3, 0) @ VIEW, f3, c, [[f3[a], f3[b]] for a, b in hard]))
            caps.append([put(*v, close) for v in q])
        cap = near if isinstance(near, str) else near[0]; quads.sort(key=lambda t: t[0])
        s.rule([(f3, True) for _, f3, _, _ in quads], 2)
        for _, f3, c, h in quads:
            s.rule([(f3, True)], .5, c).fill([f3], c); shadow and s.cast(f3)
            if h: s.rule([(e, False) for e in h])
        s.fill(caps, cap); s.rule([(c, True) for c in caps], line)
        if shadow: s.cast(caps[0])
        return s

    def block(s, x, y, v, w, d, h, near=CREAM, side=BLUE, up=WHITE, shadow=True):
        """A box; v is its upper edge."""
        return s.push(box(x, v, w, h), "y", y, y + d, near, side, up, shadow)

    def done(s):
        for q in s.shade: s.dark = np.maximum(s.dark, np.maximum(fill([q], I, s.px), stroke([q], .5 * s.k, I, s.px)))
        return picture(over(solid(s.dark, rgb(INK)), s.all))


def phone(s):
    slope = lambda u, v: (u, 46 - v, 8 + (46 - v) * .62)
    s.push("M0 100V92L46 63.5V100Z", "x", 0, 66, (BLUE, CREAM), None, CREAM)
    s.on(slope, box(30, 5, 29, 11, 1), MINT, 1)
    for i in range(9): s.on(slope, box(30 + i % 3 * 10.5, 21 + i // 3 * 7.6, 8, 5, 1), (ROSE, LILAC, WHITE)[i // 3], .8)
    at = lambda a, t: f"{f(a * .85 - t * .527)} {f(92 - a * .527 - t * .85)}"
    s.push("M" + "L".join(at(a, t) for a, t in ((-3, 1), (-5, 12), (0, 20), (8, 22), (46, 22), (54, 20), (59, 12), (57, 1), (42, 1), (40, 10), (14, 10), (12, 1))) + "Z", "x", 4, 22, (LILAC, CORAL), None, ROSE)


def messages(s):
    s.push("M36 10H88C92 10 95 13 95 17V48C95 52 92 55 88 55H82V67L68 55H36Z", "y", 22, 36, MINT, BLUE, WHITE, False)
    s.push("M6 32H66C70 32 72 35 72 38V76C72 80 70 82 66 82H32L14 100V82H6C2 82 0 80 0 76V38C0 35 2 32 6 32Z", "y", 0, 15, ROSE, BLUE, CREAM, False); s.shade.append((s.to([(12, -1, 0), (13, 15, 0), (30, 19, 0), (72, 19, 0), (60, 3, 0)]), True))
    for x in (18, 36, 54): s.on(front(), disc(x, 57, 5.6), WHITE, 1)


def mail(s):
    s.push("M0 100V46L39 14L78 46V100Z", "y", 14, 18, CORAL, BLUE, WHITE)
    s.block(8, 8, 26, 62, 4, 70, MINT, BLUE, WHITE, False).on(front(8), "M18 36H48M18 45H60", None, 1.4).on(front(8), disc(60, 35, 5), CORAL, 1)
    s.push("M0 46L39 74L78 46V100H0Z", "y", 0, 8, CREAM, BLUE, WHITE).on(front(), "M0 100L31 68.4M78 100L47 68.4", None, 1)


def camera(s):
    s.block(0, 0, 52, 80, 28, 48, LILAC, BLUE, WHITE).on(front(), box(0, 52, 80, 11), CREAM, 1).on(front(), box(63, 67, 11, 8), SUN, 1).on(top(48), egg(68, 13, 7, 7), CORAL, 1)
    s.block(19, 7, 39, 32, 14, 13, CREAM, BLUE, WHITE, False).on(front(7), box(28, 42.5, 14, 6), MINT, 1)
    s.push(disc(35, 79, 19), "y", -17, 0, ROSE, CORAL, WHITE, False).on(front(-17), disc(35, 79, 13), INK).on(front(-17), disc(35, 79, 10.6), MINT).on(front(-17), disc(31, 75, 3.4), "#FFFFFF")
    s.on(right(80), "M7 63V100M21 63V100M0 63H28", None, 1)


def photos(s):
    s.block(32, 26, 14, 62, 7, 86, ROSE, BLUE, WHITE).on(front(26), box(40, 22, 46, 60), LILAC, 1)
    s.block(0, 0, 38, 76, 8, 62, CREAM, BLUE, WHITE).on(front(), box(8, 46, 60, 46), MINT)
    s.on(front(), disc(24, 59, 7), SUN, 1).on(front(), "M8 92V84L28 68L40 78L54 62L68 76V92Z", LILAC, 1).on(front(), "M8 92V86C24 78 44 90 68 82V92Z", CORAL, 1).on(front(), box(8, 46, 60, 46), None, 1)


def maps(s):
    def zig(u, v): t = u / 24; i = min(3, int(t)); a, b = ((14, 0), (0, 14), (14, 0), (0, 14))[i]; return (u, a + (b - a) * (t - i), 100 - v)
    for i, c in enumerate((WHITE, CREAM, WHITE, CREAM)): s.face([zig(24 * i + a, v) for a, v in ((.001, 44), (23.99, 44), (23.99, 100), (.001, 100))], c)
    s.on(zig, "M0 82C12 74 20 88 34 84S52 66 66 74S84 92 96 84V100H0Z", BLUE, 1).on(zig, "M0 44H30C32 56 20 64 0 60Z", MINT, 1).on(zig, "M72 44H96V66C84 68 74 58 72 44Z", ROSE, 1)
    for i in range(4): s.rule([([zig(24 * i + a, v) for a, v in ((.001, 44), (23.99, 44), (23.99, 100), (.001, 100))], True)])
    s.push("M50 78C42 62 30 50 30 34A20 20 0 0 1 70 34C70 50 58 62 50 78Z", "y", -8, 3, CORAL, LILAC, WHITE, False).on(front(-8), disc(50, 34, 8), WHITE, 1)


def calendar(s):
    lean = lambda u, v: (u, (100 - v) * .3, 100 - v)
    s.push("M0 100L20.4 32L42 100Z", "x", 0, 82, (BLUE, CREAM), None, CREAM)
    s.on(lean, box(0, 32, 82, 17), CORAL, 1)
    for i in range(12): s.on(lean, box(7 + i % 4 * 18, 56 + i // 4 * 13.6, 13, 9.4), {6: SUN, 1: MINT, 8: MINT, 11: LILAC}.get(i, WHITE), 1)
    for x in (18, 41, 64): s.rule([([(x, 13, 60), (x, 12, 70), (x, 17, 78), (x, 24, 78), (x, 28, 70), (x, 27, 60)], False)], 2.6).rule([([(x, 13, 60), (x, 12, 70), (x, 17, 78), (x, 24, 78), (x, 28, 70), (x, 27, 60)], False)], .9, WHITE)


def clock(s):
    for x in (5, 55): s.block(x, 3, 92, 10, 20, 8, CORAL, LILAC, WHITE)
    s.block(0, 0, 30, 70, 26, 62, MINT, BLUE, WHITE).on(front(), disc(35, 61, 26), WHITE, 1.1)
    s.on(front(), "M35 40V44.6M35 77.4V82M14 61H18.6M51.4 61H56", None, 1.6).on(front(), "M35 61V47", None, 2.4).on(front(), "M35 61L46 68", None, 2.4, CORAL).on(front(), disc(35, 61, 2.8), INK)
    s.push("M31 30V16H39V30Z", "y", 10, 16, SUN, "#F9A86B", WHITE, False)
    for x in (3, 41): s.push(f"M{x} 30C{x} 10 {x+26} 10 {x+26} 30Z", "y", 4, 21, CORAL, LILAC, ROSE, False)


def music(s):
    s.block(0, 18, 22, 84, 20, 78, LILAC, BLUE, WHITE).on(front(18), box(0, 22, 84, 7), ROSE, 1).on(front(18), box(9, 70, 66, 22), "#C9A0F0", 1)
    s.push(box(25, 32, 34, 26), "y", 14, 16, WHITE, BLUE, WHITE, False).on(front(14), disc(36, 51, 3.4) + disc(48, 49, 3.4), INK).on(front(14), "M38.6 51V39L50.6 37V49", None, 1.3)
    for x in (0, 77): s.block(x, 0, 72, 7, 7, 28, ROSE, BLUE, WHITE)
    s.block(0, 0, 60, 84, 18, 12, ROSE, BLUE, "#FFFFFF", False)
    for i in range(1, 7): s.on(top(40), f"M{i*12} 0V15", None, .7)
    for i in (1, 2, 4, 5, 6): s.on(top(40), box(i * 12 - 3.4, 5.5, 6.8, 9.5), INK)


def weather(s):
    s.push(cog(70, 32, 34, 21, 11, .06, .92), "y", 20, 28, SUN, "#F9A86B", WHITE, False).on(front(20), disc(70, 32, 15), WHITE, 1)
    for x in (16, 42, 68): s.push(f"M{x} 78C{x+4} 85 {x+8} 88 {x+8} 93A8 8 0 0 1 {x-8} 93C{x-8} 88 {x-4} 85 {x} 78Z", "y", 5, 12, BLUE, LILAC, WHITE)
    s.push("M20 74C8 74 0 67 0 57S8 40 19 40C22 27 32 20 44 20S66 28 68 41C80 40 88 48 88 57S80 74 70 74Z", "y", 0, 18, WHITE, BLUE, MINT, False)


def settings(s):
    s.push(cog(72, 32, 27, 19, 8, .5, .68, 8) + ring(72, 32, 8), "y", 22, 33, MINT, BLUE, WHITE, False)
    s.push(cog(40, 60, 41, 30, 8, .48, .66) + ring(40, 60, 12), "y", 0, 17, ROSE, BLUE, CREAM).on(front(), disc(40, 60, 21) + ring(40, 60, 12), LILAC, 1)


def store(s):
    s.block(0, 0, 26, 80, 34, 74, CREAM, BLUE, WHITE).on(front(), box(48, 64, 22, 36), LILAC, 1).on(front(), disc(65, 83, 1.8), INK).on(front(), box(8, 64, 32, 22), MINT, 1).on(front(), "M24 64V86", None, 1)
    s.on(front(), box(22, 31, 36, 9), CORAL, 1).on(right(80), box(9, 58, 16, 20), MINT, 1).on(right(80), "M17 58V78", None, 1)
    s.push("M-15 62L0 44V62Z", "x", -3, 83, (LILAC, WHITE), None, WHITE, False)
    slope = lambda u, v: (u, -15 + 15 * v, 38 + 18 * v)
    for i in range(6):
        x = -3 + i * 14.34; c = CORAL if i % 2 == 0 else WHITE
        s.on(slope, f"M{f(x)} 0L{f(x+14.33)} 0L{f(x+14.33)} 1L{f(x)} 1Z", c, 1).on(front(-15), f"M{f(x)} 61.8H{f(x+14.33)}A7.17 7.17 0 0 1 {f(x)} 61.8Z", c, 1)


def health(s):
    s.block(0, 0, 44, 84, 28, 56, MINT, BLUE, WHITE).on(front(), "M0 60H84", None, 1).on(right(84), "M0 60H28", None, 1)
    s.on(front(), disc(42, 74, 20), WHITE, 1).on(front(), "M42 88C32 80 27 75 27 69C27 60 38 58 42 66C46 58 57 60 57 69C57 75 52 80 42 88Z", CORAL, 1)
    for x in (9, 66): s.on(front(), box(x, 55, 9, 10), SUN, 1)
    s.push("M22 44V31C22 27 24 25 28 25H56C60 25 62 27 62 31V44H54V33H30V44Z", "y", 10, 18, LILAC, BLUE, WHITE, False)


def food(s):
    lo, hi = ((8, 6, 0), (54, 6, 0), (54, 42, 0), (8, 42, 0)), ((0, 0, 54), (62, 0, 54), (62, 48, 54), (0, 48, 54))
    s.face(hi, LILAC, False)
    for a in (0, 12): s.push(f"M{34+a} 60L{60+a*1.5} -10L{67+a*1.5} -8L{42+a} 60Z", "y", 26, 30, CORAL, "#C98BE8", WHITE, False)
    for x, y, r in ((14, 34, 14), (34, 36, 17), (50, 30, 13), (12, 14, 13), (30, 12, 15), (49, 13, 13)):
        s.push(disc(x, 48, r), "y", y - 5, y + 1, SUN, SUN, SUN, False)
        for q in (.66, .33): s.on(front(y - 5), disc(x, 48, r * q), None, .9)
    s.face((lo[0], lo[1], hi[1], hi[0]), ROSE).face((lo[1], lo[2], hi[2], hi[1]), BLUE)
    mid = lambda u, v: (u, 6 * (v - 46) / 54, 100 - v)
    s.on(mid, disc(31, 73, 13), WHITE, 1).on(mid, disc(31, 73, 7.5), CORAL)


def home(s):
    s.block(10, 26, 18, 11, 10, 50, CORAL, LILAC, WHITE, False)
    s.push("M2 100V54L36 20L70 54V100Z", "y", 0, 44, CREAM, BLUE, WHITE)
    s.on(right(70), box(9, 66, 11, 15), MINT, 1).on(right(70), box(26, 66, 11, 15), MINT, 1).on(right(70), "M9 73.5H20M26 73.5H37", None, .9)
    s.on(front(), "M27 100V76A9 9 0 0 1 45 76V100Z", LILAC, 1).on(front(), disc(41, 87, 1.7), INK).on(front(), disc(36, 48, 7), MINT, 1).on(front(), box(9, 72, 11, 13), MINT, 1).on(front(), box(52, 72, 11, 13), MINT, 1)
    s.push("M-8 58L36 14L80 58L73 65L36 28L-1 65Z", "y", -6, 50, ROSE, BLUE, CORAL, False)


def pets(s):
    s.face(((0, 0, 40), (76, 0, 40), (76, 44, 40), (0, 44, 40)), "#8F79C9", False)
    for x, t in ((25, -5), (52, 5)):
        ear = lambda w, h: f"M{x-w} 34C{x-w+t} 22 {x-w+t} {h+8} {x+t} {h}C{x+w+t} {h+8} {x+w+t} 22 {x+w} 34Z"
        s.push(ear(9, -16), "y", 14, 23, WHITE, BLUE, CREAM, False).on(front(14), ear(4, -6), ROSE, .8)
    s.push("M9 78V48C9 34 20 25 38 25S67 34 67 48V78Z", "y", 10, 28, WHITE, BLUE, CREAM, False)
    s.on(front(10), disc(26, 43, 4) + disc(51, 43, 4), INK).on(front(10), disc(27.4, 41.6, 1.4) + disc(52.4, 41.6, 1.4), "#FFFFFF").on(front(10), "M34.5 47H42.5L38.5 51.5Z", CORAL, .7)
    s.on(front(10), disc(18, 50, 3.6) + disc(59, 50, 3.6), ROSE).on(front(10), "M38.5 51.5V55M34 55H43V60H34ZM38.5 55V60", WHITE, .8)
    s.face(((76, 0, 40), (76, 44, 40), (92, 44, 30), (92, 0, 30)), CREAM, False)
    s.block(0, 0, 60, 76, .01, 40, "#F7CE96", BLUE, WHITE).face(((76, 0, 0), (76, 44, 0), (76, 44, 40), (76, 0, 40)), BLUE).face(((76, 0, 40), (76, 44, 40), (92, 44, 27), (92, 0, 27)), CREAM, False)
    for x in (14, 50): s.on(front(-.5), box(x, 54, 14, 14, 7), WHITE, 1).on(front(-.5), f"M{x+5} 63V67M{x+9} 63V67", None, .8)
    s.on(front(), disc(39, 88, 5.6) + disc(31.5, 81, 2.9) + disc(39, 78.4, 2.9) + disc(46.5, 81, 2.9), CORAL)


DRAW = {j: globals()[j] for j in "phone messages mail camera photos maps calendar clock music weather settings store health food home pets".split()}
FULL = 98


def draw(job, px, dark=False):
    s = Corner(108, .4); DRAW[job](s); b = s.done().getchannel("A").point(lambda v: 255 * (v > 20)).getbbox()
    size = .4 * (FULL - 1.8) / (max(b[2] - b[0], b[3] - b[1]) - 1.8); t = Corner(px, size, tuple(54 - ((b[i] + b[i + 2]) / 2 - 54) * size / .4 for i in (0, 1))); DRAW[job](t); return t.done()


STYLE = dict(name="Pastel Corner", halo=.95, has=tuple(DRAW), draw=draw)
