"""Night Tiles: a dark tile seen at a slant, and above it a sign of thin white line that floats in the same slant and leaves its blurred light on the tile. A second part is a shade darker: inside a sign it floats with it, behind a sign it lies lower."""
from four import *

W = 7.8
YAW, TILT, SIDE, THICK, HIGH, LOW = 22, .82, 86, 8, 7, 2          # turn and slant of tile and sign, size of the tile, its thickness, how high white and gray float
w = lambda *d: [("hi", L(q, "a", W) if isinstance(q, str) else q) for q in d]
g = lambda *d: [("lo", L(q, "a", W) if isinstance(q, str) else q) for q in d]
Q = lambda x, y, r: O(x, y, r, "a", W)
P = lambda x, y, r=5.6: C(x, y, r)
v = lambda *d: [("in", q) for _, q in g(*d)]                       # gray, as high as the white

# drawn flat on 108 by 108; white is near, gray lies below it
NIGHTS = dict(
    phone=w("M30 12C35 11 39 13 41 17L47 32C49 36 48 39 45 42L38 48C43 59 50 66 61 71L67 64C70 61 73 60 77 62L91 68C95 70 97 73 96 78C94 90 87 97 77 97C42 95 13 66 11 32C11 21 18 14 30 12Z") + g("M62 12C82 14 95 27 97 47", "M63 31C71 33 76 38 78 46"),
    messages=g("M40 28V20C40 14 44 10 50 10H90C96 10 100 14 100 20V52C100 58 96 62 90 62V74L80 65") + w("M20 36H64C71 36 76 41 76 48V70C76 77 71 82 64 82H42L26 98V82H20C13 82 8 77 8 70V48C8 41 13 36 20 36Z", P(27, 59), P(42, 59), P(57, 59)),
    mail=w(rr(6, 20, 96, 70, 9), "M9 26L48 57C52 60 56 60 60 57L99 26") + v("M12 84L36 62M96 84L72 62"),
    camera=w("M15 28H29L36 14H72L79 28H93C98 28 102 32 102 37V85C102 90 98 94 93 94H15C10 94 6 90 6 85V37C6 32 10 28 15 28Z", Q(54, 60, 21)) + v(P(54, 60, 8), "M85 43H88"),
    photos=g("M36 14H84C90 14 94 18 94 24V62") + w(rr(10, 26, 70, 66, 9), P(32, 45, 7.4), "M12 83L35 62L47 73L60 58L78 76"),
    maps=w("M54 88C36 68 24 54 24 36A30 30 0 0 1 84 36C84 54 72 68 54 88Z", P(54, 36, 10)) + g("M28 74C12 78 6 84 6 88C6 97 28 103 54 103S102 97 102 88C102 84 96 78 80 74"),
    calendar=w(rr(8, 18, 92, 82, 10), "M8 42H100", "M32 7V27M76 7V27") + v(P(32, 60, 4.6), P(54, 60, 4.6), P(76, 60, 4.6), P(32, 81, 4.6)) + w(P(54, 81, 7.5)),
    clock=w(Q(54, 54, 46), "M54 26V54L74 66") + v("M54 88V90M18 54H20M88 54H90"),
    music=w("M38 82V22L92 10V70", Q(25, 82, 13), Q(79, 70, 13)) + v("M42 40L88 30"),
    weather=g("M66 16V8M89 25L95 19M98 48H106M43 25L37 19", "M46 44A21 21 0 1 1 85 58") + w("M28 98C16 98 7 90 7 79S16 60 27 60C31 47 40 40 52 40C66 40 76 50 78 63C89 63 96 71 96 80C96 90 89 98 78 98Z"),
    settings=w(cog(54, 54, 48, 36, 8, .44, .64)) + v(Q(54, 54, 15)),
    store=w("M20 10H88L102 34C102 44 96 48 90 48C83 48 78 44 78 36C78 44 72 48 66 48C59 48 54 44 54 36C54 44 49 48 42 48C36 48 30 44 30 36C30 44 25 48 18 48C12 48 6 44 6 34Z", "M15 60V100H93V60") + v("M42 98V68H66V98"),
    health=w("M54 98C24 76 7 60 7 37C7 21 18 11 32 11C42 11 50 16 54 25C58 16 66 11 76 11C90 11 101 21 101 37C101 60 84 76 54 98Z") + v("M22 54H37L46 38L58 70L67 54H86"),
    food=w("M8 54H100C100 76 88 90 72 94V100H36V94C20 90 8 76 8 54Z") + v("M40 40C31 32 49 24 40 12M68 40C59 32 77 24 68 12"),
    home=w("M4 52L48 11C52 8 56 8 60 11L104 52", "M17 52V92C17 97 20 100 25 100H83C88 100 91 97 91 92V52") + v("M42 98V74A12 12 0 0 1 66 74V98"),
    pets=w("M17 12L37 25Q54 20 71 25L91 12Q98 36 95 58C91 82 76 98 54 98S17 82 13 58Q10 36 17 12Z", P(36, 56, 6.4), P(72, 56, 6.4), "M50 71H58L54 75Z") + v("M46 32V38M62 32V38"))


