"""One Ribbon: each thing is one broad band that runs, turns and folds over itself. Two or three near hues flow along the band, and it is darker where it passes below."""
from four import *

W, Z = 12.8, .945                                # how broad the band is, and how large the whole


def bend(*p, r=11):
    """A line through points with every corner round. A point may bring its own radius."""
    q = [np.array(v[:2], float) for v in p]; d = f"M{f(q[0][0])} {f(q[0][1])}"
    for i in range(1, len(q) - 1):
        a, b, c = q[i - 1:i + 2]; u, v = a - b, c - b; lu, lv = np.hypot(*u), np.hypot(*v); k = p[i][2] if len(p[i]) > 2 else r; s, e = b + u / lu * min(k, lu / 2), b + v / lv * min(k, lv / 2)
        d += f"L{s[0]:.2f} {s[1]:.2f}Q{b[0]:.2f} {b[1]:.2f} {e[0]:.2f} {e[1]:.2f}"
    return d + f"L{f(q[-1][0])} {f(q[-1][1])}"


def turn(x, y, r, a, b):
    """A piece of a circle from a to b in degrees, 0 is up, either way round, more than once if wanted."""
    t = np.radians(np.linspace(a, b, max(3, int(abs(b - a) / 4)))); return "M" + "L".join(f"{x+r*math.sin(q):.2f} {y-r*math.cos(q):.2f}" for q in t)


def spaced(d, step=.7):
    """The points of a line, all equally far from each other."""
    p, closed = trace(d)[0]; p = np.array(p + p[:1] if closed else p, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, l[-1], max(3, int(l[-1] / step))); return np.c_[np.interp(t, l, p[:, 0]), np.interp(t, l, p[:, 1])]


def part(d, a, b):
    """The line from a to b, both 0 to 1 of its length."""
    p = spaced(d); k = len(p) - 1; return "M" + "L".join(f"{x:.2f} {y:.2f}" for x, y in p[round(a * k):round(b * k) + 1])


