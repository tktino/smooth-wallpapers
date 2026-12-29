#!/usr/bin/env python3
"""A desk in a teenager's room in 1999, drawn in dots of one size, as the icons of Dial-Up Tunes are. At night the tube screen is the only light and glows on the wall; by day the sun comes through the blinds.
Every thing has one flat color and is lit in steps, and the steps are mixed by a fine pattern of dots.
  python3 make.py                      writes the four pictures and what stands in front
  python3 make.py quick <folder> [wide]   only looks"""
import pathlib, sys
import numpy as np
from PIL import Image
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from two import both

DOT = 4
BAYER = np.array([[0, 32, 8, 40, 2, 34, 10, 42], [48, 16, 56, 24, 50, 18, 58, 26], [12, 44, 4, 36, 14, 46, 6, 38], [60, 28, 52, 20, 62, 30, 54, 22], [3, 35, 11, 43, 1, 33, 9, 41], [51, 19, 59, 27, 49, 17, 57, 25], [15, 47, 7, 39, 13, 45, 5, 37], [63, 31, 55, 23, 61, 29, 53, 21]]) / 64 + 1 / 128
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


class Room:
    def __init__(s, w, h, night):
        s.w, s.h, s.night = w, h, night; s.y, s.x = np.mgrid[0:h, 0:w] + .5; s.c = np.zeros((h, w, 3)); s.b = np.tile(BAYER, (h // 8 + 1, w // 8 + 1))[:h, :w]; s.front = np.zeros((h, w), bool); s.near = np.zeros((h, w))
    def steps(s, v, n): return np.clip(np.floor(np.clip(v, 0, 1) * n + s.b), 0, n) / n          # light in n steps, mixed by dots
    def lit(s, color, v, n=6):          # v: how much light, 0 to 1
        dark, light = ((.050, .055, .125), (.62, 1.06, 1.16)) if s.night else ((.34, .36, .44), (1.06, 1.0, .84)); v = s.steps(v, n)[..., None]; return np.clip(rgb(color) * (np.array(dark) * (1 - v) + np.array(light) * v), 0, 1)
    def lay(s, m, color, v=.5, n=6, z=None, own=False):
        c = rgb(color) + np.zeros((s.h, s.w, 3)) if own else s.lit(color, np.broadcast_to(v, (s.h, s.w)), n); s.c[m] = c[m]
        if z: s.near[m] = z
        return m
    def box(s, x, y, w, h, r=0):
        x, y, w, h = (round(v) for v in (x, y, w, h)); m = (s.x > x) & (s.x < x + w) & (s.y > y) & (s.y < y + h)
        for i in range(r):              # corners cut in steps
            k = r - i; k = k if i else r; m &= ~(((s.y > y + i) & (s.y < y + i + 1) | (s.y < y + h - i) & (s.y > y + h - i - 1)) & ((s.x < x + (r - i)) | (s.x > x + w - (r - i))))
        return m


def scribble(s, x, y, w, seed, color, v):       # handwriting that says nothing
    g = np.random.default_rng(seed); i = 0
    while i < w - 3:
        l = int(g.integers(3, 7))
        for k in range(min(l, w - i)):
            j = (0, -1, 0, 1, 0, 0, -1, 1)[(k + 3 * i) % 8]; yy, xx = y + j, x + i + k
            if 0 <= yy < s.h and 0 <= xx < s.w: s.c[yy, xx] = s.lit(color, np.full((s.h, s.w), v))[yy, xx]
        i += l + 2


def room(w, h, night, u=1.):
    s = Room(w, h, night); x, y = s.x, s.y; cx, top, base = w * .5 + 4 * u, .258 * h, .386 * h; k = (base - top) / 82; X = lambda v: cx + v * k; Yb = lambda v: base - v * k       # k: size of the things
    sx, sy = X(0), Yb(46); d = np.hypot((x - sx) / 1.10, y - sy) / k
    # the wall
    glow = 1.05 * np.exp(-(d / 78) ** 1.5) * (1 - .55 * sm(.24 * h, .10 * h, y))
    if night: v = glow * .82
    else:
        q = (y + .34 * x) / (6.5 * max(k, .85)); bars = sm(.25, .42, np.abs(q % 1 - .5) * 1.0); u_ = x + .55 * y; win = sm(.30 * w, .34 * w, u_) * sm(w * (1.18 if w < h else .84), w * (1.12 if w < h else .80), u_); post = 1 - ((np.abs((u_ / w - .72 if w < h else u_ / w - .57)) < .012)); v = .20 + .44 * bars * win * post * (.42 + .58 * sm(.17 * h, .27 * h, y)) + .05 * (1 - y / base)
    s.lay(y < base + 40, "#3F7F86" if not night else "#5B6FA8", v, 8)
    s.near[:] = .1
    # desk: its top seen from a little above, then the front with drawers
    edge = base + 13 * k; wood, front = ("#C07A42", "#8E5630") if not night else ("#8C5C8E", "#6A4A80"); g = np.random.default_rng(4); grain = np.repeat(np.repeat(g.normal(0, 1, (h, w // 14 + 2)), 14, 1), 1, 0)[:, :w] * .045
    desk = (y >= round(base - 9 * k)) & (y < round(edge)); dv = (.85 * np.exp(-(((x - sx) / (62 * k)) ** 2)) * sm(edge + 4, base - 9 * k, y) + .05) if night else (.56 + .34 * (((y * .9 + .34 * x) / (6.5 * max(k, .85))) % 1 > .5) * sm(.10 * w, .3 * w, x)); s.lay(desk, wood, dv + grain, 6, z=.35)
    s.lay((y >= round(edge)) & (y < round(edge + 5 * k)), wood, (.50 * np.exp(-((x - sx) / (70 * k)) ** 2) + .04) if night else .50, 6, z=.4); s.lay((y >= round(edge + 5 * k)) & (y < round(edge + 7 * k)), "#000000", own=True)
    low = y >= round(edge + 7 * k); fall = 1 - (y - edge) / (h - edge); s.lay(low, front, (.10 + .10 * fall * np.exp(-((x - sx) / (90 * k)) ** 2) if night else .24 + .10 * fall) + grain * .6, 6, z=.4)
    pw = 135; n = max(1, round(w / pw)); pw = w / n
    for i in range(n):
        for j, (a, b) in enumerate(((.02, .30), (.33, .61), (.64, .98))):
            y0, y1 = edge + 7 * k + (h - edge) * a, edge + 7 * k + (h - edge) * b; m = s.box(i * pw + 4, y0, pw - 8, y1 - y0); r = m & ~s.box(i * pw + 5, y0 + 1, pw - 10, y1 - y0 - 2); s.lay(r & (y < y0 + (y1 - y0) / 2), front, .26 if night else .46, 6); s.lay(r & (y >= y0 + (y1 - y0) / 2), front, .0 if night else .06, 6)
    # what stands on it. sh(): light on a thing, more on the side of the screen at night, from the upper right by day
    side = lambda x0, w0: (.62 * np.exp(-(np.abs(x - sx) / (76 * k)) ** 2) + .08) if night else (.52 + .26 * (x - x0) / w0)
    def shadow(x0, w0): m = ((x - (x0 + w0 / 2 + (3 if night else -6) * k)) / (w0 * .60)) ** 2 + ((y - base - 1 * k) / (4.5 * k)) ** 2 < 1; s.c[m & desk] *= .55
    # a stack of discs in their cases, with words written on them by hand
    x0 = X(-104); cases = ("#D43A30", "#F0F0E6", "#2E62C8", "#F2C22E", "#F0F0E6", "#2F9A5A", "#F0F0E6", "#8C3AA0"); shadow(x0, 48 * k)
    for i, c in enumerate(cases):
        dx = (0, 2, -1, 1, 3, 0, 2, -2)[i]; hh = max(4, round(6 * k)); yy = round(base + 2 * k) - (i + 1) * hh; ww = round(46 * k); m = s.box(x0 + dx * k, yy, ww, hh); s.lay(m, c, side(x0, ww), 6, z=.6); s.lay(m & (y < yy + 1), "#FFFFFF", side(x0, ww) + .12, 6); s.lay(m & (y > yy + hh - 1), "#101014", 0)
        if hh >= 5: scribble(s, round(x0 + dx * k + 5 * k), yy + hh // 2, round((30 + 4 * (i % 3)) * k), i + 3, "#181830" if c != "#2E62C8" and c != "#8C3AA0" else "#F4F4F0", .7)
    yy = round(base + 2 * k) - len(cases) * max(4, round(6 * k)); m = ((x - x0 - 25 * k) / (15 * k)) ** 2 + ((y - yy + 2 * k) / (3.2 * k)) ** 2 < 1; s.lay(m, "#C8D2E0", side(x0, 46 * k) + .10, 5, z=.6); s.lay(((x - x0 - 25 * k) / (4 * k)) ** 2 + ((y - yy + 2 * k) / (1.1 * k)) ** 2 < 1, "#101018", .2)
    # the tube screen: foot, body, frame, glass
    H = "#DCCBA0"; shadow(X(-40), 80 * k); face = (.24 if night else .62); s.lay(s.box(X(-26), Yb(4), 52 * k, 6 * k, 1), H, face + (.10 if night else 0), 6, z=.7); s.lay(s.box(X(-14), Yb(10), 28 * k, 7 * k), H, face - .14, 6, z=.7)
    body = s.box(X(-46), Yb(82), 92 * k, 73 * k, max(2, round(3 * k))); s.lay(body, H, face + (0 if night else .16 * (x - X(-46)) / (92 * k)), 6, z=.75); inn = s.box(X(-46) + 1, Yb(82) + 1, 92 * k - 2, 73 * k - 2, max(2, round(3 * k))); s.lay(body & ~inn & (y < Yb(50)), H, face + .28, 6); s.lay(body & ~inn & (y >= Yb(50)), H, max(face - .3, 0), 6)
    fr = s.box(X(-39), Yb(76), 78 * k, 57 * k, max(2, round(3 * k))); s.lay(fr, "#5A5140", .5 if not night else .55, 4); gl = s.box(X(-36), Yb(73), 72 * k, 51 * k, max(2, round(4 * k))); gx, gy = (x - sx) / (36 * k), (y - Yb(47.5)) / (25.5 * k)
    if night:
        t = .94 - .34 * (gx ** 2 + gy ** 2); cc = np.stack([rgb(c) for c in ("#0B3C8C", "#1C62E0", "#33CCFF", "#8CEBFF")]); i = np.clip(np.floor(t * 3 + s.b), 0, 3).astype(int); s.c[gl] = cc[i][gl]
        for a, f, p, c in ((.46, 2.3, .3, "#FFFFFF"), (.30, 3.7, 1.4, "#FFD800"), (.38, 3.0, 2.9, "#FF5FA8")): e = np.abs(gy - a * np.sin(f * gx * 1.5 + p) * np.cos(gx * 1.35)) * 25.5 * k; s.lay(gl & (e < 1.1) & (np.abs(gx) < .93), c, own=True)
    else: s.lay(gl, "#26433E", .42 + .34 * (((gy + .9 * gx) > -.35) & ((gy + .9 * gx) < .10)) - .18 * (gx ** 2 + gy ** 2), 5)
    s.lay(s.box(X(28), Yb(15.5), 6 * k, 3 * k), H, face - .22, 6); s.lay(s.box(X(20), Yb(15), 3 * k, 2 * k), "#40F070" if night else "#4A6A3A", own=True); s.lay(s.box(X(-38), Yb(15), 14 * k, 2 * k), H, face - .20, 6)
    # a note stuck to its corner
    m = s.box(X(33), Yb(34), 15 * k, 14 * k); s.lay(m, "#FFE14A", (.34 if night else .80) - .12 * (y > Yb(31)) * 0, 6, z=.8); [scribble(s, round(X(35)), round(Yb(30 - 4 * j)), round((11 - 2 * j) * k), 40 + j, "#20204A", .5) for j in range(3) if k > .7]
    # a mug with pens
    x0 = X(64); shadow(x0, 26 * k)
    for dx, l, c in ((3, 25, "#E8402C"), (8, 30, "#FFD23C"), (13, 27, "#3A7BE0"), (18, 23, "#38A860")): s.lay((np.abs(x - x0 - dx * k - (dx - 10) * .026 * (Yb(14) - y)) < max(1.1, 1.5 * k)) & (y > Yb(14 + l)) & (y < Yb(12)), c, side(x0, 24 * k) + .1, 6, z=.6)
    hd = (np.hypot((x - x0 - 25 * k) / 1.0, y - Yb(9)) < 7 * k) & (np.hypot(x - x0 - 25 * k, y - Yb(9)) > 4.2 * k); s.lay(hd, "#C8303A", side(x0, 30 * k) - .1, 6, z=.6); m = s.box(x0, Yb(19), 23 * k, 21 * k, 1); s.lay(m, "#E23A40", side(x0, 23 * k), 6, z=.6); s.lay(m & (y > Yb(13)) & (y < Yb(9)), "#F4EEDC", side(x0, 23 * k), 6); s.lay(m & (y < Yb(18)), "#FFFFFF", side(x0, 23 * k) + .1, 6)
    if w > h: more(s, X, Yb, k, side, shadow, H)
    s.front = s.near >= .55; return s


def more(s, X, Yb, k, side, shadow, H):
    """What else stands along the desk where the picture is wide. Nothing is taller than the tube screen."""
    x, y, night = s.x, s.y, s.night; dark = "#3A3A44"
    def part(a, b, c, d, color, v=0., n=6, r=0): return s.lay(s.box(X(a), Yb(b), c * k, d * k, r), color, side(X(a), c * k) + v, n, z=.6)        # left, top, width, height
    def ball(a, b, r, color, v=0.): return s.lay(np.hypot(x - X(a), y - Yb(b)) < r * k, color, side(X(a - r), 2 * r * k) + v, 6, z=.6)
    def rod(a, b, c, d, r, color, v=0.):
        x0, y0, x1, y1 = X(a), Yb(b), X(c), Yb(d); t = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1); return s.lay(np.hypot(x - x0 - t * (x1 - x0), y - y0 - t * (y1 - y0)) < r * k, color, side(X(min(a, c)), max(abs(c - a), 6) * k) + v, 6, z=.6)
    for a in (-150, 112):                   # two small speakers
        shadow(X(a), 28 * k); part(a, 42, 28, 44, H, .0, 6, 1); part(a, 42, 28, 2, H, .25); part(a + 3, 38, 22, 36, dark); ball(a + 14, 29, 5, "#9A9AA8"); ball(a + 14, 14, 9, "#9A9AA8"); ball(a + 14, 14, 5.5, dark)
    shadow(X(-222), 54 * k); part(-222, 14, 54, 16, H, 0, 6, 1); part(-222, 14, 54, 2, H, .25); part(-218, 9, 46, 6, dark)          # a modem with its lights
    for i in range(5): c = ("#FF4A3A", "#40F070", "#40F070", "#FFB020", "#FF4A3A")[i] if i != 3 or night else "#6A5020"; m = s.box(X(-214 + 8.5 * i), Yb(7), max(1, 3 * k), max(1, 3 * k)); s.lay(m, c, own=True, z=.6)
    shadow(X(-338), 88 * k); rod(-326, 34, -262, 48, 1.6, "#B8B8C4"); part(-338, 36, 88, 38, "#3A5FA8", 0, 6, 2); part(-338, 36, 88, 2, "#3A5FA8", .3); part(-310, 32, 32, 6, "#C8C8D2"); part(-308, 22, 28, 15, dark); part(-303, 18, 18, 7, "#E8E2D0")        # a radio with a tape in it
    for a in (-324, -264): ball(a, 15, 11, "#B8B8C4"); ball(a, 15, 9, dark); ball(a, 15, 3.5, "#B8B8C4")
    shadow(X(-448), 40 * k); part(-444, 3, 34, 5, "#C23A34", 0, 6, 1); rod(-428, 3, -446, 38, 2, "#B8B8C4"); rod(-446, 38, -418, 66, 2, "#B8B8C4"); ball(-446, 38, 3.4, "#C23A34")                # a lamp, switched off
    u, v = (x - X(-408)) / k, (Yb(66) - y) / k; p, q = u * .80 - v * .60, -(u * .60 + v * .80); s.lay((q > -7) & (q < 15) & (np.abs(p) < 6 + .62 * (q + 7)), "#C23A34", side(X(-424), 34 * k) + .1, 6, z=.6)
    shadow(X(172), 96 * k); part(170, 6, 100, 8, H, 0, 6, 1); part(170, 6, 100, 2, H, .25)          # a keyboard
    s.lay(s.box(X(173), Yb(4), 94 * k, 4 * k) & (np.floor(x) % 3 == 0), H, 0, 6)
    shadow(X(300), 34 * k); part(298, 2, 38, 4, dark)                                              # discs on a spindle
    for i in range(12): part(301, 4 + 2 * i, 32, 2, "#C4D0E4" if i % 2 else "#8C9CC0", .05)
    part(315, 34, 4, 9, dark)
    shadow(X(384), 40 * k)                                                                         # a small plant
    for a, b, r in ((-20, 40, 4), (-9, 56, 4.5), (6, 60, 4.5), (18, 48, 4), (24, 34, 3.5), (-25, 28, 3.5)): rod(402, 18, 402 + a, b, r, "#3E9A54", .1 if a > 0 else -.05)
    part(388, 22, 28, 22, "#D9703A", 0, 6, 1); part(385, 22, 34, 6, "#D9703A", .12)


def paint(name, i, over):
    w, h = {"tall": (1082, 2342), "wide": (2200, 1400)}[name]; s = room(-(-w // DOT), -(-h // DOT), i == 3); big = lambda a: np.repeat(np.repeat(a, DOT, 0), DOT, 1)[:h, :w]
    return big(s.c).astype(np.float32) ** 2.2, big(s.front).astype(np.float32), big(s.near).astype(np.float32)


if __name__ == "__main__":
    # All things stand between the clock and the cards. So the peak is not the top of the screen but the place that comes to stand at the foot of the clock.
    both(__file__, {"name": "Past Bedtime", "category": "made-by-hand", "about": "A desk in dots: a tube screen, a pile of discs, pens in a mug. By day the sun comes through the blinds, at night only the screen is on.", "added": "2026-12-29",
                    "tags": ["pixels", "retro", "desk", "screen", "discs", "blinds", "glow", "music", "day and night"]}, paint, {"tall": .2176, "wide": .2176}, over=1, jobs=4, quality=94)
