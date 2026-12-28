"""City Corner as a tall picture that can show what is going on: a ride, the charge, music. day or night."""
import pathlib, sys, math, json, time, pickle
import numpy as np
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / "tools"))
from looks import *
import touch, cats
from world import Tree

WIDE, HIGH = 352, 468                                            # dots; a phone shows the 216 around the middle
EYE, FLOOR, SCALE = (0.0, 6.4, 19.0), 2.6, 13.0
MID, FOOT = 0.5 + 13 / 352, 0.0                                  # the side street stands a little right of the middle
ROW0 = 326                                                       # the row of the ground at z = 0
STILL = (MID, (ROW0 - FLOOR * SCALE) / HIGH)
R, ZT = 3.4, 2.6                                                 # the bend of the rails, and the street they lead to
ROAD, WALK, HOUSE, ROOF, AWN, LAMP, GLOW, WOOD, LEAF, TRIM, SIGN, SEAT, SHADE, TANK, RADIO, BODY, TROOF, WHEEL, LIGHT_, BED = range(20)
# from x to x, height, color, how many windows side by side
FRONT = ((-20.6, -15.9, 9.4, "#5E86B0", 3), (-15.8, -11.4, 7.6, "#E0B060", 3), (-11.3, -6.9, 8.9, "#C8604A", 3), (-6.8, -2.35, 10.9, "#F0DDB4", 2), (2.35, 7.0, 6.5, "#5EA8A0", 3), (7.1, 11.4, 9.5, "#D88A9C", 3), (11.5, 15.8, 7.4, "#E8CFA0", 3), (15.9, 20.6, 9.9, "#8A78B4", 3))
SIDE = [(s, -5.7 - 5.2 * i, 5.0, 6.0 + 4.2 * float(chance(i, s + 2.0, 1.0)), ("#C87A5A", "#E8D0A4", "#7AA8B8", "#D8A05A", "#C890A0", "#A8B884")[(i * 2 + (s > 0)) % 6]) for i in range(11) for s in (-1, 1)]


def track(s):
    """Where the rails are: s metres before the end of the bend. Behind it they go to the left."""
    bend = R * math.pi / 2
    if s >= bend:
        return np.array([0.0, ZT - R - (s - bend)])
    if s >= 0:
        a = (bend - s) / R
        return np.array([-R + R * math.cos(a), ZT - R + R * math.sin(a)])
    return np.array([-R + s, ZT])


def tram_at(s):
    """Middle and heading of a tram whose middle is at s: it stands on two bogies."""
    a, b = track(s - 1.6), track(s + 1.6)
    return (a + b) / 2, math.atan2(*(a - b)[::-1])


def light_of(part, more=()):
    light = lamps_("clear", part)
    k = 1.5
    lamps = [] if part == "day" else [((-7.6, 3.15, 0.35), "#FFB860", 2.6 * k), ((3.2, 3.15, 0.35), "#FFB860", 2.6 * k), ((-4.6, 1.5, -0.6), "#FFC878", 1.6 * k), ((4.7, 1.5, -0.6), "#FFC878", 1.4 * k), ((0, 3.2, -14), "#FFB860", 3.0), ((0, 3.2, -30), "#FFB860", 4.0)]
    return light, lamps + list(more)


def the_cat(part, **q):
    say = dict(kind=cats.BLACK if part == "day" else cats.GRAY, at=(4.05, 6.74, -2.2, 1.06), pose="sit")
    puss = cats.Cat(**say)
    puss.say = say
    return touch.posed(puss, **q) if q else puss


