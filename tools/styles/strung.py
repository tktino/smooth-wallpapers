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
    q = lambda p: turned((path(p) - (54, 52)) * .86 + (57, 60), 38, (54, 54)); b = Beads(); b.fill(q("M54 117C28 117 13 104 18 88C21 78 31 74 32 65C32 60 27 57 28 50C30 40 42 36 54 36C66 36 78 40 80 50C81 57 76 60 76 65C77 74 87 78 90 88C95 104 80 117 54 117Z"), AMBER, 5.4, 38, .07, turn=58, dome=.75, edge=True)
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
    with b.part(.4, 1.6): b.fill(q("M27 -14L41 -14L41 10L67 10L67 -14L81 -14C90 0 90 16 82 29C77 38 69 44 62 46L46 46C39 44 31 38 26 29C18 16 18 0 27 -14Z"), g, 5.4, 42, .06, turn=56, dome=.6, edge=True)
    c = (87, 85)
    with b.part(.6, 2.4): b.fill([polar(c, 23.5, k * 60 + 8) for k in range(6)], GOLD, 5.4, 8, .08, holes=[disc(*c, 8.5)], loops=False, turn=46, dome=.6, edge=True)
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
    with b.part(.5, 3.): [b.bead(84, 65 + s * 11, 27, 15, RUBY, s * 48, "oval") for s in (-1, 1)]; [b.bead(x, y, 17, 11, RUBY, a, "oval") for x, y, a in ((40, 44, -38), (52, 44, -20))]; b.bead(48, 88, 15, 9, RUBY, 40, "oval"); b.fill("M11 65C18 50 32 43 47 45C62 47 71 56 77 65C70 77 58 86 43 87C28 87 16 78 11 65Z", AMBER, 5.6, 90, -.10, turn=60, dome=.4, loops=False, edge=True)
    b.bead(26, 60, 10, 10, MILK, 0, "oval"); b.bead(25.5, 60, 6, 6, JET, 0, "oval"); [b.bead(x, y, r, r, MILK, 0, "oval") for x, y, r in ((17, 46, 5.5), (23, 35, 7))]; return b


def maps():
    b = Beads(3, -1); b.row([(54, 20), (54, 111)], 8, WOOD, "tube", h=11); b.row([(26, 111), (84, 111)], 9, LEAF, "oval", h=8)
    with b.part(): b.fill("M16 24L84 24L101 40L84 56L16 56Z", LEAF, 5.8, bend=.08, turn=38, edge=True)
    with b.part(.4, 1.): b.row([(29, 40), (81, 40)], 7, MILK, "oval", h=6)
    with b.part(): b.fill("M94 62L26 62L9 77L26 92L94 92Z", RUBY, 5.8, bend=.08, turn=38, edge=True)
    with b.part(.4, 1.): b.row([(29, 77), (81, 77)], 7, MILK, "oval", h=6)
    b.bead(54, 13, 17, 17, SUN, 0, "cut"); return b


def clock():
    b = Beads(); [b.row([(x, 92), (x + d * 9, 109)], 9, STEEL, "oval", h=9) for x, d in ((30, -1), (78, 1))]; b.wire("M34 20C40 2 68 2 74 20", 2.4); b.bead(54, 14, 9, 13, STEEL, 0, "oval")
    for x, a in ((25, -38), (83, 38)): b.fill(turned(path("M-18 7C-17 -17 17 -17 18 7Z") + (x, 27), a, (x, 27)), RUBY, 5.4, a, .10, turn=60, edge=True)
    with b.part(): b.fill(disc(54, 65, 41), SUN, 5.8, bend=.1, turn=62, dome=.8, edge=True)
    with b.part(.45, 1.4): b.fill(disc(54, 65, 29), MILK, 5.6, bend=.06, turn=28, dome=.4, edge=BLUE, loops=False)
    with b.part(.45, 1.2): b.row([(54, 65), (54, 45)], 7, JET, "tube", h=5); b.row([(54, 65), (68, 73)], 7, JET, "tube", h=5); b.bead(54, 65, 9.5, 9.5, RUBY, 0, "cut")
    return b


def video():
    b = Beads(); [b.row([(48 + d * 3, 82), (48 + d * 27, 112)], 9, GOLD, "tube", h=6.5) for d in (-1, 0, 1)]; b.coil(30, 26, 21, [STEEL, CLEAR], 5.8, core=RUBY, form=.75); b.coil(68, 30, 17, [STEEL, CLEAR], 5.8, core=RUBY, form=.75); b.fill("M80 60L104 46L104 82L80 70Z", JET, 5.6, 90, .1, turn=55)
    with b.part(): b.fill(rr(14, 46, 86, 84, 7), BLUE, 5.8, bend=.1, turn=50, edge=True)
    with b.part(.5, 1.4): b.bead(32, 65, 15, 15, SUN, 0, "cut"); b.row([(48, 65), (74, 65)], 8, CLEAR, "oval", h=8)
    return b


def files():
    b = Beads(); b.fill("M8 22L42 22L50 32L100 32L100 92L8 92Z", AMBER, 5.8, bend=.08, turn=36, edge=True)
    with b.part(): b.fill("M17 38L91 34L91 84L17 84Z", MILK, 5.8, bend=.06, turn=30, edge=True)
    with b.part(.4, 1.): b.row([(29, 46), (79, 44)], 8, BLUE, "tube", h=4.6)
    with b.part(.7, 3.): b.fill("M3 54L105 54L99 100L9 100Z", SUN, 5.8, bend=.10, turn=42, edge=True)
    with b.part(.4, 1.4): b.bead(54, 77, 20, 12, RUBY, 0, "oval")
    return b


