"""Street Party: drums, horns, bunting and paper bits, for a party in no named place. Flat and round, each color with one deeper tone. In every icon something plays or flies."""
from four import *
from drawing import Drawings

OR, PI, GR, YE, VI, CR, TE = "#FF7A1A", "#FF3D8B", "#12B76A", "#FFC61A", "#7B3FE4", "#FFF3DC", "#18B8D8"
DEEP = {OR: "#D9540A", PI: "#CF1D68", GR: "#078A4C", YE: "#F09A00", VI: "#5423B8", CR: "#F3D6A6", TE: "#0A8BB0"}
INK = "#2C1458"
CUT = lambda d, c, i, **k: F(d, c, clip=i, **k)                    # a part of a thing, in its other tone


def two(d, c, over="M54 0H108V108H54Z"):
    """A shape and its deeper half."""
    return [F(d, c), F(over, DEEP[c], clip=d)]


def bits(*q):
    """Paper in the air, four pieces at most and large enough for home: (kind, x, y, color, turn). r a strip, d a round one, t a corner, c a curl."""
    out = []
    for kind, x, y, c, turn in q:
        l = {"r": R(x - 7.4, y - 4.4, 14.8, 8.8, 1.4, c), "d": C(x, y, 5.8, c), "t": F(f"M{x} {y-7.8}L{x+7.8} {y+5.8}H{x-7.8}Z", c), "c": L(f"M{x-8} {y+4}C{x-7} {y-8} {x} {y-7} {x} {y}S{x+7} {y+8} {x+8} {y-4}", c, 5)}[kind]
        out.append(G([l], turn=turn, at=(x, y)))
    return out


def bunting(x0, y0, x1, y1, sag, n, colors, size=11, line=INK):
    """Little flags on a string."""
    at = lambda t: (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)); out = []
    for i in range(n):
        (a, b), (c, d) = at((i + .1) / n), at((i + .9) / n); m, k = (a + c) / 2 - (d - b) * .8, (b + d) / 2 + size
        out.append(F(f"M{f(a)} {f(b)}L{f(c)} {f(d)}L{f(m)} {f(k)}Z", colors[i % len(colors)]))
    return out + [L("M" + "L".join(f"{f(a)} {f(b)}" for a, b in map(at, np.linspace(0, 1, 15))), line, 2.4)]


wedge = lambda x, y, r, a, b: f"M{x} {y}L" + "L".join(f"{f(x + r * math.sin(t))} {f(y - r * math.cos(t))}" for t in np.radians(np.linspace(a, b, 8))) + "Z"
HAND = "M9 47C9 30 29 22 54 22S99 30 99 47V56C99 62 95 65 90 64L75 61C71 60 69 57 69 53V47C60 44 48 44 39 47V53C39 57 37 60 33 61L18 64C13 65 9 62 9 56Z"
BUB = "M18 14H84C92 14 98 20 98 28V62C98 70 92 76 84 76H48L26 96V76H18C10 76 4 70 4 62V28C4 20 10 14 18 14Z"
SUNNY = petals(66, 42, 31, 4.5, 14)
PUFF = "M28 80C15 80 7 71 7 61S15 43 27 43C31 31 41 25 52 25C66 25 76 34 79 47C91 47 99 54 99 63C99 73 91 80 81 80Z"
HEART = "M54 82C28 64 12 50 12 31C12 17 22 8 34 8C43 8 50 13 54 21C58 13 65 8 74 8C86 8 96 17 96 31C96 50 80 64 54 82Z"
BELL = "M8 52L56 30V74Z"
WALL = "M20 46L54 20L88 46V100H20Z"
CONE = "M54 2L72 38H36Z"
DOG = "M54 34C74 34 84 46 84 64C84 86 72 100 54 100S24 86 24 64C24 46 34 34 54 34Z"

