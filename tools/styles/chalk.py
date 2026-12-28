"""Five Chalks: what a teacher or a child draws on a board. Every thing stands on its own piece of slate; areas are hatched with the side of the chalk, all strokes one way and slate between them; the outline is one firm, uneven line; dust has fallen below.
  A(shape, chalk, way, gap)   a hatched area without an outline; a gap of 40 fills it
  S(shape, chalk, way, gap, line)   the same with a firm outline, white if nothing else is said
  K(line, chalk, width)       a firm line
  X(shape)                    wiped down to the slate"""
from quiet import *

A = lambda d, c, way=-58, gap=6.4: ("a", d, c, way, gap)
O_ = lambda d, c="w", w=3.9: ("o", d, c, w)
S = lambda d, c, way=-58, gap=6.4, line="w", w=3.9: [("x", d), A(d, c, way, gap), O_(d, line, w)]
K = lambda d, c="w", w=5.0: ("k", L(d, "a", w) if isinstance(d, str) else d, c)
X = lambda d: ("x", d)
CHALK = dict(w="#FFFDF4", y="#FFDA45", p="#FF86AC", b="#6CC4FF", g="#86E57C")
SLATE, SLATE2 = hx("#1F332E"), hx("#2F473F")
SIZE = .865
LESS = dict(notes=.93, recipes=.92, tickets=.95, assistant=.93, plants=.94)      # these reach farther out than others


def shape(d, n, dx=None, dy=None, less=1):
    m = mask([G([F(d) if isinstance(d, str) else d], size=SIZE * less)], n)
    if dx is None: return m
    y, x = np.mgrid[:n, :n]; return np.asarray(m)[np.clip(y + dy, 0, n - 1).astype(int), np.clip(x + dx, 0, n - 1).astype(int)]


def even(q):
    o = np.sort(q[::5, ::5].ravel()); return np.interp(q, o, np.linspace(0, 1, len(o))).astype(np.float32)


def hatch(n, way, gap, seed):
    """Strokes side by side with the broad chalk, each a little off, of its own width and pressure: 0 between them, up to 1 in them."""
    u = n / 108; y, x = np.mgrid[:n, :n].astype(np.float32) / u - 54; t = math.radians(way); along = x * math.cos(t) + y * math.sin(t); across = -x * math.sin(t) + y * math.cos(t); r = np.random.default_rng(seed); wob = noise(n, seed + 40, n / 3, n / 3) - .5
    q = (across + 5.0 * wob + 90) / gap; i = np.floor(q).astype(int); f_ = q - i; k = 200; wide, off, hard, lean = r.uniform(.60, .80, k), r.uniform(-.08, .08, k), r.uniform(.78, 1.0, k), r.uniform(-.0022, .0022, k); i = np.clip(i, 0, k - 1)
    d = np.abs(f_ - .5 - off[i] - lean[i] * along) * 2; return (np.clip((wide[i] - d) * gap * .55 + .5, 0, 1) * hard[i]).astype(np.float32)


