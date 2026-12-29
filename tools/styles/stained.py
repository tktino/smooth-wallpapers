"""Stained Glass, drawn anew: things a glazier builds. Lamps, lanterns, hanging birds, boxes and frames of leaded panes, with the light falling through. No church window, no letters, no known maker's lamp."""
import math
import numpy as np
from glazier import *


def foot(b, x0, x1, y0, y1, lights=()):
    """A wooden board with a molded edge; the glass above throws its colors on it."""
    b.solid(box(x0 + 2, y0, x1 - 2, y0 + (y1 - y0) * .45), "wood", "#B06E3A", 1.4); [b.cast(p, c, .8, 3) for p, c in lights]; b.solid(box(x0, y0 + (y1 - y0) * .38, x1, y1), "wood", "#8A4E28", 2.2); [b.cast(p, c, .4, 3.4) for p, c in lights]


def phone(top=VIOLET, ends="#6A3BE0"):
    b = Work(); foot(b, 8, 100, 91, 102, [(box(18, 88, 44, 102), RUBY), (box(44, 88, 64, 102), HONEY), (box(64, 88, 90, 102), RUBY)]); L = (54, 66, 34, .55)
    b.solid("M40 30L40 22L34 22L34 14L38 14L42 18L66 18L70 14L74 14L74 22L68 22L68 30Z"); b.pane("M38 30L70 30C72 38 74 44 78 50L30 50C34 44 36 38 38 30Z", ORANGE, 2.2, lamp=L)
    b.pane("M30 50L54 50L54 92L12 92C14 74 22 64 30 50Z", RUBY, 2.2, 60, L); b.pane("M78 50L54 50L54 92L96 92C94 74 86 64 78 50Z", RUBY, 2.2, 120, L); b.lead("M38 30L70 30C74 44 94 66 96 92L12 92C14 66 34 44 38 30Z", 3.4, True); b.set()
    b.solid(disc(54, 69, 20)); b.pane(disc(54, 69, 17.4), MILK, 1.6, 20, (54, 69, 20, .35), milk=.5); b.set()
    for i in range(9): a = math.radians(-240 + 33 * i); x, y = 54 + 11.6 * math.cos(a), 69 + 11.6 * math.sin(a); b.solid(disc(x, y, 2.7), "dark", "#4A1830", .8)
    b.pane(disc(54, 69, 5.6), AMBER, 1.8); b.set()
    b.pane("M26 12C38 3 70 3 82 12L80 22C68 15 40 15 28 22Z", top, 2.2, 5); b.pane("M26 11C16 9 5 14 4 25C3 33 6 37 12 37L28 34C31 32 30 27 28 22Z", ends, 2.2, 80, (15, 24, 14, .4)); b.pane("M82 11C92 9 103 14 104 25C105 33 102 37 96 37L80 34C77 32 78 27 80 22Z", ends, 2.2, 100, (93, 24, 14, .4))
    b.lead("M26 11C38 3 70 3 82 11C92 9 103 14 104 25C105 33 102 37 96 37L80 34C77 32 78 27 80 22C68 15 40 15 28 22C30 27 31 32 28 34L12 37C6 37 3 33 4 25C5 14 16 9 26 11Z", 3.2, True); return b


def messages():
    b = Work(); b.chain(56, 7, 56, 44); b.tube(arc(56, 5, 3), 1.4)
    b.pane("M46 44C34 34 26 22 25 6C38 10 50 20 58 36Z", TEAL, 2.2, 55, lit=.85); b.lead("M46 44C34 34 26 22 25 6C38 10 50 20 58 36Z", 2.8, True); b.set()
    b.pane("M74 58L104 52L90 64Z", VIOLET, 2.2, 0); b.pane("M74 62L90 64L102 78L70 70Z", LILAC, 2.2, 30); b.pane("M36 38C48 38 64 46 78 58L70 70C56 62 44 58 34 58C28 52 28 42 36 38Z", AQUA, 2.2, 30, (50, 50, 20, .3)); b.pane("M34 58C44 58 56 62 70 70C60 80 38 80 28 66C28 62 30 60 34 58Z", ORANGE, 2.2, 20, (46, 68, 16, .5))
    b.pane("M36 38C24 34 14 42 15 52C17 62 24 66 28 66C28 62 30 60 34 58C28 52 28 42 36 38Z", RUBY, 2.2, 80); b.solid("M16 46L4 53L16 55Z", "brass", None, 1.6); b.solid(disc(23, 47, 2.2), "dark", "#1C1826", .8); b.solid(disc(22.3, 46.2, .7), "paper", own=.4)
    b.lead("M36 38C48 38 64 46 74 57L104 52L90 64L102 78L70 70C60 80 38 80 28 66C24 66 17 62 15 52C14 42 24 34 36 38Z", 3., True); b.set()
    w = ("M44 50C46 34 56 16 76 6C74 18 70 24 66 32Z", "M44 50L66 32C74 24 84 18 98 16C92 28 84 34 74 40Z", "M44 50L74 40C82 37 90 36 98 38C88 50 62 62 44 50Z"); [b.pane(p, c, 2.2, a, (52, 46, 30, .3)) for p, c, a in zip(w, (GREEN, LIME, TEAL), (-60, -40, -15))]; b.lead("M44 50C46 34 56 16 76 6C74 18 71 23 66 32C74 24 84 18 98 16C92 28 84 34 74 40C82 37 90 36 98 38C88 50 62 62 44 50Z", 3., True); b.set()
    o = (24, 88); r = lambda p: turned(p, -9, o); b.tube([(6, 54), (14, 66), (22, 78)], 1.1, "brass", "#C22038"); b.pane(r(box(5, 75, 43, 101)), MILK, 2.4, 0, (24, 88, 22, .2), milk=.7); b.lead(r([(5, 75), (24, 90), (43, 75)]), 1.8); b.lead(r(box(5, 75, 43, 101)), 3., True); b.set(); b.pane(disc(24, 89.5, 4.6), RUBY, 1.8); return b


def mail():
    b = Work()
    def letter(cx, cy, w, h, a, tint, seal):
        r = lambda p: turned(p, a, (cx, cy)); q = box(cx - w, cy - h, cx + w, cy + h); b.pane(r(q), tint, 2.2, a, (cx, cy, 30, .2), milk=.7); b.pane(r([(cx - w, cy - h), (cx + w, cy - h), (cx, cy + h * .25)]), tint, 2., a + 90, milk=.7, lit=1.06); b.lead(r(q), 3., True); b.set(); b.pane(disc(*r([(cx, cy + h * .2)])[0], 5), seal, 1.8); b.set()
    letter(66, 33, 33, 23, 12, "#BFE6F4", VIOLET); letter(43, 35, 34, 24, -7, MILK, RUBY)
    c = np.array([54., 98.]); an = np.radians(np.linspace(-172, -8, 6)); R = 47
    for i, col in enumerate((RUBY, AMBER, ORANGE, AMBER, RUBY)):
        a0, a1 = an[i], an[i + 1]; am = (a0 + a1) / 2; p0, p1 = c + R * np.array([math.cos(a0), math.sin(a0) * .92]), c + R * np.array([math.cos(a1), math.sin(a1) * .92]); top = c + (R + 8) * np.array([math.cos(am), math.sin(am) * .92]); t = np.linspace(0, 1, 16)[:, None]; e = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * (2 * top - (p0 + p1) / 2) + t * t * p1; i0, i1 = c + 11 * np.array([math.cos(a0), math.sin(a0)]), c + 11 * np.array([math.cos(a1), math.sin(a1)]); b.pane(np.concatenate([[i0], e, [i1]]), col, 2.4, math.degrees(am), (54, 82, 34, .5)); b.lead(e, 3.4)
    b.pane(arc(54, 98, 11, -180, 0), HONEY, 2.6, 0, (54, 94, 12, .5)); b.set(); b.solid(box(4, 96, 104, 101), turn="h"); [b.cast(disc(x, 97, 9, 3), c, .42, 2.6) for x, c in ((16, RUBY), (33, AMBER), (54, HONEY), (75, AMBER), (92, RUBY))]; [b.ball(x, 103, 3.4) for x in (12, 96)]; return b


def camera():
    b = Work(); [b.tube([(54, 66), p], 5, "wood") for p in ((54, 104),)]; [(b.tube([(q, 70), p], 5.4, "wood"), b.ball(p[0], p[1], 3)) for q, p in ((36, (20, 103)), (72, (88, 103)))]; b.ball(54, 104, 3)
    b.pane("M14 26L24 17L102 17L92 26Z", LIME, 2.2, 0); b.pane("M92 26L102 17L102 66L92 76Z", "#0A6E48", 2.2, 90, lit=.85); b.set(); b.solid("M38 24L38 10L42 6L66 6L70 10L70 24Z", "brass", None, 2); b.pane(box(44, 10.5, 64, 19.5), HONEY, 1.8, 0, (54, 15, 9, .6)); b.set(); b.ball(86, 18, 4)
    L = (53, 50, 34, .4); c = (53, 51); q = box(14, 26, 92, 76); m = [(53, 26), (92, 51), (53, 76), (14, 51)]
    for i, col in enumerate((GREEN, TEAL, GREEN, TEAL)): b.pane([c, m[i - 1], q[i], m[i]], col, 2.2, 45 + 90 * i, L)
    b.lead(q, 3.4, True); [b.solder(*p, 2.6) for p in q]; b.set(); b.solid(disc(*c, 25)); b.dim(disc(c[0] + 2, c[1] + 2, 21.5), .6, .8); b.solid(disc(*c, 21.4), "dark", "#241C2C", 1)
    b.pane(disc(*c, 19.4), "#5A48E0", 1.4, 0, (48, 44, 17, .75), streak=.3); y, x = np.mgrid[0:N, 0:N].astype(F) / K; r = np.hypot(x - c[0], y - c[1]); on = step(19, 18.4, r); rings = np.sin(r * 1.9 + .8 * np.sin(np.arctan2(y - c[1], x - c[0]) + 1)) * on * step(3, 6, r); b.C += (rings * .10)[..., None] * np.array([.8, .9, 1.4], F); b.C *= (1 - .55 * step(6.5, 5.2, r) * on)[..., None]        # spun glass: rings around the place where the rod sat
    b.C += (step(1, .6, np.hypot((x - 45.5) / 5.4, (y - 42.5) / 3.6)) * .7 + step(1, .5, np.hypot(x - 61, y - 60) / 2.6) * .45)[..., None]; b.set(); return b


def photos():
    b = Work(); at = lambda x, y: np.array([x, 57 + (y - 57) * (1.0 - .22 * (1 - abs(x - 54) / 49))])
    def q(pts): p = path(pts); fine = np.concatenate([np.linspace(p[i], p[(i + 1) % len(p)], 6, endpoint=False) for i in range(len(p))]) if len(p) < 12 else p; return np.array([at(*v) for v in fine])
    wood = lambda x0, x1: b.solid(q(box(x0, 9, x1, 104)), "wood", "#A8622F", 2.6, ang=90); wood(4, 53.4); wood(54.6, 104); A, Z = 10, 48.6; B, Y = 59.4, 98; S = (30, 38, 30, .5); no = dict(solder=False)
    b.pane(q(box(A, 15, Z, 98)), "#FFB37A", 0, 10, S); b.pane(q(box(B, 15, Y, 98)), "#FF9FA8", 0, 5, S)
    b.pane(disc(30, 38, 11.5), HONEY, 2.2, 0, (30, 38, 12, .7)); [b.lead(p, 2.) for p in ([at(30, 26), at(30, 15)], [(41, 40), at(Z, 44)], [(19, 40), at(A, 46)])]
    for x0, x1, c, y0, k, y1, low in ((A, Z, VIOLET, 66, (50, 52), 64, 98), (B, Y, VIOLET, 62, (44, 46), 58, 98), (A, Z, GREEN, 80, (71, 74), 82, 98), (B, Y, LIME, 82, (71, 69), 76, 98)):
        h = path(f"M{x0} {y0}C{x0+12} {k[0]} {x1-12} {k[1]} {x1} {y1}"); b.pane(np.array([at(*v) for v in np.concatenate([h, np.stack([np.linspace(x1, x0, 9), np.full(9, low)], 1)])]), c, 0, 10 if c == VIOLET else 170); b.lead(np.array([at(*v) for v in h]), 2.2); b.set()
    b.lead([(81, 78), (81, 50)], 3.6); b.set(); b.pane("M70 46C64 38 70 24 81 21C92 22 98 36 92 46C88 54 74 54 70 46Z", GREEN, 2.4, 60, (80, 36, 14, .35)); b.lead("M81 52C80 42 82 34 86 28", 1.8); b.set()
    [b.lead(q(box(x0, 15, x1, 98)), 2.6, True) for x0, x1 in ((A, Z), (B, Y))]; b.set(); [b.solid(box(51, y, 57, y + 9), turn="v") for y in (28, 76)]; return b