def store():
    b = Beads(); b.fill(disc(54, 42, 35), "#5FA8D8", 5.8, bend=.1, turn=62, dome=.8, loops=False); C = (RUBY, SUN, LEAF, BLUE, CORAL, PINK, VIOLET)
    with b.part(.5, 1.6): [b.bead(x, y, 12, 12, C[int(dice(i, j, 6) * 6.99)], 0, "oval", light=lit_((x - 54) / 40, (y - 42) / 40)) for j in range(7) for i in range(7) for x, y in [(15.5 + 12.2 * i + 6.1 * (j % 2), 13 + 10.6 * j)] if math.hypot(x - 54, y - 42) < 29.5]
    b.row(disc(54, 42, 35), 6, CLEAR, closed=True, form=(54, 42, 46))
    with b.part(): b.fill("M34 13C38 2 70 2 74 13Z", RUBY, 5.4, bend=.12, turn=60); b.fill("M34 74L74 74L86 109L22 109Z", RUBY, 5.8, bend=.14, turn=58)
    with b.part(.5, 1.6): b.bead(54, 86, 16, 16, GOLD, 0, "cut"); b.row([(43, 102), (65, 102)], 8, JET, "tube", h=8)
    return b


def notes():
    q = lambda p: turned((path(p) - (54, 54)) * .92 + (58, 48), 40, (54, 54)); b = Beads(); p = "M22 96C32 108 40 90 50 100C60 112 68 92 78 102C84 108 92 106 100 99"; b.row(p, 5, "#4E8FF2", h=5.4); b.fill(q("M44 82L64 82L58 100L54 112L50 100Z"), GOLD, 5, 40, .06, turn=52)
    with b.part(): b.fill(q("M42 40L66 40L64 86L44 86Z"), NAVY, 5.6, 40, .16, turn=62, dome=.1)
    with b.part(): b.fill(q("M45 -4L63 -4L68 4L68 42L40 42L40 4Z"), BLUE, 5.6, 40, .16, turn=62, dome=.3); b.fill(q("M39 36L69 36L69 43L39 43Z"), GOLD, 6, 40, .16, turn=62, dome=0)
    with b.part(.5, 1.2): b.row(q([(62, 6), (62, 32)]), 9, GOLD, "tube", h=5)
    return b


def calculator():
    b = Beads(); w = within("M27 18L81 18L81 40L27 40Z"); b.fill(rr(15, 6, 93, 110, 9), "#5E86B8", 5.8, bend=.10, turn=44, edge=True, pick=lambda x, y: "#CDEBC8" if w(x, y) else None)
    with b.part(.5, 1.6): [b.bead(30 + 16 * i, 53 + 15 * j, 13, 12.5, RUBY if (i, j) == (3, 0) else SUN if i == 3 else MILK, 0, "cut", light=1.08 - .06 * i) for j in range(4) for i in range(4)]
    return b


def games():
    b = Beads(); b.wire("M54 40C52 26 62 22 58 6", 2.6); b.fill("M33 36L77 36C98 36 109 58 109 80C109 96 95 100 86 89L77 80L33 80L24 89C15 100 2 96 2 80C2 58 12 36 33 36Z", VIOLET, 5.8, bend=.08, turn=56, dome=.7, edge=True)
    with b.part(.55, 1.6): b.row([(18, 58), (44, 58)], 8.6, JET, "tube", h=8.6); b.row([(31, 45), (31, 71)], 8.6, JET, "tube", h=8.6); [b.bead(79 + dx, 58 + dy, 11.5, 11.5, c, 0, "oval") for dx, dy, c in ((0, -11, SUN), (11, 0, RUBY), (0, 11, LEAF), (-11, 0, AQUA))]
    return b


def health():
    b = Beads(); b.row("M50 62C50 102 88 108 90 82", 6.6, RUBY, h=7.4); [b.row(p, 6.6, STEEL, h=7.4) for p in ("M24 14C16 38 26 56 48 62", "M76 14C84 38 74 56 52 62")]; b.bead(50, 63, 13, 11, GOLD, 90, "oval"); [b.bead(x, 9.5, 13, 10, JET, a, "oval") for x, a in ((25.5, -70), (74.5, 70))]
    with b.part(): b.coil(90, 72, 20, [STEEL, "#A9D2F2"], 6, inner=9, form=.7); b.bead(90, 72, 20, 20, CLEAR, 0, "cut")
    return b


def contacts():
    b = Beads(3, 1); b.wire(disc(54, 9, 6, 6.5), 2.2); b.fill(disc(54, 63, 46), AMBER, 5.8, bend=.08, turn=50, dome=.6, edge=CORAL)
    with b.part(): b.fill("M27 92C26 66 40 60 54 60C68 60 82 66 81 92C64 100 44 100 27 92Z", TEAL, 5.6, bend=.12, turn=60, edge=True)
    with b.part(): b.bead(54, 45, 27, 27, CREAM, 0, "oval")
    return b


def wallet():
    b = Beads(); q = lambda p: turned(path(p), -7, (54, 30)); b.fill(q("M16 14L90 14L90 60L16 60Z"), LEAF, 5.6, -7, .06, turn=30, edge=True)
    with b.part(.4, 1.2): b.coil(*q([(53, 28)])[0], 9, [CREAM], 5)
    with b.part(.7, 3.): b.fill(rr(3, 36, 105, 101, 11), "#A85526", 5.8, bend=.10, turn=46, edge="#D98A45")
    with b.part(): b.fill("M72 57L105 57L105 80L72 80C62 78 62 59 72 57Z", "#C9702E", 5.6, bend=.04, turn=40, edge="#EDB05A")
    with b.part(.4, 1.): b.bead(76, 68.5, 12, 12, GOLD, 0, "cut")
    return b


