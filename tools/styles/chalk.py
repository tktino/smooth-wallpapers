"""Five Chalks: what a teacher or a child draws on a board. Every thing stands on its own piece of slate; areas are hatched with the side of the chalk, all strokes one way and slate between them; the outline is one firm, uneven line; dust has fallen below.
  A(shape, chalk, way, gap)   a hatched area without an outline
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


def shape(d, n, dx=None, dy=None):
    m = mask([G([F(d) if isinstance(d, str) else d], size=SIZE)], n)
    if dx is None: return m
    y, x = np.mgrid[:n, :n]; return np.asarray(m)[np.clip(y + dy, 0, n - 1).astype(int), np.clip(x + dx, 0, n - 1).astype(int)]


def even(q):
    o = np.sort(q[::5, ::5].ravel()); return np.interp(q, o, np.linspace(0, 1, len(o))).astype(np.float32)


def hatch(n, way, gap, seed):
    """Strokes side by side with the broad chalk, each a little off, of its own width and pressure: 0 between them, up to 1 in them."""
    u = n / 108; y, x = np.mgrid[:n, :n].astype(np.float32) / u - 54; t = math.radians(way); along = x * math.cos(t) + y * math.sin(t); across = -x * math.sin(t) + y * math.cos(t); r = np.random.default_rng(seed); wob = noise(n, seed + 40, n / 3, n / 3) - .5
    q = (across + 5.0 * wob + 90) / gap; i = np.floor(q).astype(int); f_ = q - i; k = 200; wide, off, hard, lean = r.uniform(.60, .80, k), r.uniform(-.08, .08, k), r.uniform(.78, 1.0, k), r.uniform(-.0022, .0022, k); i = np.clip(i, 0, k - 1)
    d = np.abs(f_ - .5 - off[i] - lean[i] * along) * 2; return (np.clip((wide[i] - d) * gap * .55 + .5, 0, 1) * hard[i]).astype(np.float32)


def school(parts, n):
    u = n / 108; flat = []
    for o in parts: flat += o if isinstance(o, list) else [o]
    grit = even(.55 * noise(n, 71, n / 62, n / 62) + .55 * noise(n, 72, n / 36, n / 36) + .15 * noise(n, 73, n / 130, n / 130)); gx, gy = (noise(n, 74, n / 9, n / 9) - .5) * 3.4 * u, (noise(n, 75, n / 9, n / 9) - .5) * 3.4 * u
    body = np.zeros((n, n), np.float32); dust = np.zeros((n, n, 3), np.float32); cov = np.zeros((n, n), np.float32); fall = np.zeros((n, n, 3), np.float32); ms = [shape(o[1], n, gx, gy) for o in flat]
    for m in ms: body = np.maximum(body, m)
    a = np.clip((blur(around(body, 4.6 * u), 1.5 * u) - .5) * 3.2 * u + .5, 0, 1); swell = even(noise(n, 76, n / 7, n / 7))
    for i, (o, m) in enumerate(zip(flat, ms)):
        kind = o[0]
        if kind == "x": w_ = np.clip(around(m, .8 * u), 0, 1); cov = cov * (1 - w_); dust = dust * (1 - w_)[..., None]; continue
        c = hx(CHALK[o[2]])
        if kind == "a":
            h = hatch(n, o[3], o[4], 11 + i); q = np.clip((h * 1.06 - grit * .80) * 3.2 + .06, 0, 1) * m; q = np.maximum(q, .17 * blur(m, 1.2 * u) * m)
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


ell = lambda x, y, a, b: f"M{x - a} {y}A{a} {b} 0 1 1 {x + a} {y}A{a} {b} 0 1 1 {x - a} {y}Z"

THINGS_ = dict(
    # two tins and a string
    phone=[K("M31 62C40 98 60 20 78 47", "y", 4.2), S("M4 22L40 12L49 50L13 60Z", "b", 70), S(tilt(-15, ell(22, 17, 18.6, 6.5), at=(22, 17)), "b", 10, 40), K("M9 40L44 30.500", "w", 3.6), S("M64 58L100 48L106 88L72 98Z", "p", 70), S(tilt(-15, ell(82, 53, 18.600, 6.5), at=(82, 53)), "p", 10, 40), K("M69 78L103 68.500", "w", 3.6)],
    # a cloud of thought from a child's picture story, and what is answered
    messages=[S("M24 60C8 60 2 48 6 38C0 26 10 14 22 16C28 4 46 2 54 12C66 4 82 10 82 24C94 28 94 46 82 50C78 60 64 64 54 58C46 66 32 66 24 60Z", "b"), S(ell(26, 77, 8, 6.500), "b"), S(ell(14, 92, 5, 4), "b", -58, 5), K("M24 30H62M24 43H50", "y", 5), S("M58 70H98C102 70 104 72 104 76V92C104 96 102 98 98 98H92L94 106L80 98H58C54 98 52 96 52 92V76C52 72 54 70 58 70Z", "p")],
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
    pets=[K("M80 92C104 96 108 72 96 62C88 56 90 46 98 46", "y", 6), S("M22 6L38 20H54L70 6L72 36C70 46 66 50 62 53C78 64 84 84 80 102H16C10 84 16 64 30 53C24 50 20 46 20 36Z", "y", -58, 7), K("M36 32V37M56 32V37", "w", 5.6), K("M46 41L42 45M46 41L50 45", "p", 4.4), K("M30 42L10 38M30 46L11 49M62 42L82 38M62 46L81 49", "w", 3.4), K("M40 102V84M56 102V84", "w", 4.4)])


def board(job, px, dark):
    n = 2 * px if px < 300 else round(1.5 * px); s, dust, cov, a = school(THINGS_[job], n); return done(s * (1 - cov[..., None]) + dust, a, px)


STYLE = dict(name="Five Chalks", halo=.95, has=tuple(THINGS_), draw=board)
