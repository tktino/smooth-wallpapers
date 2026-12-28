"""Blue on porcelain: thick white bodies under a clear glaze, painted with a loaded brush. Three depths of one blue and nothing else: a wash, the stroke, and the pool where the brush stopped.
A thing is a list of parts, from the back to the front:
  W(shape, how round)   a white body, with a height of its own and a shadow on what lies behind it
  D(shape, how round)   a body dipped in blue: the glaze is thin and pale on its edges and deep in its hollows
  S(points, width)      a stroke of the brush on the part before it: thin where it begins, full in the middle, with a pool at its end
  T(x, y, r)            a touch with the tip of the brush
  V(shape)              a field filled with wash, darker along its rim, where the water dried
  H(shape)              a hole through everything so far"""
from four import *

W = lambda d, r=11: ("w", d, r)
D = lambda d, r=9: ("d", d, r)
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
        _, d, r = parts[i]; m = shape(d, n); m = np.clip((blur(m, 1.5 * u) - .5) * 1.5 * u * 1.5 + .5, 0, 1); j = i + 1; own = []
        while j < len(parts) and parts[j][0] in "stv": own.append(parts[j]); j += 1
        h = body(m, r * u * SIZE); soft, z, win, low, room = light_on(h, m, n); edge = 1 - np.clip(h / (r * u), 0, 1)
        # the shadow on what lies behind, blue where the glaze ran together
        sh = np.clip(blur(np.roll(m, (round(1.8 * u), round(.7 * u)), (0, 1)), 2.6 * u), 0, 1) * .62; near = np.clip(blur(m, 1.1 * u) * 1.7, 0, 1) * .5; q = np.maximum(sh, near)[..., None]
        col = col * (1 - q) + col * hx("#5F83C6") * q
        if kind == "w":
            t = (np.clip((soft - .30) / .50, 0, 1) ** .9)[..., None]; base = hx("#93A9D2") * (1 - t) + hx("#F3F6FC") * t
        else:
            y = np.mgrid[:n, :n][0] / n; on = m > .5; top, bot = y[on].min(), y[on].max(); run = np.clip((y - top) / (bot - top) + .22 * (noise(n, 11 + i, n / 7, n / 2) - .5), 0, 1); up = np.clip((np.roll(m, -round(3 * u), 0) - np.roll(m, round(3 * u), 0)), 0, 1)
            pig = .33 + .62 * run ** 1.7 + .30 * (noise(n, 40 + i, n / 3, n / 26) - .5) + .22 * (noise(n, 60 + i, n / 3, n / 3) - .5) - .34 * np.clip((edge - .45) / .5, 0, 1) * (1 - .8 * run) - .10 * blur(up, 1.2 * u)
            base = blue(pig) * (.74 + .34 * soft)[..., None]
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