def bank():
    b = Beads()
    for x, y, n in ((82, 104, 5), (28, 104, 3), (55, 111, 8)):
        with b.part():
            b.back([(x - 19, y), (x + 19, y), (x + 19, y - 9.4 * n), (x - 19, y - 9.4 * n)], rgb("#5A3408"))
            for i in range(n): v = y - 9.4 * i; b.fill([(x - 21, v - 8.6), (x + 21, v - 8.6), (x + 21, v + .2), (x - 21, v + .2)], GOLD if i % 2 else "#D07E1E", 6.4, bend=.17, turn=58, dome=0, tall=1.2)
            v = y - 9.4 * n; b.coil(x, v + 1, 20.5, ["#D07E1E" if n % 2 == 0 else GOLD, SUN], 6.2, ry=7.6, core=SUN)
    return b


def shopping():
    b = Beads(); [b.wire([(x, 30), (30 + (x - 24) * .80, 66)], 1.7) for x in range(33, 104, 10)]; [b.wire([(23 + 2.6 * i, 30 + 12 * i), (104 - 4.5 * i, 30 + 12 * i)], 1.5) for i in (1, 2)]
    for x, y, z, c, k in ((44, 26, 23, LEAF, "oval"), (66, 22, 27, AMBER, "oval"), (88, 27, 19, VIOLET, "cut")): b.bead(x, y, z, z, c, 0, k)
    with b.part(.4, 1.): b.row([(22, 32), (106, 32), (94, 66), (30, 66)], 6, RUBY, h=6.6); b.row("M4 14L17 14L36 84L92 84", 6, RUBY, h=6.6); b.row([(4, 14), (13, 14)], 9, JET, "tube", h=9)
    [b.coil(x, 98, 11, JET, 5.4, core=GOLD) for x in (42, 84)]; return b


def food():
    f = lambda x, y: math.hypot((x - 54) / 50, (y - 30) / 66); b = Beads(5, 0); q = lambda p: turned(path(p), -12, (54, 56)); g = lambda x, y: f(*turned([(x, y)], 12, (54, 56))[0])
    b.fill(q("M4 30L104 30C104 68 82 96 54 96C26 96 4 68 4 30Z"), RUBY, 5.8, -12, .12, turn=48, dome=.6, edge=True, pick=lambda x, y: "#2E8F3A" if g(x, y) > .86 else "#DDF0B8" if g(x, y) > .75 else None)
    with b.part(.4, .9): [b.bead(*q([(x, y)])[0], 9.5, 6, JET, -12 + 90 + (54 - x) * .6, "drop") for x, y in ((30, 44), (46, 48), (62, 48), (78, 44), (40, 62), (54, 67), (68, 62))]
    return b


def flights():
    q = lambda p: turned((path(p) - (54, 56)) * .94 + (56, 58), 45, (56, 58)); b = Beads(6, -1); m = lambda p: path(p) * (-1, 1) + (108, 0)
    for f in (path, m): b.fill(q(f("M50 38L4 74L4 88L50 76Z")), BLUE, 5.6, 45, .04, turn=34, edge=True); b.fill(q(f("M50 90L26 104L26 117L52 112Z")), RUBY, 5, 45, .04, turn=34, edge=True)
    with b.part(.6, 2.6): b.fill(q("M54 -6C64 2 67 16 67 32L65 88L58 116L50 116L43 88L41 32C41 16 44 2 54 -6Z"), MILK, 5.7, 45, .16, turn=60, dome=.4, edge=True)
    with b.part(.4, 1.): b.bead(*q([(54, 13)])[0], 17, 10, JET, 45, "oval"); b.row(q([(54, 30), (54, 84)]), 9, AQUA, "oval", h=7)
    return b


def travel():
    b = Beads(); b.fill("M12 100C24 76 84 76 96 100Z", SUN, 5.6, bend=.06, turn=56, edge=True); [b.row(f"M{3 + 3 * i} {101 + 7 * i}C24 {96 + 7 * i} 34 {106 + 7 * i} 54 {101 + 7 * i}C74 {96 + 7 * i} 84 {106 + 7 * i} {105 - 3 * i} {101 + 7 * i}", 7, BLUE if i == 0 else AQUA, h=7.4) for i in (0, 1)]
    with b.part(): b.row("M50 90C46 70 50 52 60 36", 7, [WOOD, "#B87A45"], h=11)
    for i, p in enumerate(("M60 34C70 34 84 46 82 66C74 54 66 46 56 40Z", "M60 34C48 32 32 42 32 62C40 52 50 46 62 41Z", "M58 36C76 22 98 28 106 48C92 42 76 42 60 42Z", "M62 36C44 20 20 24 10 42C26 38 44 40 60 42Z", "M58 38C58 20 74 8 92 10C84 20 76 32 64 40Z", "M62 38C62 18 46 5 26 9C36 18 46 30 58 40Z")):
        with b.part(.45, 1.8): b.fill(p, LEAF if i % 2 else "#58BE4C", 5., bend=.02, turn=40, edge=True, loops=False)
    [b.bead(x, y, 11, 11, "#A0522D", 0, "oval") for x, y in ((54, 43), (66, 44))]; return b


def car():
    b = Beads(); b.row([(3, 74), (30, 80)], 9, GOLD, "tube", h=7); b.bead(57, 49, 20, 20, RUBY, 0, "oval"); b.row("M76 54C79 49 78 45 75 40", 5.6, CLEAR, h=7.4)
    with b.part(.5, 1.6): b.fill("M3 62C8 52 24 47 41 49L48 59L66 59L73 53C92 55 108 61 115 72C115 81 108 85 98 85L16 85C6 84 2 74 3 62Z", LEAF, 5.7, bend=.06, turn=58, dome=.7, edge=True)
    with b.part(.5, 1.4): b.coil(59, 73, 10, [MILK], 5.2, core=RUBY)
    with b.part(.65, 2.6): [b.coil(x, 88, 16.5, [JET, GOLD], 5.6, core=RUBY, form=.75) for x in (26, 93)]
    return b


