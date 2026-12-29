"""Strung Beads: small things threaded from glass beads on silver wire. Drawn with glassbeads.py. Needs numpy and Pillow."""
from glassbeads import *
from topiary import rr, polar

within = lambda pts: (lambda p: lambda x, y: bool(inside(p, np.array([[x, y]], F))[0]))(path(pts))


def phone():
    b = Beads(); b.wire([(36, 26), (36, 6)], 1.4, twist=True); b.row([(36, 28), (36, 9)], 8, TEAL, "tube", h=8); b.bead(36, 8, 10, 10, SUN, 0, "cut"); w = within(rr(33, 26, 75, 49, 2)); b.fill(rr(22, 16, 86, 106, 13), TEAL, 6, bend=.16, turn=52, pick=lambda x, y: CLEAR if w(x, y) else None)
    with b.part(.5, 1.4): [b.bead(38 + 16 * i, 63 + 14 * j + (2 if i == 1 else 0), 12.5, 11.5, (CORAL if (i, j) == (0, 2) else SUN if (i, j) == (2, 2) else MILK), 0, "oval", light=1.06 - .10 * i) for j in range(3) for i in range(3)]
    return b


def messages():
    q = lambda p: turned(path(p), 30, (54, 56)); b = Beads(); w = within("M36 60L72 60L72 96L36 96Z"); e = within("M36 74L72 74L72 81L36 81Z"); r = lambda x, y: turned([(x, y)], -30, (54, 56))[0]; k = dict(ang=30, bend=.17, turn=60)
    b.fill(q("M45 27L63 27L64 36C66 46 81 52 82 68L82 98C82 104 79 108 72 108L36 108C29 108 26 104 26 98L26 68C27 52 42 46 44 36Z"), AQUA, 6, dome=.35, pick=lambda x, y: RUBY if e(*r(x, y)) else CREAM if w(*r(x, y)) else None, **k)
    with b.part(): b.fill(q("M46 10L62 10L62.5 26L45.5 26Z"), AMBER, 5.6, dome=.2, **k)
    with b.part(): b.fill(q("M42.5 24L65.5 24L65.5 31L42.5 31Z"), BLUE, 6.4, dome=0, **k)
    return b


def mail():
    b = Beads(); f = [path("M4 28L54 66L104 28"), path("M6 92L40 58"), path("M102 92L68 58")]
    b.fill(rr(4, 23, 104, 91, 4), CREAM, 6, bend=.16, turn=42, dome=.55, pick=lambda x, y: BLUE if min(near(l, x, y) for l in f) < 3.2 else None)
    with b.part(.6, 2.6): b.bead(54, 63, 27, 27, RUBY, 12, "cut")
    return b


def near(l, x, y): d = even(l, 1.) - (x, y); return float(np.hypot(*d.T).min())


def camera():
    b = Beads(); b.wire("M9 46C-1 22 20 6 54 6C88 6 109 22 99 46", 1.7); b.bead(87, 29, 16, 11, GOLD, 0, "tube", light=.9); b.bead(20, 29, 11, 9, GOLD, 0, "tube"); b.fill("M35 38L40 18L68 18L73 38Z", JET, 6, bend=.16, turn=52)
    with b.part(.5, 1.6): b.fill(rr(4, 33, 104, 99, 9), RUBY, 6, bend=.14, turn=46, dome=.55)
    with b.part(.7, 3.4): b.coil(54, 67, 30, [JET, CLEAR, JET], 6.2, inner=13, form=.8); b.bead(54, 67, 31, 31, BLUE, 0, "cut")
    with b.part(.5, 1.2): b.bead(18, 47, 12, 12, SUN, 0, "cut")
    return b


def browser():
    c = (54, 49); L_ = [within(path(q) + (0, 5)) for q in ("M12 32C20 12 40 3 56 9C60 20 50 25 43 33C37 41 34 38 28 46C20 48 10 44 12 32Z", "M38 53C48 48 60 57 55 67C51 76 48 84 42 82C34 76 31 61 38 53Z", "M72 22C84 18 94 32 95 44C94 56 86 66 78 67C71 62 77 54 71 48C63 42 63 28 72 22Z")]; b = Beads()
    b.wire([(54, 95), (54, 103)], 3); b.row([(54, 94), (54, 103)], 7, GOLD, h=9); b.row([(27, 105), (81, 105)], 8, GOLD, "oval", h=10); b.ball(*c, 40.5, BLUE, 6, 24, 24, pick=lambda x, y: LEAF if any(w(x, y) for w in L_) else None)
    with b.part(.45, 1.6): b.row(arc(*c, 45, -66, 114), 6.4, GOLD); [b.bead(*polar(c, 44.5, a), 9.5, 9.5, RUBY, 0, "cut") for a in (-66, 114)]
    return b


