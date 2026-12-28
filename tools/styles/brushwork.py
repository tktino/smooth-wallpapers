"""Blue Brushwork, on porcelain: thick white bodies under a clear glaze, painted with a loaded brush. Three depths of one blue and nothing else: a wash, the stroke, and the pool where the brush stopped.
A thing is a list of parts, from the back to the front:
  W(shape, how round)   a white body, with a height of its own and a shadow on what lies behind it
  D(shape, how round, lip) a body dipped in blue, with a lip of white left around it: the glaze is pale above and runs together at the foot
  S(points, width)      a stroke of the brush on the part before it: thin where it begins, full in the middle, with a pool at its end
  T(x, y, r)            a touch with the tip of the brush
  V(shape)              a field filled with wash, darker along its rim, where the water dried
  H(shape)              a hole through everything so far"""
from quiet import *
from quiet import BOARD, BOW1, BOW2, CAR, GUARD, LEAF1, LEAF2, MID, NIB, PAD, PAINT, PLANE, POT, PULL, SIDE1, SIDE2, BIGMOON, TICKET, HAT

W = lambda d, r=11: ("w", d, r)
D = lambda d, r=9, lip=1.7: ("d", d, r, lip)
Q = lambda d, w: D(L(d, "a", w), w * .62, 2.9)            # a loose blue line: a wide white lip, so that it stands on any ground
VL = lambda d, w, deep=2: V(L(d, "a", w), deep)
S = lambda p, w=7, b=.35: ("s", p, w, b)
T = lambda x, y, r=4: ("t", x, y, r)
V = lambda d, deep=0: ("v", d, deep)
H = lambda d: ("h", d)
WASH, FULL, POOL = hx("#8DB4EE"), hx("#2A5FD0"), hx("#0F2A86")
SIZE = .93


def shape(d, n, size=SIZE):
    return mask([G([F(d) if isinstance(d, str) else d], size=size)], n)


def far(m, r):
    """How far every dot inside m is from the outline, up to r dots: the lower hull of parabolas, first along the rows, then along the columns."""
    r = int(r); on = m > .5; g = np.where(on, np.float32(r + 1), 0)
    for k in range(1, r + 1):
        g = np.where(on & (~np.roll(on, k, 1) | ~np.roll(on, -k, 1)) & (g > k), np.float32(k), g)
    q = g * g; out = q.copy()
    for k in range(1, r + 1):
        out = np.minimum(out, np.minimum(np.roll(q, k, 0), np.roll(q, -k, 0)) + k * k)
    return np.sqrt(out) - (1 - m) * on


def body(m, r, big=1):
    """The height of a thick thing with a round edge of r dots, a little swollen in the middle."""
    d = np.clip(far(m, r) / r, 0, 1); h = r * np.sqrt(np.clip(1 - (1 - d) ** 2, 0, 1)); return blur(h, r * .16) + blur(m, r * 1.5) * r * .42 + blur(m, r * 3.2) * r * 1.3 * big


def light_on(h, m, n):
    """What the glaze does with the light of a room: soft shade, one window with a crossbar, a pale light from below."""
    gy, gx = np.gradient(h); z = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx * z, -gy * z
    soft = np.clip(.5 - .42 * nx - .62 * ny, 0, 1) * .5 + z * .5
    # the window: looked up by where the normal points, so that it bends over every edge
    s = lambda a, lo, hi, e: np.clip((a - lo) / e, 0, 1) * np.clip((hi - a) / e, 0, 1)
    win = s(nx, -.62, -.13, .05) * s(ny, -.80, -.17, .05); win = win * (1 - .85 * s(nx, -.36, -.31, .025)) * (1 - .85 * s(ny, -.47, -.41, .025))
    room = s(nx, -.80, -.07, .22) * s(ny, -.94, -.09, .22); low = s(ny, .52, .86, .16) * s(nx, -.2, .75, .2)
    return soft, z, blur(win, n / 330), blur(low, n / 200), blur(room, n / 60)


def path_of(p):
    """Points to a smooth line, evenly spaced."""
    p = np.array(p, float)
    if len(p) == 2: p = np.array([p[0], (p[0] + p[1]) / 2, p[1]])
    q = np.r_[[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]; t = np.linspace(0, 1, 40, endpoint=False)[:, None]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - 3 * c + d - a) * t ** 3))
    out = np.concatenate(out + [p[-1:]]); l = np.r_[0, np.cumsum(np.hypot(*np.diff(out, axis=0).T))]; k = max(8, int(l[-1] / .22)); t = np.linspace(0, l[-1], k)
    return np.c_[np.interp(t, l, out[:, 0]), np.interp(t, l, out[:, 1])], t / l[-1]


