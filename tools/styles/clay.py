"""Modeling Clay: things kneaded at the kitchen table. Every part is a lump, a ball, a rolled string or a cut slab with a full round body. It is pressed onto what lies below, sinks in a little and leaves a crease.
Then one light falls on the whole. The skin keeps what the hand did: prints of a finger, dents of a thumb, pricks of a toothpick, lines of a fork."""
from molded import np, math, Image, lru_cache, trace, disc, egg, box, rot, pt, M, K, XS, YS, SUN, at, blur, lin, path, rough, edt, step, slope

WHITE, RED, ORANGE, YELLOW, GREEN, TEAL, BLUE, SKY, PURPLE, PINK, BROWN, TAN, DARK, GRAY, LIME = "#F6EEDD", "#DF3B2F", "#F2822A", "#F8C62C", "#58A93F", "#1FA294", "#2C6FC6", "#77C2EA", "#8656B4", "#F285A5", "#8B4F30", "#DDA365", "#37363F", "#98A3AE", "#A5CB45"
LAMP = np.array([-.50, -.62, .74]); LAMP = LAMP / np.linalg.norm(LAMP)


def lump(c, d, **k):
    """A field, kneaded round. top = how high at most (a slab has a low one)."""
    return dict(color=c, d=d, w=0, **k)


def roll(c, d, w, **k):
    return dict(color=c, d=d, w=w, **k)


def ball(c, r, *points, **k):
    return dict(color=c, d="".join(disc(x, y, r) for x, y in points), w=0, **k)


def grown(m):
    """The body over an outline as if blown up: for a disc it is half a ball. Solved from coarse to fine, so there is no ridge in it."""
    u = np.zeros((27, 27), np.float32)
    for s, n in ((32, 60), (16, 90), (8, 110), (4, 90), (2, 45)):
        t = M // s; a = m.reshape(t, s, t, s).mean((1, 3)); on = a > .5; h = (s / K) ** 2 / 4
        if u.shape[0] != t: u = np.asarray(Image.fromarray(u).resize((t, t), Image.BILINEAR))
        u = u * on
        for _ in range(n): p = np.pad(u, 1); u = ((p[2:, 1:-1] + p[:-2, 1:-1] + p[1:-1, 2:] + p[1:-1, :-2]) * .25 + h) * on
    return 2 * np.sqrt(np.maximum(np.asarray(Image.fromarray(u).resize((M, M), Image.BILINEAR)), 0))


def finger(A, z, x, y, r, a, g):
    """The print of a fingertip: a loop of fine ridges, strongest in the middle."""
    v = A @ np.array([x, y, 1]) / K; t = math.radians(a); X, Y = (XS - v[0]) / z, (YS - v[1]) / z; X, Y = X * math.cos(t) + Y * math.sin(t), Y * math.cos(t) - X * math.sin(t)
    q = np.hypot(X * 1.25, np.where(Y > 0, Y * .55, Y * 1.05)) + .5 * rough(g, 5) + .16 * rough(g, 1.8); fade = step(1.05, .55, np.hypot(X / (r * .78), Y / r)) * np.clip(.75 + .35 * rough(g, 2.2), 0, 1); return np.sin(q * 2 * math.pi / 1.28) * fade


def wobbled(m, g, z, much, wide):
    return at(m, XS + rough(g, wide * z) * much * z, YS + rough(g, wide * z) * much * z)