def school(parts, n, less=1):
    u = n / 108; flat = []
    for o in parts: flat += o if isinstance(o, list) else [o]
    grit = even(.55 * noise(n, 71, n / 62, n / 62) + .55 * noise(n, 72, n / 36, n / 36) + .15 * noise(n, 73, n / 130, n / 130)); gx, gy = (noise(n, 74, n / 9, n / 9) - .5) * 3.4 * u, (noise(n, 75, n / 9, n / 9) - .5) * 3.4 * u
    body = np.zeros((n, n), np.float32); dust = np.zeros((n, n, 3), np.float32); cov = np.zeros((n, n), np.float32); fall = np.zeros((n, n, 3), np.float32); ms = [shape(o[1], n, gx, gy, less) for o in flat]
    for m in ms: body = np.maximum(body, m)
    a = np.clip((blur(around(body, 4.6 * u), 1.5 * u) - .5) * 3.2 * u + .5, 0, 1); swell = even(noise(n, 76, n / 7, n / 7))
    for i, (o, m) in enumerate(zip(flat, ms)):
        kind = o[0]
        if kind == "x": w_ = np.clip(around(m, .8 * u), 0, 1); cov = cov * (1 - w_); dust = dust * (1 - w_)[..., None]; continue
        c = hx(CHALK[o[2]])
        if kind == "a":
            h = hatch(n, o[3], o[4], 11 + i) if o[4] < 40 else np.float32(.90); q = np.clip((h * 1.06 - grit * .80) * 3.2 + .06, 0, 1) * m; q = np.maximum(q, .17 * blur(m, 1.2 * u) * m)
        else:
            if kind == "o": w_ = o[3] * u * .5; m = np.clip(np.clip(around(m, w_), 0, 1) - np.clip(1 - around(1 - m, w_), 0, 1), 0, 1); free = np.clip(around(m, .9 * u), 0, 1); cov = cov * (1 - free * .75); dust = dust * (1 - free * .75)[..., None]
            else: free = np.clip(around(m, 1.3 * u), 0, 1); cov = cov * (1 - free); dust = dust * (1 - free)[..., None]
            core = blur(m, 1.0 * u); q = np.clip((core * (.74 + .40 * swell) - grit * .74) * 3.6 + .10, 0, 1) * m
        dust = dust * (1 - q[..., None]) + c * q[..., None]; cov = cov * (1 - q) + q
    # dust falls: a pale veil under everything that was pressed, and single crumbs
    veil, tint = np.zeros((n, n), np.float32), np.zeros((n, n, 3), np.float32)
    for k, much in ((2, .5), (5, .34), (8, .2)): veil = np.maximum(veil, blur(np.roll(cov, round(k * u), 0), 1.6 * u) * much); tint += np.roll(dust, round(k * u), 0) * much
    tint = np.stack([blur(tint[..., q], 2 * u) for q in range(3)], -1); tint = tint / np.maximum(tint.max(-1, keepdims=True), 1e-3); crumbs = np.clip((veil * 1.5 - .62 * even(noise(n, 77, n / 75, n / 75)) - .16) * 5, 0, 1)
    old = np.clip(noise(n, 5, n / 3, n / 5) * .6 + noise(n, 6, n / 9, n / 9) * .4, 0, 1); s = SLATE + (SLATE2 - SLATE) * old[..., None]; s = s * (1 - .20 * veil[..., None]) + tint * .20 * veil[..., None]; s = s * (1 - .55 * crumbs[..., None]) + tint * .55 * crumbs[..., None]
    b = blur(a, .9 * u); edge = np.clip((b - np.roll(b, (round(1.3 * u), round(.9 * u)), (0, 1))) * 1.5, -1, 1) * a; s = s + np.clip(edge, 0, 1)[..., None] * .26 - np.clip(-edge, 0, 1)[..., None] * .16
    return s, dust, cov, a


at_ = lambda X_, Y_, a, *l: G([F(d) if isinstance(d, str) else d for d in l], turn=a, at=(0, 0), move=(X_, Y_))
ell = lambda x, y, a, b: f"M{x - a} {y}A{a} {b} 0 1 1 {x + a} {y}A{a} {b} 0 1 1 {x - a} {y}Z"