def stroke(p, w, thin, n, seed):
    """One stroke: how much of each dot it covers, and how much pigment lies there."""
    q, t = path_of(p); u = n / 108; q = (54 + (q - 54) * SIZE) * u; w = w * u * SIZE
    r = w / 2 * (thin + (1 - thin) * np.clip(t / .72, 0, 1) ** .8) * (1 + .16 * np.exp(-((t - .92) / .14) ** 2))
    a, dens = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32); lo = np.maximum((q.min(0) - w).astype(int), 0); hi = np.minimum((q.max(0) + w).astype(int) + 1, n)
    y, x = np.mgrid[lo[1]:hi[1], lo[0]:hi[0]].astype(np.float32); best = np.full(x.shape, 1e9, np.float32); along = np.zeros_like(best); side = np.zeros_like(best)
    for (cx, cy), rr_, tt in zip(q, r, t):
        d = np.hypot(x - cx, y - cy) / rr_; near = d < best; best = np.where(near, d, best); along = np.where(near, tt, along)
    e = np.clip((1 - best) * w / 2 / 1.4 + .5, 0, 1); z = (slice(lo[1], hi[1]), slice(lo[0], hi[0]))
    hair = noise(n, seed, n / 9, n / 150)[z] if abs(q[-1][0] - q[0][0]) > abs(q[-1][1] - q[0][1]) else noise(n, seed, n / 150, n / 9)[z]
    wet = along + .16 * best * best; pig = .30 + .20 * np.clip((best - .55) / .35, 0, 1) - .12 * np.exp(-(along / .2) ** 2) + .74 * np.clip((wet - .38) / .62, 0, 1) ** 1.7 + .16 * (hair - .5) * (1 - along)
    a[z] = e; dens[z] = pig; return a, dens


def blue(d):
    """Pigment to color: three flat depths with short, wet steps between them."""
    s = lambda a, b: (lambda v: v * v * (3 - 2 * v))(np.clip((d - a) / (b - a), 0, 1))[..., None]
    c = WASH + (FULL - WASH) * s(.24, .46); return c + (POOL - c) * s(.60, .96)


def paint(c, a, b):
    return c * (1 - a[..., None]) + b * a[..., None]


def fire(parts, n):
    u = n / 108; col, al = np.ones((n, n, 3), np.float32), np.zeros((n, n), np.float32); i = 0
    while i < len(parts):
        kind = parts[i][0]
        if kind == "h":
            al = al * (1 - shape(parts[i][1], n)); i += 1; continue
        _, d, r = parts[i][:3]; m = shape(d, n); inner = m
        if kind == "d": m = around(m, parts[i][3] * u)
        m = np.clip((blur(m, 1.5 * u) - .5) * 1.5 * u * 1.5 + .5, 0, 1); j = i + 1; own = []
        while j < len(parts) and parts[j][0] in "stv": own.append(parts[j]); j += 1
        h = body(m, r * u * SIZE); soft, z, win, low, room = light_on(h, m, n); edge = 1 - np.clip(h / (r * u), 0, 1)
        # the shadow on what lies behind, blue where the glaze ran together
        sh = np.clip(blur(np.roll(m, (round(1.8 * u), round(.7 * u)), (0, 1)), 2.6 * u), 0, 1) * .62; near = np.clip(blur(m, 1.1 * u) * 1.7, 0, 1) * .5; q = np.maximum(sh, near)[..., None]
        col = col * (1 - q) + col * hx("#5F83C6") * q
        if True:
            t = (np.clip((soft - .30) / .50, 0, 1) ** .9)[..., None]; base = hx("#93A9D2") * (1 - t) + hx("#F3F6FC") * t
        if kind == "d":
            y = np.mgrid[:n, :n][0] / n; on = m > .5; top, bot = y[on].min(), y[on].max(); run = np.clip((y - top) / (bot - top) + .22 * (noise(n, 11 + i, n / 7, n / 2) - .5), 0, 1); up = np.clip((np.roll(m, -round(3 * u), 0) - np.roll(m, round(3 * u), 0)), 0, 1)
            pig = .33 + .62 * run ** 1.7 + .30 * (noise(n, 40 + i, n / 3, n / 26) - .5) + .22 * (noise(n, 60 + i, n / 3, n / 3) - .5) - .34 * np.clip((edge - .45) / .5, 0, 1) * (1 - .8 * run) - .10 * blur(up, 1.2 * u)
            base = paint(base, np.clip(blur(inner, .25 * u), 0, 1), blue(pig) * (.74 + .34 * soft)[..., None])
        for k, o in enumerate(own):
            if o[0] == "s": a, pig = stroke(o[1], o[2], o[3], n, 31 * i + 7 * k + 1)
            elif o[0] == "t":
                y, x = np.mgrid[:n, :n]; cx, cy = ((54 + (v - 54) * SIZE) * u for v in o[1:3]); q = np.hypot((x - cx) * 1.04, y - cy) / (o[3] * u * SIZE); a = np.clip((1 - q) * o[3] * u / 1.4 + .5, 0, 1); pig = .52 + .2 * np.clip((q - .6) / .3, 0, 1) + .55 * np.clip(1 - np.hypot(x - cx - o[3] * u * .2, y - cy - o[3] * u * .3) / (o[3] * u * .75), 0, 1)
            else:
                a = shape(o[1], n); rim = 1 - np.clip(far(a, 3 * u) / (2.6 * u), 0, 1); y = np.mgrid[:n, :n][0] / n; on = a > .5; top, bot = (y[on].min(), y[on].max()) if on.any() else (0, 1)
                pig = (.06, .40, .66)[o[2]] + .42 * rim ** 1.5 + .22 * np.clip((y - top) / max(.01, bot - top), 0, 1) ** 2 + .24 * (noise(n, 5 + 7 * k, n / 5, n / 7) - .5)
            a = blur(a, .28 * u) * m; tone = blue(pig) if kind == "w" else np.ones(3, np.float32) * .97 * 1.0
            base = paint(base, a * (.97 if kind == "w" else 1), tone * (.80 + .24 * soft)[..., None])
        # clear glaze over all of it
        if kind == "w": base = base * (1 - (1 - hx("#B4C6E8")) * (room * .8)[..., None])
        gl = np.clip(win * .96 + low * (.30 if kind == "w" else .24), 0, 1); base = base + (1 - base) * gl[..., None]
        rim = np.clip((.50 - z) / .5, 0, 1)[..., None]; base = base * (1 - .55 * rim) + hx("#3A62B4") * .55 * rim
        col = paint(col, m, base); al = np.maximum(al, m); i = j
    return col, al