def bake(P, seed, size=95, fit=None):
    """Knead all parts one after the other. Gives picture, mask, shadow on the table."""
    g = np.random.default_rng(seed); q = []
    for p in P:
        if not p.get("within"): q.append(np.concatenate([np.array(t) for t, _ in trace(p["d"])]) + 0); q[-1] = np.concatenate([q[-1] - p["w"] / 2, q[-1] + p["w"] / 2])
    if fit: z, A = fit
    else: q = np.concatenate(q); lo, hi = q.min(0), q.max(0); z = size / max(hi - lo); mid = (lo + hi) / 2; A = np.array([[z * K, 0, (53.2 - mid[0] * z) * K], [0, z * K, (52.8 - mid[1] * z) * K], [0, 0, 1]])
    H = np.zeros((M, M), np.float32); C = np.full((M, M, 3), .5, np.float32); whole = np.zeros((M, M), np.float32); skin = np.zeros((M, M), np.float32)
    for p in P:
        w = p["w"]; m = path(p["d"], A, w)
        if p.get("hole"): m = m * (1 - path(p["hole"], A))
        if p.get("within"): m = m * path(p["within"], A)
        much = min(.55, .10 + .02 * (w or 20)) * p.get("loose", 1); m = wobbled(m, g, z, much, 7); m = wobbled(m, g, z, much * .3, 2.2); r = min(p.get("melt", 1.1), (w or 9) * .22) * z; m = np.clip((blur(m, r) - .5) * r * K * 1.0 + .5, 0, 1); on = m > .5
        if not on.any(): continue
        h = grown(m) / z * (.80 if w else .92); top = p.get("top", 15); h = h / (1 + (h / top) ** 3) ** (1 / 3); h = h * (1 + .05 * rough(g, 6)) + .16 * rough(g, 4) * step(0, 3, h)
        for x, y, a, b, deep in p.get("dent", ()): v = A @ np.array([x, y, 1]) / K; e = ((XS - v[0]) / a / z) ** 2 + ((YS - v[1]) / b / z) ** 2; h = h - deep * np.exp(-e ** 1.4) + deep * .22 * np.exp(-((np.sqrt(e) - 1.25) / .3) ** 2)
        for q in p.get("cut", ()): f = path(q[0], A, q[1]); h = h - q[2] * blur(f, .30 * z) + q[2] * .30 * np.clip(blur(f, 1.0 * z) - blur(f, .3 * z), 0, 1)       # clay stands up beside a cut
        for x, y, r in p.get("prick", ()): f = path(disc(x, y, r), A); h = h - r * 1.7 * blur(f, .25 * z) + r * .35 * np.clip(blur(f, 1.0 * z) - f, 0, 1)
        h = np.maximum(h, .25 * m); under = blur(H * on, 1.6 * z) / np.maximum(blur(on.astype(np.float32), 1.6 * z), .05); lies = step(.3, .7, float(((whole > .5) & on).sum() / on.sum())) if p.get("on") is None else p["on"]; new = under * lies - p.get("sink", .16) * h.max() * (under > .4) * lies + h + p.get("up", 0); see = m          # what lies half beside a thing is behind it, and is swallowed
        c = np.broadcast_to(lin(p["color"]), (M, M, 3)).copy()
        for q in p.get("mix", ()):                          # a second color kneaded in or smeared on, drawn out a little at its edge
            f = path(q[1], A, q[2] if len(q) > 2 else 0); f = wobbled(f, g, z, .9, 2.6); f = np.clip(blur(f, .55 * z) * (1 + .10 * rough(g, .7)), 0, 1)[..., None]; c = c * (1 - f) + lin(q[0]) * f
        t = rough(g, 7) * .055 + rough(g, 2.4) * .030; c = c * (1 + t)[..., None]
        s = np.zeros((M, M), np.float32)
        for x, y, r, a in p.get("print", ()): s = s + finger(A, z, x, y, r, a, g)
        H = np.where(see > .5, new, H); C = C * (1 - see[..., None]) + c * see[..., None]; skin = skin * (1 - see) + s * see; whole = np.maximum(whole, m)
    H = H * z; on = whole > .5; near = np.clip(blur(H, .28) , 0, None)
    bump = .135 * z * skin + .030 * z * rough(g, .5) + .016 * z * rough(g, .20) + .07 * z * rough(g, 2.2); s = slope(blur((near + bump) * 1., .16)) * K; s = s / (1 + np.linalg.norm(s, axis=-1, keepdims=True) * .10); n = np.concatenate([-s, np.ones((M, M, 1))], -1); n = n / np.linalg.norm(n, axis=-1, keepdims=True)
    # light: a window up on the left, the pale room, and what neighbors take away
    dark = np.zeros((M, M), np.float32); T = H.max()
    for i in range(1, 22): u = T * i / 22; dark = np.maximum(dark, step(.15, 2.2 + u * .10, at(H, XS + LAMP[0] / LAMP[2] * u, YS + LAMP[1] / LAMP[2] * u) - H - u))
    dark = blur(dark, .55 * z); room = 1.
    for r, k in ((.7, .34), (1.9, .30), (5, .17)): v = (blur(H, r * z) - H) / (r * z); room = room * (1 - np.clip(v, 0, 1.1) * k * 1.5) * (1 + np.clip(-v, 0, .5) * .10)
    e = np.clip(n @ LAMP, 0, 1); wrap = np.clip((n @ LAMP + .35) / 1.35, 0, 1); sun = (.55 * e + .45 * wrap) * (1 - .62 * dark); sky = .5 + .5 * (-n[..., 1] * .75 + n[..., 2] * .55)
    pic = C * ((.86 * sun + .36 * sky) * room)[..., None] * 1.06; pic = pic + (C ** 1.5) * ((1 - sun) * .13 * room)[..., None]                                    # a little light goes round inside
    pic = pic + C * np.array([.10, .055, .02]) * np.clip(n[..., 1:2] * .8 + n[..., :1] * .3, 0, 1) * room[..., None]
    half = LAMP + np.array([0, 0, 1.]); half = half / np.linalg.norm(half); f = np.clip(n @ half, 0, 1); shine = (.085 * f ** 9 + .15 * f ** 46 * (1 + .4 * rough(g, .35))) * (1 - .8 * dark) * room; pic = pic + shine[..., None] * np.array([1., .97, .92])
    table = np.zeros((M, M), np.float32)
    for i in range(0, 15): u = T * .8 * i / 15; table = np.maximum(table, step(.0, 1., at(H, XS + LAMP[0] / LAMP[2] * u * .8, YS + LAMP[1] / LAMP[2] * u * .8) - u) * (1 - .55 * i / 15))
    return np.clip(pic, 0, 1.2), whole, np.maximum(blur(table, 1.5 * z), blur(whole, 1.0 * z))


