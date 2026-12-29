"""Stained Glass, drawn anew: things a glazier builds. Lamps, lanterns, hanging birds, boxes and frames of leaded panes, with the light falling through. No church window, no letters, no known maker's lamp."""
import math
import numpy as np
from glazier import *


def foot(b, x0, x1, y0, y1, lights=()):
    """A wooden board with a molded edge; the glass above throws its colors on it."""
    b.solid(box(x0 + 2, y0, x1 - 2, y0 + (y1 - y0) * .45), "wood", "#B06E3A", 1.4); [b.cast(p, c, .8, 3) for p, c in lights]; b.solid(box(x0, y0 + (y1 - y0) * .38, x1, y1), "wood", "#8A4E28", 2.2); [b.cast(p, c, .4, 3.4) for p, c in lights]


def phone():
    b = Work(); foot(b, 8, 100, 91, 102, [(box(18, 88, 44, 102), RUBY), (box(44, 88, 64, 102), HONEY), (box(64, 88, 90, 102), RUBY)]); L = (54, 66, 34, .55)
    b.solid("M40 30L40 22L34 22L34 14L38 14L42 18L66 18L70 14L74 14L74 22L68 22L68 30Z"); b.pane("M38 30L70 30C72 38 74 44 78 50L30 50C34 44 36 38 38 30Z", ORANGE, 2.2, lamp=L)
    b.pane("M30 50L54 50L54 92L12 92C14 74 22 64 30 50Z", RUBY, 2.2, 60, L); b.pane("M78 50L54 50L54 92L96 92C94 74 86 64 78 50Z", RUBY, 2.2, 120, L); b.lead("M38 30L70 30C74 44 94 66 96 92L12 92C14 66 34 44 38 30Z", 3.4, True); b.set()
    b.solid(disc(54, 69, 20)); b.pane(disc(54, 69, 17.4), MILK, 1.6, 20, (54, 69, 20, .35), milk=.5); b.set()
    for i in range(9): a = math.radians(-240 + 33 * i); x, y = 54 + 11.6 * math.cos(a), 69 + 11.6 * math.sin(a); b.solid(disc(x, y, 2.7), "dark", "#4A1830", .8)
    b.pane(disc(54, 69, 5.6), AMBER, 1.8); b.set()
    b.pane("M26 12C38 3 70 3 82 12L80 22C68 15 40 15 28 22Z", TEAL, 2.2, 5); b.pane("M26 11C16 9 5 14 4 25C3 33 6 37 12 37L28 34C31 32 30 27 28 22Z", GREEN, 2.2, 80, (15, 24, 14, .4)); b.pane("M82 11C92 9 103 14 104 25C105 33 102 37 96 37L80 34C77 32 78 27 80 22Z", GREEN, 2.2, 100, (93, 24, 14, .4))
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
    b.pane(arc(54, 98, 11, -180, 0), HONEY, 2.6, 0, (54, 94, 12, .5)); b.set(); b.solid(box(4, 96, 104, 101), turn="h"); b.cast(box(10, 94, 30, 102), RUBY, .5); b.cast(box(78, 94, 98, 102), RUBY, .5); [b.ball(x, 103, 3.4) for x in (12, 96)]; return b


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
    b.tube(arc(*c, R + 6, -62, 118), 4.2); b.solid("M48 88L60 88L63 94L45 94Z"); b.solid("M34 94L74 94L82 103L26 103Z", "wood", "#9A5426", 2.4); b.cast(box(30, 90, 50, 105), AQUA, .6, 3.4); b.cast(box(54, 90, 74, 105), LIME, .6, 3.4); t = 28; r = lambda p: turned(p, t, c); ball = (*c, R); L = (*c, 30, .45)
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
    b = Work(); b.tube([(41, 41), (41, 104)], 4.2, "brass", "#B98430"); b.tube([(41, 78), (81, 78)], 3.4, "brass", "#B98430"); b.solid("M22 100L60 100L64 106L18 106Z", "wood", None, 2); b.cast(box(20, 98, 40, 107), RUBY, .6, 3); b.cast(box(42, 98, 62, 107), HONEY, .6, 3)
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
    for x, y, r in ((20, 44, 9), (88, 44, 9), (34, 38, 10), (74, 38, 10), (54, 33, 11), (44, 45, 10), (64, 45, 10), (28, 49, 9), (80, 49, 9), (54, 48, 10)): b.solid(disc(x, y, r), "brass", "#F2B62E", 1.6); b.pane(disc(x, y, r * .66), HONEY, 1.2, 0, (x, y, r, .55), solder=False); b.set()
    b.solid("M6 52L102 52L97 100L11 100Z", "brass", None, 2.4); b.cast(box(20, 50, 88, 58), HONEY, .5, 1.4); L = (54, 58, 40, .45)
    for p, c, a in (("M12 58L39 58L39 77L14 77Z", VIOLET, 20), ("M39 58L69 58L69 77L39 77Z", RUBY, 0), ("M69 58L96 58L94 77L69 77Z", VIOLET, 160), ("M14 77L39 77L39 95L16 95Z", WINE, 160), ("M39 77L69 77L69 95L39 95Z", VIOLET, 0), ("M69 77L94 77L92 95L69 95Z", WINE, 20)): b.pane(p, c, 2.4, a, L)
    b.set(); b.solid("M44 50L64 50L64 72C64 80 44 80 44 72Z", "brass", "#F0BE4A", 2.2); b.solid(joined(arc(54, 61, 3.4, 130, 410), [(57, 72), (51, 72)]), "dark", "#2A1A24", .6); [b.ball(x, 102, 4) for x in (18, 90)]; return b


THINGS = {f.__name__: f for f in (phone, messages, mail, camera, photos, calendar, music, browser, weather, settings, plants, bank)}
JOBS = tuple(THINGS)


def draw(job, px, dark=0): return THINGS[job]().picture(px)


STYLE = dict(name="Stained Glass", has=JOBS, draw=draw, halo=.95)
