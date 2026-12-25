"""Writes live.json: two cats on a rug by the fire on Christmas night, beside a tree with lights and gifts under it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *
NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.79), (0, 3.0, 13), 0, 36.5, 205, 98)
FLOOR, WALL, BRICK, WOOD, _G, _B, RUG, FUR, NEEDLE, BALL, STAR, GIFT, BOW, SOCK, WREATH, LOG, WAX, IRON, WINDOW, FRAME, TINSEL, POT = range(22)
AT = {GRAY: (-1.92, 0.07, 0.75, 0.96), BLACK: (0.02, 0.07, 0.72, 0.96)}
FX = -1.0                                                        # the middle of the fireplace
TX, TZ, TALL = 1.95, -0.45, 4.75                                 # the tree
GIFTS = [(1.25, 0.95, 0.36, 0.30, 0.30, -12, 0), (2.02, 1.10, 0.30, 0.42, 0.28, 9, 1), (2.70, 0.75, 0.38, 0.27, 0.32, -20, 2), (1.72, 0.45, 0.30, 0.62, 0.26, 14, 3), (2.42, 1.50, 0.26, 0.17, 0.22, 24, 4), (3.35, 0.40, 0.42, 0.45, 0.36, 8, 1), (-3.35, 0.35, 0.40, 0.36, 0.34, 15, 2), (-3.25, 0.36, 0.24, 0.16, 0.22, -10, 0), (4.3, 0.6, 0.4, 0.3, 0.3, -14, 0), (-4.4, 0.5, 0.36, 0.5, 0.3, -9, 3)]
PAPER = (("#B8283A", "#F6D070"), ("#2A7A5A", "#F4EEE0"), ("#2E4E9A", "#E8B84E"), ("#F0E4CC", "#C8303C"), ("#7A3A86", "#F6D070"))
SOCKS = [(-2.42, "#C02E3C"), (-1.98, "#2A7A5A"), (-0.06, "#2E4E9A"), (0.38, "#C02E3C")]


def cone(y):
    """How wide the tree is at a height, tier over tier."""
    t = np.clip((TALL - y) / (TALL - 0.55), 0, 1.02)
    k = np.modf(t * 5.2 + 0.0)[0]
    return 1.30 * t ** 0.86 * (0.80 + 0.26 * k)


BALLS = []
for i in range(46):                                              # places on its boughs, spread like seeds
    h = 0.86 + (TALL - 1.25) * (1 - math.sqrt((i + 0.5) / 46))
    a = i * 2.39996
    if math.sin(a) > -0.25:
        r = float(cone(np.array([h]))[0]) * 0.97
        BALLS.append((TX + r * math.cos(a), h, TZ + r * math.sin(a), 0.070 + 0.030 * float(chance(i)), i % 5))


def build(swing=(0, 0), shut=(False, False), alone=False):
    def parts(x, y, z):
        if alone:
            yield cat(x, y, z, GRAY, AT[GRAY], swing[0]), GRAY
            yield cat(x, y, z, BLACK, AT[BLACK], swing[1]), BLACK
            return
        yield y, FLOOR
        win = np.maximum(np.abs(x + 4.65) - 0.85, np.abs(y - 2.25) - 1.15)
        yield np.maximum(z + 1.9, -np.maximum(win, -2.3 - z)), WALL
        yield z + 2.2, WINDOW
        f = np.maximum(np.abs(win - 0.04) - 0.09, np.abs(z + 1.86) - 0.10)
        yield np.minimum(f, np.maximum(np.minimum(np.abs(x + 4.65) - 0.035, np.abs(y - 2.35) - 0.035), np.maximum(win, np.abs(z + 2.0) - 0.04))), FRAME
        # the fireplace: brick, an arch, a deep mantel
        X = x - FX
        m = box(X, y - 1.32, z + 1.45, 1.62, 1.32, 0.50, 0.02)
        m = np.maximum(m, -np.maximum(arched(X, y, 0.98, 0.14, 1.12), -1.80 - z))
        m = np.minimum(m, box(X, y - 0.07, z + 1.02, 1.80, 0.07, 0.72, 0.02))
        yield m, BRICK
        yield np.minimum(box(X, y - 2.72, z + 1.36, 1.86, 0.085, 0.66, 0.02), box(X, y - 2.58, z + 1.38, 1.70, 0.07, 0.58, 0.02)), WOOD
        d = None
        for a, b, h, g in ((-0.35, -1.30, 0.28, 0.10), (0.38, -1.25, 0.28, -0.12), (0.0, -1.10, 0.29, 0.03), (0.05, -1.30, 0.47, -0.22)):
            u, v = spin(X - a, y - h, g * 57)
            e = np.maximum(np.hypot(v, z - b) - 0.115, np.abs(u) - 0.46)
            d = e if d is None else np.minimum(d, e)
        yield d, LOG
        q = np.abs(X)
        yield np.minimum(np.maximum(np.maximum(np.abs(np.modf(np.abs(X * 7 + 20))[0] - 0.5) / 7 - 0.014, np.abs(z + 0.86) - 0.02), np.maximum(np.abs(y - 0.32) - 0.18, q - 0.80)), np.minimum(np.maximum(np.hypot(y - 0.50, z + 0.86) - 0.022, q - 0.82), ball(q - 0.82, y - 0.58, z + 0.86, 0.06))), IRON
        for i, (a, _) in enumerate(SOCKS):                       # stockings
            u = x - a
            leg = box(u, y - 2.26, z + 0.66, 0.115, 0.25, 0.055, 0.045)
            foot = ball(u - 0.075, y - 1.99, z + 0.66, 0.20, 0.115, 0.075)
            yield melt(leg, foot, 0.05) * 0.8, 50 + i
            yield box(u, y - 2.47, z + 0.66, 0.145, 0.065, 0.080, 0.03), FUR
        # on the mantel: a garland, candles; over it a wreath
        g = np.hypot(y - 2.86 - 0.05 * np.sin(X * 4), z + 1.02) - 0.115
        g = np.maximum(g, q - 1.78) + 0.16 * (rough(x * 13, y * 13, z * 13, 2) - 0.45)
        ring_ = np.hypot(np.hypot(X, y - 3.72) - 0.42, z + 1.74) - 0.135 + 0.17 * (rough(x * 12, y * 12, z * 12, 2) - 0.45)
        yield np.minimum(g, ring_) * 0.6, WREATH
        bow = np.minimum(ball(np.abs(X) - 0.13, y - 3.32 - 0.25 * (np.abs(X) - 0.1), z + 1.56, 0.14, 0.085, 0.06), ball(X, y - 3.32, z + 1.53, 0.055))
        bow = np.minimum(bow, stick(np.abs(X), y, z, (0.03, 3.30, -1.56), (0.14, 3.04, -1.56), 0.035, 0.045))
        yield bow, BOW
        yield np.minimum(candle(x, y, z, (FX - 1.30, 2.80, -1.45), 0.52, 0.075), np.minimum(candle(x, y, z, (FX + 1.30, 2.80, -1.45), 0.52, 0.075), 9)), WAX
        # the rug
        r = np.hypot((x + 0.98) / 1.42, z - 0.62)
        yield (np.maximum(r - 1.62, np.abs(y - 0.03) - 0.04)) * 0.7, RUG
        # the tree
        r, a = np.hypot(x - TX, z - TZ), np.arctan2(z - TZ, x - TX)
        bough = 0.055 * np.sin(a * 17 + y * 9) + 0.05 * np.sin(a * 9 - y * 13) + 0.20 * (rough(x * 9, y * 9, z * 9, 3) - 0.5)
        yield np.maximum((r - cone(y) - bough) * 0.46, np.maximum(0.52 - y, y - TALL)), NEEDLE
        yield np.minimum(tube(r, y - 0.4, 0.13, 0.4), turned(r, y, [(0, 0.34), (0.05, 0.36), (0.36, 0.44), (0.42, 0.44)], False)), POT
        b = np.full(x.shape, 9.0, F)
        close_ = np.where((r < 1.7) & (y > 0.4))
        if len(close_[0]):
            X_, Y_, Z_ = x[close_], y[close_], z[close_]
            b[close_] = np.min([ball(X_ - c[0], Y_ - c[1], Z_ - c[2], c[3]) for c in BALLS], 0)
        b = np.where(b > 1.0, np.maximum(0.2, r - 1.6), b)
        yield b, BALL
        g = np.arctan2(y - TALL - 0.16, x - TX)
        yield np.maximum(np.hypot(x - TX, y - TALL - 0.16) - 0.17 - 0.085 * np.cos(5 * g - 1.5708), np.abs(z - TZ) - 0.06) * 0.55, STAR
        d, w = None, None
        for i, (gx, gz, gw, gh, gd, turn, _) in enumerate(GIFTS):
            u, v = spin(x - gx, z - gz, turn)
            base_ = 0.72 if i == 7 else 0.0
            yield box(u, y - base_ - gh, v, gw, gh, gd, 0.015), 60 + i
            t = y - base_ - 2 * gh
            e = np.minimum(ball(np.abs(u) - 0.105, t - 0.075, v, 0.115, 0.075, 0.055), ball(u, t - 0.05, v, 0.05))
            w = e if w is None else np.minimum(w, e)
        yield w, 49
        yield cat(x, y, z, GRAY, AT[GRAY], swing[0]), GRAY
        yield cat(x, y, z, BLACK, AT[BLACK], swing[1]), BLACK

    def surface(p, n, m):
        x, y, z = p.T
        tab = ["#7A4A2E", "#7A3E44", "#A85A48", "#6E4028", "#8A7458", "#1C1614", "#9A2E3A", "#FFF8EE", "#1E6A42", "#FFFFFF", "#FFD75A", "#FFFFFF", "#D8303E", "#FFFFFF", "#1E6A42", "#4A3024", "#FFF2D8", "#2A2830", "#1A2460", "#F0E4D4", "#E8B84E", "#B8283A"]
        base = np.stack([rgb(c) for c in tab + ["#808080"] * 27 + ["#F6D070"] + [c for _, c in SOCKS] + ["#808080"] * 40])[m].copy()
        emit = np.zeros_like(base)
        f = m == FLOOR
        base = np.where(f[:, None], base * planks(x, z, 0.40, 2.6)[:, None], base)
        w = m == WALL
        i, j = np.floor(x / 0.52 + 40), np.floor(y / 0.52 + 0.5 * (np.floor(x / 0.52 + 40) % 2))
        a, b = x / 0.52 + 40 - i - 0.5, y / 0.52 + 0.5 * (i % 2) - j - 0.5
        damask = (np.abs(a) + np.abs(b) * 0.7 < 0.20) | (np.abs(np.abs(a) + np.abs(b) * 0.7 - 0.33) < 0.025)
        base = np.where(w[:, None], base * 1.05 * np.where(damask, 1.35, 1)[:, None], base)
        low = w & (y < 1.15)
        base = np.where(low[:, None], rgb("#5A3424") * (1.5 * planks(x, y, 0.44, 9))[:, None], base)
        k = m == BRICK
        base = np.where(k[:, None], base * (1.08 * blocks(p, n, 0.36, 0.155, 0.03))[:, None], base)
        mortar = k & (np.abs(y / 0.155 - np.floor(y / 0.155) - 0.5) > 0.44)
        base = np.where(mortar[:, None], rgb("#8A7468") * 0.7, base)
        inside = k & (np.abs(x - FX) < 0.97) & (z < -0.97) & (y > 0.15) & (y < 2.08)
        base = np.where(inside[:, None], base * 0.40, base)
        o = m == WOOD
        base = np.where(o[:, None], base * grain(p, 0.7)[:, None], base)
        l = m == LOG
        base = np.where(l[:, None], base * grain(p, 1.0)[:, None], base)
        ember = l & (rough(x * 9, y * 9, z * 9, 3) > 0.47)
        emit = np.where(ember[:, None], rgb("#FF6A20") * 1.2, emit)
        s = m == WINDOW
        c = mix(rgb("#4A5298"), rgb("#141C54"), (y - 1.1) / 2.0)
        c = np.where((y < 1.55 + 0.16 * np.sin(x * 2.2) + 0.05 * rough(x * 5, 0.0))[:, None], rgb("#A8B4E0"), c)
        c = np.where((chance(np.floor(x * 14), np.floor(y * 14)) < 0.05)[:, None], rgb("#FFFFFF"), c)
        emit = np.where(s[:, None], c, emit)
        r = np.hypot((x + 0.98) / 1.42, z - 0.62)
        g = m == RUG
        ang = np.arctan2(z - 0.62, (x + 0.98) / 1.42)
        c = np.where((r > 1.50)[:, None], rgb("#F4E4C8"), np.where((r > 1.36)[:, None], rgb("#2A6A50"), np.where((np.abs(r - 1.12 - 0.07 * np.sin(ang * 22)) < 0.035)[:, None], rgb("#F4E4C8"), np.where((np.abs(r - 0.80) < 0.05)[:, None], rgb("#E8B84E"), rgb("#A8303C")))))
        base = np.where(g[:, None], c * (0.70 + 0.5 * chance(np.floor(x * 26), np.floor(z * 18)))[:, None], base)
        t = m == NEEDLE
        q = np.clip(0.55 * rough(x * 8, y * 8, z * 8, 3) + 0.5 * chance(np.floor(x * 22), np.floor(y * 22), np.floor(z * 22)), 0, 1)
        c = mix(rgb("#0E3E2A"), rgb("#4EA85E"), q)
        an = np.arctan2(z - TZ, x - TX)
        coil = np.modf(np.abs(an / 6.28319 + y * 1.35 - 0.05 * np.sin(an * 8) + 9))[0]
        c = np.where((np.abs(coil - 0.5) < 0.055)[:, None], np.where((chance(np.floor(x * 24), np.floor(y * 24)) < 0.55)[:, None], rgb("#FFE08A"), rgb("#C8923A")), c)
        base = np.where(t[:, None], c, base)
        base = np.where((m == WREATH)[:, None], mix(rgb("#12442E"), rgb("#5AB068"), q), base)
        berry = (m == WREATH) & (chance(np.floor(x * 9), np.floor(y * 9), 3.0) < 0.13)
        base = np.where(berry[:, None], np.where((chance(np.floor(x * 9), 5.0) < 0.6)[:, None], rgb("#E8303C"), rgb("#F6D070")), base)
        b = m == BALL
        if b.any():
            near_ = np.argmin(np.stack([(x[b] - c[0]) ** 2 + (y[b] - c[1]) ** 2 + (z[b] - c[2]) ** 2 for c in BALLS]), 0)
            base[b] = np.stack([rgb(c) for c in ("#E0303E", "#F2C24A", "#3E7AD8", "#F0EAF4", "#B84AA0")])[np.array([c[4] for c in BALLS])[near_]]
        star_ = m == STAR
        emit = np.where(star_[:, None], mix(rgb("#FFB830"), rgb("#FFF4B8"), np.clip(1.1 - np.hypot(x - TX, y - TALL - 0.16) * 5, 0, 1)) * 1.2, emit)
        for i, (gx, gz, gw, gh, gd, turn, c_) in enumerate(GIFTS):
            e = m == 60 + i
            if not e.any():
                continue
            u, v = spin(x - gx, z - gz, turn)
            Y = y - (0.72 if i == 7 else 0.0)
            c = np.broadcast_to(rgb(PAPER[c_][0]), base.shape)
            if c_ % 3 == 0:
                d = np.modf(np.abs((u + Y + v) * 5 + 20))[0] < 0.5
            elif c_ % 3 == 1:
                d = np.hypot(np.modf(np.abs((u + v) * 7 + 20))[0] - 0.5, np.modf(np.abs((Y + v * 0.6) * 7 + 20))[0] - 0.5) < 0.24
            else:
                a1, b1 = np.modf(np.abs((u + v) * 6 + 20))[0] - 0.5, np.modf(np.abs((Y + v * 0.6) * 6 + 20))[0] - 0.5
                d = (np.abs(a1) * np.abs(b1) < 0.012) & (np.abs(a1) + np.abs(b1) < 0.34)
            c = np.where(d[:, None], c * 0.45 + rgb(PAPER[c_][1]) * 0.42, c)
            ribbon_ = (np.abs(u) < 0.05) | (np.abs(v) < 0.05) & (np.abs(n[:, 0]) + np.abs(n[:, 1]) > 0.5)
            c = np.where(ribbon_[:, None], rgb(PAPER[c_][1]), c)
            base = np.where(e[:, None], c, base)
        for i, (a, _) in enumerate(SOCKS):
            e = (m == 50 + i) & (((np.abs(np.modf(np.abs(y * 7))[0] - 0.5) < 0.16) if i % 2 else (np.hypot(np.modf(np.abs((x - a) * 9 + 20.5))[0] - 0.5, np.modf(np.abs(y * 9))[0] - 0.5) < 0.24)))
            base = np.where(e[:, None], rgb("#FFF4E4"), base)
        base = np.where((m == FUR)[:, None], base * (0.75 + 0.4 * chance(np.floor(x * 30), np.floor(y * 30)))[:, None], base)
        wax = m == WAX
        emit = np.where(wax[:, None], rgb("#FFB45A") * (0.5 * np.exp(-np.clip(3.3 - y, 0, 2) * 4))[:, None], emit)
        for kind, closed in ((GRAY, shut[0]), (BLACK, shut[1])):
            f_ = m == kind
            if f_.any():
                base[f_], emit[f_] = coat(p[f_], n[f_], kind, AT[kind], closed, 0.060)
        gold = (m == BALL) | (m == 49)
        return dict(base=base, emit=emit, gloss=f * 0.35 + b * 1.0 + (m == 49) * 0.6 + (m == IRON) * 0.6 + (m >= 60) * 0.25 + (m == BLACK) * 0.12, thin=(t | wax) * 0.3 + ((m == GRAY) | (m == BLACK)) * 0.15)
    lamps = [((FX, 0.95, -0.25), "#FF8A34", 3.4), ((FX, 1.3, 3.4), "#FFB070", 1.7), ((TX - 0.5, 2.4, 1.3), "#FFD080", 1.9), ((TX, TALL + 0.1, 0.4), "#FFD880", 1.0), ((-3.6, 3.6, 2.2), "#FFB070", 0.9), ((FX, 3.7, 0.2), "#FFB870", 0.9), ((4.4, 3.0, 2.2), "#FFB070", 1.0)]
    return Scene(parts, surface, [((-8.2, -0.02, -2.22), (8.2, 6.9, 2.35)), ((-8.2, -0.02, 2.3), (8.2, 0.06, 6.5))], fade([(0, "#38202C"), (1, "#22162C")]), sun=(0.30, 0.55, 0.78), warm="#A8A4E0", bright=0.40, cool="#6A4C84", dim=0.55, lamps=lamps, airy=(LOG, IRON, STAR))


FINE = Shot(shot.at, shot.eye, 0, shot.scale * 4 / 3, 146, 26, 288, shot.cell * 3 / 4)   # the cats in smaller pixels


def close(**how):
    p, _, _ = FINE.take(build(**how))
    _, c, _ = FINE.take(build(alone=True, **how))
    _, c = None, c > 0.4
    whiskers(p, c, FINE, AT, 0.95)
    return p, c


pic, cover, _ = shot.take(build())
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 44)
near, cats_ = close()
sheet = Sheet([(pic, mask), (near, cats_), (near, cats_), (near, cats_)], 91, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
fx, fy = shot.spot(FX, 0.34, -1.0)
layers += halo(shot.at, [(round(fx, 1), round(fy - 34, 1), 132)], "#FF9A40", 0.40, (0.7, 1, 0.78, 0.95, 0.7), 3)
for i, (a, s) in enumerate(((-37, 0.9), (-20, 1.25), (0, 1.55), (19, 1.3), (36, 0.95))):   # the fire
    layers += burning(shot.at, (round(fx + a, 1), round(fy + 2, 1)), shot.cell, s, i * 0.27, 0.40, (0.75, 1.0, 0.8, 1.0, 0.6)[i])
layers += rise(shot.at, (round(fx, 1), round(fy - 28, 1)), shot.cell, 5, 58, 52, ["#FFC04A", "#FF8A30", "#FFE08A"], 3, 0.40, 3)
sx, sy = shot.spot(TX, TALL + 0.16, TZ)
layers += halo(shot.at, [(round(sx, 1), round(sy, 1), 46)], "#FFD870", 0.42, (0.55, 1, 0.55), 4, levels=3)
SHINE = ("#FF5A4A", "#FFD84A", "#5AC8FF", "#7AF08A", "#FF8AD0")
for c in range(5):                                               # the lights on the tree: five colors that take turns
    spots = []
    for i in range(64):
        h = 0.80 + (TALL - 1.15) * (1 - math.sqrt((i + 0.5) / 64))
        a = i * 2.39996 + 1.1
        if i % 5 == c and math.sin(a) > -0.05:
            r = float(cone(np.array([h]))[0]) * 1.03
            spots.append(shot.spot(TX + r * math.cos(a), h, TZ + r * math.sin(a)))
    C = shot.cell
    d = "".join(rect(round(x + (i - 0.5) * C, 1), round(y + (j - 0.5) * C, 1), round(C, 2), round(C, 2)) for x, y in spots for i, j in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)))
    layers.append(path(d, SHINE[c], 0.4, shot.at, _glow="fire", moves=[move("alpha", 4, 1, 0.15, 1, phase=c / 5)]))
for a, h in ((FX - 1.30, 3.42), (FX + 1.30, 3.42)):    # candles
    x, y = shot.spot(a, h - 0.08, -1.45)
    layers += burning(shot.at, (round(x, 1), round(y, 1)), shot.cell, 0.42, abs(a) % 1, 0.4)[:4]
layers += FINE.cut(sheet, sheet.rows(near, cats_, 0.012), 0.42)


def part(x0, x1, y0, y1, **how):
    """The cats again: only what is different there."""
    p, on = close(**how)
    new = np.zeros_like(cats_)
    new[y0:y1, x0:x1] = (on & (np.abs(p - near).sum(-1) > 0.05))[y0:y1, x0:x1]
    return p, new


H_ = int(FINE.wide / 2 + shot.spot(FX, 0, 0.7)[0] / FINE.cell)
for closed, x0, x1, keys in (((True, False), 0, H_, ((0, 0), (0.30, 1), (0.322, 0), (0.62, 1), (0.70, 0), (1, 0))), ((False, True), H_, FINE.wide, ((0, 0), (0.12, 1), (0.142, 0), (0.17, 1), (0.192, 0), (0.80, 1), (0.90, 0), (1, 0)))):
    p, on = part(x0, x1, 0, 95, shut=closed)
    layers += FINE.cut(sheet, sheet.rows(p, on, 0.012), 0.42, moves=[move("alpha", 8, *keys, ease="step")])
for k, (sway, side) in enumerate((((-1, 0), 0), ((1, 0), 0), ((0, 1), 1), ((0, -1), 1))):   # tips of the tails
    p, on = part(0 if side == 0 else H_, H_ if side == 0 else FINE.wide, 95, 172, swing=sway)
    keys = ((0, 0), (0.25, 1), (0.5, 0), (1, 0)) if k % 2 == 0 else ((0, 0), (0.75, 1), (1, 1))
    layers += FINE.cut(sheet, sheet.rows(p, on, 0.012), 0.42, moves=[move("alpha", 4 if side == 0 else 6, *keys, ease="step")])
write(__file__, layers + [shot.under("#2A1A20")], [PLAIN_, PLAIN_], [0, 1], L, still=0.4)