def calendar():
    b = Work(); foot(b, 2, 106, 92, 102, [(box(10, 90, 40, 104), HONEY), (box(40, 90, 70, 104), AQUA), (box(70, 90, 96, 104), LILAC)]); b.pane("M92 20L104 92L98 92Z", WINE, 2., 90, lit=.8); b.set(); L = (54, 62, 44, .25)
    X = lambda t, y: 54 + (t - .5) * (76 + (y - 18) / 74 * 16); g = lambda i, j: (X(i / 3, (42, 67, 92)[j]), (42, 67, 92)[j]); b.pane([(X(0, 18), 18), (X(1, 18), 18), (X(1, 42), 42), (X(0, 42), 42)], RUBY, 2.4, 0, (54, 30, 40, .35))
    for j in range(2):
        for i in range(3): today = (i, j) == (1, 1); b.pane([g(i, j), g(i + 1, j), g(i + 1, j + 1), g(i, j + 1)], ((MILK, "#CDEEDC", MILK), ("#CDE6FA", AMBER, "#EBD6FA"))[j][i], 2.2, 80 + 20 * i, (54, 80, 13, .75) if today else L, milk=0 if today else .6)
    b.lead([(X(0, 18), 18), (X(1, 18), 18), (X(1, 92), 92), (X(0, 92), 92)], 3.6, True); b.set()
    for x in (34, 74): b.solid(disc(x, 27, 3), "dark", "#3A1020", .8); b.tube(f"M{x} 27C{x-9} 26 {x-9} 6 {x} 6C{x+7} 6 {x+7} 14 {x+4} 18", 3.2)
    return b


def music():
    b = Work(); b.tube("M62 52C84 44 100 54 96 68C94 76 88 78 80 80", 7.5); b.solid(disc(60, 80, 34, 7), "dark", "#2A2230", 1.4); b.solid(disc(60, 80, 11, 2.6), "plain", RUBY, .8)
    b.solid("M18 82L100 82L104 88L104 102L14 102L14 88Z", "wood", "#9A5426", 2.4); b.cast("M20 80L50 80L46 92L16 92Z", RUBY, .7, 4); b.cast("M50 80L76 80L74 92L46 92Z", HONEY, .7, 4); b.solid(box(12, 100, 106, 105), "wood", "#7A4020", 1.6); b.pane(box(28, 88, 90, 98), TEAL, 2, 0, (59, 93, 26, .4)); b.set(); b.tube([(102, 92), (107, 92)], 2.4)
    c = np.array([61., 51.]); o = np.array([44., 38.]); n = 8; P = lambda a, r: o + r * np.array([math.cos(a) * 40, math.sin(a) * 34]); cols = (ORANGE, RUBY, RUBY, ORANGE, AMBER, HONEY, HONEY, AMBER)
    for i in range(n):
        a0, a1 = math.tau * (i - .5) / n + .2, math.tau * (i + .5) / n + .2; am = (a0 + a1) / 2; p0, p1 = P(a0, .9), P(a1, .9); top = P(am, 1.03); t = np.linspace(0, 1, 16)[:, None]; e = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * (2 * top - (p0 + p1) / 2) + t * t * p1; i0, i1 = (c + 8.5 * np.array([math.cos(a), math.sin(a) * .9]) for a in (a0, a1)); b.pane(np.concatenate([[i0], e, [i1]]), cols[i], 2.2, math.degrees(am), (*c, 30, .6), lit=.98 if math.sin(am) < .3 else 1.1, solder=False); b.lead(e, 3.2)
    b.set(); b.solid(disc(61, 51, 9.6, 8.8)); b.solid(disc(61.4, 51.4, 7.2, 6.4), "dark", "#3A1420", 1.2); return b


def browser():
    b = Work(); c = (52., 45.); R = 37
    b.tube(arc(*c, R + 6, -62, 118), 4.2); b.solid("M48 88L60 88L63 94L45 94Z"); b.solid("M34 94L74 94L82 103L26 103Z", "wood", "#9A5426", 2.4); b.cast(disc(54, 97, 17, 3.4), AQUA, .5, 3); t = 28; r = lambda p: turned(p, t, c); ball = (*c, R); L = (*c, 30, .45)
    ax = [np.array(c) + (R + 7) * np.array([math.sin(math.radians(t)) * s, -math.cos(math.radians(t)) * s]) for s in (1, -1)]; g = dict(ball=ball, solder=False); inside = lambda p: np.array(c) + (path(p) - c) * np.minimum(1, (R - .2) / np.maximum(np.hypot(*(path(p) - c).T), 1e-3))[:, None]
    b.pane(disc(*c, R), AQUA, 0, 30, L, **g); [b.lead(r(p), 1.9) for p in (arc(*c, R * .42, 90, 270, R), arc(*c, R * .55, -90, 90, R), arc(*c, R, 0, 180, R * .16))]; b.set()
    for p, col, a in (("M22 22C30 12 44 6 52 12C60 18 50 24 48 32C46 40 34 38 30 46C24 50 12 44 10 36C12 30 16 26 22 22Z", GREEN, 40), ("M66 30C76 24 86 30 92 38C92 52 88 62 78 72C70 70 72 60 66 54C58 50 56 36 66 30Z", LIME, 100), ("M30 58C40 52 50 58 50 66C48 74 44 80 38 80C28 76 24 64 30 58Z", GREEN, 60)): b.pane(inside(p), col, 2.4, a, L, **g)
    b.lead(disc(*c, R), 3.6, True); b.set(); [b.ball(*p, 3.4) for p in ax]; return b


def weather():
    b = Work(); b.tube("M54 50L54 92C54 104 72 104 72 93", 4.4, "wood", "#A8622F"); b.tube([(54, 14), (54, 3)], 2.6); b.ball(54, 4, 2.8); xs = [4, 22, 42, 66, 86, 104]; ys = [58, 52, 50, 50, 52, 58]; cols = ("#2F9AF0", MILK, AMBER, MILK, "#2F9AF0"); top = np.array([54., 12.]); L = (54, 40, 34, .35)
    rib = lambda x, y: (lambda t: (1 - t) ** 3 * top + 3 * t * (1 - t) ** 2 * np.array([54 + (x - 54) * .62, 12.5]) + 3 * t * t * (1 - t) * np.array([x - (54 - x) * .02, 12 + (y - 12) * .55]) + t ** 3 * np.array([x, y]))(np.linspace(0, 1, 22)[:, None])
    for i in range(5):
        a, z = rib(xs[i], ys[i]), rib(xs[i + 1], ys[i + 1]); t = np.linspace(0, 1, 14)[1:-1, None]; m = (a[-1] + z[-1]) / 2 + [0, -10]; e = (1 - t) ** 2 * a[-1] + 2 * t * (1 - t) * m + t * t * z[-1]; b.pane(np.concatenate([a, e, z[::-1]]), cols[i], 2.3, 60 + 15 * i, (54, 36, 22, .6) if i == 2 else L, milk=.6 if i % 2 else 0, solder=False); b.lead(np.concatenate([a[-1:], e, z[-1:]]), 3.2)
    b.lead(rib(xs[0], ys[0]), 3.2); b.lead(rib(xs[-1], ys[-1]), 3.2); [b.solder(x, y, 2.4) for x, y in zip(xs, ys)]; b.solder(54, 12, 3.4); b.set()
    for x, y, l in ((8, 60, 12), (27, 54, 20), (84, 54, 21), (101, 60, 12)): b.chain(x, y, x, y + l, r=1.2); q = y + l; b.pane(f"M{x} {q}C{x+2} {q+5} {x+5.5} {q+8} {x+5.5} {q+12}C{x+5.5} {q+19} {x-5.5} {q+19} {x-5.5} {q+12}C{x-5.5} {q+8} {x-2} {q+5} {x} {q}Z", (SKY, AQUA)[l > 15], 2.2, 80, (x, q + 11, 7, .5), solder=False)
    return b


def wheel(b, x, y, r, teeth, cols, turn_=0., hub=.24):
    p = []
    for i in range(teeth):
        a = math.tau * i / teeth + turn_; w = math.tau / teeth
        for d, q in ((-.30, .86), (-.20, 1.0), (.20, 1.0), (.30, .86)): p.append((x + r * q * math.cos(a + d * w), y + r * q * math.sin(a + d * w)))
    b.solid(p, "brass", None, 1.8); b.dim(disc(x, y, r * .74), .5, .8); n = len(cols)
    for i, c in enumerate(cols): a0, a1 = 360 * i / n + math.degrees(turn_), 360 * (i + 1) / n + math.degrees(turn_); b.pane(joined(arc(x, y, r * .72, a0, a1), arc(x, y, r * hub, a1, a0)), c, 2.2, (a0 + a1) / 2, (x, y, r * .7, .5)); b.solder(*arc(x, y, r * .72, a0, a0 + 1)[0], 1.9)
    b.set(); b.solid(disc(x, y, r * (hub + .05)), "brass", None, 1.6); b.pane(disc(x, y, r * hub * .72), HONEY if cols[0] != AMBER else VIOLET, 1.6); b.set()


def settings():
    b = Work(); b.tube([(41, 41), (41, 104)], 4.2, "brass", "#B98430"); b.tube([(41, 78), (81, 78)], 3.4, "brass", "#B98430"); b.solid("M22 100L60 100L64 106L18 106Z", "wood", None, 2); b.cast(disc(41, 103, 14, 2), AMBER, .5, 2.6)
    wheel(b, 41, 41, 38, 10, (AMBER, RUBY) * 3, .1); wheel(b, 83, 79, 22, 7, (TEAL, LIME, TEAL, LIME), .32, .28); return b


def plants():
    b = Work(); L = (54, 50, 40, .2); b.pane("M24 34L54 12L84 34L96 74L82 98L26 98L12 74Z", "#BFF0DC", 2, 80, L, lit=.95); [b.lead(p, 1.5) for p in ([(24, 34), (54, 44)], [(84, 34), (54, 44)])]; b.set()
    b.solid("M14 78C26 72 40 76 54 73C70 71 84 76 94 78L82 98L26 98Z", "dark", "#6A4028", 2); [b.solid(disc(x, y, r, r * .8), "plain", c, r) for x, y, r, c in ((28, 86, 4, "#E8D8B8"), (39, 90, 3.4, "#C9B8D8"), (71, 88, 4.2, "#F0E0C0"), (82, 84, 3.2, "#B8D0D8"))]
    leaf = lambda x, y, tx, ty, w, c: (lambda d, n: b.pane(f"M{x} {y}C{x+d[0]*.3+n[0]} {y+d[1]*.3+n[1]} {x+d[0]*.75+n[0]} {y+d[1]*.75+n[1]} {tx} {ty}C{x+d[0]*.75-n[0]} {y+d[1]*.75-n[1]} {x+d[0]*.3-n[0]} {y+d[1]*.3-n[1]} {x} {y}Z".replace("e-", "0"), c, 2., math.degrees(math.atan2(d[1], d[0])), ((x + tx) / 2, (y + ty) / 2, 18, .35), solder=False).lead([(x, y), (x + d[0] * .8, y + d[1] * .8)], 1.4))((tx - x, ty - y), (-(ty - y) / math.hypot(tx - x, ty - y) * w, (tx - x) / math.hypot(tx - x, ty - y) * w))
    leaf(52, 78, 20, 46, 9, GREEN); leaf(56, 78, 82, 48, 8, GREEN); b.set(); leaf(54, 80, 34, 3, 11, LIME); leaf(56, 80, 82, 8, 11, "#2FB84A"); b.set(); leaf(54, 82, 56, 34, 9, LIME); b.set()
    G = ("M12 74L24 34L40 46L36 80Z", "M96 74L84 34L68 46L72 80Z", "M12 74L36 80L40 98L26 98Z", "M96 74L72 80L68 98L82 98Z", "M36 80L72 80L68 98L40 98Z", "M40 46L68 46L72 80L36 80Z"); [b.pane(p, "#D2F6EA", 2.4, 60 + 30 * i, clear=.88, lit=1.1) for i, p in enumerate(G)]; b.lead("M24 34L12 74L26 98L82 98L96 74L84 34", 3.6); b.set(); b.solid(box(20, 97, 88, 103), turn="h"); b.cast(box(30, 96, 78, 104), GREEN, .4); return b


