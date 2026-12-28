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


TILT = dict(phone=-5, messages=-4, mail=-6, camera=-4, photos=4, maps=-5, calendar=4, clock=8, music=36, weather=-3, settings=0, store=-2, health=6, food=-32, home=-2, pets=-3)
DRAW = {j: globals()[j] for j in TILT}
FULL = 98                                                          # units that the longer side takes


def draw(job, px, dark=False):
    """Drawn small first, to see how much room it takes; then so that it fills the picture and lies in its middle."""
    bend = list(TILT).index(job) * .7; s = Bag(108, TILT[job], .6, bend); DRAW[job](s); b = s.done().getchannel("A").point(lambda v: 255 * (v > 100)).getbbox()
    size = .6 * (FULL - 7.4) / (max(b[2] - b[0], b[3] - b[1]) - 7.4); t = Bag(px, TILT[job], size, bend)
    t.move = tuple(54 - ((b[i] + b[i + 2]) / 2 - 54) * size / .6 for i in (0, 1)); DRAW[job](t); return t.done()


STYLE = dict(name="Adventure Bag", halo=.95, has=tuple(TILT), draw=draw)
