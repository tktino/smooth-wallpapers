"""The desk of 1890: leather, brass, wood, paper and ink. Everything has been used: leather is rubbed pale at its edges, paper is brown there, brass has gone dark in places."""
from matter import *

HIDE, OXBLOOD, GREEN, MAHOGANY, OAK, BRASS_, PAPER, LEAF, INK, EBONY, WAX, SEPIA = "#8A4A26", "#79262A", "#2F5A45", "#7C4224", "#A8713C", "#D2A04A", "#EFE0BC", "#E2CD9E", "#2C2A38", "#37322F", "#B3282A", "#7A5836"
heart = "M54 100C24 78 6 60 6 37C6 19 19 8 34 8C43 8 50 13 54 21C58 13 65 8 74 8C89 8 102 19 102 37C102 60 84 78 54 100Z"
brass = lambda *q, r=3, **k: M("brass", BRASS_, *q, r=r, **k)
at = lambda x, y, r, a: (x + r * math.sin(math.radians(a)), y - r * math.cos(math.radians(a)))
studs = lambda r, *q: [brass(C(x, y, r), r=r * .7, drop=.4) for x, y in q]
stitch = lambda *d: I("#E3BE84", 1.9, *d, solid=.9)


def dashes(d, on=4.6, off=4):
    """A seam: short stitches along a line."""
    out = []
    for q, closed in trace(d):
        q = np.array(q + q[:1] if closed else q, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; g = lambda s: (np.interp(s, l, q[:, 0]), np.interp(s, l, q[:, 1]))
        for s in np.arange(1, l[-1] - on, on + off):
            a, b = g(s), g(s + on); out.append(f"M{a[0]:.1f} {a[1]:.1f}L{b[0]:.1f} {b[1]:.1f}")
    return stitch(*out)


def seal(x, y, r, sign="M54 38L58 49L70 54L58 59L54 70L50 59L38 54L50 49Z"):
    """Wax, pressed by hand."""
    d = petals(x, y, r, r * .07, 7, 10); return [M("enamel", WAX, d, r=r * .34, gloss=.5, rough=.8), M("enamel", "#9C1F23", C(x, y, r * .62), r=2.4, up=-.8, drop=0, gloss=.4), M("enamel", WAX, G([F(sign)], size=r / 42, move=(x - 54, y - 54)), r=1.6, drop=.3, gloss=.5)]


def cat(fur, stripe, eye):
    """A cat's head around 54, 54."""
    return [M("plain", fur, "M16 10C20 4 26 8 40 21Q54 17 68 21C82 8 88 4 92 10C98 24 99 36 101 50C106 78 84 97 54 97S2 78 7 50C9 36 10 24 16 10Z", r=18, up=.6), I("#D99A8A", 1, F("M22 19L35 28C29 31 25 35 22 41Z"), F("M86 19L73 28C79 31 83 35 86 41Z"), solid=.9),
            I(stripe, 5.4, "M54 19V34M41 21L44 33M67 21L64 33M10 58L23 60M12 70L24 68M98 58L85 60M96 70L84 68", solid=.85), M("plain", "#F4EDE0", "M54 46C49 60 36 59 31 72C27 86 40 95 54 95S81 86 77 72C72 59 59 60 54 46Z", r=9, up=.4, drop=0),
            M("glass", eye, C(35, 52, 10.4), C(73, 52, 10.4), r=4, up=.5, drop=0, gloss=.3), I("#1B1720", 1, C(36, 52, 6.6), C(72, 52, 6.6), rough=0), I("#FFFFFF", 1, C(33, 48.6, 2.8), C(69, 48.6, 2.8), rough=0), M("plain", "#C97767", "M46 66H62C62 71 58 75 54 76C50 75 46 71 46 66Z", r=3, drop=.3), I("#4A342B", 3, "M54 76V79C51 86 43 85 41 80M54 79C57 86 65 85 67 80")]


LIB = dict(
    # bells in front, the receiver across the fork
    phone=[brass(L("M88 82H102V70", "a", 5), r=2.4), M("enamel", EBONY, C(102, 67, 5), r=4), M("wood", MAHOGANY, "M22 54H86L94 96H14Z", r=4), M("wood", MAHOGANY, rr(6, 93, 96, 12, 4), r=4), brass(L("M36 57V42M72 57V42", "a", 7), r=3), brass(L("M26 40C28 50 44 50 46 40M62 40C64 50 80 50 82 40", "a", 5.4), r=2.4), *[q for x in (38, 70) for q in (brass(C(x, 75, 14.5), r=11), brass(C(x, 75, 3.6), r=2.4, drop=.5))],
           M("enamel", EBONY, "M6 34C6 16 28 7 54 7S102 16 102 34V37C102 42 98 44 94 43L80 40C76 39 74 37 74 33V29C62 25 46 25 34 29V33C34 37 32 39 28 40L14 43C10 44 6 42 6 37Z", r=8, up=.8), brass("M5 33L35 28V34L6 40Z", r=2), brass("M103 33L73 28V34L102 40Z", r=2)],
    # two notes: one of leather, one of paper
    messages=[M("leather", GREEN, "M48 6H92C100 6 105 11 105 19V50C105 58 100 63 92 63H90V77L76 63H48C40 63 35 58 35 50V19C35 11 40 6 48 6Z", r=4), dashes("M48 11H92C97 11 100 14 100 19V50C100 55 97 58 92 58H78"), M("paper", PAPER, "M16 32H66C74 32 79 37 79 45V76C79 84 74 89 66 89H42L22 105V89H16C8 89 3 84 3 76V45C3 37 8 32 16 32Z", r=2.4, rough=.4),
              I(INK, 3.4, "M15 49C20 44 23 54 28 49S36 54 41 49S49 54 54 49S62 53 66 49M15 62C20 57 23 67 28 62S36 67 41 62S49 66 53 62M15 75C20 70 23 80 28 75S34 79 38 75", solid=.85), *studs(4.4, (70, 41))],
    mail=[M("paper", PAPER, "M7 20L99 17C102 17 104 19 104 22L105 87C105 90 103 92 100 92L9 94C6 94 4 92 4 89L3 24C3 22 5 20 7 20Z", r=2.4, rough=.4), I(SEPIA, 2, "M7 91L44 58M102 89L64 57", solid=.6), M("paper", LEAF, "M5 21L101 18C103 19 103 22 101 24L61 64C57 68 51 68 47 64L5 25C4 23 4 22 5 21Z", r=2.4, rough=.4), *seal(54, 61, 18)],
    # a box, a bellows, a lens of brass
    camera=[brass(L("M36 16C36 2 72 2 72 16", "a", 5), r=2.4), M("wood", MAHOGANY, rr(4, 15, 100, 84, 6), r=4), brass(rr(4, 15, 14, 14, 3), rr(90, 15, 14, 14, 3), rr(4, 85, 14, 14, 3), rr(90, 85, 14, 14, 3), r=1.6, drop=.4), *[M("leather", (OXBLOOD, "#6B1D22")[i % 2], rr(54 - q, 57 - q * .93, 2 * q, 2 * q * .93, 5), r=2.6, up=1, drop=.7) for i, q in enumerate((38, 33.5, 29.5, 26))], brass(C(54, 57, 23), r=5), M("enamel", INK, C(54, 57, 15.5), r=4, up=-.6, drop=0), M("glass", "#4B6E86", C(54, 57, 11.5), r=9, up=.7), I("#FFFFFF", 3.2, arc(54, 57, 7, -75, -10), solid=.85), *studs(2.6, *[at(54, 57, 19.4, a) for a in (45, 135, 225, 315)])],
    # brown with age
    photos=[*put([M("paper", LEAF, R(8, 12, 92, 82), r=2, rough=.3), I(SEPIA, 1, R(17, 21, 74, 56), solid=.5)], 58, 51, .86, 9),
            *put([M("paper", PAPER, R(4, 10, 100, 88), r=2, rough=.3), M("plain", "#CDAE7C", R(13, 19, 82, 60), r=1.2, up=-1, drop=0), M("plain", "#F2E3BF", C(72, 35, 8), r=2, up=.2, drop=0), M("plain", "#9C7748", "M13 62L36 34L52 54L66 42L95 68V79H13Z", r=2, up=.4, drop=0), I("#F2E3BF", 1, F("M36 34L28 44L34 43L38 47L44 44Z"), solid=.85), M("plain", "#5E4026", "M13 68C34 60 50 72 66 68S88 66 95 70V79H13Z", r=2, up=.4, drop=0), I("#3F2A19", 1, F("M24 72L30 52L36 72Z"), F("M34 74L40 56L46 74Z")), brass("M1 7H20L1 26Z", "M107 7V26L88 7Z", "M1 101V82L20 101Z", "M107 101H88L107 82Z", r=1.6, drop=.4)], 51, 56, .87, -5)],
    # a chart that has been rolled and unrolled
    maps=[M("paper", PAPER, "M10 24H98V94H10Z", r=1.6, rough=.5), I("#7E9A93", 1, F("M10 24H46C40 34 52 40 44 50C36 58 24 52 10 60Z"), F("M98 94H58C60 84 72 86 74 76C76 68 90 70 98 62Z"), solid=.55), I(SEPIA, 2, "M46 24C40 34 52 40 44 50C36 58 24 52 10 60M58 94C60 84 72 86 74 76C76 68 90 70 98 62", solid=.8), I(WAX, 3, "M20 84L25 80M32 76L38 74M45 76L50 79", solid=.9), I(SEPIA, 2, "M82 34V52M73 43H91", solid=.7),
          *[M("paper", LEAF, rr(x, 17, 13, 80, 6), r=6) for x in (3, 92)], *[M("wood", MAHOGANY, rr(x + 2.5, y, 8, 9, 3), r=3) for x in (3, 92) for y in (10, 96)], M("leather", OXBLOOD, "M54 88C50 73 31 58 31 35A23 23 0 0 1 77 35C77 58 58 73 54 88Z", r=8), brass(ring(54, 35, 13, False) + ring(54, 35, 7.4), r=2.4)],
    # a leaf for each day
    calendar=[M("wood", MAHOGANY, rr(5, 12, 98, 92, 7), r=4), M("paper", LEAF, R(14, 36, 80, 60), r=1.4), M("paper", PAPER, "M14 36H94V80L80 94H14Z", r=1.4, rough=.3), M("paper", "#D6BC86", "M94 80C88 80 84 79 80 78C82 84 81 89 80 94Z", r=2), M("leather", OXBLOOD, "M12 14H96C100 14 102 16 102 20V37H6V20C6 16 8 14 12 14Z", r=3), I(INK, 7.6, "M28 55L38 49V82M51 50H74L60 82", solid=.95), *[brass(rr(x, 4, 8, 22, 4), r=3) for x in (26, 74)]],
    # it stands on the mantel
    clock=[M("wood", MAHOGANY, "M16 94V48C16 24 32 6 54 6S92 24 92 48V94Z", r=5), M("wood", OAK, "M23 92V48C23 28 36 13 54 13S85 28 85 48V92Z", r=2, up=-.8, drop=0, ang=90), M("wood", MAHOGANY, rr(7, 88, 94, 11, 3), r=3), brass(C(18, 101, 5), C(90, 101, 5), r=3), brass(ring(54, 49, 33, False) + ring(54, 49, 26), r=3.4), M("paper", PAPER, C(54, 49, 27), r=1, drop=0), I(INK, 3, *["M%.1f %.1fL%.1f %.1f" % (*at(54, 49, 19.5, a), *at(54, 49, 23.5, a)) for a in range(0, 360, 30)], solid=.9), M("enamel", INK, L("M54 52V32", "a", 4.8), L("M54 49L67 56", "a", 4.8), r=1.6, drop=.6), brass(C(54, 49, 4), r=2.6), *studs(3, (54, 88))],
    # turn the crank
    music=[brass(L("M88 88H103V78", "a", 5), r=2.4), M("wood", MAHOGANY, rr(10, 76, 80, 22, 3), r=3), M("wood", MAHOGANY, rr(4, 94, 92, 10, 3), r=3), M("enamel", EBONY, "M14 74C14 66 84 66 84 74S14 82 14 74Z", r=2), M("leather", OXBLOOD, "M40 74C40 71 58 71 58 74S40 77 40 74Z", r=1, drop=0), brass(L("M66 48C78 62 74 72 60 73", "a", 8), r=4), brass(petals(58, 35, 31, 2.6, 10), r=5), brass(C(58, 35, 25), r=20, up=-.9, drop=0), I("#5E3A10", 2.2, *["M%.1f %.1fL%.1f %.1f" % (*at(60, 38, 9, a), *at(58, 35, 28, a)) for a in range(18, 360, 36)], solid=.75), M("enamel", "#3A2411", C(61, 39, 7.4), r=4, up=-1, drop=0), *studs(3, (24, 87), (76, 87))],
    # sun of brass, cloud of paper
    weather=[brass(cog(66, 42, 40, 27, 12, .12, .62), r=2.4), brass(C(66, 42, 24), r=10), M("paper", PAPER, "M28 88C13 88 3 79 3 67S12 48 25 47C29 33 40 25 54 25C70 25 82 36 84 51C96 52 104 59 104 70C104 81 95 88 84 88Z", r=8, up=.6), I(SEPIA, 2.4, "M18 74C26 80 38 80 46 74S66 70 74 76M34 61C42 66 52 64 58 58M78 66C84 70 90 70 95 66", solid=.6), *[M("glass", "#4F7C9C", f"M{x} 90C{x+7} 98 {x+6} 106 {x} 106S{x-7} 98 {x} 90Z", r=4) for x in (28, 54, 80)]],
    # from the inside of the clock
    settings=[brass(cog(43, 45, 41, 32, 12, .42, .62) + "".join(f"M{'L'.join('%.1f %.1f' % at(43, 45, q, a + b) for q, b in ((12, 22), (25, 33), (25, 0), (25, -33), (12, -22)))}Z" for a in ()), r=3), brass(C(43, 45, 26), r=2, up=-.8, drop=0), *[brass(L("M43 45L%.1f %.1f" % at(43, 45, 26, a), "a", 7), r=2.4, drop=.7) for a in range(0, 360, 72)], brass(C(43, 45, 11), r=5), M("enamel", EBONY, C(43, 45, 4), r=2), M("brass", "#A9684A", cog(80, 80, 26, 19, 9, .44, .64, 10), r=3), M("brass", "#A9684A", C(80, 80, 12), r=3, up=-.7, drop=0), brass(C(80, 80, 6), r=3), I("#5A3A14", 2, "M76 80H84")],
    # wrapped by the shopkeeper
    store=[M("leather", HIDE, L("M36 40V26C36 0 72 0 72 26V40", "a", 6.4), r=3), M("paper", "#C99C62", "M16 30L24 27L32 30L40 27L48 30L56 27L64 30L72 27L80 30L88 27L93 30L98 100C98 103 96 105 93 105H15C12 105 10 103 10 100Z", r=4, rough=.3), I("#7C5527", 2.2, "M26 34L22 102M82 34L86 102", solid=.5), M("paper", PAPER, rr(30, 50, 48, 36, 3), r=1.6, rough=.4), I(OXBLOOD, 2, rr(34, 54, 40, 28, 2), solid=.8), *seal(54, 68, 11), *studs(3.4, (36, 38), (72, 38))],
    # from the apothecary
    health=[M("glass", "#5E8F72", C(54, 11, 9), r=7), M("glass", "#3F7258", rr(38, 18, 32, 9, 3), r=3), M("glass", "#3F7258", "M43 26H65V36C76 38 89 42 89 54V96C89 102 86 105 80 105H28C22 105 19 102 19 96V54C19 42 32 38 43 36Z", r=9, up=.7), M("paper", PAPER, rr(24, 53, 60, 42, 2), r=1.4, rough=.4), I(INK, 1.6, rr(27.5, 56.5, 53, 35, 1), solid=.7), M("enamel", WAX, G([F(heart)], size=.27, move=(0, 20)), r=4, gloss=.45), I("#FFFFFF", 3, "M27 50C28 46 32 44 37 43", solid=.7)],
    # something to eat beside the book
    food=[M("enamel", "#F1EADB", C(54, 56, 38), r=4), I("#2E4A74", 2.6, O(54, 56, 33, "a", 2.6), solid=.85), M("enamel", "#E7DEC9", C(54, 56, 26), r=4, up=-.7, drop=0), M("enamel", WAX, "M54 44C48 36 34 39 35 53C36 66 45 75 54 72C63 75 72 66 73 53C74 39 60 36 54 44Z", r=11, up=.8, gloss=.7), M("wood", SEPIA, L("M54 45C54 38 56 34 60 31", "a", 3.6), r=1.6), M("leather", GREEN, "M58 38C62 28 72 27 78 30C75 38 66 42 58 38Z", r=3), brass("M2 8H6V30H9V8H13V30H16V8H20V34C20 41 17 44 15 46V97C15 104 7 104 7 97V46C5 44 2 41 2 34Z", r=2.4), brass("M92 6C102 14 105 32 103 58H99V97C99 104 91 104 91 97V8Z", r=2.6)],
    # a book for a roof
    home=[M("wood", MAHOGANY, R(74, 12, 13, 28), r=2.4, ang=90), M("paper", LEAF, "M54 26L92 56V103H16V56Z", r=2.4), I(SEPIA, 1.8, "M24 60H42M66 60H84M22 72H38M70 72H86M22 84H38M70 84H86M22 95H38M70 95H86", solid=.45), M("leather", GREEN, "M42 103V72A12 12 0 0 1 66 72V103Z", r=3), *studs(2.6, (61, 86)), brass(ring(54, 46, 8, False) + ring(54, 46, 4.6), r=1.6), M("glass", "#6D93A8", C(54, 46, 5), r=2, drop=0), M("paper", PAPER, "M54 13L99 49L93 57L54 27L15 57L9 49Z", r=1.4), I(SEPIA, 1, "M12 51L54 18L96 51M14 54L54 22.4L94 54", solid=.6), M("leather", OXBLOOD, "M54 3L107 45L101 53L54 16L7 53L1 45Z", r=3)],
    # she waits until you put it down
    pets=[*put(cat("#B48E66", "#5E4230", "#C9A83A"), 54, 43, .84), M("leather", OXBLOOD, rr(5, 70, 98, 34, 5), r=4), I(BRASS_, 2.4, rr(13, 77, 82, 20, 3), solid=.9), brass("M4 69H20L4 85Z", "M104 69V85L88 69Z", "M4 105V89L20 105Z", "M104 105H88L104 89Z", r=1.8, drop=.4), *[q for x in (32, 76) for q in (M("plain", "#F4EDE0", rr(x - 10, 62, 20, 17, 8), r=7, up=.7), I("#8A7F78", 1.8, f"M{x-3.2} 75V80M{x+3.2} 75V80", solid=.8))]])

draw = lambda job, px, dark: make(LIB[job], "library" + job, px, "light")
STYLE = dict(name="Leather and Brass", halo=.95, has=tuple(LIB), draw=draw)