@lru_cache(4)
def made(job):
    pic, whole, a_ = bake(THINGS[job], sum(map(ord, job)) + 7); room = step(.4, 4, np.minimum.reduce([XS, YS, 108 - XS, 108 - YS])); f = a_ * .40 * room; alpha = whole + f * (1 - whole); out = np.clip(pic, 0, 1) ** (1 / 2.15) * (whole / np.maximum(alpha, 1e-3))[..., None]
    return Image.fromarray((np.concatenate([np.clip(out, 0, 1), alpha[..., None]], -1) * 255 + .5).astype(np.uint8))


def draw(job, px, dark=False):
    return made(job).resize((px, px), Image.LANCZOS)


_hex = lambda x, y, r, t=0: "M" + "L".join("{:.1f} {:.1f}".format(*pt(x, y, r, t + 60 * i)) for i in range(6)) + "Z"
_eye = lambda x, y, r=3.4: [ball(WHITE, r, (x, y)), ball(DARK, r * .55, (x + r * .15, y + r * .1), sink=.3)]
def _coil(c, x, y, X, Y, n, r, w):
    """A string curled round a stick: loop after loop, each on the one before."""
    u = np.array([X - x, Y - y]); l = np.hypot(*u); a = math.degrees(math.atan2(u[1], u[0])); return [roll(c, "M" + "L".join("{:.1f} {:.1f}".format(x + u[0] * (i + .5 + (t - .5) * 1.0) / n + r * math.cos(math.radians(a + 90 + 360 * t)), y + u[1] * (i + .5 + (t - .5) * 1.0) / n + r * math.sin(math.radians(a + 90 + 360 * t))) for t in np.linspace(0, 1, 25)), w, on=1, up=.5) for i in range(n)]


