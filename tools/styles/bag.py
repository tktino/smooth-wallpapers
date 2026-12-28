"""Adventure Bag: treasures as in a game. Heavy black outline on the outside, thin lines inside, flat steps of shade, light from the upper left, everything a little crooked."""
from pen import *
from PIL import Image
from drawing import fill, stroke, over, solid, moved, picture

INK = "#160F1C"
I = np.eye(3)
rgb = lambda h: np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)], np.float32) / 255
disc = lambda x, y, r: ring(x, y, r, False)
egg = lambda x, y, a, b: f"M{f(x-a)} {f(y)}a{f(a)} {f(b)} 0 1 1 {f(2*a)} 0a{f(a)} {f(b)} 0 1 1 {f(-2*a)} 0z"


def box(x, y, w, h, r=0):
    r = min(r, w / 2, h / 2); q = f"a{f(r)} {f(r)} 0 0 1 "
    return f"M{f(x+r)} {f(y)}h{f(w-2*r)}{q}{f(r)} {f(r)}v{f(h-2*r)}{q}{f(-r)} {f(r)}h{f(2*r-w)}{q}{f(-r)} {f(-r)}v{f(2*r-h)}{q}{f(r)} {f(-r)}z"


class Bag:
    """Things laid on each other. tilt turns the whole thing; the same soft bend goes through all parts, so they stay together."""
    def __init__(s, px, tilt=0, size=.92, bend=0, at=(54, 54)):
        s.move = (54, 54); s.px, s.k, s.tilt, s.size, s.bend, s.at = px, px / 108, math.radians(tilt), size, bend, at; s.all = np.zeros((px, px, 4), np.float32); s.last = None

    def points(s, d):
        out = []
        for p, closed in trace(d):
            q = np.array(p + p[:1] if closed else p, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
            t = np.unique(np.r_[l, np.arange(0, l[-1], 2)]); x, y = np.interp(t, l, q[:, 0]) - s.at[0], np.interp(t, l, q[:, 1]) - s.at[1]
            x, y = x + 1.1 * np.sin(y / 17 + s.bend), y + 1.1 * np.sin(x / 21 + 2 * s.bend + 1); c, n = math.cos(s.tilt), math.sin(s.tilt)
            q = np.c_[(c * x - n * y) * s.size + s.move[0], (n * x + c * y) * s.size + s.move[1]] * s.k
            out.append(([list(v) for v in q[:-1 if closed else None]], closed))
        return out

    def mask(s, d, wide=0):
        p = s.points(d); return stroke(p, wide * s.size * s.k, I, s.px) if wide else fill(p, I, s.px)

    def lay(s, m, c): s.all = over(s.all, solid(m, rgb(c)))

    def part(s, d, c, low=5, high=2.6, line=2, wide=0, deep=.30, lit=.42):
        """One part in flat steps: its color, a darker side to the lower right, a light rim to the upper left, a thin dark line around it."""
        m = s.mask(d, wide); a = rgb(c); dark = a * (1 - deep) * (1 - deep * np.array([.25, .55, 0])) + deep * np.array([.06, 0, .10]); z = s.k * s.size
        if line: s.lay(np.maximum(m, s.mask(d, wide + 2 * line) if wide else s.mask(d, 2 * line)), INK)
        s.all = over(s.all, solid(m, a))
        if low: s.all = over(s.all, solid(m * (1 - moved(m, -low * z, -low * z)), dark))
        if high: s.all = over(s.all, solid(m * (1 - moved(m, high * z * .8, high * z)), a + (1 - a) * lit))
        s.last = m; return s

    def mark(s, d, c, wide=0, on=None):
        """A flat spot or line that stays inside the last part."""
        s.lay(s.mask(d, wide) * (s.last if on is None else on), c); return s

    def line(s, d, wide=2, c=INK): return s.mark(d, c, wide)

    def gem(s, x, y, r, c, n=6):
        s.part(cog(x, y, r, r, n, .0, .999) if n < 0 else "M" + "L".join(f"{f(x + r * math.sin(t))} {f(y - r * math.cos(t))}" for t in (math.pi * 2 * (i + .5) / n for i in range(n))) + "Z", c, r * .42, r * .3, 1.8, lit=.6)
        return s.mark(box(x - r * .42, y - r * .42, r * .5, r * .34, 1), "#FFFFFF")

    def done(s):
        a = s.all[..., 3]; r = 3.7 * s.k; z = a.copy()
        for q in range(40):
            for w in (r, r / 2): z = np.maximum(z, moved(a, w * math.sin(q * math.pi / 20), w * math.cos(q * math.pi / 20)))
        return picture(over(solid(np.clip((z - .3) / .5, 0, 1), rgb(INK)), s.all))


GOLD, STEEL, WOOD, PAPER, RED, BLUE, GREEN = "#F5B82E", "#A9B7C9", "#A8652F", "#F7DFAA", "#E23B3B", "#35A7E8", "#5DBB46"


def phone(s):
    s.part(box(30, 28, 10, 22, 2), "#B87414", 3).part(box(68, 28, 10, 22, 2), "#B87414", 3)
    s.part("M36 42H72C82 42 88 54 94 74C97 84 98 88 98 96C98 100 96 102 92 102H16C12 102 10 100 10 96C10 88 11 84 14 74C20 54 26 42 36 42Z", RED, 7, 3)
    s.part(box(6, 93, 96, 11, 5), GOLD, 4)
    s.part("M3 30C3 14 24 6 54 6S105 14 105 30V38C105 43 102 45 98 45H82C78 45 76 43 75 39L74 32C62 28 46 28 34 32L33 39C32 43 30 45 26 45H10C6 45 3 43 3 38Z", RED, 5, 3)
    s.part(box(1, 36, 34, 11, 4), GOLD, 4).part(box(73, 36, 34, 11, 4), GOLD, 4)
    s.part(disc(54, 70, 21), GOLD, 4)
    for i in range(9): t = math.radians(i * 36 - 150); s.mark(disc(54 + 14.6 * math.sin(t), 70 - 14.6 * math.cos(t), 3.1), "#5B1226")
    s.part(disc(54, 70, 8), "#FFF0D0", 0, 0, 1.6); s.gem(54, 70, 4.6, BLUE)


def messages(s):
    s.part("M20 10H88C98 10 104 17 104 26V64C104 74 98 80 88 80H56L30 102V80H20C10 80 4 74 4 64V26C4 17 10 10 20 10Z", GOLD, 5)
    s.part("M24 18H84C92 18 96 22 96 30V60C96 68 92 72 84 72H24C16 72 12 68 12 60V30C12 22 16 18 24 18Z", "#1FA9B8", -4, 0, 1.6)
    s.mark("M18 32C18 26 21 24 26 24H50", "#9BEBEA", 3.4)
    for x, c in ((30, RED), (54, "#FFD23F"), (78, "#7AD14B")): s.gem(x, 47, 10, c)


def mail(s):
    s.part(box(5, 24, 98, 66, 5), "#EFCB86", 5).line("M6 88L42 54M102 88L66 54", 2.2, "#9A6428")
    s.part("M6 22H102L60 62C56 66 52 66 48 62Z", PAPER, 4)
    s.part("M42 62L36 100L48 93L56 101L58 66ZM66 62L74 98L62 93L54 101L52 66Z", "#B3202E", 3, 0)
    s.part(petals(54, 60, 15.5, 1.3, 9), RED, 5); s.line(disc(54, 60, 9.5), 1.8, "#8C1524").mark("M54 53L56.4 57.8L61.6 58.4L57.8 62L58.8 67L54 64.6L49.2 67L50.2 62L46.4 58.4L51.6 57.8Z", "#FFB59A")


def camera(s):
    s.part(box(76, 14, 18, 14, 4), RED, 3).part("M34 28L40 10H68L74 28Z", GOLD, 4)
    s.part(box(4, 24, 100, 70, 9), WOOD, 6); s.mark(box(4, 24, 100, 17), GOLD).mark("M10 28.6H98", "#FFE7A0", 3).line("M4 41H104", 2)
    s.part(box(12, 28, 17, 10, 3), "#BFEFFF", 2.4, 0, 1.6)
    for x, y in ((14, 84), (94, 84), (14, 51), (94, 51)): s.part(disc(x, y, 3), GOLD, 1.4, 0, 1)
    s.part(disc(54, 61, 28), GOLD, 5).part(disc(54, 61, 20), "#3A3560", 0, 0, 1.6).part(disc(54, 61, 15.5), BLUE, 5, 0, 0)
    s.mark(egg(48, 54, 6, 4.4), "#FFFFFF").mark(disc(61, 68, 2.6), "#C6F1FF")


def photos(s):
    s.part(box(4, 10, 100, 88, 6), GOLD, 5, 3); s.part(box(17, 23, 74, 62, 2), "#74CDF6", 0, 0)
    s.mark(disc(38, 40, 10), "#FFE45C").mark("M10 88L36 56L48 68L66 42L98 80V90Z", "#7A5BC9").mark("M66 42L98 80V90H72L62 62Z", "#5A3FA6").mark("M66 42L56 56L62 60L67 54L72 60L77 55Z", "#FFFFFF")
    s.mark("M10 78C30 66 46 70 58 77S84 82 98 72V92H10Z", GREEN).mark("M10 84C34 76 60 88 98 80V92H10Z", "#3E9A3C").line("M17 24H91", 3, "#3F8CC4")
    for x, y, c in ((11, 17, RED), (97, 17, BLUE), (11, 91, BLUE), (97, 91, RED)): s.gem(x, y, 7, c, 4)


def maps(s):
    s.part("M14 20C32 14 42 24 56 20S82 16 94 21V87C80 93 70 84 54 89S28 92 14 87Z", PAPER, 0, 0)
    s.mark("M14 60C26 56 34 66 30 76S36 92 40 94H10Z", "#6CC3E8").mark("M60 16C62 30 78 30 82 38S92 44 96 42V12Z", "#8CC95A").line("M14 60C26 56 34 66 30 76S36 92 40 94", 2, "#3D83AE").line("M60 16C62 30 78 30 82 38S92 44 96 42", 2, "#4F8A35")
    s.line("M34 34L36 34.4M42 38L44 40M47 47L47 50M46 57L48 60M54 64L57 64", 4.2, "#8A4A22"); s.mark("M30 24L38 34L22 34Z", "#A8652F").mark("M66 58L78 74M78 58L66 74", "#7E1420", 8.4).mark("M66 57L78 73M78 57L66 73", RED, 5.6)
    for x in (5, 87): s.part(box(x, 10, 17, 88, 8), "#E9BE74", 5, 3).line(f"M{x+4} 21H{x+13}M{x+4} 87H{x+13}", 2, "#9A6428")


def calendar(s):
    s.part("M10 20H98V84L80 101H10Z", PAPER, 0, 0).part("M98 82L79 101V86C79 83 80 82 83 82Z", "#E0B568", 3, 0)
    s.part(box(5, 14, 98, 27, 6), RED, 5)
    for x in (30, 78): s.part(disc(x, 28, 6), "#5B1226", 0, 0, 0).part(box(x - 5, 3, 10, 27, 5), STEEL, 3)
    for i in range(11):
        x, y = 19 + i % 4 * 19, 49 + i // 4 * 17
        s.part(box(x, y, 12, 11, 2.5), "#2F9E9A" if i == 6 else "#D59A55", 2.4 if i == 6 else 0, 0, 1.5 if i == 6 else 0)
    s.part("M63 53L67.5 63L78 64L70 71.5L72.4 82L63 76.6L53.6 82L56 71.5L48 64L58.5 63Z", "#FFD23F", 4, 2, 2)


def clock(s):
    s.part(disc(54, 13, 9), GOLD, 2, 1.4, wide=6).part(box(44, 17, 20, 13, 4), "#E09A22", 3)
    s.part(disc(54, 64, 41), GOLD, 7, 4).part(disc(54, 64, 30), "#FFF3D2", -4, 0)
    s.line(rays(54, 64, 24, 26, 12), 2.8, "#8A4A22").line(rays(54, 64, 21, 26, 4), 4.2, "#8A4A22")
    s.part("M50 66V45L54 38L58 45V66Z", BLUE, 2, 0, 1.4).part("M52 60L73 70L76 77L68 76L50 68Z", RED, 2, 0, 1.4).part(disc(54, 64, 5.4), GOLD, 2, 1.4, 1.6)


def music(s):
    for x, y in ((38, 5), (38, 17), (70, 5), (70, 17)): s.part(box(x - 5, y - 4, 10, 8, 4), PAPER, 2.4, 0)
    s.part(box(43, -4, 22, 30, 5), "#7A3E22", 4).part(box(47, 20, 14, 42), "#C98340", 3)
    s.line("M47 28H61M47 36H61M47 44H61", 2, "#FFE7A0")
    s.part("M54 44C68 44 74 52 82 64C95 84 82 109 54 109S13 84 26 64C34 52 40 44 54 44Z", "#EE8B2D", 8, 3.4)
    s.line("M54 49C65 49 70 56 78 67C88 84 77 104 54 104S20 84 30 67C38 56 43 49 54 49Z", 1.8, "#9A4A16").part(disc(54, 73, 11.5), "#4A2018", 0, 0, 0); s.line(disc(54, 73, 12.6), 3, GOLD)
    s.mark(box(40, 92, 28, 6.5, 2), "#5A2A18"); s.lay(s.mask("M50 0V94M54 0V94M58 0V94", 1.5), "#FFF3D2")


def weather(s):
    s.part(cog(66, 42, 40, 27, 10, .0, .9, 8), "#FF9A2B", 4, 2).part(disc(66, 42, 23), "#FFD93B", 6, 3)
    for x, y in ((26, 88), (48, 93), (70, 88)): s.part(f"M{x} {y-12}C{x+4} {y-5} {x+7.5} {y} {x+7.5} {y+4.5}A7.5 7.5 0 0 1 {x-7.5} {y+4.5}C{x-7.5} {y} {x-4} {y-5} {x} {y-12}Z", BLUE, 3.4, 1.6, lit=.7)
    s.part("M25 82C12 82 3 74 3 63S12 45 23 45C26 33 37 26 49 26S71 34 73 47C86 45 96 53 96 64S88 82 77 82Z", "#EDF5FF", 8, 0, deep=.22).mark("M16 58C18 53 22 51 27 51C30 41 38 34 48 33", "#FFFFFF", 5)


def settings(s):
    s.part(cog(44, 44, 42, 31, 8, .46, .66, 10) + ring(44, 44, 13), STEEL, 6, 3); s.line(disc(44, 44, 23.5), 2.4, "#5F6E88").part(disc(44, 44, 17) + ring(44, 44, 8), "#5C6C8C", 3, 2)
    s.part(cog(80, 80, 25.5, 18, 7, .46, .68, 4) + ring(80, 80, 6.5), GOLD, 4, 2.4); s.line(disc(80, 80, 11.5), 1.8, "#A86512")


def store(s):
    s.part(box(18, 36, 72, 36), "#5A3040", 0, 0)
    s.part(box(12, 34, 9, 66, 2), WOOD, 3).part(box(87, 34, 9, 66, 2), WOOD, 3)
    s.part("M36 48H44V54L49 60V72H31V60L36 54Z", "#B66BE8", 3.6, 2, 1.8).part(box(34.5, 44, 11, 6, 2), PAPER, 0, 0, 1.6)
    for x, y, c in ((60, 66, RED), (74, 66, "#8CC95A"), (67, 56, "#FF9A2B")): s.part(disc(x, y, 7.5), c, 3, 2, 1.8, lit=.6)
    s.part(box(4, 68, 100, 33, 4), "#C98340", 5).line("M4 79.5H104M34 80V101M74 80V101", 2.2, "#7A3E22").mark("M8 72H100", "#F0B871", 2.4)
    for i in range(5):
        a, b, x, y = 16 + i * 15.2, 31.2 + i * 15.2, 2 + i * 20.8, 22.8 + i * 20.8
        s.part(f"M{f(a)} 7H{f(b)}L{f(y)} 34V38A10.4 10.4 0 0 1 {f(x)} 38V34Z", RED if i % 2 == 0 else "#FFF0D0", 3.4, 0)


def health(s):
    s.part(box(44, 3, 20, 14, 4), "#C98340", 3).part(box(41, 14, 26, 24, 3), "#CDEFF5", 4, 2).part(box(37, 12, 34, 8, 4), GOLD, 3)
    s.part("M54 106C26 88 3 72 3 50C3 35 15 26 28 26C40 26 49 31 54 39C59 31 68 26 80 26C93 26 105 35 105 50C105 72 82 88 54 106Z", "#CDEFF5", 5, 0)
    s.part("M54 97C32 83 11 68 11 50C22 44 34 54 48 51S80 42 97 50C97 68 76 83 54 97Z", RED, 7, 0, 1.4).mark("M11 50C22 44 34 54 48 51S80 42 97 50V55C80 48 62 56 48 57S22 50 11 55Z", "#FF8C7A")
    s.mark(disc(38, 68, 4.4), "#FFB3A2").mark(disc(52, 78, 3), "#FFB3A2").mark(disc(66, 66, 5), "#FF8C7A"); s.lay(s.mask("M12 46C13 39 19 34 26 33", 4.6), "#FFFFFF")


def food(s):
    s.part("M-6 45C-10 34 4 28 10 37C12 41 12 44 14 47H92C94 44 94 42 96 38C102 30 114 36 110 45C109 49 108 51 106 54C108 57 109 59 110 63C114 72 102 78 96 70C94 66 94 64 92 61H14C12 64 12 67 10 71C4 80 -10 74 -6 63C-5 59 -4 57 -2 54C-4 51 -5 49 -6 45Z", "#FFF0D0", 4, 0)
    s.part("M16 56C16 30 34 16 56 16C74 16 84 24 88 36V72C84 84 74 94 56 94C34 94 16 82 16 56Z", "#C9562A", 9, 4)
    s.mark("M34 31C28 36 25 43 24 50M44 25L47 23.6", "#FFC08A", 5.4).mark("M44 82C52 86 62 84 68 78M38 66C44 70 52 70 58 65", "#7E2A1E", 3)
    s.part(egg(83, 54, 13, 24), "#F6A07C", 0, 0).line(egg(83, 54, 9, 18), 2.4, "#FFD0B0").part("M83 47H94V61H83A3.6 7 0 0 1 83 47Z", "#FFF0D0", 3, 0)


def home(s):
    s.part(box(74, 10, 16, 34, 2), STEEL, 4).line("M74 20H90M82 10V20M78 20V30", 1.8, "#5F6E88")
    s.part("M16 44H92V99H16Z", PAPER, 5, 0).mark("M16 90H92V99H16Z", "#A9B7C9").line("M16 90H92", 2)
    s.part("M54 5C70 24 86 40 106 54C104 60 101 63 97 65L54 28L11 65C7 63 4 60 2 54C22 40 38 24 54 5Z", RED, 5, 3)
    s.part("M54 28L78 49H30Z", "#C98340", 0, 0, 1.8)
    s.part("M42 99V72A12.5 12.5 0 0 1 67 72V99Z", WOOD, 4, 2).line("M50 60V99M58.6 60V99", 1.8, "#6A3418").part(disc(62, 82, 2.6), GOLD, 0, 0, 1)
    for x in (28, 81): s.part(disc(x, 70, 7), "#FFE45C", 2.4, 0, 2.2).line(f"M{x} 62V78M{x-8} 70H{x+8}", 1.8, "#6A3418")
    s.part("M2 101C2 92 10 90 14 94C18 88 27 91 27 101Z", GREEN, 3, 2).part("M82 101C82 91 91 88 95 94C101 90 107 94 106 101Z", GREEN, 3, 2)


def pets(s):
    s.part("M20 88C34 98 74 98 88 88V97C74 107 34 107 20 97Z", RED, 3, 1.6)
    s.part("M12 44C8 28 9 14 13 6C24 9 33 16 39 23C49 20 59 20 69 23C75 16 84 9 95 6C99 14 100 28 96 44C102 56 101 68 95 77C87 89 72 94 54 94S21 89 13 77C7 68 6 56 12 44Z", "#B8906A", 7, 3)
    s.mark("M17 14C24 17 29 21 33 27L18 37C15 28 15 20 17 14ZM91 14C84 17 79 21 75 27L90 37C93 28 93 20 91 14Z", "#F2A79A")
    s.mark("M54 60C48 46 50 40 54 36C58 40 60 46 54 60ZM54 56C66 56 82 66 84 78C80 98 28 98 24 78C26 66 42 56 54 56Z", "#FFF8EC").mark("M46 18L49 36M62 18L59 36M54 18V32M8 58L22 62M8 69L22 69M100 58L86 62M100 69L86 69", "#5E4030", 4.4)
    for x in (33, 75): s.part(egg(x, 53, 8.6, 9.6), "#9BD94A", 0, 0, 2.2).mark(egg(x, 53, 3.6, 8), INK).mark(disc(x - 2.8, 49, 2.4), "#FFFFFF")
    s.lay(s.mask("M54 72C54 80 46 82 42 78M54 72C54 80 62 82 66 78", 2.4), INK); s.part("M48 66H60C61 70 57 73 54 74C51 73 47 70 48 66Z", "#F07F86", 0, 0, 1.6)
    s.part(disc(54, 99, 7.6), GOLD, 3, 2); s.line("M54 99V106", 2.2)

VIOLET, TEAL, PINK, DEEP, LEATHER = "#9A5BDC", "#1FA9B8", "#F28BB0", "#5B1226", "#B5713A"


def video(s):
    s.part(box(6, 38, 96, 64, 6), "#4A4E78", 5).part(box(14, 58, 80, 36, 3), "#2E3056", 0, 0, 1.6)
    s.part("M44 62L72 76L44 90Z", GOLD, 3.4, 2, 1.8)
    s.part("M6 40H102V54H6Z", PAPER, 0, 0); [s.mark(f"M{x} 40H{x+12}L{x+4} 54H{x-8}Z", "#3A2E50") for x in (18, 42, 66, 90)]
    s.part("M4 26L98 4L102 18L8 40Z", PAPER, 0, 0); [s.mark(f"M{x} {30-x*.234:.1f}L{x+12} {27.2-x*.234:.1f}L{x+20} {39.5-x*.234:.1f}L{x+8} {42.3-x*.234:.1f}Z", "#3A2E50") for x in (10, 34, 58, 82)]
    s.part(disc(12, 38, 5), GOLD, 2, 1.4)


def browser(s):
    s.part("M30 98H78C82 98 84 100 84 106H24C24 100 26 98 30 98Z", WOOD, 3).part(box(49, 84, 10, 16), GOLD, 3)
    s.part("M84 12C108 34 104 74 74 88", GOLD, 2, 1.4, wide=6).part(disc(52, 46, 37), "#3FA9EC", 8, 4)
    s.mark("M22 22C34 12 46 16 48 24S38 32 40 40S32 52 26 46S12 40 12 36Z", GREEN).mark("M60 34C68 28 80 30 92 38V62C80 72 72 66 72 58S56 44 60 34Z", GREEN).mark("M34 60C44 56 52 64 48 72S42 84 34 80S28 64 34 60Z", GREEN)
    s.mark("M60 34C68 28 80 30 92 38", "#A6E26E", 2.6).mark("M22 28C30 18 40 14 50 13", "#D6F2FF", 4)
    s.part(disc(84, 12, 5), RED, 2, 1.6).part(disc(72, 89, 4.4), RED, 2, 1.4)


def files(s):
    s.part("M8 22C8 18 10 16 14 16H40L50 26H94C98 26 100 28 100 32V96H8Z", "#1F6FA8", 4)
    s.part("M22 10L88 14L86 60H20Z", PAPER, 3, 0).line("M32 22L76 24M32 32L70 34", 2.6, "#B98A4A").part("M34 24L98 20L98 66H36Z", "#FFF6DC", 3, 0).line("M46 34L86 32M46 43L80 41", 2.6, "#B98A4A")
    s.part("M2 46C2 42 4 40 8 40H100C104 40 106 42 106 46L100 96C99 100 97 102 93 102H15C11 102 9 100 8 96Z", BLUE, 6)
    s.line("M9 50C10 47 11 47 13 47H95C97 47 98 47 99 50L94 92C93 95 93 95 90 95H18C15 95 15 95 14 92Z", 1.8, "#C6ECFF")
    s.part("M46 38H62V66H46Z", "#7A3E22", 3, 0).part(box(42, 58, 24, 18, 4), GOLD, 3.4); s.gem(54, 67, 5.4, RED, 4)


def notes(s):
    s.part("M12 18C30 12 50 22 74 14V86C50 94 30 84 12 90Z", PAPER, 5, 0).line("M22 32C34 29 48 36 62 31M22 45C34 42 46 49 56 45M22 58C32 55 42 61 50 58", 3, "#A0743A")
    s.part("M60 82C58 62 68 26 104 2C108 28 94 62 70 78Z", "#3FA9EC", 6, 3).line("M100 8C82 28 70 52 60 90", 2.2, "#F4FAFF").line("M98 34L88 32M90 50L78 48M84 14L86 24M72 30L76 40", 2.4)
    s.part("M50 84C50 80 52 78 56 78H72C76 78 78 80 78 84L84 98C85 104 82 106 78 106H50C46 106 43 104 44 98Z", "#5C6C8C", 4).part(box(50, 74, 28, 8, 3), GOLD, 2.4)
    s.lay(s.mask("M62 80L66 66", 3), "#FFF3D2")


def calculator(s):
    for y in (24, 45, 66, 87): s.part(f"M12 {y}H96", STEEL, 1.4, 0, 1.6, wide=2.6)
    for y, row in ((24, ((20, RED), (32, RED), (44, RED), (76, RED), (88, RED))), (45, ((20, GOLD), (52, GOLD), (64, GOLD), (76, GOLD), (88, GOLD))), (66, ((20, GREEN), (32, GREEN), (44, GREEN), (56, GREEN), (88, GREEN))), (87, ((20, BLUE), (32, BLUE), (64, BLUE), (76, BLUE), (88, BLUE)))):
        for x, c in row: s.part(egg(x, y, 6.2, 8.4), c, 3, 2, 1.8, lit=.6)
    for x in (2, 94): s.part(box(x, 4, 12, 102, 4), WOOD, 4)
    s.part(box(0, 2, 108, 12, 4), LEATHER, 4).part(box(0, 96, 108, 12, 4), LEATHER, 4)
    for x, y in ((8, 8), (100, 8), (8, 102), (100, 102)): s.part(disc(x, y, 2.6), GOLD, 1, 0, 1)


def games(s):
    s.part("M54 34C54 20 66 20 66 8", "#4A4E78", 1.6, 1, wide=5)
    s.part("M26 28H82C98 28 104 44 106 66C108 86 100 98 90 96C80 94 77 84 70 76H38C31 84 28 94 18 96C8 98 0 86 2 66C4 44 10 28 26 28Z", VIOLET, 7, 3.4)
    s.part("M24 38H34V47H43V57H34V66H24V57H15V47H24Z", PAPER, 2.6, 1.6, 1.8)
    for x, y, c in ((79, 40, RED), (91, 52, "#FFD23F"), (79, 64, BLUE), (67, 52, GREEN)): s.gem(x, y, 6.4, c)
    s.part(box(48, 38, 12, 6, 3), GOLD, 1.6, 0, 1.6)


def contacts(s):
    for y, c in ((18, RED), (42, "#FFD23F"), (66, BLUE)): s.part(box(86, y, 18, 18, 4), c, 3)
    s.part(box(18, 6, 76, 96, 4), PAPER, 4, 0).part(box(10, 4, 78, 100, 7), "#2F9E6A", 6).mark("M10 0H24V108H10Z", "#1F7550").line("M24 4V104", 1.8)
    s.part(egg(57, 50, 25, 30), GOLD, 4, 2.6).part(egg(57, 50, 19, 24), "#FFF0D0", 0, 0, 1.6)
    s.mark("M36 80C36 62 44 58 57 58S78 62 78 80Z", RED).mark(disc(57, 45, 9.5), "#C98340").mark("M47 44C46 32 68 32 67 44C62 40 54 40 47 44Z", "#5A2A18")


def wallet(s):
    for x, y in ((34, 22), (74, 20), (54, 12)): s.part(disc(x, y, 14), GOLD, 4, 2.4).line(disc(x, y, 9), 1.6, "#A86512")
    s.part("M28 30C40 36 68 36 80 30L88 40C104 54 108 72 104 86C100 100 86 106 54 106S8 100 4 86C0 72 4 54 20 40Z", LEATHER, 9, 4)
    s.part("M24 32C40 40 68 40 84 32L88 42C68 50 40 50 20 42Z", "#7A3E22", 3, 0).part("M70 44C78 52 78 62 74 70M74 44C84 50 88 58 88 64", RED, 1.4, 0, 1.8, wide=4)
    s.part(disc(48, 74, 17), GOLD, 4, 2.4).line("M48 62L51.6 70L60 71L54 77L55.6 85.4L48 81.2L40.4 85.4L42 77L36 71L44.4 70Z", 2, "#A86512")


def bank(s):
    s.part(box(12, 44, 84, 46), "#5C6C8C", 0, 0)
    for x in (12, 34, 58, 80): s.part(box(x, 44, 16, 46, 2), "#E6EBF2", 5, 0).line(f"M{x+5} 50V84", 1.8, STEEL)
    s.part(box(6, 86, 96, 10, 2), "#CDD6E2", 3).part(box(0, 95, 108, 11, 2), STEEL, 4)
    s.part("M54 2L108 34V46H0V34Z", "#E6EBF2", 5, 0).line("M4 37H104", 2, "#5F6E88").part(disc(54, 25, 9.5), GOLD, 3, 2, 1.8).line("M54 20V30", 2.6, "#A86512")


def shopping(s):
    s.part("M16 48C18 -8 90 -8 92 48", LEATHER, 2, 1.6, wide=8)
    s.part("M26 50C18 30 24 14 32 12C42 14 44 34 40 50Z", "#E8A04A", 4, 2.6).line("M27 24L35 28M25 34L37 38", 2.4, "#8A4A22")
    s.part(disc(56, 38, 13), RED, 4, 3).part("M56 26C56 20 60 17 66 17C66 23 62 26 56 26Z", GREEN, 1.6, 0, 1.6).part(disc(77, 40, 12), "#8CC95A", 4, 3)
    s.part("M10 54H98L88 100C87 104 85 106 81 106H27C23 106 21 104 20 100Z", "#D99A4E", 5, 0)
    for y in (68, 81, 94): s.line(f"M8 {y}H100", 2, "#8A4A22")
    s.line("M28 56L34 106M45 56L47 106M63 56L61 106M80 56L74 106", 2, "#8A4A22").part(box(4, 45, 100, 13, 6), LEATHER, 4)


def flights(s):
    s.part("M42 90L28 98V106L54 101L80 106V98L66 90Z", GOLD, 3)
    s.part("M42 34L2 52C0 53 0 55 0 58V68L42 64ZM66 34L106 52C108 53 108 55 108 58V68L66 64Z", RED, 5, 3)
    s.mark("M12 40H22V72H12ZM86 40H96V72H86Z", "#FFF0D0").part("M54 8C64 8 69 20 69 36C69 62 64 84 59 98H49C44 84 39 62 39 36C39 20 44 8 54 8Z", "#FFF0D0", 6, 3)
    s.part("M45 36C45 26 63 26 63 36L61 50H47Z", BLUE, 3, 2, 1.8).mark("M49 42L51 32", "#FFFFFF", 2.6).line("M54 60V88", 2.2, "#C98340")
    s.part(egg(54, 8, 26, 4), WOOD, 1.8, 1.2).part(disc(54, 8, 6), GOLD, 2.4, 1.6)


def travel(s):
    s.part("M40 12C40 0 68 0 68 12", LEATHER, 1.4, 1, wide=6).part(box(8, 10, 92, 22, 11), BLUE, 5, 3)
    for x in (30, 72): s.part(box(x, 8, 7, 26, 2), LEATHER, 2, 0, 1.8)
    s.part(disc(14, 21, 7), "#7CCBF2", 0, 0, 1.6).line(disc(14, 21, 3.4), 1.8, "#1F6FA8")
    s.part(box(2, 62, 18, 34, 7), "#6D9A44", 4).part(box(88, 62, 18, 34, 7), "#6D9A44", 4)
    s.part("M26 28H82C92 28 96 38 96 50V94C96 102 92 106 84 106H24C16 106 12 102 12 94V50C12 38 16 28 26 28Z", "#7FB04F", 7, 3)
    s.part("M22 30H86C94 36 95 48 92 60H16C13 48 14 36 22 30Z", "#94C45F", 4, 2.6).part(box(26, 70, 56, 28, 6), "#94C45F", 4, 2.6)
    for x in (32, 69): s.part(box(x, 44, 8, 34, 2), LEATHER, 2, 0, 1.8).part(box(x - 2, 62, 12, 9, 2), GOLD, 2, 0, 1.6)


def car(s):
    s.part(box(66, 14, 22, 8, 3), LEATHER, 3).part("M30 44L42 20C43 18 45 17 48 17H78C81 17 83 18 84 21L92 44Z", RED, 4, 3)
    s.part("M38 43L47 25H60V43ZM65 25H77L84 43H65Z", "#BFEFFF", 3, 0, 1.8).mark("M46 40L54 27", "#FFFFFF", 3)
    s.part("M8 44C14 40 24 40 32 40H94C102 40 106 48 106 58V80H2V58C2 50 4 47 8 44Z", RED, 6, 3).line("M62 42V76", 1.8, "#8C1524").part(box(66, 52, 10, 4, 2), GOLD, 1, 0, 1.4)
    s.part(box(0, 72, 108, 11, 5), STEEL, 3).part(disc(8, 58, 6), "#FFE45C", 2, 1.6)
    for x in (28, 82): s.part(disc(x, 82, 16), "#3A3560", 4, 2.6).part(disc(x, 82, 8), GOLD, 3, 2, 1.8)


def train(s):
    s.part("M22 14C10 12 8 0 20 0C24 -6 38 -4 38 4C46 4 46 14 38 14Z", "#EDF5FF", 3, 0)
    s.part("M22 40L18 22H40L36 40Z", "#4A4E78", 3, 2).part(box(15, 16, 28, 8, 3), GOLD, 2.6)
    s.part(box(12, 38, 62, 36, 8), "#2F9E6A", 6, 3).part(box(46, 28, 14, 12, 5), GOLD, 3)
    s.part(box(62, 18, 38, 62, 3), RED, 5, 2).part(box(70, 28, 22, 20, 3), "#FFE9A0", 3, 0, 1.8).part(box(56, 10, 50, 11, 4), "#4A4E78", 3)
    s.part(box(24, 36, 7, 40), GOLD, 0, 0, 1.6).part(box(44, 36, 7, 40), GOLD, 0, 0, 1.6).part(disc(12, 54, 6.4), "#FFE45C", 2, 1.6)
    s.part("M10 74H102V84H16L0 98V88Z", "#5C6C8C", 3, 2)
    for x, r in ((26, 11), (52, 11), (84, 16)): s.part(disc(x, 102 - r, r), RED, 3, 2).part(disc(x, 102 - r, r * .42), GOLD, 1.6, 0, 1.6)
    s.part("M26 91H84", STEEL, 1.2, 0, 1.6, wide=4)


def fitness(s):
    s.part(box(24, 46, 60, 16, 4), STEEL, 4).line("M40 46V62M47 46V62M54 46V62M61 46V62M68 46V62", 1.8, "#5F6E88")
    s.part(box(0, 42, 12, 24, 4), GOLD, 3).part(box(96, 42, 12, 24, 4), GOLD, 3)
    for x in (8, 84): s.part(box(x, 24, 16, 60, 6), "#4A4E78", 5, 3)
    for x in (22, 70): s.part(box(x, 12, 16, 84, 6), RED, 5, 3)
    s.mark("M72 20V38", "#FFB59A", 3)


def news(s):
    s.part("M84 28H100C104 28 106 30 106 34V90C106 100 88 100 88 90Z", "#D9C9A8", 3, 0)
    s.part("M6 10H88C91 10 92 12 92 14V90C92 96 94 99 98 100H14C6 100 2 96 2 88V14C2 12 4 10 6 10Z", "#FBF3E0", 5, 0)
    s.mark(box(12, 20, 70, 14, 2), "#3A2E50").line("M19 27H27M33 27H47M53 27H62M68 27H75", 4, "#FBF3E0")
    s.line("M54 45H82M54 54H82M54 63H76M12 79H82M12 88H66", 3, "#8D8297")
    s.part(box(12, 42, 34, 28, 2), "#8FD4F5", 0, 0, 1.8).mark("M10 72L24 52L34 62L40 56L50 72Z", "#6D9A44").mark(disc(38, 50, 4), "#FFE45C")
    s.part(disc(80, 84, 9), RED, 3, 2, 1.8)


def books(s):
    s.part("M12 74H98V104H12C2 104 2 74 12 74Z", BLUE, 4, 2.6).part("M20 81H102V97H20C14 97 14 81 20 81Z", PAPER, 0, 0, 1.8).line("M24 86H100M24 92H100", 1.6, "#C9A25E")
    s.part("M22 42H106V74H22C12 74 12 42 22 42Z", RED, 4, 2.6).part("M30 49H108V67H30C24 67 24 49 30 49Z", PAPER, 0, 0, 1.8).line("M34 55H106M34 61H106", 1.6, "#C9A25E")
    s.part("M12 8H90V42H12C0 42 0 8 12 8Z", VIOLET, 4, 2.6).part("M20 16H94V34H20C14 34 14 16 20 16Z", PAPER, 0, 0, 1.8).line("M24 22H92M24 28H92", 1.6, "#C9A25E")
    s.part("M66 12H80V52L73 45L66 52Z", GOLD, 3, 1.6, 1.8)


def recorder(s):
    s.part(box(28, 98, 52, 9, 4), WOOD, 3).part(box(49, 78, 10, 22), GOLD, 3).part("M22 46C22 94 86 94 86 46", GOLD, 2, 1.6, wide=7)
    s.part("M54 2C68 2 76 12 76 24V52C76 66 68 74 54 74S32 66 32 52V24C32 12 40 2 54 2Z", STEEL, 6, 3.4)
    s.line("M36 18H72M34 27H74M34 36H74", 2.4, "#5F6E88").line("M44 6V44M54 4V44M64 6V44", 1.6, "#5F6E88").part(box(29, 42, 50, 11, 4), GOLD, 3); s.gem(54, 47.6, 5, RED, 4)


def podcasts(s):
    s.part("M16 62V50C16 -4 92 -4 92 50V62", LEATHER, 2.6, 2, wide=11).line("M16 60V50C16 -4 92 -4 92 50V60", 1.8, "#F0C48A")
    s.part("M20 90C24 104 38 106 50 102", STEEL, 1.4, 0, 1.8, wide=4).part(egg(56, 101, 9, 6.4), RED, 2.4, 1.6)
    for x, a in ((4, 24), (78, 74)): s.part(box(x, 48, 26, 44, 10), RED, 5, 3).part(box(a, 44, 12, 52, 6), "#4A4E78", 3, 1.6)
    s.part(disc(13, 70, 6.4), GOLD, 2.4, 1.6, 1.6).part(disc(95, 70, 6.4), GOLD, 2.4, 1.6, 1.6)


def radio(s):
    s.part("M30 98H42V106H30ZM68 98H80V106H68Z", "#7A3E22", 2, 0)
    s.part("M6 100V48C6 18 28 4 54 4S102 18 102 48V100Z", WOOD, 7, 3.4)
    s.part("M20 60V48C20 28 36 16 54 16S88 28 88 48V60Z", "#F0D9A0", 0, 0).line("M37 20V60M54 16V60M71 20V60", 5, "#7A3E22")
    s.part(box(20, 66, 68, 13, 3), "#FFE9A0", 0, 0, 1.8).line("M28 70V75M37 70V75M46 70V75M55 70V75M64 70V75M73 70V75", 1.8, "#8A4A22").line("M60 66V79", 2.8, RED)
    for x in (28, 80): s.part(disc(x, 90, 6.4), GOLD, 2.6, 1.8, 1.8)
    s.line("M44 90H64", 3, "#5A2A18")


def tv(s):
    s.part("M54 26L30 2M54 26L80 0", STEEL, 1.2, 0, 1.8, wide=4).part(disc(30, 2, 4.4), RED, 1.6, 1.2).part(disc(80, 0, 4.4), RED, 1.6, 1.2)
    s.part("M20 94L14 107H24L32 94ZM88 94L94 107H84L76 94Z", "#7A3E22", 2, 0).part(box(2, 22, 104, 76, 9), LEATHER, 6, 3.4)
    s.part("M16 32C32 29 54 29 72 32C75 48 75 70 72 88C54 91 32 91 16 88C13 70 13 48 16 32Z", TEAL, 0, 0, 2.2)
    s.mark("M10 74C24 60 34 78 48 68S66 66 78 72V96H10Z", GREEN).mark(disc(56, 46, 7), "#FFE45C").mark("M22 52C22 44 24 40 30 38", "#C9F6F4", 4)
    s.part(disc(89, 42, 7.4), GOLD, 2.8, 2, 1.8).line("M89 36V42", 2.2, "#A86512").part(disc(89, 62, 5.4), GOLD, 2, 1.6, 1.8).line("M83 76H96M83 83H96M83 90H96", 2.6, "#5A2A18")


def translate(s):
    s.part(box(48, 2, 12, 104, 3), WOOD, 4)
    s.part("M10 8H86L104 27L86 46H10Z", GOLD, 4, 2.6).part("M98 54H22L4 74L22 94H98Z", "#6CC3E8", 4, 2.6)
    s.lay(s.mask("M36 38L48 15L60 38M40.5 30.5H55.5", 5), "#5B1226")
    s.lay(s.mask("M62 59L64 63M46 67H80M75 67C72 77 61 85 47 89M51 67C54 77 65 85 80 89", 4.4), "#23305E")
    for x, y in ((16, 14), (16, 40), (92, 60), (92, 88)): s.part(disc(x, y, 2.4), STEEL, 1, 0, 1)
    s.part("M34 106C34 96 44 98 46 100C50 94 62 94 64 100C68 96 76 98 76 106Z", GREEN, 3, 2)


def school(s):
    s.part("M26 44V76C26 90 82 90 82 76V44Z", "#3E4A8C", 6, 0).part("M54 10L108 40L54 70L0 40Z", "#5468B8", 3.4, 2.6)
    s.part("M54 40L92 50V76", GOLD, 1, 0, 1.6, wide=4).part("M87 74H97L100 98H84Z", GOLD, 3, 1.6).part(egg(54, 39, 6, 4), GOLD, 1.6, 1.2, 1.8)
    s.part("M6 88L58 78C64 80 64 94 60 96L10 106C2 106 0 90 6 88Z", PAPER, 4, 2).part("M28 82L38 80L42 101L32 103Z", RED, 2.4, 0)


def drawing(s):
    s.part("M50 16C82 12 104 32 102 60C100 78 86 80 76 78C66 76 62 84 66 92C70 102 60 106 48 104C20 100 2 82 4 56C6 34 24 18 50 16Z", "#D99A4E", 6, 3.4)
    s.part(disc(30, 78, 7.4), "#5A3040", 0, 0, 1.8)
    for x, y, c in ((24, 52, RED), (36, 34, "#FFD23F"), (57, 28, GREEN), (78, 38, BLUE), (88, 58, VIOLET)): s.part(disc(x, y, 8.4), c, 3, 2.2, 1.6, lit=.6)
    s.part("M106 2L60 56L54 50L98 -4Z", WOOD, 2.6, 1.6).part("M62 58L53 66L43 57L52 47Z", STEEL, 2.6, 0).part("M54 66C48 76 38 78 28 80C32 72 33 62 44 56Z", RED, 3, 2)


def recipes(s):
    s.part("M70 74L100 104", "#7A3E22", 3, 2, wide=13).part("M66 68L78 80", GOLD, 2, 0, wide=13)
    s.part(disc(44, 44, 42), "#4A4E78", 7, 3.4).part(disc(44, 44, 33), "#343760", -4, 0, 1.8)
    s.part("M22 36C24 22 38 24 44 20C54 16 66 24 64 36C72 44 68 58 58 60C52 70 40 66 36 62C24 64 16 52 22 36Z", "#FFFBF0", 4, 0, 1.8)
    s.part(disc(45, 42, 11.5), "#FFC32E", 3.4, 2.4, 1.6, lit=.6).mark(disc(41, 38, 2.6), "#FFF6C8")
    s.part("M96 -2L102 40", LEATHER, 2.4, 1.6, wide=7).part("M88 40H108L106 74H92Z", STEEL, 3, 2).line("M95 46V68M101 46V68", 2.2, "#5F6E88")


def coffee(s):
    s.part("M80 48H90C110 48 110 82 90 82H78", TEAL, 2, 1.6, wide=9)
    s.part("M8 38H86V74C86 92 78 100 66 100H28C16 100 8 92 8 74Z", TEAL, 7, 3.4).mark("M4 66H90V77H4Z", "#FFF0D0").mark("M10 77L20 66L30 77L40 66L50 77L60 66L70 77L80 66L90 77Z", RED)
    s.part(egg(47, 38, 39, 10), "#FFF0D0", 0, 0).part(egg(47, 39, 32, 6.6), "#6B3A20", 0, 0, 1.6)
    s.part("M34 26C28 18 40 14 34 4M58 26C52 18 64 14 58 4", "#EDF5FF", 1.4, 0, 1.8, wide=5)
    s.part(egg(20, 102, 9.6, 6.4), "#8A4F28", 3, 1.6).line("M12 103C18 100 22 105 28 101", 1.8)


def tickets(s):
    s.part("M30 10L100 28L96 42C90 42 88 52 94 54L90 70L20 52Z", "#7CCBF2", 4, 2.6)
    s.part("M2 44H78C78 54 88 54 88 44H106V62C96 62 96 78 106 78V98H88C88 88 78 88 78 98H2V78C12 78 12 62 2 62Z", GOLD, 5, 2.6)
    s.line("M83 58V84", 2.6, "#A86512").part("M44 52L49.4 64.4L63 65.6L52.8 74.6L56 88L44 81L32 88L35.2 74.6L25 65.6L38.6 64.4Z", RED, 3, 2, 1.8)


def flashlight(s):
    s.part("M30 34C30 -8 78 -8 78 34", STEEL, 1.6, 1.2, wide=5)
    s.part("M34 28L42 14H66L74 28Z", RED, 4, 2.4).part("M30 34H78L86 84H22Z", "#FFF3B8", 0, 0)
    s.part("M54 38C64 50 70 58 68 68C66 82 42 82 40 68C38 58 50 54 54 38Z", "#FF9A2B", 4, 0, 1.6).mark("M54 54C60 62 62 66 60 71C58 78 50 78 48 71C47 66 52 63 54 54Z", "#FFE45C").mark("M32 44L27 76", "#FFFFFF", 4)
    s.part("M39 32L33 88M69 32L75 88", RED, 1.6, 0, 1.6, wide=4).part(box(24, 25, 60, 10, 4), GOLD, 3)
    s.part("M18 82H90L94 98C95 104 92 106 88 106H20C16 106 13 104 14 98Z", RED, 5, 3).part(disc(54, 94, 5), GOLD, 2, 1.4, 1.6)


def compass(s):
    s.part(disc(54, 11, 8), GOLD, 1.8, 1.4, wide=5).part(box(46, 14, 16, 10, 3), "#E09A22", 3)
    s.part(disc(54, 62, 43), GOLD, 7, 4).part(disc(54, 62, 32), "#2F6F8F", -4, 0)
    s.mark("M54 32L60 56L84 62L60 68L54 92L48 68L24 62L48 56Z", "#7FC4D8").line(rays(54, 62, 27, 30, 8), 2.6, "#FFF0D0")
    s.part("M74 38L60.5 67.5L48 56Z", RED, 2.4, 1.4, 1.8).part("M34 86L47.5 56.5L60 68Z", "#FFF0D0", 2.4, 0, 1.8).part(disc(54, 62, 5), GOLD, 2, 1.4, 1.6)


def scanner(s):
    s.part("M22 10H70L88 28V98H22Z", PAPER, 5, 0).line("M32 26H60M32 37H74M32 74H78M32 86H64", 3.6, "#A87434").part("M70 10L88 28H70Z", "#D9B06A", 0, 0, 1.8)
    for x, y, a, b in ((4, 2, 1, 1), (104, 2, -1, 1), (4, 106, 1, -1), (104, 106, -1, -1)): s.part(f"M{x} {y+20*b}V{y}H{x+20*a}", GOLD, 2, 1.6, wide=7)
    s.part(box(0, 47, 108, 14, 6), "#4FD65A", 4, 3, lit=.7).mark("M8 53H100", "#E6FFD9", 3)


def passwords(s):
    s.part(box(48, 44, 13, 58, 2), GOLD, 4, 2.6).part("M60 76H80V88H72V84H60ZM60 92H84V104H60Z", GOLD, 3, 2)
    s.part(petals(54, 27, 25, 3.6, 4, 45) + ring(54, 27, 11), GOLD, 5, 3); s.part(box(43, 50, 23, 8, 3), "#E09A22", 2.6)
    s.gem(54, 27, 12, BLUE, 6)


def security(s):
    d = "M54 4C68 14 84 18 100 18C102 56 92 88 54 106C16 88 6 56 8 18C24 18 40 14 54 4Z"
    s.part(d, STEEL, 6, 3.4).part("M54 15C67 23 78 27 90 27C91 58 82 82 54 95C26 82 17 58 18 27C30 27 41 23 54 15Z", BLUE, 0, 0); m = s.last
    s.mark("M54 0H108V56H54ZM0 56H54V108H0Z", RED).line("M54 10V100M12 56H96", 6, GOLD)
    s.part(disc(54, 56, 13), GOLD, 4, 2.6).line(disc(54, 56, 7.6), 1.8, "#A86512")
    for x, y in ((15, 25), (93, 25), (54, 100)): s.part(disc(x, y, 2.6), GOLD, 1, 0, 1.2)


def assistant(s):
    s.part("M12 44C2 34 10 24 20 28C16 12 38 2 44 14C58 6 64 22 52 28C40 34 24 32 22 46Z", "#C6A8F2", 4, 2)
    s.part("M80 56C104 42 114 70 86 80", GOLD, 2, 1.6, wide=7)
    s.part("M34 98L42 86H70L78 98C80 104 78 106 74 106H38C34 106 32 104 34 98Z", "#E09A22", 3.4)
    s.part("M8 48C20 46 26 56 34 60C42 54 70 52 84 60C96 66 90 84 74 90C54 96 34 92 28 80C22 68 16 62 8 60Z", GOLD, 7, 3.4)
    s.part("M42 58C44 46 68 46 70 58Z", "#E09A22", 3, 2).part(disc(56, 44, 4.6), RED, 2, 1.4); s.gem(54, 75, 8, TEAL, 6)


def search(s):
    s.part("M66 66L98 98", WOOD, 4, 2.6, wide=17).part("M62 62L74 74", GOLD, 2, 1.4, wide=15)
    s.part(disc(42, 42, 38), GOLD, 6, 3.4).part(disc(42, 42, 28), "#A9E6FA", 6, 0)
    s.mark("M20 60C36 52 40 36 62 24L72 34C56 44 52 62 34 72Z", "#D9F6FF").mark("M23 42C23 32 30 25 38 23", "#FFFFFF", 5)
    s.mark("M94 88L100 94", "#E8B072", 3)


def downloads(s):
    s.part("M8 56L16 34H92L100 56Z", "#5A3040", 0, 0).part("M10 38C10 22 18 14 28 14H80C90 14 98 22 98 38L92 40C92 28 86 24 78 24H30C22 24 16 28 16 40Z", WOOD, 3, 2)
    s.part("M20 56C22 46 34 44 40 50C46 42 62 42 68 50C74 44 86 46 88 56Z", GOLD, 3, 2)
    s.part("M42 -2H66V26H82L54 54L26 26H42Z", GREEN, 5, 3)
    s.part(box(4, 54, 100, 50, 5), WOOD, 6, 3).line("M4 78H104", 2, "#6A3418")
    for x in (14, 82): s.part(box(x, 54, 12, 50), GOLD, 3, 0, 1.8)
    s.part(box(43, 58, 22, 24, 4), GOLD, 3.4, 2, 1.8).mark("M54 66V74", INK, 5)


def cloud(s):
    s.part("M25 78C12 78 2 69 2 57S12 38 24 38C27 24 39 15 53 15S78 25 80 39C94 38 106 47 106 59S96 78 84 78Z", "#EDF5FF", 9, 0, deep=.22).mark("M15 53C17 47 21 45 28 45C31 33 40 25 52 24", "#FFFFFF", 5)
    s.part("M54 38L80 66H66V102H42V66H28Z", BLUE, 5, 3)


def people(s):
    for x, y, z, c in ((74, 8, .86, BLUE), (34, 4, 1, RED)):
        q = lambda v: x + v * z; h = lambda v: y + v * z
        s.part(f"M{f(q(-9))} {f(h(34))}H{f(q(9))}C{f(q(12))} {f(h(60))} {f(q(18))} {f(h(70))} {f(q(26))} {f(h(84))}H{f(q(-26))}C{f(q(-18))} {f(h(70))} {f(q(-12))} {f(h(60))} {f(q(-9))} {f(h(34))}Z", c, 6 * z, 3)
        s.part(box(q(-32), h(82), 64 * z, 18 * z, 6), c, 5 * z, 3).part(box(q(-16), h(33), 32 * z, 9 * z, 4), GOLD, 2.6 * z).part(disc(q(0), h(18), 18 * z), c, 6 * z, 3.4)


def plants(s):
    s.part("M54 62C52 56 53 50 54 46", "#3E8A3A", 1.6, 1, wide=6)
    s.part("M54 56C30 58 10 44 6 20C32 18 54 32 54 56Z", GREEN, 5, 3).line("M12 25C28 32 42 42 52 54", 2, "#2F7A32")
    s.part("M56 48C52 22 70 4 100 4C104 32 84 50 56 48Z", "#8FD25A", 5, 3).line("M94 9C80 20 68 32 58 46", 2, "#3E8A3A")
    s.part("M24 68H84L77 100C76 104 74 106 70 106H38C34 106 32 104 31 100Z", "#D9713A", 6, 3).part(box(17, 57, 74, 15, 4), "#E88A4A", 4, 2.6).mark("M27 86L36 80L45 86L54 80L63 86L72 80L82 86", "#FFE0B0", 3.4)


def sleep(s):
    s.part("M56 2A49 49 0 1 0 104 66A42 42 0 0 1 56 2Z", "#FFD93B", 7, 4).mark(disc(30, 48, 5.4), "#F0B02E").mark(disc(40, 30, 3.4), "#F0B02E").mark(disc(24, 64, 3), "#F0B02E")
    s.part("M22 104C8 104 2 96 4 87S14 75 22 77C26 66 44 65 49 75C58 71 68 78 68 87C76 88 78 104 66 104Z", "#A9C8F5", 6, 3)
    s.part("M68 12H98V22L82 39H98V51H65V41L82 24H68Z", VIOLET, 3.4, 2.4)


def calm(s):
    s.part(egg(54, 92, 52, 12), "#3E9A6A", 3.4, 2.4)
    for d, c in (("M54 90C28 92 8 78 2 52C28 50 48 64 54 90Z", "#E0679A"), ("M54 90C80 92 100 78 106 52C80 50 60 64 54 90Z", "#E0679A"), ("M54 90C30 80 20 54 26 26C48 36 58 60 54 90Z", PINK), ("M54 90C78 80 88 54 82 26C60 36 50 60 54 90Z", PINK), ("M54 90C34 68 36 34 54 8C72 34 74 68 54 90Z", "#FFB8CF")): s.part(d, c, 5, 3)
    s.part("M42 90C42 78 48 74 54 74S66 78 66 90Z", GOLD, 3, 2, 1.8)


def sports(s):
    s.part(disc(54, 54, 50), "#F08A2E", 9, 4); s.line("M54 0V108M0 54H108", 3.4).line("M14 14C44 34 44 74 14 94M94 14C64 34 64 74 94 94", 3.4)
    s.mark("M16 40C20 28 26 21 34 16", "#FFD0A0", 5)


def work(s):
    s.part("M36 28V16C36 10 38 8 44 8H64C70 8 72 10 72 16V28", "#7A3E22", 1.8, 1.4, wide=8)
    s.part(box(2, 26, 104, 74, 9), LEATHER, 7, 3.4).part("M2 34C2 28 6 26 11 26H97C102 26 106 28 106 34V48C80 66 28 66 2 48Z", "#8A4F28", 3.4, 2)
    s.line("M8 46C32 60 76 60 100 46", 1.8, "#F0C48A").part(box(43, 48, 22, 20, 4), GOLD, 3.4, 2.2).mark("M54 55V61", INK, 5)
    for x, y in ((8, 94), (100, 94)): s.part(f"M{x - 8 * (x < 50)} {y+8}V{y-10}L{x + (12 if x < 50 else -12)} {y+8}Z" if x < 50 else f"M{x+8} {y+8}V{y-10}L{x-12} {y+8}Z", GOLD, 2, 0, 1.6)


def gifts(s):
    s.part(box(10, 48, 88, 58, 4), VIOLET, 7, 3).part(box(44, 48, 20, 58), GOLD, 4, 0, 1.8)
    s.part("M54 30C40 32 16 32 14 18C12 4 32 0 42 10C48 16 52 24 54 30ZM54 30C68 32 92 32 94 18C96 4 76 0 66 10C60 16 56 24 54 30Z", RED, 4, 3)
    s.mark("M46 26C36 26 24 24 23 18C24 12 32 12 37 17ZM62 26C72 26 84 24 85 18C84 12 76 12 71 17Z", "#8C1524")
    s.part(box(3, 30, 102, 22, 5), "#B07AEA", 5, 3).part(box(42, 30, 24, 22), GOLD, 4, 0, 1.8).part(box(45, 18, 18, 17, 6), RED, 3.4, 2.4)


def tasks(s):
    s.part("M20 14H88V92H20Z", PAPER, 0, 0).line("M52 32H80M52 52H74M52 72H80", 4.4, "#B98A4A")
    for y, c in ((32, True), (52, True), (72, False)):
        s.part(box(28, y - 7, 14, 14, 3), "#FFF9EA", 0, 0, 1.8)
        if c: s.lay(s.mask(f"M30 {y-1}L35 {y+4}L46 {y-10}", 5.4), "#2F8A3A")
    s.part(box(8, 2, 92, 17, 8), "#E9BE74", 5, 2.6).part(box(8, 87, 92, 17, 8), "#E9BE74", 5, 2.6)
    for x, y in ((4, 10), (104, 10), (4, 96), (104, 96)): s.part(disc(x, y, 5), RED, 2, 1.4)


def meetings(s):
    s.part("M74 52L104 32C107 30 108 32 108 34V84C108 86 107 88 104 86L74 66Z", GOLD, 4, 2.6).part(box(2, 24, 78, 74, 10), TEAL, 7, 3.4)
    s.part(box(12, 34, 58, 54, 5), "#FFF0D0", 0, 0, 1.8)
    s.mark("M20 92C20 72 28 68 41 68S62 72 62 92Z", RED).mark(disc(41, 55, 11), "#C98340").mark("M29 54C28 38 54 38 53 54C47 48 37 48 29 54Z", "#5A2A18")
    s.part(box(20, 12, 24, 14, 4), GOLD, 3)


TILT = dict(phone=-5, messages=-4, mail=-6, camera=-4, photos=4, maps=-5, calendar=4, clock=8, music=36, weather=-3, settings=0, store=-2, health=6, food=-32, home=-2, pets=-3,
            video=-4, browser=5, files=-4, notes=3, calculator=-4, games=-5, contacts=5, wallet=3, bank=-2, shopping=-3, flights=38, travel=4, car=-3, train=-2, fitness=-32, news=5, books=-3, recorder=8, podcasts=-5, radio=3, tv=-3, translate=-2, school=-4,
            drawing=3, recipes=0, coffee=-3, tickets=-5, flashlight=6, compass=-8, scanner=3, passwords=36, security=5, assistant=-4, search=3, downloads=-2, cloud=3, people=-2, plants=3, sleep=0, calm=-2, sports=-16, work=-4, gifts=3, tasks=4, meetings=-3)
DRAW = {j: globals()[j] for j in TILT}
FULL = 98                                                          # units that the longer side takes


def draw(job, px, dark=False):
    """Drawn small first, to see how much room it takes; then so that it fills the picture and lies in its middle."""
    bend = list(TILT).index(job) * .7; s = Bag(108, TILT[job], .6, bend); DRAW[job](s); b = s.done().getchannel("A").point(lambda v: 255 * (v > 100)).getbbox()
    size = .6 * (FULL - 7.4) / (max(b[2] - b[0], b[3] - b[1]) - 7.4); t = Bag(px, TILT[job], size, bend)
    t.move = tuple(54 - ((b[i] + b[i + 2]) / 2 - 54) * size / .6 for i in (0, 1)); DRAW[job](t); return t.done()


STYLE = dict(name="Adventure Bag", halo=.95, has=tuple(TILT), draw=draw)