THINGS_ = dict(
    # two tins and a string
    phone=[K("M31 62C40 98 60 20 78 47", "y", 4.2), S("M4 22L40 12L49 50L13 60Z", "b", 70), S(tilt(-15, ell(22, 17, 18.6, 6.5), at=(22, 17)), "b", 10, 40), K("M9 40L44 30.500", "w", 3.6), S("M64 58L100 48L106 88L72 98Z", "p", 70), S(tilt(-15, ell(82, 53, 18.600, 6.5), at=(82, 53)), "p", 10, 40), K("M69 78L103 68.500", "w", 3.6)],
    # two who talk
    messages=[S("M56 42H94C101 42 104 46 104 52V78C104 85 100 88 94 88H92L95 104L76 88H56C49 88 46 84 46 78V52C46 46 49 42 56 42Z", "p"), S("M16 5H70C79 5 84 10 84 18V50C84 58 79 63 70 63H40L18 82L21 63H16C8 63 4 58 4 50V18C4 10 8 5 16 5Z", "b"), *[K(F(disc(x, 34, 5)), "w") for x in (25, 44, 63)]],
    # a paper plane
    mail=[S("M4 50L104 8L78 96L50 70Z", "w", -24, 7), S("M50 70L104 8L42 62L40 98Z", "b", -50, 5.6), K("M4 50L42 62M40 98L58 78", "w", 4.4), K("M6 72L28 76M4 86L30 88M14 100L32 99", "y", 4.6)],
    # a pinhole camera out of a box
    camera=[S("M8 40L30 22H104L84 40Z", "y", -30), S("M84 40L104 22V74L84 96Z", "y", 80, 5.4), S("M8 40H84V96H8Z", "g"), S(disc(46, 68, 20), "b", 20), S(disc(46, 68, 8.5), "w", 20, 40), K("M18 50H26", "p", 6), S("M46 22V10H66V22Z", "p")],
    # a picture hung on a nail
    photos=[K("M20 38L54 8L88 38", "y", 4.2), K(F(disc(54, 8, 4.4)), "w"), S("M6 38H102V102H6Z", "p", -58, 6), S("M18 50H90V90H18Z", "b", 0, 6), S(disc(74, 62, 7), "y", -58, 40, "y"), S("M18 90L40 60L54 78L64 68L82 90Z", "g", -58, 5.4)],
    # a map with a way to the cross
    maps=[S("M4 26L36 14V88L4 102Z", "g", -58, 6.4), S("M36 14L72 28V102L36 88Z", "b", -58, 6.4), S("M72 28L104 14V88L72 102Z", "g", -58, 6.4), K("M14 80C20 70 26 78 31 68M42 62C48 52 56 66 65 56", "y", 5.4), K("M80 38L97 54M96 34L81 58", "p", 8)],
    # a leaf from the block, with days crossed out
    calendar=[S("M10 16H98V90L84 102H10Z", "w", -58, 12), A("M10 16H98V38H10Z", "p", 4, 6), O_("M10 16H98V38H10Z"), K("M30 7V24M78 7V24", "y", 7), K("M22 50L34 62M34 50L22 62M46 50L58 62M58 50L46 62M22 76L34 88M34 76L22 88", "b", 5), S(disc(76, 68, 14), "y", -58, 5.4, "y")],
    # a tower with its clock
    clock=[S("M54 2L88 32H20Z", "p", -40), S("M26 32H82V104H26Z", "b"), S(disc(54, 58, 21), "w", 30, 40), K("M54 60V46M54 60L64 65", "y", 5), S("M45 104V92C45 84 63 84 63 92V104Z", "y", 80, 5)],
    # a drum with two sticks
    music=[K("M12 6L48 30M96 6L60 30", "y", 6), K(F(disc(50, 31, 5)), "w"), K(F(disc(58, 31, 5)), "w"), S("M8 48V88C8 108 100 108 100 88V48Z", "p", 90), S(ell(54, 47, 46, 15), "w", 0, 7), K("M10 60L24 98L40 66L54 103L68 66L84 98L98 60", "y", 4.4)],
    # a child's sun with a spiral, and rain
    weather=[*[S(G([F("M58 14L66 1L74 14Z")], turn=q, at=(66, 42)), "y", 0, 40, "y", 3) for q in range(-120, 181, 40)], S(disc(66, 42, 25), "y", -58, 6, "y"), K("M66 43C70 38 62 34 58 40C54 50 68 56 75 48C82 36 70 26 58 28", "w", 4.4), S("M20 86C2 86 0 66 14 63C14 48 34 44 42 56C56 50 68 60 64 70C74 74 70 87 58 86Z", "w", -58, 7.5), K("M20 94L17 103M38 94L35 103M56 94L53 103", "b", 5.6)],
    # a spanner and a nut
    settings=[S(tilt(42, "M42 34C30 26 32 6 45 2V20L54 26L63 20V2C76 6 78 26 66 34V74C78 82 76 102 63 106V88L54 82L45 88V106C32 102 30 82 42 74Z"), "b", 10), S("M80 66L96 66L104 80L96 94H80L72 80Z", "y", -58, 5.4), X(disc(88, 80, 6)), O_(disc(88, 80, 6), "w", 3.8)],
    # a stall with apples
    store=[S("M12 60H96V100H12Z", "y", 90, 8), *[S(disc(x, 57, 11), "p", -58, 5, "p") for x in (28, 54, 80)], K("M28 47L31 41M54 47L57 41M80 47L83 41", "g", 4.6), K("M14 40V60M94 40V60", "w", 5), S("M14 6H94L106 32C104 44 88 44 84 34C80 44 64 44 60 34H48C44 44 28 44 24 34C20 44 4 44 2 32Z", "g", 80, 9), K("M12 80H96", "w", 4)],
    # a heart with a plaster
    health=[S("M54 101C24 82 5 62 5 38C5 18 18 8 32 8C43 8 50 14 54 24C58 14 65 8 76 8C90 8 103 18 103 38C103 62 84 82 54 101Z", "p", -58, 6.4), S(tilt(-32, rr(18, 40, 72, 27, 13)), "y", 58, 6), S(tilt(-32, rr(41, 41.500, 26, 24, 3)), "w", 0, 40), *[K(F(disc(54 + a, 54 + b, 2.1)), "p") for a, b in ((-5, -3), (3, -7), (-2, 6), (6, 2))]],
    # soup
    food=[K("M34 6C26 16 42 22 34 32M54 4C46 14 62 22 54 32M74 6C66 16 82 22 74 32", "w", 5), S("M4 46H104C104 74 88 92 74 96V104H34V96C20 92 4 74 4 46Z", "b", -58, 6.4), S(ell(54, 46, 50, 10), "y", 0, 5, "w"), *[K(F(disc(a, b, 4.6)), "p") for a, b in ((22, 66), (38, 72), (54, 74), (70, 72), (86, 66))]],
    # a tree house
    home=[S("M44 60H64L68 106H40Z", "y", 86, 5.4), S("M22 72C2 72 0 50 14 44C8 26 26 14 38 20C46 2 70 4 74 20C92 14 104 32 96 46C110 56 102 74 86 72Z", "g", -58, 7.5), S("M34 42H76V78H34Z", "w", 90, 40), A("M34 42H76V78H34Z", "p", 90, 7), O_("M34 42H76V78H34Z"), S("M55 20L86 44H24Z", "b", -40, 5.6), S("M48 78V60H62V78Z", "y", 0, 5), K("M78 80V106M92 78V106M78 88H92M78 97H92", "w", 4)],
    # a cat of few lines
    pets=[K("M80 92C104 96 108 72 96 62C88 56 90 46 98 46", "y", 6), S("M22 6L38 20H54L70 6L72 36C70 46 66 50 62 53C78 64 84 84 80 102H16C10 84 16 64 30 53C24 50 20 46 20 36Z", "y", -58, 7), X(disc(35, 33, 6.4)), X(disc(57, 33, 6.4)), K(F(disc(35, 33, 4.6))), K(F(disc(57, 33, 4.6))), K("M46 41L42 45M46 41L50 45", "p", 4.4), K("M30 42L10 38M30 46L11 49M62 42L82 38M62 46L81 49", "w", 3.4), K("M40 102V84M56 102V84", "w", 4.4)])