THINGS_ = dict(
    phone=[W(L("M17 40C20 66 42 88 69 92", "a", 23), 10), S([(23, 55), (33, 71), (49, 82)], 7), D(G([F(rr(-14, -17, 28, 34, 10))], turn=-9, at=(0, 0), move=(19, 32)), 8), D(G([F(rr(-17, -14, 34, 28, 10))], turn=9, at=(0, 0), move=(76, 90)), 8), D(L("M62 8C84 10 97 23 99 45", "a", 11), 5.5), D(L("M61 30C71 31 76 36 77 46", "a", 10), 5)],
    messages=[D("M58 40H94C102 40 106 45 106 53V80C106 88 102 92 95 92L98 104C98 107 95 108 92 106L76 92H58C50 92 46 88 46 80V53C46 45 50 40 58 40Z", 9), W("M18 5H74C84 5 90 11 90 21V51C90 61 84 67 74 67H42L22 84C18 87 15 86 15 81L16 67C7 66 2 60 2 51V21C2 11 8 5 18 5Z", 10), T(25, 37, 6.4), T(46, 37, 6.4), T(67, 37, 6.4)],
    mail=[W(rr(3, 19, 102, 74, 13), 9), S([(12, 84), (24, 72), (38, 61)], 6), S([(96, 84), (84, 72), (70, 61)], 6), D("M12 17H96C103 17 106 24 101 29L62 62C57 66 51 66 46 62L7 29C2 24 5 17 12 17Z", 8), T(54, 40, 6)],
    camera=[W("M34 24L40 13C42 10 44 9 47 9H63C66 9 68 10 70 13L76 24H92C101 24 105 29 105 37V84C105 93 101 98 92 98H16C7 98 3 93 3 84V37C3 29 7 24 16 24Z", 9), S([(10, 80), (22, 87), (35, 91)], 6), S([(98, 80), (86, 87), (73, 91)], 6), T(89, 39, 5), D(C_(54, 60, 29), 8), W(C_(54, 60, 20), 6), V(C_(54, 60, 14), 1), T(54, 60, 7)],
    photos=[W(rr(3, 9, 102, 90, 13), 7), V(rr(14, 20, 80, 68, 5), 0), T(73, 38, 9), V("M14 88V70C22 56 30 45 36 45C44 45 52 62 62 74L71 88Z", 1), V("M46 88C54 76 66 60 73 60C80 60 88 68 94 76V88Z", 2)],
    maps=[D("M8 67C8 64 10 62 13 61L95 61C98 62 100 64 100 67L107 97C108 102 105 105 100 105H8C3 105 0 102 1 97Z", 6), S([(14, 95), (30, 84), (44, 92)], 5), S([(66, 92), (80, 82), (93, 90)], 5), W("M54 2C35 2 22 15 22 33C22 52 42 64 50 88C51 92 57 92 58 88C66 64 86 52 86 33C86 15 73 2 54 2Z", 11), V(C_(54, 34, 14), 1), S([(41, 57), (47, 66), (53, 80)], 5)],
    calendar=[W(rr(5, 13, 98, 90, 14), 8), T(29, 60, 5), T(54, 60, 5), T(79, 60, 5), T(29, 81, 5), S(arc_(54, 81, 9.5, -40, 300, 9), 5), T(79, 81, 5), D("M19 13H89C98 13 103 18 103 27V42H5V27C5 18 10 13 19 13Z", 7), W(rr(25, 3, 13, 24, 6.5), 5), W(rr(70, 3, 13, 24, 6.5), 5)],
    clock=[D("M20 88L31 97L23 105C18 109 9 101 13 96ZM88 88L77 97L85 105C90 109 99 101 95 96Z", 5), D("M8 40C-3 24 18 3 34 12ZM100 40C111 24 90 3 74 12Z", 7), W(C_(54, 57, 44), 11), S(arc_(54, 57, 33, 20, 160, 9), 6), S(arc_(54, 57, 33, 200, 340, 9), 6), S([(54, 58), (53, 46), (54, 34)], 7, .7), S([(54, 58), (63, 63), (71, 70)], 7, .7), T(54, 58, 6)],
    music=[W("M36 24C36 18 39 15 45 14L90 4C96 3 100 6 100 12V74H87V32L49 40V86H36Z", 7), S([(47, 27), (66, 24), (90, 17)], 8), D(G([F("M28 68C40 68 49 74 49 85S39 104 25 104S4 97 4 86S14 68 28 68Z")], turn=-12, at=(27, 86)), 10), D(G([F("M79 56C91 56 100 62 100 73S90 92 76 92S55 85 55 74S65 56 79 56Z")], turn=-12, at=(78, 74)), 10)],
    weather=[D(C_(71, 38, 25), 11), D(L("M71 3V4M96 13L95 14M102 38H101M46 13L47 14", "a", 9), 4.5), W(CLOUD_, 12), S([(18, 74), (30, 81), (44, 78)], 7), S([(42, 88), (58, 90), (76, 82)], 8), S([(48, 43), (57, 39), (67, 42)], 6)],
    settings=[W(cog(54, 54, 52, 39, 8, .46, .62, 22.5), 8), *[S([(54 + q * math.sin(math.radians(a + b)), 54 - q * math.cos(math.radians(a + b))) for q, b in ((29, -8), (36, -3), (45, 0))], 7) for a in [22.5 + 45 * i for i in range(8)]], D(C_(54, 54, 22), 8), H(C_(54, 54, 10.5))],
    store=[W("M12 44H96V90C96 99 92 103 84 103H24C16 103 12 99 12 90Z", 7), V(rr(22, 64, 25, 22, 4), 0), S([(27, 80), (34, 75), (42, 70)], 5), D("M58 103V72C58 60 84 60 84 72V103Z", 5), D("M20 5H88C93 5 96 7 98 12L105 34C108 50 88 56 80 45C73 55 61 55 54 46C47 55 35 55 28 45C20 56 0 50 3 34L10 12C12 7 15 5 20 5Z", 8), W("M37 5H54V46C47 55 33 54 28 44ZM71 5H88C93 5 96 7 98 12L105 34C108 50 88 56 80 45Z", 7)],
    health=[W(HEART_, 14), S(bent((9, 56), (32, 55), (43, 35), (58, 74), (69, 55), (98, 55)), 7.5, .7)],
    food=[W(rr(33, 90, 42, 15, 5), 5), W("M2 50H106C108 50 108 53 107.500 56C104 82 88 99 66 99H42C20 99 4 82 .5 56C0 53 0 50 2 50Z", 9), *[S([(x, 63), (x * .97 + 1.6, (63 + y) / 2), (x * .92 + 4.3, y)], 9, .3) for x, y in ((17, 75), (35.5, 82), (54, 85), (72.5, 82), (91, 75))], D(rr(0, 43, 108, 15, 7.5), 6), D(L("M33 32C26 24 40 18 33 8M54 32C47 24 61 18 54 8M75 32C68 24 82 18 75 8", "a", 8.500), 4.2)],
    home=[W(rr(75, 11, 16, 34, 4), 5), W(HOUSE, 8), V(rr(24, 62, 20, 20, 3), 1), D("M55 102V73C55 59 81 59 81 73V102Z", 6), T(74, 84, 2.8), D(ROOF_, 6)],
    pets=[W(G([F("M0 -15C8 -15 12 -6 12 2S8 15 0 15S-12 10 -12 2S-8 -15 0 -15Z")], turn=-22, at=(0, 0), move=(14, 46)), 8), S([(11, 38), (13, 46), (17, 53)], 7), W(G([F("M0 -16C8 -16 12 -6 12 2S8 16 0 16S-12 10 -12 2S-8 -16 0 -16Z")], turn=-6, at=(0, 0), move=(39, 20)), 8), S([(37, 11), (38, 20), (40, 28)], 7), W(G([F("M0 -16C8 -16 12 -6 12 2S8 16 0 16S-12 10 -12 2S-8 -16 0 -16Z")], turn=6, at=(0, 0), move=(69, 20)), 8), S([(71, 11), (70, 20), (68, 28)], 7), W(G([F("M0 -15C8 -15 12 -6 12 2S8 15 0 15S-12 10 -12 2S-8 -15 0 -15Z")], turn=22, at=(0, 0), move=(94, 46)), 8), S([(97, 38), (95, 46), (91, 53)], 7), D("M54 45C69 45 75 57 83 66C95 79 88 101 71 99C64 98 60 95 54 95S44 98 37 99C20 101 13 79 25 66C33 57 39 45 54 45Z", 13)])


def pot(job, px, dark):
    c, a = fire(THINGS_[job], 2 * px if px < 300 else round(1.5 * px)); return done(c, a, px)


STYLE = dict(name="Blue on Porcelain", halo=.95, has=tuple(THINGS_), draw=pot)
