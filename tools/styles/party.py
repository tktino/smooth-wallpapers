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
    """Paper in the air: (kind, x, y, color, turn). r a strip, d a round one, t a corner, c a curl."""
    out = []
    for kind, x, y, c, turn in q:
        l = {"r": R(x - 4, y - 2.4, 8, 4.8, .8, c), "d": C(x, y, 3.2, c), "t": F(f"M{x} {y-4.4}L{x+4.4} {y+3.4}H{x-4.4}Z", c), "c": L(f"M{x-6} {y+3}C{x-5} {y-6} {x} {y-5} {x} {y}S{x+5} {y+6} {x+6} {y-3}", c, 3.4)}[kind]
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
           L("M80 58C92 62 78 72 88 78S84 92 96 98", VI, 4.4), *bits(("r", 22, 22, OR, 30), ("d", 40, 12, GR, 0), ("c", 34, 32, TE, 20), ("t", 54, 26, YE, 20), ("r", 58, 8, VI, -30), ("d", 12, 32, YE, 0), ("r", 72, 84, GR, 40), ("d", 76, 100, OR, 0), ("t", 100, 74, TE, 10))],
    # a shout over the street, flags across it
    messages=[*two(BUB, VI, "M0 62C40 70 70 66 108 40V108H0Z"), G(bunting(6, 24, 96, 24, 9, 5, (YE, PI, CR, GR, OR), 17, CR)), *[C(x, 62, 5, CR) for x in (34, 51, 68)],
              *bits(("r", 88, 88, PI, 30), ("d", 72, 90, YE, 0), ("t", 58, 98, GR, 15), ("c", 100, 84, OR, 40), ("d", 98, 8, TE, 0), ("r", 10, 6, OR, -20), ("d", 10, 92, PI, 0))],
    # a letter that bursts open
    mail=[F("M8 52L54 18L100 52V60H8Z", DEEP[OR]), G([F("M22 34H86V78H22Z", "#FFC2DB"), L("M32 46H76M32 56H64", VI, 4.4)]), F("M8 50V94C8 98 10 100 14 100H94C98 100 100 98 100 94V50L54 80Z", OR), F("M10 99L54 66L98 99C97 100 96 100 94 100H14C12 100 11 100 10 99Z", YE),
          L("M42 28C32 24 42 16 34 10M66 28C76 24 66 16 74 8", PI, 4.4), *bits(("r", 54, 10, GR, 20), ("d", 52, 25, VI, 0), ("t", 22, 20, TE, 10), ("r", 88, 22, VI, 40), ("d", 12, 34, YE, 0), ("d", 98, 36, GR, 0), ("d", 20, 5, OR, 0), ("t", 92, 6, YE, 40))],
    # the flash goes off in paper
    camera=[R(20, 28, 18, 14, 3, DEEP[TE]), *two("M14 38H94C99 38 102 41 102 46V90C102 95 99 98 94 98H14C9 98 6 95 6 90V46C6 41 9 38 14 38Z", TE, "M0 80H108V108H0Z"), F("M6 54H102V62H6Z", YE), F("M44 38L50 26H70L76 38Z", DEEP[TE]),
            C(56, 68, 24, CR), C(56, 68, 18, VI), C(56, 68, 9, INK), C(49, 61, 4.4, CR), R(80, 43, 14, 7, 2, CR),
            F("M84 24L88 12L92 22L103 18L96 27L104 35L93 33L88 38L85 32L74 32Z", YE), *bits(("r", 72, 12, PI, 30), ("d", 60, 14, OR, 0), ("t", 100, 6, GR, 20), ("d", 82, 5, VI, 0), ("r", 48, 7, GR, -20), ("d", 14, 16, OR, 0), ("c", 30, 12, VI, 10), ("t", 8, 30, PI, 10))],
    # last night's picture on the string
    photos=[L("M2 14C36 24 72 24 106 12", INK, 3), G([*[F(q, c) for q, c in ((rr(16, 20, 76, 82, 4), CR), ("M16 84H92V98C92 100 90 102 88 102H20C18 102 16 100 16 98Z", DEEP[CR]))], R(24, 28, 60, 52, 2, INK),
            *[L(rays(50, 52, 7, 19, 10, 18 * k), c, 3.4) for k, c in ((0, PI), (1, YE))], C(50, 52, 3.4, CR), L(rays(73, 40, 3.4, 8, 8), GR, 2.6), L(rays(33, 69, 3.4, 8, 8), OR, 2.6), L(rays(72, 68, 3, 7, 7), TE, 2.6)], turn=-5),
            R(27, 11, 8, 20, 2, OR), R(72, 10, 8, 20, 2, PI), *bits(("r", 6, 40, GR, 30), ("d", 6, 74, PI, 0), ("t", 102, 48, VI, 10), ("d", 102, 82, YE, 0))],
    # the place is a lollipop-striped pin
    maps=[*two("M4 66L36 54L70 66L104 54V92L70 104L36 92L4 104Z", GR, "M36 54L70 66V104L36 92Z"), L("M14 90C28 78 40 88 50 86M66 88C80 92 84 78 96 74", CR, 4), F(PIN, PI),
          *[CUT(f"M54 34L{f(54+90*math.sin(a))} {f(34-90*math.cos(a))}L{f(54+90*math.sin(a+.45))} {f(34-90*math.cos(a+.45))}Z", CR, PIN) for a in np.arange(0, 6.2, .8976)], C(54, 33, 14, YE), F(star5(54, 34, 10, 4.4), VI),
          *bits(("r", 14, 38, OR, 30), ("d", 12, 18, TE, 0), ("t", 92, 40, YE, 10), ("r", 94, 14, VI, -30), ("d", 80, 6, GR, 0), ("c", 20, 6, PI, 10))],
    # the day with the star, and a leaf that flies off
    calendar=[G([F(rr(8, 20, 80, 82, 8), DEEP[CR]), F(rr(8, 20, 80, 76, 8), CR), F("M16 20H80C85 20 88 23 88 28V42H8V28C8 23 11 20 16 20Z", PI)], move=(3, 0)), *bunting(12, 42, 90, 42, 3, 6, (YE, VI, OR, GR, TE, PI), 13), *[R(x, 10, 9, 20, 4, INK) for x in (26, 67)],
              F(star5(51, 76, 19, 9), OR), F("M51 57V76L69 70L57 69Z", YE), F("M51 57L45 68L51 76Z", YE), G([R(82, 58, 22, 24, 2, TE), L("M87 66H99M87 73H95", CR, 3)], turn=22, at=(92, 70)), *bits(("d", 100, 40, YE, 0), ("r", 98, 18, GR, 30), ("d", 48, 8, OR, 0), ("t", 98, 98, PI, 10), ("r", 12, 8, VI, -20))],
    # a tambourine: the beaters are the hands
    clock=[G([*[q for a in range(0, 360, 45) for q in (G([R(47, 3, 14, 9, 3, YE), R(47, 7, 14, 5, 2.5, DEEP[YE])], turn=a + 22.5, at=(54, 54)),)], C(54, 54, 45, DEEP[OR]), C(54, 54, 42, OR), C(54, 54, 34, CR), F(wedge(54, 54, 34, 0, 120), "#FFE0AE"),
           *[C(54 + 27 * math.sin(math.radians(a)), 54 - 27 * math.cos(math.radians(a)), 3, c) for a, c in ((90, GR), (180, VI), (270, PI))], L("M54 54V30", VI, 5.4), C(54, 27, 6.4, VI), L("M54 54L70 63", PI, 5.4), C(73, 65, 6.4, PI), C(54, 54, 5, INK)], size=.88), *bits(("r", 9, 12, PI, 40), ("d", 22, 5, GR, 0), ("t", 98, 10, VI, 20), ("d", 104, 26, TE, 0), ("c", 97, 98, GR, 10), ("d", 82, 104, YE, 0), ("r", 10, 96, TE, -30), ("d", 5, 80, OR, 0))],
    # a squeeze box, playing
    music=[*[F(f"M{24+10*i} {38-(3 if i%2 else 0)}L{34+10*i} {38-(0 if i%2 else 3)}V{94+(0 if i%2 else 3)}L{24+10*i} {94+(3 if i%2 else 0)}Z", (VI, DEEP[VI])[i % 2]) for i in range(6)], *[F(f"M{24+10*i} {38-(3 if i%2 else 0)}L{34+10*i} {38-(0 if i%2 else 3)}V46H{24+10*i}Z", (YE, DEEP[YE])[i % 2]) for i in range(6)],
           G([F(rr(4, 32, 24, 70, 6), PI), F("M4 88H28V96C28 100 26 102 22 102H10C6 102 4 100 4 96Z", DEEP[PI]), *[R(9, y, 14, 7, 2, CR) for y in (42, 54, 66, 78)]], turn=-6, at=(16, 66)),
           G([F(rr(80, 32, 24, 70, 6), PI), F("M80 88H104V96C104 100 102 102 98 102H86C82 102 80 100 80 96Z", DEEP[PI]), *[C(x, y, 3, CR) for x in (87, 97) for y in (44, 55, 66, 77)]], turn=6, at=(92, 66)),
           L("M40 21V6L56 3V18", GR, 4.4), C(36.6, 21, 5, GR), C(52.6, 18, 5, GR), L("M76 22V7C78 12 84 11 85 16", OR, 4.4), C(72.6, 22, 5, OR), *bits(("d", 20, 14, TE, 0), ("r", 98, 12, VI, 30), ("t", 64, 26, YE, 0), ("d", 8, 24, YE, 0))],
    # it rains paper
    weather=[F(SUNNY, YE), CUT("M66 42H108V0H66Z", DEEP[YE], SUNNY), C(66, 42, 21, OR), *[F(wedge(66, 42, 21, a, a + 30), YE) for a in range(0, 360, 60)], C(66, 42, 6, CR), G([*two(PUFF, CR, "M0 68H108V90H0Z")], move=(0, 6), size=.96),
             *bits(("r", 20, 96, PI, 60), ("d", 34, 100, GR, 0), ("r", 48, 95, VI, 110), ("t", 62, 101, OR, 0), ("r", 76, 95, TE, 60), ("d", 90, 99, PI, 0), ("d", 14, 22, GR, 0), ("r", 26, 10, PI, 30))],
    # the wheel of luck, turning
    settings=[G([F(cog(54, 54, 50, 40, 10, .46, .62), VI), CUT("M54 0H108V108H54Z", DEEP[VI], cog(54, 54, 50, 40, 10, .46, .62)), C(54, 54, 35, CR), *[F(wedge(54, 54, 32, a, a + 45), c) for a, c in zip(range(0, 360, 45), (PI, YE, GR, CR, OR, TE, YE, CR))], *[C(54 + 40 * math.sin(math.radians(a)), 54 - 40 * math.cos(math.radians(a)), 2.6, YE) for a in range(0, 360, 36)], C(54, 54, 12, INK), C(54, 54, 7, YE)], size=.88), *bits(("r", 9, 12, GR, 40), ("d", 22, 5, OR, 0), ("t", 98, 10, PI, 20), ("d", 104, 26, YE, 0), ("c", 97, 98, OR, 10), ("d", 82, 104, GR, 0), ("r", 10, 96, PI, -30), ("d", 5, 80, TE, 0))],
    # a stall with its lamps on
    store=[R(12, 36, 7, 66, 0, DEEP[OR]), R(89, 36, 7, 66, 0, DEEP[OR]), F("M19 40H89V72H19Z", "#8A2A6B"), L("M30 40V48M54 40V52M78 40V48", INK, 2.4), C(30, 53, 6.4, YE), C(54, 57, 6.4, GR), C(78, 53, 6.4, OR), *two("M6 70H102V80H6Z", YE, "M0 76H108V80H0Z"), F("M10 80H98V102H10Z", PI), *[R(x, 80, 11, 22, 0, CR) for x in (21, 43, 65, 87)],
           *[F(f"M{16+15.2*i:.1f} 12H{31.2+15.2*i:.1f}L{23.6+20.2*i:.1f} 38A10 9 0 0 1 {3.4+20.2*i:.1f} 38Z", (GR, CR)[i % 2]) for i in range(5)], L("M54 12V3", INK, 2.6), F("M54 1L68 5L54 10Z", PI), *bits(("d", 30, 5, OR, 0), ("r", 84, 5, VI, 20), ("d", 8, 16, PI, 0), ("t", 100, 18, YE, 0))],
    # a balloon with a beat
    health=[L("M54 88C44 92 62 96 52 106", INK, 3), F("M48 90L54 80L60 90Z", DEEP[PI]), *two(HEART, PI, "M54 82C28 64 12 50 12 31C16 50 36 62 58 62C78 62 92 48 96 26V108H54Z"), L("M24 28C25 21 29 18 34 18", CR, 5), L("M16 44H36L44 30L56 58L64 44H92", CR, 5.4),
            *bits(("r", 14, 74, VI, 30), ("d", 28, 86, YE, 0), ("t", 84, 84, GR, 10), ("d", 98, 68, OR, 0), ("c", 76, 98, TE, 10), ("r", 30, 100, OR, -30), ("d", 54, 6, YE, 0), ("d", 100, 8, VI, 0))],
    # a bun with a flag
    food=[L("M54 30V4", INK, 3), F("M54 3L78 9L54 17Z", GR), *two("M8 56C8 36 28 26 54 26S100 36 100 56Z", OR, "M0 48H108V60H0Z"), *[G([R(x - 3, y - 1.8, 6, 3.6, 1.8, CR)], turn=t, at=(x, y)) for x, y, t in ((32, 40, -30), (48, 34, 10), (66, 37, 30), (80, 45, 40), (54, 44, -10))],
          F("M4 57H104L96 68L84 62L72 70L58 62L44 70L30 62L16 69Z", GR), R(8, 67, 92, 13, 6, "#7A2E1D"), F("M22 67H70L46 80Z", YE), *two("M8 83H100C100 96 92 102 82 102H26C16 102 8 96 8 83Z", OR, "M0 94H108V104H0Z"), *bits(("d", 34, 14, PI, 0), ("r", 18, 22, VI, 30), ("t", 90, 24, PI, 0), ("d", 6, 34, YE, 0), ("d", 100, 40, TE, 0), ("r", 38, 4, YE, -20))],
    # the house with the flags out
    home=[R(74, 14, 13, 26, 1, DEEP[OR]), *two(WALL, YE), F("M54 6L104 46L97 54L54 20L11 54L4 46Z", VI), F("M54 6L104 46L97 54L54 20Z", DEEP[VI]), F("M44 100V76A10 10 0 0 1 64 76V100Z", PI), C(60, 86, 2, CR), *[R(x, 70, 12, 14, 2, CR) for x in (26, 70)], *bunting(21, 49, 87, 49, 9, 5, (PI, GR, CR, OR, TE, PI), 12),
          *bits(("d", 82, 6, PI, 0), ("r", 94, 14, GR, 30), ("t", 100, 28, YE, 10), ("d", 68, 4, TE, 0), ("r", 22, 18, OR, -30), ("d", 8, 28, GR, 0))],
    # the dog has dressed up
    pets=[F("M26 40C10 38 4 52 6 68C8 80 20 80 26 70Z", DEEP[OR]), F("M82 40C98 38 104 52 102 68C100 80 88 80 82 70Z", DEEP[OR]), F(DOG, OR), CUT("M54 0C44 40 44 66 54 74C64 66 64 40 54 0Z", CR, DOG), F("M54 66C68 66 76 74 74 84C72 94 64 100 54 100S36 94 34 84C32 74 40 66 54 66Z", CR), C(39, 58, 5, INK), C(69, 58, 5, INK), F("M46 70H62C62 77 58 80 54 80S46 77 46 70Z", INK), L("M54 80V86M44 86C48 91 52 90 54 86C56 90 60 91 64 86", INK, 3),
          F(CONE, VI), CUT("M36 22L72 34V44H36Z", YE, CONE), CUT("M40 10L72 20V28L36 16Z", PI, CONE), C(54, 5, 5, PI), *bits(("r", 18, 22, GR, 30), ("d", 28, 8, OR, 0), ("t", 88, 24, TE, 10), ("d", 80, 8, YE, 0), ("r", 96, 92, PI, -30), ("d", 12, 92, YE, 0))])


def draw(job, px, dark):
    return Drawings({"format": 1, "colors": {}, "jobs": {job: {"layers": [G(PARTY[job], size=.94)]}}, "looks": {"x": {}}}).icon(job, "x", px)


STYLE = dict(name="Street Party", halo=.95, has=tuple(PARTY), draw=draw)