def street(part, cat=None, windows=0, tram=None, door=0.0, play=False):
    """cat: a Cat, False for none; windows: how many are lit in the tall house; tram: how far it still has to go, or None."""
    lit = part != "day"
    tree = Tree(9.6, 0.1, 1.15, 4, "round", "summer")
    if tram is not None:
        (tx, tz), th = tram_at(tram)
        tc, ts = math.cos(th), math.sin(th)

    def own(x, z):                                               # in the tram: u to its front, v to its side
        return (x - tx) * tc + (z - tz) * ts, -(x - tx) * ts + (z - tz) * tc

    def parts(x, y, z):
        yield y + 0.0 * x, ROAD
        near = z - 7.6                                            # the pavement on this side
        yield np.maximum(y - 0.14, -near) * 0.9, WALK
        lx = np.maximum(x + 3.4, 0)                               # the pavement at the corners is round
        yield np.maximum(y - 0.14, np.where(z > ZT - R, np.hypot(lx, np.maximum(z - ZT + R, 0)) - 1.72, x + 1.68)) * 0.9, WALK
        rx = np.maximum(3.2 - x, 0)
        yield np.maximum(y - 0.14, np.where(z > -0.2, np.hypot(rx, np.maximum(z + 0.2, 0)) - 1.2, 2.0 - x)) * 0.9, WALK
        for a, b, h, _, _n in FRONT:
            m, w = (a + b) / 2, (b - a) / 2
            yield box(x - m, y - h / 2, z + 3.6, w, h / 2, 2.0, 0.02), HOUSE
            yield np.minimum(box(x - m, y - h, z + 3.6, w + 0.10, 0.15, 2.14, 0.03), box(x - m, y - 2.62, z + 3.6, w + 0.02, 0.07, 2.08, 0.02)), TRIM
            yield box(x - m, y - h - 0.12, z + 3.6, w - 0.1, 0.13, 1.9, 0.02), ROOF
        i = np.clip(np.round((-5.7 - 2.5 - z) / 5.2), 0, 10)      # the houses along the side street
        zz = z - (-5.7 - 2.5 - 5.2 * i)
        for s in (-1, 1):
            h = np.array([q[3] for q in SIDE if q[0] == s])[i.astype(int)]
            yield box(s * x - 5.3, y - h / 2, zz, 2.95, h / 2, 2.52, 0.02) * 0.9, HOUSE
            yield box(s * x - 5.3, y - h, zz, 3.07, 0.14, 2.56, 0.02) * 0.9, TRIM
        for m, w in ((-4.58, 1.85), (4.68, 1.95)):               # striped awnings
            t = z + 1.6
            yield np.maximum(np.maximum(np.abs(y - 2.42 + 0.42 * t) - 0.045, np.abs(x - m) - w), np.maximum(-t, t - 1.15)) * 0.8, AWN
            yield np.maximum(np.maximum(np.abs(t - 1.13) - 0.035, np.abs(x - m) - w), np.abs(y - 1.83 - 0.05 * np.cos(x * 14)) - 0.10) * 0.8, AWN
        r = np.hypot(x - 5.9, z + 4.0)                            # a water tank
        yield turned(r, y, [(7.4, 0.72), (8.6, 0.72), (8.65, 0.80), (9.3, 0.05)], False), TANK
        yield np.maximum(np.hypot(np.abs(x - 5.9) - 0.45, np.abs(z + 4.0) - 0.45) - 0.05, np.abs(y - 7.0) - 0.5), TRIM
        for a in (-7.6, 3.2):                                    # street lamps
            r = np.hypot(x - a, z - 0.35)
            yield np.minimum(turned(r, y, [(0.1, 0.16), (0.4, 0.13), (0.5, 0.055), (2.85, 0.045), (2.9, 0.16)], False), turned(r, y, [(3.36, 0.24), (3.5, 0.16), (3.62, 0.02)], False)), LAMP
            yield turned(r, y, [(2.9, 0.12), (3.36, 0.19)], False), GLOW
        yield tree.wood(x, y, z), WOOD
        yield tree.leaf(x, y, z), LEAF
        yield np.minimum(box(x - 7.4, y - 0.52, z - 0.0, 0.85, 0.05, 0.24, 0.02), np.minimum(box(x - 7.4, y - 0.86, z + 0.25, 0.85, 0.17, 0.04, 0.02), box(np.abs(x - 7.4) - 0.7, y - 0.3, z + 0.05, 0.05, 0.2, 0.2, 0.01))), SEAT
        for a in (4.6, 6.2):                                     # tables outside
            r = np.hypot(x - a, z + 0.35)
            yield np.minimum(turned(r, y, [(0.14, 0.18), (0.2, 0.04), (0.74, 0.04), (0.76, 0.34), (0.82, 0.34)], False), box(np.abs(x - a) - 0.5, y - 0.42, z + 0.35, 0.14, 0.04, 0.16, 0.02)), SEAT
        # the sign of the stop, and boxes of flowers on this side
        yield np.minimum(np.hypot(x + 2.75, z - 0.75) - 0.045 + 9 * (y > 2.5), box(x + 2.75, y - 2.55, z - 0.75, 0.30, 0.30, 0.04, 0.05)), SIGN
        for a in (-7.2, -1.2, 4.8, 10.8, -13.2):
            yield box(x - a, y - 0.36, z - 9.0, 1.25, 0.24, 0.34, 0.03), SEAT
            yield ball(x - a, y - 0.60, z - 9.0, 1.2, 0.26 + 0.05 * np.sin(x * 11) * np.sin(z * 9), 0.32) * 0.8, BED
        # a small radio beside the cat
        yield np.minimum(box(x - 2.86, y - 6.98, z + 1.8, 0.36, 0.25, 0.12, 0.05), stick(x, y, z, (2.62, 7.2, -1.8), (2.42, 7.8, -1.8), 0.03)), RADIO
        if cat:
            yield cat.dist(x, y, z), 80
        if tram is not None:
            u, v = own(x, z)
            yield box(u, y - 1.32, v, 2.6, 0.96, 0.84, 0.24), BODY
            yield box(u, y - 2.40, v, 2.35, 0.17, 0.74, 0.14), TROOF
            yield np.maximum(np.hypot(np.abs(np.abs(u) - 1.6) - 0.36, y - 0.26) - 0.25, np.abs(np.abs(v) - 0.66) - 0.10), WHEEL
            yield np.minimum(ball(u - 2.58, y - 0.86, np.abs(v) - 0.50, 0.15), ball(u - 2.5, y - 2.36, v, 0.15)), LIGHT_

    cols = {ROAD: "#5C6070", WALK: "#C9C2B4", HOUSE: "#FFFFFF", ROOF: "#6A6470", AWN: "#D8483E", LAMP: "#2E4A48", GLOW: "#FFE2A0", WOOD: "#6A4A34", LEAF: "#4E9A3E", TRIM: "#F4EDE0", SIGN: "#2E6AC0", SEAT: "#A8683C", TANK: "#A8724A", RADIO: "#D8403A", BODY: "#E8463C", TROOF: "#F4EDE0", WHEEL: "#2A2A34", LIGHT_: "#FFF0B0", BED: "#4E8A3E"}
    table = np.stack([rgb(cols.get(i, "#808080")) for i in range(100)])
    WARM = rgb("#FFC86A")

    def facade(p, n, x0, wide, h, c, many, i, side):
        """A wall with windows. x0: along it. Gives colors, light and gloss."""
        X, Y = x0, p[:, 1]
        wall = c * (0.88 + 0.2 * rough(X * 4, Y * 4, i))[:, None]
        row = np.floor(Y / 0.16)
        bricks = (i.astype(int) % 2 == 0)
        gap = (np.modf(Y / 0.16)[0] < 0.16) | (np.modf(np.abs(X / 0.36 + 0.5 * (row % 2)))[0] < 0.08)
        brick = np.where(gap[:, None], wall * 0.76, wall * (0.88 + 0.24 * chance(np.floor(X / 0.36 + 0.5 * (row % 2)), row))[:, None])
        wall = np.where(bricks[:, None], brick, wall)
        u = X / wide * many
        j, f = np.floor(u), (np.modf(np.abs(u))[0] - 0.5) * wide / many
        fl = (Y - 2.7) / 1.55
        r, g = np.floor(fl), (np.modf(np.abs(fl))[0] - 0.48) * 1.55
        half = np.where(many == 2, 0.66, 0.36)
        on = (Y > 2.75) & (Y < h - 0.30) & (r * 1.55 + 2.7 + 1.40 < h)
        win = on & (np.abs(f) < half) & (np.abs(g) < 0.50)
        rim = on & (np.abs(f) < half + 0.08) & (np.abs(g + 0.02) < 0.60) & ~win
        bars = win & ((np.abs(f) < 0.03) | (np.abs(g - 0.06) < 0.03))
        glass = mix(rgb("#3E5A7E"), rgb("#A8D0EE"), np.clip(0.5 + g + 0.5 * f, 0, 1)) if part == "day" else np.tile(rgb("#28345E"), (len(X), 1))
        some = (chance(j + 7 * i, r + 3, 2.0) < (0.34 if side else 0.22)) & (many != 2) if lit else np.zeros(len(X), bool)
        if windows:
            some = some | ((many == 2) & (r * 2 + j < windows))
        wall = np.where(rim[:, None], rgb("#FFF8EA"), wall)
        wall = np.where(win[:, None], glass, wall)
        wall = np.where(bars[:, None], rgb("#FFF8EA"), wall)
        k = np.where(many == 2, 1.0, 0.62)
        e = np.where((win & some & ~bars)[:, None], WARM * ((0.75 + 0.35 * np.clip(0.5 + g, 0, 1)) * k)[:, None], 0)
        return wall, e, win * 0.6

    def surface(p, n, m):
        x, y, z = p.T
        base = table[m].copy()
        emit, gloss = np.zeros_like(base), np.zeros(len(x))
        h = m == HOUSE
        fr = h & (z > -5.65)
        for i, (a, b, tall, c, many) in enumerate(FRONT):
            k = np.flatnonzero(fr & (x > a - 0.04) & (x < b + 0.04))
            if not len(k):
                continue
            face = n[k][:, 2] > 0.6
            wide, X = b - a, x[k] - a
            w, e, g = facade(p[k], n[k], np.where(face, X, z[k] + 5.6), np.where(face, wide, 4.0), tall, np.tile(rgb(c), (len(k), 1)), np.where(face, many, 3), np.full(len(k), float(i)), False)
            shoplike = a in (-6.8, 2.35)
            Y = y[k]
            shop = face & (Y < 2.1) & (Y > 0.35) & (np.abs(X - wide / 2) < wide / 2 - 0.32) if shoplike else face & (Y < 1.95) & (np.abs(X - wide * 0.5) < 0.42)
            post = shop & shoplike & (np.abs(np.modf(np.abs(X / 0.86 + 0.1))[0] - 0.5) > 0.455)
            inside = mix(rgb("#FFDC98"), rgb("#D88A48"), np.clip(rough(X * 5, Y * 6, 1.0 + i) * 1.4 - 0.2, 0, 1)) if shoplike else np.tile(rgb("#7A3E34"), (len(k), 1))
            w = np.where(shop[:, None], inside * (1 if lit else 0.75), w)
            w = np.where(post[:, None], rgb("#FFF8EA"), w)
            if lit and shoplike:
                e = np.where((shop & ~post)[:, None], inside * 0.9, e)
            base[k], emit[k], gloss[k] = w, e, g
        k = np.flatnonzero(h & ~fr)
        if len(k):
            i = np.clip(np.round((-8.2 - z[k]) / 5.2), 0, 10)
            zz = z[k] + 8.2 + 5.2 * i + 2.5
            s = np.sign(x[k])
            col = np.array([rgb(q[4]) for q in SIDE]).reshape(11, 2, 3)[i.astype(int), (s > 0).astype(int)]
            tall = np.array([q[3] for q in SIDE]).reshape(11, 2)[i.astype(int), (s > 0).astype(int)]
            base[k], emit[k], gloss[k] = facade(p[k], n[k], np.clip(zz, 0, 5), np.full(len(k), 5.0), tall, col, np.full(len(k), 3), 20 + i * 2 + (s > 0) + (i % 2), True)
        aw = m == AWN
        s = np.modf(np.abs(x * 1.7 + 30))[0] < 0.5
        base = np.where((aw & s)[:, None], rgb("#FFF8EC"), np.where((aw & (x > 0))[:, None], rgb("#2E8A78"), base))
        w = m == WALK
        slab = (np.modf(np.abs(x / 0.8 + 30))[0] < 0.05) | (np.modf(np.abs(z / 0.8 + 30))[0] < 0.05)
        base = np.where(w[:, None], base * (0.9 + 0.2 * chance(np.floor(x / 0.8), np.floor(z / 0.8)))[:, None] * np.where(slab, 0.80, 1)[:, None], base)
        r = m == ROAD
        if r.any():
            base = np.where(r[:, None], base * (0.88 + 0.24 * rough(x * 5, z * 5))[:, None], base)
            zebra = (np.abs(x - 4.9) < 1.3) & (np.modf(np.abs(z / 0.86 + 30))[0] < 0.55) & (z > 1.3) & (z < 7.4)
            line = (np.abs(z - 5.3) < 0.06) & (np.modf(np.abs(x / 1.6 + 30))[0] < 0.55) & (np.abs(x - 4.9) > 1.9)
            base = np.where((r & (zebra | line))[:, None], rgb("#F2EEE4") * 0.85, base)
            q = np.hypot(x + R, z - ZT + R)                       # how far from the middle of the rails
            off = np.where(z < ZT - R, np.abs(x), np.where(x > -R, np.abs(q - R), np.abs(z - ZT)))
            stone = r & (off < 1.05)
            base = np.where(stone[:, None], rgb("#847C7A") * (0.8 + 0.3 * chance(np.floor(x / 0.3), np.floor(z / 0.3)))[:, None], base)
            rail = r & (np.abs(off - 0.58) < 0.055)
            base = np.where(rail[:, None], rgb("#C8D0DC") if part == "day" else rgb("#A8B4D8"), base)
            gloss = np.where(rail, 1.2, gloss)
        lf = m == LEAF
        if lf.any():
            base[lf] = tree.paint(p[lf], n[lf])
        if lit:
            emit = np.where((m == GLOW)[:, None], rgb("#FFE6A8"), emit)
        b = m == BED
        if b.any():
            dot = chance(np.floor(x * 7), np.floor(z * 7), np.floor(y * 7))
            for lo, c in ((0.62, "#F26A7A"), (0.76, "#FFD24E"), (0.88, "#FFF4EC")):
                base = np.where((b & (dot > lo))[:, None], rgb(c), base)
        s = m == SIGN
        if s.any():
            on = s & (y > 2.27)
            base = np.where((s & ~on)[:, None], rgb("#50586A"), base)
            X, Y = x + 2.75, y - 2.55
            t = on & (((np.abs(Y - 0.10) < 0.045) & (np.abs(X) < 0.17)) | ((np.abs(X) < 0.05) & (Y < 0.12) & (Y > -0.18)))
            base = np.where(t[:, None], rgb("#FFFFFF"), base)
        q = m == RADIO
        if q.any():
            X, Y = x - 2.86, y - 6.98
            base = np.where((q & (np.hypot(X + 0.13, Y) < 0.15))[:, None], rgb("#3A2A2A"), base)
            on = q & (np.abs(X - 0.17) < 0.12) & (np.abs(Y - 0.04) < 0.10)
            base = np.where(on[:, None], rgb("#FFE8B0") if play else rgb("#8A7A6A"), base)
            if play:
                emit = np.where(on[:, None], rgb("#FFE8A0"), emit)
        base = np.where((m == TANK)[:, None], base * np.where(np.abs(np.modf(np.arctan2(x - 5.9, z + 4.0) * 3 + 20)[0] - 0.5) > 0.44, 0.6, 1)[:, None], base)
        ct = m == 80
        if ct.any():
            base[ct], emit[ct] = cat.coat(p[ct], n[ct])
        if tram is not None:
            u, v = own(x, z)
            b = m == BODY
            base = np.where((b & (y > 1.42))[:, None], rgb("#FFF4DC"), base)
            base = np.where((b & (np.abs(y - 0.86) < 0.055))[:, None], rgb("#FFD24A"), base)
            a = np.modf(np.abs(u / 0.80 + 20.5))[0] - 0.5
            front = np.abs(u) > 2.42
            win = b & (np.abs(y - 1.78) < 0.28) & np.where(front, np.abs(v) < 0.60, (np.abs(a) < 0.41) & (np.abs(u) < 2.36))
            base = np.where(win[:, None], rgb("#7EB4DC") if not lit else rgb("#FFD684"), base)
            dr = b & ~front & (np.abs(u) < 0.42) & (y > 0.52) & (y < 2.08)
            gap = dr & (np.abs(u) < 0.42 * door)
            edge = dr & ~gap & ((np.abs(u) > 0.37) | (np.abs(np.abs(u) - 0.42 * door) < 0.03))
            base = np.where(edge[:, None], rgb("#8A2A28"), base)
            who = win & ~dr & ~front & (np.hypot(a * 0.80, y - 1.68) < 0.16) & (chance(np.floor(u / 0.80 + 20.5), 3.0) < 0.6)
            shine = rgb("#FFD684") * 0.95
            if lit:
                emit = np.where(win[:, None], shine, emit)
            emit = np.where(gap[:, None], rgb("#FFE09A") * (1.0 if lit else 0.9), emit)
            emit = np.where((m == LIGHT_)[:, None], rgb("#FFF6D0"), emit)
            base, emit = np.where(who[:, None], rgb("#5A3A3A"), base), np.where((who & lit)[:, None], rgb("#5A3A3A") * 0.8, emit)
            gloss = np.where(b, 0.4 + win * 0.5, gloss)
        return dict(base=base, emit=emit, gloss=gloss + (m == LAMP) * 0.4, thin=(lf | aw) * 0.4)
    return parts, surface