def bank():
    b = Work(); b.solid("M8 46C6 22 14 8 26 6L82 6C94 8 102 22 100 46Z", "brass", None, 2.4); D = (54, 44, 40, .5)
    for p, c in (("M13 44C12 24 18 12 28 11L36 11L36 44Z", VIOLET), (box(36, 11, 72, 44), LILAC), ("M72 11L80 11C90 12 96 24 95 44L72 44Z", VIOLET)): b.pane(p, c, 2.4, 90, D)
    b.set(); b.solid("M10 40L98 40L98 56L10 56Z", "dark", "#3A2040", 1)
    for x, y, r, q, a, mark in ((22, 41, 10, .95, 0, 0), (89, 44, 9, .5, 70, 0), (72, 32, 11, .92, 0, "leaf"), (38, 33, 11, .55, -28, 0), (54, 43, 10, .45, 8, 0), (83, 49, 10, .38, -8, 0), (30, 50, 11, .36, 6, 0), (45, 46, 12, .94, 0, "star"), (66, 48, 11, .5, 24, 0)):
        g = lambda k, d=0.: turned(disc(x, y + d, r * k, r * k * q), a, (x, y)); b.solid(g(1, 2.2), "brass", "#A8741C", .8); b.solid(g(1), "brass", "#F2B62E", 1.4); b.pane(g(.74), HONEY, 1.3, 0, (x, y, r, .55), solder=False); b.set()
        if mark == "star": b.solid([(x + (5.6 if i % 2 == 0 else 2.5) * math.sin(math.pi * i / 5), y - (5.6 if i % 2 == 0 else 2.5) * math.cos(math.pi * i / 5)) for i in range(10)], "brass", "#C07A14", .8)
        if mark == "leaf": b.solid(f"M{x-4} {y+5}C{x-6} {y-3} {x} {y-6} {x+5} {y-6}C{x+6} {y+1} {x+2} {y+5} {x-4} {y+5}Z", "brass", "#C07A14", .8)
    b.solid("M6 52L102 52L97 100L11 100Z", "brass", None, 2.4); b.cast(box(20, 50, 88, 58), HONEY, .5, 1.4); L = (54, 58, 40, .45)
    for p, c, a in (("M12 58L39 58L39 77L14 77Z", VIOLET, 20), ("M39 58L69 58L69 77L39 77Z", RUBY, 0), ("M69 58L96 58L94 77L69 77Z", VIOLET, 160), ("M14 77L39 77L39 95L16 95Z", WINE, 160), ("M39 77L69 77L69 95L39 95Z", VIOLET, 0), ("M69 77L94 77L92 95L69 95Z", WINE, 20)): b.pane(p, c, 2.4, a, L)
    b.set(); b.solid("M44 50L64 50L64 72C64 80 44 80 44 72Z", "brass", "#F0BE4A", 2.2); b.solid(joined(arc(54, 61, 3.4, 130, 410), [(57, 72), (51, 72)]), "dark", "#2A1A24", .6); [b.ball(x, 102, 4) for x in (18, 90)]; return b


# ---- Maps to flights
def ring(b, x, y, r=3.4, w=1.6): b.tube(arc(x, y, r), w)
def star(x, y, r, k=.45, n=5, a=0): return np.array([(x + r * (1 if i % 2 == 0 else k) * math.sin(math.pi * i / n + a), y - r * (1 if i % 2 == 0 else k) * math.cos(math.pi * i / n + a)) for i in range(2 * n)])
def bead(b, x, y, r, c, ry=None, w=2.): b.pane(disc(x, y, r, ry), c, w, 30, (x - r * .2, y - r * .2, r, .5), ball=(x, y, r * 1.1), solder=False); b.set()


def maps():
    b = Work(); b.solid("M34 98L74 98L80 105L28 105Z", "wood", None, 2); b.cast(disc(54, 101, 16, 3), ROSE, .45, 3); b.solid(box(51, 6, 57, 99), "wood", "#A8622F", 1.6, "v", 90); b.ball(54, 6, 4.4)
    b.glass("M16 12L82 12L103 24L82 36L16 36Z", [(None, HONEY, 5), (box(0, 0, 38, 40), ORANGE, 5), (box(82, 0, 110, 40), ORANGE, 5)], ["M38 8L38 40", "M82 8L82 40"])
    b.glass("M94 41L28 41L6 53L28 65L94 65Z", [(None, AQUA, 175), (box(70, 40, 100, 66), TEAL, 175), (box(0, 40, 28, 66), TEAL, 175)], ["M70 38L70 68", "M28 38L28 68"])
    b.glass("M24 70L76 70L95 81L76 92L24 92Z", [(None, ROSE, 5), (box(0, 68, 42, 96), LILAC, 5), (box(76, 68, 100, 96), LILAC, 5)], ["M42 66L42 96", "M76 66L76 96"]); return b


def clock():
    b = Work(); foot(b, 2, 106, 92, 102, [(disc(24, 97, 16, 6), VIOLET), (disc(54, 97, 12, 6), HONEY), (disc(84, 97, 16, 6), VIOLET)]); q = "M5 92C5 76 18 74 22 52C26 24 38 10 54 10C70 10 82 24 86 52C90 74 103 76 103 92Z"
    b.glass(q, [(None, VIOLET, 80), (box(38, 60, 70, 95), LILAC, 90), (box(20, 0, 88, 40), LILAC, 20)], ["M38 60L38 94", "M70 60L70 94", "M30 40L10 34", "M78 40L98 34"], (54, 60, 46, .4)); b.solid(disc(54, 42, 28)); b.pane(disc(54, 42, 24.6), MILK, 1.6, 20, (54, 42, 26, .3), milk=.6); b.set()
    for i in range(12): a = math.tau * i / 12; b.solid(disc(54 + 20 * math.sin(a), 42 - 20 * math.cos(a), 2.3 if i % 3 == 0 else 1.4), "dark", "#3A1C5A", .6)
    b.tube([(54, 42), (43, 34)], 3.4, "dark", "#2C2440"); b.tube([(54, 42), (66, 27)], 2.6, "dark", "#2C2440"); b.ball(54, 42, 3); b.tube([(54, 71), (57, 80)], 1.8); bead(b, 58, 83, 6.4, HONEY); return b


def video():
    b = Work(); c = (40, 58); ys = (24, 48, 70, 94)
    for i, col in enumerate((ROSE, HONEY, AQUA)): b.pane([(38, 53 + 3.6 * i), (38, 56.6 + 3.6 * i), (3, ys[i + 1]), (3, ys[i])], col, 0, 0, (40, 58, 34, .6))
    [b.lead([(38, 53 + 3.6 * i), (3, ys[i])], 2.2) for i in (1, 2)]; b.lead([(38, 53), (3, 24), (3, 94), (38, 64)], 3, True, True); b.set()
    b.solid("M66 28L64 14L60 10L92 10L88 14L86 28Z", "brass", None, 2, "v"); b.solid(box(70, 4, 82, 10), turn="v"); b.solid(box(36, 49, 50, 68), turn="h"); b.solid(box(33, 46, 39, 71), "brass", None, 2, "h"); b.solid(box(46, 26, 106, 92), "brass", None, 2.4)
    b.glass(box(50, 32, 102, 86), [(None, BLUE, 60), (box(50, 32, 76, 59), VIOLET, 30), (box(76, 59, 104, 90), VIOLET, 30)], ["M76 30L76 90", "M48 59L104 59"], (76, 59, 30, .5)); b.solid(disc(76, 59, 16)); b.pane(disc(76, 59, 13), AMBER, 1.6, 80, (76, 62, 13, .7)); b.set(); b.pane("M76 48C83 56 83 67 76 69C69 67 69 58 76 48Z", HONEY, 1.4, 90, (76, 62, 8, .8), solder=False); b.set(); b.solid(box(42, 90, 108, 96), "wood"); b.cast(disc(75, 92, 24, 3), VIOLET, .5, 3); [b.ball(x, 100, 4) for x in (52, 98)]; return b


def files():
    b = Work(); b.solid(box(14, 6, 94, 102), "wood", "#A8622F", 2.6, ang=90); b.solid(box(9, 3, 99, 10), "wood", "#8A4E28", 2); b.solid(box(9, 97, 99, 104), "wood", "#8A4E28", 2); [b.solid(box(20, y, 88, y + 26), "dark", None, .8) for y in (13, 41, 69)]
    for y, c, d in ((14, TEAL, AQUA), (70, TEAL, AQUA)): b.glass(box(21, y, 87, y + 24), [(None, c, 5), (box(43, y - 2, 65, y + 28), d, 5)], [[(43, y - 2), (43, y + 28)], [(65, y - 2), (65, y + 28)]], (54, y + 12, 34, .4)); b.ball(54, y + 13, 4)
    for x0, y0, x1, c in ((30, 27, 78, SKY), (25, 32, 72, MILK), (34, 37, 84, LILAC)): b.pane([(x0, y0), (x0 + 16, y0), (x0 + 19, y0 + 5), (x1, y0 + 5), (x1, 56), (x0, 56)], c, 2., 0, milk=.4); b.set()
    b.solid("M20 46L88 46L98 50L10 50Z", "wood", "#7A4020", 1); b.glass(box(9, 49, 99, 80), [(None, ORANGE, 5), (box(39, 40, 69, 90), HONEY, 5)], ["M39 46L39 84", "M69 46L69 84"], (54, 64, 40, .45), 3.6); b.ball(54, 65, 5.4); return b


def store():
    b = Work(); [b.solid(box(x, 34, x + 5, 98), turn="v") for x in (12, 91)]; [bead(b, x, y, r, c) for x, y, r, c in ((26, 62, 8, ORANGE), (43, 60, 9, ROSE), (62, 61, 8.4, HONEY), (79, 60, 9, VIOLET))]
    b.solid(box(4, 67, 104, 73), "wood", "#B06E3A", 2); b.glass(box(8, 72, 100, 100), [(None, BLUE, 80), (box(38, 70, 70, 102), SKY, 80)], ["M38 70L38 102", "M70 70L70 102"]); b.solid(box(4, 99, 104, 105), "wood", None, 2); b.cast(disc(54, 102, 40, 3), SKY, .4, 3)
    n = 6; X = lambda i, y: 54 + (i / n - .5) * (76 + (y - 6) * .72); parts = [([(X(i, 6), 6), (X(i + 1, 6), 6), (X(i + 1, 50), 50), (X(i, 50), 50)], (AMBER, MILK)[i % 2], 85) for i in range(n)]
    low = [(X(i + .5 - .5 * math.cos(t), 36), 36 + 9 * math.sin(t)) for i in range(n) for t in np.linspace(0, math.pi, 12)]; b.glass([(X(n, 6), 6), (X(0, 6), 6)] + low, parts, [[(X(i, 6), 6), (X(i, 38), 38)] for i in range(1, n)], (54, 24, 44, .35), milk=(1, 3, 5)); b.solid(box(12, 2, 96, 7), turn="h"); return b