def bent(*p):
    """Points along straight lines, so that the brush turns sharply."""
    return [tuple(np.array(a) + (np.array(b) - a) * t) for a, b in zip(p, p[1:]) for t in (0, .2, .5, .8)] + [p[-1]]


C_ = lambda x, y, r: disc(x, y, r)
def arc_(x, y, r, a, b, k=7):
    return [(x + r * math.sin(math.radians(a + (b - a) * i / (k - 1))), y - r * math.cos(math.radians(a + (b - a) * i / (k - 1)))) for i in range(k)]


CLOUD_ = "M29 96C13 96 3 86 3 73S13 51 27 51C31 35 42 26 57 26C74 26 85 37 88 53C98 54 105 62 105 74S96 96 83 96Z"
HEART_ = "M54 101C24 82 4 62 4 38C4 20 17 8 32 8C42 8 50 13 54 21C58 13 66 8 76 8C91 8 104 20 104 38C104 62 84 82 54 101Z"
HOUSE = "M14 48L54 14L94 48V90C94 98 90 102 82 102H26C18 102 14 98 14 90Z"
ROOF_ = "M48 6C52 3 56 3 60 6L103 41C108 46 105 56 97 54L54 22L11 54C3 56 0 46 5 41Z"
EAR = lambda t: G([L("M22 52C22 24 86 24 86 52", "a", 23), F(rr(6, 41, 32, 27, 11)), F(rr(70, 41, 32, 27, 11))], turn=-135, at=(54, 46), move=(-3, 10))

def rot_(p, a, at=(54, 54), k=1):
    """A point turned as tilt() turns a shape."""
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return at[0] + ((p[0] - at[0]) * c - (p[1] - at[1]) * s) * k, at[1] + ((p[0] - at[0]) * s + (p[1] - at[1]) * c) * k


SKULL_ = "M22 52H86V80C86 101 22 101 22 80Z"
BUST_ = "M-25 14C-25 -14 25 -14 25 14C25 19 22 21 17 21H-17C-22 21 -25 19 -25 14Z"
def star_(x, y, r, s):
    """A star with soft points."""
    return star5(x, y, r, s)


