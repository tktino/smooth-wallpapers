"""Gray and Black: two solid parts per thing, of the same weight. Gray is the thing, black is the part that acts. Plump, very round corners, and a clean gap where the parts meet. At night black turns white and the gray turns dark."""
from quiet import *

FON = "M6 48C6 25 28 15 54 15S102 25 102 48V57C102 64 97 68 90 67L78 64C72 62 69 58 69 52V48C60 45 48 45 39 48V52C39 58 36 62 30 64L18 67C11 68 6 64 6 57Z"
CLOUDY = "M29 92C15 92 5 82 5 69S15 46 28 46C32 33 43 25 56 25C71 25 82 35 85 49C96 50 103 58 103 70S94 92 81 92Z"
HEARTY = "M54 99C24 80 5 61 5 38C5 21 17 10 32 10C42 10 50 15 54 23C58 15 66 10 76 10C91 10 103 21 103 38C103 61 84 80 54 99Z"
TWO = dict(
    phone=[g(tilt(-135, FON, at=(54, 44), move=(-9, 12))), k(l_("M66 11C84 13 95 24 97 42", 13)), k(l_("M64 34C70 35 73 38 74 44", 12))],
    messages=[g(rr(4, 6, 82, 62, 21)), g(l_("M20 60V78L36 64", 9), 0), k(rr(38, 42, 66, 48, 18), 4.4), k(l_("M90 80V98L74 86", 9), 0), x(disc(54, 66, 4.8)), x(disc(71, 66, 4.8)), x(disc(88, 66, 4.8))],
    mail=[g(rr(4, 16, 100, 78, 20)), k("M10 14H98C107 14 108 25 101 30L64 57C58 61 50 61 44 57L7 30C0 25 1 14 10 14Z", 4.6)],
    camera=[g(rr(4, 26, 100, 70, 20)), g("M30 32C33 14 37 11 45 11H63C71 11 75 14 78 32Z", 0), k(disc(54, 60, 23), 4.6), x(disc(46.5, 52.5, 5.4))],
    photos=[g(rr(5, 8, 98, 92, 24)), x(disc(72, 34, 9)), k("M5 78C18 58 28 47 36 47C46 47 54 66 60 72C66 64 71 60 77 60C86 60 95 70 103 82V80C103 95 95 100 80 100H28C13 100 5 95 5 80Z", 4.2)],
    maps=[g("M8 45C8 40 11 37 15 38L38 44L70 36L95 42C99 43 101 46 101 50V93C101 98 97 101 92 99L70 94L38 102L14 96C10 95 8 92 8 88Z"), k("M54 6C37 6 26 18 26 33C26 50 42 60 48 74C50 80 58 80 60 74C66 60 82 50 82 33C82 18 71 6 54 6Z", 4.6), x(disc(54, 33, 9.5))],
    calendar=[g("M6 46H102V78C102 94 95 101 80 101H28C13 101 6 94 6 78Z"), k("M6 45V36C6 22 14 15 28 15H80C94 15 102 22 102 36V45Z"), k(l_("M32 11V22M76 11V22", 12), 0), x(disc(34, 66, 6.4)), x(disc(54, 66, 6.4)), x(disc(74, 66, 6.4)), x(disc(34, 84, 6.4)), x(disc(54, 84, 6.4))],
    clock=[g(disc(54, 54, 48)), k(l_("M54 27V56L74 68", 13), 4)],
    music=[g("M33 27C33 19 36 16 43 14L88 5C95 4 99 7 99 14V74H84V40L48 47V84H33Z"), k(disc(29, 85, 20), 4), k(disc(80, 75, 20), 4)],
    weather=[k(disc(74, 34, 24)), g(tilt(0, CLOUDY, move=(-2, 9)), 4.6)],
    settings=[g(tilt(0, disc(54, 54, 39), l_("".join(f"M54 54L{f(54+42*math.sin(math.radians(a)))} {f(54-42*math.cos(math.radians(a)))}" for a in range(0, 360, 45)), 17))), k(disc(54, 54, 21), 5), x(disc(54, 54, 7))],
    store=[g("M15 52H93V84C93 96 87 102 76 102H32C21 102 15 96 15 84Z"), x("M42 108V84C42 70 66 70 66 84V108Z"), k("M22 8H86C92 8 95 11 97 16L105 38C107 58 80 60 72 48C66 60 42 60 36 48C28 60 1 58 3 38L11 16C13 11 16 8 22 8Z", 4.2)],
    health=[g(HEARTY), k(l_("M22 52H38L48 34L60 68L69 52H86", 11), 4)],
    food=[g(tilt(0, l_("M18 10V34C18 52 50 52 50 34V10M34 10V48", 10), l_("M34 50V94", 15))), k("M66 14C66 5 74 3 80 7C94 17 96 42 92 58C91 62 88 64 84 64V93C84 105 66 105 66 93Z")],
    home=[g("M17 54L54 26L91 54V84C91 95 85 101 74 101H34C23 101 17 95 17 84Z"), x("M43 108V82C43 68 65 68 65 82V108Z"), k(l_("M11 50L48 16.5C52 13 56 13 60 16.5L97 50", 17.5), 4)],
    pets=[g("M12 60H96C101 60 104 64 103 69L98 91C96 98 92 101 85 101H23C16 101 12 98 10 91L5 69C4 64 7 60 12 60Z"), k(tilt(-14, "M30 23H78V37H30Z", disc(27, 21, 11.5), disc(27, 39, 11.5), disc(81, 21, 11.5), disc(81, 39, 11.5), at=(54, 30), move=(0, -3.5)))])
