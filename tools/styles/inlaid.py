"""Inlaid Wood: every thing is laid from thin pieces of different woods, flush with each other, with a dark string of wood around it. Color comes only from the wood; the grain turns with each piece; at hair-thin joints one side is scorched in hot sand.
  V(shape, wood, grain, burn)   a piece: which way its grain runs (degrees, 0 is across), and toward which side it is scorched (degrees, 90 is down; None is not at all)
  fan(x, y, r, n, woods, ...)   wedges round a point, each with the grain toward it
  X(shape)                      sawn out"""
from quiet import *

V = lambda d, w, way=0, burn=60, much=1.0: ("v", d, w, way, burn, much)
X = lambda d: ("x", d)
#            light      ground     late wood  pores  figure: how wide the rings are, how much they show
WOODS = dict(m=("#F8E6BF", "#EBCF9A", "#CDA05F", .10, 9.0, .55),       # maple
             o=("#E9B36A", "#D0914A", "#9C5F2B", .55, 6.0, .85),       # oak
             c=("#D0673F", "#B04A2E", "#7E2C1F", .16, 8.0, .75),       # cherry
             w=("#8F6040", "#6E452B", "#40261A", .45, 7.0, .90),       # walnut
             e=("#4A3630", "#2C1F1C", "#150D0C", .35, 5.0, .70),       # ebony
             g=("#7FAE74", "#568A5A", "#315C40", .20, 8.0, .75),       # stained green
             b=("#5E9CBC", "#37759C", "#1D4B6E", .20, 8.0, .75))       # stained blue
SIZE = .911


def shape(d, n):
    return mask([G([F(d) if isinstance(d, str) else d], size=SIZE)], n)


def timber(n, wood, way, seed):
    """A board of this wood as large as the picture: rings cut lengthwise, with their arches, late wood that ends sharply, and pores."""
    pale, ground, late, pores, wide, much = WOODS[wood]; u = n / 108; r = np.random.default_rng(seed); m = int(n * 1.5); y, x = (np.mgrid[:m, :m].astype(np.float32) - m / 2) / u
    slow, side = noise(m, seed + 1, m / 2.2, m / 5) - .5, noise(m, seed + 2, m / 1.3, m / 14) - .5; fine_ = noise(m, seed + 3, m / 6, m / 95) - .5
    c, l = r.uniform(-26, 26), r.uniform(-60, 60); arch = np.hypot((y - c) * 1.0, (x - l) * .16 + 5) ; q = (arch + 13 * slow + 5 * side + 1.1 * fine_) / wide; z = q - np.floor(q); ring = np.clip(z ** 2.4 * np.clip((1 - z) / .10, 0, 1), 0, 1); tone = r.uniform(-.10, .10) + .55 * (noise(m, seed + 4, m / 2, m / 4) - .5)
    dash = noise(m, seed + 5, m / 34, m / 230); dash = np.clip((dash - .69) * 7, 0, 1) * (.35 + .65 * ring); silk = noise(m, seed + 6, m / 12, m / 3) - .5
    a = hx(ground) + (hx(pale) - hx(ground)) * np.clip(.38 + 1.2 * tone - .9 * ring + .45 * silk + .5 * fine_, 0, 1)[..., None]; a = a + (hx(late) - a) * np.clip(ring * much, 0, 1)[..., None]; a = a + (hx(late) * .72 - a) * np.clip(dash * pores * 1.3, 0, 1)[..., None]
    im = Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).rotate(-way, Image.BICUBIC); k = (m - n) // 2; return np.asarray(im, np.float32)[k:k + n, k:k + n] / 255


