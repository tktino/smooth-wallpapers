"""python3 tools/styles/four.py <picture>   samples of four styles, 16 things each: Stained Glass, Big and Clear, Gold and Black Twenties, Woodblock. Every style has drawings of its own."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pen import *
from PIL import Image
from filled import heart, rr, star
from icons import blur
from more import mask, turned, SET, CLOUD, CAM

THINGS = "phone messages mail camera photos maps calendar clock music weather settings store health food home pets".split()
hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255
PIN = "M54 4C36 4 24 17 24 33C24 52 44 66 54 88C64 66 84 52 84 33C84 17 72 4 54 4Z"
CAT = "M14 6L38 24Q54 20 70 24L94 6Q100 34 96 58C92 84 76 100 54 100S16 84 12 58Q8 34 14 6Z"
disc = lambda x, y, r: ring(x, y, r, False)
star5 = lambda x, y, r, s: "M" + "L".join(f"{f(x + (s if i % 2 else r) * math.sin(math.pi * i / 5))} {f(y - (s if i % 2 else r) * math.cos(math.pi * i / 5))}" for i in range(10)) + "Z"
over = lambda under, top: under * (1 - top[1][..., None]) + top[0] * top[1][..., None]


def noise(n, seed, x=1, y=1):
    """A soft cloud, drawn out by x and y."""
    g = np.random.default_rng(seed).random((max(2, round(n / y)), max(2, round(n / x)))).astype(np.float32)
    return np.asarray(Image.fromarray(g).resize((n, n), Image.BICUBIC))


def around(m, r):
    """m, larger by r pixels on all sides."""
    z = m.copy()
    for q in range(40):
        for w in (r, r / 2):
            z = np.maximum(z, np.roll(m, (round(w * math.sin(q * math.pi / 20)), round(w * math.cos(q * math.pi / 20))), (0, 1)))
    return z


def done(c, a, px):
    return Image.fromarray(np.uint8(np.dstack([np.clip(c, 0, 1), np.clip(a, 0, 1)]) * 255 + .5)).resize((px, px), Image.LANCZOS)


# ---- Stained Glass: panes P(shape, color, inside what) and lines of lead K(line, inside what)
P = lambda d, c, i=None: ("pane", d, c, i)
K = lambda d, i=None, w=3.6: ("lead", d, w, i)
RU, AM, CO, EM, VI, MI, RO, SK = "#D21F3C", "#FFB21E", "#1F55D6", "#0E9E62", "#7A35C9", "#FFF1CF", "#FF7FA0", "#63C6F2"
E1 = "M8 22H100V88H8Z"; SQ = lambda x, y, w, h: f"M{x} {y}h{w}v{h}h{-w}Z"
GLASS = dict(
    phone=[P("M26 8L44 6L50 32L38 40C42 54 54 66 68 70L76 58L102 64L100 82C96 98 84 102 76 100C38 94 14 70 8 32C6 24 12 10 26 8Z", CO), P("M0 0H60V24L38 40L20 48L0 40Z", RU, "M26 8L44 6L50 32L38 40C42 54 54 66 68 70L76 58L102 64L100 82C96 98 84 102 76 100C38 94 14 70 8 32C6 24 12 10 26 8Z"), P("M68 70L60 92L76 108H108V50L76 58Z", RU, "M26 8L44 6L50 32L38 40C42 54 54 66 68 70L76 58L102 64L100 82C96 98 84 102 76 100C38 94 14 70 8 32C6 24 12 10 26 8Z"), K("M44 58L26 76"), P("M64 8C84 12 96 24 100 44L88 46C84 32 76 24 62 20Z", AM)],
    messages=[P("M40 6H92C98 6 102 10 102 16V48C102 54 98 58 92 58H40C34 58 30 54 30 48V16C30 10 34 6 40 6Z", AM), K("M66 6L78 58M78 30H102"), P("M16 34H72C78 34 82 38 82 44V76C82 82 78 86 72 86H40L22 102V86H16C10 86 6 82 6 76V44C6 38 10 34 16 34Z", CO), P("M0 60L30 34H0Z", SK, "M16 34H72C78 34 82 38 82 44V76C82 82 78 86 72 86H40L22 102V86H16C10 86 6 82 6 76V44C6 38 10 34 16 34Z"), K("M40 86L56 72L82 66M44 48L56 34"), P(disc(28, 61, 6.5), MI), P(disc(45, 61, 6.5), MI), P(disc(62, 61, 6.5), MI)],
    mail=[P(E1, MI), P("M8 22L46 58L8 88Z", SK), P("M100 22L62 58L100 88Z", SK), P("M8 88L44 56H64L100 88Z", CO), K("M54 60V88"), P("M8 22H100L54 66Z", RU), K("M40 22L54 66L68 22"), P(disc(54, 60, 9), AM)],
    camera=[P(CAM, CO), P("M31 31L42 14H66L77 31Z", AM, CAM), P("M0 70H108V100H0Z", VI, CAM), K("M20 92L30 70M88 92L78 70M54 31V16", CAM), P(SQ(80, 38, 13, 11), RU), P(disc(54, 60, 25), MI), P(disc(54, 60, 14), SK), K("M54 35V46M54 74V85M29 60H40M68 60H79")],
    photos=[P(SQ(8, 12, 92, 84), MI), P(SQ(18, 22, 72, 64), SK), P("M18 46L90 34V22H18Z", RO, SQ(18, 22, 72, 64)), P(disc(68, 42, 11), AM), P("M18 86V70L40 44L64 74L70 86Z", EM), P("M52 86L74 58L90 74V86Z", CO), K("M40 44L44 86M8 12L18 22M100 12L90 22M8 96L18 86M100 96L90 86")],
    maps=[P("M6 50L36 40V92L6 102Z", EM), P("M36 40L72 50V102L36 92Z", AM), P("M72 50L102 40V92L72 102Z", SK), K("M6 78L36 64M72 80L102 62M36 74L72 84"), P(PIN, RU), K("M54 88V48M24 33H40M68 33H84"), P(disc(54, 32, 13), MI)],
    calendar=[P(SQ(8, 16, 92, 84), MI), P(SQ(8, 16, 92, 24), RU), K("M31 16V100M54 16V100M77 16V100M8 60H100M8 80H100"), P(SQ(54, 60, 23, 20), AM), P(SQ(8, 80, 23, 20), SK), P(SQ(77, 40, 23, 20), SK), P(SQ(26, 6, 10, 20), CO), P(SQ(72, 6, 10, 20), CO)],
    clock=[P(disc(54, 54, 48), CO), P("M54 54L54 0H108V54Z", VI, disc(54, 54, 48)), P("M54 54L54 108H0V54Z", VI, disc(54, 54, 48)), P(disc(54, 54, 34), MI), K("M54 6V24M54 84V102M6 54H24M84 54H102"), P("M54 54L48 50L54 24L60 50Z", RU), P("M54 54L56 48L78 62L58 60Z", RU), P(disc(54, 55, 6), AM)],
    music=[P("M38 18L94 6V30L38 42Z", RU), K("M58 14V38M76 10V34"), P(SQ(38, 40, 10, 44), CO), P(SQ(84, 30, 10, 44), CO), P(disc(30, 84, 19), AM), P(disc(76, 74, 19), AM), K("M11 84H49M30 65V103M57 74H95M76 55V93")],
    weather=[P(disc(70, 38, 32), AM), K("M70 38V6M70 38L102 38M70 38L93 15M70 38L47 15M70 38L38 38M70 38L93 61"), P(disc(70, 38, 17), "#FF7A1E"), P("M28 98C14 98 6 88 6 76S15 56 27 56C31 42 41 36 53 36C68 36 78 46 80 60C92 60 100 68 100 79C100 90 92 98 82 98Z", SK), P("M0 80H108V108H0Z", CO, "M28 98C14 98 6 88 6 76S15 56 27 56C31 42 41 36 53 36C68 36 78 46 80 60C92 60 100 68 100 79C100 90 92 98 82 98Z"), K("M34 98L46 80M74 98L64 80M40 80L36 50M66 80L80 60")],
    settings=[P(cog(54, 54, 50, 37, 8, .5, .66), EM), *[P(f"M54 54L{f(54+80*math.sin(math.radians(a-22.5)))} {f(54-80*math.cos(math.radians(a-22.5)))}L{f(54+80*math.sin(math.radians(a+22.5)))} {f(54-80*math.cos(math.radians(a+22.5)))}Z", CO, cog(54, 54, 50, 37, 8, .5, .66)) for a in range(0, 360, 90)], P(disc(54, 54, 24), MI), K("M54 30V42M54 66V78M30 54H42M66 54H78"), P(disc(54, 54, 11), AM)],
    store=[P(SQ(14, 40, 80, 62), MI), P(SQ(58, 58, 24, 44), CO), K("M58 74H82"), P(SQ(23, 58, 26, 24), AM), K("M36 58V82M23 70H49M23 82L14 102M49 82L58 102"), *[P(f"M{18+14.4*i:.1f} 8H{32.4+14.4*i:.1f}L{24.4+19.6*i:.1f} 40A9.8 11 0 0 1 {4.8+19.6*i:.1f} 40Z", (RU, MI)[i % 2]) for i in range(5)]],
    health=[P(heart, RU), P("M54 24L30 56L54 100L78 56Z", RO, heart), K("M30 56L4 40M78 56L104 40M54 24L30 8M54 24L78 8M30 56H42M66 56H78M54 76V100", heart), P("M54 38L67 56L54 76L41 56Z", AM, heart)],
    food=[P("M6 44C6 20 28 6 54 6S102 20 102 44Z", AM), K("M36 44L30 11M72 44L78 11M54 44V6", "M6 44C6 20 28 6 54 6S102 20 102 44Z"), P("M4 46H104L94 60L80 54L66 64L52 54L38 64L24 54L12 60Z", EM), P(SQ(8, 62, 92, 14), RU), K("M36 62V76M70 62V76"), P("M8 78H100C100 94 92 102 80 102H28C16 102 8 94 8 78Z", AM), K("M54 78V102")],
    home=[P(SQ(76, 10, 14, 34), CO), P(SQ(16, 46, 76, 56), MI), P("M54 6L104 50H4Z", RU), K("M54 6V50M30 28V50M78 28V50"), P(SQ(58, 64, 22, 38), EM), P(SQ(26, 62, 22, 22), AM), K("M37 62V84M26 73H48M16 84H26M48 84H58M80 74H92")],
    pets=[P(CAT, AM), P("M14 6L38 24L30 46L12 58Z", "#FF7A1E", CAT), P("M94 6L70 24L78 46L96 58Z", "#FF7A1E", CAT), K("M38 24L54 44L70 24M54 44V64M10 66L38 70M98 66L70 70", CAT), P("M54 64L78 76L68 100H40L30 76Z", MI, CAT), P("M28 50Q38 42 46 54Q36 60 28 50Z", EM), P("M80 50Q70 42 62 54Q72 60 80 50Z", EM), P("M46 68H62L54 78Z", RO)])


def glass(job, px, dark):
    n = 2 * px; c, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); lead = a.copy(); y, x = np.mgrid[:n, :n] / n; g = lambda l: mask([G(l, size=.93)], n)
    for i, (kind, d, col, inside) in enumerate(GLASS[job]):
        k = {"clip": inside} if inside else {}
        if kind == "pane":
            m = g([F(d, **k)]); t = math.radians(47 * i + 20); u = noise(n, i + 3, n / 5, n / 26) if i % 2 else noise(n, i + 3, n / 26, n / 5); deep = np.clip(blur(m, n / 26) * 1.5 - .5, 0, 1)
            q = hx(col) * (.70 + .22 * deep + .34 * (u - .5) + .20 * (1 - y))[..., None]; hot = np.clip(1 - np.hypot(x - .42, y - .36) / .5, 0, 1) * deep; q = q + (1 - q) * (.22 * hot + .10 * np.clip(noise(n, i + 40, n / 40, n / 40) - .72, 0, 1) * 3)[..., None]
            c = c * (1 - m[..., None]) + q * m[..., None]; lead = lead * (1 - m); a = np.maximum(a, m)
        lead = np.maximum(lead, g([L(d, "a", col if kind == "lead" else 3.6, **k)]))
    out = around(a, 2.1 * n / 108) * (1 - a); lead = np.maximum(lead, np.clip(out, 0, 1)); s = blur(lead, n / 160); relief = np.clip((s - np.roll(s, (n // 150, n // 150), (0, 1))) * 2.2, -1, 1)
    metal = hx("#343A46") * (1 + .1 * noise(n, 9, 6, 6))[..., None] + (np.clip(relief, 0, 1) * .55 - np.clip(-relief, 0, 1) * .16)[..., None]; lit = c * (1 - .28 * np.clip(blur(lead, n / 90) * 1.2, 0, 1) * (1 - lead))[..., None]
    return done(over(lit, (metal, lead)), np.maximum(a, lead), px)


# ---- Big and Clear: one large black thing, one yellow or white sign in it, and nothing else
k, w, u = "k", "w", "u"
BIG = dict(
    phone=[turned(F("M8 42C8 22 28 14 54 14S100 22 100 42V54C100 60 96 63 91 62L73 58C69 57 67 54 67 50V44H41V50C41 54 39 57 35 58L17 62C12 63 8 60 8 54Z", k), m=(4, -2), t=-135), L("M66 12C82 16 92 26 96 42", u, 11)],
    messages=[F("M18 8H90C98 8 104 14 104 22V68C104 76 98 82 90 82H52L26 104V82H18C10 82 4 76 4 68V22C4 14 10 8 18 8Z", k), L("M24 34H84", u, 11), L("M24 57H62", u, 11)],
    mail=[F(rr(3, 16, 102, 76, 10), k), L("M14 30L54 62L94 30", u, 10)],
    camera=[F("M14 28H28L37 12H71L80 28H94C100 28 105 33 105 39V85C105 91 100 96 94 96H14C8 96 3 91 3 85V39C3 33 8 28 14 28Z", k), C(54, 60, 25, w), C(54, 60, 13, k)],
    photos=[F(rr(3, 10, 102, 88, 10), k), C(75, 34, 11, u), F("M14 86L42 40L62 70L72 58L94 86Z", w)],
    maps=[F("M54 2C31 2 14 18 14 40C14 64 40 78 54 106C68 78 94 64 94 40C94 18 77 2 54 2Z", k), C(54, 40, 18, u)],
    calendar=[F(rr(5, 14, 98, 90, 10), k), R(24, 2, 14, 24, 4, k), R(70, 2, 14, 24, 4, k), R(16, 42, 76, 50, 3, w), R(56, 66, 26, 18, 2, k)],
    clock=[C(54, 54, 51, k), L("M54 24V56L76 70", u, 12)],
    music=[F("M34 16L100 2V72H84V34L50 41V88H34Z", k), C(30, 86, 20, k), C(80, 74, 20, k), C(30, 86, 8, u), C(80, 74, 8, u)],
    weather=[C(74, 34, 28, u), F("M28 102C13 102 3 91 3 77S13 52 27 52C31 36 43 28 57 28C74 28 86 40 88 56C99 57 106 66 106 78C106 91 96 102 83 102Z", k)],
    settings=[F(cog(54, 54, 53, 38, 6, .5, .72), k), C(54, 54, 18, u)],
    store=[F("M18 4H90L105 40C105 50 98 55 90 55V104H18V55C10 55 3 50 3 40Z", k), L("M18 40H90", u, 11), R(42, 64, 24, 40, 2, w)],
    health=[F("M54 104C22 80 2 62 2 36C2 17 16 5 32 5C42 5 50 11 54 19C58 11 66 5 76 5C92 5 106 17 106 36C106 62 86 80 54 104Z", k), L("M14 50H34L46 30L60 70L70 50H94", u, 10)],
    food=[F("M4 46C4 18 26 4 54 4S104 18 104 46Z", k), F(rr(2, 53, 104, 17, 8), u), F("M4 77H104C104 96 94 104 80 104H28C14 104 4 96 4 77Z", k)],
    home=[F("M54 2L106 50V58H94V104H14V58H2V50Z", k), R(42, 60, 24, 44, 3, u)],
    pets=[F("M8 4L38 20H70L100 4V58C100 86 80 104 54 104S8 86 8 58Z", k), C(34, 52, 9, u), C(74, 52, 9, u)])


def big(job, px, dark):
    n = 2 * px; ink = {k: hx("#0B0C10"), w: hx("#FFFFFF"), u: hx("#FFD60A")}; c, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    for l in BIG[job]:
        l, t = plain(l); q = mask([G([l], size=.87)], n); c = over(c, (ink[t], q)); a = np.maximum(a, q)
    white = around(a, 3.0 * n / 108); line = around(white, 1.8 * n / 108)
    return done(over(np.where(white[..., None] > 0, white[..., None], 0) * ink[w] + (1 - white[..., None]) * ink[k], (c / np.maximum(a, 1e-3)[..., None], a)), line, px)


def plain(l):
    """The layer as a shape alone, and its ink."""
    if "group" in l:
        q = [plain(x) for x in l["group"]]; return {**l, "group": [x for x, _ in q]}, q[0][1]
    key = "fill" if "fill" in l else "line"; return {**l, key: "a"}, l[key]


# ---- Gold and Black Twenties: black lacquer, a gold frame, rays and steps
def sun(x, y, r0, r1, n, a, b, t=2.6):
    return L("".join(f"M{f(x+r0*math.sin(q))} {f(y-r0*math.cos(q))}L{f(x+r1*math.sin(q))} {f(y-r1*math.cos(q))}" for q in np.radians(np.linspace(a, b, n))), "a", t)


gl = lambda d, t=2.8, **q: L(d, "a", t, **q)
STEP = lambda x, y, w, h, s=7: f"M{x+2*s} {y}H{x+w-2*s}V{y+s}H{x+w-s}V{y+2*s}H{x+w}V{y+h}H{x}V{y+2*s}H{x+s}V{y+s}H{x+2*s}Z"      # a front with steps at its shoulders
FAN = lambda x, y, r: f"M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}Z"
# black shapes, gold on them, ivory on them
DECO = dict(
    phone=(["M30 46H78L92 98H16Z", "M10 34C10 14 32 6 54 6S98 14 98 34V40H76V28H32V40H10Z"], [C(54, 72, 17), sun(54, 72, 21, 30, 9, -100, 100), gl("M18 26C30 16 78 16 90 26"), F(SQ(38, 34, 6, 12)), F(SQ(64, 34, 6, 12))], [C(54, 72, 9)]),
    messages=(["M8 10H100V74H58L34 100V74H8Z"], [gl("M17 19H91V65H17Z"), sun(54, 60, 13, 34, 9, -72, 72), F(FAN(54, 60, 9))], []),
    mail=([SQ(6, 20, 96, 70)], [gl("M6 20L54 62L102 20", 4), {**sun(54, 66, 16, 60, 9, 100, 260), "clip": SQ(9, 23, 90, 64)}, gl("M22 20L54 48L86 20"), F("M54 46L68 62L54 78L40 62Z")], [F("M54 54L61 62L54 70L47 62Z")]),
    camera=([STEP(6, 14, 96, 80)], [O(54, 58, 24, "a", 4), sun(54, 58, 28, 38, 24, 0, 345), gl("M14 38H28M80 38H94M14 82H28M80 82H94"), C(54, 58, 11)], [C(54, 58, 5)]),
    photos=([SQ(8, 10, 92, 88)], [gl("M18 20H90V88H18Z"), F(FAN(54, 62, 13)), sun(54, 62, 17, 36, 9, -80, 80), gl("M18 62H90", 3.4), F("M18 88L36 66L54 88ZM54 88L72 66L90 88Z")], []),
    maps=(["M6 58L34 48L74 60L102 48V92L74 102L34 90L6 100Z", PIN], [gl("M34 60V88M74 70V98M14 78L28 72M82 88L94 82"), O(54, 33, 21, "a", 3), sun(54, 33, 11, 19, 12, 0, 330), C(54, 33, 8)], [C(54, 33, 3.5)]),
    calendar=([STEP(8, 8, 92, 92, 8)], [F("M8 34H100V41H8Z"), sun(54, 34, 8, 22, 7, -75, 75), *[F(SQ(x, y, 10, 10)) for x, y in ((21, 52), (40, 52), (78, 52), (21, 74), (40, 74), (59, 74))]], [F(SQ(57, 50, 14, 14)), ]),
    clock=([disc(54, 54, 49)], [O(54, 54, 39, "a", 3), sun(54, 54, 27, 37, 12, 0, 330, 4), sun(54, 54, 31, 37, 60, 0, 354, 1.4), F("M54 58L48 52L54 20L60 52Z"), F("M52 50L78 68L50 58Z")], [C(54, 54, 5)]),
    music=(["M30 12H92V74H76V38H46V84H30Z", disc(30, 84, 19), disc(76, 74, 19)], [gl("M38 20H84M38 29H84"), O(30, 84, 11, "a", 2.6), O(76, 74, 11, "a", 2.6), C(30, 84, 5), C(76, 74, 5)], []),
    weather=(["M24 50A30 30 0 0 1 84 50Z", "M6 74C6 62 16 54 28 56C32 44 44 38 56 40C68 40 76 48 79 58C92 56 102 64 102 76S94 96 82 96H26C14 96 6 86 6 74Z"], [sun(54, 50, 32, 46, 11, -85, 85, 4), sun(54, 50, 8, 26, 9, -80, 80), gl("M18 86H90M24 77H84M34 68H74")], []),
    settings=([cog(54, 54, 50, 38, 12, .5, .62)], [O(54, 54, 30, "a", 3), sun(54, 54, 14, 27, 16, 0, 337.5, 3), C(54, 54, 12)], [C(54, 54, 5)]),
    store=([STEP(10, 6, 88, 96, 8)], [F("M10 34H98V41H10Z"), sun(54, 34, 6, 20, 9, -80, 80), gl("M20 50H42V92H20ZM66 50H88V92H66ZM31 50V92M77 50V92"), F("M46 102V56L54 48L62 56V102Z")], []),
    health=(["M54 102L6 48V26L20 10H38L54 26L70 10H88L102 26V48Z"], [gl("M54 88L16 45V30L25 20H34L54 39L74 20H83L92 30V45Z"), sun(54, 74, 8, 30, 9, -60, 60), F("M54 82L46 72L54 62L62 72Z")], []),
    food=(["M24 6H84C84 38 74 52 60 55V86H80V100H28V86H48V55C34 52 24 38 24 6Z"], [F("M31 20H77C75 36 68 46 54 48C40 46 33 36 31 20Z"), gl("M54 58V84M36 93H72")], [C(62, 28, 5)]),
    home=(["M46 4H62V14H74V28H86V44H98V102H10V44H22V28H34V14H46Z"], [gl("M22 56H86M34 40H74"), sun(54, 40, 5, 20, 7, -70, 70), F("M42 102V72L54 60L66 72V102Z"), gl("M22 66V94M32 66V94M76 66V94M86 66V94")], []),
    pets=(["M12 4L42 24H66L96 4V62L78 90L54 104L30 90L12 62Z"], [gl("M54 30V52M45 28L48 46M63 28L60 46"), F("M24 56L35 48L46 56L35 64ZM84 56L73 48L62 56L73 64Z"), F("M54 86L44 74H64Z"), gl("M18 74L36 78M22 84L38 84M90 74L72 78M86 84L70 84", 2.4), F("M20 18L34 28L20 38ZM88 18L74 28L88 38Z")], []))


def deco(job, px, dark):
    n = 2 * px; y, x = np.mgrid[:n, :n] / n; t = (x * .55 + y * .85 + .03 * np.sin(x * 9)) % 1.0
    at = [0, .16, .3, .42, .56, .7, .84, 1]; tone = [hx(h) for h in ("#8C5B16", "#E9BE5C", "#FFF0B8", "#D9A23B", "#9A6719", "#F2CC6E", "#FFF3C4", "#B27A24")]; gold = np.dstack([np.interp(t, at, [q[i] for q in tone]) for i in range(3)]).astype(np.float32)
    g = lambda l: mask([G(l, size=.92)], n); black, yellow, white = DECO[job]; c, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32)
    lac = hx("#0D0F16") + (hx("#2A3142") - hx("#0D0F16")) * np.clip(1.1 - 1.7 * y - .5 * x, 0, 1)[..., None]
    for d in black:
        m = g([F(d)]); rim = g([L(d, "a", 5.6)]); c = over(over(c, (lac, m)), (gold, rim)); a = np.maximum(a, np.maximum(m, rim))
    m = g(yellow); s = np.roll(m, (n // 200, n // 200), (0, 1)); c = over(c * (1 - .5 * s * (1 - m))[..., None], (gold, m)); a = np.maximum(a, m)
    if white:
        m = g(white); c = over(c, (hx("#FFF8E6"), m))
    return done(c, a, px)


# ---- Woodblock: four or five flat inks that fade by hand, and a fine dark key line on top
IN, PE, OC, MO, PA, BL, GR = "#234A78", "#D9552F", "#E8AE3C", "#5E8C57", "#F7EBD0", "#7FB0C4", "#8A8378"
N_ = lambda d, c, fade=None, inside=None: (d, c, fade, inside)                       # fade: t from the top, b from the bottom, toward paper
cat = CAT
WOOD = dict(
    phone=([N_("M8 36C10 14 36 8 54 8S98 14 100 36C100 46 80 48 76 40L72 32H36L32 40C28 48 8 46 8 36Z", PE, "b"), N_("M34 40H74L92 96H16Z", IN, "t"), N_(disc(54, 70, 17), PA)], ["M8 36C10 14 36 8 54 8S98 14 100 36C100 46 80 48 76 40L72 32H36L32 40C28 48 8 46 8 36Z", "M34 40H74L92 96H16Z", disc(54, 70, 17), disc(54, 70, 5), "M22 84H38M70 84H86"]),
    messages=([N_("M58 6C84 6 102 18 102 34S86 60 66 61C40 62 32 48 32 32S42 6 58 6Z", OC, "b"), N_("M44 34C66 34 80 46 80 60S66 86 46 86C42 86 38 86 34 85C28 94 20 100 10 102C16 96 18 88 18 80C10 76 6 68 6 60C6 46 24 34 44 34Z", BL, "t")], ["M80 58C94 54 102 44 102 34C102 18 84 6 58 6C44 6 34 16 32 34", "M44 34C66 34 80 46 80 60S66 86 46 86C42 86 38 86 34 85C28 94 20 100 10 102C16 96 18 88 18 80C10 76 6 68 6 60C6 46 24 34 44 34Z", "M24 54H62M24 65H54"]),
    mail=([N_("M8 24H100V88H8Z", PA), N_("M8 24H100L58 62Q54 65 50 62Z", PE, "b"), N_("M8 88L40 54L54 65L68 54L100 88Z", BL, "t")], ["M8 24H100V88H8Z", "M8 24L50 62Q54 65 58 62L100 24", "M8 88L40 54M100 88L68 54"]),
    camera=([N_(CAM, IN, "t"), N_("M7 50H101V66H7Z", PE), N_(disc(54, 61, 25), PA), N_(disc(54, 61, 15), BL, "b"), N_(SQ(78, 37, 14, 8), OC)], [CAM, "M7 50H31M77 50H101M7 66H29M79 66H101", disc(54, 61, 25), disc(54, 61, 15), SQ(78, 37, 14, 8), "M47 58C48 54 51 52 55 52"]),
    photos=([N_("M8 10H100V98H8Z", PA), N_("M17 19H91V89H17Z", BL, "b"), N_(disc(66, 40, 12), OC), N_("M17 62C32 48 50 56 60 68S82 70 91 62V89H17Z", MO, "t"), N_("M17 80C36 70 56 88 91 76V89H17Z", IN)], ["M8 10H100V98H8Z", "M17 19H91V89H17Z", "M17 62C32 48 50 56 60 68S82 70 91 62", "M17 80C36 70 56 88 91 76", "M34 56V44M34 48L28 40M34 46L40 38"]),
    maps=([N_("M6 48L36 40L72 48L102 40V92L72 102L36 92L6 102Z", MO, "t"), N_("M6 76C26 70 34 82 54 80S86 70 102 74V86C86 82 72 92 54 92S26 82 6 88Z", BL), N_(PIN, PE, "b"), N_(disc(54, 32, 12), PA)], ["M6 48L36 40L72 48L102 40V92L72 102L36 92L6 102Z", "M36 52V92M72 56V102", PIN, disc(54, 32, 12)]),
    calendar=([N_("M10 14H98V100H10Z", PA), N_("M10 14H98V40H10Z", PE, "b"), N_("M10 100V78C28 66 44 90 62 80S88 74 98 78V100Z", BL, "t"), N_(disc(66, 58, 9), OC)], ["M10 14H98V100H10Z", "M10 40H98", "M30 6V22M54 6V22M78 6V22", "M10 78C28 66 44 90 62 80S88 74 98 78", disc(66, 58, 9), "M22 52H46M22 61H40"]),
    clock=([N_(disc(54, 54, 48), OC, "b"), N_(disc(54, 54, 36), PA)], [disc(54, 54, 48), disc(54, 54, 36), rays(54, 54, 28, 33, 12), "M54 54L51 50L54 28L57 50Z", "M54 54L56 50L74 62L70 66Z", disc(54, 54, 3)]),
    music=([N_("M36 20C54 22 74 16 94 6V28C76 38 56 42 36 40Z", IN, "b"), N_("M12 86C14 74 28 68 38 72S46 88 36 96S10 98 12 86Z", PE, "t"), N_("M58 76C60 64 74 58 84 62S92 78 82 86S56 88 58 76Z", PE, "t"), N_(SQ(36, 34, 7, 46), IN), N_(SQ(87, 24, 7, 46), IN)], ["M36 80V20C54 22 74 16 94 6V70", "M43 74V41C58 41 74 38 87 31V64", "M12 86C14 74 28 68 38 72S46 88 36 96S10 98 12 86Z", "M58 76C60 64 74 58 84 62S92 78 82 86S56 88 58 76Z"]),
    weather=([N_(disc(74, 32, 26), PE, "b"), N_("M6 56C18 46 30 54 34 46C40 34 62 32 68 46C76 42 88 46 90 54C100 54 104 62 100 68H14C6 68 2 62 6 56Z", PA)], [disc(74, 32, 26), "M14 68C4 68 2 58 10 54C18 48 30 56 34 46C40 34 62 32 68 46C76 42 88 46 90 54C102 54 106 66 96 68Z", "M34 46C40 50 40 56 34 58M68 46C64 48 62 52 64 56", "M28 74L18 102M46 74L36 102M64 74L54 102M82 74L72 102M96 74L88 96"]),
    settings=([N_(cog(54, 54, 50, 38, 8, .5, .64), IN, "t"), N_(disc(54, 54, 28), OC, "b"), N_(disc(54, 54, 12), PA)], [cog(54, 54, 50, 38, 8, .5, .64), disc(54, 54, 28), disc(54, 54, 12), rays(54, 54, 17, 23, 8)]),
    store=([N_("M12 44H96V100H12Z", PA), N_("M20 12H88L104 40C88 46 20 46 4 40Z", MO, "b"), N_("M14 44H94V64H76L72 60L54 64L36 60L32 64H14Z", IN, "t"), N_("M58 64H86V100H58Z", OC, "b")], ["M12 46V100H96V46", "M20 12H88L104 40C88 46 20 46 4 40Z", "M36 12L28 43M54 12V44M72 12L80 43", "M34 46V62M54 46V63M74 46V62M14 64H94", "M58 64V100M72 64V100M86 64V100M20 74H48V90H20Z"]),
    health=([N_(heart, PE, "b"), N_("M4 62C24 50 36 74 54 64S88 54 104 58L108 108H0Z", IN, "t", heart)], [heart, "M12 58C24 51 36 74 54 64S86 54 96 58", "M25 75C32 70 42 84 54 78S76 71 83 75", "M22 28C24 22 28 19 34 18"]),
    food=([N_("M8 50H100C100 76 84 92 70 94H38C24 92 8 76 8 50Z", IN, "t"), N_("M34 94H74L78 102H30Z", IN), N_("M14 50C18 36 32 30 40 36C46 24 64 24 70 36C80 30 92 38 94 50Z", PA), N_(disc(70, 44, 9), OC), N_("M30 50C30 42 40 38 46 44L48 50Z", MO)], ["M8 50H100C100 76 84 92 70 94H38C24 92 8 76 8 50Z", "M34 94L30 102H78L74 94", "M14 50C18 36 32 30 40 36C46 24 64 24 70 36C80 30 92 38 94 50", "M42 22C36 14 48 12 42 4M58 20C52 12 64 10 58 2", "M22 62C32 68 40 58 50 64S72 58 86 62"]),
    home=([N_("M18 50H90V100H18Z", PA), N_("M54 8L104 50L98 56H10L4 50Z", IN, "b"), N_("M46 64H64V100H46Z", PE, "b"), N_("M70 64H84V80H70Z", OC), N_("M2 100C14 90 28 96 40 100Z", MO)], ["M18 54V100H90V54", "M54 8L104 50L98 56H10L4 50Z", "M54 20V48M38 34L32 48M70 34L76 48", "M46 100V64H64V100", "M70 64H84V80H70ZM77 64V80", "M2 100C14 90 28 96 40 100H104"]),
    pets=([N_(cat, OC, "b"), N_("M30 0H78L64 34L54 44L44 34Z", PE, None, cat), N_("M54 62C70 62 78 74 74 86L54 104L34 86C30 74 38 62 54 62Z", PA)], [cat, "M44 24L48 40M54 22V42M64 24L60 40", "M28 52C32 46 42 46 46 54C40 58 32 58 28 52ZM80 52C76 46 66 46 62 54C68 58 76 58 80 52Z", "M47 68H61L54 76ZM54 76V82C50 88 44 88 40 84M54 82C58 88 64 88 68 84", "M2 66L26 70M4 80L26 78M106 66L82 70M104 80L82 78"]))


def wood(job, px, dark):
    n = 2 * px; y, x = np.mgrid[:n, :n] / n; blocks, lines = WOOD[job]; z = .92; g = lambda l: mask([G(l, size=z)], n)
    grain = noise(n, 5, n / 3, n / 90) * .6 + noise(n, 6, n / 5, n / 34) * .4; speck = noise(n, 8, 5, 5); paper = hx(PA) * (.985 + .03 * noise(n, 2, 8, 8))[..., None]
    c = np.ones((n, n, 1), np.float32) * paper; whole = np.zeros((n, n), np.float32); o = round(n * .006)
    for d, ink, fade, inside in blocks:
        m = g([F(d, **({"clip": inside} if inside else {}))]); whole = np.maximum(whole, m); q = np.roll(m, (o, -o), (0, 1)); r = np.where(m.max(1) > .5)[0]; t = (np.arange(n) - r[0]) / max(1, r[-1] - r[0]); t = np.clip(t if fade == "t" else 1 - t, 0, 1)[:, None] if fade else 0
        deep = (1 - .62 * np.clip(1.25 * (1 - t) - .35, 0, 1) if fade else 1) * (1 - .20 * grain) * (1 - .5 * np.clip(speck - .86, 0, 1) * 4); c = c * (1 - q[..., None]) + (paper * (1 - deep)[..., None] + hx(ink) * deep[..., None]) * q[..., None]
    m = g([L(hand(d, i + 11, .5), "a", 2.7) for i, d in enumerate(lines)]); whole = np.maximum(whole, m); c = over(c, (hx("#1B2233"), m * (1 - .25 * np.clip(speck - .8, 0, 1) * 3)))
    return done(c, around(whole, 1.9 * n / 108), px)


STYLES4 = {"Stained Glass": (glass, .95), "Big and Clear": (big, .0), "Gold and Black Twenties": (deco, .95), "Woodblock": (wood, .95)}


def one(a):
    from look import edge
    s, j, px, dark = a; fn, h = STYLES4[s]; im = fn(j, 432, dark).resize((px, px), Image.LANCZOS); return edge(im, h, dark) if h else im


def main():
    P1, Q1 = 230, 104; J = [(s, j, p, d) for s in STYLES4 for d in (False, True) for p in (P1, Q1) for j in THINGS]
    with ProcessPoolExecutor(6) as e:
        pic = dict(zip(J, e.map(one, J, chunksize=4)))
    W = 8 * 250 + 20; H = 2 * 250 + 130; o = Image.new("RGB", (W * 2, H * 4))
    for r, s in enumerate(STYLES4):
        for d in (False, True):
            o.paste(("#EEF1F7", "#10142A")[d], (W * d, H * r, W * d + W, H * r + H))
            for i, j in enumerate(THINGS):
                im = pic[s, j, P1, d]; o.paste(im, (W * d + 20 + i % 8 * 250, H * r + 12 + i // 8 * 250), im); im = pic[s, j, Q1, d]; o.paste(im, (W * d + 16 + i * 125, H * r + 514), im)
    o.save(sys.argv[1])


if __name__ == "__main__":
    main()
