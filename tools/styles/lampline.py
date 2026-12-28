"""Line with a Lamp: a fine even line, open and airy. A few of them have the lamp on: their line turns violet and pale violet light fills them. Which ones is a fixed plan."""
from four import *

W = 4.3
LIT = ("messages", "photos", "weather", "health")                  # one in each row of four, never two side by side; the other 45 go on from here
T = lambda *d: [("line", L(q, "a", W)) for q in d]
Q = lambda x, y, r: ("line", O(x, y, r, "a", W))
D = lambda x, y, r=3: ("line", C(x, y, r))
V = lambda d: ("glow", F(d))                                       # what fills with light when the lamp is on
K = lambda *d: [("dark", L(q, "a", W)) for q in d]                 # stays dark in a lit one
BUB = "M22 18H86C95 18 101 24 101 33V66C101 75 95 81 86 81H56L36 98V81H22C13 81 7 75 7 66V33C7 24 13 18 22 18Z"
FRAME = "M24 24H92C98 24 102 28 102 34V90C102 96 98 100 92 100H24C18 100 14 96 14 90V34C14 28 18 24 24 24Z"
HEARTS = "M54 97C27 77 8 60 8 38C8 22 19 12 32 12C42 12 50 17 54 26C58 17 66 12 76 12C89 12 100 22 100 38C100 60 81 77 54 97Z"