PARTY = dict(
    # a receiver that rings with paper
    phone=[G([*two(HAND, PI, "M0 52H108V70H0Z"), F("M14 36C24 28 38 26 54 26", CR), L("M20 36C30 30 42 29 54 29", CR, 4), L("M12 52L36 48M72 48L96 52", YE, 5)], turn=-38, move=(3, 11)),
           L("M80 58C92 62 78 72 88 78S84 92 96 98", VI, 4.4), *bits(("r", 22, 24, OR, 30), ("d", 40, 10, GR, 0), ("c", 64, 12, YE, 20), ("r", 60, 88, TE, 40))],
    # a shout over the street, flags across it
    messages=[*two(BUB, VI, "M0 62C40 70 70 66 108 40V108H0Z"), G(bunting(6, 24, 96, 24, 9, 5, (YE, PI, CR, GR, OR), 17, CR)), *[C(x, 62, 5, CR) for x in (34, 51, 68)],
              *bits(("r", 74, 92, PI, 30), ("t", 50, 96, GR, 15), ("c", 96, 88, OR, 40), ("d", 10, 92, YE, 0))],
    # a letter that bursts open
    mail=[F("M8 52L54 18L100 52V60H8Z", DEEP[OR]), G([F("M22 34H86V78H22Z", "#FFC2DB"), L("M32 46H76M32 56H64", VI, 4.4)]), F("M8 50V94C8 98 10 100 14 100H94C98 100 100 98 100 94V50L54 80Z", OR), F("M10 99L54 66L98 99C97 100 96 100 94 100H14C12 100 11 100 10 99Z", YE),
          L("M58 33C62 16 74 32 80 18S96 24 101 9", VI, 6), L("M30 33C22 36 24 22 15 25S8 16 7 9", TE, 6), *bits(("r", 40, 14, PI, 25), ("d", 69, 9, GR, 0), ("d", 101, 36, YE, 0))],
    # the flash goes off in paper
    camera=[R(20, 28, 18, 14, 3, DEEP[TE]), *two("M14 38H94C99 38 102 41 102 46V90C102 95 99 98 94 98H14C9 98 6 95 6 90V46C6 41 9 38 14 38Z", TE, "M0 80H108V108H0Z"), F("M6 54H102V62H6Z", YE), F("M44 38L50 26H70L76 38Z", DEEP[TE]),
            C(56, 68, 24, CR), C(56, 68, 18, VI), C(56, 68, 9, INK), C(49, 61, 4.4, CR), R(80, 43, 14, 7, 2, CR),
            F("M84 24L88 12L92 22L103 18L96 27L104 35L93 33L88 38L85 32L74 32Z", YE), *bits(("r", 62, 13, PI, 30), ("c", 32, 12, VI, 10), ("t", 10, 26, GR, 10))],
    # last night's picture on the string
    photos=[L("M2 14C36 24 72 24 106 12", INK, 3), G([*[F(q, c) for q, c in ((rr(16, 20, 76, 82, 4), CR), ("M16 84H92V98C92 100 90 102 88 102H20C18 102 16 100 16 98Z", DEEP[CR]))], R(24, 28, 60, 52, 2, INK),
            *[L(rays(50, 52, 7, 19, 10, 18 * k), c, 3.4) for k, c in ((0, PI), (1, YE))], C(50, 52, 3.4, CR), L(rays(73, 40, 3.4, 8, 8), GR, 2.6), L(rays(33, 69, 3.4, 8, 8), OR, 2.6), L(rays(72, 68, 3, 7, 7), TE, 2.6)], turn=-5),
            R(27, 11, 8, 20, 2, OR), R(72, 10, 8, 20, 2, PI), *bits(("r", 8, 44, GR, 60), ("t", 100, 54, VI, 10), ("d", 8, 80, PI, 0), ("d", 101, 84, YE, 0))],
    # the place is a lollipop-striped pin
    maps=[*two("M4 66L36 54L70 66L104 54V92L70 104L36 92L4 104Z", GR, "M36 54L70 66V104L36 92Z"), L("M14 90C28 78 40 88 50 86M66 88C80 92 84 78 96 74", CR, 4), F(PIN, PI),
          *[CUT(f"M54 34L{f(54+90*math.sin(a))} {f(34-90*math.cos(a))}L{f(54+90*math.sin(a+.45))} {f(34-90*math.cos(a+.45))}Z", CR, PIN) for a in np.arange(0, 6.2, .8976)], C(54, 33, 14, YE), F(star5(54, 34, 10, 4.4), VI),
          *bits(("r", 12, 40, OR, 30), ("t", 96, 38, YE, 10), ("r", 94, 12, VI, -30), ("c", 14, 12, TE, 10))],
    # the day with the star, and a leaf that flies off
    calendar=[G([F(rr(8, 20, 80, 82, 8), DEEP[CR]), F(rr(8, 20, 80, 76, 8), CR), F("M16 20H80C85 20 88 23 88 28V42H8V28C8 23 11 20 16 20Z", PI)], move=(3, 0)), *bunting(12, 42, 90, 42, 3, 6, (YE, VI, OR, GR, TE, PI), 13), *[R(x, 10, 9, 20, 4, INK) for x in (26, 67)],
              F(star5(51, 76, 19, 9), OR), F("M51 57V76L69 70L57 69Z", YE), F("M51 57L45 68L51 76Z", YE), G([R(82, 58, 22, 24, 2, TE), L("M87 66H99M87 73H95", CR, 3)], turn=22, at=(92, 70)), *bits(("d", 102, 40, YE, 0), ("r", 98, 14, GR, 40), ("t", 99, 97, PI, 10), ("d", 49, 9, VI, 0))],
    # a tambourine: the beaters are the hands
    clock=[G([*[q for a in range(0, 360, 45) for q in (G([R(47, 3, 14, 9, 3, YE), R(47, 7, 14, 5, 2.5, DEEP[YE])], turn=a + 22.5, at=(54, 54)),)], C(54, 54, 45, DEEP[OR]), C(54, 54, 42, OR), C(54, 54, 34, CR), F(wedge(54, 54, 34, 0, 120), "#FFE0AE"),
           *[C(54 + 27 * math.sin(math.radians(a)), 54 - 27 * math.cos(math.radians(a)), 3, c) for a, c in ((90, GR), (180, VI), (270, PI))], L("M54 54V30", VI, 5.4), C(54, 27, 6.4, VI), L("M54 54L70 63", PI, 5.4), C(73, 65, 6.4, PI), C(54, 54, 5, INK)], size=.88), *bits(("r", 11, 14, PI, 40), ("t", 97, 12, VI, 20), ("c", 95, 96, GR, 10), ("d", 9, 94, TE, 0))],
    # a squeeze box, playing
    music=[*[F(f"M{24+10*i} {38-(3 if i%2 else 0)}L{34+10*i} {38-(0 if i%2 else 3)}V{94+(0 if i%2 else 3)}L{24+10*i} {94+(3 if i%2 else 0)}Z", (VI, DEEP[VI])[i % 2]) for i in range(6)], *[F(f"M{24+10*i} {38-(3 if i%2 else 0)}L{34+10*i} {38-(0 if i%2 else 3)}V46H{24+10*i}Z", (YE, DEEP[YE])[i % 2]) for i in range(6)],
           G([F(rr(4, 32, 24, 70, 6), PI), F("M4 88H28V96C28 100 26 102 22 102H10C6 102 4 100 4 96Z", DEEP[PI]), *[R(9, y, 14, 7, 2, CR) for y in (42, 54, 66, 78)]], turn=-6, at=(16, 66)),
           G([F(rr(80, 32, 24, 70, 6), PI), F("M80 88H104V96C104 100 102 102 98 102H86C82 102 80 100 80 96Z", DEEP[PI]), *[C(x, y, 3, CR) for x in (87, 97) for y in (44, 55, 66, 77)]], turn=6, at=(92, 66)),
           L("M40 21V6L56 3V18", GR, 4.4), C(36.6, 21, 5, GR), C(52.6, 18, 5, GR), L("M76 22V7C78 12 84 11 85 16", OR, 4.4), C(72.6, 22, 5, OR), *bits(("d", 18, 16, TE, 0), ("r", 97, 13, VI, 30))],
    # it rains paper
    weather=[F(SUNNY, YE), CUT("M66 42H108V0H66Z", DEEP[YE], SUNNY), C(66, 42, 21, OR), *[F(wedge(66, 42, 21, a, a + 30), YE) for a in range(0, 360, 60)], C(66, 42, 6, CR), G([*two(PUFF, CR, "M0 68H108V90H0Z")], move=(0, 6), size=.96),
             *bits(("r", 24, 96, PI, 60), ("d", 44, 99, GR, 0), ("r", 63, 96, VI, 110), ("t", 84, 97, OR, 0))],
    # the wheel of luck, turning
    settings=[G([F(cog(54, 54, 50, 40, 10, .46, .62), VI), CUT("M54 0H108V108H54Z", DEEP[VI], cog(54, 54, 50, 40, 10, .46, .62)), C(54, 54, 35, CR), *[F(wedge(54, 54, 32, a, a + 45), c) for a, c in zip(range(0, 360, 45), (PI, YE, GR, CR, OR, TE, YE, CR))], *[C(54 + 40 * math.sin(math.radians(a)), 54 - 40 * math.cos(math.radians(a)), 2.6, YE) for a in range(0, 360, 36)], C(54, 54, 12, INK), C(54, 54, 7, YE)], size=.88), *bits(("r", 11, 14, GR, 40), ("t", 97, 12, PI, 20), ("c", 95, 96, OR, 10), ("d", 9, 94, TE, 0))],
    # a stall with its lamps on
    store=[R(12, 36, 7, 66, 0, DEEP[OR]), R(89, 36, 7, 66, 0, DEEP[OR]), F("M19 40H89V72H19Z", "#8A2A6B"), L("M30 40V48M54 40V52M78 40V48", INK, 2.4), C(30, 53, 6.4, YE), C(54, 57, 6.4, GR), C(78, 53, 6.4, OR), *two("M6 70H102V80H6Z", YE, "M0 76H108V80H0Z"), F("M10 80H98V102H10Z", PI), *[R(x, 80, 11, 22, 0, CR) for x in (21, 43, 65, 87)],
           *[F(f"M{16+15.2*i:.1f} 12H{31.2+15.2*i:.1f}L{23.6+20.2*i:.1f} 38A10 9 0 0 1 {3.4+20.2*i:.1f} 38Z", (GR, CR)[i % 2]) for i in range(5)], L("M54 12V3", INK, 2.6), F("M54 1L68 5L54 10Z", PI), *bits(("d", 26, 5.6, OR, 0), ("r", 88, 6, VI, 20))],
    # a balloon with a beat
    health=[L("M54 88C44 92 62 96 52 106", INK, 3), F("M48 90L54 80L60 90Z", DEEP[PI]), *two(HEART, PI, "M54 82C28 64 12 50 12 31C16 50 36 62 58 62C78 62 92 48 96 26V108H54Z"), L("M24 28C25 21 29 18 34 18", CR, 5), L("M16 44H36L44 30L56 58L64 44H92", CR, 5.4),
            *bits(("r", 16, 78, VI, 40), ("t", 86, 82, GR, 10), ("c", 76, 99, TE, 10))],
    # a bun with a flag
    food=[L("M54 30V4", INK, 3), F("M54 3L78 9L54 17Z", GR), *two("M8 56C8 36 28 26 54 26S100 36 100 56Z", OR, "M0 48H108V60H0Z"), *[G([R(x - 3, y - 1.8, 6, 3.6, 1.8, CR)], turn=t, at=(x, y)) for x, y, t in ((32, 40, -30), (48, 34, 10), (66, 37, 30), (80, 45, 40), (54, 44, -10))],
          F("M4 57H104L96 68L84 62L72 70L58 62L44 70L30 62L16 69Z", GR), R(8, 67, 92, 13, 6, "#7A2E1D"), F("M22 67H70L46 80Z", YE), *two("M8 83H100C100 96 92 102 82 102H26C16 102 8 96 8 83Z", OR, "M0 94H108V104H0Z"), *bits(("r", 16, 18, VI, 30), ("t", 93, 22, PI, 0), ("d", 36, 12, YE, 0))],
    # the house with the flags out
    home=[R(74, 14, 13, 26, 1, DEEP[OR]), *two(WALL, YE), F("M54 6L104 46L97 54L54 20L11 54L4 46Z", VI), F("M54 6L104 46L97 54L54 20Z", DEEP[VI]), F("M44 100V76A10 10 0 0 1 64 76V100Z", PI), C(60, 86, 2, CR), *[R(x, 70, 12, 14, 2, CR) for x in (26, 70)], *bunting(21, 49, 87, 49, 9, 5, (PI, GR, CR, OR, TE, PI), 12),
          *bits(("r", 97, 14, GR, 40), ("d", 66, 6, PI, 0), ("r", 22, 16, OR, -30), ("d", 7, 32, TE, 0))],
    # the dog has dressed up
    pets=[F("M26 40C10 38 4 52 6 68C8 80 20 80 26 70Z", DEEP[OR]), F("M82 40C98 38 104 52 102 68C100 80 88 80 82 70Z", DEEP[OR]), F(DOG, OR), CUT("M54 0C44 40 44 66 54 74C64 66 64 40 54 0Z", CR, DOG), F("M54 66C68 66 76 74 74 84C72 94 64 100 54 100S36 94 34 84C32 74 40 66 54 66Z", CR), C(39, 58, 5, INK), C(69, 58, 5, INK), F("M46 70H62C62 77 58 80 54 80S46 77 46 70Z", INK), L("M54 80V86M44 86C48 91 52 90 54 86C56 90 60 91 64 86", INK, 3),
          F(CONE, VI), CUT("M36 22L72 34V44H36Z", YE, CONE), CUT("M40 10L72 20V28L36 16Z", PI, CONE), C(54, 5, 5, PI), *bits(("r", 20, 20, GR, 30), ("t", 90, 22, TE, 10), ("r", 95, 94, PI, -30), ("d", 12, 94, YE, 0))])


