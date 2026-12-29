"""Strung Beads: small things threaded from glass beads on silver wire. Drawn with glassbeads.py. Needs numpy and Pillow."""
from glassbeads import *
from topiary import rr, polar

within = lambda pts: (lambda p: lambda x, y: bool(inside(p, np.array([[x, y]], F))[0]))(path(pts))


def phone():
    b = Beads(); b.wire([(36, 24), (36, 5)], 1.4, twist=True); b.row([(36, 24), (36, 7)], 8, TEAL, "tube", h=8); b.bead(36, 6, 10, 10, SUN, 0, "cut"); w = within(rr(32, 26, 76, 50, 2)); b.fill(rr(21, 15, 87, 106, 15), TEAL, 6, bend=.14, warp=True, pick=lambda x, y: CLEAR if w(x, y) else None)
    [b.bead(37.5 + 16.5 * i, 63.5 + 14 * j + (2 if i == 1 else 0), 12.5, 11.5, (CORAL if (i, j) == (0, 2) else SUN if (i, j) == (2, 2) else MILK), 0, "oval") for j in range(3) for i in range(3)]; return b


def messages():
    q = lambda p: turned(path(p), 30, (54, 54)); b = Beads(); w = within("M38 50L70 50L70 96L38 96Z"); e = within("M36 69L72 69L72 76L36 76Z"); r = lambda x, y: turned([(x, y)], -30, (54, 54))[0]
    b.fill(q("M44 27L64 27L65 36C68 42 82 44 82 58L82 97C82 104 79 107 72 107L36 107C29 107 26 104 26 97L26 58C26 44 40 42 43 36Z"), AQUA, 6, 30, .14, warp=True, pick=lambda x, y: RUBY if e(*r(x, y)) else CREAM if w(*r(x, y)) else None); b.row(q("M42 26C48 29 60 29 66 26"), 6, BLUE, h=7); b.fill(q("M46 5L62 5L63 23L45 23Z"), AMBER, 6, 30, .12, warp=True); return b


def mail():
    b = Beads(); f = [path("M4 28L54 66L104 28"), path("M6 92L40 58"), path("M102 92L68 58")]
    b.fill(rr(3, 22, 105, 92, 4), CREAM, 6, 0, .10, warp=True, pick=lambda x, y: BLUE if min(near(l, x, y) for l in f) < 3.2 else None); b.bead(54, 63, 27, 27, RUBY, 12, "cut"); return b


def near(l, x, y): d = even(l, 1.) - (x, y); return float(np.hypot(*d.T).min())


def camera():
    b = Beads(); b.wire("M8 44C-2 20 20 4 54 4C88 4 110 20 100 44", 1.6); b.fill("M35 38L41 18L67 18L73 38Z", JET, 6, bend=.10, warp=True); b.bead(87, 28, 16, 11, GOLD, 0, "tube"); b.bead(20, 28, 11, 9, GOLD, 0, "tube"); b.fill(rr(3, 32, 105, 99, 10), RUBY, 6, bend=.12, warp=True); b.coil(54, 67, 30, [JET, CLEAR, JET], 6.2, inner=13); b.bead(54, 67, 31, 31, BLUE, 0, "cut"); b.bead(18, 46, 12, 12, SUN, 0, "cut"); return b


def browser():
    c = (54, 48); L_ = [within(path(q) + (0, 4)) for q in ("M16 30C24 12 44 5 54 11C58 20 48 25 42 33C36 40 34 38 28 45C20 46 12 42 16 30Z", "M40 52C50 48 60 57 55 67C51 76 47 82 42 79C36 74 34 60 40 52Z", "M72 24C82 20 90 32 90 44C90 54 84 64 78 66C72 62 78 54 72 48C64 42 64 30 72 24Z")]; b = Beads()
    b.wire([(54, 95), (54, 103)], 3); b.row([(54, 94), (54, 103)], 7, GOLD, h=9); b.row([(26, 105), (82, 105)], 8, GOLD, "oval", h=10); b.row(arc(*c, 45.5, -66, 114), 6.4, GOLD); b.fill(disc(*c, 41), BLUE, 6, 24, .30, pick=lambda x, y: LEAF if any(w(x, y) for w in L_) else None, loops=False); [b.bead(*polar(c, 45, a), 9.5, 9.5, RUBY, 0, "cut") for a in (-66, 114)]; return b


def photos():
    b = Beads(); b.wire("M30 88C24 98 20 104 14 107", 2.4); b.wire("M78 88C84 98 88 104 94 107", 2.4); hill, front = within("M4 86L36 40L62 74L104 74L104 106L4 106Z"), within("M4 82C34 84 58 78 76 58C88 62 96 70 104 78L104 106L4 106Z")
    b.fill(disc(54, 51, 43, 36), "#6DB8F4", 5.8, 0, 0., plump=.25, round_=0, pick=lambda x, y: LEAF if front(x, y) else TEAL if hill(x, y) else None, loops=False); b.bead(70, 36, 17, 17, SUN, 0, "cut"); b.row(disc(54, 51, 46, 40), 14, GOLD, "oval", True, h=11); b.wire(disc(54, 6, 5, 4.5), 1.5); return b


def calendar():
    b = Beads(); b.fill("M8 32L100 32L102 102L6 102Z", MILK, 6, bend=.10, warp=True); b.fill(rr(4, 14, 104, 39, 4), RUBY, 6, bend=.10, warp=True); [(b.wire(disc(x, 13, 5.5, 10), 2.), b.bead(x, 24, 9, 9, GOLD, 0, "cut")) for x in (30, 78)]
    [b.bead(28 + 26 * i, 53 + 17.5 * j + (2 if i == 1 else 0), 13.5, 13.5, RUBY if (i, j) == (1, 1) else BLUE, 0, "cut" if (i, j) == (1, 1) else "oval") for j in range(3) for i in range(3)]; return b