def photos():
    b = Beads(); b.wire("M30 88C24 98 20 104 14 107", 2.4); b.wire("M78 88C84 98 88 104 94 107", 2.4); hill, front = within("M4 86L36 40L62 74L104 74L104 106L4 106Z"), within("M4 82C34 84 58 78 76 58C88 62 96 70 104 78L104 106L4 106Z")
    b.fill(disc(54, 52, 44, 37), "#6DB8F4", 5.8, bend=.08, turn=24, dome=.35, pick=lambda x, y: LEAF if front(x, y) else TEAL if hill(x, y) else None, loops=False)
    with b.part(.5, 1.8): b.bead(70, 37, 17, 17, SUN, 0, "cut")
    with b.part(.6, 2.6): b.row(disc(54, 52, 46, 40), 14, GOLD, "oval", True, h=11.5, form=(54, 52, 72))
    b.wire(disc(54, 7, 5, 4.5), 1.5); return b


def calendar():
    b = Beads(); b.fill("M8 33L100 33L102 101L6 101Z", MILK, 6, bend=.14, turn=42)
    with b.part(.42, 1.4): [b.bead(28 + 26 * i, 54 + 17 * j + (2 if i == 1 else 0), 13.5, 13.5, RUBY if (i, j) == (1, 1) else BLUE, 0, "cut" if (i, j) == (1, 1) else "oval", light=1.1 - .08 * i) for j in range(3) for i in range(3)]
    with b.part(.45, 2.): b.fill(rr(4, 16, 104, 39, 3), RUBY, 6, bend=.14, turn=42, dome=.3)
    with b.part(.5, 1.2): [(b.wire(disc(x, 14, 5.5, 10), 2.), b.bead(x, 25, 9, 9, GOLD, 0, "cut")) for x in (30, 78)]
    return b


def music():
    q = lambda p: turned((path(p) - (54, 52)) * .86 + (57, 60), 38, (54, 54)); b = Beads(); b.fill(q("M54 117C28 117 13 104 18 88C21 78 31 74 32 65C32 60 27 57 28 50C30 40 42 36 54 36C66 36 78 40 80 50C81 57 76 60 76 65C77 74 87 78 90 88C95 104 80 117 54 117Z"), AMBER, 5.4, 38, .10, turn=58, dome=.75)
    with b.part(.4, 1.): b.coil(*q([(54, 69)])[0], 11, [RUBY, JET], 5)
    with b.part(.6, 2.2): b.row(q([(54, 58), (54, 6)]), 5.6, "#8A4A22", "tube", h=13); b.fill(q("M43 7L65 7L67 -13L41 -13Z"), JET, 5.6, 38, .16, turn=50); b.row(q([(41, 98), (67, 98)]), 5.4, JET, "tube", h=6.5)
    with b.part(.45, 1.1): [b.wire(q([(x, 98), (54 + (x - 54) * .8, -8)]), 1., "#F2F5FA") for x in (49, 54, 59)]
    [b.bead(*q([(x, y)])[0], 7.5, 7.5, GOLD, 0, "cut") for x in (37, 71) for y in (-8, 2)]; return b


def weather():
    b = Beads(); c = (72, 37)
    for k in range(12): a = k * 30; b.wire([polar(c, 18, a), polar(c, 33, a)], 1.); b.bead(*polar(c, 27.4, a), 10, 6, AMBER, a, "tube")
    b.coil(*c, 21, SUN, 5.8, core=SUN, form=.75)
    for x, y in ((25, 94), (52, 99), (79, 94)): b.wire([(x, 66), (x, y - 7)], 1.2); b.bead(x, y - 15, 5.5, 5.5, CLEAR, 90); b.bead(x, y, 19, 14, BLUE, 90, "drop", light=1.1)
    with b.part(.6, 2.8): b.fill("M8 62L30 40L60 34L96 52L98 74L10 74Z", MILK, 6, loops=False, turn=40); b.row("M18 77C40 81 66 81 86 77", 6, MILK, wire=False, light=.86); b.coil(84, 61, 18.5, MILK, 6, form=.8, dim=.9)
    with b.part(.32, 2.2): b.coil(20, 61, 17.5, MILK, 6, form=.8)
    with b.part(.32, 2.2): b.coil(49, 53, 25, MILK, 6, form=.8)
    return b