def notes():
    b = Work(); q = np.array([50, 56.]); f = "M52 50C46 32 58 10 102 3C104 24 92 46 62 54Z"; b.glass(f, [(None, LILAC, -50), ("M104 0L94 9L72 27L58 45L50 66L110 66Z", ROSE, -50), ("M40 23L52 25L72 28L58 45L50 66L30 66Z", VIOLET, -50)], ["M72 28L52 25", "M76 24L96 30"], (76, 26, 28, .4)); b.tube([(94, 9), (72, 27), (58, 45), (50, 66)], 2.2)
    b.solid("M36 46L68 46L66 58L38 58Z", "brass", None, 2, "v"); b.glass("M26 56L78 56L96 84L86 100L18 100L8 84Z", [(None, BLUE, 80), ("M0 50L38 56L30 84L0 84Z", TEAL, 60), ("M66 56L110 50L110 84L74 84Z", TEAL, 120), (box(0, 84, 110, 110), "#2438B8", 0)], ["M38 56L30 84L34 104", "M66 56L74 84L70 104", "M6 84L98 84"], (52, 74, 34, .55), 3.4); b.solid(box(12, 99, 92, 104), turn="h"); b.cast(disc(52, 101, 28, 2), SKY, .5, 3); return b


def calculator():
    b = Work(); b.solid(box(2, 8, 106, 100), "wood", "#A8622F", 2.6); hole = box(11, 17, 97, 91); sl, m, _, _ = b.cut(hole); b.A[sl] *= 1 - m; b.C[sl] *= (1 - m)[..., None]
    for y, c, xs in ((31, ROSE, (20, 36, 72, 88)), (54, HONEY, (20, 56, 72, 88)), (77, AQUA, (20, 36, 52, 88))): b.tube([(10, y), (98, y)], 2.6); [bead(b, x, y, 7.8, c, 10.4) for x in xs]
    b.solid(box(2, 8, 11, 100), "wood", "#9A5426", 2, ang=90); b.solid(box(97, 8, 106, 100), "wood", "#9A5426", 2, ang=90); [b.ball(x, y, 2.4) for x in (6.5, 101.5) for y in (13, 95)]; return b


def games():
    b = Work(); foot(b, 18, 96, 91, 103, [(disc(57, 96, 26, 6), AMBER)]); b.solid(box(24, 85, 90, 92), "brass", None, 2, "h"); q = "M30 86C30 70 52 62 52 48C46 52 38 56 30 55C20 55 13 47 17 39C24 29 34 23 40 15L41 3L52 11C78 13 91 36 86 64C85 74 84 78 86 86Z"
    b.glass(q, [(None, AMBER, 60), ("M0 0L51 0L54 26C50 36 52 42 52 50L48 62L0 62Z", HONEY, 130), ("M52 11C64 22 70 40 64 60C60 72 58 80 58 90L100 90L100 0Z", BLUE, 80), ("M66 34L100 28L100 62L64 60Z", VIOLET, 20), ("M59 78L100 78L100 100L56 100Z", VIOLET, 20)], ["M50 8C64 22 70 40 64 60C60 72 58 80 58 92", "M67 36L92 28", "M65 58L92 60", "M60 77L92 76", "M51 6L54 26C50 36 52 42 52 50"], (48, 44, 38, .45), 3.4); b.solid(disc(42, 28, 2.8), "dark", "#241828", .8); b.solid(disc(22, 44, 1.6), "dark", "#5A2A18", .6); return b


def health():
    b = Work(); b.chain(54, 8, 54, 26); ring(b, 54, 5); q = "M54 103C24 80 5 60 5 39C5 22 18 13 31 13C43 13 51 20 54 29C57 20 65 13 77 13C90 13 103 22 103 39C103 60 84 80 54 103Z"; i = "M54 80C38 67 27 56 27 44C27 36 32 32 39 32C46 32 52 38 54 46C56 38 62 32 69 32C76 32 81 36 81 44C81 56 70 67 54 80Z"
    b.glass(q, [(None, RUBY, 60), ("M54 0L0 0L0 48L27 46L54 46Z", ROSE, 40), ("M54 0L110 0L110 48L81 46L54 46Z", "#F23A6A", 130), ("M0 48L27 46L54 80L54 110L0 110Z", "#D8245A", 60), (i, "#FF8FB0", 90)], ["M54 27L54 46", "M54 80L54 104", "M27 46L3 48", "M81 46L105 48", i + "", "M36 32L28 10", "M72 32L80 10"], (48, 46, 34, .5), 3.6); return b


def contacts():
    b = Work(); ring(b, 54, 5); b.chain(54, 8, 54, 15); o = (54, 60); b.solid(disc(*o, 42, 47)); b.dim(disc(*o, 38, 43), .4, .8); q = disc(*o, 37.6, 42.6); head = "M34 110C34 94 50 90 50 82C43 84 35 82 36 74L36 69L30 66L35 56C33 38 44 28 58 28C76 28 84 42 79 58C76 66 73 72 74 81C88 86 94 96 96 110Z"
    b.glass(q, [(None, AQUA, 30), (box(54, 0, 110, 60), SKY, 60), (box(0, 60, 54, 110), SKY, 60)], ["M54 10L54 30", "M12 62L34 62", "M78 58L98 56"], (54, 50, 40, .3), 2.4); im = b.cut(q); full = np.zeros((N, N), F); full[im[0]] = im[1]; b.clip = full
    b.pane(head, "#FFC08A", 0, 80, (50, 56, 30, .3), milk=.4); b.pane("M35 54C30 36 44 25 60 26C80 28 86 44 80 60C76 68 74 72 74 80C64 74 60 62 64 52C54 54 44 48 42 42C40 46 38 50 35 54Z", VIOLET, 2.2, 60, (62, 44, 22, .35), solder=False); b.pane("M34 112C34 94 50 92 52 84C60 90 68 88 74 81C88 86 94 96 96 112Z", ORANGE, 2.2, 10, (60, 98, 24, .4), solder=False); b.lead(head, 2.6, True); b.clip = None; b.set(); b.lead(q, 2.6, True); b.set(); return b


def wallet():
    b = Work(); b.tube("M20 40C10 -4 98 -4 88 40", 2.2); q = "M18 42C2 66 0 100 26 103L82 103C108 100 106 66 90 42Z"
    b.glass(q, [(None, ROSE, 90), ("M32 42C26 62 22 82 24 106L0 106L0 42Z", WINE, 60), ("M76 42C82 62 86 82 84 106L108 106L108 42Z", WINE, 120), ("M46 42C42 62 40 84 40 106L68 106C68 84 66 62 62 42Z", "#FF86A6", 90)], ["M32 42C26 62 22 82 24 106", "M46 42C42 62 40 84 40 106", "M62 42C66 62 68 84 68 106", "M76 42C82 62 86 82 84 106"], (54, 72, 40, .4), 3.6); b.solid("M12 40C12 32 18 30 24 30L84 30C90 30 96 32 96 40L94 48L14 48Z", "brass", None, 2.6, "h"); b.ball(47, 26, 6.4); b.ball(61, 25, 6.4); [b.ball(x, 38, 3.4) for x in (20, 88)]; return b


def shopping():
    b = Work(); b.tube(arc(54, 58, 38, 180, 360, 50), 5); b.pane("M78 60C66 56 66 40 76 34C76 26 84 22 86 26C92 32 88 36 92 42C98 52 92 62 78 60Z", LIME, 2.4, 80, (80, 46, 14, .4), solder=False); b.set(); [bead(b, x, y, r, c, w=2.4) for x, y, r, c in ((26, 47, 12, ORANGE), (62, 42, 8, VIOLET), (50, 36, 8, VIOLET), (54, 50, 8.4, LILAC), (42, 48, 8, VIOLET))]
    q = "M8 58L100 58L90 102L18 102Z"; b.glass(q, [(None, HONEY, 0), ("M8 58L38 58L41 80L10 80Z", AMBER, 90), ("M70 58L102 58L98 80L67 80Z", AMBER, 90), ("M41 80L67 80L66 104L42 104Z", AMBER, 90)], ["M38 56L42 104", "M70 56L66 104", "M8 80L100 80"], (54, 76, 40, .4), 3.6); b.solid(box(3, 53, 105, 61), "brass", None, 2.4, "h"); [b.cast(disc(x, 55, 11, 2), c, .5, 2) for x, c in ((26, ORANGE), (52, VIOLET), (82, LIME))]; return b


def food():
    b = Work(); b.solid("M48 84L60 84L64 98L44 98Z", "brass", None, 1.6, "v"); b.solid("M28 104C30 97 78 97 80 104Z", "brass", None, 1.6); b.pane(box(28, 62, 80, 80), "#C87A3A", 2.4, 0); b.pane(box(28, 48, 80, 64), ROSE, 2.4, 0, (54, 56, 26, .4)); b.pane("M28 50C28 42 80 42 80 50L80 54C74 62 70 54 64 56C58 64 52 54 46 56C40 62 34 54 28 56Z", MILK, 2.2, 0, milk=.6, solder=False); b.set(); bead(b, 54, 38, 6, RUBY)
    q = "M14 82L14 50C14 12 94 12 94 50L94 82Z"; b.glass(q, [(None, "#C8F2F4", 80)], ["M54 18C34 28 34 60 34 84", "M54 18C74 28 74 60 74 84"], (40, 30, 24, .3), 3.2, 2., clear=.86); b.ball(54, 14, 6); b.solid(box(47, 18, 61, 23), "brass", None, 1.4, "h"); b.solid("M4 80L104 80C104 87 90 90 54 90C18 90 4 87 4 80Z", "brass", None, 2); b.cast(disc(54, 83, 28, 3), ROSE, .45, 3); return b


def flights():
    b = Work(); r = lambda p: turned(p, -14, (54, 56)) * .92 + (6, 5); b.chain(58, 8, 57, 46); ring(b, 58, 5); b.glass(r("M50 52L74 52L92 16L76 14Z"), [(None, AQUA, -50), (r([(51, 29), (105, 35), (110, 0), (60, 0)]), TEAL, -50)], [r("M60 30L96 34")]); b.glass(r("M10 58L2 34L16 34L32 54Z"), [(None, VIOLET, 60)]); b.glass(r("M8 60C30 48 74 42 94 48C104 51 104 63 94 66C74 72 30 72 8 66Z"), [(None, ORANGE, -14), (r(box(68, 30, 110, 80)), HONEY, -14), (r("M74 46C82 44 90 46 94 50L78 56Z"), SKY, 0), (r(box(0, 30, 28, 80)), HONEY, -14)], [r("M68 40L68 76"), r("M28 44L28 76"), r("M70 47L78 56L96 51")], (54, 56, 34, .4), 3.4)
    b.glass(r("M42 62L72 60L56 104L38 104Z"), [(None, AQUA, 110), (r(box(30, 84, 80, 110)), TEAL, 110)], [r("M36 84L70 84")]); b.glass(r("M8 64L26 64L18 78L6 78Z"), [(None, VIOLET, 60)], rim=2.8); b.solid(r("M99 36C103 40 103 48 100 56C103 64 103 72 99 78C96 72 97 64 98 57C97 48 96 40 99 36Z"), "brass", None, 1.4); b.ball(*r([(100, 57)])[0], 4); return b