def train():
    b = Beads(); b.row([(4, 100), (112, 100)], 9, STEEL, "tube", h=5); [b.bead(x, 91, 12, 12, JET, 0, "oval") for x in (12, 28, 58, 74, 90)]; pick = lambda x, y: MILK if 71 < y < 78 else None
    b.fill(rr(3, 34, 37, 88, 5), CORAL, 5.7, bend=.05, turn=34, edge=True, pick=pick); b.row([(37, 78), (46, 78)], 5, JET)
    with b.part(): b.fill("M45 34L74 34C96 36 112 56 113 78C113 85 110 88 105 88L45 88Z", CORAL, 5.7, bend=.05, turn=50, dome=.6, edge=True, pick=pick)
    with b.part(.45, 1.2): [b.bead(x, 54, 13, 14, AQUA, 0, "tube") for x in (20, 57, 73)]; b.bead(91, 56, 17, 14, AQUA, 28, "cut"); b.bead(105, 77, 8, 8, SUN, 0, "cut")
    return b


def fitness():
    b = Beads(); b.row("M34 62C-6 44 6 6 56 6C108 6 116 46 76 62", 6.4, [VIOLET, VIOLET, SUN], h=6.8)
    for p, a in (((34, 62), -14), ((76, 62), 14)):
        q = lambda v, p=p, a=a: turned(path(v) + p, a, p)
        with b.part(): b.fill(q("M-9 4L9 4L10 50L-10 50Z"), PINK, 5.6, a, .16, turn=62, dome=.2); b.fill(q("M-10 0L10 0L10 7L-10 7Z"), MILK, 6, a, .16, turn=62, dome=0); b.fill(q("M-11 44L11 44L10 52L-10 52Z"), MILK, 6, a, .16, turn=62, dome=0)
    return b


def news():
    q = lambda p: turned(path(p), 52, (54, 56)); w = lambda x, y: turned([(x, y)], -52, (54, 56))[0]
    def pick(x, y): u, v = w(x, y); return "#5B6272" if int((v + 1) / 6.0) % 2 and abs(u - 54) < 17 and not 40 < v < 72 else None
    b = Beads(5, 0); b.fill(q("M30 6L78 6L78 108L30 108Z"), MILK, 5.8, 52, .16, turn=62, dome=.1, pick=pick)
    with b.part(): b.back(q(disc(54, 7, 23, 8.5)), rgb("#3A3F4C")); [b.row(q(disc(54, 7, 22 * z, 8 * z)), 5, c, closed=True, finish="opaque") for z, c in ((1, MILK), (.5, "#C9CEDA"))]
    with b.part(): b.fill(q("M28.5 46L79.5 46L79.5 66L28.5 66Z"), RUBY, 6, 52, .16, turn=62, dome=0)
    return b


def books():
    b = Beads(); m = lambda p: path(p) * (-1, 1) + (108, 0); left = "M53 36C42 24 20 22 8 28L8 86C22 80 42 84 53 96Z"; b.fill("M2 32L50 36L58 36L106 32L106 98L60 102L48 102L2 98Z", VIOLET, 5.8, bend=.04, turn=36, edge=True)
    for f, s in ((path, 1), (m, -1)):
        with b.part(): b.fill(f(left), CREAM, 5.6, 8 * s, .08, turn=40, edge=True, loops=False)
        with b.part(.3, .8): [b.row(f(f"M18 {y}C28 {y - 2} 36 {y + 1} 44 {y + 6}"), 6.4, "#B08A5A", "tube", h=3.8) for y in (42, 54, 66)]
    with b.part(.5, 1.6): b.row("M54 34C56 54 52 76 56 108", 6, RUBY, h=7)
    return b


def recorder():
    b = Beads(); b.row([(54, 90), (54, 106)], 8, STEEL, "tube", h=8); b.fill("M26 113C28 102 80 102 82 113Z", STEEL, 5.6, bend=.08, turn=58, edge=True); [b.wire([polar((54, 48), 38, a), polar((54, 48), 14, a + d)], 1.8) for a in (35, 145, 215, 325) for d in (-25, 25)]; b.row(disc(54, 48, 41), 7, CORAL, closed=True, h=8, form=(54, 48, 58))
    with b.part(): b.fill("M38 48L38 26C38 12 70 12 70 26L70 48Z", "#A9C4E4", 5., bend=.18, turn=62, dome=.6); b.fill("M38 52L70 52L68 80L40 80Z", BLUE, 5.6, bend=.18, turn=62, dome=.4)
    with b.part(): b.fill("M36 46L72 46L72 53L36 53Z", GOLD, 6.2, bend=.18, turn=62, dome=0)
    return b


def podcasts():
    b = Beads(3, 1); b.row([(54, 5), (54, 24)], 7, GOLD, "tube", h=8); b.row("M40 27C46 33 62 33 68 27", 6, GOLD, h=7); [b.row(arc(54, 66, r, 180, 360), 6.2, c, h=6.8, form=(54, 66, 70)) for r, c in ((41, CORAL), (34.5, JET))]
    for x, d in ((17, -1), (91, 1)):
        b.fill(disc(x - d * 7, 80, 8, 21), JET, 5.4, bend=.08, turn=56, edge=True)
        with b.part(): b.fill(disc(x + d * 3, 80, 13, 25), CORAL, 5.6, bend=.12, turn=60, dome=.7, edge=True)
        with b.part(.4, 1.): b.bead(x + d * 3, 80, 11, 11, SUN, 0, "cut")
    return b