PHONE = "M33 12C37 9 42 10 44 14L51 28C53 32 52 36 48 39L43 43C47 52 55 61 65 65L69 60C72 56 76 55 80 57L94 64C98 66 99 71 96 75L89 86C85 93 77 96 69 94C39 86 21 67 14 38C12 30 15 23 21 19Z"
CATL = "M58 27C50 26 45 27 38 29L25 17C19 11 12 13 12 22V56C12 76 24 90 44 94C62 98 74 90 74 79C74 70 66 66 59 69"
CATR = "M50 27C58 26 63 27 70 29L83 17C89 11 96 13 96 22V56C96 76 84 90 64 94C46 98 34 90 34 79C34 70 42 66 49 69"
AWN = "M12 40L22 15H86L96 40C96 58 68 58 68 40C68 58 40 58 40 40C40 58 12 58 12 40"
TALK = bend((23, 98), (45, 79, 7), (96, 79), (96, 14), (12, 14), (12, 79, 12), (23, 81, 4), (23, 98), r=15)
_t = np.radians(np.linspace(0, 360, 181)); _r = 40.5 + 6.5 * np.tanh(1.6 * np.cos(6 * _t)) / np.tanh(1.6)
COG = "M" + "L".join(f"{54+r*math.sin(t):.2f} {54-r*math.cos(t):.2f}" for r, t in zip(_r, _t))
_t = np.linspace(28, 510, 160); SPIRAL = "M" + "L".join(f"{54+r*math.sin(t):.2f} {54-r*math.cos(t):.2f}" for r, t in ((14.5 + 21 * max(0, 1 - (a - 28) / 122) ** 1.2, math.radians(a)) for a in _t))
# hues along the band; then the pieces in the order in which they are laid: (path, from, to) with the place on the band, 0 to 1
RIB = dict(
    phone=(("#0B9F5C", "#17C97B", "#A2E34B"), [(part(PHONE, .10, .62), .1, .62), (part(PHONE, .60, 1), .6, 1), (part(PHONE, 0, .115), 0, .115)]),
    messages=(("#1B5CFF", "#18A8FF", "#25E0E6"), [("M12 47H72", .3, 0), (part(TALK, .5, 1), .65, 1), (part(TALK, 0, .53), .3, .67)]),
    mail=(("#FF4D2E", "#FF8A1E", "#FFC61A"), [(bend((17, 27), (54, 62), (91, 27), r=15), 0, .3), (bend((95, 50), (95, 88), (13, 88), (13, 50), r=14), .62, 1), (bend((13, 56), (13, 22), (95, 22), (95, 56), r=14), .3, .64)]),
    camera=(("#7A2BFF", "#B93BFF", "#FF5AC8"), [(bend((40, 91), (12, 91), (12, 32), (32, 32), (40, 15), (68, 15), (76, 32), (96, 32), (96, 91), (54, 91), r=13), 0, .7), (turn(54, 66, 19, 180, 0), .7, .85), (turn(54, 66, 19, 4, -176), .85, 1)]),
    photos=(("#0FA36A", "#35C94A", "#B4E02A"), [(bend((14, 60), (14, 14), (94, 14), (94, 94), (50, 94), r=16), 0, .55), (bend((54, 94), (14, 94), (14, 79), r=16), .55, .7), (bend((14, 80), (42, 48), (62, 74), (76, 58), (94, 78), r=8), .7, 1)]),
    maps=(("#FF2F4E", "#FF5A3C", "#FFA02E"), [("M54 81H85A9.5 9.5 0 0 1 85 100H12", .6, 1), ("M54 84C46 68 27 58 27 37A27 27 0 0 1 81 37C81 58 62 68 54 84", 0, .6)]),
    calendar=(("#E0218A", "#FF3D5E", "#FF7A45"), [(bend((13, 44), (95, 44)), 0, .2), (bend((95, 62), (95, 94), (13, 94), (13, 60), r=15), .85, .55), (bend((95, 66), (95, 21), (13, 21), (13, 64), r=15), .2, .58), ("M33 9V28", .4, .43), ("M75 9V28", .3, .33)]),
    clock=(("#0B57E3", "#1BA0F2", "#2FE0C8"), [(turn(54, 54, 43, 4, 356), 0, .8), (bend((54, 11), (54, 58), (76, 70), r=6), .8, 1)]),
    music=(("#6A1BFF", "#B02BFF", "#FF3FB4"), [(turn(28, 84, 13, 95, 440), 0, .3), (bend((41, 86), (41, 22), (94, 10), (94, 74), r=10), .3, .75), (turn(81, 74, 13, 90, 270), .75, .87), (turn(81, 74, 13, 266, 440), .87, 1)]),
    weather=(("#1C6BFF", "#1FB6FF", "#39E6C4"), [(turn(72, 36, 22, -70, 130), .7, 1), ("M56 92H28A19 19 0 0 1 27 54A24 24 0 0 1 50 38.5", .5, .7), ("M46 38.800A24 24 0 0 1 73 58A17 17 0 0 1 80 92H50", 0, .5)]),
    settings=(("#2F3FE0", "#6C4BF2", "#C45BF5"), [(part(SPIRAL, 0, .6), .7, .88), (part(SPIRAL, .58, 1), .88, 1), (part(COG, .05, .55), 0, .35), (part(COG, .53, 1), .35, .68), (part(COG, 0, .07), .68, .7)]),
    store=(("#0D9E8A", "#1CC98A", "#8FE04A"), [(bend((18, 50), (18, 97), (90, 97), (90, 50), r=13), 1, .6), (part(AWN, .45, 1), .27, .6), (part(AWN, 0, .47), 0, .28)]),
    health=(("#FF2B5E", "#FF4A8A", "#FF86B0"), [("M54 34C50 20 42 13 32 13C18 13 11 24 11 37C11 60 34 78 54 95", 0, .45), ("M54 95C74 78 97 60 97 37C97 24 90 13 76 13C60 13 54 26 54 40V62", .45, 1)]),
    food=(("#FFB52E", "#FF7A4F", "#FF3D8B"), [(bend((26, 60), (54, 104), (82, 60), r=9), 0, .3), ("M84 50C70 46 44 46 32 39", .45, .55), ("M76 32C66 29 50 28 42 21", .7, .78), ("M22 58C40 62 72 60 86 51", .3, .45), ("M29 39C44 44 68 41 78 33", .55, .7), ("M39 22C46 27 62 26 65 19C67 13 61 9 55 9", .78, 1)]),
    home=(("#F2541B", "#FF8A1F", "#FFC93A"), [(bend((20, 46), (20, 95), (43, 95), (43, 66), (65, 66), (65, 95), (88, 95), (88, 46), r=9), 1, .4), (bend((7, 55), (54, 13), (101, 55), r=8), 0, .4)]),
    pets=(("#7A35E8", "#C13BD6", "#FF6A8E"), [(CATL, .5, 0), (CATR, .5, 1)]))


def ribbon(job, px, dark):
    n = 2 * px; hues, l = RIB[job]; hues = np.array([hx(h) for h in hues]); u = n / 108; c, a = np.zeros((n, n, 3), np.float32), np.zeros((n, n), np.float32); k = n // 4
    y, x = (np.mgrid[:k, :k] + .5) * 108 / k
    for d, t0, t1 in l:
        m = mask([G([L(d, "a", W)], size=Z)], n); p = 54 + (spaced(d, 1.6) - 54) * Z; q = ((x[..., None] - p[:, 0]) ** 2 + (y[..., None] - p[:, 1]) ** 2).argmin(-1) / (len(p) - 1)
        at = np.asarray(Image.fromarray((t0 + (t1 - t0) * q).astype(np.float32)).resize((n, n), Image.BICUBIC)); h = np.stack([np.interp(at, np.linspace(0, 1, len(hues)), hues[:, i]) for i in range(3)], -1)
        shade = np.clip(blur(m, 4.2 * u) * 1.25, 0, 1) * (1 - m); s = shade[..., None]; c = c * (1 - s) + c ** 1.5 * .60 * s              # darker where the band goes below
        c = over(c, (h, m)); a = np.maximum(a, m)
    return done(c, a, px)


STYLE = dict(name="One Ribbon", halo=.95, has=tuple(RIB), draw=ribbon)
