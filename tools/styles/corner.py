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
        if shadow and axis != "y": s.cast(caps[0])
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


def video(s):
    s.block(0, 0, 50, 84, 12, 50, LILAC, BLUE, WHITE).on(front(), "M34 62L56 77L34 92Z", SUN, 1).on(front(), box(0, 50, 84, 11), WHITE, 1)
    for x in (4, 25, 46, 67): s.on(front(), f"M{x+6} 50H{x+15}L{x+9} 61H{x}Z", INK)
    s.push("M0 36L79 10L83 21L4 47Z", "y", 0, 12, WHITE, BLUE, CREAM, False)
    for q in (.06, .31, .56, .81): x, y = q * 79, 36 - q * 26; s.on(front(), f"M{x+4:.1f} {y-1.3:.1f}L{x+13:.1f} {y-4.3:.1f}L{x+13:.1f} {y+6.7:.1f}L{x+4:.1f} {y+9.7:.1f}Z", CORAL, .7)


def browser(s):
    s.block(0, 6, 24, 86, 12, 76, WHITE, BLUE, CREAM).on(front(6), box(0, 24, 86, 14), ROSE, 1)
    for x, c in ((8, CORAL), (17, SUN), (26, MINT)): s.on(front(6), disc(x, 31, 3), c, .7)
    s.on(front(6), box(37, 27.5, 42, 7, 3.5), WHITE, .8).on(front(6), box(8, 46, 30, 20), LILAC, 1).on(front(6), "M8 76H34M8 86H28", None, 1.2)
    s.push(disc(63, 73, 27), "y", -8, 2, "#8FD3FB", LILAC, WHITE).on(front(-8), "M44 54C54 50 62 56 58 64S46 66 44 74S38 72 37 68Z", MINT, .8).on(front(-8), "M66 47C76 48 86 56 89 66C82 72 74 70 72 64S64 56 66 47Z", MINT, .8).on(front(-8), "M56 84C64 78 74 82 72 90S62 99 58 98S50 90 56 84Z", MINT, .8)


def files(s):
    s.block(0, 0, 8, 58, 40, 92, CREAM, BLUE, WHITE).on(front(), box(5, 13, 48, 24), LILAC, 1).on(front(), box(5, 72, 48, 24), MINT, 1)
    for y in (22, 81): s.on(front(), box(20, y, 18, 6, 3), WHITE, 1)
    s.face(((5, -26, 57), (53, -26, 57), (53, 0, 57), (5, 0, 57)), "#8F79C9", False)
    for y, c, h in ((-7, MINT, 26), (-13, SUN, 30), (-19, WHITE, 27)): s.push(f"M9 60V{68-h-5}H24L27 {68-h}H49V60Z", "y", y - 1, y + 1, c, BLUE, WHITE, False)
    s.block(5, -28, 43, 48, .01, 25, ROSE, BLUE, WHITE, False).face(((53, -28, 32), (53, 0, 32), (53, 0, 57), (53, -28, 57)), BLUE, False).face(((5, -28, 32), (53, -28, 32), (53, -28, 57), (5, -28, 57)), ROSE, False).on(front(-28), box(20, 51, 18, 7, 3), WHITE, 1)


def notes(s):
    s.block(0, 0, 14, 66, 14, 86, SUN, BLUE, WHITE).on(front(), box(0, 14, 66, 13), CORAL, 1).on(front(), "M12 40H54M12 53H50M12 66H54M12 79H38", None, 1.3)
    s.on(right(66), "M4 27V100M9 27V100", None, .7)
    s.push("M34 92L74 34L85 42L45 100L32 105Z", "y", -14, -5, MINT, LILAC, WHITE, False).on(front(-14), "M74 34L85 42L80 49L69 41Z", CORAL, 1).on(front(-14), "M34 92L45 100L32 105Z", CREAM, 1)