def radio():
    b = Beads(2, 1.5); f = lambda y: (y - 28) * .33; [b.row([(54 - f(y), y), (54 + f(z), z)], 5, STEEL, h=5) for y, z in ((56, 76), (80, 104))]; [b.row([(54 + f(y), y), (54 - f(z), z)], 5, STEEL, h=5) for y, z in ((56, 76), (80, 104))]
    with b.part(.4, 1.2): [b.row([(54, 30), (54 + d * 28, 112)], 7, [RUBY, RUBY, MILK, MILK], h=8.4) for d in (-1, 1)]; b.row([(54 - f(78), 78), (54 + f(78), 78)], 6, RUBY, h=7)
    [b.row(arc(54, 26, r, a, z), 6.2, c, h=6.8) for r, c in ((22, AQUA), (36, BLUE)) for a, z in ((-42, 42), (138, 222))]; b.bead(54, 25, 17, 17, SUN, 0, "cut"); return b


def tv():
    b = Beads(); [(b.wire([(54, 38), (x, 10)], 2.4), b.bead(x, 9, 10, 10, SUN, 0, "cut")) for x in (28, 78)]; [b.row([(x, 98), (x + d * 6, 112)], 8, WOOD, "tube", h=8) for x, d in ((26, -1), (82, 1))]; b.fill(rr(3, 34, 105, 102, 18), AMBER, 5.8, bend=.08, turn=46, dome=.6, edge=CORAL)
    with b.part(): b.fill(rr(12, 44, 78, 92, 13), "#8FD6E8", 5.6, bend=.12, turn=42, dome=.6, edge=JET, pick=lambda x, y: "#E9F8FF" if abs(x + y * .8 - 84) < 6 else None)
    with b.part(.45, 1.2): [b.bead(91, y, 12, 12, c, 0, "cut") for y, c in ((54, RUBY), (69, TEAL))]; b.row([(85, 84), (97, 84)], 12, JET, "tube", h=5)
    return b


def translate():
    b = Beads(); b.wire("M30 26C34 2 74 0 82 46", 2.2, twist=True); b.fill(rr(3, 18, 58, 82, 11), BLUE, 5.6, bend=.06, turn=36, edge=True)
    with b.part(.7, 2.8): b.fill(rr(48, 40, 113, 113, 11), PINK, 5.6, bend=.06, turn=36, edge=True)
    with b.part(.5, 1.): [b.row(p, 5.2, MILK, h=6.4) for p in ([(30, 32), (15, 70)], [(30.5, 32), (46, 70)], [(23, 58), (38, 58)])]; [b.row(p, 5.0, MILK, h=6.2) for p in ([(80, 48), (81, 56)], [(60, 63), (102, 63)], "M91 66C88 84 77 96 59 104", "M70 66C74 84 86 96 103 104")]
    return b


def school():
    b = Beads(); b.fill("M27 54L81 54L81 82C70 94 38 94 27 82Z", NAVY, 5.8, bend=.16, turn=60, dome=.4)
    with b.part(.7, 3.): b.fill("M57 16L112 43L57 70L2 43Z", "#3553C4", 5.6, bend=.0, turn=30, edge="#6E8CF0", loops=False)
    with b.part(.5, 1.4): b.row("M57 42C72 44 88 48 97 54L97 82", 5.6, GOLD, h=6.2); b.bead(57, 42, 11, 9, GOLD, 0, "cut"); [b.row([(97, 84), (97 + d * 5, 102)], 9, SUN, "tube", h=5.4) for d in (-1, 0, 1)]; b.bead(97, 84, 12, 9, RUBY, 0, "oval")
    return b


def drawing():
    b = Beads(); b.fill("M58 14C92 14 110 34 108 58C106 74 92 74 82 74C72 76 74 86 74 94C72 106 56 106 46 104C18 100 2 82 4 58C6 32 28 14 58 14Z", "#C98746", 5.8, bend=.06, turn=46, dome=.6, edge=True, holes=[disc(56, 84, 9, 7.5)], finish="opaque")
    with b.part(.5, 1.6): [b.bead(x, y, 19, 18, c, 0, "oval") for x, y, c in ((26, 74, RUBY), (24, 50, SUN), (42, 32, LEAF), (66, 30, BLUE), (88, 42, VIOLET))]
    with b.part(.6, 2.6): b.row([(110, 108), (72, 64)], 8, TEAL, "tube", h=8.6); b.row([(73, 65), (65, 56)], 6, GOLD, h=10); b.bead(59, 49, 20, 12, CORAL, 229, "drop")
    return b


def recipes():
    b = Beads(3, 1); b.row("M30 60L14 24", 8, WOOD, "tube", h=8); b.bead(11, 17, 24, 16, WOOD, 66, "oval"); [b.row(p, 7, JET, h=8.4) for p in ("M14 64C2 62 2 78 16 78", "M94 64C106 62 106 78 92 78")]; b.fill("M13 54L95 54L92 98C90 106 84 108 78 108L30 108C24 108 18 106 16 98Z", TEAL, 5.8, bend=.13, turn=60, dome=.5)
    with b.part(): b.fill("M10 49L98 49L98 57L10 57Z", MILK, 6.4, bend=.13, turn=60, dome=0)
    q = lambda p: turned(path(p), 14, (62, 34)); b.wire("M34 46C30 42 38 38 34 33", 1.6); b.fill(q("M22 40C26 18 98 18 102 40Z"), TEAL, 5.6, 14, .08, turn=58, edge=True); b.bead(*q([(62, 17)])[0], 14, 13, RUBY, 14, "cut"); return b