def settings():
    q = lambda p: turned((path(p) - (54, 54)) * .82 + (53, 63), 42, (54, 54)); g = "#2F9BFF"; b = Beads(); b.fill(q("M45 40L63 40L62 86L46 86Z"), g, 5.4, 42, .16, turn=60, dome=.1); b.coil(*q([(54, 97)])[0], 19, g, 5.6, inner=8, form=.55)
    with b.part(.4, 1.6): b.fill(q("M27 -14L41 -14L41 13L67 13L67 -14L81 -14C90 0 90 16 82 29C77 38 69 44 62 46L46 46C39 44 31 38 26 29C18 16 18 0 27 -14Z"), g, 5.6, 42, .10, turn=56, dome=.6)
    c = (87, 85)
    with b.part(.6, 2.4): b.fill([polar(c, 23.5, k * 60 + 8) for k in range(6)], GOLD, 5.6, 8, .16, holes=[disc(*c, 10.5)], loops=False, turn=46, dome=.6); b.row(disc(*c, 9.5), 5, AMBER, closed=True)
    return b


def coffee():
    b = Beads(); k = dict(bend=.16, turn=60); p = "M15 33C7 26 22 17 12 5"; b.wire(p, 1.1); b.row(p, 6, [CLEAR, MILK], wire=False); b.wire("M76 38C106 30 108 48 100 84", 3); b.row("M78 38C104 32 105 50 99 82", 9, JET, "tube", h=10); b.bead(27, 43, 25, 13, COPPER, 34, "tube")
    b.fill("M34 67L74 67L86 104L22 104Z", COPPER, 6, dome=.45, **k)
    with b.part(): b.fill("M34 61L74 61L74.5 68L33.5 68Z", JET, 6.6, dome=0, **k)
    with b.part(): b.fill("M27 33L81 33L73 62L35 62Z", COPPER, 6, dome=.35, **k)
    with b.part(): b.fill("M41 18L67 18L81 34L27 34Z", COPPER, 6, dome=.35, loops=False, **k)
    with b.part(): b.bead(54, 14, 14, 14, RUBY, 0, "cut")
    return b


def pets():
    b = Beads(); w = within("M0 36L108 36L108 110L0 110Z"); b.fill("M31 12C31 22 4 30 4 61C4 88 26 105 54 105C82 105 104 88 104 61C104 30 77 22 77 12Z", CLEAR, 6, bend=.17, turn=60, dome=.6, pick=lambda x, y: "#58B4E8" if w(x, y) else None); b.row(disc(54, 13, 28, 6), 6.4, BLUE, closed=True)
    with b.part(.5, 3.): [b.bead(84, 65 + s * 11, 27, 15, RUBY, s * 48, "oval") for s in (-1, 1)]; [b.bead(x, y, 17, 11, RUBY, a, "oval") for x, y, a in ((40, 44, -38), (52, 44, -20))]; b.bead(48, 88, 15, 9, RUBY, 40, "oval"); b.fill("M11 65C18 50 32 43 47 45C62 47 71 56 77 65C70 77 58 86 43 87C28 87 16 78 11 65Z", AMBER, 5.7, 90, -.16, turn=60, dome=.4, loops=False)
    b.bead(26, 60, 10, 10, MILK, 0, "oval"); b.bead(25.5, 60, 6, 6, JET, 0, "oval"); [b.bead(x, y, r, r, MILK, 0, "oval") for x, y, r in ((17, 46, 5.5), (23, 35, 7))]; return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("near", "within", "draw")}
JOBS = tuple(THINGS)


MARGIN = 1.5                                              # nothing comes nearer to the border of the sheet, or it would be cut


def draw(job, px, dark=0):
    b = THINGS[job](); y, x = np.nonzero(b.A > .1); room = min(x.min(), y.min(), N - 1 - x.max(), N - 1 - y.max()) / K
    if room < MARGIN: raise ValueError(f"{job}: only {room:.1f} from the border")
    return b.picture(px)


STYLE = dict(name="Strung Beads", has=JOBS, draw=draw, halo=.95)