THINGS_ = dict(
    phone=[W(L("M17 40C20 66 42 88 69 92", "a", 23), 10), S([(23, 55), (33, 71), (49, 82)], 7), D(G([F(rr(-14, -17, 28, 34, 10))], turn=-9, at=(0, 0), move=(19, 32)), 8), D(G([F(rr(-17, -14, 34, 28, 10))], turn=9, at=(0, 0), move=(76, 90)), 8), Q("M61 9C83 11 96 23 98 44", 10), Q("M60 31C70 32 75 37 76 46", 9.5)],
    messages=[D("M58 40H94C102 40 106 45 106 53V80C106 88 102 92 95 92L98 104C98 107 95 108 92 106L76 92H58C50 92 46 88 46 80V53C46 45 50 40 58 40Z", 9), W("M18 5H74C84 5 90 11 90 21V51C90 61 84 67 74 67H42L22 84C18 87 15 86 15 81L16 67C7 66 2 60 2 51V21C2 11 8 5 18 5Z", 10), T(25, 37, 6.4), T(46, 37, 6.4), T(67, 37, 6.4)],
    mail=[W(rr(3, 19, 102, 74, 13), 9), S([(12, 84), (24, 72), (38, 61)], 6), S([(96, 84), (84, 72), (70, 61)], 6), D("M12 17H96C103 17 106 24 101 29L62 62C57 66 51 66 46 62L7 29C2 24 5 17 12 17Z", 8), T(54, 40, 6)],
    camera=[W("M34 24L40 13C42 10 44 9 47 9H63C66 9 68 10 70 13L76 24H92C101 24 105 29 105 37V84C105 93 101 98 92 98H16C7 98 3 93 3 84V37C3 29 7 24 16 24Z", 9), S([(10, 80), (22, 87), (35, 91)], 6), S([(98, 80), (86, 87), (73, 91)], 6), T(89, 39, 5), D(C_(54, 60, 29), 8), W(C_(54, 60, 20), 6), V(C_(54, 60, 14), 1), T(54, 60, 7)],
    photos=[W(rr(3, 9, 102, 90, 13), 7), V(rr(14, 20, 80, 68, 5), 0), T(73, 38, 9), V("M14 88V70C22 56 30 45 36 45C44 45 52 62 62 74L71 88Z", 1), V("M46 88C54 76 66 60 73 60C80 60 88 68 94 76V88Z", 2)],
    maps=[D("M8 67C8 64 10 62 13 61L95 61C98 62 100 64 100 67L107 97C108 102 105 105 100 105H8C3 105 0 102 1 97Z", 6), S([(14, 95), (30, 84), (44, 92)], 5), S([(66, 92), (80, 82), (93, 90)], 5), W("M54 2C35 2 22 15 22 33C22 52 42 64 50 88C51 92 57 92 58 88C66 64 86 52 86 33C86 15 73 2 54 2Z", 11), V(C_(54, 34, 14), 1), S([(41, 57), (47, 66), (53, 80)], 5)],
    calendar=[W(rr(5, 13, 98, 90, 14), 8), T(29, 60, 5), T(54, 60, 5), T(79, 60, 5), T(29, 81, 5), S(arc_(54, 81, 9.5, -40, 300, 9), 5), T(79, 81, 5), D("M19 13H89C98 13 103 18 103 27V42H5V27C5 18 10 13 19 13Z", 7), W(rr(25, 3, 13, 24, 6.5), 5), W(rr(70, 3, 13, 24, 6.5), 5)],
    clock=[D("M20 88L31 97L23 105C18 109 9 101 13 96ZM88 88L77 97L85 105C90 109 99 101 95 96Z", 5), D("M8 40C-3 24 18 3 34 12ZM100 40C111 24 90 3 74 12Z", 7), W(C_(54, 57, 44), 11), S(arc_(54, 57, 33, 20, 160, 9), 6), S(arc_(54, 57, 33, 200, 340, 9), 6), S([(54, 58), (53, 46), (54, 34)], 7, .7), S([(54, 58), (63, 63), (71, 70)], 7, .7), T(54, 58, 6)],
    music=[W("M36 24C36 18 39 15 45 14L90 4C96 3 100 6 100 12V74H87V32L49 40V86H36Z", 7), S([(47, 27), (66, 24), (90, 17)], 8), D(G([F("M28 68C40 68 49 74 49 85S39 104 25 104S4 97 4 86S14 68 28 68Z")], turn=-12, at=(27, 86)), 10), D(G([F("M79 56C91 56 100 62 100 73S90 92 76 92S55 85 55 74S65 56 79 56Z")], turn=-12, at=(78, 74)), 10)],
    weather=[D(disc(73, 38, 20), 10), *[Q(d, 8) for d in ("M73 6V7", "M97 14L96 15", "M103 38H102", "M49 14L50 15")], W(put(CLOUD_, 0, 11, .91), 12), S([(15, 79), (27, 85), (40, 82)], 7), S([(38, 91), (54, 93), (70, 86)], 8), S([(41, 51), (50, 47), (60, 50)], 6)],
    settings=[W(cog(54, 54, 52, 39, 8, .46, .62, 22.5), 8), *[S([(54 + q * math.sin(math.radians(a + b)), 54 - q * math.cos(math.radians(a + b))) for q, b in ((29, -8), (36, -3), (45, 0))], 7) for a in [22.5 + 90 * i for i in range(4)]], D(C_(54, 54, 22), 8), H(C_(54, 54, 10.5))],
    store=[W("M12 44H96V90C96 99 92 103 84 103H24C16 103 12 99 12 90Z", 7), V(rr(22, 64, 25, 22, 4), 0), S([(27, 80), (34, 75), (42, 70)], 5), D("M58 103V72C58 60 84 60 84 72V103Z", 5), D("M20 5H88C93 5 96 7 98 12L105 34C108 50 88 56 80 45C73 55 61 55 54 46C47 55 35 55 28 45C20 56 0 50 3 34L10 12C12 7 15 5 20 5Z", 8), W("M37 5H54V46C47 55 33 54 28 44ZM71 5H88C93 5 96 7 98 12L105 34C108 50 88 56 80 45Z", 7)],
    health=[W(HEART_, 14), S(bent((9, 56), (32, 55), (43, 35), (58, 74), (69, 55), (98, 55)), 7.5, .7)],
    food=[W(rr(33, 90, 42, 15, 5), 5), W("M2 50H106C108 50 108 53 107.500 56C104 82 88 99 66 99H42C20 99 4 82 .5 56C0 53 0 50 2 50Z", 9), *[S([(x, 63), (x * .97 + 1.6, (63 + y) / 2), (x * .92 + 4.3, y)], 9, .3) for x, y in ((17, 75), (35.5, 82), (54, 85), (72.5, 82), (91, 75))], D(rr(0, 43, 108, 15, 7.5), 6), *[Q(f"M{x} 31C{x-8} 23 {x+8} 17 {x} 8", 9) for x in (30, 54, 78)]],
    home=[W(rr(75, 11, 16, 34, 4), 5), W(HOUSE, 8), V(rr(24, 62, 20, 20, 3), 1), D("M55 102V73C55 59 81 59 81 73V102Z", 6), T(74, 84, 2.8), D(ROOF_, 6)],
    pets=[W(G([F("M0 -15C8 -15 12 -6 12 2S8 15 0 15S-12 10 -12 2S-8 -15 0 -15Z")], turn=-22, at=(0, 0), move=(14, 46)), 8), S([(11, 38), (13, 46), (17, 53)], 7), W(G([F("M0 -16C8 -16 12 -6 12 2S8 16 0 16S-12 10 -12 2S-8 -16 0 -16Z")], turn=-6, at=(0, 0), move=(39, 20)), 8), S([(37, 11), (38, 20), (40, 28)], 7), W(G([F("M0 -16C8 -16 12 -6 12 2S8 16 0 16S-12 10 -12 2S-8 -16 0 -16Z")], turn=6, at=(0, 0), move=(69, 20)), 8), S([(71, 11), (70, 20), (68, 28)], 7), W(G([F("M0 -15C8 -15 12 -6 12 2S8 15 0 15S-12 10 -12 2S-8 -15 0 -15Z")], turn=22, at=(0, 0), move=(94, 46)), 8), S([(97, 38), (95, 46), (91, 53)], 7), D("M54 45C69 45 75 57 83 66C95 79 88 101 71 99C64 98 60 95 54 95S44 98 37 99C20 101 13 79 25 66C33 57 39 45 54 45Z", 13)],
    video=[D(rr(5, 45, 98, 56, 11), 7), W(play(54, 73, 1.05), 7), W(G([F(rr(5, 20, 98, 20, 6))], turn=-9, at=(8, 40)), 6), S([(20, 34), (26, 27), (33, 20)], 9, .6), S([(45, 30), (51, 23), (58, 16)], 9, .6), S([(70, 26), (76, 19), (83, 12)], 9, .6)],
    browser=[W(disc(54, 54, 50), 16), V("M20 34C28 20 44 14 52 18C58 22 50 28 46 32C42 37 50 42 44 48C36 54 24 50 20 44C18 40 18 38 20 34Z", 1), V("M62 40C72 32 88 36 94 46C98 56 92 72 82 82C74 86 72 76 68 68C64 60 54 50 62 40Z", 1), V("M30 66C38 60 50 66 50 74C50 82 44 92 38 90C30 84 24 72 30 66Z", 2), S([(66, 16), (76, 20), (84, 27)], 6)],
    files=[W("M5 44V26C5 16 10 11 21 11H37C43 11 47 13 50 18L53 24H86C97 24 103 30 103 41V60H5Z", 7), S([(18, 24), (28, 23), (38, 24)], 6), D("M5 42H103V82C103 94 97 100 85 100H23C11 100 5 94 5 82Z", 8), S([(18, 57), (34, 56), (58, 57)], 6)],
    notes=[W(rr(8, 6, 74, 97, 12), 8), S([(21, 28), (40, 26), (66, 28)], 7), S([(21, 47), (38, 45), (58, 47)], 7), S([(21, 66), (32, 65), (44, 66)], 7), D(G([F("M46 2H62C65 2 67 4 67 7V72L56 94C55 96 53 96 52 94L41 72V7C41 4 43 2 46 2Z")], turn=38, at=(54, 54), move=(17, 8), size=.84), 7), ],
    calculator=[W(rr(13, 3, 82, 102, 15), 8), V(rr(25, 15, 58, 23, 5), 1), *[T(x, y, 5.6) for y in (54, 71, 88) for x in (32, 54)], D(rr(69, 50, 15, 43, 7), 5, 1.2)],
    games=[W(PAD, 12), T(78, 38, 6), T(91, 50, 6), T(65, 50, 6), T(78, 62, 6), D("M27 35H37V44H46V54H37V63H27V54H18V44H27Z", 4, 1.2)],
    contacts=[D(rr(84, 16, 18, 20, 6), 5), D(rr(84, 44, 18, 20, 6), 5), D(rr(84, 72, 18, 20, 6), 5), W(rr(8, 4, 84, 100, 14), 8), D(disc(50, 36, 14), 8, 1.2), D(put(BUST_, 50, 78, .92), 9, 1.2)],
    wallet=[W(G([F(rr(16, 10, 72, 50, 8))], turn=-8), 6), S([(26, 26), (46, 20), (74, 17)], 7), D(rr(4, 30, 98, 72, 14), 9), W("M70 54H100C105 54 107 57 107 61V73C107 77 105 80 100 80H70C54 80 54 54 70 54Z", 7), T(74, 67, 5.6)],
    bank=[W(rr(14, 44, 15, 40, 4), 5), W(rr(36, 44, 15, 40, 4), 5), W(rr(58, 44, 15, 40, 4), 5), W(rr(80, 44, 15, 40, 4), 5), D("M48 6C52 3 56 3 60 6L100 30C106 34 104 45 97 45H11C4 45 2 34 8 30Z", 8), T(54, 28, 6), D(rr(4, 86, 100, 17, 7), 6)],
    shopping=[D(L("M5 11H13C18 11 20 14 21 18L33 70C34 76 38 79 44 79H88", "a", 8), 4.5, 2.4), W("M22 26H97C103 26 106 31 104 37L96 63C94 68 90 71 84 71H42C36 71 33 68 32 63Z", 8), S([(42, 35), (44, 46), (47, 60)], 8), S([(63, 35), (63, 46), (64, 60)], 8), S([(85, 35), (83, 46), (81, 60)], 8), D(disc(46, 95, 8.5), 5, 2.4), D(disc(82, 95, 8.5), 5, 2.4)],
    flights=[W(tilt(42, PLANE, size=.95), 8), *[S([rot_(a, 42) for a in q], w) for q, w in ((((60, 41), (77, 50), (94, 62)), 8), (((48, 41), (31, 50), (14, 62)), 8), (((54, 14), (54, 22), (54, 32)), 7), (((54, 62), (54, 74), (54, 88)), 7))]],
    travel=[D(L("M38 24V13C38 8 41 5 46 5H62C67 5 70 8 70 13V24", "a", 9), 5, 2.4), W(rr(5, 22, 98, 74, 17), 9), VL("M29 22V96", 11, 1), VL("M79 22V96", 11, 1), S([(44, 50), (53, 49), (64, 50)], 7), S([(44, 66), (53, 65), (64, 66)], 7), D(rr(18, 95, 15, 10, 4.5), 4), D(rr(75, 95, 15, 10, 4.5), 4)],
    car=[D(rr(10, 78, 19, 24, 7), 6), D(rr(79, 78, 19, 24, 7), 6), W(CAR, 9), V("M32 25C34 20 36 18 41 18H67C72 18 74 20 76 25L81 40H27Z", 1), S([(39, 58), (54, 58), (69, 58)], 6, .7), S([(39, 71), (54, 71), (69, 71)], 6, .7), D(disc(20, 63, 8), 5, 1.2), D(disc(88, 63, 8), 5, 1.2)],
    train=[D(L("M34 88L24 101M74 88L84 101", "a", 8), 4.500, 2), W("M36 4H72C86 4 92 12 92 24V76C92 88 86 94 74 94H34C22 94 16 88 16 76V24C16 12 22 4 36 4Z", 9), V(rr(26, 22, 56, 28, 7), 1), S([(36, 13), (54, 12), (72, 13)], 5, .8), S([(46, 74), (54, 74), (62, 74)], 6, .8), D(disc(31, 74, 7), 5, 1.2), D(disc(77, 74, 7), 5, 1.2)],
    fitness=[W(tilt(-32, rr(18, 46, 72, 16, 7)), 6), S([rot_((40, 54), -32), rot_((54, 54), -32), rot_((68, 54), -32)], 7, .7), W(tilt(-32, rr(0, 35, 15, 38, 7)), 6), W(tilt(-32, rr(93, 35, 15, 38, 7)), 6), D(tilt(-32, rr(15, 22, 19, 64, 8.5)), 7), D(tilt(-32, rr(74, 22, 19, 64, 8.5)), 7)],
    news=[D("M86 30H94C101 30 104 34 104 41V84C104 101 84 101 84 84Z", 5), W("M16 8H78C85 8 89 12 89 19V84C89 92 91 97 95 100H20C10 100 4 94 4 84V20C4 12 8 8 16 8Z", 7), S([(15, 23), (40, 21), (78, 23)], 9, .5), V(rr(15, 38, 30, 28, 4), 1), S([(54, 42), (65, 41), (78, 42)], 6), S([(54, 58), (65, 57), (78, 58)], 6), S([(15, 80), (40, 78), (76, 80)], 7)],
    books=[D(rr(5, 12, 27, 90, 6), 7), S([(18, 24), (18.5, 38), (18, 54)], 7), W(rr(35, 4, 25, 98, 6), 7), S([(41, 20), (47, 19), (54, 20)], 6, .7), S([(47, 34), (47.5, 50), (47, 68)], 8), S([(41, 88), (47, 87), (54, 88)], 6, .7), D(G([F(rr(66, 10, 26, 92, 6))], turn=-12, at=(79, 100), move=(4, 0)), 7), S([(69, 28), (73, 42), (76, 57)], 7)],
    recorder=[D(L("M22 50C22 92 86 92 86 50M54 82V98", "a", 8.5), 5, 2.4), D(rr(32, 95, 44, 10, 5), 5), W(rr(34, 3, 40, 68, 20), 12), S([(42, 26), (53, 24), (66, 26)], 6, .5), S([(42, 39), (53, 37), (66, 39)], 6, .5), S([(42, 52), (53, 50), (66, 52)], 6, .5)],
    podcasts=[W(L("M15 66V52C15 -2 93 -2 93 52V66", "a", 13), 6), S([(22, 36), (31, 21), (47, 14)], 6), D(rr(4, 54, 30, 48, 13), 9), S([(13, 66), (13, 78), (15, 90)], 5), D(rr(74, 54, 30, 48, 13), 9), S([(95, 66), (95, 78), (93, 90)], 5)],
    radio=[D(L("M30 30L82 6", "a", 7), 4, 2.4), W(rr(4, 28, 100, 72, 15), 9), S([(66, 48), (78, 47), (94, 48)], 8, .6), T(72, 75, 7), T(91, 75, 7), D(disc(35, 65, 22), 7, 1.3), T(35, 65, 5.500), T(35, 52, 3), T(35, 78, 3), T(22, 65, 3), T(48, 65, 3)],
    tv=[D(L("M34 5L54 24L74 5", "a", 7.5), 4.5, 2.4), D(L("M30 94L24 103M78 94L84 103", "a", 9), 5, 2), W(rr(4, 22, 100, 75, 17), 9), V(rr(15, 33, 64, 53, 10), 1), S([(24, 74), (38, 60), (50, 45)], 6, .3), T(91, 46, 5.5), T(91, 64, 5.5)],
    translate=[D("M58 40H94C102 40 106 45 106 53V84C106 92 102 96 95 96L98 105C94 107 86 102 80 96H58C50 96 46 92 46 84V53C46 45 50 40 58 40Z", 8), VL(put("M-10 13L0 -13L10 13M-6 4.500H6", 84, 72, .95), 6), W("M16 3H62C70 3 76 9 76 17V54C76 62 70 68 62 68H36L20 82C17 85 14 84 14 80V68C6 67 2 62 2 54V17C2 9 8 3 16 3Z", 8), VL(put("M0 -24V-17M-23 -8H23M12 -7C8 9 -3 20 -21 25M-12 -7C-8 9 3 20 21 25", 39, 35, .98), 6.4)],
    school=[W(SKULL_, 8), D(L("M96 38V70", "a", 6.500), 4, 2.2), D("M96 66C103 72 106 82 104 90H88C86 82 89 72 96 66Z", 5), D(BOARD, 8), T(54, 37, 6)],
    drawing=[W(PAINT, 11), V(disc(37, 31, 10), 0), V(disc(87, 41, 9.5), 1), V(disc(43, 84, 9.5), 0), D(disc(26, 58, 10), 6, 1), D(disc(64, 22, 10), 6, 1)],
    recipes=[W("M26 58C8 58 2 46 4 34C8 18 24 14 33 21C39 3 69 3 75 21C84 14 100 18 104 34C106 46 100 58 82 58L79 90H29Z", 12), S([(37, 46), (38, 58), (40, 70)], 7), S([(54, 42), (54, 56), (54, 71)], 8), S([(71, 46), (70, 58), (68, 70)], 7), D(rr(25, 80, 58, 23, 7), 7)],
    coffee=[W(L("M76 49H86C104 49 104 78 78 78", "a", 11), 6), W("M8 38H80C84 38 86 40 86 44V62C86 82 74 92 58 92H34C18 92 6 82 6 62V44C6 40 6 38 8 38Z", 10), S([(18, 54), (24, 66), (34, 77)], 8), S([(38, 52), (42, 64), (48, 78)], 8), S([(60, 52), (62, 62), (64, 74)], 8), D(rr(4, 92, 86, 12, 6), 5), *[Q(f"M{x} 28C{x-7} 21 {x+7} 15 {x} 8", 8) for x in (33, 58)]],
    tickets=[W(tilt(-14, TICKET), 8), *[T(*rot_((36, y), -14), 3.6) for y in (32, 46, 60, 74)], D(tilt(-14, star_(71, 54, 19, 9.5)), 6, 1.2)],
    flashlight=[W(tilt(42, rr(37, 42, 34, 66, 10)), 8), S([rot_((54, 58), 42), rot_((54, 70), 42), rot_((54, 86), 42)], 9), D(tilt(42, "M26 14H82C89 14 92 20 89 26L77 47H31L19 26C16 20 19 14 26 14Z"), 8), *[Q(d, 8) for d in ()]],
    compass=[D(rr(44, 1, 20, 14, 6), 5), D(disc(54, 58, 47), 9), W(disc(54, 58, 36), 7), V("M76 34L61 65L47 51Z", 2), V("M32 82L47 51L61 65Z", 0), T(54, 29, 2.6), T(54, 87, 2.6), T(25, 58, 2.6), T(83, 58, 2.6)],
    scanner=[W(rr(26, 14, 56, 80, 9), 7), S([(37, 31), (52, 30), (71, 31)], 7), S([(37, 78), (50, 77), (64, 78)], 7), *[Q(d, 9) for d in ("M8 28V18C8 12 11 9 17 9H22", "M86 9H91C97 9 100 12 100 18V28", "M100 80V90C100 96 97 99 91 99H86", "M22 99H17C11 99 8 96 8 90V80")], D(rr(3, 48, 102, 13, 6.5), 6, 2.4)],
    passwords=[W(tilt(-38, "M40 45H100C106 45 108 48 108 54V74C108 80 94 80 94 74V65H85V71C85 77 71 77 71 71V65H40Z"), 7), S([rot_((56, 55), -38), rot_((76, 55), -38), rot_((98, 55), -38)], 6), D(tilt(-38, disc(27, 55, 27)), 10), H(tilt(-38, disc(23, 55, 10.5)))],
    security=[W(GUARD, 11), V("M54 15C62 20 74 24 88 25V50C88 72 74 86 54 95Z", 0), D(L("M33 55L48 70L77 38", "a", 11), 6, 1.6)],
    assistant=[D(L("M54 26V14", "a", 7), 4, 2), D(disc(54, 9, 7), 5, 2), D(rr(0, 48, 16, 28, 7), 6), D(rr(92, 48, 16, 28, 7), 6), W(rr(10, 24, 88, 76, 25), 11), D(rr(22, 40, 64, 32, 15), 7, 1.2), T(41, 56, 6.5), T(67, 56, 6.5), S([(43, 84), (54, 88), (66, 84)], 6)],
    search=[D(L("M76 76L94 94", "a", 18), 9, 2.2), W(disc(45, 45, 43), 9), V(disc(45, 45, 28), 0), S([(29, 49), (32, 36), (45, 28)], 7), S([(52, 62), (59, 58), (63, 50)], 5)],
    downloads=[W(L("M12 74V84C12 92 16 96 24 96H84C92 96 96 92 96 84V74", "a", 15), 7), S([(34, 96), (54, 97), (76, 96)], 6), D(PULL, 9, 2.4)],
    cloud=[W(CLOUD_, 13), S([(14, 72), (18, 82), (28, 88)], 7), S([(94, 70), (92, 80), (84, 87)], 7), D("M50 44C53 41 55 41 58 44L74 60C78 64 76 69 71 69H64V84C64 91 44 91 44 84V69H37C32 69 30 64 34 60Z", 7, 1.3)],
    people=[D(disc(76, 34, 15), 8), D("M50 100V74C54 50 104 48 106 86C106 96 101 100 92 100Z", 9), W(disc(37, 30, 22), 11), W("M2 87C2 46 72 46 72 87C72 98 66 102 57 102H17C8 102 2 98 2 87Z", 11), S([(16, 82), (24, 90), (38, 93)], 8), S([(56, 74), (59, 80), (59, 88)], 6), S([(26, 22), (34, 15), (46, 15)], 7)],
    plants=[D(L("M54 72V46", "a", 7), 4, 2), D(LEAF1, 9), S([(18, 24), (30, 36), (44, 52)], 4.500), D(LEAF2, 9), S([(92, 13), (78, 27), (64, 40)], 4.5), W("M20 70H88C95 70 97 74 95 79L87 97C85 102 81 105 76 105H32C27 105 23 102 21 97L13 79C11 74 13 70 20 70Z", 9), S([(30, 80), (35, 88), (38, 97)], 7), S([(53, 80), (54, 88), (54, 98)], 7), S([(77, 80), (73, 88), (70, 97)], 7)],
    sleep=[W(BIGMOON, 12), S([(16, 46), (18, 66), (33, 82)], 9), S([(48, 88), (60, 86), (70, 80)], 6), Q("M70 10H92L72 34H95", 9)],
    calm=[W(SIDE1, 10), W(SIDE2, 10), S([(14, 58), (20, 74), (33, 88)], 8), S([(94, 58), (88, 74), (75, 88)], 8), D(MID, 11), S([(54, 32), (54.500, 52), (54, 76)], 7)],
    sports=[W(disc(54, 54, 50), 17), V("M54 35L73 49L66 71H42L35 49Z", 2), V("M44 5C50 3 58 3 64 5L68 13L54 21L40 13Z", 1), V("M103 42C105 52 104 62 101 70L92 70L85 54L94 42Z", 1), V("M5 42C3 52 4 62 7 70L16 70L23 54L14 42Z", 1), V("M80 97L88 91L84 80L70 86L70 96L74 100Z", 1), V("M28 97L20 91L24 80L38 86L38 96L34 100Z", 1), S([(54, 36), (54, 30), (54, 22)], 4, .8), S([(72, 49), (78, 51), (85, 54)], 4, .8), S([(36, 49), (30, 51), (23, 54)], 4, .8), S([(65, 70), (68, 77), (71, 86)], 4, .8), S([(43, 70), (40, 77), (37, 86)], 4, .8)],
    work=[D(L("M37 28V18C37 12 40 9 46 9H62C68 9 71 12 71 18V28", "a", 9), 5, 2.2), W(rr(4, 25, 100, 76, 16), 9), S([(8, 52), (28, 61), (46, 64)], 8), S([(100, 52), (80, 61), (62, 64)], 8), D(rr(44, 53, 20, 22, 6), 6, 1.3)],
    gifts=[D(BOW1, 8), D(BOW2, 8), W("M12 58H96V88C96 98 91 104 80 104H28C17 104 12 98 12 88Z", 8), D(rr(44, 58, 20, 45, 3), 5, .8), W(rr(4, 33, 100, 26, 8), 7), D(rr(43, 33, 22, 26, 3), 5, .8), S([(20, 74), (23, 84), (32, 92)], 7), S([(88, 74), (85, 84), (76, 92)], 7)],
    tasks=[W(rr(10, 12, 88, 92, 14), 8), S(bent((22, 44), (29, 51), (41, 37)), 7.5, .6), S([(53, 45), (66, 44), (85, 45)], 8), S(bent((22, 72), (29, 79), (41, 65)), 7.5, .6), S([(53, 73), (64, 72), (78, 73)], 8), D(rr(33, 3, 42, 21, 8), 7)],
    meetings=[D("M74 50L94 37C100 33 105 36 105 42V70C105 76 100 79 94 75L74 62Z", 8), W(rr(3, 18, 78, 74, 18), 10), D(disc(42, 43, 11), 7, 1), D(put(BUST_, 42, 74, .78), 7, 1)])


def pot(job, px, dark):
    c, a = fire(THINGS_[job], 2 * px if px < 300 else round(1.5 * px)); return done(c, a, px)


STYLE = dict(name="Blue Brushwork", halo=.95, has=tuple(THINGS_), draw=pot)
