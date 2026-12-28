"""Color Cards: one very thick round line on a loud card. Two colors, no depth. Some things stand whole on their card, others are so large that the card cuts them."""
from four import *

W = 8.6
CARD = rr(4, 4, 100, 100, 23)
# S: a shape in the color of the card with the line around it, so it hides what lies behind. N: the line alone. D: solid in the color of the line. H: solid in the color of the card.
S = lambda d, w=W: ("s", d, w)
N = lambda d, w=W: ("n", d, w)
D = lambda d: ("d", d, 0)
H = lambda d: ("h", d, 0)
T = lambda turn, *l, at=(54, 54), move=(0, 0), size=1: ("t", l, dict(turn=turn, at=at, move=move, size=size))
dot = lambda x, y, r=5.4: D(disc(x, y, r))

HANDSET = "M7 47C7 24 28 14 54 14S101 24 101 47V56C101 63 96 67 89 66L77 63C71 62 68 58 68 52V47C60 44 48 44 40 47V52C40 58 37 62 31 63L19 66C12 67 7 63 7 56Z"
CARDS = dict(
    phone=("#1FE07F", "#3B0CA3", [T(-135, S(HANDSET), at=(54, 40), move=(-10, 16), size=1.04), N("M66 16C80 20 89 29 93 43"), N("M66 36C70 37 73 40 74 44")]),
    messages=("#FF3B7C", "#FFF6B8", [N("M120 17H52C44 17 39 22 39 30V46"), S("M-10 40H64C73 40 79 46 79 55V73C79 82 73 88 64 88H44L26 101V88H-10Z"), dot(20, 64), dot(39, 64), dot(58, 64)] ),
    mail=("#2B50FF", "#FFE23D", [T(-9, S("M24 28H84C90 28 94 32 94 38V74C94 80 90 84 84 84H24C18 84 14 80 14 74V38C14 32 18 28 24 28Z"), N("M17 34L46 57C51 61 57 61 62 57L91 34"), N("M18 79L36 63M90 79L72 63"))]),
    camera=("#FFC21A", "#D0103A", [S("M-10 34H22C27 34 29 32 31 28L34 22C36 18 39 16 43 16H67C71 16 74 18 76 22L79 28C81 32 83 34 88 34H120V120H-10Z"), S(disc(55, 70, 27)), N(arc(55, 70, 12.5, -80, 20)), dot(92, 50), N("M10 50H18")]),
    photos=("#FF5B1F", "#FFF7D1", [T(9, S("M14 24H80C85 24 88 27 88 32V120H6V32C6 27 9 24 14 24Z"), N(disc(66, 45, 8.5)), N("M46 84L62 66C65 63 69 63 72 66L88 83"), S("M-6 98L28 58C31 54 36 54 39 58L70 98"), at=(46, 60))]),
    maps=("#00D3B4", "#4B0A5C", [N("M-6 78L34 64M50 74L114 48M-6 40L40 24M30 114L42 94M66 94L84 114M88 58L98 114"), S("M54 92C44 74 24 62 24 42C24 25 37 13 54 13S84 25 84 42C84 62 64 74 54 92Z"), N(disc(54, 42, 11))]),
    calendar=("#F4213B", "#FFFFFF", [S(rr(18, 24, 72, 66, 13)), N("M18 45H90"), N("M37 15V30M71 15V30"), dot(37, 59, 4.8), dot(54, 59, 4.8), dot(37, 75, 4.8), D(rr(63, 58, 17, 22, 6))]),
    clock=("#6A24FF", "#7DFFD0", [N(disc(66, 66, 51)), N("M66 42V68L42 82"), N("M66 15V24M15 66H24M30 30L36 36", 8)]),
    music=("#FF86DA", "#6A00B0", [N("M40 92V26C40 22 42 20 46 19L94 8"), N("M40 44L94 32"), N("M94 -6V74"), S(disc(26, 90, 14)), S(disc(80, 74, 14))]),
    weather=("#35CBFF", "#0A2BB5", [N(disc(72, 38, 17)), N("M72 -4V7M94 16L106 4M103 38H114M50 16L38 4M94 60L108 74"), S("M-10 96V64C-6 60 0 58 8 58C10 44 22 36 35 36C50 36 61 46 63 60C76 60 86 68 86 79C86 90 78 96 68 96Z")]),
    settings=("#1C1A66", "#FF7F57", [S("COG1"), N(disc(63, 63, 17))]),
    store=("#C9F53A", "#0D6240", [N("M20 48V114M88 48V114"), N("M36 114V76C36 72 38 70 42 70H54C58 70 60 72 60 76V114"), N("M72 72H78"), S("M26 14H82L97 40C97 49 91 55 83 55C76 55 71 51 68.5 46C66 51 61 55 54 55S42 51 39.5 46C37 51 32 55 25 55C17 55 11 49 11 40Z"), N("M39.5 46L42 15M68.5 46L66 15")]),
    health=("#FFB6CB", "#E3002F", [S("M54 94C30 78 14 62 14 42C14 28 24 18 36 18C44 18 50 22 54 30C58 22 64 18 72 18C84 18 94 28 94 42C94 62 78 78 54 94Z"), ("cut", "M-6 58H34L45 40L57 72L65 58H114", 23), N("M-6 58H34L45 40L57 72L65 58H114")]),
    food=("#FF9E1B", "#7C1200", [N("M112 2L58 50M114 22L76 50"), N("M22 14C14 22 30 30 22 38M44 8C36 16 52 26 44 36"), S("M8 53H100C100 74 90 87 74 92V114H34V92C18 87 8 74 8 53Z"), N("M26 69C30 75 34 78 40 80")]),
    home=("#00A868", "#FFF38A", [N("M81 18V31", 13), S("M22 50V82C22 88 26 91 31 91H77C82 91 86 88 86 82V50"), N("M10 55L48 20C52 17 56 17 60 20L98 55"), N("M44 91V72C44 66 48 62 54 62S64 66 64 72V91"), N("M-6 91H114")]),
    pets=("#BE93FF", "#36096B", [S("M-6 116V56L10 24C12 12 20 10 27 17L40 30C50 27 60 27 70 30L83 17C90 10 96 12 100 24L116 56V116Z"), D(rr(28, 50, 11, 17, 5.5)), D(rr(71, 50, 11, 17, 5.5)), D("M47 74H63C66 74 67 77 65 79L58 86C56 88 54 88 52 86L45 79C43 77 44 74 47 74Z"), N("M55 84V90C55 100 40 102 36 94M55 90C55 100 70 102 74 94", 7), N("M-4 70L24 76M-4 90L24 86M112 70L84 76M112 90L84 86", 6)]))