# ---- Travel to compass
def travel():
    b = Work(); [b.tube([(x, 78), (q, 92)], 1.6) for x, q in ((40, 43), (68, 65), (54, 54))]; g = lambda k: f"M54 2C{54+k*30} 2 {54+k*46} 24 {54+k*44} 44C{54+k*42} 60 {54+k*22} 72 {54+k*13} 82"; f = lambda a, c: joined(g(a), path(g(c))[::-1])
    b.glass(joined(g(1), path(g(-1))[::-1]), [(f(1, .64), VIOLET, 100), (f(.64, .22), ROSE, 95), (f(.22, -.22), HONEY, 90), (f(-.22, -.64), ROSE, 85), (f(-.64, -1), VIOLET, 80)], [g(k) for k in (.64, .22, -.22, -.64)], (48, 40, 44, .5), 3.4); b.solid(box(39, 79, 69, 84), turn="h"); b.solid("M40 90L68 90L65 106L43 106Z", "wood", "#B06E3A", 2.4); b.cast(disc(54, 94, 12, 5), HONEY, .6, 3); b.solid(box(38, 88, 70, 93), "wood", "#8A4E28", 2); return b


def car():
    b = Work(); q = "M4 78C2 62 10 54 26 52L36 32C39 26 44 24 52 24L70 24C80 24 84 30 90 50C100 52 105 60 104 78L104 86L4 86Z"
    b.glass(q, [(None, ORANGE, 5), (box(38, 50, 72, 90), HONEY, 5), (box(0, 74, 110, 90), "#E85A10", 0), (box(0, 0, 56, 51), AQUA, 60), (box(56, 0, 110, 51), SKY, 60)], ["M26 51L90 51", "M56 22L56 52", "M38 50L38 74", "M72 50L72 74", "M0 74L108 74"], (54, 50, 46, .35), 3.6)
    for x in (27, 82): b.solid(disc(x, 85, 14), "dark", "#2A2630", 3); b.solid(disc(x, 85, 9.4)); bead(b, x, 85, 6.6, SKY)
    b.solid(disc(8, 64, 6.4)); bead(b, 7.4, 64, 4.6, HONEY); b.solid(box(1, 80, 14, 87), "brass", None, 2, "h"); b.solid(box(95, 80, 107, 87), "brass", None, 2, "h"); b.solid(box(64, 58, 71, 61), "brass", None, 1.2, "h"); return b


def train():
    b = Work(); b.solid("M18 40L20 22L12 8L38 8L30 22L32 40Z", "brass", None, 2, "v"); b.solid("M42 42C42 28 56 28 56 42Z", "brass", None, 2.4); b.solid(box(6, 74, 102, 84), "dark", "#3A2C40", 2); b.solid("M6 78L6 98L2 102L2 104L18 104L18 78Z", "brass", None, 1.6)
    b.glass("M12 38L68 38L68 76L12 76C6 70 6 44 12 38Z", [(None, BLUE, 5), (box(30, 30, 50, 80), SKY, 5)], ["M30 36L30 78", "M50 36L50 78"], (38, 56, 34, .5), 3.4); b.glass(box(66, 22, 100, 78), [(None, VIOLET, 80), (box(66, 54, 104, 80), "#6A2AB0", 0)], ["M64 54L104 54"], (83, 40, 30, .4), 3.4); b.pane(box(73, 30, 93, 47), HONEY, 2, 40, (83, 38, 14, .6)); b.set(); b.solid("M60 22C64 12 102 12 106 22Z", "brass", None, 2.4); b.solid(disc(9, 57, 6)); bead(b, 8.6, 57, 4, HONEY)
    for x, y, r in ((29, 91, 12), (55, 91, 12), (84, 86, 17)): b.solid(disc(x, y, r), "brass", None, 2); b.glass(disc(x, y, r - 3.6), [(None, ROSE, 40)], [[(x - r, y), (x + r, y)], [(x, y - r), (x, y + r)]], rim=1.8, w=1.8); b.ball(x, y, 2.6)
    b.tube([(29, 96), (55, 96), (84, 96)], 2.6); return b


def fitness():
    b = Work(); foot(b, 8, 100, 86, 96, [(disc(26, 91, 16, 6), VIOLET), (disc(82, 91, 16, 6), VIOLET)]); b.solid(box(3, 47, 105, 57), turn="h"); g = lambda x0, x1, h: f"M{x0+4} {52-h}L{x1-4} {52-h}C{x1} {52-h} {x1} {52-h} {x1} {56-h}L{x1} {48+h}C{x1} {52+h} {x1} {52+h} {x1-4} {52+h}L{x0+4} {52+h}C{x0} {52+h} {x0} {52+h} {x0} {48+h}L{x0} {56-h}C{x0} {52-h} {x0} {52-h} {x0+4} {52-h}Z"
    for x0, x1, h, c, d in ((8, 21, 22, ROSE, "#FF86A6"), (87, 100, 22, ROSE, "#FF86A6"), (21, 38, 34, VIOLET, LILAC), (70, 87, 34, VIOLET, LILAC)): k = h * .38; b.glass(g(x0, x1, h), [(None, c, 90), (box(x0, 52 - k, x1, 52 + k), d, 90)], [[(x0, y), (x1, y)] for y in (52 - k, 52 + k)], ((x0 + x1) / 2, 46, 24, .5), 3.4)
    [b.solid(box(x, 43, x + 5, 61), "brass", None, 2, "h") for x in (39, 64)]; return b


def news():
    b = Work(); [b.solid(box(x, 14, x + 5, 98), turn="v") for x in (6, 97)]; [b.ball(x, 11, 5) for x in (8.5, 99.5)]; b.glass(box(10, 74, 98, 96), [(None, BLUE, 5), (box(38, 70, 70, 100), SKY, 5)], ["M38 72L38 98", "M70 72L70 98"], (54, 85, 40, .4)); b.tube([(8, 22), (100, 22)], 4.4)
    ink = lambda p, c="#8A92A4": b.solid(p, "plain", c, .3); b.solid("M28 19L88 19L92 84L32 84Z", "paper", "#E8DCC4", 1); [ink([(74, y), (88 + (y - 40) * .06, y), (88 + (y - 40) * .06, y + 2.4), (74, y + 2.4)]) for y in range(30, 80, 6)]
    b.solid("M20 18C20 14 80 14 80 18L84 88L24 88Z", "paper", None, 1.6); b.dim(box(16, 12, 86, 18), .25, 2); sh = lambda x0, y0, x1, y1: [(x + (y - 18) * .057, y) for x, y in box(x0, y0, x1, y1)]; ink(sh(27, 27, 73, 34), "#3A4460"); b.pane(sh(27, 39, 50, 58), ORANGE, 1.8, 20, (38, 48, 14, .5)); b.set(); [ink(sh(54, y, 73, y + 2.6)) for y in (39, 45, 51, 57)]; [ink(sh(27, y, 73, y + 2.6)) for y in (64, 70, 76, 82)]; b.solid(box(2, 96, 106, 102), turn="h"); b.cast(disc(54, 99, 30, 2), SKY, .5, 3); return b


def books():
    b = Work(); foot(b, 2, 106, 92, 102, [(disc(33, 97, 12, 5), VIOLET), (disc(52, 97, 10, 5), HONEY), (disc(74, 97, 12, 5), TEAL)])
    def spine(q, c, c2, bands, a=0, at=(0, 0)): f = lambda p: turned(p, a, at); x0, y0, x1, y1 = q; b.glass(f(f"M{x0} {y0+3}C{x0} {y0-2} {x1} {y0-2} {x1} {y0+3}L{x1} {y1}L{x0} {y1}Z"), [(None, c, 90 + a), (f(box(x0, bands[0], x1, bands[1])), c2, a)], [f([(x0 - 2, y), (x1 + 2, y)]) for y in bands], f([((x0 + x1) / 2, (y0 + y1) / 2)])[0].tolist() + [34, .45], 3.)
    spine((24, 22, 43, 92), VIOLET, LILAC, (36, 52)); spine((43, 8, 60, 92), HONEY, ORANGE, (62, 76)); spine((60, 30, 74, 92), BLUE, SKY, (42, 56)); spine((74, 18, 89, 90), ROSE, "#FFA6C0", (30, 48), -9, (74, 92))
    for s, x in ((1, 3), (-1, 105)): q = path(f"M0 92L0 58C12 60 20 74 21 92Z") * (s, 1) + (x, 0); b.glass(q, [(None, TEAL, 60)], [[(x, 92), (x + s * 17, 70)]], (x + s * 6, 82, 18, .4), 3.2)
    return b


def recorder():
    b = Work(); b.solid("M30 102C32 92 46 90 54 90C62 90 76 92 78 102Z", "brass", None, 3); b.solid(box(26, 100, 82, 105), turn="h"); b.solid(box(50, 76, 58, 92), turn="v"); b.tube("M22 40C22 90 86 90 86 40", 5); [b.ball(x, 40, 5) for x in (22, 86)]
    q = "M30 32C30 -6 78 -6 78 32L78 46C78 78 30 78 30 46Z"; b.glass(q, [(None, AQUA, 90), ("M44 0C40 20 40 60 46 80L62 80C68 60 68 20 64 0Z", SKY, 90), (box(0, 44, 110, 80), TEAL, 90)], ["M46 0C40 20 40 30 40 36", "M62 0C68 20 68 30 68 36", "M28 21C40 26 68 26 80 21", "M54 44L54 72"], (50, 26, 34, .5), 3.6); b.solid("M28 34C40 39 68 39 80 34L80 45C68 50 40 50 28 45Z", "brass", None, 2.4); [b.ball(x, 42, 2) for x in (40, 54, 68)]; b.cast(disc(54, 36, 18, 4), AQUA, .3, 3); return b


def podcasts():
    b = Work(); foot(b, 26, 82, 95, 105, [(disc(54, 100, 20, 5), HONEY)]); b.solid(box(50, 14, 58, 96), "wood", "#A8622F", 2, "v", 90); c = (54, 54); q = joined(arc(*c, 48, 180, 360), arc(*c, 37, 360, 180)); b.glass(q, [(joined(arc(*c, 50, a, a + 36), arc(*c, 35, a + 36, a)), col, a + 90) for a, col in zip(range(180, 360, 36), (ORANGE, HONEY, AMBER, HONEY, ORANGE))], [[arc(*c, r_, a, a + 1)[0] for r_ in (34, 51)] for a in (216, 252, 288, 324)], (54, 20, 50, .4), 3.2)
    for s, x in ((1, 15), (-1, 93)): b.solid(disc(x + s * 8, 66, 8, 20), "dark", "#4A2A5A", 4); b.solid(disc(x, 66, 13.4, 22), "brass", None, 2.4); b.glass(disc(x, 66, 10, 18.4), [(None, VIOLET, 80), (disc(x, 66, 5, 9), LILAC, 80)], [disc(x, 66, 5, 9)], (x, 62, 18, .5), 2.2, 2.)
    return b


def radio():
    b = Work(); q = "M8 96L8 54C8 22 28 6 54 6C80 6 100 22 100 54L100 96Z"; b.solid(q, "wood", "#A8622F", 3, ang=90); b.solid(box(3, 94, 105, 102), "wood", "#8A4E28", 2.4); c = np.array([54., 62.]); cut = [180, 216, 252, 288, 324, 360]; P = lambda a, r_: c + r_ * np.array([math.cos(math.radians(a)), math.sin(math.radians(a))])
    b.glass(joined(arc(*c, 36, 180, 360)), [([P(a0, 0), P(a0, 50), P(a1, 50), P(a1, 0)], (HONEY, ORANGE)[i % 2], (a0 + a1) / 2) for i, (a0, a1) in enumerate(zip(cut, cut[1:]))] + [(disc(*c, 13), ROSE, 0)], [[P(a, 13), P(a, 40)] for a in cut[1:-1]] + [arc(*c, 13, 180, 360)], (54, 60, 36, .6), 3.2)
    b.glass(box(38, 72, 70, 86), [(None, AQUA, 0)], ["M58 70L58 88"], (54, 79, 20, .5), 2.6); [(b.ball(x, 79, 7.4), b.solid(box(x - 1, 73, x + 1, 79), "dark", "#5A3A1A", .5)) for x in (24, 84)]; return b