def smile(x, y, r, c, ink=INK):
    """A round, glad thing; it is a balloon or a badge, never a person."""
    return [C(x, y, r, c), CUT(f"M{x} {y-r}H{x+r}V{y+r}H{x}Z", DEEP[c], disc(x, y, r)), C(x - r * .36, y - r * .16, r * .13, ink), C(x + r * .36, y - r * .16, r * .13, ink), L(f"M{f(x-r*.45)} {f(y+r*.22)}C{f(x-r*.3)} {f(y+r*.66)} {f(x+r*.3)} {f(y+r*.66)} {f(x+r*.45)} {f(y+r*.22)}", ink, r * .17)]


LOW = lambda y: f"M0 {y}H108V108H0Z"                               # the deeper tone below a line
stripes = lambda x, y, w, h, n, c, i: [CUT(f"M{f(x+w*(2*k+1)/(2*n+1))} {y}h{f(w/(2*n+1))}v{h}h{f(-w/(2*n+1))}Z", c, i) for k in range(n)]
HALF = "M54 0H108V108H54Z"
MOON = "M58 5A50 50 0 1 0 103 70A42 42 0 0 1 58 5Z"
PARTY.update(
    video=[*two(rr(8, 46, 92, 56, 7), VI, LOW(88)), F("M44 58L72 74L44 90Z", YE), G([F(rr(8, 24, 92, 18, 4), CR), *stripes(8, 24, 92, 18, 3, PI, rr(8, 24, 92, 18, 4))], turn=-13, at=(12, 42)), *bits(("d", 18, 14, GR, 0), ("r", 97, 32, TE, 40), ("t", 40, 10, OR, 10))],
    # the world hung with flags
    browser=[C(54, 54, 45, TE), CUT(HALF, DEEP[TE], disc(54, 54, 45)), CUT("M18 28C30 14 46 16 48 26C50 36 38 36 38 46C36 56 20 50 10 48ZM62 60C76 54 92 62 88 76C82 92 70 98 66 88C62 78 54 70 62 60ZM70 10C82 14 94 26 96 36C86 40 76 34 70 26Z", GR, disc(54, 54, 45)), *bunting(9, 50, 99, 50, 9, 6, (PI, YE, CR, OR, VI), 15, CR), *bits(("r", 10, 12, PI, 30), ("t", 97, 95, YE, 10), ("d", 9, 96, OR, 0))],
    files=[F("M8 34C8 30 10 28 14 28H42L52 38H94C98 38 100 40 100 44V60H8Z", DEEP[YE]), G([R(20, 14, 34, 50, 3, PI), L("M27 24H46M27 34H46", CR, 4)], turn=-9), G([R(56, 12, 34, 50, 3, TE), L("M63 22H82M63 32H82", CR, 4)], turn=8), *two("M4 52H104L97 96C96 100 94 102 90 102H18C14 102 12 100 11 96Z", YE, LOW(88)), F(star5(54, 76, 14, 6.4), CR), *bits(("d", 10, 14, GR, 0), ("r", 99, 14, VI, 40))],
    notes=[*two(rr(10, 14, 72, 88, 7), CR, LOW(92)), F("M17 14H75C79 14 82 17 82 21V32H10V21C10 17 13 14 17 14Z", OR), *[R(x, 6, 6, 17, 3, INK) for x in (24, 43, 62)], L("M21 46H58M21 60H46", TE, 5), F(star5(34, 80, 12, 5.4), PI),
           G([F("M70 20H86V78L78 94L70 78Z", GR), F("M78 20H86V78L78 94Z", DEEP[GR]), F("M70 78H86L78 94Z", CR), F("M75.4 88.6H80.6L78 94Z", INK), R(70, 12, 16, 11, 3, PI)], turn=32, at=(78, 60)), *bits(("d", 98, 86, YE, 0), ("t", 98, 12, VI, 10))],
    calculator=[*two(rr(16, 6, 76, 96, 11), PI, LOW(92)), F(rr(25, 15, 58, 22, 4), INK), L("M52 20H60V26H52V32H60M68 20H76V32H68Z", YE, 3.2), *[C(x, y, 6.6, c) for (x, y), c in zip([(x, y) for y in (50, 66, 82) for x in (34, 54, 74)], (YE, CR, GR, CR, TE, YE, VI, CR, OR))], *bits(("d", 7, 20, GR, 0), ("r", 101, 30, YE, 70), ("t", 100, 92, TE, 10), ("r", 7, 78, VI, 60))],
    games=[*two("M32 30H76C94 30 101 48 104 72C106 94 92 98 82 86L74 76H34L26 86C16 98 2 94 4 72C7 48 14 30 32 30Z", VI, LOW(74)), F("M27 40H37V48H45V58H37V66H27V58H19V48H27Z", CR), C(77, 42, 6, YE), C(89, 53, 6, PI), C(77, 64, 6, GR), C(65, 53, 6, TE), F(star5(54, 38, 6, 2.7), YE), L("M54 30C54 20 64 24 62 12", OR, 5), *bits(("r", 30, 14, PI, -20), ("t", 88, 14, GR, 10), ("d", 54, 94, YE, 0))],
    # the badge of a guest
    contacts=[L("M34 4L50 26M74 4L58 26", PI, 8), R(45, 20, 18, 12, 3, INK), *two(rr(16, 28, 76, 74, 9), CR, LOW(94)), F("M25 28H83C88 28 92 32 92 37V44H16V37C16 32 20 28 25 28Z", GR), *smile(54, 64, 16, YE), L("M32 89H76", VI, 5), *bits(("d", 12, 14, TE, 0), ("t", 97, 14, OR, 10), ("r", 101, 66, VI, 60))],
    wallet=[G([R(26, 12, 54, 40, 3, GR), C(53, 30, 9, CR)], turn=-8), *two("M8 38C8 33 11 30 16 30H90C95 30 98 33 98 38V92C98 97 95 100 90 100H16C11 100 8 97 8 92Z", OR, LOW(88)), L("M16 39H90", CR, 2.6), F("M102 54H78A12 12 0 0 0 78 78H102Z", PI), C(79, 66, 4.6, YE), C(94, 14, 10, YE), C(94, 14, 5.6, DEEP[YE]), *bits(("d", 10, 18, VI, 0), ("r", 72, 6, TE, 30))],
    bank=[*two("M54 6L104 34V42H4V34Z", VI), C(54, 28, 7.4, YE), *[q for x, c in ((14, PI), (36, OR), (58, PI), (80, OR)) for q in (R(x, 46, 14, 40, 0, CR), CUT(f"M{x} 56L{x+14} 48V56L{x} 64ZM{x} 74L{x+14} 66V74L{x} 82Z", c, SQ(x, 46, 14, 40)))], *two("M8 86H100V92H104V102H4V92H8Z", YE, LOW(95)), *bits(("d", 16, 14, GR, 0), ("r", 92, 12, PI, 30))],
    shopping=[C(48, 20, 11, PI), C(70, 14, 11, YE), C(88, 26, 11, GR), L("M48 31L60 44M70 25L66 44M88 37L74 44", INK, 2.4), L("M4 24H16L30 78H90", INK, 5.4), *two("M22 40H102L92 70H30Z", TE, LOW(60)), L("M44 44L47 66M62 44V66M80 44L77 66", CR, 4), C(40, 92, 9, OR), C(40, 92, 3.4, CR), C(80, 92, 9, OR), C(80, 92, 3.4, CR), *bits(("t", 16, 8, VI, 10))],
    flights=[L("M4 98C18 82 26 102 38 88S44 70 52 62", OR, 7), G([*two("M54 2C62 2 66 14 66 28V42L106 66V80L66 70V86L80 97V106L54 100L28 106V97L42 86V70L2 80V66L42 42V28C42 14 46 2 54 2Z", PI), F("M54 8C58 8 61 14 61 22H47C47 14 50 8 54 8Z", CR), L("M14 70L36 58M94 70L72 58", YE, 6)], turn=48, size=.86, move=(9, -9)), *bits(("d", 14, 34, GR, 0), ("r", 28, 12, VI, 30), ("t", 78, 92, TE, 10))],
    travel=[L("M38 26V14C38 9 40 7 45 7H63C68 7 70 9 70 14V26", INK, 6), R(18, 96, 12, 8, 3, INK), R(78, 96, 12, 8, 3, INK), *two(rr(8, 24, 92, 76, 10), GR, LOW(86)), R(20, 24, 9, 76, 0, YE), R(79, 24, 9, 76, 0, YE), C(54, 56, 15, CR), F(star5(54, 57, 11, 5), PI), G([R(36, 78, 18, 11, 2, OR)], turn=-10), G([R(58, 32, 16, 10, 2, VI)], turn=12), *bits(("d", 14, 12, PI, 0), ("r", 94, 12, TE, 40))],
    # tins and balloons behind
    car=[L("M22 58L14 28M22 58L32 22", INK, 2.4), C(13, 20, 11, PI), C(33, 14, 11, YE), *two("M44 58L54 36C56 32 58 30 62 30H78C82 30 84 32 86 36L94 58H102C104 58 105 60 105 63V84H12C9 84 8 82 8 79V68C8 62 11 58 17 58Z", TE, LOW(74)), F("M54 56L61 40H69V56ZM74 40H79L86 56H74Z", CR), *bunting(14, 61, 102, 61, 4, 6, (YE, PI, CR, OR), 10), C(30, 86, 13, INK), C(30, 86, 6, CR), C(82, 86, 13, INK), C(82, 86, 6, CR), *bits(("r", 52, 10, GR, 30), ("t", 96, 16, OR, 10))],
    # it puffs paper
    train=[R(24, 26, 16, 26, 2, OR), F("M18 16H46L42 28H22Z", DEEP[OR]), *two(rr(10, 44, 60, 40, 12), PI, LOW(74)), *two(SQ(60, 22, 40, 62), VI, LOW(74)), R(54, 14, 50, 11, 4, YE), R(70, 34, 20, 20, 2, CR), C(26, 62, 7, YE), R(8, 82, 94, 8, 2, INK), *[q for x, r in ((24, 11), (50, 11), (82, 14)) for q in (C(x, 103 - r, r, GR), C(x, 103 - r, r * .42, CR))], *bits(("d", 12, 8, GR, 0), ("r", 32, 7, TE, 20), ("t", 46, 10, PI, 10))],
    fitness=[G([R(26, 48, 56, 12, 2, CR), *stripes(38, 48, 32, 12, 2, PI, SQ(38, 48, 32, 12)), *two(rr(14, 26, 16, 56, 6), VI, LOW(60)), *two(rr(78, 26, 16, 56, 6), VI, LOW(60)), *two(rr(1, 36, 14, 36, 5), OR, LOW(58)), *two(rr(93, 36, 14, 36, 5), OR, LOW(58))], turn=-28), *bits(("r", 24, 20, GR, 30), ("c", 86, 88, TE, 10), ("t", 58, 14, YE, 10), ("d", 48, 92, PI, 0))],
    news=[F("M84 34H98C102 34 104 36 104 40V92C104 104 84 104 84 92Z", DEEP[CR]), F("M10 8H80C84 8 86 10 86 14V92C86 97 88 101 93 102H16C8 102 4 98 4 91V14C4 10 6 8 10 8Z", CR), F("M4 14C4 10 6 8 10 8H80C84 8 86 10 86 14V26H4Z", PI), L("M14 17H56", CR, 5), R(13, 36, 34, 32, 3, VI), F(star5(30, 53, 13, 6), YE), L("M57 40H77M57 52H77M57 64H77M15 80H77M15 91H60", INK, 4), *bits(("d", 98, 20, GR, 0), ("r", 98, 6, OR, 30))],
    books=[G([*two(rr(8, 78, 90, 22, 4), VI, LOW(92)), R(18, 78, 9, 22, 0, YE), R(80, 78, 6, 22, 0, YE)]), G([*two(rr(16, 56, 78, 22, 4), OR, LOW(70)), R(30, 56, 6, 22, 0, CR), R(74, 56, 6, 22, 0, CR)], turn=2), G([*two(rr(12, 34, 76, 22, 4), GR, LOW(48)), C(50, 45, 6, YE)], turn=-3), F("M74 34H84V58L79 53L74 58Z", PI), L("M50 32C40 24 60 20 50 8", PI, 5), *bits(("r", 22, 18, TE, 30), ("t", 80, 14, YE, 10), ("d", 99, 42, PI, 0))],
    recorder=[G([*two("M44 50H64L60 100C60 106 48 106 48 100Z", VI, HALF), C(54, 28, 24, YE), CUT("M54 0H108V108H54Z", DEEP[YE], disc(54, 28, 24)), L("M34 20H74M32 32H76M42 8V48M54 4V52M66 8V48", OR, 2.6, clip=disc(54, 28, 24)), R(38, 46, 32, 10, 4, PI), C(54, 70, 4, CR)], turn=32, size=.94, move=(4, 2)), *bits(("r", 18, 20, GR, 30), ("c", 26, 46, PI, 10), ("t", 88, 84, TE, 10), ("d", 78, 100, OR, 0))],
    # ears for the microphone
    podcasts=[L("M16 60V48C16 24 32 10 54 10S92 24 92 48V60", VI, 9), *two(rr(5, 52, 23, 38, 9), PI, LOW(76)), *two(rr(80, 52, 23, 38, 9), PI, LOW(76)), *two(rr(41, 30, 26, 44, 13), YE, HALF), L("M42 44H52M42 55H52", OR, 3.6), L("M36 62C36 88 72 88 72 62", INK, 5), L("M54 82V100M42 101H66", INK, 5.4), *bits(("d", 10, 14, GR, 0), ("r", 97, 16, OR, 40))],
    radio=[L("M24 34V20C24 14 26 12 32 12H76C82 12 84 14 84 20V34", INK, 6), *two(rr(4, 30, 100, 66, 9), TE, LOW(84)), *[q for x, c in ((27, PI), (81, YE)) for q in (C(x, 66, 18, CR), C(x, 66, 13, c), C(x, 66, 5, INK))], R(47, 52, 14, 26, 2, VI), *[R(x, 37, 9, 6, 2, c) for x, c in ((38, OR), (50, YE), (62, PI))], *bits(("d", 10, 14, OR, 0), ("t", 98, 14, GR, 10), ("r", 54, 24, YE, 0))],
    tv=[L("M34 6L54 28L78 4", INK, 5), R(20, 94, 10, 11, 2, INK), R(78, 94, 10, 11, 2, INK), *two(rr(5, 26, 98, 72, 11), OR, LOW(88)), F(rr(13, 34, 62, 54, 7), INK), *[CUT(f"M{14+10*i} 34h10.4v54h-10.4Z", c, rr(16, 37, 56, 48, 5)) for i, c in enumerate((YE, CR, TE, GR, PI, VI))], C(88, 46, 6, YE), C(88, 64, 6, CR), L("M82 78H94M82 85H94", INK, 3), *bits(("d", 14, 14, PI, 0), ("r", 98, 14, GR, 30))],
    translate=[*two("M16 6H64C70 6 74 10 74 16V52C74 58 70 62 64 62H34L18 78V62H16C10 62 6 58 6 52V16C6 10 10 6 16 6Z", PI, LOW(50)), L("M25 50L39 17L53 50M30 39H48", CR, 6), *two("M52 36H94C100 36 104 40 104 46V84C104 90 100 94 94 94H92V107L76 94H52C46 94 42 90 42 84V46C42 40 46 36 52 36Z", GR, LOW(84)), L("M73 43V50M53 54H93M84 55C81 67 71 78 56 84M62 55C65 67 75 78 90 84", CR, 5), *bits(("r", 92, 16, YE, 30), ("d", 18, 95, VI, 0))],
    # caps in the air
    school=[*two("M26 50V72C34 86 74 86 82 72V50Z", VI, LOW(74)), F("M54 18L106 42L54 66L2 42Z", VI), F("M54 42L106 42L54 66Z", DEEP[VI]), F("M54 42L54 66L2 42Z", DEEP[VI]), F("M54 22L96 42L54 60L12 42Z", VI), L("M54 41L92 47V68", YE, 4.4), F("M86 66H98L100 86H84Z", YE), G([R(20, 84, 50, 14, 6, CR), R(40, 82, 9, 18, 2, PI)], turn=-8, at=(45, 91)), *bits(("r", 24, 14, PI, 30), ("t", 84, 14, GR, 10), ("d", 54, 8, OR, 0))],
    drawing=[F("M52 14C24 14 4 32 4 58S24 102 52 102C64 102 66 92 60 84C54 74 60 68 70 68H86C98 68 104 60 102 48C98 26 78 14 52 14Z", DEEP[CR]), F("M52 14C24 14 4 32 4 56S24 97 52 97C62 97 62 90 58 82C52 72 58 64 70 64H86C96 64 104 58 102 48C98 26 78 14 52 14Z", CR), *[C(x, y, 8, c) for x, y, c in ((22, 58, PI), (30, 38, OR), (50, 28, YE), (34, 78, VI))], G([R(73, 2, 9, 56, 3, GR), R(72, 52, 11, 10, 1, INK), F("M71 62H84C88 74 80 80 77 88C74 80 67 74 71 62Z", TE)], turn=22, at=(78, 50)), *bits(("d", 98, 84, OR, 0), ("r", 80, 97, PI, 30))],
    recipes=[*two(rr(16, 46, 76, 54, 12), OR, LOW(86)), R(3, 56, 14, 11, 4, DEEP[OR]), R(91, 56, 14, 11, 4, DEEP[OR]), *bunting(18, 60, 90, 60, 5, 5, (YE, CR, GR, PI), 14), G([R(12, 32, 84, 10, 5, YE), F("M22 32C26 16 82 16 86 32Z", YE), C(54, 17, 6, PI)], turn=-13, move=(0, -3)), *bits(("d", 14, 14, GR, 0), ("r", 94, 40, TE, 20), ("t", 92, 8, VI, 10))],
    coffee=[*two("M18 38H90L82 96C81 100 79 102 75 102H33C29 102 27 100 26 96Z", CR, HALF), CUT("M0 56H108V80H0Z", PI, "M18 38H90L82 96C81 100 79 102 75 102H33C29 102 27 100 26 96Z"), F(star5(54, 69, 10, 4.6), YE), R(12, 28, 84, 13, 5, VI), F("M22 28L26 18H82L86 28Z", DEEP[VI]), L("M54 18V6", INK, 5), *bits(("c", 74, 8, OR, 10), ("r", 28, 8, GR, 30), ("d", 101, 58, TE, 0), ("t", 8, 66, YE, 10))],
    tickets=[G([F("M8 34H100V48A8 8 0 0 0 100 64V78H8V64A8 8 0 0 0 8 48Z", GR)], turn=17, move=(1, 9)), G([*two("M6 32H102V47A9 9 0 0 0 102 65V80H6V65A9 9 0 0 0 6 47Z", YE, LOW(70)), L("M30 40V44M30 54V58M30 68V72", INK, 3.4), F(star5(67, 57, 18, 8), PI)], turn=-11, move=(0, -8)), *bits(("r", 20, 14, VI, 30), ("d", 84, 8, TE, 0), ("t", 24, 96, OR, 10))],
    flashlight=[*[F(d, c) for d, c in (("M40 46L2 8L24 2Z", YE), ("M44 44L26 2H46Z", PI), ("M50 44L48 2H66Z", TE), ("M56 44L68 2L86 3Z", GR), ("M62 46L88 4L106 12Z", OR))], *two("M30 44H78V58L68 70V98C68 102 66 104 62 104H46C42 104 40 102 40 98V70L30 58Z", VI, HALF), R(28, 40, 52, 10, 3, INK), R(49, 74, 10, 16, 5, YE), *bits(("d", 14, 56, PI, 0), ("r", 94, 62, TE, 30), ("t", 88, 92, OR, 10), ("r", 18, 88, GR, -30))],
    # the needle is a windmill
    compass=[C(54, 57, 46, OR), CUT(HALF, DEEP[OR], disc(54, 57, 46)), R(46, 2, 16, 13, 4, YE), C(54, 57, 36, CR), *[C(54 + 29 * math.sin(a), 57 - 29 * math.cos(a), 3, INK) for a in np.radians((45, 135, 225, 315))], *[F(f"M54 57L{f(54+31*math.sin(a))} {f(57-31*math.cos(a))}L{f(54+10*math.sin(a+.785))} {f(57-10*math.cos(a+.785))}Z", c) for a, c in zip(np.radians((0, 90, 180, 270)), (PI, TE, VI, GR))], *[F(f"M54 57L{f(54+31*math.sin(a))} {f(57-31*math.cos(a))}L{f(54+10*math.sin(a-.785))} {f(57-10*math.cos(a-.785))}Z", DEEP[c]) for a, c in zip(np.radians((0, 90, 180, 270)), (PI, TE, VI, GR))], C(54, 57, 5, YE), *bits(("r", 10, 12, GR, 30), ("t", 98, 12, VI, 10))],
    scanner=[G([*two("M30 12H64L80 28V96H30Z", CR, LOW(86)), F("M64 12V28H80Z", YE), L("M40 40H70M40 72H62", TE, 5), F(star5(46, 27, 7, 3), PI)]), *[L(d, c, 7) for d, c in (("M6 26V8H24", PI), ("M84 8H102V26", GR), ("M102 82V100H84", OR), ("M24 100H6V82", VI))], R(3, 51, 102, 8, 4, PI), *bits(("d", 14, 38, YE, 0), ("d", 94, 70, TE, 0))],
    passwords=[L("M32 52V34C32 18 41 9 54 9S76 18 76 34V52", INK, 10), *two(rr(14, 46, 80, 56, 11), PI, LOW(86)), C(54, 67, 9, INK), F("M50 70H58L61 89H47Z", INK), *stripes(14, 46, 80, 8, 4, CR, rr(14, 46, 80, 56, 11)), *bits(("r", 12, 24, GR, 30), ("t", 95, 22, YE, 10), ("d", 90, 38, TE, 0))],
    security=[F("M54 4C66 13 80 17 96 18V52C96 78 80 95 54 105C28 95 12 78 12 52V18C28 17 42 13 54 4Z", INK), *[CUT(d, c, "M54 11C66 19 78 22 90 23V52C90 74 76 89 54 98C32 89 18 74 18 52V23C30 22 42 19 54 11Z") for d, c in (("M0 0H54V54H0Z", TE), ("M54 0H108V54H54Z", YE), ("M0 54H54V108H0Z", OR), ("M54 54H108V108H54Z", VI))], L("M34 54L49 69L76 38", CR, 10), *bits(("d", 8, 8, PI, 0), ("r", 98, 92, GR, -40), ("t", 12, 96, YE, 10))],
    # a helper with a bow tie
    assistant=[L("M54 24V12", INK, 5), C(54, 10, 7, PI), R(3, 42, 12, 24, 4, OR), R(93, 42, 12, 24, 4, OR), *two(rr(13, 22, 82, 60, 17), TE, LOW(70)), F(rr(23, 34, 62, 32, 13), INK), C(40, 47, 5, YE), C(68, 47, 5, YE), L("M46 56C49 60 59 60 62 56", YE, 3.6), F("M54 94L30 82V106ZM54 94L78 82V106Z", PI), C(54, 94, 6, DEEP[PI]), *bits(("r", 18, 10, GR, 30), ("t", 90, 11, YE, 10))],
    # looking for the smallest bit
    search=[G([R(47, 76, 14, 32, 5, OR), R(47, 76, 14, 9, 0, YE)], turn=-45, at=(44, 44), move=(0, 0)), C(44, 44, 40, VI), C(44, 44, 31, "#D8F3FA"), *[G([l]) for l in bits(("t", 32, 34, PI, 10), ("r", 56, 36, OR, 30), ("c", 44, 56, GR, 10))], L("M20 42C21 32 27 25 35 22", CR, 4.4), *bits(("d", 96, 16, YE, 0), ("r", 14, 96, TE, 30))],
    # down into the drum
    downloads=[*two("M42 2H66V28H86L54 58L22 28H42Z", GR, HALF), F("M12 62H96V92C96 108 12 108 12 92Z", OR), CUT("M12 60L26 104L40 60L54 106L68 60L82 104L96 60V108H12Z", DEEP[OR], "M12 62H96V92C96 108 12 108 12 92Z"), L("M14 70L28 98L41 70L54 100L67 70L80 98L94 70", CR, 3.4), F("M8 58H100V68C100 72 8 72 8 68Z", YE), F("M8 90H20C40 98 68 98 88 90H100V96C92 108 16 108 8 96Z", YE), *bits(("r", 14, 22, PI, 40), ("d", 94, 14, VI, 0), ("t", 98, 42, TE, 10))],
    cloud=[*two("M28 88C12 88 3 77 3 64S12 41 26 40C30 24 42 14 57 14C74 14 86 26 88 42C99 43 105 52 105 64C105 78 96 88 82 88Z", TE, LOW(74)), F("M54 34L78 60H64V84H44V60H30Z", CR), *bunting(8, 88, 100, 88, 5, 6, (PI, YE, GR, OR, VI), 12), *bits(("d", 16, 20, PI, 0), ("r", 94, 20, YE, 30))],
    # all the guests, as balloons
    people=[L("M26 52C26 72 50 76 54 104M82 52C82 72 58 76 54 104M54 66V104", INK, 2.8), *smile(25, 32, 21, PI), *smile(83, 32, 21, GR), *smile(54, 46, 24, YE), F("M50 72L54 68L58 72Z", DEEP[YE]), F("M46 88L54 94L62 88V100L54 95L46 100Z", VI), *bits(("r", 54, 11, OR, 20), ("t", 92, 82, TE, 10), ("d", 16, 84, VI, 0))],
    plants=[L("M54 74V44", GR, 6), F("M54 72C40 72 32 64 30 54C44 52 54 60 54 72ZM54 68C68 68 76 60 78 50C64 48 54 56 54 68Z", GR), *[F(f"M54 30L{f(54+26*math.sin(a))} {f(30-26*math.cos(a))}L{f(54+22*math.sin(a+.8))} {f(30-22*math.cos(a+.8))}Z", c) for a, c in zip(np.arange(0, 6.2, 1.0472), (PI, OR, YE, PI, OR, YE))], C(54, 30, 7, VI), *two("M26 72H82L76 100C75 103 74 104 71 104H37C34 104 33 103 32 100Z", VI, HALF), *stripes(26, 72, 56, 34, 2, CR, "M26 72H82L76 100C75 103 74 104 71 104H37C34 104 33 103 32 100Z"), R(22, 70, 64, 9, 3, YE), *bits(("d", 14, 22, GR, 0), ("r", 94, 24, TE, 30), ("t", 97, 88, OR, 10))],
    # stars hung from the moon
    sleep=[F(MOON, YE), CUT("M0 60C30 90 70 100 108 74V108H0Z", DEEP[YE], MOON), L("M72 6V26M92 6V42", INK, 2.6), F(star5(72, 34, 11, 5), PI), F(star5(92, 50, 11, 5), TE), L("M26 54C30 60 37 60 41 54", INK, 4), *bits(("d", 12, 16, GR, 0), ("r", 98, 100, OR, 30))],
    # a light on the water
    calm=[F("M54 84C30 84 10 72 4 54C24 48 44 58 54 84ZM54 84C78 84 98 72 104 54C84 48 64 58 54 84Z", DEEP[PI]), F("M54 86C32 78 22 60 24 38C44 44 56 62 54 86ZM54 86C76 78 86 60 84 38C64 44 52 62 54 86Z", PI), F("M54 88C40 74 38 56 54 40C70 56 68 74 54 88Z", CR), F("M54 8C62 18 65 24 65 29A11 11 0 0 1 43 29C43 24 46 18 54 8Z", OR), F("M54 18C58 24 60 27 60 30A6 6 0 0 1 48 30C48 27 50 24 54 18Z", YE), L("M12 94C22 88 32 100 42 94S62 88 72 94S88 100 98 94", TE, 6), *bits(("d", 20, 22, YE, 0), ("r", 90, 22, VI, 30))],
    sports=[C(54, 58, 43, OR), CUT("M54 0H108V108H54Z", DEEP[OR], disc(54, 58, 43)), L("M54 15V101M11 58H97M22 28C40 42 40 74 22 88M86 28C68 42 68 74 86 88", INK, 4.6, clip=disc(54, 58, 43)), *bits(("r", 14, 14, GR, 30), ("t", 95, 14, PI, 10), ("d", 54, 7, VI, 0), ("d", 100, 97, YE, 0))],
    # the last hour of the week
    work=[L("M40 48V38C40 33 42 31 46 31H62C66 31 68 33 68 38V48", INK, 6), *two(rr(5, 44, 98, 56, 9), VI, LOW(86)), F("M5 54C5 48 8 44 14 44H94C100 44 103 48 103 54V60C74 76 34 76 5 60Z", DEEP[VI]), R(45, 60, 18, 18, 4, YE), L("M84 44C82 26 98 36 94 20S76 20 80 8", PI, 6), *bits(("r", 18, 30, GR, 30), ("t", 34, 14, YE, 10), ("d", 58, 16, OR, 0))],
    gifts=[*two(rr(12, 50, 84, 52, 5), TE, LOW(90)), *two(rr(6, 34, 96, 20, 4), TE, "M0 48H108V60H0Z"), R(45, 34, 18, 68, 0, YE), F("M54 34C34 38 20 30 24 16C28 4 48 10 54 34ZM54 34C74 38 88 30 84 16C80 4 60 10 54 34Z", PI), F("M50 30C40 32 32 27 34 20C38 15 46 20 50 30ZM58 30C68 32 76 27 74 20C70 15 62 20 58 30Z", DEEP[PI]), C(54, 33, 6.4, YE), *bits(("d", 10, 18, OR, 0), ("r", 98, 20, GR, 40), ("t", 54, 9, VI, 10))],
    tasks=[*two(rr(12, 12, 84, 90, 9), OR, LOW(92)), R(20, 22, 68, 72, 3, CR), R(36, 5, 36, 18, 6, INK), *[L(f"M27 {y}L32 {y+5}L41 {y-6}", c, 5.4) for y, c in ((38, GR), (58, PI), (78, VI))], L("M52 38H78M52 58H78M52 78H70", INK, 4.4), *bits(("d", 9, 9, YE, 0), ("r", 96, 8, TE, 30))],
    # places laid around the cake
    meetings=[*[G([R(43, 2, 22, 17, 6, c), R(43, 2, 22, 7, 3, DEEP[c])], turn=a, at=(54, 54)) for a, c in zip(range(0, 360, 60), (PI, YE, GR, OR, TE, VI))], C(54, 54, 35, CR), CUT("M0 62C40 88 84 82 108 52V108H0Z", DEEP[CR], disc(54, 54, 35)), F(star5(54, 55, 13, 6), PI),
              *[C(54 + 24 * math.sin(a), 54 - 24 * math.cos(a), 4.6, c) for a, c in zip(np.radians(range(0, 360, 60)), (PI, YE, GR, OR, TE, VI))]])


def draw(job, px, dark):
    return Drawings({"format": 1, "colors": {}, "jobs": {job: {"layers": [G(PARTY[job], size=.94)]}}, "looks": {"x": {}}}).icon(job, "x", px)


STYLE = dict(name="Street Party", halo=.95, has=tuple(PARTY), draw=draw)