def laid(parts, n):
    u = n / 108; flat = []
    for o in parts: flat += o if isinstance(o, list) else [o]
    ms = [shape(o[1], n) for o in flat]; a = np.zeros((n, n), np.float32); c = np.zeros((n, n, 3), np.float32); y, x = np.mgrid[:n, :n].astype(np.float32) / n
    for o, m in zip(flat, ms): a = a * (1 - m) if o[0] == "x" else np.maximum(a, m)
    full = np.clip(around(a, 2.3 * u), 0, 1); c[:] = timber(n, "e", 20, 99)                                      # the string around it
    joint = np.zeros((n, n), np.float32)
    for i, (o, m) in enumerate(zip(flat, ms)):
        if o[0] == "x": joint *= 1 - m; full = full * (1 - np.clip(1 - around(1 - m, 2.3 * u), 0, 1)); c = c * (1 - m[..., None]) + hx("#1D1311") * m[..., None]; continue
        _, _, wood, way, burn, much = o; t = timber(n, wood, way, 7 * i + 11); on = np.argwhere(m > .5); (y0, x0), (y1, x1) = on.min(0) / n, on.max(0) / n; soft = blur(m, 2.6 * u)
        if burn is not None:
            vx, vy = math.cos(math.radians(burn)), math.sin(math.radians(burn)); s = ((x - (x0 + x1) / 2) * vx + (y - (y0 + y1) / 2) * vy) / (abs(vx) * (x1 - x0) + abs(vy) * (y1 - y0) + 1e-6) + .5
            rim = np.clip((1 - np.clip(soft * 2 - 1, 0, 1)) * np.clip(s * 1.5 - .15, 0, 1), 0, 1); deep = np.clip(np.clip((s - .48) / .52, 0, 1) ** 1.7 * .50 + rim * .42, 0, .74) * much; t = t * (1 - deep[..., None]) + (t * np.array([.42, .27, .20], np.float32)) * deep[..., None]
            lift = np.clip((.42 - s) / .42, 0, 1) * .16; t = t + (1 - t) * lift[..., None] * hx("#FFE8BF")
        c = c * (1 - m[..., None]) + t * m[..., None]; edge = np.clip(np.clip(around(m, .34 * u), 0, 1) - np.clip(1 - around(1 - m, .20 * u), 0, 1), 0, 1); joint = np.maximum(joint * (1 - m), edge)
    c = c * (1 - .80 * joint[..., None]) + hx("#1A0F0B") * .80 * joint[..., None]
    # oil and wax: one broad soft light over all pieces alike, and a thin round edge
    k = (x * .8 + y * .6); shine = np.exp(-((k - .42) / .10) ** 2) * .085 + np.exp(-((k - .62) / .035) ** 2) * .04; c = c + (1 - c) * shine[..., None]
    b = blur(full, .8 * u); e = np.clip((b - np.roll(b, (round(1.2 * u), round(.9 * u)), (0, 1))) * 1.6, -1, 1) * full; c = c + np.clip(e, 0, 1)[..., None] * hx("#FFDFAE") * .38; c = c * (1 - .45 * np.clip(-e, 0, 1))[..., None]
    return c, full


poly = lambda *p: "M" + "L".join(f"{f(a)} {f(b)}" for a, b in p) + "Z"
at_ = lambda X_, Y_, a, *l: G([F(d) if isinstance(d, str) else d for d in l], turn=a, at=(0, 0), move=(X_, Y_))
box = lambda x, y, w, h: f"M{x} {y}h{w}v{h}h{-w}Z"
spot = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))


vio = lambda d: G([F(d) if isinstance(d, str) else d], turn=38, at=(0, 0), size=.86, move=(51, 48))


def fan(x, y, r, n, woods, inner=0, turn=0, burn=1, clip=None, much=.9):
    """Wedges round a point; the grain of each runs outward and each is scorched toward the next."""
    out = []
    for i in range(n):
        a, b = 360 * i / n + turn, 360 * (i + 1) / n + turn; o = [spot(x, y, r, a + (b - a) * k / 6) for k in range(7)]; q = [spot(x, y, inner, b), spot(x, y, inner, a)] if inner else [(x, y)]; d = poly(*o, *q); out.append(V(F(d, clip=clip) if clip else d, woods[i % len(woods)], (a + b) / 2 - 90, (a + b) / 2 if burn else None, much))
    return out