def tv():
    b = Work(); b.tube([(54, 30), (30, 4)], 2.2); b.tube([(54, 30), (80, 6)], 2.2); b.ball(30, 5, 3.4); b.ball(80, 6, 3.4); b.solid("M42 30C42 20 66 20 66 30Z", "brass", None, 2.4); [b.tube([(x, 86), (x2, 104)], 4.4, "wood") for x, x2 in ((22, 14), (86, 94))]; b.solid(joined(arc(12, 36, 8, 180, 270), arc(96, 36, 8, 270, 360), arc(96, 82, 8, 0, 90), arc(12, 82, 8, 90, 180)), "wood", "#A8622F", 3.4)
    q = joined("M12 38C26 32 62 32 76 38C80 50 80 68 76 80C62 86 26 86 12 80C8 68 8 50 12 38"); cs = (MILK, HONEY, AQUA, LIME, ROSE, BLUE); X = np.linspace(9, 79, 7); b.solid(q, "dark", "#2A2028", 1); b.glass(q, [(box(X[i], 30, X[i + 1], 90), c, 88) for i, c in enumerate(cs)], [[(x, 30), (x, 90)] for x in X[1:-1]], (40, 54, 40, .4), 3.6, milk=(0,)); b.ball(91, 44, 5.4); b.ball(91, 58, 5.4); [b.solid(box(85, y, 97, y + 2.2), "dark", "#4A2A18", .6) for y in (69, 74, 79)]; return b


def translate():
    b = Work(); ring(b, 54, 5); b.chain(54, 8, 54, 14); b.tube(arc(54, 50, 37), 3.6); b.tube([(20, 72), (88, 72)], 5, "wood"); b.glass("M58 72L74 72L70 104L60 106L52 96Z", [(None, BLUE, 95), ("M66 72L80 72L76 110L62 110Z", VIOLET, 95)], ["M66 70L62 108"])
    q = "M46 20C58 14 74 22 77 40C80 56 76 68 70 78L54 78C42 68 36 56 38 44C32 40 32 26 46 20Z"; b.glass(q, [(None, HONEY, 80), ("M0 0L66 14C62 30 52 40 36 46L0 46Z", ORANGE, 20), ("M100 24L78 28C70 30 64 32 61 36C52 48 54 70 60 80L100 90Z", SKY, 80), ("M55 60.2L80 54L100 49L100 90L60 90L60 80C57 74 55 68 55 60Z", BLUE, 80)], ["M66 16C62 30 52 40 36 46", "M80 27C70 30 64 32 61 36C52 48 54 70 60 80", "M56 60L80 54"], (52, 42, 34, .4), 3.4)
    b.solid("M40 24C28 22 20 30 24 44C28 42 32 40 38 40C42 36 42 28 40 24Z", "dark", "#3A3040", 3); b.solid(disc(49, 29, 4.6), "paper", None, .8); b.solid(disc(48.6, 29, 2.6), "dark", "#1C1826", .6); [b.tube([(x, 69), (x - 1, 76)], 3.2, "brass") for x in (56, 62)]; return b


def school():
    b = Work(); foot(b, 16, 92, 95, 105, [(disc(54, 100, 28, 6), RUBY)]); b.tube("M54 30C52 20 56 10 62 5", 5, "wood", "#7A4020"); b.glass("M57 22C64 8 84 6 96 12C88 26 70 30 57 22Z", [(None, HONEY, 10), ("M57 22L96 12L90 40L57 40Z", LIME, 10)], ["M57 22L98 11"], rim=2.8)
    q = "M54 32C42 22 12 24 10 54C8 78 26 97 41 97C48 97 50 94 54 94C58 94 60 97 67 97C82 97 100 78 98 54C96 24 66 22 54 32Z"; b.glass(q, [(None, RUBY, 80), ("M54 20C38 40 36 74 46 100L0 100L0 20Z", "#F2405C", 60), ("M54 20C70 40 72 74 62 100L46 100C36 74 38 40 54 20Z", ROSE, 90)], ["M54 30C38 44 36 76 46 100", "M54 30C70 44 72 76 62 100"], (42, 54, 40, .5), 3.6); return b


def drawing():
    b = Work()
    for x0, y0, x1, y1, c in ((44, 62, 22, 24, VIOLET), (54, 62, 55, 15, ORANGE), (64, 62, 88, 26, AQUA)):
        a = math.degrees(math.atan2(y1 - y0, x1 - x0)) + 90; o = (x1, y1); f = lambda p: turned(path(p) + o, a, o); b.solid(np.array([(x0 - 3, y0), (x0 + 3, y0), *f([(4, 24), (-4, 24)])]), "wood", "#B9743A", 1.8); b.solid(f(box(-5.4, 14, 5.4, 26)), "brass", None, 2); b.pane(f("M-5 15C-11 6 -6 -4 1 -12C7 -4 10 6 5 15Z"), c, 2.6, a + 90, (*o, 12, .5), solder=False); b.set()
    q = "M20 48L88 48L82 102L26 102Z"; b.glass(q, [(None, ROSE, 80), (box(42, 40, 66, 76), HONEY, 80), (box(66, 40, 100, 76), ORANGE, 80), (box(0, 76, 42, 110), VIOLET, 80), (box(42, 76, 66, 110), ROSE, 80), (box(66, 76, 100, 110), VIOLET, 80), (box(0, 40, 42, 76), ORANGE, 80)], ["M42 46L42 104", "M66 46L66 104", "M10 76L100 76"], (54, 74, 34, .4), 3.6); b.solid(box(16, 43, 92, 51), "brass", None, 2.4, "h"); return b


def recipes():
    b = Work(); b.tube([(66, 50), (92, 4)], 4.6, "wood"); b.ball(92, 6, 3.6); [b.tube(f"M{54+s*38} 56C{54+s*54} 54 {54+s*54} 74 {54+s*38} 72", 5) for s in (1, -1)]
    q = "M13 50L95 50L91 86C89 98 82 102 70 102L38 102C26 102 19 98 17 86Z"; b.glass(q, [(None, TEAL, 80), ("M36 50L72 50L68 104L40 104Z", AQUA, 90), (box(0, 80, 110, 110), "#0A8A96", 0)], ["M36 48L39 80", "M72 48L69 80", "M10 80L98 80"], (54, 74, 40, .45), 3.6); b.solid(box(9, 46, 99, 54), "brass", None, 2.4, "h")
    f = lambda p: turned(p, -10, (44, 40)); b.glass(f("M4 44C10 16 78 16 84 44Z"), [(None, ORANGE, 0), (f("M32 0L56 0L62 50L26 50Z"), HONEY, 90)], [f("M34 14L26 48"), f("M54 14L62 48")], (42, 36, 30, .45), 3.4); b.solid(f(box(0, 42, 88, 47)), "brass", None, 2); b.ball(*f([(44, 18)])[0], 6); return b


def coffee():
    b = Work(); b.tube("M74 32C104 24 106 76 82 82", 6.4, "wood", "#7A4020"); b.solid("M38 38L14 30L8 34L30 62Z", "brass", None, 2.4)
    b.glass("M34 32L74 32L86 96L22 96Z", [(None, "#7A2E8E", 70), ("M46 32L62 32L66 96L42 96Z", ROSE, 90), ("M62 32L78 32L90 96L66 96Z", "#5A2080", 110), ("M20 74L88 74L92 100L18 100Z", "#4A1E8A", 0)], ["M46 30L43.4 74L42 98", "M62 30L64.6 74L66 98", "M20 74L88 74"], (54, 60, 40, .5), 3.6); b.solid("M30 33L78 33L74 26L34 26Z", "brass", None, 2, "h"); b.glass("M36 26C38 14 70 14 72 26Z", [(None, LILAC, 0)], ["M54 12L54 28"], (54, 22, 18, .4), 2.8); b.ball(54, 12, 5); b.solid(box(17, 95, 91, 102), "brass", None, 2.4, "h"); b.cast(disc(54, 98, 24, 3), ROSE, .45, 3); return b


def tickets():
    b = Work(); b.solid(box(8, 26, 100, 98), "dark", "#3A1826", 1); b.pane(box(20, 30, 88, 90), HONEY, 0, 90, (54, 62, 40, .6)); b.pane("M20 90L20 72C36 62 72 62 88 72L88 90Z", AMBER, 2.2, 0, (54, 80, 30, .5), solder=False); b.set(); bead(b, 54, 50, 9, MILK)
    for s in (1, -1): X = lambda d: path(d) * (s, 1) + (54 if s > 0 else 54, 0); b.glass(X("M-42 28L-4 28C-8 52 -18 62 -28 66C-24 76 -24 86 -26 92L-42 92Z"), [(None, RUBY, 85), (X("M-34 28L-18 28C-20 48 -26 58 -34 66L-34 92L-42 92Z"), "#F2405C", 85)], [X("M-18 26C-20 48 -26 58 -34 66L-34 94")], (54 - s * 30, 50, 30, .4), 2.8)
    q = [(6, 14)] + [(102 - 16 * i - 8 + 8 * math.cos(a), 34 + 7 * math.sin(a)) for i in range(6) for a in np.linspace(0, math.pi, 9)]; q = [(6, 14), (102, 14)] + q[1:]; b.glass(q, [(None, WINE, 90)], [[(6 + 16 * i, 12), (6 + 16 * i, 36)] for i in range(1, 6)], (54, 24, 50, .5), 3.); b.solid("M2 16L2 8L30 8C34 0 74 0 78 8L106 8L106 16Z", "brass", None, 2.4); [b.solid(box(x, 14, x + 7, 96), "brass", None, 2, "v") for x in (3, 98)]
    b.solid(box(1, 91, 107, 102), "wood", "#A8622F", 2.4); b.cast(disc(54, 94, 32, 4), HONEY, .6, 3); return b


def flashlight():
    b = Work(); b.tube(arc(54, 15, 11), 3.6); b.solid("M46 32L48 24L60 24L62 32Z", "brass", None, 2, "v"); b.glass("M18 46L36 30L72 30L90 46Z", [(None, "#0A7E96", 60), ("M44 30L64 30L70 46L38 46Z", TEAL, 90)], ["M45 28L38 48", "M63 28L70 48"], (54, 44, 30, .4)); b.solid(box(14, 44, 94, 50), "brass", None, 2.4, "h")
    b.glass("M20 50L88 50L82 92L26 92Z", [(None, AMBER, 80), ("M38 50L70 50L68 92L40 92Z", HONEY, 90)], ["M38 48L40 94", "M70 48L68 94"], (54, 68, 30, .75), 3.4); b.pane("M54 54C62 64 62 76 54 78C46 76 46 64 54 54Z", ORANGE, 1.8, 90, (54, 72, 9, .8), solder=False); b.set(); b.solid(box(48, 78, 60, 92), "paper", None, 2, "v"); b.solid("M16 91L92 91L98 102L10 102Z", "brass", None, 2.6); b.cast(disc(54, 95, 30, 3), HONEY, .4, 3); return b


def compass():
    b = Work(); c = np.array([54., 56.]); ring(b, 54, 5); P = lambda a, r_: c + r_ * np.array([math.sin(math.radians(a)), -math.cos(math.radians(a))])
    for a in (45, 135, 225, 315): b.pane([c, P(a - 26, 21), P(a, 36), P(a + 26, 21)], HONEY, 2.4, a + 90, (*c, 34, .5)); 
    b.lead(P(0, 50)[None].repeat(2, 0), 2); b.set()
    for a, c0, c1 in ((90, SKY, BLUE), (180, SKY, BLUE), (270, BLUE, SKY), (0, ROSE, RUBY)): b.pane([c, P(a - 45, 17), P(a, 48)], c0, 2.4, a + 90, (*c, 40, .45)); b.pane([c, P(a, 48), P(a + 45, 17)], c1, 2.4, a + 90, (*c, 40, .35)); b.lead([P(a - 45, 17), P(a, 48), P(a + 45, 17)], 3.2)
    b.set(); b.solid(disc(*c, 9)); bead(b, *c, 6, HONEY); return b