LAMP = dict(
    # an old receiver on a curly cord
    phone=T("M12 40C6 30 10 16 20 11L27 8C31 6 35 8 37 12L43 25C45 29 43 33 39 35L33 38C38 50 46 58 58 63L61 57C63 53 67 51 71 53L84 59C88 61 90 65 88 69L85 76C80 86 66 90 56 84C36 74 22 60 12 40Z",
            "M86 74C96 74 102 80 100 88C98 98 86 94 76 98S58 104 44 98S26 94 18 100", "M39 25L30 29M70 60L66 69"),
    messages=[V(BUB), *T(BUB), *K("M54 65C43 58 37 53 37 45C37 39 41 36 46 36C50 36 53 38 54 41C55 38 58 36 62 36C67 36 71 39 71 45C71 53 65 58 54 65Z"), *T("M54 10V4M30 11L27 6M78 11L81 6")],
    # the box at the gate, flag up
    mail=T("M26 26H78C92 26 102 37 102 51V76H46V48C46 35 38 26 26 26ZM26 26C14 26 6 35 6 48V76H46", "M18 52H34", "M66 26V8H82V17H66", "M46 76V103M64 76V103", "M62 54H88"),
    # the picture comes out at once
    camera=[*T("M22 10H86L98 44V70H10V44Z", "M10 44H98", "M24 70V98C24 100 26 102 28 102H80C82 102 84 100 84 98V70", "M34 70V88H74V70", "M36 88L50 76L62 88"), Q(54, 30, 13), Q(54, 30, 5.4), D(80, 24), *T("M22 57H86")],
    photos=[V(FRAME), *T(FRAME, "M6 84V26C6 18 11 14 18 14H88"), *K("M21 88L42 63L62 84L76 70L95 88"), ("dark", O(76, 47, 8, "a", W))],
    # folded, with a way and a flag
    maps=[*T("M6 34L36 22L72 34L102 22V86L72 98L36 86L6 98Z", "M36 22V86M72 34V98", "M16 80C22 68 28 76 31 68M42 62C50 54 56 66 65 58", "M84 72V42L96 48L84 54"), D(84, 73, 2.6)],
    # standing on the desk, on rings
    calendar=[*T("M18 18H90L102 92H6Z", "M14 40H94", "M6 92L14 102H94L102 92", "M30 10V24M42 10V24M54 10V24M66 10V24M78 10V24", "M30 54H36M51 54H57M72 54H78M27 67H33M75 67H81M24 80H30M50 80H57"), Q(54, 67, 7)],
    # on the wrist
    clock=[Q(54, 54, 28), Q(54, 54, 20), *T("M38 31L41 8H67L70 31M38 77L41 100H67L70 77", "M54 42V54L62 60", "M82 48H88V60H82", "M50 16H58M50 92H58M50 85H58")],
    # six strings, or nearly
    music=[*T("M61.5 40.5L86.5 16.5M69 48L93.5 23.5", "M95 6L104 15L95 24L86 15Z", "M58 37C50 30 40 34 38 44C37 51 31 53 24 54C9 57 3 72 12 86L22 96C36 105 51 99 54 84C55 77 57 71 64 70C74 68 78 58 71 50", "M24 74L34 84", "M34 79L43 70"), Q(48, 60, 8)],
    weather=[V(ring(54, 54, 24, False)), *T(ring(54, 54, 24, False), "M54 16V6M54 102V92M16 54H6M102 54H92M27 27L20 20M81 27L88 20M27 81L20 88M81 81L88 88"), *K("M42 58C44 66 64 66 66 58"), ("dark", C(46, 48, 3)), ("dark", C(62, 48, 3))],
    # nut and wrench
    settings=[*T("M96 20L82 34L73 26L88 12C76 5 60 12 58 26C57 31 58 35 60 38L13 82C6 89 9 99 18 101C22 102 25 100 28 97L72 51C86 57 102 46 102 31C102 27 100 23 96 20Z", "M22 8L36 16V32L22 40L8 32V16Z", "M88 68L102 76V92L88 100L74 92V76Z"), Q(22, 24, 6), Q(88, 84, 6), D(19, 91, 2.6)],
    # the door is open
    store=T("M10 44V96C10 99 12 101 15 101H93C96 101 98 99 98 96V44", "M18 8H90L104 32C104 40 98 45 91 45C84 45 79 40 79 34C79 40 74 45 67 45C59 45 54 40 54 34C54 40 49 45 41 45C34 45 29 40 29 34C29 40 24 45 17 45C10 45 4 40 4 32Z", "M36 8L29 34M54 8V34M72 8L79 34", "M22 57H54V84H22ZM22 71H54", "M66 101V57H86V101", "M72 78V82"),
    health=[V(HEARTS), *T(HEARTS), *K("M22 52H38L46 38L58 66L66 52H86")],
    # soup, with two sticks and half an egg
    food=[*T("M6 54H102C102 74 90 88 74 93V101H34V93C18 88 6 74 6 54Z", "M58 54L92 8M70 54L102 16", "M14 54C14 42 24 34 34 40C40 32 52 36 54 46", "M20 66C24 74 30 79 37 82")],
    # a tree by the house
    home=[*T("M4 48L36 16L68 48", "M12 42V101H60V42", "M28 101V76H44V101", "M28 48H44V60H28ZM36 48V60", "M88 101V54M88 72L95 64M88 66L82 60", "M88 32C97 32 103 44 103 57S97 80 88 80S73 70 73 57S79 32 88 32Z", "M4 101H104")],
    # round and round in the bowl
    pets=[*T("M30 14H78", "M34 14C36 22 32 25 26 29C12 38 6 48 6 62C6 82 22 101 42 101H66C86 101 102 82 102 62C102 48 96 38 82 29C76 25 72 22 74 14", "M12 44C22 38 30 50 40 44S58 38 68 44S88 50 96 44",
             "M36 72C44 58 64 58 74 72C64 86 44 86 36 72ZM36 72L22 62V82Z", "M58 64C54 69 54 75 58 80"), D(66, 69, 2.6), Q(82, 58, 2.6)])


def draw(job, px, dark):
    ink, violet, pale, rim = [hx(q) for q in (("#F1F0FA", "#B79BFF", "#4B3A8C", "#0B0E1C") if dark else ("#1C1B29", "#6A35DB", "#DDD0FF", "#FFFFFF"))]
    n = 2 * px; none = np.zeros((n, n), np.float32); lit = job in LIT
    part = lambda kind: mask([G([l for t, l in LAMP[job] if t == kind], size=.93)], n) if any(t == kind for t, _ in LAMP[job]) else none
    a, k, glow = part("line"), part("dark"), part("glow") * lit; s = np.maximum(np.maximum(a, k), glow)
    c = over(over(over(np.ones((n, n, 1)) * rim, (pale, glow)), (violet if lit else ink, a)), (ink, k))
    return done(c, around(s, 1.8 * n / 108), px)


STYLE = dict(name="Line with a Lamp", has=tuple(LAMP), draw=draw)