stick = lambda *l: tilt(40, *l, at=(54, 54), move=(17, 11))          # a pencil or a brush that lies over the lower right corner
TWO.update(
    video=[g(rr(5, 50, 98, 54, 18)), x(play(53, 77)), k(tilt(-10, rr(6, 14, 96, 20, 8)), 0), x(tilt(-10, l_("M39 7L29 41M64 7L54 41M89 7L79 41", 6)))],
    browser=[g(disc(50, 50, 46)), x(disc(66, 97, 10)), x(l_("M50 2C26 30 26 70 50 98C74 70 74 30 50 2M2 36H98M2 65H98", 5)), k("M56 57C53 50 58 46 64 48L99 62C106 65 106 72 99 74L88 78L83 90C80 97 73 96 70 89Z", 4.6)],
    files=[g(FOLD1), g(rr(20, 40, 68, 14, 5), 3.4), k("M10 56H98C104 56 106 59 105 64L100 88C98 97 94 100 84 100H24C14 100 10 97 8 88L3 64C2 59 4 56 10 56Z", 4)],
    notes=[g(rr(6, 4, 78, 98, 20)), x(l_("M26 28H62M26 46H52", 7.5)), x("M108 40L44 86V108H108Z"), k(stick(NIB), 4.6), x(stick(l_("M38 21H70", 4.4)))],
    calculator=[k("M14 40V26C14 11 21 4 36 4H72C87 4 94 11 94 26V40Z"), x(rr(30, 17, 48, 12, 6)), g("M14 46H94V82C94 97 87 104 72 104H36C21 104 14 97 14 82Z"), *[x(disc(X, Y, 6.4)) for X in (34, 54, 74) for Y in (64, 85)]],
    games=[g(PAD), k(l_("M32 36V60M20 48H44", 11), 3.4), k(disc(67, 57, 7), 3.4), k(disc(82, 43, 7), 3.4)],
    contacts=[g(rr(6, 4, 80, 100, 22)), g(l_("M97 24V34M97 49V59M97 74V84", 11)), k(disc(46, 35, 13.5), 3.6), k(buste(46, 62, .84), 3.6)],
    wallet=[k(l_("M27 24L78 11", 17)), g(rr(3, 29, 98, 73, 21)), k(rr(62, 52, 44, 28, 14), 4.4), x(disc(77, 66, 5))],
    bank=[k(ROOF), x(disc(54, 29, 6)), g(l_("M22 57V73M54 57V73M86 57V73", 16)), g(rr(4, 87, 100, 17, 8))],
    shopping=[g(BASKET), x(l_("M47 40L50 62M66 40V62M85 40L81 62", 5.6)), k(l_("M7 13H12C17 13 19 15 20 20L32 74C34 82 38 86 46 86H88", 11), 4), k(disc(48, 99, 7.6), 0), k(disc(82, 99, 7.6), 0)],
    flights=[g(disc(44, 64, 40)), k(tilt(45, PLANE, move=(9, -5), size=.86), 4.4)],
    travel=[k(l_("M37 30V19C37 12 41 9 48 9H60C67 9 71 12 71 19V30", 11), 0), g(rr(4, 27, 100, 68, 21)), k(rr(33, 27, 42, 68, 1), 4), x(star5(54, 61, 13, 6.5)), g(l_("M20 98V99M88 98V99", 12), 0)],
    car=[k("M24 41L31 20C34 12 38 9 46 9H62C70 9 74 12 77 20L84 41Z"), x(put(SCREEN, 13.5, 5.5, .75)), k(l_("M22 84V95M86 84V95", 17), 0), g("M20 46H88C99 46 104 51 104 62V74C104 83 99 87 90 87H18C9 87 4 83 4 74V62C4 51 9 46 20 46Z", 3.4), x(disc(24, 65, 7)), x(disc(84, 65, 7)), x(l_("M46 70H62", 7))],
    train=[k(l_("M32 90L22 102M76 90L86 102", 11), 0), k("M16 48V28C16 11 25 3 41 3H67C83 3 92 11 92 28V48Z"), x(rr(30, 17, 48, 19, 8)), g("M16 53H92V64C92 80 84 87 68 87H40C24 87 16 80 16 64Z", 0), x(disc(36, 69, 6.6)), x(disc(72, 69, 6.6))],
    fitness=[g(tilt(-38, "M32 46H76V62H32Z")), g(tilt(-38, rr(2, 33, 16, 42, 8))), g(tilt(-38, rr(90, 33, 16, 42, 8))), k(tilt(-38, rr(21, 17, 18, 74, 9)), 4), k(tilt(-38, rr(69, 17, 18, 74, 9)), 4)],
    news=[k(BACKPAGE), g(PAGE), k(rr(17, 24, 53, 25, 8), 3.4), x(l_("M22 64H65M22 80H50", 7.4))],
    books=[g(rr(4, 14, 27, 90, 9)), g(rr(36, 4, 27, 100, 9)), x(l_("M12 32H23M12 86H23M44 22H55M44 86H55", 6)), k(tilt(-13, rr(71, 15, 27, 87, 9), at=(86, 60)), 0), x(tilt(-13, l_("M79 34H90M79 84H90", 6), at=(86, 60)))],
    recorder=[k(rr(33, 2, 42, 64, 21)), x(l_("M47 24H61M47 40H61", 6.4)), g(l_("M15 48V49A39 39 0 0 0 93 49V48M54 90V97M36 100H72", 12))],
    podcasts=[g(l_("M17 62V50A37 37 0 0 1 91 50V62", 14)), k(rr(4, 55, 33, 48, 15), 4), k(rr(71, 55, 33, 48, 15), 4)],
    radio=[g(l_("M26 28L86 8", 11), 0), g(rr(3, 32, 102, 69, 21)), k(disc(35, 66, 21), 4), x(disc(35, 66, 6.4)), x(l_("M71 55H88", 8.4)), x(disc(71, 77, 6)), x(disc(88, 77, 6))],
    tv=[g(l_("M34 8L53 27L74 8M28 92L22 102M80 92L86 102", 11), 0), g(rr(3, 27, 102, 67, 21)), k(rr(15, 39, 59, 43, 13), 3.6), x(disc(89, 51, 5.6)), x(disc(89, 70, 5.6))],
    translate=[g(rr(2, 2, 62, 56, 18)), g(l_("M14 50V67L30 54", 9), 0), k(rr(38, 34, 68, 64, 19), 4.4), k(l_("M91 90V103L76 92", 9), 0), z(abc(23, 25, 1, 4.4)), z(wen(72, 64.5, .98, 5))],
    school=[g(SKULL), k(BOARD, 4.4), k(l_("M99 48V74", 9), 3.4), k(disc(99, 86, 8.4), 0)],
    drawing=[g(PAINT), x(disc(27, 46, 8)), x(disc(45, 26, 8)), x(disc(22, 69, 7)), k(tilt(38, l_("M54 -2V46", 12), "M46 54H62C66 54 67 57 67 61C67 74 58 78 56 90C55 93 53 93 52 90C50 78 41 74 41 61C41 57 42 54 46 54Z", move=(10, 4)), 4.4)],
    recipes=[k(HAT), x(l_("M44 46V62M64 46V62", 6)), g("M27 80H81V88C81 98 76 103 66 103H42C32 103 27 98 27 88Z", 0)],
    coffee=[g(l_("M76 50H84C104 50 104 82 80 82", 11), 0), g(CUP), k(l_("M24 7C16 14 32 18 24 26M44 7C36 14 52 18 44 26M64 7C56 14 72 18 64 26", 10))],
    tickets=[g(tilt(-14, put(TICKET, 12, -2, .84, .8))), k(tilt(-14, put(TICKET, 6, 22, .92, .9)), 4.4), x(tilt(-14, l_("M37 50V51M37 66V67M37 82V83", 6))), x(tilt(-14, star5(66, 71, 15, 7.4)))],
    flashlight=[k(tilt(40, "M26 0H82C90 0 93 6 90 13L78 38H30L18 13C15 6 18 0 26 0Z", size=.86)), g(tilt(40, "M34 44H74V94C74 102 70 106 62 106H46C38 106 34 102 34 94Z", size=.86), 0), x(tilt(40, l_("M54 62V76", 9), size=.86))],
    compass=[k(l_("M44 6H64", 10), 0), g(disc(54, 57, 46)), k(NEEDLE, 4), x(disc(54, 57, 5.4))],
    scanner=[g(l_("M11 28V24C11 14 15 11 24 11H28M80 11H84C93 11 97 14 97 24V28M97 80V84C97 94 93 97 84 97H80M28 97H24C15 97 11 94 11 84V80", 12)), g("M28 42V34C28 27 32 24 39 24H69C76 24 80 27 80 34V42Z"), g("M28 66V74C28 81 32 84 39 84H69C76 84 80 81 80 74V66Z"), k(l_("M9 54H99", 13), 0)],
    passwords=[g(tilt(-40, "M52 45H100C105 45 108 48 108 53V74C108 79 94 79 94 74V64H85V71C85 76 71 76 71 71V64H52Z")), k(tilt(-40, disc(27, 54, 27)), 4), x(tilt(-40, disc(24, 54, 10)))],
    security=[g(GUARD), ("w", F("M54 0H108V108H54Z"), 0), x(tick(54, 53, 1.2, 10.5))],
    assistant=[g(l_("M54 28V17", 9), 0), k(disc(54, 11, 9)), g(l_("M5 56V72M103 56V72", 9)), g(rr(13, 28, 82, 72, 25)), k(rr(24, 42, 60, 34, 16), 3.8), x(rr(37, 52, 9, 14, 4.5)), x(rr(62, 52, 9, 14, 4.5)), x(l_("M46 87H62", 6))],
    search=[g(disc(43, 43, 40)), x(disc(43, 43, 23)), k(l_("M80 80L94 94", 20), 4.4)],
    downloads=[k(PULL), g(l_("M10 74V84C10 93 14 97 23 97H85C94 97 98 93 98 84V74", 14), 3.4)],
    cloud=[g(tilt(0, CLOUDY, move=(0, -9))), k("M50 45C53 42 55 42 58 45L77 63C81 67 79 72 73 72H64V97C64 104 44 104 44 97V72H35C29 72 27 67 31 63Z", 4.6)],
    people=[g(disc(77, 32, 17)), g(buste(78, 64, 1.05)), k(disc(38, 31, 21), 4.4), k("M2 86C2 46 74 46 74 86C74 97 68 102 58 102H18C8 102 2 97 2 86Z", 4.4)],
    plants=[k(LEAF1), k(LEAF2), k(l_("M54 46V68", 9), 0), g(POT, 4)],
    sleep=[g(BIGMOON), k(l_("M70 10H96L72 40H99", 13), 4)],
    calm=[g(SIDE1), g(SIDE2), k(MID, 4.4)],
    sports=[g(disc(54, 54, 49)), ("w", F("M20 12C46 34 46 74 20 96H0V12ZM88 12C62 34 62 74 88 96H108V12Z"), 0), x(l_("M54 0V108M36 54H72M20 12C46 34 46 74 20 96M88 12C62 34 62 74 88 96", 5))],
    work=[k(l_("M37 30V20C37 13 41 10 48 10H60C67 10 71 13 71 20V30", 11), 0), k("M4 58V46C4 33 11 27 24 27H84C97 27 104 33 104 46V58C76 70 32 70 4 58Z", 0), g("M4 64C32 76 76 76 104 64V79C104 93 97 99 84 99H24C11 99 4 93 4 79Z", 0), k(rr(45, 57, 18, 23, 7), 3.6)],
    gifts=[k(BOW1), k(BOW2), k(rr(3, 34, 102, 25, 9), 0), g("M11 65H97V86C97 98 91 104 79 104H29C17 104 11 98 11 86Z", 0), x(l_("M54 66V108", 6))],
    tasks=[*[k(tick(20, Y, .9, 10.5)) for Y in (20, 54, 88)], *[g(l_(f"M55 {Y}H{X}", 15)) for Y, X in ((20, 96), (54, 96), (88, 82))]],
    meetings=[g(rr(2, 20, 73, 70, 22)), x(disc(38.5, 44, 9.6)), x(buste(38.5, 64, .56)), k(put(LENS, -2, 0), 0)])