# ---- Scanner to meetings
def scanner():
    b = Work(); [b.tube([(x, 74), (x2, 103)], 5, "wood") for x, x2 in ((14, 8), (86, 92))]; b.tube([(24, 66), (24, 90)], 4, "wood", "#7A4020"); b.tube([(94, 30), (96, 90)], 4, "wood", "#7A4020"); b.solid("M20 18L106 18L92 74L2 74Z", "wood", "#A8622F", 2.4); b.solid("M2 72L92 72L92 80L2 80Z", "wood", "#8A4E28", 2); b.cast(box(20, 70, 76, 82), AQUA, .5, 3)
    b.glass("M26 24L98 24L87 68L10 68Z", [(None, "#D4F6F6", 5)], (), (54, 46, 44, .35), 3., milk=(0,)); b.pane("M22 60C24 38 48 28 82 30C78 54 54 68 22 60Z", LIME, 2.4, 150, (50, 46, 26, .55), solder=False); [b.lead(p, 1.6) for p in ("M18 63L78 32", "M40 52L38 37", "M40 52L54 60", "M58 42L58 31", "M58 42L70 48")]; b.set()
    b.solid("M14 40L100 40L98 47L12 47Z", "brass", None, 2.2); b.pane("M20 42L92 42L91 45.4L19 45.4Z", ROSE, .8, 0, (54, 44, 40, .7), solder=False); b.set(); [b.solid(box(x, 35, x + 9, 52), "brass", None, 2.4) for x in (7, 95)]; return b


def passwords():
    b = Work(); a = -32; c = (54, 54); r = lambda p: turned(p, a, c) + (0, 6); b.solid(r(box(49.5, 40, 58.5, 106)), "brass", None, 3); b.solid(r("M56 80L78 80L78 90L70 90L70 94L78 94L78 104L56 104Z"), "brass", None, 2.4); b.solid(r(box(45, 52, 63, 59)), "brass", None, 2.4)
    o = [r([p])[0] for p in ((54, 12), (34, 36), (74, 36))]; [b.solid(disc(*p, 19.4), "brass", None, 3) for p in o]; b.solid(disc(*r([(54, 30)])[0], 13), "brass", None, 2)
    for p, k, l in zip(o, (VIOLET, AQUA, ORANGE), (LILAC, SKY, HONEY)): b.glass(disc(*p, 14.4), [(None, k, 40), (joined(arc(*p, 16, a + 90, a + 270)), l, 40)], [[p + 16 * np.array([math.cos(math.radians(q)), math.sin(math.radians(q))]) for q in (a + 90, a + 270)]], (*p, 14, .5), 2.6)
    b.ball(*r([(54, 30)])[0], 6); return b


def security():
    b = Work(); b.tube("M30 58L30 32C30 -2 78 -2 78 32L78 58", 11, "brass", "#C9CED8"); q = "M18 44L90 44C98 44 100 48 100 54L98 92C97 100 92 104 84 104L24 104C16 104 11 100 10 92L8 54C8 48 10 44 18 44Z"; c = (54, 72)
    b.solid(q, "brass", None, 3); i = "M20 50L88 50C92 50 94 52 94 56L92 90C91 96 88 98 82 98L26 98C20 98 17 96 16 90L14 56C14 52 16 50 20 50Z"; b.glass(i, [(None, TEAL, 60), (box(54, 40, 110, 72), BLUE, 30), (box(0, 72, 54, 110), BLUE, 30)], ["M54 46L54 102", "M8 72L100 72"], (*c, 40, .5), 2.8); b.solid(disc(*c, 14), "brass", "#F0BE4A", 2.4); b.solid(joined(arc(c[0], 68, 4.4, 130, 410), [(58, 81), (50, 81)]), "dark", "#1E2434", .8); return b


def assistant():
    b = Work(); f = "M10 50C-4 34 14 20 30 28C46 36 62 34 58 22C56 12 46 12 46 5C66 0 86 14 80 32C74 48 50 50 32 42C22 38 16 40 14 52Z"
    b.glass(f, [(None, LILAC, 20), ("M36 0L110 0L110 60L76 60L58 30Z", VIOLET, 60), ("M-10 60L-10 10L24 10L30 60Z", AQUA, 40)], ["M58 30L70 50", "M28 24L27 44", "M58 20L84 20"], (40, 30, 40, .45), 3.); b.tube("M82 66C106 50 112 84 78 84", 4.4); b.solid("M34 62L10 50L6 54L24 76Z", "brass", None, 2.4)
    b.glass("M18 70C18 60 36 57 54 57C74 57 86 60 88 68C88 84 72 92 54 92C34 92 18 84 18 70Z", [(None, ORANGE, 10), ("M42 56C38 70 40 82 46 94L62 94C68 82 70 70 66 56Z", HONEY, 90)], ["M42 56C38 70 40 82 46 94", "M66 56C70 70 68 82 62 94"], (54, 72, 34, .55), 3.4); b.solid("M40 58C42 50 66 50 68 58Z", "brass", None, 2); b.ball(54, 49, 4); b.solid("M46 90L62 90L66 98L42 98Z", "brass", None, 1.6, "v"); b.solid("M30 104C32 96 76 96 78 104Z", "brass", None, 2); return b


def search():
    b = Work(); b.tube([(70, 70), (99, 99)], 11, "wood", "#8A4E28"); b.tube([(67, 67), (77, 77)], 13); b.ball(101, 101, 6.4); c = (42, 42); b.solid(disc(*c, 39)); b.dim(disc(*c, 34.6), .5, .8)
    b.glass(disc(*c, 34), [(None, SKY, 30), ("M-10 64C20 48 60 46 90 60L90 90L-10 90Z", AMBER, 20)], ["M4 58C24 48 60 46 80 58"], (34, 32, 30, .5), 2.6); r = lambda p: turned(p, 35, (42, 43)); b.solid(r(disc(42, 24, 9, 8)), "dark", "#2A2230", 3); [b.tube(r(p), 1.4, "dark") for p in ([(38, 18), (34, 11)], [(46, 18), (50, 11)])]
    b.glass(r(disc(42, 45, 17, 20)), [(None, ROSE, 90), (r(box(42, 0, 80, 90)), RUBY, 90)], [r([(42, 20), (42, 70)])], (38, 38, 20, .5), 2.6); [b.solid(disc(*r([p])[0], q), "dark", "#2A1420", 1) for p, q in (((34, 38), 3), ((50, 38), 3), ((34, 53), 3), ((50, 53), 3))]; b.C += (step(1, .5, np.hypot(np.mgrid[0:N, 0:N][1] / K - 22, np.mgrid[0:N, 0:N][0] / K - 22) / 5) * .5)[..., None]; return b


def downloads():
    b = Work(); b.glass("M34 76L40 70L40 60L68 60L68 70L74 76C94 80 96 92 94 104L14 104C12 92 14 80 34 76Z", [(None, "#C6F0F4", 80), (box(0, 84, 110, 110), VIOLET, 0), ("M0 95L10 95C36 88 70 102 98 94L110 94L110 110L0 110Z", BLUE, 0)], ["M0 85L110 85", "M10 95C36 88 70 102 98 94"], (54, 84, 34, .5), 3.4)
    b.glass("M8 8L100 8L64 40L64 54L44 54L44 40Z", [(None, ROSE, 60), ("M38 8L70 8L58 40L58 60L50 60L50 40Z", HONEY, 90), ("M70 8L104 8L64 42L58 60L58 40Z", ORANGE, 120)], ["M38 6L50 40L50 56", "M70 6L58 40L58 56"], (54, 20, 40, .5), 3.4); b.solid(box(4, 4, 104, 11), "brass", None, 2.4, "h"); b.solid(box(37, 56, 71, 62), "brass", None, 2, "h"); b.pane("M54 64C58 70 60 73 60 76C60 84 48 84 48 76C48 73 50 70 54 64Z", ROSE, 2., 90, (54, 76, 8, .6), solder=False); return b


def cloud():
    b = Work(); [(b.chain(x, 60, x, y, r=1.2), b.pane([(x, y), (x + 7, y + 9), (x, y + 22), (x - 7, y + 9)], c, 2.2, 90, (x, y + 9, 9, .55)), b.lead([(x - 7, y + 9), (x + 7, y + 9)], 1.6)) for x, y, c in ((26, 76, HONEY), (54, 82, ROSE), (82, 76, VIOLET))]; b.set(); [b.chain(x, 6, x, 24, r=1.3) for x in (38, 72)]; [ring(b, x, 5, 2.6, 1.3) for x in (38, 72)]
    q = "M24 68C8 68 2 56 6 46C9 37 18 34 26 36C28 20 42 12 56 15C68 17 74 24 77 33C90 30 103 38 103 51C103 62 95 68 84 68Z"; b.glass(q, [(None, SKY, 10), ("M26 36C28 10 70 0 77 33C70 34 66 38 64 44C52 40 36 40 32 50C32 42 30 38 26 36Z", MILK, 10), ("M0 68L0 30L26 36C30 38 32 42 32 50L32 72L0 72Z", "#A8DCFA", 10)], ["M20 35C30 36 33 42 32 50L32 72", "M32 50C36 40 52 40 64 44C66 38 70 34 80 32", "M64 44L68 72"], (46, 34, 34, .4), 3.6, milk=(1,)); return b


def home():
    b = Work(); b.solid("M4 100L70 100L106 90L106 94L70 106L4 106Z", "wood", None, 1.6); b.cast(disc(40, 103, 30, 3), HONEY, .6, 3); L = (50, 70, 40, .6); b.glass("M68 54L100 44L100 90L68 100Z", [(None, AMBER, 80)], ["M84 40L84 100", "M66 77L102 67"], L); b.glass("M10 54L39 20L68 54L68 100L10 100Z", [(None, HONEY, 80), ("M10 54L68 54L39 16Z", ORANGE, 0)], ["M8 54L70 54"], L, 3.4)
    b.pane("M30 100L30 74C30 64 48 64 48 74L48 100Z", TEAL, 2.4, 90, (39, 84, 16, .4)); b.ball(44, 86, 1.7); b.pane(disc(39, 41, 6), AQUA, 2, 0, (39, 41, 8, .5), solder=False); b.set(); b.glass("M36 18L74 8L106 42L68 57Z", [(None, BLUE, 60), ("M50 36L92 24L112 18L112 60L64 64Z", VIOLET, 60)], ["M50 36L92 24"], (66, 30, 34, .4), 3.4); b.lead("M36 18L4 58", 4); b.set(); ring(b, 56, 7, 4, 2); return b


def people():
    b = Work()
    def doll(cx, y, h, a, c, hood):
        w = h * .30; f = lambda s: path(s) * (w / 30, h / 100) + (cx, y); q = f("M0 0C16 0 24 12 22 26C21 34 18 38 22 44C32 56 32 82 22 100L-22 100C-32 82 -32 56 -22 44C-18 38 -21 34 -22 26C-24 12 -16 0 0 0Z")
        b.glass(q, [(None, a, 90), (f(box(-40, -5, 40, 41)), hood, 0), (f("M-10 41L10 41C16 60 16 80 10 100L-10 100C-16 80 -16 60 -10 41Z"), c, 90)], [f("M-30 41L30 41"), f("M-10 41C-16 60 -16 80 -10 100"), f("M10 41C16 60 16 80 10 100")], (cx, y + h * .6, h * .4, .45), 3.2)
        o = f([(0, 23)])[0]; b.pane(disc(*o, w * .46, w * .52), "#FFD9B0", 2., 0, milk=.7, solder=False); b.set(); [b.solid(disc(o[0] + s * w * .17, o[1] - w * .05, w * .055), "dark", "#3A2420", .4) for s in (1, -1)]; b.tube(arc(o[0], o[1] + w * .08, w * .13, 30, 150), w * .05, "dark", "#C23A4A")
    doll(24, 34, 68, SKY, MILK, BLUE); doll(95, 44, 58, HONEY, ORANGE, TEAL); doll(60, 6, 98, ROSE, HONEY, VIOLET); return b


