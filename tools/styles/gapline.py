"""Broken Line: one light outline that opens once or twice, and the eye closes it. White on dark, dark on light. A gap never sits in a corner that carries the meaning."""
from four import *

W = 5.4
B = lambda d, *gaps: cuts(d, *[(x, y, 6.4) for x, y in gaps])        # a line and where it opens
T = lambda *d: [L(q, "a", W) for q in d]
D = lambda x, y, r=3.6: C(x, y, r)
round_ = lambda x, y, r: ring(x, y, r, False)

GAPS = dict(
    # the telephone of the hall, with a dial
    phone=[*T(B("M8 34C8 18 28 9 54 9S100 18 100 34V38C100 42 97 44 93 43L80 40C77 39 75 37 75 34V30C62 26 46 26 33 30V34C33 37 31 39 28 40L15 43C11 44 8 42 8 38Z", (30, 13)),
              B("M36 44H72C76 44 78 46 80 49L95 84C98 92 94 99 86 99H22C14 99 10 92 13 84L28 49C30 46 32 44 36 44Z", (89, 70), (40, 99))), O(54, 70, 13, "a", W), D(54, 70)],
    messages=[*T(B("M54 10C82 10 101 26 101 49S82 88 54 88C48 88 43 87 38 86L16 98L21 77C12 70 7 60 7 49C7 26 26 10 54 10Z", (88, 21), (62, 88)), "M34 42H74", "M34 58H60")],
    # closed with a seal
    mail=[*T(B("M16 20H92C98 20 102 24 102 30V80C102 86 98 90 92 90H16C10 90 6 86 6 80V30C6 24 10 20 16 20Z", (6, 62), (78, 90)), "M9 27L43 52M99 27L65 52"), O(54, 58, 12, "a", W)],
    # a small camera with a strap
    camera=[*T(B("M18 38H90C96 38 100 42 100 48V88C100 94 96 98 90 98H18C12 98 8 94 8 88V48C8 42 12 38 18 38Z", (8, 78), (86, 98)), "M10 32C16 14 34 8 54 8S92 14 98 32", "M20 50H27"), O(54, 68, 18, "a", W), *T(B(round_(54, 68, 7), (59, 63))), D(85, 52)],
    # a flower in a frame
    photos=[*T(B(rr(12, 6, 84, 96, 9), (12, 34), (96, 76)), "M54 88V56", "M54 78C44 78 38 72 37 63C47 63 54 69 54 78ZM54 72C64 72 70 66 71 58C61 58 54 63 54 72Z", B("M54 50C43 50 37 42 38 24L47 31L54 21L61 31L70 24C71 42 65 50 54 50Z"))],
    # from here to there
    maps=[*T("M54 60C41 46 33 37 33 27A21 21 0 0 1 75 27C75 37 67 46 54 60Z", B("M54 73H86C106 73 106 95 86 95H31", (101, 84), (58, 95))), D(54, 27, 4.4), O(19, 93, 9, "a", W)],
    # the seventh, on a leaf that turns up
    calendar=[*T(B("M70 100H18C12 100 8 96 8 90V28C8 22 12 18 18 18H90C96 18 100 22 100 28V70L70 100Z", (8, 66), (54, 18)), "M70 98V78C70 73 73 70 78 70H98", "M30 8V26M78 8V26", "M42 44H64L51 82")],
    # it rings
    clock=[*T(B(round_(54, 60, 38), (22, 80), (90, 48)), "M54 38V60L68 68", "M28 90L18 101M80 90L90 101", "M8 34C6 20 18 8 32 10M100 34C102 20 90 8 76 10", "M54 22V11M47 9H61")],
    # a record under its arm
    music=[*T(B(round_(45, 62, 39), (83, 65), (13, 84)), B(round_(45, 62, 23), (31, 44)), "M94 24V50L73 68"), O(45, 62, 7, "a", W), O(94, 14, 8, "a", W)],
    # a storm
    weather=[*T(B("M34 74H28C15 74 6 65 6 53S15 32 28 32C32 17 43 8 57 8C73 8 84 19 86 35C96 36 103 43 103 54C103 66 94 74 82 74", (62, 8), (8, 43)), "M60 50L44 76H64L50 101")],
    settings=[*T("M8 24H50M84 24H100", "M8 54H22M56 54H100", "M8 84H58M92 84H100"), O(67, 24, 11, "a", W), O(39, 54, 11, "a", W), O(75, 84, 11, "a", W)],
    # a bag to carry home
    store=[*T(B("M22 34H86C90 34 93 36 93 41L99 90C100 97 96 101 90 101H18C12 101 8 97 9 90L15 41C15 36 18 34 22 34Z", (11, 72), (66, 101)), "M34 46V28C34 14 42 7 54 7S74 14 74 28V46", "M54 57L66 71L54 85L42 71Z")],
    # listening to the heart
    health=[*T(B("M20 8H16C11 8 8 11 8 16V36C8 52 18 62 32 62S56 52 56 36V16C56 11 53 8 48 8H44", (56, 32)), B("M32 62V78C32 92 42 101 56 101S82 92 82 78V62", (56, 101))), O(82, 48, 13, "a", W), D(82, 48)],
    food=[*T(B("M10 28L50 98C52 102 56 102 58 98L98 28", (28, 60), (87, 48)), B("M10 28C6 22 8 16 14 14C40 5 68 5 94 14C100 16 102 22 98 28C70 18 38 18 10 28Z", (70, 9))), O(43, 42, 8, "a", W), O(65, 54, 7, "a", W), D(53, 75), D(70, 34)],
    # smoke from the chimney
    home=[*T(B("M6 56L46 20C51 16 57 16 62 20L102 56", (27, 37)), B("M18 60V90C18 96 22 100 28 100H80C86 100 90 96 90 90V60", (90, 80)), "M45 100V78A9 9 0 0 1 63 78V100", "M76 20V10H89V32"), O(54, 48, 7, "a", W)],
    # sitting, tail around
    pets=[*T(B("M34 10L48 20H62L76 10V36C76 46 71 52 66 56C80 64 86 80 84 100H28C20 100 20 88 28 84C24 70 30 60 44 56C38 52 34 46 34 36Z", (81, 76), (31, 66)), "M84 100C104 100 108 86 99 77C93 71 94 62 101 60", "M46 100V86M62 100V86", "M52 41H58"), D(46, 33, 3), D(64, 33, 3)])


def draw(job, px, dark):
    """The line in ink by day and in white by night, with a hair of the other tone around it."""
    ink, rim = ("#FFFFFF", "#0B0E1C") if dark else ("#17181F", "#FFFFFF"); n = 2 * px
    a = mask([G(GAPS[job], size=.93)], n); b = around(a, 1.7 * n / 108)
    return done(hx(rim) * (1 - a[..., None]) + hx(ink) * a[..., None], b, px)


STYLE = dict(name="Broken Line", has=tuple(GAPS), draw=draw)