def music():
    q = lambda p: turned((path(p) - (54, 52)) * .86 + (52, 57), 38, (54, 54)); b = Beads(); b.fill(q("M54 116C28 116 16 102 21 84C25 74 35 72 34 62C29 48 40 38 54 38C68 38 79 48 74 62C73 72 83 74 87 84C92 102 80 116 54 116Z"), AMBER, 5.8, 38, .20); b.coil(*q([(54, 66)])[0], 11, [RUBY, JET], 5); b.row(q([(54, 58), (54, 6)]), 5.6, "#8A4A22", "tube", h=13); b.fill(q("M44 6L64 6L66 -14L42 -14Z"), JET, 5.6, 38, .05, warp=True)
    b.row(q([(42, 98), (66, 98)]), 5.4, JET, "tube", h=6.5); [b.wire(q([(x, 98), (54 + (x - 54) * .8, -8)]), 1., "#F2F5FA") for x in (49, 54, 59)]; [b.bead(*q([(x, y)])[0], 7.5, 7.5, GOLD, 0, "cut") for x in (39, 69) for y in (-9, 1)]; return b


def weather():
    b = Beads(); c = (72, 36)
    for k in range(12): a = k * 30; b.wire([polar(c, 18, a), polar(c, 33, a)], 1.); b.bead(*polar(c, 27.4, a), 10, 6, AMBER, a, "tube")
    b.coil(*c, 21, SUN, 5.8, core=SUN)
    for x, y in ((25, 94), (52, 99), (79, 94)): b.wire([(x, 66), (x, y - 7)], 1.2); b.bead(x, y - 15, 5.5, 5.5, CLEAR, 90); b.bead(x, y, 19, 14, BLUE, 90, "drop", light=1.1)
    b.fill("M8 62L30 40L60 34L96 52L98 74L10 74Z", MILK, 6, loops=False); b.coil(84, 61, 18.5, MILK, 6); b.coil(20, 61, 17.5, MILK, 6); b.coil(49, 53, 25, MILK, 6); b.row("M18 77C40 81 66 81 86 77", 6, MILK, wire=False); return b


def settings():
    q = lambda p: turned(path(p) * .93 + (3, 6), 42, (54, 54)); b = Beads(); b.fill(q("M46 38L62 38L62 84L46 84Z"), STEEL, 5.6, 42, .20, loops=True); b.fill(q("M43 -8L46 8L54 14L62 8L65 -8C78 -2 82 14 76 26C72 35 66 40 60 42L48 42C42 40 36 35 32 26C26 14 30 -2 43 -8Z"), STEEL, 5.6, 42, .16); b.coil(*q([(54, 97)])[0], 20, STEEL, 5.6, inner=8.5)
    c = (82, 80); h = [polar(c, 25, k * 60 + 8) for k in range(6)]; b.fill(h, GOLD, 5.6, 8, .10, holes=[disc(*c, 9.5)], loops=False); b.row(disc(*c, 9.8), 5, AMBER, closed=True); return b


def coffee():
    b = Beads(); p = "M15 31C7 24 22 15 12 3"; b.wire(p, 1.1); b.row(p, 6, [CLEAR, MILK], wire=False); b.wire("M76 36C106 28 108 46 100 84", 3); b.row("M78 36C104 30 105 48 99 82", 9, JET, "tube", h=10); b.bead(27, 41, 25, 13, COPPER, 34, "tube"); b.fill("M28 30L80 30L73 63L35 63Z", COPPER, 6, bend=.14, warp=True); b.fill("M34 68L74 68L85 105L23 105Z", COPPER, 6, bend=.14, warp=True); b.row("M33 65C44 69 64 69 75 65", 6.6, JET, h=7.5); b.fill("M40 17L68 17L80 31L28 31Z", COPPER, 6, bend=.14, warp=True, loops=False); b.bead(54, 11.5, 14, 14, RUBY, 0, "cut"); return b


def pets():
    b = Beads(); w = within("M0 34L108 34L108 110L0 110Z"); b.fill("M30 12C30 20 4 30 4 60C4 88 26 106 54 106C82 106 104 88 104 60C104 30 78 20 78 12Z", CLEAR, 6, bend=.12, pick=lambda x, y: "#58B4E8" if w(x, y) else None); b.row(disc(54, 12, 29, 6), 6.4, BLUE, closed=True)
    [b.bead(84, 65 + s * 11, 27, 15, RUBY, s * 48, "oval") for s in (-1, 1)]; [b.bead(x, y, 17, 11, RUBY, a, "oval") for x, y, a in ((40, 44, -38), (52, 44, -20))]; b.bead(48, 88, 15, 9, RUBY, 40, "oval"); b.fill("M12 65C18 50 32 43 47 45C62 47 71 56 77 65C70 77 58 86 43 87C28 87 16 78 12 65Z", AMBER, 5.7, 90, .16, loops=False); b.bead(26, 60, 10, 10, MILK, 0, "oval"); b.bead(25.5, 60, 6, 6, JET, 0, "oval"); [b.bead(x, y, r, r, MILK, 0, "oval") for x, y, r in ((17, 46, 5.5), (23, 35, 7))]; return b


THINGS = {n: f for n, f in list(globals().items()) if getattr(f, "__module__", "") == __name__ and callable(f) and n not in ("near", "within", "draw")}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="Strung Beads", has=JOBS, draw=draw, halo=.95)
