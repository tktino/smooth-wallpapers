"""Writes live.json: a brown tabby with white and a long-haired black cat with a white bib, side by side on a window seat. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.79), (0, 3.0, 13), 0, 41, 205, 100)
SEAT, WALL, FRAME, SKY_, GRAY, BLACK, POT, PLANT, CURTAIN, YARN, BASE_, ROD = range(12)
AT = {GRAY: (-1.04, 0.30, 0.22, 1.24), BLACK: (1.02, 0.30, 0.20, 1.24)}       # x, y, z, size


def build(swing=(0, 0), shut=(False, False), alone=False):
    def parts(x, y, z):
        if alone:                                                # only the cats: to know where they are
            yield cat(x, y, z, GRAY, AT[GRAY], swing[0]), GRAY
            yield cat(x, y, z, BLACK, AT[BLACK], swing[1]), BLACK
            return
        yield box(x, y - 0.10, z - 0.45, 3.10, 0.20, 1.20, 0.09), SEAT
        yield np.minimum(box(x, y + 0.62, z - 0.40, 3.2, 0.54, 1.12, 0.02), box(x, y + 0.12, z - 0.45, 3.3, 0.05, 1.24, 0.02)), BASE_
        wall_ = z + 1.05
        win = np.maximum(np.abs(x) - 2.35, np.abs(y - 1.95) - 1.62)
        yield np.maximum(wall_, -np.maximum(win, -0.45 - wall_)), WALL
        yield np.maximum(y + 1.10, -9), 12
        yield z + 1.48, SKY_
        f = np.maximum(np.abs(win - 0.05) - 0.11, np.abs(z + 1.0) - 0.13)
        f = np.minimum(f, np.maximum(np.minimum(np.abs(np.abs(x) - 0.80) - 0.05, np.abs(y - 2.45) - 0.045), np.maximum(win, np.abs(z + 1.25) - 0.05)))
        yield f, FRAME
        q = np.abs(x) - 2.62 - 0.30 * np.exp(-((y - 1.45) / 0.35) ** 2) * -1 + 0.0
        w = np.where(y > 1.45, 0.62 - 0.10 * np.clip(3.6 - y, 0, 2.2), 0.34 + 0.10 * np.clip(1.45 - y, 0, 3))
        yield np.maximum(np.maximum(np.abs(np.abs(x) - 2.88) - w, np.abs(z + 0.72 - 0.06 * np.sin(np.abs(x) * 26 * 0.5 / w)) - 0.045), np.maximum(y - 3.78, -0.9 - y)) * 0.5, CURTAIN
        yield np.minimum(np.maximum(np.hypot(y - 3.82, z + 0.72) - 0.05, np.abs(x) - 3.7), ball(np.abs(x) - 3.7, y - 3.82, z + 0.72, 0.12)), ROD
        yield cat(x, y, z, GRAY, AT[GRAY], swing[0]), GRAY
        yield cat(x, y, z, BLACK, AT[BLACK], swing[1]), BLACK
        r = np.hypot(x - 2.42, z - 0.05)
        yield turned(r, y - 0.30, [(0, 0.24), (0.42, 0.33), (0.46, 0.37), (0.54, 0.36)], False), POT
        d = None
        for i in range(11):
            g, k = i * 2.4, 0.4 + 0.6 * float(chance(i, 5.0))
            e = stick(x, y, z, (2.42, 0.80, 0.05), (2.42 + 0.40 * k * math.cos(g), 1.35 + 0.55 * float(chance(i, 6.0)), 0.05 + 0.32 * k * math.sin(g)), 0.03, 0.016)
            e = np.minimum(e, ball(x - 2.42 - 0.42 * k * math.cos(g), y - 1.40 - 0.55 * float(chance(i, 6.0)), z - 0.05 - 0.34 * k * math.sin(g), 0.17, 0.10, 0.15))
            d = e if d is None else np.minimum(d, e)
        yield d * 0.8, PLANT
        q = ball(x + 2.35, y - 0.56, z - 0.55, 0.26) + 0.012 * np.sin((x + y * 0.6) * 44)
        yield q * 0.8, YARN
        yield np.maximum(np.hypot(y - 0.33 - 0.0 * x, z - 0.95 - 0.12 * np.sin(x * 4)) - 0.022, np.abs(x + 2.0) - 0.42), YARN

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#C85A5A", "#5E7A86", "#F4EADA", "#1A2460", "#8A7458", "#1C1614", "#F0E4CC", "#4A9A52", "#E8C87A", "#4AA0C8", "#A8683C", "#C89A4A", "#8A5636")])[m].copy()
        emit = np.zeros_like(base)
        s = m == SEAT
        k = (np.floor(x / 0.31 + 40) + np.floor(z / 0.31 + 40)) % 2
        line = (np.abs(np.modf(np.abs(x / 0.155 + 40))[0] - 0.5) > 0.44) | (np.abs(np.modf(np.abs(z / 0.155 + 40))[0] - 0.5) > 0.44)
        c = np.where((k > 0)[:, None], rgb("#B84850"), rgb("#D87A6A")) * np.where(line, 1.25, 1)[:, None] * (0.85 + 0.25 * chance(np.floor(x * 30), np.floor(z * 30)))[:, None]
        base = np.where(s[:, None], c, base)
        w = m == WALL
        base = np.where(w[:, None], base * (2.0 if NIGHT else 3.0) * (0.88 + 0.16 * (np.abs(np.modf(np.abs(x / 0.5 + 20))[0] - 0.5) < 0.22) + 0.10 * (rough(x * 8, y * 8) - 0.5))[:, None], base)
        o = (m == BASE_) | (m == 12)
        base = np.where(o[:, None], base * grain(p, 0.6)[:, None], base)
        gap = (m == BASE_) & (np.abs(np.modf(np.abs(x / 1.55 + 20.5))[0] - 0.5) > 0.485)
        base = np.where(gap[:, None], base * 0.5, base)
        base = np.where((m == 12)[:, None], rgb("#8A5636") * planks(x, z, 0.5, 2.6)[:, None], base)
        q = m == SKY_
        if NIGHT:
            moon_ = np.hypot(x - 1.55, y - 2.95)
            c = mix(rgb("#6A62B8"), rgb("#141C54"), (y - 0.6) / 2.6)
            c = c + rgb("#A8B0FF") * (0.5 * np.exp(-np.clip(moon_ - 0.34, 0, 9) * 2.4))[:, None]
            c = np.where((moon_ < 0.34)[:, None], rgb("#FFF6D8") * (0.86 + 0.2 * rough(x * 5, y * 5))[:, None], c)
            c = np.where(((moon_ > 0.45) & (chance(np.floor(x * 16), np.floor(y * 16)) < 0.02))[:, None], rgb("#FFFFFF"), c)
        else:
            c = mix(rgb("#D8EEF8"), rgb("#5AA8E8"), (y - 0.6) / 2.6)
            c = mix(c, rgb("#FFFFFF"), np.clip(rough(x * 1.2, y * 2.4, 0.0) * 5 - 2.5, 0, 0.9))
        for i, col in enumerate(("#3E4488", "#2C3468", "#1E2650") if NIGHT else ("#A8D0D0", "#7AB890", "#4E9A5A")):
            top = 1.72 - 0.36 * i + (0.30 * rough(x * 2.2 + 7 * i, i * 1.0, 0.0, 2) if i < 2 else 0.46 * rough(x * 3.2, 3.0, 0.0, 3))
            c = np.where((y < top)[:, None], rgb(col) * (0.88 + 0.24 * rough(x * 7, y * 7, i))[:, None], c)
        emit = np.where(q[:, None], c, emit)
        base = np.where((m == CURTAIN)[:, None], base * (0.86 + 0.22 * (np.abs(np.modf(np.abs(y * 2.2 + 20))[0] - 0.5) < 0.09))[:, None], base)
        base = np.where((m == POT)[:, None], np.where((np.abs(np.modf(np.abs(y * 5.5 + x * 2.5))[0] - 0.5) < 0.18)[:, None], rgb("#4A86B0"), base), base)
        base = np.where((m == PLANT)[:, None], mix(rgb("#2A7A4A"), rgb("#9AD86A"), rough(x * 8, y * 8, z * 8)), base)
        for kind, closed in ((GRAY, shut[0]), (BLACK, shut[1])):
            f = m == kind
            if f.any():
                base[f], emit[f] = coat(p[f], n[f], kind, AT[kind], closed, 0.058 if NIGHT else 0.034)
        fur = (m == GRAY) | (m == BLACK)
        return dict(base=base, emit=emit, thin=(m == PLANT) * 0.4 + (m == CURTAIN) * 0.5 + fur * 0.15, gloss=(m == POT) * 0.3 + (m == BLACK) * 0.12)
    return Scene(parts, surface, [((-8.2, -1.12, -1.5), (8.2, 7.0, 1.9)), ((-8.2, -1.12, 1.8), (8.2, -0.9, 6.5))], fade([(0, "#3A4A78"), (1, "#22305A")]), sun=(0.35, 0.55, 0.76), warm="#B8C0F0", bright=0.70, cool="#5A68A8", dim=0.65, lamps=[((-3.4, 2.4, 3.2), "#FFC078", 3.6), ((1.3, 2.4, -0.55), "#B0C0FF", 1.2)], airy=(CURTAIN,))


FINE = Shot(shot.at, shot.eye, 0, 41 * 4 / 3, 218, 14, 284, shot.cell * 3 / 4)   # the cats in smaller pixels


def close(**how):
    p, _, _ = FINE.take(build(**how))
    _, c, _ = FINE.take(build(alone=True, **how))
    on = c > 0.4
    whiskers(p, on, FINE, AT, 0.92 if NIGHT else 1)
    return p, on


pic, cover, _ = shot.take(build())
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 40)
near, cats = close()
sheet = Sheet([(pic, mask), (near, cats), (near, cats), (near, cats)], 91, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
layers += FINE.cut(sheet, sheet.rows(near, cats, 0.012), 0.4)


def part(x0, x1, y0, y1, **how):
    """The cats again: only what is different there."""
    p, on = close(**how)
    new = np.zeros_like(cats)
    if on[y0:y1, x0:x1].any():
        new[y0:y1, x0:x1] = (np.abs(p - near).sum(-1) > 0.05)[y0:y1, x0:x1]
    return p, new


H_ = FINE.wide // 2
for closed, x0, x1, keys in (((True, False), 0, H_, ((0, 0), (0.30, 1), (0.322, 0), (0.62, 1), (0.70, 0), (1, 0))), ((False, True), H_, 2 * H_, ((0, 0), (0.12, 1), (0.142, 0), (0.17, 1), (0.192, 0), (0.80, 1), (0.90, 0), (1, 0)))):
    p, on = part(x0, x1, 0, 130, shut=closed)
    layers += FINE.cut(sheet, sheet.rows(p, on, 0.012), 0.4, moves=[move("alpha", 8, *keys, ease="step")])
for k, (sway, side) in enumerate((((-1, 0), 0), ((1, 0), 0), ((0, 1), 1), ((0, -1), 1))):   # tips of the tails
    p, on = part(0 if side == 0 else H_, H_ if side == 0 else 2 * H_, 150, 232, swing=sway)
    keys = ((0, 0), (0.25, 1), (0.5, 0), (1, 0)) if k % 2 == 0 else ((0, 0), (0.75, 1), (1, 1))
    layers += FINE.cut(sheet, sheet.rows(p, on, 0.012), 0.4, moves=[move("alpha", 4 if side == 0 else 6, *keys, ease="step")])
bx, by = shot.spot(0.0, 2.1, -1.4)
if NIGHT:                                                        # fireflies outside
    for i in range(5):
        layers.append(pixels(["x"], {"x": "#F6FFB0"}, shot.cell, 0.3, shot.at, (round(bx + (i - 2) * 38, 1), round(by + 40 * float(chance(i)), 1)), moves=[move("x", 12, -9, 9, -9, phase=i * 0.3 % 1), move("y", 8, 7, -8, 7, phase=i * 0.5 % 1), move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.25, 1), (0.6, 0), (1, 0), phase=i * 0.4 % 1)], _glow="star"))
else:                                                            # a butterfly outside
    a = along(12, lambda t: (bx + 70 * math.cos(6.28319 * t), by + 18 * math.sin(6.28319 * 2 * t)), 32, turn=False)
    layers += frames([["o.o", "oxo", "o.o"], [".o.", ".x.", ".o."]], {"o": "#FFB03A", "x": "#5A3A2A"}, shot.cell, 0.5, 0.3, shot.at, (0, 0), moves=a)
write(__file__, layers + [shot.under("#2A1E28" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=0.4)
