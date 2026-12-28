"""Little Movers: every app is a person who does it. One thick line, an open ring for a head, small gaps at the joints, no face. Dark ink by day, light ink by night."""
from four import *

W = 6.6
H = lambda x, y, r=8.4: O(x, y, r, "a", W)                         # the head
S = lambda *d: [L(q, "a", W) for q in d]                           # limbs and things, all of one line
dot = lambda x, y, r=4.2: C(x, y, r)

MOVERS = dict(
    # a big receiver at the ear, walking up and down while talking
    phone=[H(26, 17), *S("M25 35C22 44 21 52 23 62L34 78L32 102", "M15 73C14 84 11 93 5 101", "M34 40L46 52L62 43L80 43", "M16 38L7 50L12 63"),
           G(S("M58 12C58 8 60 6 64 6H81C96 9 103 26 103 43S96 77 81 80H64C60 80 58 78 58 74V65C58 61 60 59 64 59H73L79 65C87 60 90 52 90 43S87 26 79 21L73 27H64C60 27 58 25 58 21Z"), turn=7, at=(80, 43))],
    # telling a story with both hands
    messages=[H(22, 45), *S("M22 63V80L32 101", "M15 88L10 101", "M31 64L43 73L55 63", "M13 65L6 78",
                            "M50 6H92C98 6 102 10 102 16V40C102 46 98 50 92 50H60L46 58V48C42 46 40 44 40 40V16C40 10 44 6 50 6Z"), dot(56, 28), dot(71, 28), dot(86, 28)],
    # running with a letter
    mail=[H(37, 14), *S("M32 31C27 38 23 46 22 55L40 68L35 90", "M14 65C13 76 10 82 4 86", "M41 34L44 48L51 52", "M21 33L10 38L6 50", "M54 34L98 28L102 63L58 68Z", "M54 34L80 51L98 28", "M56 84H80M50 98H68")],
    # bent behind a camera on three legs
    camera=[H(22, 27), *S("M20 45C15 54 12 62 13 70L25 82L22 102", "M7 82L5 102", "M30 48L39 58L48 54",
                          "M48 26H60L65 15H83L88 26H95C100 26 102 29 102 33V54C102 59 100 61 95 61H55C50 61 48 59 48 54Z", "M68 71L57 102", "M82 71L93 102"), O(75, 43, 9, "a", W)],
    # carrying a picture to its wall
    photos=[H(20, 16), *S("M18 34C14 44 13 54 15 64L27 80L23 102", "M8 74C8 86 7 94 4 101", "M27 40L36 50", "M46 24H96C100 24 102 26 102 30V80C102 84 100 86 96 86H46C42 86 40 84 40 80V30C40 26 42 24 46 24Z", "M42 78L61 56L74 72L82 63L100 80"), dot(82, 43, 6)],
    # up the hill to the place
    maps=[H(28, 26), *S("M25 44C22 52 21 58 23 65L35 73L33 88", "M15 74L8 92", "M33 47L42 57L54 52", "M17 47L8 57", "M4 103C34 103 62 98 102 84", "M77 78C70 64 55 50 55 30A22 22 0 0 1 99 30C99 50 84 64 77 78Z"), O(77, 30, 7.5, "a", W)],
    # setting the day on a big sheet
    calendar=[H(20, 27), *S("M19 45V68L29 82L27 102", "M12 78L6 102", "M27 48L38 55L58 50", "M11 48L5 62", "M40 38V22C40 18 42 16 46 16H96C100 16 102 18 102 22V80C102 84 100 86 96 86H46C42 86 40 84 40 80V66", "M42 34H100", "M56 6V22M86 6V22"),
              dot(70, 50, 5.6), dot(87, 50), dot(56, 69), dot(71, 69), dot(87, 69)],
    # hanging from the long hand
    clock=[O(33, 34, 27, "a", W), *S("M33 18V34H103", "M74 41V57L83 69", "M102 41V57L93 69", "M88 70V82L79 102", "M96 87L99 102"), H(88, 54, 6.4)],
    # dancing to a tune
    music=[H(32, 20), *S("M31 38C36 48 36 56 31 64L43 78L37 101", "M22 72L8 84L4 78", "M40 41L51 34L50 20", "M22 41L10 48L12 62", "M72 76V24L100 16V66"), O(63, 77, 9.5, "a", W), O(91, 67, 9.5, "a", W)],
    # against wind and rain
    weather=[*S("M7 41C10 19 30 6 54 6S98 19 101 41C90 33 80 33 69 41C58 33 50 33 39 41C28 33 18 33 7 41Z", "M69 41V80", "M44 75V83L54 102", "M36 89L28 102", "M52 73L67 69", "M86 56L82 68M101 58L97 70M94 80L90 92M20 54L16 66M12 78L8 90"), H(44, 57, 7.8)],
    # rolling a wheel
    settings=[H(25, 24), *S("M21 41C14 50 11 58 12 66L25 77L15 98", "M5 77L5 98", "M29 44L41 53", "M26 102H100"), L(cog(70, 61, 31, 22.5, 8, .42, .66, 10), "a", W), O(70, 61, 8, "a", W)],
    # calling out at the stall
    store=[*S("M16 6H92L102 28C102 38 87 38 85 28C85 38 65 38 65 28C65 38 43 38 43 28C43 38 23 38 23 28C21 38 6 38 6 28Z", "M12 46V102H96V46", "M12 82H96", "M39 73C40 68 45 67 54 67C62 67 66 66 70 62L79 52"), H(54, 50, 7.4)],
    # a jump with a heart
    health=[*S("M54 44C40 34 31 27 31 17C31 9 36 5 42 5C48 5 52 8 54 13C56 8 60 5 66 5C72 5 77 9 77 17C77 27 68 34 54 44Z", "M45 74L29 63L22 42", "M63 74L79 63L86 42", "M54 76V85L40 102", "M61 91L70 102"), H(54, 60, 7)],
    # bringing the dish
    food=[H(27, 26), *S("M26 44C23 52 22 60 24 68L36 80L32 102", "M16 78C15 88 11 96 5 102", "M34 48L48 60L68 52", "M18 47L9 58L16 66", "M42 42H102", "M51 32C52 20 60 13 72 13S92 20 93 32Z", "M72 4V5")],
    # at home, arms up
    home=[*S("M4 50L54 6L104 50", "M16 56V102H92V56", "M54 66V78L45 92", "M59 86L64 92", "M46 64L34 54", "M62 64L74 54"), H(54, 47, 7.4)],
    # a ball for the dog
    pets=[H(25, 16), *S("M23 34C19 44 19 52 21 62L32 78L28 102", "M12 72C12 84 8 94 4 101", "M31 40L43 45L48 33", "M14 38L6 50L10 62",
                        "M68 66L58 64C52 62 52 54 58 52L67 49L74 37L81 50C82 59 85 65 90 71C98 80 101 90 101 102H68V76", "M84 101C80 92 83 86 90 86"), dot(58, 21, 5.6)])


def draw(job, px, dark):
    """The ink, and around it a thin edge of the other tone, which is only seen where the ground is as dark or as light as the ink."""
    ink, rim = ("#F3F5FC", "#0B0E1C") if dark else ("#15172B", "#FFFFFF"); n = 2 * px
    a = mask([G(MOVERS[job], size=.93)], n); b = around(a, 1.7 * n / 108)
    return done(hx(rim) * (1 - a[..., None]) + hx(ink) * a[..., None], b, px)


STYLE = dict(name="Little Movers", has=tuple(MOVERS), draw=draw)