TONES = (("#B3B5BA", "#0D0E12"), ("#474950", "#FFFFFF"))              # the thing and the part that acts, by day and at night


def parts(l, n, size=.94, r=1.5):
    """The two masks, soft at every corner."""
    u = n / 108; a, b = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32)
    for kind, d, gap in l:
        if kind == "z": continue
        m = mask([G([d], size=size)], n)
        if kind == "x":
            a, b = a * (1 - m), b * (1 - m); continue
        if kind == "w":                          # what is gray here turns black
            a, b = a * (1 - m), np.maximum(b, a * m); continue
        if kind == "v":                          # and what is black here turns gray
            a, b = np.maximum(a, b * m), b * (1 - m); continue
        free = 1 - (np.clip(around(m, gap * u), 0, 1) if gap else m); a, b = a * free, b * free
        if kind == "g":
            a = np.maximum(a, m)
        else:
            b = np.maximum(b, m)
    s = lambda m: np.clip((blur(m, r * u) - .5) * r * u * 2.2 + .5, 0, 1)
    a, b = s(a), s(b)
    for kind, d, gap in l:
        if kind == "z": m = 1 - mask([G([d], size=size)], n); a, b = a * m, b * m
    return a, b


def inked(l, tones, px, **q):
    n = 2 * px; a, b = parts(l, n, **q); t = (b / np.maximum(a + b, 1e-4))[..., None]
    return done(hx(tones[0]) * (1 - t) + hx(tones[1]) * t, np.maximum(a, b), px)


ROUNDER = {j: dict(r=r) for r, l in ((1.8, "wallet video browser notes drawing tickets scanner calm"), (2.1, "sleep tasks")) for j in l.split()}      # these have corners that need to be a little rounder
STYLE = dict(name="Gray and Black", halo=.95, has=tuple(TWO), draw=lambda job, px, dark: inked(TWO[job], TONES[bool(dark)], px, **ROUNDER.get(job, {})))