def calculator(s):
    s.block(0, 0, 10, 66, 16, 90, LILAC, BLUE, WHITE).on(front(), box(8, 18, 50, 19), MINT, 1).on(front(), "M42 27H52", None, 1.6)
    for i in range(12): s.on(front(), box(8 + i % 3 * 18, 44 + i // 3 * 13.4, 14, 10), CORAL if i % 3 == 2 else SUN if i == 9 else WHITE, 1)


def games(s):
    s.push("M0 100V66L-10 62V56L10 50L16 26L4 18V4H44V100Z", "x", 0, 58, (BLUE, ROSE), None, CREAM)
    scr = lambda u, v: (u, 10 + 6 * (50 - v) / 24, 100 - v); des = lambda u, v: (u, -10 + 20 * v, 44 + 6 * v)
    s.on(scr, box(0, 26, 58, 24), LILAC, 1).on(scr, box(6, 29, 46, 18), INK).on(scr, "M12 43H18V38H24V43H46", None, 1, MINT).on(scr, disc(38, 34, 2.6), SUN)
    s.on(front(4), box(3, 6, 52, 10), SUN, 1).on(des, "M0 0H58V1H0Z", CREAM, 1).on(front(), box(16, 74, 26, 18), WHITE, 1).on(front(), "M29 79V87", None, 1.4)
    s.on(right(58), "M22 34L30 42L22 50L14 42Z", ROSE, 1).on(right(58), disc(22, 74, 9), MINT, 1)
    s.rule([([(14, -1, 47), (14, -2, 57)], False)], 1.6).push(disc(14, 40, 5), "y", -5, 1, CORAL, LILAC, WHITE, False)
    for x in (33, 45): s.push(disc(x, 0, 4.4), "z", 48, 52, (MINT if x == 33 else CORAL, LILAC), LILAC, None, False)


def contacts(s):
    s.block(0, 0, 8, 70, 18, 92, MINT, WHITE, WHITE).on(right(70), "M4 8V100M9 8V100M14 8V100", None, .6).on(front(), box(0, 8, 12, 92), "#7FDCC8", 1)
    s.on(front(), disc(42, 46, 21), WHITE, 1).on(front(), "M26 59C27 49 34 46 42 46S57 49 58 59C54 65 48 67 42 67S30 65 26 59Z", CORAL, 1).on(front(), disc(42, 39, 8), CREAM, 1).on(front(), box(25, 76, 34, 9), WHITE, 1)
    for v, c in ((66, "#8FD3FB"), (43, SUN), (20, CORAL)): s.block(70, 7, v, 9, 4, 17, c, LILAC, WHITE, False)


def wallet(s):
    s.block(10, 11, 20, 58, 2, 50, MINT, BLUE, WHITE, False).on(front(11), box(10, 27, 58, 7), "#7FDCC8", .8).block(16, 6, 30, 58, 2, 40, CORAL, BLUE, WHITE, False).on(front(6), box(22, 37, 11, 8), SUN, .8)
    s.block(0, 0, 42, 84, 18, 58, LILAC, BLUE, WHITE).on(front(), "M5 47H79M5 95H79", None, .7).block(58, -5, 60, 30, 5, 20, ROSE, BLUE, WHITE, False).on(front(-5), disc(68, 70, 4.4), SUN, 1)


def bank(s):
    s.block(0, 0, 91, 88, 44, 9, CREAM, BLUE, WHITE).block(5, 5, 84, 78, 36, 7, WHITE, BLUE, WHITE, False).block(12, 18, 42, 64, 20, 42, "#CDB7F3", BLUE, WHITE, False)
    for x in (13, 32, 51, 70): s.push(disc(x + 3, 12, 5.6), "z", 16, 58, (WHITE, WHITE), BLUE, None, False)
    s.block(4, 4, 34, 80, 38, 8, CREAM, BLUE, WHITE, False).push("M2 34L44 8L86 34Z", "y", 2, 44, ROSE, BLUE, CORAL, False).on(front(2), disc(44, 26, 5.6), SUN, 1)


def shopping(s):
    s.push("M18 46V28C18 14 46 14 46 28V46H40V29C40 21 24 21 24 29V46Z", "y", 24, 26, CORAL, LILAC, WHITE, False)
    s.push("M8 50V20C8 12 20 12 20 20V50Z", "y", 14, 22, SUN, "#F9A86B", CREAM, False).on(front(14), "M10 26L18 22M10 34L18 30", None, .9)
    s.push("M40 50C32 34 40 20 52 16C62 28 60 42 52 50Z", "y", 12, 18, MINT, LILAC, WHITE, False).on(front(12), "M47 48L51 24", None, .9)
    s.block(0, 0, 40, 64, 30, 60, ROSE, BLUE, WHITE).on(right(64), "M0 40L15 56L30 40M15 56V100", None, .9)
    s.on(front(), box(15, 58, 34, 26), WHITE, 1).on(front(), "M22 67H42M22 75H36", None, 1.2)
    s.push("M18 46V26C18 12 46 12 46 26V46H40V27C40 19 24 19 24 27V46Z", "y", -2, 0, CORAL, LILAC, WHITE, False)


def flights(s):
    k = lambda pts: "M" + "L".join(f"{f(48 + .74 * (x - 48) - .67 * (y - 54))} {f(50 + .67 * (x - 48) + .74 * (y - 54))}" for x, y in pts) + "Z"
    s.push(k([(48, 0), (53, 3), (56, 10), (57, 34), (100, 60), (100, 71), (57, 60), (55, 86), (70, 97), (70, 105), (48, 99), (26, 105), (26, 97), (41, 86), (39, 60), (-4, 71), (-4, 60), (39, 34), (40, 10), (43, 3)]), "y", 0, 12, WHITE, BLUE, MINT)
    s.on(front(), k([(57, 34), (100, 60), (100, 71), (57, 60)]), MINT, 1).on(front(), k([(39, 34), (-4, 60), (-4, 71), (39, 60)]), MINT, 1).on(front(), k([(55, 86), (70, 97), (70, 105), (48, 99), (26, 105), (26, 97), (41, 86)]), CORAL, 1).on(front(), k([(43.6, 11), (52.4, 11), (54, 19), (42, 19)]), LILAC, 1)


def travel(s):
    for x in (8, 58): s.block(x, 6, 94, 9, 12, 6, INK, INK, INK)
    s.push("M22 28V8C22 5 24 3 27 3H49C52 3 54 5 54 8V28H48V9H28V28Z", "y", 9, 15, LILAC, BLUE, WHITE, False)
    s.block(0, 0, 26, 76, 24, 68, MINT, BLUE, WHITE).on(front(), box(12, 26, 9, 68), CORAL, 1).on(front(), box(55, 26, 9, 68), CORAL, 1).on(top(74), box(12, 0, 9, 24), CORAL, 1).on(top(74), box(55, 0, 9, 24), CORAL, 1)
    s.on(front(), disc(38, 48, 10), SUN, 1).on(front(), "M30.6 53L37 42L45.4 53Z", CORAL, .8).on(right(76), "M12 32V88", None, .8)


def car(s):
    s.push("M0 86V66C0 62 3 60 7 60L22 56H92C97 56 100 60 100 65V86Z", "y", 0, 38, ROSE, CORAL, WHITE).on(front(), "M54 62V84M60 68H67", None, 1).on(right(100), box(4, 64, 8, 7), SUN, 1).on(right(100), box(26, 64, 8, 7), SUN, 1).on(right(100), box(13, 74, 12, 7), WHITE, .8).on(front(), box(0, 65, 7, 7), SUN, 1)
    s.push("M20 57L32 33C33 31 35 30 37 30H70C73 30 75 31 76 33L86 57Z", "y", 3, 34, LILAC, MINT, WHITE, False).on(front(3), "M28 54L38 36H52V54ZM56 36H69L78 54H56Z", "#C9F6FF", 1).on(front(), "M0 86H100", None, 1)
    for x in (22, 78): s.push(disc(x, 88, 12), "y", -3, 5, INK, INK, INK).on(front(-3), disc(x, 88, 6), WHITE, .6)


def train(s):
    s.rule([([(-6, -4, 0), (104, -4, 0)], False), ([(-6, 30, 0), (104, 30, 0)], False)], 1.4)
    for x in (12, 32, 68, 84): s.push(disc(x, 93, 7), "y", 0, 5, LILAC, INK, INK)
    s.block(0, 0, 44, 96, 30, 48, WHITE, CREAM, MINT).on(front(), box(0, 74, 96, 18), CORAL, 1)
    for x in (6, 24, 60, 78): s.on(front(), box(x, 51, 14, 16), MINT, 1)
    s.on(front(), box(41, 50, 15, 42), SUN, 1).on(front(), "M48.5 50V92", None, .9).on(right(96), box(4, 50, 22, 20), MINT, 1).on(right(96), box(0, 74, 30, 18), CORAL, 1).on(right(96), disc(6, 83, 3), SUN, .9).on(right(96), disc(24, 83, 3), SUN, .9)
    s.rule([([(34, 15, 57), (46, 15, 72), (58, 15, 57)], False), ([(36, 15, 72), (56, 15, 72)], False)], 1.5)


def fitness(s):
    hexa = lambda r: "M" + "L".join(f"{f(20 + r * math.sin(math.radians(a)))} {f(66 - r * math.cos(math.radians(a)))}" for a in range(0, 360, 45)) + "Z"
    q = lambda r: hexa(r)
    s.push(q(8), "x", -6, 4, (LILAC, SUN), None, WHITE, False).push(q(24), "x", 4, 14, (LILAC, MINT), None, WHITE).push(q(34), "x", 14, 26, (BLUE, ROSE), None, WHITE)
    s.push(q(8), "x", 26, 60, (LILAC, SUN), None, WHITE, False).push(q(34), "x", 60, 72, (BLUE, ROSE), None, WHITE).push(q(24), "x", 72, 82, (LILAC, MINT), None, WHITE).push(q(8), "x", 82, 92, (LILAC, SUN), None, WHITE, False).on(right(82), q(15), WHITE, .8).push(q(8), "x", 82, 92, (LILAC, SUN), None, WHITE, False)


def news(s):
    s.block(10, 9, 14, 72, 6, 86, ROSE, BLUE, WHITE)
    s.block(0, 0, 20, 72, 6, 80, WHITE, BLUE, CREAM).on(front(), box(7, 27, 58, 12), INK).on(front(), "M13 33H22M28 33H42M48 33H58", None, 1.6, WHITE).on(front(), box(7, 46, 28, 24), MINT, 1).on(front(), "M7 70L17 57L25 66L29 62L35 70Z", LILAC, .8).on(front(), "M42 49H64M42 58H64M42 67H60M7 79H64M7 89H50", None, 1.2)


def books(s):
    def book(x, y, z, w, d, h, c, c2): s.block(x, y, 100 - z - h, w, d, h, c, WHITE, c2).on(right(x + w), box(y, 100 - z - h, d, 2.6), c, .8).on(right(x + w), box(y, 97.4 - z, d, 2.6), c, .8).on(right(x + w), f"M{y+3} {100-z-h*.62}H{y+d}M{y+3} {100-z-h*.38}H{y+d}", None, .6).on(front(y), box(x + 8, 100 - z - h, 6, h), WHITE, .8)
    book(0, 0, 0, 76, 48, 19, CORAL, ROSE); book(6, 5, 19, 66, 42, 16, MINT, "#C8FBEF"); book(2, 3, 35, 62, 42, 18, LILAC, "#F0DDFD")
    s.push("M10 47V10C10 6 12 4 16 4H50V47Z", "y", 14, 26, SUN, WHITE, CREAM, False).on(front(14), box(20, 14, 22, 13), WHITE, 1).on(front(14), "M15 4V47", None, .9)


def recorder(s):
    s.block(12, 2, 92, 44, 26, 8, LILAC, BLUE, WHITE).block(30, 10, 74, 8, 8, 18, SUN, LILAC, WHITE, False)
    s.push("M6 40H13V50C13 72 55 72 55 50V40H62V50C62 82 6 82 6 50Z", "y", 9, 17, SUN, "#F9A86B", CREAM, False)
    s.push("M34 2C46 2 51 10 51 18V46C51 56 45 62 34 62S17 56 17 46V18C17 10 22 2 34 2Z", "y", 2, 24, ROSE, BLUE, WHITE, False).on(front(2), "M17 38H51V46C51 56 45 62 34 62S17 56 17 46Z", CORAL, 1).on(front(2), "M25 14H43M25 22H43M25 30H43", None, 1.3)


def podcasts(s):
    s.push("M6 62V46C6 8 78 8 78 46V62H69V46C69 20 15 20 15 46V62Z", "y", 9, 19, LILAC, BLUE, WHITE, False)
    s.push(box(0, 54, 19, 42, 6), "y", 0, 28, ROSE, CORAL, WHITE).push(box(65, 54, 19, 42, 6), "y", 0, 28, ROSE, CORAL, WHITE)
    s.push(box(19, 57, 8, 36, 4), "y", 2, 26, MINT, BLUE, WHITE, False).push(box(57, 57, 8, 36, 4), "y", 2, 26, MINT, BLUE, WHITE, False)
    s.on(front(), box(6, 64, 7, 22, 3.5), WHITE, 1).on(front(), box(71, 64, 7, 22, 3.5), WHITE, 1).on(right(84), disc(14, 75, 7), SUN, 1)


def radio(s):
    s.rule([([(70, 16, 60), (88, 16, 100)], False)], 3.6).rule([([(70, 16, 60), (88, 16, 100)], False)], 1.6, WHITE).push("M20 42V30H64V42H58V36H26V42Z", "y", 10, 18, LILAC, BLUE, WHITE, False)
    s.block(0, 0, 40, 90, 28, 60, MINT, BLUE, WHITE).on(front(), disc(27, 72, 20), WHITE, 1.1).on(front(), disc(27, 72, 12), ROSE, 1).on(front(), disc(27, 72, 4), INK)
    s.on(front(), box(54, 50, 29, 13), CREAM, 1).on(front(), "M60 54V59M66 54V59M78 54V59", None, .9).on(front(), "M72 50V63", None, 1.8, CORAL).on(front(), disc(61, 81, 6), CORAL, 1).on(front(), disc(77, 81, 6), SUN, 1)


def tv(s):
    s.rule([([(42, 14, 70), (26, 14, 98)], False), ([(42, 14, 70), (62, 14, 96)], False)], 1.8)
    for x in (8, 68): s.block(x, 4, 92, 8, 18, 8, CORAL, LILAC, WHITE)
    s.block(0, 0, 30, 86, 30, 62, CREAM, BLUE, WHITE, False).on(front(), box(7, 37, 54, 48, 7), LILAC, 1.1).on(front(), "M8.5 70C22 58 34 76 46 66S56 66 60 68V80C60 83 58 84 54 84H14C10 84 8.5 83 8.5 80Z", MINT, 1).on(front(), disc(44, 52, 6), SUN, 1)
    s.on(front(), disc(74, 46, 6), ROSE, 1).on(front(), disc(74, 62, 4.6), SUN, 1).on(front(), "M68 74H80M68 81H80", None, 1.1).on(right(86), "M6 44H24M6 53H24M6 62H24", None, .9)


def translate(s):
    s.block(30, 10, 48, 52, 46, 52, MINT, BLUE, WHITE)
    s.on(front(10), "M56 56L58 61M38 67H74M66 67C63 81 53 90 40 95M46 67C49 81 59 90 72 95", None, 2.6)
    s.block(0, 14, 0, 46, 40, 46, ROSE, LILAC, WHITE, False).on(front(14), "M11 40L23 8L35 40M15 29.5H31", None, 2.8)


def school(s):
    s.block(0, 0, 82, 78, 50, 18, CORAL, WHITE, ROSE).on(right(78), box(0, 82, 50, 2.6), CORAL, .8).on(right(78), box(0, 97.4, 50, 2.6), CORAL, .8).on(right(78), "M4 88H50M4 93H50", None, .6).on(front(), box(10, 82, 7, 18), SUN, .9)
    s.block(16, 8, 58, 44, 34, 24, LILAC, "#A98BE0", WHITE, False)
    s.block(-4, -14, 52, 82, 76, 6, "#A98BE0", BLUE, LILAC, False)
    s.on(top(48), disc(37, 24, 4), SUN, 1).rule([([(37, 24, 48), (74, -8, 48), (74, -15, 47), (74, -15, 26)], False)], 2.8).rule([([(37, 24, 48), (74, -8, 48), (74, -15, 47), (74, -15, 26)], False)], 1.2, SUN).push("M71 74H77L80 92H68Z", "y", -18, -13, SUN, "#F9A86B", CREAM, False)


def drawing(s):
    s.push("M12 60V22L18 8L24 22V60Z", "y", 20, 27, SUN, "#F9A86B", CREAM, False).on(front(20), "M12 22L18 8L24 22Z", CREAM, 1).on(front(20), "M16 13L18 8L20 13Z", INK)
    s.push("M34 60V26H30C28 12 38 8 40 -4C44 8 52 12 49 26H46V60Z", "y", 16, 23, LILAC, BLUE, WHITE, False).on(front(16), "M30 26C28 12 38 8 40 -4C44 8 52 12 49 26Z", CORAL, 1).on(front(16), box(33, 26, 14, 8), WHITE, 1)
    s.push("M4 60V16H12V60Z", "y", 8, 12, MINT, BLUE, WHITE, False).on(front(8), "M4 24H8M4 32H8M4 40H8", None, .9)
    s.face(((0, 0, 44), (54, 0, 44), (54, 36, 44), (0, 36, 44)), "#8F79C9", False).push("M18 60V24H26V60Z", "y", 4, 10, CORAL, LILAC, WHITE, False).on(front(4), "M18 24H26V32H18Z", WHITE, 1)
    s.block(0, 0, 56, 54, .01, 44, ROSE, BLUE, WHITE).face(((0, 0, 0), (54, 0, 0), (54, 0, 44), (0, 0, 44)), ROSE).face(((54, 0, 0), (54, 36, 0), (54, 36, 44), (54, 0, 44)), BLUE).on(front(), "M0 78C14 68 26 88 54 76V88C30 98 18 82 0 90Z", MINT, 1)
    s.block(60, -6, 84, 18, 20, 16, SUN, LILAC, WHITE)


def recipes(s):
    s.block(0, 0, 44, 74, 44, 56, CREAM, BLUE, WHITE).on(front(), box(0, 44, 74, 13), ROSE, 1)
    for x in (12, 25, 62): s.on(front(), disc(x, 50.5, 3.8), WHITE, 1)
    s.on(front(), box(10, 65, 54, 26), LILAC, 1).on(front(), "M14 61H60", None, 1.8).on(front(), "M20 86L34 70M30 86L44 70", None, 1.1, WHITE)
    s.push(disc(36, 22, 20), "z", 56, 78, (WHITE, MINT), BLUE, None, False).push(disc(36, 22, 22), "z", 78, 82, (WHITE, CORAL), LILAC, None, False).push(disc(36, 22, 5), "z", 82, 88, (SUN, SUN), "#F9A86B", None, False)
    for x in (10, 56): s.block(x, 18, 30, 7, 7, 4, CORAL, LILAC, WHITE, False)


def coffee(s):
    s.push(disc(36, 32, 42), "z", 0, 5, (WHITE, LILAC), BLUE, None)
    s.push("M56 44H70C82 44 82 80 70 80H56V72H68C73 72 73 52 68 52H56Z", "y", 28, 36, CORAL, LILAC, WHITE, False)
    s.push(disc(36, 32, 26), "z", 5, 58, (WHITE, ROSE), CORAL, None).on(top(58), disc(36, 32, 21), "#C99A7E", 1)
    s.rule([([(x + 3.4 * math.sin(t / 3), 32, 66 + t * 1.5) for t in range(0, 19)], False) for x in (28, 44)], 3.4).rule([([(x + 3.4 * math.sin(t / 3), 32, 66 + t * 1.5) for t in range(0, 19)], False) for x in (28, 44)], 1.5, LILAC)


def tickets(s):
    t = "H36A7 7 0 0 0 36 {0}"
    k = lambda x, y: f"M{x} {y}H{x+80}V{y+15}A8 8 0 0 0 {x+80} {y+31}V{y+46}H{x}V{y+31}A8 8 0 0 0 {x} {y+15}Z"
    s.push(k(10, 24), "y", 16, 21, MINT, BLUE, WHITE, False).on(front(16), "M68 24V70", None, 1)
    s.push(k(0, 54), "y", 0, 6, SUN, LILAC, WHITE).on(front(), "M58 58V64M58 69V75M58 80V86M58 91V97", None, 1.1).on(front(), "M32 62L36.4 71.6L47 73L39.2 80.2L41.2 91L32 85.6L22.8 91L24.8 80.2L17 73L27.6 71.6Z", CORAL, 1)


def flashlight(s):
    r = lambda q: disc(24, 74, q)
    s.push(r(13), "x", -8, 40, (LILAC, MINT), None, WHITE).on(front(11), "M4 66H18V72H4Z", CORAL, 1)
    s.push(r(15), "x", 40, 46, (LILAC, SUN), None, CREAM, False).push(r(24), "x", 46, 66, (WHITE, ROSE), None, WHITE).on(right(66), r(18), SUN, 1).on(right(66), r(8), WHITE, .8)


def compass(s):
    s.push(disc(44, 12, 9) + ring(44, 12, 4.6), "y", 5, 10, SUN, LILAC, WHITE, False).block(38, 2, 18, 12, 12, 10, SUN, LILAC, WHITE, False)
    s.push(disc(44, 62, 38), "y", 0, 18, ROSE, BLUE, CREAM).on(front(), disc(44, 62, 30), WHITE, 1.1).on(front(), "M44 35V41M44 83V89M17 62H23M65 62H71", None, 1.5)
    s.on(front(), "M62 44L49 67L39 57Z", CORAL, 1).on(front(), "M26 80L39 57L49 67Z", MINT, 1).on(front(), disc(44, 62, 3), WHITE, 1)


def scanner(s):
    s.push("M10 60V10H50L60 20V60Z", "y", 30, 33, WHITE, BLUE, CREAM, False).on(front(30), "M50 10V20H60Z", ROSE, 1).on(front(30), "M18 20H42M18 29H52M18 38H48", None, 1.2)
    s.block(0, 0, 60, 74, 46, 40, LILAC, BLUE, WHITE).on(top(40), box(4, 28, 62, 7), "#8F79C9", 1).on(top(40), box(8, 5, 34, 14), MINT, 1)
    s.on(front(), box(7, 74, 56, 9), INK).on(front(), disc(64, 67, 3), CORAL, .9).on(front(), disc(55, 67, 3), SUN, .9).face(((11, -20, 16), (59, -20, 16), (59, 0, 22), (11, 0, 22)), WHITE, False).rule([([(18, -13, 18.1), (46, -13, 18.1)], False)], 1.2).on(front(), "M7 74H63", None, 2, "#3FD9A0")


def passwords(s):
    s.push("M14 52V32C14 0 58 0 58 32V52H46V33C46 16 26 16 26 33V52Z", "y", 8, 20, LILAC, BLUE, WHITE, False)
    s.block(0, 0, 46, 72, 28, 54, SUN, "#F9A86B", CREAM).on(front(), disc(36, 67, 8.4), INK).on(front(), "M33 70H39L42 87H30Z", INK).on(right(72), "M0 56H28M0 90H28", None, .8)


def security(s):
    d = "M42 6C54 14 66 18 80 18C82 56 72 84 42 100C12 84 2 56 4 18C18 18 30 14 42 6Z"
    s.push(d, "y", 0, 16, MINT, BLUE, WHITE).on(front(), "M42 16C52 22 62 25 72 26C72 56 64 78 42 90Z", LILAC, 1).on(front(), "M42 16C32 22 22 25 12 26C12 56 20 78 42 90Z", WHITE, 1)
    s.on(front(), "M24 54L37 68L62 38", None, 5.2).on(front(), "M24 54L37 68L62 38", None, 3, CORAL)


def assistant(s):
    s.rule([([(32, 22, 74), (32, 22, 90)], False)], 2).push(disc(32, 8, 7), "y", 18, 26, CORAL, LILAC, WHITE, False)
    s.block(-8, 14, 44, 8, 16, 20, SUN, LILAC, WHITE, False).block(12, 8, 86, 40, 28, 14, ROSE, CORAL, WHITE)
    s.block(0, 0, 26, 64, 44, 58, MINT, BLUE, WHITE, False).on(front(), box(7, 36, 50, 34, 9), INK).on(front(), box(18, 45, 8, 12, 4), SUN).on(front(), box(38, 45, 8, 12, 4), SUN).on(front(), "M27 62C30 65 34 65 37 62", None, 1.3, WHITE).on(front(), "M22 78H42", None, 1.4)
    s.push(disc(22, 52, 9), "x", 64, 71, (SUN, SUN), None, WHITE, False)


def search(s):
    s.push("M58 66L68 57L98 87L87 98Z", "y", 2, 14, CORAL, LILAC, ROSE)
    s.push(disc(40, 42, 38) + ring(40, 42, 27), "y", 0, 16, LILAC, BLUE, WHITE).on(front(6), disc(40, 42, 27), "#C9F6FF", 1).on(front(6), "M22 58L52 22L60 30L32 64Z", WHITE).push(disc(40, 42, 38) + ring(40, 42, 27), "y", 0, .02, LILAC, BLUE, WHITE, False)


def downloads(s):
    s.face(((0, 0, 42), (72, 0, 42), (72, 44, 42), (0, 44, 42)), "#8F79C9", False).face(((0, 44, 42), (72, 44, 42), (72, 54, 58), (0, 54, 58)), WHITE, False)
    s.push("M26 0H46V28H62L36 58L10 28H26Z", "y", 16, 28, CORAL, LILAC, ROSE, False)
    s.face(((0, 0, 0), (72, 0, 0), (72, 0, 42), (0, 0, 42)), MINT).face(((72, 0, 0), (72, 44, 0), (72, 44, 42), (72, 0, 42)), BLUE).face(((72, 0, 42), (72, 44, 42), (88, 44, 32), (88, 0, 32)), WHITE, False).on(front(), box(26, 72, 20, 12), WHITE, 1).on(front(), "M31 78H41", None, 1.2)


def cloud(s):
    s.push("M20 74C8 74 0 66 0 55S8 38 19 37C22 24 32 16 45 16S68 25 70 38C83 37 92 45 92 56S83 74 72 74Z", "y", 6, 26, WHITE, BLUE, MINT, False)
    s.push("M46 40L70 66H56V100H36V66H22Z", "y", -4, 8, CORAL, LILAC, ROSE)


def people(s):
    for x, y, c, h in ((56, 20, MINT, CREAM), (4, 16, LILAC, CREAM), (28, 0, ROSE, WHITE)):
        s.push(f"M{x} 100V72C{x} 58 {x+8} 52 {x+20} 52S{x+40} 58 {x+40} 72V100Z", "y", y, y + 14, c, BLUE, WHITE).push(disc(x + 20, 36, 14), "y", y + 1, y + 13, h, LILAC, WHITE, False)
    s.on(front(), "M42 53L48 62L54 53", WHITE, 1)


def plants(s):
    s.block(6, 0, 62, 54, 40, 38, ROSE, BLUE, WHITE).block(2, -4, 58, 62, 48, 10, CORAL, LILAC, WHITE, False).on(top(42), box(8, 2, 50, 36), "#B98A86", 1)
    s.push("M22 58V22C22 6 44 6 44 22V58Z", "y", 14, 26, MINT, "#7FC9E8", WHITE, False)
    s.push("M22 46H14C5 46 2 41 2 34V27C2 20 12 20 12 27V33C12 36 13 36 16 36H22Z", "y", 16, 24, MINT, "#7FC9E8", WHITE, False).push("M44 38H52C61 38 64 33 64 26V16C64 9 54 9 54 16V24C54 27 53 28 50 28H44Z", "y", 16, 24, MINT, "#7FC9E8", WHITE, False)
    s.on(front(14), "M29 20V25M37 26V31M29 34V39M37 41V46", None, 1).push(petals(33, 8, 7, 1.8, 5), "y", 12, 16, CORAL, LILAC, ROSE, False)


def sleep(s):
    s.block(0, 66, 28, 62, 7, 72, LILAC, BLUE, WHITE).block(0, 0, 72, 62, 66, 18, WHITE, BLUE, WHITE)
    for x in (2, 54): s.block(x, 0, 90, 7, 7, 10, SUN, LILAC, WHITE)
    s.block(6, 46, 60, 22, 17, 12, WHITE, BLUE, CREAM, False).block(33, 46, 60, 22, 17, 12, WHITE, BLUE, CREAM, False)
    s.block(-1, -2, 64, 64, 46, 24, MINT, "#7FC9E8", MINT, False).on(top(36), box(-1, 36, 64, 8), WHITE, 1).on(front(-2), "M-1 80H63", None, .9)
    zed = lambda x, y, q: f"M{x} {y}H{x+22*q}V{y+7*q}L{x+10*q} {y+19*q}H{x+22*q}V{y+26*q}H{x}V{y+19*q}L{x+12*q} {y+7*q}H{x}Z"
    s.push(zed(24, -8, 1), "y", 58, 63, SUN, "#F9A86B", WHITE, False).push(zed(54, -34, 1.2), "y", 58, 63, CORAL, LILAC, ROSE, False)


def calm(s):
    s.push(egg(46, 26, 50, 30), "z", 0, 6, (MINT, "#7FDCC8"), BLUE, None)
    for d, y, c in (("M46 92C22 92 4 78 -2 52C22 52 38 66 46 92Z", 24, LILAC), ("M46 92C70 92 88 78 94 52C70 52 54 66 46 92Z", 24, LILAC), ("M46 92C26 82 16 58 22 30C42 42 50 64 46 92Z", 16, ROSE), ("M46 92C66 82 76 58 70 30C50 42 42 64 46 92Z", 16, ROSE), ("M46 92C28 70 30 40 46 16C62 40 64 70 46 92Z", 7, "#FFD0D6")): s.push(d, "y", y, y + 6, c, BLUE, WHITE, False)
    s.push("M34 92C34 78 40 74 46 74S58 78 58 92Z", "y", 2, 8, SUN, "#F9A86B", CREAM, False)


def sports(s):
    s.block(38, 22, 40, 8, 6, 60, LILAC, BLUE, WHITE).block(0, 14, 0, 84, 7, 56, WHITE, BLUE, CREAM, False).on(front(14), box(6, 6, 72, 44), None, 1).on(front(14), box(27, 18, 30, 24), ROSE, 1.1)
    hoop = [(42 + 15 * math.cos(t), -2 + 13 * math.sin(t), 57) for t in np.linspace(0, 2 * math.pi, 40)]
    s.on(front(-2), "M28 45H56L51 68H33Z", WHITE, 1).on(front(-2), "M37 45L42 68M47 45L42 68", None, .7)
    s.rule([(hoop, True)], 3.8).rule([(hoop, True)], 2, CORAL)
    s.push(disc(66, 80, 20), "y", -12, 2, SUN, "#F9A86B", WHITE).on(front(-12), "M66 60V100M46 80H86M52 65C60 72 60 88 52 95M80 65C72 72 72 88 80 95", None, 1)


def work(s):
    s.block(0, 34, 56, 5, 5, 44, LILAC, BLUE, WHITE).block(0, 0, 56, 5, 5, 44, LILAC, BLUE, WHITE).block(58, 2, 56, 28, 36, 44, ROSE, BLUE, WHITE).on(front(2), "M58 71H86M58 85H86M68 63.5H76M68 78H76M68 92H76", None, 1.1)
    s.block(-4, -4, 50, 94, 48, 6, CREAM, "#C9B6F2", WHITE)
    s.push("M22 47V14H64V47Z", "y", 24, 27, INK, BLUE, WHITE, False).on(front(24), box(25, 17, 36, 27), MINT, .8).on(front(24), "M31 24H46M31 31H54M31 38H42", None, 1.1)
    s.block(21, 3, 47.4, 44, 21, 2.6, LILAC, BLUE, WHITE, False).on(top(52.6), box(26, 11, 34, 10), "#C9B6F2", .8).on(top(52.6), box(37, 5, 12, 4), "#C9B6F2", .6)
    s.push(disc(78, 16, 7), "z", 50, 62, ("#C99A7E", CORAL), LILAC, None, False)


def gifts(s):
    s.block(4, 4, 50, 64, 52, 50, MINT, BLUE, WHITE).on(front(4), box(28, 50, 16, 50), CORAL, 1).on(right(68), box(22, 50, 16, 50), "#E87F9C", 1)
    s.block(0, 0, 36, 72, 60, 16, "#C8FBEF", LILAC, WHITE, False).on(front(), box(28, 36, 16, 16), CORAL, 1).on(right(72), box(22, 36, 16, 16), "#E87F9C", 1).on(top(64), box(28, 0, 16, 60), ROSE, 1).on(top(64), box(0, 22, 72, 16), ROSE, 1)
    s.push("M36 22C24 26 6 22 6 10C6 -2 22 -4 30 6C34 11 36 16 36 22ZM36 22C48 26 66 22 66 10C66 -2 50 -4 42 6C38 11 36 16 36 22Z", "y", 26, 34, CORAL, LILAC, ROSE, False).push(box(29, 12, 14, 13, 4), "y", 23, 37, ROSE, LILAC, WHITE, False)


def tasks(s):
    s.block(0, 0, 14, 70, 10, 86, LILAC, BLUE, WHITE).on(front(), box(7, 24, 56, 69), WHITE, 1)
    for v, c in ((38, MINT), (57, MINT), (76, ROSE)): s.on(front(), box(12, v - 7, 14, 14), WHITE if c == ROSE else c, 1).on(front(), f"M33 {v}H56", None, 1.4)
    s.on(front(), "M15.5 38L18.5 41.6L23 34.6M15.5 57L18.5 60.6L23 53.6", None, 1.3).push("M20 26V16H26C26 6 44 6 44 16H50V26Z", "y", -5, 4, SUN, "#F9A86B", CREAM, False)


def meetings(s):
    s.block(24, 4, 92, 42, 28, 8, LILAC, BLUE, WHITE).block(39, 14, 76, 12, 8, 16, LILAC, BLUE, WHITE, False).push(box(37, 6, 16, 12, 4), "y", 12, 20, CORAL, LILAC, WHITE, False).on(front(12), disc(45, 12, 3), INK)
    s.block(0, 10, 18, 90, 12, 60, CREAM, BLUE, WHITE, False).on(front(10), box(6, 24, 37, 47), MINT, 1).on(front(10), box(47, 24, 37, 47), ROSE, 1)
    for x, c, h in ((24.5, CORAL, WHITE), (65.5, LILAC, WHITE)): s.on(front(10), f"M{x-14} 71C{x-14} 57 {x-8} 52 {x} 52S{x+14} 57 {x+14} 71Z", c, 1).on(front(10), disc(x, 42, 8.4), h, 1)


DRAW = {j: globals()[j] for j in """phone messages mail camera photos maps calendar clock music weather settings store health food home pets video browser files notes calculator games contacts wallet bank shopping flights travel car train fitness
news books recorder podcasts radio tv translate school drawing recipes coffee tickets flashlight compass scanner passwords security assistant search downloads cloud people plants sleep calm sports work gifts tasks meetings""".split()}
FULL = 98


def draw(job, px, dark=False):
    s = Corner(108, .38); DRAW[job](s); b = s.done().getchannel("A").point(lambda v: 255 * (v > 20)).getbbox()
    size = .38 * (FULL - 1.8) / (max(b[2] - b[0], b[3] - b[1]) - 1.8); t = Corner(px, size, tuple(54 - ((b[i] + b[i + 2]) / 2 - 54) * size / .38 for i in (0, 1))); DRAW[job](t); return t.done()


STYLE = dict(name="Pastel Corner", halo=.95, has=tuple(DRAW), draw=draw)