bar = lambda x, y, w, h: f"M{x} {y}H{x + w}V{y + h}H{x}Z"
THINGS_.update(
    # a reel with its strip of film
    video=[S("M40 82H104V104H40Z", "b", 90, 40), K("M50 88V98M62 88V98M74 88V98M86 88V98M97 88V98", "w", 4.4), S(disc(46, 48, 43), "y"), *[S(disc(46 + 23 * math.sin(a * math.pi / 2), 48 - 23 * math.cos(a * math.pi / 2), 9.5), "p", -58, 40) for a in range(4)], K(F(disc(46, 48, 4.4)), "w")],
    # the globe of the first lesson, with its net
    browser=[S(disc(54, 54, 48), "b", 0, 7), K("M54 6V102M54 6C20 28 20 80 54 102M54 6C88 28 88 80 54 102M7 54H101M14 30C38 40 70 40 94 30M14 78C38 68 70 68 94 78", "w", 3.8), S("M60 60L104 76L86 84L78 104Z", "y", -58, 5)],
    # a cabinet with an open drawer
    files=[S("M18 4H90V104H18Z", "g", 90, 7), S("M10 38H98V70H10Z", "y", 0, 6.4), S("M22 30L28 20H58L62 30V38H22Z", "w", -58, 40), K("M42 54H66M44 18H64M42 88H66", "w", 5.4)],
    # a sheet on a pin, and a pencil
    notes=[S(tilt(-5, "M12 14H84V80L64 100H12Z"), "y", -58, 8), S(tilt(-5, "M84 80H64V100Z"), "w", -58, 40), K(tilt(-5, L("M24 40H70M24 56H62M24 72H50", "a", 5)), "w"), S(disc(46, 14, 9), "p"), S(at_(84, 62, 28, "M-8 -40H8V24L0 40L-8 24Z"), "b", 90, 5), K(at_(84, 62, 28, L("M-8 24H8M-8 -28H8", "a", 3.4)), "w")],
    # an abacus
    calculator=[S("M4 6H104V102H4ZM15 17V91H93V17Z", "b", -58, 6), K("M16 32H92M16 54H92M16 76H92", "w", 3.6), *[K(F(ell(x, y, 5.6, 8.6)), c) for y, c, l in ((32, "p", (26, 41, 82)), (54, "y", (26, 67, 82)), (76, "g", (26, 41, 56))) for x in l]],
    # noughts and crosses
    games=[K("M37 6V102M71 6V102M6 37H102M6 71H102", "w", 5.6), K("M12 12L29 29M29 12L12 29M46 46L63 63M63 46L46 63M80 12L96 29M96 12L80 29", "p", 7), *[K(O(x, y, 9.5, "a", 6.4), "y") for x, y in ((54, 20), (20, 88), (20, 54))], K("M80 80L97 97M97 80L80 97", "p", 7)],
    # a card with a little man
    contacts=[S("M4 18H104V94H4Z", "g", -58, 7), S("M12 26H50V86H12Z", "w", 90, 40), K(O(31, 42, 7.5, "a", 4.8), "p"), K("M31 51V68M20 58H42M31 68L23 80M31 68L39 80", "p", 5), K("M60 40H94M60 56H94M60 72H82", "w", 5)],
    # a purse with coins
    wallet=[S(disc(34, 20, 13), "y", -58, 5), S(disc(62, 15, 12), "y", -58, 5), S("M22 42C6 58 2 76 8 90C14 106 94 106 100 90C106 76 102 58 86 42Z", "p"), S("M18 30H90V45H18Z", "w", 0, 40), K(F(disc(47, 30, 6)), "y"), K(F(disc(61, 30, 6)), "y"), K("M34 60C32 70 32 78 34 88M74 60C76 70 76 78 74 88", "w", 4)],
    # a safe
    bank=[S("M16 92H34V104H16ZM74 92H92V104H74Z", "w", -58, 40), S("M6 6H102V94H6Z", "b"), S("M18 18H90V82H18Z", "g", -58, 6.4), S(disc(56, 50, 18), "y", 20, 5), K("M56 38V62M44 50H68", "w", 5), K("M28 38V62", "w", 5.6)],
    # a basket with bread
    shopping=[S(at_(38, 34, -28, "M-11 -26C-11 -34 11 -34 11 -26V30H-11Z"), "y", 10, 6), S(at_(72, 34, 24, "M-10 -14C-10 -24 10 -24 10 -14V26H-10Z"), "g", 10, 6), K("M14 56C14 2 94 2 94 56", "w", 6), S("M4 52H104L92 104H16Z", "p", 90, 8), K("M9 70H99M13 87H95", "w", 4.4)],
    # an airplane from the side
    flights=[S("M62 48L86 14H98L88 48Z", "p"), S("M8 24H22L38 48H18Z", "p"), S("M12 44H82C96 44 106 54 106 62C106 70 96 74 84 74H28C16 74 10 60 12 44Z", "w", 0, 7), S("M44 62H74L48 100H34Z", "p"), *[K(F(disc(x, 55, 4)), "b") for x in (38, 51, 64)], K("M84 48C86 58 94 60 104 59", "b", 4.4)],
    # a palm on an island
    travel=[S("M50 88C46 66 48 50 56 34L64 37C58 54 58 68 62 88Z", "y", 0, 5), S("M58 36C46 20 24 18 12 36C28 32 42 36 58 36Z", "g", 60, 5), S("M58 36C54 16 38 2 18 6C34 14 42 24 58 36Z", "g", 60, 5), S("M58 36C62 14 82 2 100 12C82 16 70 24 58 36Z", "g", -20, 5), S("M58 36C76 24 98 30 104 48C88 40 74 38 58 36Z", "g", -20, 5), S("M10 92C26 76 84 76 98 92Z", "y", 0, 5), K("M4 98C12 92 18 104 28 98S46 104 56 98S74 104 84 98S98 104 104 98", "b", 6)],
    # a car as children draw it
    car=[S("M28 46L40 18H72L88 46Z", "w", -58, 9), S("M8 46H98C104 46 105 50 105 56V78H3V56C3 50 4 46 8 46Z", "p"), K("M57 20V46", "w", 4), S(disc(27, 80, 15), "b", -58, 5), S(disc(81, 80, 15), "b", -58, 5), K(F(disc(27, 80, 4)), "w"), K(F(disc(81, 80, 4)), "w"), K(F(disc(96, 60, 4)), "y")],
    # a steam engine
    train=[K("M20 14C26 4 36 14 44 6C52 0 60 8 70 4", "w", 6), S("M62 24H104V82H62Z", "p"), S("M72 34H94V54H72Z", "y", 0, 5), S("M10 44H62V82H10Z", "b", 0, 6.4), S("M16 24H36L32 44H20Z", "g", 0, 5), S("M10 70L2 90H20Z", "y", -58, 5), *[S(disc(x, 88, y), "w", -58, 40) for x, y in ((32, 12), (57, 12), (86, 16))], *[K(F(disc(x, 88, 4)), "p") for x in (32, 57, 86)]],
    # a bicycle
    fitness=[K(O(25, 73, 21, "a", 6), "w"), K(O(83, 73, 21, "a", 6), "w"), K("M25 73L42 40H74L54 73ZM42 40L54 73M74 40L83 73", "p", 6), K("M40 40L36 27M26 26H46", "y", 6.4), K("M74 40L70 22H84C92 22 92 32 86 33", "y", 6), K(F(disc(54, 73, 6)), "b")],
    # a folded paper
    news=[S("M6 12H84V100H6Z", "w", -58, 11), S("M84 34H102V88C102 104 84 104 84 90Z", "y", 0, 6), S("M16 24H74V40H16Z", "p", 0, 5), S("M16 50H42V74H16Z", "b", -58, 5), K("M52 53H74M52 64H74M52 75H74M17 87H74", "w", 4)],
    # an open book
    books=[S("M54 26C40 12 20 10 4 16V92C20 86 40 88 54 100C68 88 88 86 104 92V16C88 10 68 12 54 26Z", "b", 0, 7), K("M54 26V100", "w", 4.6), K("M15 32C26 29 36 32 44 38M15 48C26 45 36 48 44 54M15 64C26 61 36 64 44 70", "y", 4.6), S("M70 30H90V72L80 62L70 72Z", "p", 90, 5)],
    # a cassette
    recorder=[S("M4 18H104V92H4Z", "p", -58, 7), S("M14 28H94V64H14Z", "y", 0, 6), S(disc(34, 46, 10.5), "w", -58, 40), S(disc(74, 46, 10.5), "w", -58, 40), K("M46 46H62", "w", 5), S("M26 92L33 74H75L82 92Z", "b", 0, 5)],
    # headphones, with what comes out of them
    podcasts=[K("M16 62C12 -10 96 -10 92 62", "w", 8), S("M6 58C6 52 28 50 30 56V94C28 102 10 100 6 92Z", "b", 0, 6), S("M102 58C102 52 80 50 78 56V94C80 102 98 100 102 92Z", "b", 0, 6), K("M42 70V84M54 58V96M66 70V84", "p", 6)],
    # a radio for the beach
    radio=[K("M78 36L98 6", "w", 5), K(F(disc(98, 6, 4.6)), "p"), K("M20 36V24C20 18 24 18 28 18H58C64 18 66 20 66 26V36", "w", 5.4), S("M4 36H104V100H4Z", "g"), S(disc(33, 68, 21), "y", 20, 6), K(O(33, 68, 9, "a", 4), "w"), S("M64 48H94V64H64Z", "w", 90, 40), K("M80 48V64", "p", 4.4), K(F(disc(69, 82, 5.4)), "p"), K(F(disc(88, 82, 5.4)), "p")],
    # a set with a wire for the picture
    tv=[K("M54 28L30 6M54 28L80 4", "w", 5), S("M4 28H104V94H4Z", "y"), S("M14 38H76V84H14Z", "b", 0, 6), S(disc(60, 50, 6), "y", 0, 40, "y"), S("M18 82L34 58L46 72L54 64L70 82Z", "g", -58, 5), K(F(disc(90, 46, 5.4)), "p"), K(F(disc(90, 62, 5.4)), "p"), K("M84 78H96", "w", 4.4), K("M24 95L18 105M84 95L90 105", "w", 5.6)],
    # two blocks with letters
    translate=[S("M40 44L54 32H106L94 44Z", "y", 0, 5), S("M94 44L106 32V84L94 98Z", "y", 90, 5), S("M40 44H94V98H40Z", "p", -58, 8), X(bar(56, 50, 35, 45)), K(abc(74, 74, .98, 6.4), "w"), S("M4 16L16 5H68L58 16Z", "g", 0, 5), S("M4 16H58V72H4Z", "b", -58, 8), X(rr(8, 20, 46, 48, 4)), K(wen(31, 45, .88, 5.6), "w")],
    # the board on its easel
    school=[K("M30 70L16 105M78 70L92 105M54 70V98", "y", 6.4), S("M4 10H104V76H4Z", "y", 0, 5), X("M13 19H95V67H13Z"), O_("M13 19H95V67H13Z"), K("M28 34V54M42 44H54M48 38V50M68 35C76 30 82 38 76 44L67 54H81", "w", 5), S("M36 76H74V84H36Z", "w", 0, 40), K("M46 73H58", "p", 6)],
    # a jar with brushes and a pencil
    drawing=[S(at_(28, 32, -16, "M-7 -24L0 -34L7 -24V34H-7Z"), "y", 90, 5), S(at_(54, 30, 0, "M-7 -10C-10 -22 0 -26 0 -30C2 -26 10 -22 7 -10V34H-7Z"), "p", 90, 5), S(at_(80, 32, 16, "M-8 -26H8V34H-8Z"), "g", 90, 5), K("M21 13L34 10M46 20H62", "w", 3.8), S("M16 50H92L86 104H22Z", "b", -58, 7), K("M20 68H88", "w", 5)],
    # an egg in its pan
    recipes=[S(at_(80, 82, -45, "M-7 0H7V36C7 42 -7 42 -7 36Z"), "p", 90, 5), S(disc(46, 46, 42), "b", -58, 7), S("M40 18C54 10 72 20 70 36C82 46 72 66 58 64C48 78 22 72 24 54C10 42 24 22 40 18Z", "w", -58, 9), S(disc(47, 43, 12), "y", -58, 4.6, "y")],
    # a mug
    coffee=[K("M32 6C24 14 40 20 32 28M54 6C46 14 62 20 54 28", "w", 5.4), K("M80 50C108 42 108 88 80 82", "p", 8), S("M8 38H80V92C80 100 76 104 68 104H20C12 104 8 100 8 92Z", "p", 90, 8), S(ell(44, 39, 36, 8), "y", 0, 40), S("M30 62C36 56 42 60 44 66C46 60 52 56 58 62C62 70 52 80 44 86C36 80 26 70 30 62Z", "w", -58, 40)],
    tickets=[S(tilt(-12, TICKET), "y"), K(tilt(-12, L("M36 32V40M36 50V58M36 68V76", "a", 5)), "w"), S(tilt(-12, star5(68, 54, 20, 9)), "p", -58, 5)],
    # a torch and its rays
    flashlight=[S(at_(40, 68, 45, "M-10 -10H10V44H-10Z"), "b", 90, 6), S(at_(40, 68, 45, "M-20 -36H20L10 -10H-10Z"), "p", 0, 5), K("M64 25L68 6M76 32L96 14M83 44L102 40", "y", 7), K(at_(40, 68, 45, L("M0 6V20", "a", 6)), "w")],
    # the rose of the winds
    compass=[S("M43 2H65V18H43Z", "y", 0, 40), S(disc(54, 61, 44), "b", 0, 6.4), X(disc(54, 61, 31)), O_(disc(54, 61, 32)), K("M54 34V38M54 84V88M27 61H31M77 61H81", "y", 5), S(at_(54, 61, 42, "M0 -27L10 0H-10Z"), "p", 0, 40, "p"), S(at_(54, 61, 42, "M0 27L10 0H-10Z"), "w", 0, 40), K(F(disc(54, 61, 3.6)), "b")],
    scanner=[K("M6 26V6H26M82 6H102V26M102 82V102H82M26 102H6V82", "y", 7.4), S("M26 16H70L82 28V92H26Z", "w", -58, 10), K("M38 32H60M38 78H70", "b", 5), S("M6 48H102V61H6Z", "p", 0, 40)],
    # a big key on its ring
    passwords=[K(O(84, 24, 17, "a", 5.4), "w"), S(at_(62, 46, 45, "M-7 10H7V62H-7ZM7 34H22V46H7ZM7 52H18V62H7Z"), "y", 0, 5), S(at_(62, 46, 45, disc(0, -6, 25)), "y", 0, 6), X(at_(62, 46, 45, disc(0, -10, 9))), O_(at_(62, 46, 45, disc(0, -10, 9)))],
    security=[K("M28 50V34C28 0 80 0 80 34V50", "w", 9.5), S("M10 46H98V104H10Z", "y"), X(disc(54, 68, 10)), X("M50 70H58L62 92H46Z"), O_("M49 77C38 68 44 57 54 57S70 68 59 77L63 92H45Z")],
    # a robot out of boxes
    assistant=[K("M54 20V8", "w", 5), K(F(disc(54, 7, 5.6)), "p"), K("M22 74L6 62V48M86 74L102 62V48", "y", 6.4), S("M24 20H84V58H24Z", "b", -58, 7), X(disc(41, 37, 8)), X(disc(67, 37, 8)), K(F(disc(41, 37, 5.4)), "y"), K(F(disc(67, 37, 5.4)), "y"), K("M44 51H64", "w", 4.4), S("M20 62H88V96H20Z", "p", -58, 7), K("M34 74H52M34 84H46", "w", 5), K(F(disc(70, 79, 6)), "g"), K("M38 98V105M70 98V105", "y", 7)],
    # a glass over an ant's way
    search=[S(at_(62, 62, -45, "M-8 12H8V54H-8Z"), "y", 0, 5), S(disc(42, 42, 38), "p", -58, 6), X(disc(42, 42, 27)), O_(disc(42, 42, 27)), A(disc(42, 42, 25), "b", -58, 8), K("M26 40C28 30 34 26 42 25", "w", 6)],
    # into the box
    downloads=[S("M4 56L22 44V56ZM104 56L86 44V56Z", "y", 0, 40), S("M12 56H96V104H12Z", "y", 90, 7), S("M42 4H66V36H84L54 70L24 36H42Z", "g"), K("M42 88H66", "w", 5)],
    # up on a ladder of its own
    cloud=[S("M26 84C4 86 -2 58 18 52C14 26 44 14 56 32C72 18 94 32 88 52C108 54 108 84 86 84Z", "b", -58, 8), S("M54 42L76 68H63V104H45V68H32Z", "w", 90, 40)],
    # two who hold hands
    people=[K(O(28, 22, 13, "a", 6), "w"), K(O(80, 30, 12, "a", 6), "w"), S("M28 38L46 78H10Z", "p"), S("M70 46H90V76H70Z", "b", -58, 6), K("M22 80V102M34 80V102", "p", 6), K("M74 78V102M86 78V102", "b", 6), K("M24 48L6 62M32 48L54 62L70 52M90 52L104 66", "w", 5.4)],
    # a flower in a pot
    plants=[K("M54 40V76", "g", 6.4), S("M54 68C44 50 28 50 20 56C26 70 42 74 54 68Z", "g", 0, 5), S("M54 68C64 50 80 50 88 56C82 70 66 74 54 68Z", "g", 0, 5), *[S(disc(54 + 16.5 * math.sin(a * math.pi / 3), 25 - 16.5 * math.cos(a * math.pi / 3), 9), "p", -58, 5) for a in range(6)], S(disc(54, 25, 9.5), "y", -58, 4.6), S("M22 74H86V84H80L74 104H34L28 84H22Z", "y", 90, 7)],
    # moon, star and a snore
    sleep=[S("M52 4C22 6 4 28 6 56C8 86 34 106 64 100C76 98 86 90 92 80C62 86 42 70 38 48C35 30 40 14 52 4Z", "y"), K("M62 14H82L62 36H82", "w", 6.4), K("M86 42H100L86 58H100", "w", 5.4), S(star5(66, 62, 12, 5.4), "p", -58, 40)],
    # a candle
    calm=[S("M54 2C70 20 70 38 54 40C38 38 38 20 54 2Z", "y", 90, 5, "y"), K("M54 30V48", "w", 4), S("M38 46H70V88H38Z", "p", -58, 6.4), K("M39 56C46 64 50 50 58 60S66 58 69 56", "w", 4), S("M12 88H96C94 100 84 104 74 104H34C24 104 14 100 12 88Z", "b", 0, 6), K("M22 24L12 18M86 24L96 18M20 44H8M88 44H100", "y", 5)],
    # a ball
    sports=[S(disc(54, 54, 48), "w", -58, 12), S("M54 33L74 48L66 71H42L34 48Z", "b", -58, 5), *[q for a in range(5) for q in (K(tilt(72 * a, L("M54 33V20", "a", 4.4))), S(tilt(72 * a, "M38 9C48 5 60 5 70 9L64 21H44Z"), "b", 0, 5))]],
    # a case for papers
    work=[K("M36 28V12H72V28", "w", 6.4), S("M4 28H104V100H4Z", "y"), S("M4 28H104V56L62 68H46L4 56Z", "g", 0, 6.4), S("M44 58H64V78H44Z", "p", -58, 40)],
    gifts=[S("M54 30C30 34 14 20 24 10C34 0 50 12 54 30Z", "y", 0, 5), S("M54 30C78 34 94 20 84 10C74 0 58 12 54 30Z", "y", 0, 5), S("M12 50H96V104H12Z", "p", -58, 7), S("M4 30H104V52H4Z", "b", -58, 7), S("M44 30H64V104H44Z", "y", 90, 6)],
    # what is done, and what is not
    tasks=[S("M10 4H98V104L82 98L68 104L54 98L40 104L26 98L10 104Z", "b", -58, 9), *[q for y in (15, 41, 67) for q in (X(bar(20, y, 19, 18)), O_(bar(20, y, 19, 18), "w", 4))], K("M23 24L29 31L43 12M23 50L29 57L43 38", "y", 6), K("M54 24H86M54 50H86M54 76H78", "w", 5.4)],
    # two on the screen
    meetings=[S("M42 86H66L74 104H34Z", "y", 0, 5), S("M4 8H104V88H4Z", "g", 0, 40), S("M12 16H52V80H12Z", "b", -58, 8), S("M56 16H96V80H56Z", "p", -58, 8), *[q for x in (32, 76) for q in (S(disc(x, 38, 9), "w", -58, 40), S(f"M{x - 15} 76C{x - 15} 48 {x + 15} 48 {x + 15} 76Z", "y", 0, 5))]])


def board(job, px, dark):
    n = 2 * px if px < 300 else round(1.5 * px); s, dust, cov, a = school(THINGS_[job], n, LESS.get(job, 1)); return done(s * (1 - cov[..., None]) + dust, a, px)


STYLE = dict(name="Five Chalks", halo=.95, has=tuple(THINGS_), draw=board)