def tickets():
    b = Beads(); c = (54, 50); C = (RUBY, SUN, LEAF, BLUE, PINK, AMBER, TEAL, VIOLET); [b.row([c, (54 + d * 28, 110)], 7, BLUE, h=8) for d in (-1, 1)]; b.row([(16, 111), (92, 111)], 9, NAVY, "tube", h=8)
    [b.wire([c, polar(c, 38, k * 45 + 22.5)], 2.) for k in range(8)]; b.row(disc(*c, 37), 6, MILK, closed=True, h=6.8); b.row(disc(*c, 19), 5, CLEAR, closed=True)
    with b.part(.5, 1.6): [b.bead(*polar(c, 38, k * 45 + 22.5), 18, 17, C[k], 0, "oval") for k in range(8)]; b.bead(*c, 17, 17, GOLD, 0, "cut")
    return b


def flashlight():
    q = lambda p: turned((path(p) - (54, 54)) * .74 + (47, 64), 48, (54, 54)); b = Beads(4, 7); k = dict(turn=62)
    for d in (-1.5, -.5, .5, 1.5): p = q([(54 + d * 13, 12), (54 + d * 23, -20)]); b.wire(p, 1.); b.row(p, 7.4, [SUN, SUN, "#FFE98A"], h=7.4)
    b.fill(q("M41 48L67 48L67 118L41 118Z"), BLUE, 5.6, 48, .14, dome=.1, **k)
    with b.part(): b.fill(q("M27 24L81 24L68 52L40 52Z"), "#3F6FE0", 5.6, 48, .14, dome=.2, **k)
    with b.part(): b.fill(q("M25 15L83 15L83 25L25 25Z"), GOLD, 6.4, 48, .14, dome=0, **k); b.fill(q("M39 112L69 112L69 120L39 120Z"), GOLD, 6.4, 48, .14, dome=0, **k); b.bead(*q([(54, 70)])[0], 13, 10, RUBY, 138, "oval")
    return b


def compass():
    b = Beads(3, 1.5); b.wire(disc(54, 11, 9, 8.5), 2.8); b.bead(54, 21, 13, 10, GOLD, 0, "oval"); b.fill(disc(54, 67, 45), GOLD, 5.8, bend=.08, turn=60, dome=.8, edge=True)
    with b.part(.5, 1.8): b.fill(disc(54, 67, 34), NAVY, 5.6, bend=.06, turn=30, dome=.4, edge=MILK, loops=False)
    with b.part(.5, 1.6): [b.bead(*polar((54, 67), 24.5, a), 8, 8, SUN, a, "cut") for a in (0, 90, 180, 270)]; q = lambda p: turned(path(p), 36, (54, 67)); b.fill(q("M54 38L62.5 67L45.5 67Z"), RUBY, 4.6, 36, 0, turn=40, edge=True); b.fill(q("M54 96L62.5 67L45.5 67Z"), MILK, 4.6, 36, 0, turn=40, edge=True); b.bead(54, 67, 9, 9, GOLD, 0, "cut")
    return b


def scanner():
    b = Beads(); [b.row([(x, 18), (x, 100)], 27.3, NAVY, "tube", h=w) for x, w in ((9, 11), (22, 6), (33, 9), (47, 13), (61, 6), (72, 11), (84, 6), (97, 12))]
    with b.part(.6, 2.2): b.row([(2, 59), (106, 59)], 7, RUBY, "cut", h=8.4)
    return b


def passwords():
    q = lambda p: turned(path(p) * .88 + (4, 9), 42, (54, 54)); b = Beads(2, 3); c = q([(54, 14)])[0]; b.fill(q("M60 88L78 88L78 98L68 98L68 102L82 102L82 113L60 113Z"), GOLD, 5.4, 42, .0, turn=34); b.fill(q("M46.5 34L61.5 34L61.5 118L46.5 118Z"), GOLD, 5.4, 42, .14, turn=60, dome=.1)
    with b.part(): b.coil(*c, 28, [GOLD, "#D07E1E"], 6.2, inner=13, form=.7)
    with b.part(.5, 1.6): b.bead(*c, 27, 27, VIOLET, 0, "cut"); b.fill(q("M43 40L65 40L65 47L43 47Z"), "#D07E1E", 6, 42, .14, turn=60, dome=0)
    return b


def security():
    b = Beads(); b.fill("M54 5C68 14 86 19 102 19C104 60 92 94 54 113C16 94 4 60 6 19C22 19 40 14 54 5Z", BLUE, 5.8, bend=.08, turn=54, dome=.6, edge=GOLD)
    with b.part(.5, 1.8): b.fill("M54 34C68 34 73 52 62 60L67 82L41 82L46 60C35 52 40 34 54 34Z", JET, 5.2, bend=.06, turn=50, edge=SUN)
    return b


def assistant():
    b = Beads(2, 1); C = (SUN, PINK, AQUA, MILK); [b.bead(x, y, z, z, C[i % 4], 0, "cut" if i % 2 else "oval") for i, (x, y, z) in enumerate(((58, 12, 8), (43, 10, 10), (28, 14, 12), (16, 25, 13), (9, 40, 11), (8, 55, 9), (14, 68, 7)))]
    b.row([(14, 108), (66, 46)], 9, VIOLET, "tube", h=11); b.row([(12, 110), (24, 96)], 6, GOLD, h=13)
    with b.part(): b.row([(61, 52), (69, 43)], 6, GOLD, h=14); b.bead(82, 29, 35, 35, SUN, 0, "cut"); [b.bead(*polar((82, 29), 24, a), 8, 8, AMBER, 0, "oval") for a in (-90, -30, 30, 90, 150, 210) if a != 150]
    return b


def search():
    b = Beads(); b.fill("M44 36L64 36L64 66L44 66Z", GOLD, 5.6, bend=.12, turn=50)
    for f in (path, lambda p: path(p) * (-1, 1) + (108, 0)):
        with b.part(): b.fill(f("M20 22L42 22L49 44L51 88L5 88L9 44Z"), BLUE, 5.7, bend=.14, turn=60, dome=.2)
        with b.part(): b.fill(f("M18 9L42 9L42 25L18 25Z"), JET, 5.7, bend=.14, turn=60, dome=.2); b.fill(f("M2 84L53 84L53 98L2 98Z"), JET, 5.7, bend=.14, turn=60, dome=.1)
    b.bead(54, 50, 15, 13, RUBY, 0, "cut"); return b