_hs = lambda d: rot(d, -9, 54, 40)
_nut = tuple(np.array(trace(rot("M54 11L55 11", 42, 54, 58))[0][0][0]))
THINGS = dict(
    phone=[*_coil(YELLOW, 24, 88, 84, 101, 6, 7, 5.6), roll(YELLOW, "M12 62C2 74 6 90 22 90", 6), roll(YELLOW, "M82 95C90 104 98 104 106 98", 6),
           *[q for a, b in ((_hs("M2 36C2 30 40 30 40 36L45 55C38 63 4 63 -3 55Z"), (21, 57)), (_hs("M68 36C68 30 106 30 106 36L111 55C104 63 70 63 63 55Z"), (87, 57))) for q in (lump(RED, a, top=17), lump("#565561", _hs(egg(*b, 23, 7.4)), top=5, on=1, up=1, prick=[(*np.array(trace(_hs(f"M{b[0] + x} {b[1] + y}L{b[0] + x + 1} {b[1] + y}"))[0][0][0]), 1.5) for x, y in ((-12, 0), (-4, 1), (4, 1), (12, 0))]))],
           roll(RED, _hs("M19 38C18 6 90 6 89 38"), 25, up=5, print=[(50, 12, 10, 80), (88, 20, 8, 20)], dent=[(66, 13, 8, 5, 1.6)])],
    messages=[roll(BROWN, "M10 92C34 96 70 88 104 92", 9, cut=[("M20 91L40 93M62 91L88 89", 1, 1)]), lump(BLUE, "M46 62C40 80 34 96 30 112C38 116 48 112 52 104C58 92 62 80 62 66Z", top=7, cut=[("M47 78L38 108M54 80L45 109", 1.2, 1.6)]),
              lump(RED, "M44 6C64 0 82 14 82 36C84 56 78 78 62 86C46 90 34 76 32 58C30 44 26 36 26 24C28 14 34 8 44 6Z", top=17, print=[(48, 66, 10, 20)]), lump(YELLOW, "M62 36C80 36 88 52 84 70C80 84 70 92 60 92C62 78 52 66 52 52C52 42 56 36 62 36Z", top=9, mix=[(GREEN, "M50 60H90V78H50Z"), (BLUE, "M50 74H90V100H50Z")], cut=[("M60 56C66 62 76 62 82 57M60 70C66 76 74 76 80 71", 1.3, 1.7)]),
              lump(WHITE, egg(41, 25, 12.5, 11), top=5), ball(DARK, 4.2, (42, 23)), ball(WHITE, 1.3, (40.8, 21.6), sink=.1), lump(DARK, "M32 18C18 16 10 26 14 40C20 42 26 40 32 36Z", top=8, cut=[("M31 30C25 29 20 31 16 35", 1, 1.6)]), lump(WHITE, rot(box(-4, 38, 32, 23, 2), -12, 12, 48), top=4, cut=[(rot("M-3 40L12 51L27 40", -12, 12, 48), 1.3, 1.5)]), ball(RED, 3, (13, 51), top=2), roll(TAN, "M52 88V95M62 87V94", 5)],
    camera=[roll(BROWN, "M12 40C-6 14 26 0 54 2S114 14 96 40", 5.5), lump(YELLOW, box(66, 18, 20, 14, 4), top=8), ball(RED, 7.5, (26, 27)), lump(TEAL, box(5, 28, 98, 70, 17), top=15, print=[(20, 80, 10, -20), (90, 50, 8, 60)], dent=[(90, 84, 7, 6, 1)]), lump(WHITE, "M5 52C30 49 80 55 103 51V72C80 76 30 70 5 73Z", top=2.4, sink=.05, cut=[("".join(f"M{x} 54L{x + 1} 71" for x in range(9, 102, 4)), 1.0, .9)]),
            ball(DARK, 27, (54, 63), top=9), roll(YELLOW, disc(54, 63, 22), 6.4), ball(SKY, 14, (54, 63), top=9, mix=[(BLUE, "M40 66C50 74 62 72 70 62V80H40Z")]), ball(WHITE, 3.4, (48.5, 57.5), top=2), lump(WHITE, box(80, 34, 15, 9, 3), top=3.4)],
    browser=[lump(LIME, "M4 84L-7 93L10 95Z", top=5), *[lump(LIME, d, top=11, cut=[(q, 1.2, 1.7)]) for d, q in (("M12 78H36L34 102C32 108 14 108 13 101Z", "M20 101V108M27 101V108"), ("M58 78H82L84 101C84 108 66 108 64 102Z", "M71 101V108M78 101V108"))], lump(LIME, "M76 84C80 66 84 40 98 38C111 37 116 50 112 60C107 70 100 70 96 84Z", top=14),
             lump(BLUE, "M0 80C-3 38 18 6 47 6S97 38 94 80C70 88 22 88 0 80Z", top=26, print=[(22, 66, 12, 20), (62, 74, 9, 70)]), lump(GREEN, "M14 30C22 16 38 8 48 13C54 20 46 26 43 32C42 42 30 42 26 50C17 52 9 42 14 30Z", top=3, on=1, sink=0), lump(GREEN, "M52 38C60 28 74 28 82 38C86 50 78 58 73 64C70 74 61 72 60 63C60 54 48 50 52 38Z", top=3, on=1, sink=0), lump(GREEN, "M28 62C34 56 42 60 40 68C36 75 26 72 28 62Z", top=2.6, on=1, sink=0),
             roll(YELLOW, "M-2 81C24 91 70 91 97 81", 10, on=0, up=8, cut=[("".join(f"M{x} 78L{x + 1} 93" for x in range(5, 94, 9)), 1.3, 1.7)]), *_eye(101, 51, 4.6), roll(DARK, "M104 63C108 64 111 61 112 58", 1.6, sink=.4)],
    mail=[lump(DARK, "M22 98C40 94 68 94 86 98V106C66 112 42 112 22 106Z", top=10), lump(RED, "M26 28H82C84 50 84 78 83 100C66 105 42 105 25 100C24 78 24 50 26 28Z", top=24, print=[(38, 86, 11, 10), (72, 66, 9, -30)]), lump(RED, "M18 26C18 10 36 0 54 0S90 10 90 26C80 34 28 34 18 26Z", top=17, dent=[(40, 13, 8, 5, 1)]), roll(RED, "M18 27C34 36 74 36 90 27", 8),
          lump(DARK, "M34 45C46 48 62 48 74 45V54C62 57 46 57 34 54Z", top=2.5), lump(WHITE, rot("M34 32H72V51H34Z", -7, 53, 42), top=4, sink=0, up=1, cut=[(rot("M35 33L53 45L71 33", -7, 53, 42), 1.2, 1.4)]), ball(YELLOW, 3.4, (53, 44), top=2), roll(RED, "M32 53C44 57 64 57 76 53", 4.6), lump(WHITE, "M40 68H68V84H40Z", top=3, cut=[("M45 73H63M45 78H58", 1.3, 1.2)]), ball(YELLOW, 2.8, (74, 78))],
    photos=[lump(PURPLE, "M10 8C38 4 74 6 98 9C102 36 100 72 99 98C74 102 36 101 9 99C6 72 7 36 10 8Z", top=10), lump(SKY, box(22, 21, 64, 66, 5), top=3, sink=.6, print=[(74, 34, 9, 30)]), lump(GREEN, "M22 72C40 64 66 66 86 72V82C86 86 84 87 81 87H27C24 87 22 86 22 82Z", top=4), lump(YELLOW, "M34 58C46 62 52 52 64 54C78 54 82 62 80 70C76 80 62 82 50 80C38 78 32 68 34 58Z", top=10), ball(YELLOW, 13, (46, 44), top=12), lump(ORANGE, "M36 42C28 42 25 46 26 50C30 53 36 52 39 50Z", top=5), ball(DARK, 2.5, (43, 41)), lump(ORANGE, "M56 62C64 58 74 62 74 67C70 73 60 73 56 69Z", top=4, sink=.05),
            *[ball(c, 6.2, on=0, up=8, *[q for i, q in enumerate([(12 + 16.8 * j, 13) for j in range(6)] + [(95, 30 + 16.4 * j) for j in range(5)] + [(78.6 - 16.6 * j, 95) for j in range(5)] + [(13, 79 - 16.4 * j) for j in range(4)]) if i % 2 == k]) for k, c in enumerate((YELLOW, PINK))]],
    calendar=[lump(WHITE, "M10 22C36 19 74 20 98 22C100 50 99 78 98 104C70 107 38 106 10 104C8 78 8 50 10 22Z", top=11), lump(WHITE, "M12 24H96V78L74 101H12Z", top=6, up=1, sink=.7, print=[(26, 86, 10, -20)]), lump(TAN, "M74 101L78 82L96 78Z", top=5, on=1, sink=0, up=.6), lump(RED, "M7 16C36 12 72 13 101 16C102 24 102 32 101 39C72 42 36 42 7 39C6 32 6 24 7 16Z", top=12, print=[(54, 27, 9, 80)]), *[roll(YELLOW, f"M{x} 27C{x - 8} 20 {x - 7} 4 {x} 4S{x + 8} 20 {x} 27", 5) for x in (30, 78)], roll(BLUE, "M36 54C46 52 60 53 70 52C62 64 54 78 50 94", 9.5)],
    music=[roll(DARK, "M22 16L7 25", 10), roll(YELLOW, "M18 19C30 8 39 14 39 28L43 80C45 106 74 108 77 82L82 54", 14, print=[(58, 98, 7, 60)]), lump(YELLOW, "M75 58C76 42 68 34 60 26C78 32 96 26 104 12C108 34 98 46 90 58C87 64 76 64 75 58Z", top=12, up=2), lump(ORANGE, "M61 26C78 31 95 25 104 13C103 32 74 42 61 26Z", top=4, on=1, sink=.1),
           roll(ORANGE, "M33 28L46 27M35 60L49 59M70 74L87 77", 5, on=1), roll(ORANGE, "M47 68L73 66", 5), *[ball(WHITE, 6, (x, y), on=1) for x, y in ((40.3, 37), (41.2, 48.5))], *[ball(RED, 5.6, (x, y), on=1) for x, y in ((80, 66), (75, 88), (50, 91), (43, 72))]],
    weather=[*[roll(c, f"M{54 - r} 84V{82}A{r} {r} 0 0 1 {54 + r} 82V84", 10.4) for c, r in ((RED, 47), (ORANGE, 38), (YELLOW, 29), (GREEN, 20), (BLUE, 11.2))], *[q for s_ in (-1, 1) for q in (ball(WHITE, 11, (54 + s_ * 52, 88)), ball(WHITE, 11, (54 + s_ * 18, 89)), ball(WHITE, 16, (54 + s_ * 35, 80), up=4, print=[(54 + s_ * 35, 79, 11, 40)]), ball(WHITE, 10.5, (54 + s_ * 44, 96), on=0, up=9), ball(WHITE, 10.5, (54 + s_ * 26, 97), on=0, up=11))]],
    settings=[lump(ORANGE, _hex(*_nut, 22, 12), hole=disc(*_nut, 9), top=13, dent=[(_nut[0] + 12, _nut[1] - 10, 5, 4, 1)]), roll(YELLOW, disc(*_nut, 11), 3.6, on=1, sink=.3), lump(BLUE, rot("M43 46C28 40 22 18 33 0L43 8V26L54 34L65 26V8L75 0C86 18 80 40 65 46L64 84C76 90 78 108 66 116C58 121 50 121 42 116C30 108 32 90 44 84Z", 42, 54, 58), hole=rot(disc(54, 101, 7.5), 42, 54, 58), top=13, up=2, print=[(50, 62, 9, 40), (24, 92, 7, 10)], cut=[(rot("M54 56V78", 42, 54, 58), 5, 2)])],
    pets=[roll(TAN, "M82 96C104 98 108 78 98 70", 11, mix=[(BROWN, "M96 68L106 74M97 88L108 90", 4), (DARK, disc(97, 68, 5))]), lump(TAN, "M34 48C22 66 18 88 24 104H86C92 88 86 64 74 48Z", top=20, print=[(78, 88, 9, 20)], mix=[(BROWN, "M22 76C30 74 34 78 36 82M22 88C30 86 34 90 36 94M88 74C80 74 76 78 74 82M90 86C82 86 78 90 76 94", 4)]), lump(WHITE, "M42 54C38 72 42 88 54 90S70 72 66 54Z", top=8, cut=[("M48 72L50 79M54 74V82M60 72L58 79", 1.2, 1.5)]),
          lump(TAN, "M22 30L24 0L46 12Z", top=8), lump(TAN, "M86 30L84 0L62 12Z", top=8), lump(PINK, "M27 22L28 6L41 13Z", top=2.5, on=1), lump(PINK, "M81 22L80 6L67 13Z", top=2.5, on=1), lump(TAN, "M20 32C20 14 36 8 54 8S88 14 88 32C88 52 72 60 54 60S20 52 20 32Z", top=18, up=7, mix=[(BROWN, "M54 8V24M44 9L46 22M64 9L62 22M20 34L32 36M22 44L33 43M88 34L76 36M86 44L75 43", 3.6)]), lump(WHITE, "M54 38C64 36 72 44 68 52C64 58 58 58 54 56C50 58 44 58 40 52C36 44 44 36 54 38Z", top=5.5, prick=[(45, 50, .8), (48, 53, .8), (63, 50, .8), (60, 53, .8)]),
          *[q for x in (39, 69) for q in (lump(GREEN, egg(x, 33, 6, 6.4), top=4), lump(DARK, egg(x, 33, 2.4, 5), top=2), ball(WHITE, 1.2, (x - 1.5, 30.5), sink=0))], lump(PINK, "M49 40H59L54 46Z", top=3), roll(DARK, "M54 46C53 51 48 52 46 50M54 46C55 51 60 52 62 50", 1.3, sink=.4), *[lump(WHITE, egg(x, 101, 11, 7), top=8, up=5, cut=[(f"M{x - 3} 100V108M{x + 3} 100V108", 1.1, 1.5)]) for x in (41, 67)]],
    wallet=[*[lump(PINK, f"M{x} 76H{x + 17}L{x + 15} 104C{x + 12} 108 {x + 5} 108 {x + 2} 104Z", top=10, mix=[("#C9577A", box(x - 2, 99, 22, 12))]) for x in (24, 66)], roll(PINK, "M8 52C-6 50 -4 36 4 40S4 54 -4 58", 5), lump(YELLOW, disc(52, 12, 17), top=5, cut=[(disc(52, 12, 11), 1.6, 1.6)]), lump(PINK, "M6 58C6 36 26 22 52 22C74 22 88 30 93 42C104 44 106 66 95 70C88 86 70 92 50 92C24 92 6 80 6 58Z", top=25, print=[(30, 60, 12, 20), (60, 80, 9, 70)]), roll(DARK, "M36 25C46 22 58 22 68 25", 4, sink=.6), lump("#E9698F", "M66 34C64 20 74 14 86 18C88 28 84 38 76 42Z", top=6), lump("#E9698F", egg(99, 57, 8.5, 12), top=7, prick=[(98, 52, 2), (98, 62, 2)]), *_eye(82, 48, 4.2), roll("#C9577A", "M80 68C84 72 88 72 91 69", 1.8, sink=.4)])
STYLE = dict(name="Modeling Clay", has=tuple(THINGS), draw=draw, halo=.95)