NIGHTS.update(
    video=w(rr(8, 20, 92, 70, 14)) + v(F("M44 40C44 37 46 36 49 38L70 52C73 54 73 56 70 58L49 72C46 74 44 73 44 70Z")),
    browser=w(Q(54, 54, 45), "M10 54H98") + v("M54 11C32 32 32 76 54 97C76 76 76 32 54 11Z"),
    files=w("M8 88V26C8 20 12 16 18 16H38L50 30H88C94 30 98 34 98 40V84C98 90 94 94 88 94H16C11 94 8 92 8 88Z") + v("M30 62H76"),
    notes=w("M62 12H24C16 12 12 16 12 24V84C12 92 16 96 24 96H78C86 96 90 92 90 84V56") + v("M30 40H48M30 62H42") + w("M88 12L98 22L64 58L50 62L54 48Z"),
    calculator=w(rr(18, 8, 72, 92, 13), "M36 30H72") + v(*[P(x, y, 5.4) for x in (38, 54, 70) for y in (56, 78)]),
    games=w("M32 28H76C92 28 98 46 101 68C103 88 92 94 82 83L73 73H35L26 83C16 94 5 88 7 68C10 46 16 28 32 28Z") + v("M34 41V59M25 50H43", P(70, 56, 5.4), P(82, 45, 5.4)),
    contacts=w(rr(20, 8, 76, 92, 12), Q(58, 42, 12), "M38 80C39 68 46 64 58 64S77 68 78 80") + v("M10 32H20M10 54H20M10 76H20"),
    wallet=w("M12 34H86C94 34 98 38 98 46V84C98 92 94 96 86 96H22C14 96 10 92 10 84V30C10 22 14 18 22 16L74 10V34", "M98 56H80C66 56 66 76 80 76H98"),
    bank=w("M10 38L54 10L98 38Z", "M10 94H98") + v("M24 52V80M44 52V80M64 52V80M84 52V80"),
    shopping=w("M12 22H22L35 72H84L94 38H27", P(42, 91, 7.4), P(77, 91, 7.4)) + v("M51 50V60M68 50V60"),
    flights=w("M54 6C61 6 64 16 64 28V42L100 62V74L64 66V84L76 94V101L54 96L32 101V94L44 84V66L8 74V62L44 42V28C44 16 47 6 54 6Z"),
    travel=w(rr(8, 32, 92, 62, 12), "M38 32V20C38 14 41 11 47 11H61C67 11 70 14 70 20V32") + v("M32 48V78M76 48V78"),
    car=w("M16 48L26 24C28 19 31 17 36 17H72C77 17 80 19 82 24L92 48", "M18 48H90C97 48 101 52 101 59V80H7V59C7 52 11 48 18 48Z", "M20 82V94M88 82V94") + v(P(28, 64, 5.6), P(80, 64, 5.6), "M46 64H62"),
    train=w(rr(20, 8, 68, 74, 16), "M20 50H88", "M34 86L24 99M74 86L84 99") + v(P(38, 66, 5.4), P(70, 66, 5.4), "M40 26H68"),
    fitness=w("M28 28V80M80 28V80", "M12 40V68M96 40V68", "M28 54H80"),
    news=w("M82 34H90C96 34 99 37 99 43V84C99 92 96 96 90 96S82 92 82 84V22C82 16 79 13 73 13H18C12 13 9 16 9 22V84C9 92 13 96 21 96H90") + v("M26 34H64M26 54H64M26 74H48"),
    books=w("M54 28C42 18 26 16 10 19V83C26 80 42 82 54 92C66 82 82 80 98 83V19C82 16 66 18 54 28Z") + v("M54 30V88"),
    recorder=w("M36 28C36 4 72 4 72 28V48C72 72 36 72 36 48Z") + v("M18 48C18 92 90 92 90 48", "M54 82V100"),
    podcasts=w("M14 66V54C14 28 30 12 54 12S94 28 94 54V66", "M14 62H22C27 62 30 65 30 70V84C30 89 27 92 22 92C16 92 14 88 14 82ZM94 62H86C81 62 78 65 78 70V84C78 89 81 92 86 92C92 92 94 88 94 82Z") + v("M44 56V76M54 46V86M64 56V76"),
    radio=w(rr(8, 36, 92, 60, 12), "M26 34L84 12", Q(36, 66, 13)) + v("M66 56H84M66 76H84"),
    tv=w(rr(8, 30, 92, 64, 14), "M34 8L54 28L74 8") + v(F(star5(54, 63, 18, 8))),
    translate=w("M10 88L32 28L54 88M18 68H46") + v("M82 14V24", "M60 28H102", "M92 30C88 48 76 60 62 66", "M70 30C74 46 86 60 100 66"),
    school=w("M54 18L102 40L54 62L6 40Z", "M26 52V78C40 92 68 92 82 78V52") + v("M98 44V74"),
    drawing=w("M54 10C28 10 8 30 8 55S28 99 52 99C62 99 65 91 60 83C55 74 60 68 69 68H82C93 68 100 60 100 50C100 26 80 10 54 10Z") + v(P(30, 58, 6), P(40, 34, 6), P(66, 32, 6)),
    recipes=w("M30 66C10 64 6 34 30 32C36 10 72 10 78 32C102 34 98 64 78 66V94H30Z") + v("M32 80H76"),
    coffee=w("M12 42H80V74C80 88 72 96 58 96H34C20 96 12 88 12 74Z", "M80 50H86C104 50 104 78 86 78H80") + v("M34 28V14M56 28V14"),
    tickets=w("M10 26H98V44C86 46 86 64 98 66V84H10V66C22 64 22 46 10 44Z") + v("M62 40V44M62 53V57M62 66V70"),
    flashlight=w("M30 44H78V56L68 70V98H40V70L30 56Z") + v("M54 28V12M30 30L20 16M78 30L88 16"),
    compass=w(Q(54, 54, 45)) + v(F("M78 28L64 64L30 80L44 44Z")),
    scanner=w("M10 32V22C10 14 14 10 22 10H32M76 10H86C94 10 98 14 98 22V32M98 76V86C98 94 94 98 86 98H76M32 98H22C14 98 10 94 10 86V76") + v("M34 34H74M34 74H74") + w("M12 54H96"),
    passwords=w(rr(14, 46, 80, 52, 13), "M32 46V34C32 4 76 4 76 34V46") + v(P(34, 72, 5.6), P(54, 72, 5.6), P(74, 72, 5.6)),
    security=w("M54 8C66 17 80 21 94 22V52C94 76 78 91 54 101C30 91 14 76 14 52V22C28 21 42 17 54 8Z") + v("M34 54L49 69L74 40"),
    assistant=w(rr(16, 32, 76, 56, 18), "M54 32V18", P(54, 14, 7)) + v(P(40, 58, 6), P(68, 58, 6), "M4 54V66M104 54V66"),
    search=w(Q(46, 46, 34), "M72 72L98 98") + v("M28 46C28 35 35 28 46 28"),
    downloads=w("M54 10V64M30 42L54 66L78 42") + v("M10 70V84C10 92 14 97 22 97H86C94 97 98 92 98 84V70"),
    cloud=w("M36 84H28C14 84 7 75 7 63S15 43 27 42C31 25 42 16 56 16C72 16 83 27 85 44C95 45 101 53 101 63C101 75 94 84 82 84H74") + v("M55 99V56M40 70L55 55L70 70"),
    people=w(Q(40, 36, 17), "M8 94C9 74 20 66 40 66S71 74 72 94") + v("M68 20C86 22 88 48 70 52", "M82 66C94 69 99 78 100 94"),
    plants=w("M26 70H82L76 100H32Z", "M54 70V42") + v("M54 56C32 56 18 44 16 20C40 20 54 34 54 56ZM54 46C54 26 68 12 92 10C92 34 76 46 54 46Z"),
    sleep=w("M50 14A44 44 0 1 0 96 68A38 38 0 0 1 50 14Z") + v("M70 14H94L72 42H96"),
    calm=w("M54 20C72 40 72 66 54 90C36 66 36 40 54 20Z", "M36 40C22 34 12 36 6 40C8 66 26 88 54 90C82 88 100 66 102 40C96 36 86 34 72 40"),
    sports=w(Q(54, 54, 45), "M54 9V99M9 54H99") + v("M24 24C42 40 42 68 24 84M84 24C66 40 66 68 84 84"),
    work=w(rr(8, 32, 92, 62, 12), "M36 32V20C36 14 39 11 45 11H63C69 11 72 14 72 20V32") + v("M12 58C38 70 70 70 96 58"),
    gifts=w("M16 54V98H92V54", "M8 34H100V54H8Z", "M54 32C34 32 24 24 28 14C34 4 50 12 54 32C58 12 74 4 80 14C84 24 74 32 54 32Z") + v("M54 56V96"),
    tasks=w(rr(14, 16, 80, 84, 12), F(rr(34, 6, 40, 20, 7))) + v("M28 48L36 56L48 40M28 76L36 84L48 68M62 50H78M62 78H78"),
    meetings=w(rr(16, 10, 76, 54, 10), P(26, 86, 8.4), P(54, 86, 8.4), P(82, 86, 8.4)) + v("M32 46L46 34L58 43L76 27"))