def gear(x, y, out, into, n, turn=0):
    """A wheel with n fat round teeth."""
    p = []
    for k in range(180):
        a = 2 * math.pi * k / 180; r = (out + into) / 2 + (out - into) / 2 * math.tanh(2.6 * math.cos(n * a)) / math.tanh(2.6); a += math.radians(turn); p.append(f"{x+r*math.sin(a):.1f} {y-r*math.cos(a):.1f}")
    return "M" + "L".join(p) + "Z"


GEARS = {"COG1": gear(63, 63, 54, 40, 8, 11)}


def lay(out, l, n, put=lambda x: x):
    """Gives [out] = how much of the line's color is on each dot."""
    m = lambda q: mask([put({**q, "clip": CARD}) if put is None else G([put(q)], clip=CARD)], n)
    for kind, d, w in l:
        if kind == "t":
            q = w; out = lay(out, d, n, lambda x, q=q: put(G([x], turn=q["turn"], at=q["at"], move=q["move"], size=q["size"]))); continue
        d = GEARS.get(d, d)
        if kind in "sh":
            out = out * (1 - m(F(d)))
        if kind == "cut":
            out = out * (1 - m(L(d, "a", w)))
        if kind in "sn":
            out = np.maximum(out, m(L(d, "a", w)))
        if kind == "d":
            out = np.maximum(out, m(F(d)))
    return out


def card(job, px, dark):
    n = 2 * px; ground, ink, l = CARDS[job]; t = lay(np.zeros((n, n), np.float32), l, n)[..., None]
    return done(hx(ground) * (1 - t) + hx(ink) * t, mask([F(CARD)], n), px)


STYLE = dict(name="Color Cards", halo=.95, has=tuple(CARDS), draw=card)