def downloads():
    b = Beads(); b.fill("M4 74L104 74L98 98C94 110 14 110 10 98Z", TEAL, 5.8, bend=.13, turn=60, dome=.5); b.row(disc(54, 74, 48, 11), 6.6, AQUA, closed=True, h=7.4)
    with b.part(): b.fill("M41 5L67 5L67 42L88 42L54 80L20 42L41 42Z", LEAF, 5.8, bend=.06, turn=50, dome=.4, edge=True)
    return b


def cloud():
    b = Beads(); c = "#E3F0FC"; k = dict(finish="opaque"); [b.row([(64 + d * 11, 58), (78 + d * 13, 114)], 8, GOLD, "tube", h=6.4) for d in (-1, 1)]; [b.row([(56 + 14 * (y - 58) / 56, y), (74 + 14 * (y - 58) / 56, y)], 6, BLUE, h=6.4) for y in (81, 93, 105)]
    with b.part(.6, 2.8): b.fill("M8 60L22 38L60 30L104 50L104 72L10 72Z", c, 6, loops=False, turn=40, **k); b.row("M16 74C40 78 78 78 98 74", 6, c, wire=False, light=.86, **k); b.coil(94, 59, 18.5, c, 6, form=.8, dim=.95, **k)
    with b.part(.30, 2.2): b.coil(20, 60, 17, c, 6, form=.8, **k)
    with b.part(.30, 2.2): b.coil(68, 43, 21, c, 6, form=.8, **k)
    with b.part(.30, 2.2): b.coil(41, 47, 20, c, 6, form=.8, **k)
    return b


def home():
    b = Beads(); b.wire("M84 20C78 12 92 10 86 4", 1.4); b.row("M84 19C78 13 90 10 86 4.5", 5.4, [MILK, CLEAR]); b.fill("M76 24L92 24L92 56L76 56Z", "#B8492E", 5.6, bend=.1, turn=46, finish="opaque"); b.fill("M16 54L92 54L92 109L16 109Z", CREAM, 5.8, bend=.08, turn=42, dome=.4)
    with b.part(.7, 3.): b.fill("M55 14L107 60L3 60Z", RUBY, 5.7, bend=.05, turn=40, dome=.5, edge=True)
    with b.part(.45, 1.4): b.fill("M27 74C27 64 49 64 49 74L49 109L27 109Z", BLUE, 5.4, bend=.06, turn=44, edge=True); b.bead(44, 91, 6, 6, GOLD, 0, "cut"); [b.bead(66 + 13 * i, 77 + 13 * j, 12.5, 12.5, SUN, 0, "tube") for i in (0, 1) for j in (0, 1)]; b.bead(55, 44, 12, 12, AQUA, 0, "cut")
    return b


def people():
    b = Beads(); [b.row(p, 6, c, h=6.6) for p, c in (("M25 62C34 78 40 76 46 58", CORAL), ("M83 62C74 78 68 76 62 58", TEAL))]
    for x, y, c, h, z in ((20, 100, CORAL, "#F0C08A", .92), (88, 100, TEAL, "#8A5232", .92), (54, 110, SUN, "#C98746", 1.08)):
        with b.part(): b.fill([(x - 8 * z, y - 48 * z), (x + 8 * z, y - 48 * z), (x + 18 * z, y), (x - 18 * z, y)], c, 5.6, bend=.14, turn=60, dome=.3); b.bead(x, y - 60 * z, 24 * z, 24 * z, h, 0, "oval", "opaque")
    return b


def plants():
    b = Beads(3, 1); b.row("M58 104C52 84 60 66 55 44", 5.6, LEAF, h=6.4); [b.bead(x, y, 24, 11, LEAF, a, "drop") for x, y, a in ((70, 61, 145), (42, 66, 32))]
    with b.part(.3, 1.): b.fill("M32 70L78 70L73 111L37 111Z", CLEAR, 5.7, bend=.14, turn=60, dome=.3, pick=lambda x, y: "#6FC4E8" if y > 82 else LEAF if abs(x - 56) < 3 else None)
    for i, a in enumerate((180, 0, 270, 90)):
        q = lambda p, a=a: turned(path(p) * (.90, .90) + (54, 32), a, (54, 32))
        with b.part(.5, 2.): b.fill(q("M2 0C6 -20 22 -28 31 -17C36 -8 36 8 31 17C22 28 6 20 2 0Z"), RUBY if i > 1 else CORAL, 5.4, 0, .06, turn=52, dome=.6, edge=True, loops=False)
    with b.part(.6, 1.6): b.coil(54, 32, 12, [SUN], 5, core=JET)
    return b


def sleep():
    b = Beads(); [b.bead(x, 95, 20, 11, "#4A4458", 0, "oval", "opaque") for x in (44, 84)]
    with b.part(): b.fill("M26 58L50 34L90 36L108 62L98 90L36 90Z", MILK, 6, turn=40, loops=False)
    for x, y, r in ((97, 70, 15.5), (84, 47, 17), (40, 78, 17), (76, 78, 17), (52, 47, 19), (62, 63, 17)):
        with b.part(.30, 1.8): b.coil(x, y, r, MILK, 5.8, form=.7)
    with b.part(): b.bead(9 + 7, 52, 18, 10, "#5D566C", 28, "oval", "opaque"); b.fill("M14 62C16 46 38 44 44 56C48 70 40 90 28 90C16 88 12 74 14 62Z", "#5D566C", 5.2, bend=.08, turn=58, dome=.6, edge=True, finish="opaque"); b.bead(45, 53, 18, 10, "#5D566C", -28, "oval", "opaque")
    with b.part(.4, .8): [b.wire(p, 2., "#F4F1EA") for p in ("M18 68C20 73 24 73 26 69", "M32 69C34 73 38 73 40 68")]
    b.coil(29, 46, 9.5, MILK, 5); return b


