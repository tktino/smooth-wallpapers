"""Line and One Blue: a heavy even outline with round ends, and exactly one idea filled with blue. By night the line is light and the blue brighter."""
from four import *

W = 6.8
K = lambda *d: [("ink", L(q, "a", W)) for q in d]                  # the outline
Ko = lambda x, y, r: ("ink", O(x, y, r, "a", W))
Kd = lambda x, y, r=4.4: ("ink", C(x, y, r))
U = lambda *q: ("blue", G([F(x) if isinstance(x, str) else x for x in q]))     # the one idea; it keeps a clear seam to every line before it
N = lambda *q, w=5.6: ("cut", G([L(x, "a", w) if isinstance(x, str) else x for x in q]))    # taken out again

ONE = dict(
    # the receiver calls, the call is blue
    phone=[*K("M31 13C35 12 38 13 40 17L46 31C48 35 47 38 44 41L38 46C43 57 51 65 62 70L67 64C70 61 73 60 77 62L91 68C95 70 96 73 95 77C93 90 86 97 76 97C42 95 13 66 11 32C11 22 18 15 31 13Z"), U(L("M63 10C84 10 99 25 99 46", "a", 9.4), L("M63 28C74 28 81 35 81 46", "a", 9.4), C(64, 45, 5.4))],
    messages=[*K("M36 60H33L20 74V60H16C10 60 6 56 6 50V18C6 12 10 8 16 8H72C78 8 82 12 82 18V26", "M22 25H62M22 41H34"), U("M54 38H92C99 38 104 43 104 50V74C104 81 99 86 92 86H90V102L72 86H54C47 86 42 81 42 74V50C42 43 47 38 54 38Z"), N(C(58, 62, 4.4), C(73, 62, 4.4), C(88, 62, 4.4))],
    # the letter itself is the news
    mail=[*K("M20 38L6 50V94C6 99 9 102 14 102H94C99 102 102 99 102 94V50L88 38", "M8 54L46 80C51 83 57 83 62 80L100 54"), U("M32 6H76C80 6 82 8 82 12V58L58 74C55 76 53 76 50 74L26 58V12C26 8 28 6 32 6Z"), N("M39 24H69M39 41H58")],
    camera=[*K("M14 27H29L36 13H72L79 27H94C99 27 102 30 102 35V87C102 92 99 95 94 95H14C9 95 6 92 6 87V35C6 30 9 27 14 27Z"), Kd(87, 42), U(C(54, 60, 23)), N("M42 60C42 53 47 48 54 48", w=5.4)],
    photos=[*K("M26 10H94C99 10 102 13 102 18V72", rr(6, 24, 82, 76, 9)), Ko(31, 47, 7), U("M14 90V84L32 66C34 64 36 64 38 66L46 74L60 56C62 53 65 53 67 56L80 72V90C80 92 80 92 78 92H16C14 92 14 92 14 90Z")],
    maps=[*K("M34 42L10 52C7 53 6 55 6 58V96C6 100 8 101 12 100L36 90L72 102L98 92C101 91 102 89 102 86V48C102 44 100 43 96 44L88 47", "M36 62V90M72 84V102"), U(G([F(PIN)], size=.8, move=(3, -9))), N(C(57, 28, 8.4))],
    # a day with a heart
    calendar=[*K(rr(7, 16, 94, 86, 10), "M7 40H101", "M31 6V24M77 6V24"), U("M54 94C41 85 31 77 31 65C31 57 37 52 43 52C48 52 52 55 54 59C56 55 60 52 65 52C71 52 77 57 77 65C77 77 67 85 54 94Z")],
    # a slice of time
    clock=[Ko(54, 54, 47), *K("M20 54H22M54 86V88"), U("M56 52V20A33 33 0 0 1 83 69Z"), *K("M54 26V54L77 67")],
    # a friend who listens
    music=[Ko(48, 62, 30), *K("M38 70C42 77 54 77 58 70"), Kd(38, 58, 4), Kd(58, 58, 4), *K("M12 54C12 30 26 16 48 16C58 16 67 19 73 25"), *K("M92 34V8L102 13"), Kd(86, 34, 7), U(rr(4, 50, 19, 32, 9), rr(73, 50, 19, 32, 9))],
    weather=[*K("M28 68C15 68 6 60 6 48S15 28 27 28C31 14 41 6 55 6C70 6 81 16 83 31C95 31 102 39 102 49C102 60 94 68 82 68Z"), U("M28 78C35 87 38 91 38 96A10 10 0 0 1 18 96C18 91 21 87 28 78ZM80 78C87 87 90 91 90 96A10 10 0 0 1 70 96C70 91 73 87 80 78Z", "M54 74C61 83 64 87 64 92A10 10 0 0 1 44 92C44 87 47 83 54 74Z")],
    # a large wheel and the small one that drives it
    settings=[*K(cog(43, 44, 39, 30, 8, .44, .64, 0)), Ko(43, 44, 12), U(cog(83, 83, 23, 16.5, 7, .46, .66, 12)), N(C(83, 83, 6.4))],
    store=[*K("M14 54V94C14 99 17 102 22 102H86C91 102 94 99 94 94V54", "M58 102V72H78V102", "M28 72H44V86H28Z"), U("M20 6H88C91 6 93 7 94 10L104 34C104 43 98 48 91 48C85 48 81 45 79 41C76 45 72 48 66 48C61 48 57 45 54 41C51 45 47 48 42 48C36 48 32 45 29 41C27 45 23 48 17 48C10 48 4 43 4 34L14 10C15 7 17 6 20 6Z"), N("M36 14L30 34M72 14L78 34M54 14V34", w=5)],
    # a hand that keeps a heart
    health=[*K("M6 68H18V102H6", "M18 74C28 66 38 67 46 75H60C68 75 68 86 60 86H44", "M66 82L88 70C98 65 106 75 98 82L74 99C70 102 66 102 62 102H18"), U("M56 62C38 49 27 39 27 25C27 14 35 7 44 7C50 7 54 10 56 15C58 10 62 7 68 7C77 7 85 14 85 25C85 39 74 49 56 62Z"), N("M27 33H44L50 23L59 42L65 33H85", w=5)],
    food=[*K("M8 46C8 22 26 8 54 8S100 22 100 46Z", "M8 80H100C100 94 92 102 80 102H28C16 102 8 94 8 80Z"), Kd(38, 29, 3.8), Kd(56, 23, 3.8), Kd(72, 31, 3.8), U("M8 53H100C104 53 106 56 105 59L101 66C100 68 98 69 96 69L84 66L70 73L54 66L38 73L24 66L12 69C10 69 8 68 7 66L3 59C2 56 4 53 8 53Z")],
    # somebody is in
    home=[*K("M4 50L47 10C51 6 57 6 61 10L104 50", "M16 48V94C16 99 19 102 24 102H84C89 102 92 99 92 94V48"), U(C(54, 49, 12), "M32 91C32 75 41 66 54 66S76 75 76 91C76 92 75 93 74 93H34C33 93 32 92 32 91Z")],
    # two soft ears
    pets=[*K("M28 22C36 14 44 10 54 10S72 14 80 22", "M22 62C22 86 36 100 54 100S86 86 86 62"), Kd(40, 52, 4.6), Kd(68, 52, 4.6), ("ink", F("M46 66H62C63 73 58 77 54 77S45 73 46 66Z")), *K("M54 76V81C50 88 42 87 40 82M54 81C58 88 66 87 68 82"), U("M22 20C10 20 3 32 4 48C5 60 11 68 18 67C27 65 30 50 30 40C30 32 29 25 22 20Z", "M86 20C98 20 105 32 104 48C103 60 97 68 90 67C81 65 78 50 78 40C78 32 79 25 86 20Z")])


def draw(job, px, dark):
    ink, blue, rim = [hx(q) for q in (("#F3F5FC", "#4F86FF", "#0B0E1C") if dark else ("#12131C", "#1F55F0", "#FFFFFF"))]; n = 2 * px
    a, b = np.zeros((n, n), np.float32), np.zeros((n, n), np.float32); g = lambda l: mask([G([l], size=.92)], n)
    for kind, l in ONE[job]:
        m = g(l)
        if kind == "blue":
            a *= 1 - around(m, 3.4 * n / 108); b = np.maximum(b, m)
        elif kind == "cut":
            a *= 1 - m; b *= 1 - m
        elif b.any():                                              # a line laid over the blue gets the seam too
            b *= 1 - around(m, 2.4 * n / 108); a = np.maximum(a, m)
        else:
            a = np.maximum(a, m)
    s = np.clip(a + b, 0, 1); c = (a[..., None] * ink + b[..., None] * blue) / np.maximum(a + b, 1e-3)[..., None]
    return done(rim * (1 - s[..., None]) + c * s[..., None], around(s, 1.7 * n / 108), px)


STYLE = dict(name="Line and One Blue", has=tuple(ONE), draw=draw)