def slanted(m, n, size, lift, y0):
    """A flat picture laid on the slant: turned, pressed, and lifted by so many units."""
    c, s = math.cos(math.radians(YAW)), math.sin(math.radians(YAW)); k = n / 108; i = np.linalg.inv(np.array([[c, -s], [TILT * s, TILT * c]]) * size)
    to = np.array([54, y0 - lift]) * k; o = np.array([54, 54]) * k - i @ to; im = Image.fromarray(np.uint8(np.clip(m, 0, 1) * 255))
    return np.asarray(im.transform((n, n), Image.AFFINE, (i[0, 0], i[0, 1], o[0], i[1, 0], i[1, 1], o[1]), Image.BICUBIC), np.float32) / 255


def draw(job, px, dark):
    n = 2 * px; k = n / 108; y, x = np.mgrid[:n, :n] / n; flat = lambda l: mask(l, n); mid = 52
    top = slanted(flat([F(rr(54 - SIDE / 2, 54 - SIDE / 2, SIDE, SIDE, 21))]), n, 1, 0, mid); body = top.copy()
    z, deep = 1, round(THICK * k) - 1                              # drawn out downwards, in steps that double
    while deep > 0:
        body = np.maximum(body, np.roll(body, min(z, deep), 0)); deep -= z; z *= 2
    part = lambda u, z: slanted(flat([G([l for t, l in NIGHTS[job] if t == u])]), n, .737, z, mid + 4) if any(t == u for t, _ in NIGHTS[job]) else top * 0
    hi, near, lo = part("hi", HIGH), part("in", HIGH), part("lo", LOW)
    c = np.ones((n, n, 1)) * (hx("#121318") + .05 * np.clip(1 - x * 1.4, 0, 1)[..., None])                        # the side
    face = hx("#17181D") + (hx("#3C3E48") - hx("#17181D")) * np.clip(1.15 - 1.1 * (.45 * x + y), 0, 1)[..., None]; c = over(c, (face, top))
    line = np.clip(top - np.roll(top, -round(1.1 * k), 0), 0, 1) * .5 + np.clip(top - np.roll(top, round(1.1 * k), 0), 0, 1) * .6     # the bright edge of the face
    c = c + (1 - c) * (line * .55)[..., None]
    for m, z, r, much in ((np.maximum(hi, near * .6), HIGH + 3, 2.4, .85), (lo, LOW + 2, 1.8, .5)):                                               # their light on the tile, straight below
        c = c + (1 - c) * (np.clip(blur(np.roll(m, round(z * k), 0), r * k) * much, 0, .5) * top)[..., None]
    c = over(c, (hx("#DDE1EC"), lo)); c = over(c, (np.clip(c * .35, 0, 1), np.clip(blur(np.roll(hi, round(1.5 * k), 0), .8 * k), 0, 1) * .5 * (1 - hi))); c = over(over(c, (hx("#DDE1EC"), near)), (hx("#FFFFFF"), hi))
    a = np.maximum(body, np.maximum(np.maximum(hi, near), lo)); e = np.maximum.reduce([a] + [np.roll(a, (round(1.5 * k * math.sin(q)), round(1.5 * k * math.cos(q))), (0, 1)) for q in np.arange(0, 6.28, .2618)])
    return done(over(np.ones((n, n, 1)) * hx("#E4E7F0"), (c, a)), e, px)


STYLE = dict(name="Night Tiles", has=tuple(NIGHTS), draw=draw)