FRUIT = "M54 6C66 6 70 16 69 28C68 40 84 44 84 64C84 82 70 90 54 90S24 82 24 64C24 44 40 40 39 28C38 16 42 6 54 6Z"
THINGS_ = dict(
    phone=[V(L("M22 36C22 64 44 86 72 86", "a", 17), "w", 45, 45), V(at_(22, 26, -6, rr(-17, -20, 34, 36, 8)), "c", 86, 90), V(at_(82, 86, 84, rr(-17, -20, 34, 36, 8)), "c", 4, 0), V(at_(22, 26, -6, box(-17, 5, 34, 5)), "m", 0, None), V(at_(82, 86, 84, box(-17, 5, 34, 5)), "m", 90, None), V(L("M62 8C84 10 98 24 100 46", "a", 8.5), "o", 45, 20), V(L("M61 29C71 31 77 37 79 47", "a", 8.5), "m", 45, 20)],
    messages=[V("M52 42H94C102 42 106 47 106 54V78C106 86 101 90 94 90L97 105L78 90H52C45 90 40 86 40 78V54C40 47 45 42 52 42Z", "b", 90, 60), V("M14 4H74C82 4 88 10 88 18V50C88 59 82 64 74 64H40L18 84L20 64H14C6 64 2 59 2 50V18C2 10 6 4 14 4Z", "o", 0, 70), V(F(box(0, 0, 45, 34), clip="M14 4H74C82 4 88 10 88 18V50C88 59 82 64 74 64H40L18 84L20 64H14C6 64 2 59 2 50V18C2 10 6 4 14 4Z"), "o", 45, 45), V(F(box(45, 34, 50, 34), clip="M14 4H74C82 4 88 10 88 18V50C88 59 82 64 74 64H40L18 84L20 64H14C6 64 2 59 2 50V18C2 10 6 4 14 4Z"), "o", 45, 45), *[V(disc(x, 34, 6.4), "e", 30, None) for x in (23, 45, 67)]],
    mail=[V(poly((3, 18), (54, 62), (3, 94)), "o", 0, 0), V(poly((105, 18), (105, 94), (54, 62)), "o", 0, 180), V(poly((3, 94), (46, 55), (62, 55), (105, 94)), "m", 90, 270), V(poly((3, 18), (105, 18), (60, 63), (54, 66), (48, 63)), "c", 0, 90), V(disc(54, 62, 11), "b", 45, 45), V(star5(54, 62.5, 7.5, 3.2), "m", 0, None)],
    camera=[V("M34 26L41 11H67L74 26Z", "w", 0, 270), V(rr(14, 16, 16, 12, 3), "c", 0, None), V(rr(2, 25, 104, 74, 9), "w", 0, 80), V(F(box(0, 42, 108, 40), clip=rr(2, 25, 104, 74, 9)), "c", 90, 90), V(disc(54, 62, 32), "m", 0, 60), *fan(54, 62, 26, 8, ("e", "b"), 0, 10), V(disc(54, 62, 8.5), "m", 45, None), V(rr(84, 31, 14, 8, 2), "m", 0, None)],
    photos=[V(poly((3, 8), (105, 8), (91, 22), (17, 22)), "w", 0, 90), V(poly((105, 8), (105, 100), (91, 86), (91, 22)), "w", 90, 180), V(poly((105, 100), (3, 100), (17, 86), (91, 86)), "w", 0, 270), V(poly((3, 100), (3, 8), (17, 22), (17, 86)), "w", 90, 0), V(box(17, 22, 74, 64), "m", 0, 90, .6), V(disc(68, 40, 11), "c", 0, 90), V(F("M17 86V66L40 40L68 72V86Z"), "b", 60, 40), V("M40 40L52 53.700L44 57L38 52L31 57L27 54.700Z", "m", 60, None), V("M17 86V74C36 62 50 82 66 70C76 63 84 64 91 68V86Z", "g", 0, 90)],
    maps=[V(poly((4, 58), (36, 48), (36, 94), (4, 104)), "g", -17, 0), V(poly((36, 48), (72, 58), (72, 104), (36, 94)), "m", 16, 0), V(poly((72, 58), (104, 48), (104, 94), (72, 104)), "o", -17, 0), V(L("M8 90C22 72 30 90 44 80S70 94 82 78S96 70 100 60", "a", 5.5), "b", 0, None), V(PIN, "c", 90, 30), *fan(54, 33, 15, 8, ("m", "e"), 0, 0, 0)],
    calendar=[V(rr(4, 13, 100, 91, 7), "m", 0, 90), V("M11 13H97C101 13 104 16 104 20V38H4V20C4 16 7 13 11 13Z", "c", 0, 90), V(rr(25, 3, 10, 22, 4), "e", 90, None), V(rr(73, 3, 10, 22, 4), "e", 90, None), *[V(box(11 + 21.500 * i, 43 + 18.500 * j, 21.500, 18.500), "g" if (i, j) == (2, 1) else ("o" if (i + j) % 2 else "m"), 90 * ((i + j) % 2), 45, .8) for j in range(3) for i in range(4)]],
    clock=[V("M2 92C2 84 14 84 20 74C28 58 28 12 54 12S80 58 88 74C94 84 106 84 106 92V94H2Z", "w", 0, 90), V(rr(0, 92, 108, 11, 3), "c", 0, 90), *fan(54, 47, 27, 12, ("m", "o"), 0, 0, 0), V(disc(54, 47, 17), "m", 20, 60), V(L("M54 48V34M54 48L63 53", "a", 4.4), "e", 0, None), V(F("M30 84C38 74 70 74 78 84Z"), "o", 0, 270)],
    # a violin, of what else
    music=[V(vio("M-5.5 -56H5.5V6H-5.5Z"), "e", 90, None), V(vio("M-8 -62C-8 -68 8 -68 8 -62L6 -48H-6Z"), "w", 90, 90), *[V(vio(L(f"M{-a} {b}H{a}", "a", 4)), "w", 0, None) for a, b in ((14, -59), (13, -51))], V(vio("M0 -14C10 -20 24 -16 24 -4C24 6 17 8 17 16C17 24 29 26 29 41C29 56 14 60 0 60S-29 56 -29 41C-29 26 -17 24 -17 16C-17 8 -24 6 -24 -4C-24 -16 -10 -20 0 -14Z"), "c", 90, 60), V(vio(F("M0 -20H40V70H0Z", clip="M0 -14C10 -20 24 -16 24 -4C24 6 17 8 17 16C17 24 29 26 29 41C29 56 14 60 0 60S-29 56 -29 41C-29 26 -17 24 -17 16C-17 8 -24 6 -24 -4C-24 -16 -10 -20 0 -14Z")), "o", 90, 60), V(vio("M-5.500 -30H5.500L6.500 16H-6.500Z"), "e", 90, None), V(vio(box(-10, 24, 20, 4)), "m", 0, None), V(vio("M-5 36H5L8 54H-8Z"), "e", 90, None), *[V(vio(L(f"M{a * 14} 16C{a * 10} 22 {a * 18} 28 {a * 14} 34", "a", 2.8)), "e", 90, None) for a in (-1, 1)]],
    weather=[*[V(G([F("M61 17L68 4L75 17Z")], turn=q, at=(68, 43)), "o", 0, 270) for q in range(-90, 151, 30)], *fan(68, 43, 24, 12, ("o", "m"), 0, 0, 1), V("M27 100C11 100 2 90 2 78S12 57 27 57C31 41 43 32 58 32C74 32 85 43 88 59C99 60 106 68 106 79S97 100 84 100Z", "b", 0, 90), V("M27 100C11 100 2 90 2 78C14 72 24 84 38 78S62 66 76 76S98 80 106 79C106 91 97 100 84 100Z", "m", 0, 90)],
    settings=[*[V(G([F("M43 23L46 3H62L65 23Z")], turn=q), "w" if q % 90 else "c", 90, 90) for q in range(0, 360, 45)], *fan(54, 54, 37, 8, ("o", "w"), 0, 22.5), V(disc(54, 54, 21), "m", 30, 60), X(disc(54, 54, 11))],
    store=[V(box(11, 46, 86, 57), "o", 0, 90), V(box(59, 58, 26, 45), "b", 90, 0), V(disc(80, 81, 2.4), "m", 0, None), V(box(20, 58, 29, 25), "m", 45, 45), V(box(33, 58, 3.5, 25), "w", 90, None), V(box(20, 69, 29, 3.5), "w", 0, None), *[V(poly((16 + 15.200 * i, 6), (31.200 + 15.200 * i, 6), (2 + 20.800 * (i + 1), 40), (2 + 20.800 * i, 40)), "cm"[i % 2], 90, 90) for i in range(5)], *[V(f"M{f(2 + 20.8 * i)} 40H{f(22.8 + 20.8 * i)}C{f(22.8 + 20.8 * i)} 56 {f(2 + 20.8 * i)} 56 {f(2 + 20.8 * i)} 40Z", "cm"[i % 2], 0, 90) for i in range(5)]],
    health=[V("M54 102C26 82 4 62 4 38C4 18 18 7 33 7C43 7 50 13 54 23Z", "c", 50, 20), V("M54 102C82 82 104 62 104 38C104 18 90 7 75 7C65 7 58 13 54 23Z", "c", -50, 160), V(L("M8 55H32L42 37L56 76L67 55H100", "a", 7.5), "m", 0, None)],
    # a bowl of fruit
    food=[V(disc(33, 38, 19), "c", 60, 60), V(disc(80, 42, 17), "g", 30, 60), V(at_(57, 36, 8, put(FRUIT, -30, -34, .56)), "o", 90, 40), V(L("M60 11L62 4", "a", 4.4), "w", 90, None), V(L("M33 20L36 11", "a", 4.4), "w", 90, None), V("M3 52H105C105 78 88 94 70 97H38C20 94 3 78 3 52Z", "w", 0, 90), V("M3 52H105C105 57 104.400 61 103.300 65H4.700C3.600 61 3 57 3 52Z", "m", 0, None), *[V(poly((4.700 + 9.900 * i, 65), (14.600 + 9.900 * i, 65), (9.650 + 9.900 * i, 73)), "o", 90, None) for i in range(1, 9)], V(rr(34, 96, 40, 8, 2), "c", 0, 90)],
    home=[V(box(76, 12, 14, 34), "c", 0, 0), V(poly((15, 48), (54, 14), (93, 48), (93, 103), (15, 103)), "m", 0, 90), V(poly((54, 2), (108, 48), (98, 58), (54, 21)), "w", 40, 130), V(poly((54, 2), (0, 48), (10, 58), (54, 21)), "w", -40, 50), V("M54 103V72C54 60 78 60 78 72V103Z", "c", 90, 0), V(disc(73, 86, 2.4), "m", 0, None), V(box(23, 62, 23, 23), "b", 45, 45), V(box(33, 62, 3, 23), "o", 90, None), V(box(23, 72, 23, 3), "o", 0, None), V(disc(54, 40, 7.5), "g", 0, 60)],
    # a dog
    pets=[V("M28 12C42 4 66 4 80 12C90 22 90 46 86 64C82 86 70 102 54 102S26 86 22 64C18 46 18 22 28 12Z", "o", 90, 90), V("M54 6C62 6 72 8 80 12C90 22 90 46 86 64C80 58 66 52 64 38C62 26 58 14 54 6Z", "w", 70, 90), V("M54 40C60 52 78 58 78 76C78 92 68 102 54 102S30 92 30 76C30 58 48 52 54 40Z", "m", 90, 90), V("M28 10C12 8 0 24 2 48C4 62 14 70 20 62C28 50 26 28 34 14Z", "c", 80, 90), V("M80 10C96 8 108 24 106 48C104 62 94 70 88 62C80 50 82 28 74 14Z", "c", 100, 90), V("M42 66C42 60 66 60 66 66C66 74 58 78 54 78S42 74 42 66Z", "e", 0, None), V(L("M54 77V86M54 86C50 93 43 93 40 89M54 86C58 93 65 93 68 89", "a", 3.2), "e", 0, None), V(disc(38, 44, 5.4), "e", 0, None), V(disc(71, 44, 5.4), "e", 0, None), V(disc(36.500, 42.500, 1.8), "m", 0, None), V(disc(69.500, 42.500, 1.8), "m", 0, None)])


def inlay(job, px, dark):
    n = 2 * px if px < 300 else round(1.5 * px); c, a = laid(THINGS_[job], n); return done(c, np.clip(blur(a, .45 * n / 108), 0, 1), px)


STYLE = dict(name="Inlaid Wood", halo=.95, has=tuple(THINGS_), draw=inlay)