BOXES = [((-20.8, 0, -5.9), (20.8, 11.3, 1.5)), ((-30, -0.05, -64), (30, 0.16, 14)), ((-8.4, 0, -63.5), (8.4, 10.6, -5.5)), ((-15, 0, 8.2), (13, 1.0, 9.6))]
HAZE = {"day": "#BFDDF0", "night": "#24346A"}


def shoot(part, area=None, sharp=3, lamps=(), **q):
    """A part of the picture: (left, right, top, bottom) in dots. Gives the picture and what is not sky."""
    x0, x1, y0, y1 = area or (0, WIDE, 0, HIGH)
    light, all_ = light_of(part, lamps)
    air_ = fade([(0, "#C8D4E0"), (1, "#7EA8D8")]) if part == "day" else fade([(0, "#3E4C8C"), (1, "#182148")])
    boxes = list(BOXES)
    if q.get("cat"):
        boxes.append(((2.3, 6.5, -3.6), (5.8, 9.4, -0.6)))
    if q.get("tram") is not None:
        (a, b), _ = tram_at(q["tram"])
        boxes.append(((a - 2.9, 0, b - 2.9), (a + 2.9, 2.7, b + 2.9)))
    sc = Scene(*street(part, **q), boxes, air_, sun=(-0.55, 0.62, 0.56), lamps=all_, **light)
    far = {}
    real = sc.look
    haze = rgb(HAZE[part])
    def look(o, d, px):                                          # what is far away is pale
        t = sc.march(o, d)
        c, a = np.zeros((len(o), 3), F), np.isfinite(t).astype(F)
        for i in np.array_split(np.where(a > 0)[0], max(1, int(a.sum()) // 60000)):
            if len(i):
                c[i] = sc.light(o[i] + d[i] * t[i, None], d[i], px)
        k = np.where(a > 0, np.clip((np.where(a > 0, t, 0) - 27) / 85, 0, 1) ** 0.8 * (0.85 if part == "day" else 0.6), 0)
        return c + (haze - c) * k[:, None] * a[:, None], a
    sc.look = look
    still = ((WIDE * STILL[0] - x0) / (x1 - x0), (HIGH * STILL[1] - y0) / (y1 - y0))
    p, a, _ = sc.picture(x1 - x0, y1 - y0, EYE, (0, FLOOR, 0), SCALE, still, sharp)
    return p, a > 0.5


def spot(x, y, z):
    return touch.spot(EYE, (0, FLOOR, 0), SCALE, STILL, (x, y, z), WIDE, HIGH)