def calm():
    b = Beads(); C = (VIOLET, PINK, AQUA, PINK, VIOLET)
    for i, x in enumerate((20, 37, 54, 71, 88)): s = 5 if i % 2 else -5; e = (100, 108, 112, 106, 98)[i]; b.row(f"M{x} 52C{x + s * 2} 66 {x - s * 2} 78 {x + s} {e}", 5.8, [C[i], C[i], MILK], h=6.4)
    with b.part(): b.fill("M7 52C7 22 28 5 54 5C80 5 101 22 101 52C101 62 92 62 88 56C84 64 74 64 71 57C67 65 58 65 54 57C50 65 41 65 37 57C34 64 24 64 20 56C16 62 7 62 7 52Z", PINK, 5.8, bend=.10, turn=60, dome=.8, edge="#FF9CC0")
    with b.part(.4, 1.): [b.bead(x, y, z, z, "#FFD3E4", 0, "oval") for x, y, z in ((36, 30, 11), (58, 22, 9), (76, 34, 10), (54, 42, 8))]
    return b


def sports():
    q = lambda p: turned(path(p), 40, (54, 54)); b = Beads(0, 5); b.fill(q("M44 74L64 74L66 114L42 114Z"), "#C98746", 5.5, 40, .14, turn=60, dome=.1, finish="opaque")
    with b.part(): b.fill(q("M54 -6C80 -6 92 14 90 36C88 58 74 70 66 78L42 78C34 70 20 58 18 36C16 14 28 -6 54 -6Z"), RUBY, 5.7, 40, .07, turn=48, dome=.6, edge=True)
    with b.part(.4, 1.4): b.row(q([(41, 78), (67, 78)]), 6, CREAM, h=7)
    b.ball(93, 91, 16.5, MILK, 5.2, 20, 24); return b


def work():
    b = Beads(); b.fill("M14 76C12 40 30 18 56 18C82 18 98 42 96 76Z", SUN, 5.8, bend=.10, turn=60, dome=.7, edge=True)
    with b.part(.45, 1.8): b.fill("M46 13L64 13L66 74L44 74Z", AMBER, 5.6, bend=.12, turn=52, dome=.6, edge=True); [b.row(p, 6, AMBER, h=6.6) for p in ("M30 36C24 46 23 58 23 70", "M80 36C86 46 87 58 87 70")]
    with b.part(.6, 2.6): b.fill("M3 78C24 66 88 66 110 80C108 92 88 88 56 88C26 88 6 92 3 78Z", SUN, 5.6, bend=.04, turn=56, dome=.6, edge=True)
    return b


def gifts():
    b = Beads(); g = lambda x, y: GOLD if abs(x - 54) < 6 else None; b.fill("M13 52L95 52L93 108L15 108Z", PINK, 5.8, bend=.14, turn=62, dome=.2, pick=g)
    with b.part(): b.fill("M7 42L101 42L101 58L7 58Z", "#FF9CC0", 6, bend=.14, turn=62, dome=.1, pick=g); b.fill(disc(54, 41, 46.5, 11), "#FF9CC0", 5.6, bend=.0, turn=30, dome=.1, edge=True, pick=g, loops=False)
    with b.part(): [b.fill(path(p), GOLD, 5.2, a, .06, turn=50, edge=True, loops=False) for p, a in (("M54 34C44 8 14 4 14 20C14 34 36 38 54 34Z", 20), ("M54 34C64 8 94 4 94 20C94 34 72 38 54 34Z", -20))]
    with b.part(.5, 1.6): b.bead(54, 32, 17, 15, SUN, 0, "cut")
    return b


def tasks():
    b = Beads(); [b.wire([(x, 10), (x, 96)], 2.) for x in (16, 100)]; b.row([(5, 11), (111, 11)], 13, WOOD, "tube", h=11)
    for i, y in enumerate((37, 68, 99)): b.row([(4, y), (66, y)], 15.5, (BLUE, AMBER, VIOLET)[i], "tube", h=13); b.row([(74, y - 2), (83, y + 9), (105, y - 15)], 6, LEAF, h=7.6)
    return b


def meetings():
    b = Beads(); c = (59, 59)
    for k, col in enumerate((RUBY, SUN, TEAL, BLUE, VIOLET, CORAL)): x, y = polar(c, 43.5, k * 60 - 60); b.bead(x, y, 23, 23, col, 0, "oval")
    with b.part(.7, 3.): b.fill(disc(*c, 31), "#C98746", 5.7, bend=.0, turn=36, dome=.5, edge=WOOD, finish="opaque")
    with b.part(.45, 1.2):
        for k, a in enumerate((-60, 60, 180)): x, y = polar(c, 19, a); b.bead(x, y, 14, 10, MILK, a + 90, "tube")
        for a in (0, 120, 240): x, y = polar(c, 20, a); b.bead(x, y, 9, 9, AQUA, 0, "oval")
    return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("near", "within", "draw", "rr", "polar")}
JOBS = tuple(THINGS)


MARGIN = 1.5                                              # nothing comes nearer to the border of the sheet, or it would be cut


def draw(job, px, dark=0):
    b = THINGS[job](); y, x = np.nonzero(b.A > .1); room = min(x.min(), y.min(), N - 1 - x.max(), N - 1 - y.max()) / K
    if room < MARGIN: raise ValueError(f"{job}: only {room:.1f} from the border")
    return b.picture(px)


STYLE = dict(name="Strung Beads", has=JOBS, draw=draw, halo=.95)