def pets():
    b = Work(); b.glass("M76 100C100 102 112 78 98 62C92 56 84 62 90 70C98 82 88 88 74 86Z", [(None, AMBER, 60), ("M80 50L110 50L110 80L92 76Z", ORANGE, 60)], ["M88 76L106 78"], rim=3.)
    q = "M32 6L42 17C49 14 57 14 64 17L74 6L79 30C80 40 76 46 70 50C84 62 90 80 88 102L18 102C16 80 22 62 36 50C30 46 26 40 27 30Z"; b.glass(q, [(None, AMBER, 80), ("M20 0L53 0L53 28L20 28Z", ORANGE, 60), ("M53 0L90 0L90 28L53 28Z", "#FFB040", 120), ("M36 50C46 54 60 54 70 50C68 70 66 86 62 104L44 104C40 86 38 70 36 50Z", MILK, 90)], ["M53 12L53 28", "M24 28L82 28", "M34 49C46 55 60 55 72 49", "M36 50C38 70 40 86 44 104", "M70 50C68 70 66 86 62 104", "M18 76L40 74", "M88 76L66 74"], (52, 50, 44, .4), 3.4, milk=(3,))
    for x in (43, 63): bead(b, x, 34, 4.4, LIME, w=1.6); b.solid(disc(x, 34, 1.2, 3), "dark", "#1A1420", .4)
    b.solid("M50 41L56 41L53 45Z", "dark", "#C2405A", .6); b.tube("M53 45C52 49 48 49 47 47", 1.1, "dark"); b.tube("M53 45C54 49 58 49 59 47", 1.1, "dark"); return b


def sleep():
    b = Work(); foot(b, 24, 92, 95, 105, [(disc(54, 100, 24, 6), HONEY)]); q = "M74 5C36 4 10 30 14 58C18 88 52 106 88 90C62 86 44 70 44 46C44 28 56 12 74 5Z"; b.glass(q, [(None, HONEY, 60), ("M0 0L110 0L110 20L50 26L20 22Z", MILK, 30), ("M0 74L48 60L110 110L0 110Z", AMBER, 150)], ["M22 24L54 26", "M10 70L50 62", "M44 104L58 74"], (34, 50, 44, .5), 3.6, milk=(1,)); b.chain(75, 7, 75, 34, r=1.3); s = star(75, 52, 19, .5); b.glass(s, [(None, LILAC, 60), ([(75, 52), s[1], s[2], s[3]], VIOLET, 60), ([(75, 52), s[5], s[6], s[7]], VIOLET, 60)], [[(75, 52), s[k]] for k in (1, 3, 5, 7, 9)], (75, 52, 16, .5), 2.6, 1.8); return b


def calm():
    b = Work(); b.chain(42, 8, 42, 30); ring(b, 42, 5); b.glass("M24 36C30 16 52 10 70 18C62 24 62 32 62 40Z", [(None, LILAC, 60), ("M46 0L80 0L80 50L46 50Z", VIOLET, 60)], ["M48 10L46 40"], rim=2.8)
    b.glass("M64 50C76 22 96 8 107 12C98 28 100 38 92 50C102 62 106 82 104 100C88 92 72 72 64 50Z", [(None, VIOLET, 20), ("M60 50L92 50L110 20L110 0L80 0Z", LILAC, -40), ([(60, 50), (110, 50), (110, 89.1), (64, 50)], ROSE, 40)], ["M62 50L94 50", "M64 50L102 30", "M64 50L104 84"], (72, 50, 40, .5), 3.); b.glass("M34 64C36 82 46 92 58 94C54 84 58 76 60 64Z", [(None, ROSE, 80)], rim=2.8)
    q = "M4 52C14 28 50 26 74 50C52 76 16 76 4 52Z"; b.glass(q, [(None, AQUA, 0), ("M0 20L24 20C32 40 32 62 24 90L0 90Z", ORANGE, 90), ("M24 50L80 50L80 90L24 90Z", TEAL, 0), ("M0 20L24 20C32 40 32 62 24 90L0 90Z", ORANGE, 90)], ["M24 30C32 42 32 60 24 74", "M29 50L76 50", "M50 32L46 50L52 70"], (36, 46, 34, .45), 3.6); b.solid(disc(15, 47, 4.4), "paper", None, .8); b.solid(disc(14.6, 47, 2.5), "dark", "#1C1826", .6); return b


def sports():
    b = Work(); [b.tube(f"M{54+s*28} 16C{54+s*56} 12 {54+s*52} 50 {54+s*18} 50", 5) for s in (1, -1)]; b.solid("M48 58L60 58L62 72L70 84L38 84L46 72Z", "brass", None, 2, "v"); b.solid(box(28, 84, 80, 104), "wood", "#8A4E28", 2.6); b.pane(box(38, 88, 70, 99), AQUA, 2, 0, (54, 93, 16, .5)); b.set()
    q = "M22 8L86 8C88 36 78 60 54 64C30 60 20 36 22 8Z"; b.glass(q, [(None, ORANGE, 80), ("M40 0L68 0C70 30 64 54 54 70C44 54 38 30 40 0Z", HONEY, 90)], ["M40 6C38 30 44 52 52 64", "M68 6C70 30 64 52 56 64"], (54, 28, 36, .5), 3.6); b.solid(box(18, 4, 90, 11), "brass", None, 2.4, "h"); b.pane(star(54, 31, 13, .48), BLUE, 2.4, 60, (54, 31, 12, .5)); return b


def work():
    b = Work(); b.solid("M8 94L98 94L104 104L2 104Z", "wood", "#8A4E28", 2); b.cast(disc(78, 98, 17, 4), HONEY, .75, 2.6); b.solid("M16 96C18 88 46 88 48 96Z", "brass", None, 2.4); b.tube([(32, 90), (14, 52)], 4.4); b.tube([(14, 52), (46, 18)], 4.4); b.ball(14, 52, 5.4); b.ball(32, 89, 4); r = lambda p: turned(p, -32, (62, 36))
    b.solid(disc(*r([(62, 57)])[0], 9), "plain", "#FFF0A8", 8, own=.35); b.glass(r("M54 16L70 16L98 54L26 54Z"), [(None, TEAL, 60), (r("M59 10L65 10L76 60L48 60Z"), LIME, 58), (r("M65 16L74 16L104 60L76 60Z"), "#0C8AA8", 90)], [r("M59 14L48 56"), r("M65 14L76 56")], (*r([(62, 50)])[0], 34, .6), 3.6); b.solid(r(box(52, 9, 72, 18)), "brass", None, 2.4); b.solid(r(box(23, 52, 101, 57)), "brass", None, 2); return b


def gifts():
    b = Work(); b.glass("M70 50L98 40L98 88L70 102Z", [(None, "#0A8A96", 80), ("M80 40L88 40L88 100L80 100Z", ROSE, 90)], ["M80 40L80 100", "M88 40L88 100"], rim=3.); b.glass(box(12, 50, 70, 102), [(None, AQUA, 60), (box(34, 50, 48, 102), ROSE, 90)], ["M34 48L34 104", "M48 48L48 104"], (41, 76, 36, .45), 3.4)
    b.glass("M8 36L74 36L74 52L8 52Z", [(None, SKY, 0), (box(34, 30, 48, 60), "#FF86A6", 90)], ["M34 34L34 54", "M48 34L48 54"], rim=3.2); b.glass("M74 36L103 27L103 42L74 52Z", [(None, TEAL, 0), ("M83 20L92 20L92 60L83 60Z", ROSE, 90)], ["M83 30L83 52", "M92 26L92 50"], rim=3.2); b.glass("M8 36L38 27L103 27L74 36Z", [(None, "#C8F0FA", 0)], rim=3.)
    for s in (1, -1): f = lambda p: path(p) * (s, 1) + (56, 0); b.glass(f("M2 28C10 6 34 -2 38 10C40 24 20 32 2 28Z"), [(None, RUBY, 20 * s)], [f("M2 28C12 16 22 12 32 12")], (56 + s * 24, 14, 18, .5), 3.); b.pane(f("M2 28L20 36L16 40L22 46L6 38Z"), ROSE, 2.4, 40); b.set()
    b.solid(disc(56, 27, 6.4), "brass", None, 4); return b


def tasks():
    b = Work(); foot(b, 8, 92, 96, 105, [(disc(50, 100, 30, 6), AMBER)]); q = "M50 14C68 14 84 34 87 58C90 74 88 88 84 97L16 97C12 88 10 74 13 58C16 34 32 14 50 14Z"; ys = (32, 49, 66, 82); cv = lambda y: f"M4 {y-3}C30 {y+4} 70 {y+4} 96 {y-3}"; e = (4, *ys, 104)
    b.glass(q, [(joined(cv(e[i]), path(cv(e[i + 1]))[::-1]), c, 0) for i, c in enumerate((AMBER, HONEY, ORANGE, HONEY, AMBER))], [cv(y) for y in ys], (44, 56, 44, .5), 3.6); b.ball(50, 13, 4.4); b.solid(joined(arc(50, 85, 10, 180, 360), [(60, 97), (40, 97)]), "dark", "#4A2414", 1.4)
    r = lambda p: turned(p, 24, (86, 24)) + (0, 5); [b.pane(r(p), AQUA, 2., 60, solder=False) for p in (disc(80, 12, 7, 11), disc(91, 12, 7, 11))]; b.set(); b.glass(r(disc(86, 25, 15, 9.4)), [(None, HONEY, 0), (r(box(80, 0, 86, 50)), "#4A2A48", 0), (r(box(92, 0, 97, 50)), "#4A2A48", 0)], [r([(x, 10), (x, 40)]) for x in (80, 86, 92, 97)], rim=2.8, w=1.6); b.solid(disc(*r([(72, 24)])[0], 6), "dark", "#3A2438", 3); return b


def meetings():
    b = Work(); ring(b, 54, 5); b.chain(54, 8, 54, 22); b.ball(54, 25, 5); [b.tube([(54, 26), (x, 48)], 1.6) for x in (14, 34, 74, 94)]; b.tube(arc(54, 50, 42, 180, 360, 8), 3.4); b.tube([(54, 26), (54, 56)], 2)
    def shade(x, y, c, d, k): b.solid(box(x - 4 * k, y - 4, x + 4 * k, y + 3), "brass", None, 1.6, "v"); f = lambda s: path(s) * k + (x, y); b.solid(disc(*f([(0, 31)])[0], 5 * k), "plain", "#FFF0A8", 5, own=.35); b.glass(f("M-6 2L6 2C8 12 16 18 16 30C10 33 -10 33 -16 30C-16 18 -8 12 -6 2Z"), [(None, c, 80), (f("M-3 0L3 0C5 14 6 20 6 36L-6 36C-6 20 -5 14 -3 0Z"), d, 90)], [f("M-3 0C-5 14 -6 20 -6 36"), f("M3 0C5 14 6 20 6 36")], (x, y + 24, 20, .6), 2.8, 1.8)
    shade(33, 51, TEAL, AQUA, .82); shade(75, 51, TEAL, AQUA, .82); b.tube(arc(54, 50, 42, 0, 180, 8), 3.8); shade(18, 54, VIOLET, LILAC, .95); shade(90, 54, VIOLET, LILAC, .95); shade(54, 62, ORANGE, HONEY, 1.12); return b


THINGS = {f.__name__: f for f in (phone, messages, mail, camera, photos, calendar, music, browser, weather, settings, plants, bank, maps, clock, video, files, store, notes, calculator, games, health, contacts, wallet, shopping, food, flights, travel, car, train, fitness, news, books, recorder, podcasts, radio, tv, translate, school, drawing, recipes, coffee, tickets, flashlight, compass, scanner, passwords, security, assistant, search, downloads, cloud, home, people, pets, sleep, calm, sports, work, gifts, tasks, meetings)}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="Stained Glass", has=JOBS, draw=draw, halo=.95)
