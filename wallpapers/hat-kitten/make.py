"""Writes live.json: a tabby kitten with white under a hat that is too big, on a pile of spell books. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 3.0, 13), 0, 40, 205, 95)
TABLE, FUR, HAT, BAND, BOOK, PAGE, WAX, BRASS, WALL, SHELF, STAR = range(11)
WALL_C = ("#5A3E6E")
ROW = [Books(-6.2, -1.9, 1.62, -1.75, 3), Books(1.9, 6.2, 1.62, -1.75, 5), Books(-6.2, -2.2, 0.42, -1.75, 7), Books(2.3, 6.2, 0.42, -1.75, 9)]
PILE = [(0.10, 0.15, 0.15, 1.18, 0.85, 0), (-0.05, 0.42, 0.12, 1.05, 0.78, 5), (0.06, 0.67, 0.13, 0.94, 0.74, 8)]   # x, y, half high, half wide, half deep, color
TOP = 0.80


def cast(s):
    """A kitten: a cat with a body that is small for its head."""
    c = Cat(GRAY, (0, TOP, -0.02, 0.86), head=(0, 1.60, 0.24), turn=s.get("turn", (0, 2, 4)), gaze=s.get("see", (0, 0)), closed=bool(s.get("shut")), way=[(-0.40, 0.14, -0.20), (-0.80, 0.16, 0.0), (-1.06, 0.46 + 0.05 * s.get("wag", 0), 0.0), (-1.04 - 0.12 * s.get("wag", 0), 0.92, 0.0), (-1.16 - 0.30 * s.get("wag", 0), 1.24, 0.02)])
    c.k, c.brows = 1.30, 0
    return [c]


def build(s):
    who = cast(s)

    def parts(x, y, z):
        yield who[0].dist(x, y, z), 80
        if s.get("alone"):
            return
        yield np.maximum(y, z - 6.4), TABLE
        yield (z + 2.0), WALL
        # the hat, pushed back a little, its tip bent over
        Y, Z = spin(y - TOP - 1.76, z - 0.08, 9)
        r = np.hypot(x, Z)
        brim = np.maximum(np.abs(Y + 0.03 - 0.10 * np.sin(np.arctan2(Z, x) * 2 + 0.6) * np.clip(r, 0, 1.1) - 0.05 * r) - 0.035, r - 1.13) * 0.8
        bend = 0.42 * np.clip(Y - 0.75, 0, 2) ** 1.6
        q = np.hypot(x - bend, Z + 0.08 * Y)
        cone = np.maximum(q - np.interp(Y, [0, 0.30, 0.80, 1.35, 1.62], [0.66, 0.56, 0.36, 0.14, 0.03]) - 0.02 * np.sin(Y * 15 + x * 3), np.maximum(-Y, Y - 1.62)) * 0.62
        yield np.minimum(brim, cone), HAT
        yield np.maximum(q - np.interp(Y, [0, 0.30], [0.69, 0.59]), np.abs(Y - 0.15) - 0.11) * 0.7, BAND
        a = np.arctan2(Y - 0.17, x)
        yield np.maximum(np.hypot(x, Y - 0.17) - 0.13 - 0.05 * np.cos(5 * a - 1.57), np.abs(Z - 0.64) - 0.05) * 0.6, STAR
        d, w = None, None
        for bx, by, h, a_, b_, _ in PILE:
            cover = np.maximum(box(x - bx, y - by, z, a_, h, b_, 0.02), -box(x - bx - 0.03, y - by, z - 0.06, a_, h - 0.03, b_))
            d = cover if d is None else np.minimum(d, cover)
            e = box(x - bx - 0.0, y - by, z - 0.0, a_ - 0.05, h - 0.028, b_ - 0.04)
            w = e if w is None else np.minimum(w, e)
        yield d, BOOK
        yield w, PAGE
        c = np.minimum(candle(x, y, z, (-1.72, 0.10, 0.75), 0.92, 0.12), candle(x, y, z, (1.95, 0.10, 0.45), 0.52, 0.12))
        yield c, WAX
        r1, r2 = np.hypot(x + 1.72, z - 0.75), np.hypot(x - 1.95, z - 0.45)
        r = np.minimum(r1, r2)
        yield np.minimum(turned(r, y, [(0, 0.34), (0.05, 0.36), (0.09, 0.30), (0.11, 0.16)], False), stick(x, y, z, (-1.72, 0.98, 0.75), (-1.72, 1.10, 0.75), 0.012)), BRASS
        yield np.minimum(box(x, y - 1.57, z + 1.75, 9, 0.05, 0.30), box(x, y - 0.37, z + 1.75, 9, 0.05, 0.30)), SHELF
        yield np.min([b.dist(x, y, z) for b in ROW], 0), 11

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#8A5636", "#A2A8BA", "#5A3A9A", "#2E1E52", "#8E2F3C", "#F0DFB8", "#FFF2D8", "#D8A040", WALL_C, "#6E4630", "#FFD75A") + ("#808080",) * 80])[m].copy()
        emit = np.zeros_like(base)
        t = m == TABLE
        base = np.where(t[:, None], base * (planks(z, x, 0.62, 3.2) * (0.8 + 0.3 * rough(x * 2, z * 8)))[:, None], base)
        w = m == WALL
        b2 = base * (2.2 if NIGHT else 3.4) * blocks(p, n, 0.9, 0.45)[:, None]
        base = np.where(w[:, None], b2, base)
        h = m == HAT
        i, j = np.floor(x * 3.1 + 20), np.floor(y * 3.1)
        a, b = np.modf(np.abs(x * 3.1 + 20))[0] - 0.5 - 0.3 * (chance(i, j) - 0.5), np.modf(np.abs(y * 3.1))[0] - 0.5 - 0.3 * (chance(i, j, 3.0) - 0.5)
        st = h & (chance(i, j, 7.0) < 0.42) & (np.abs(a) * np.abs(b) < 0.0011) & (np.abs(a) + np.abs(b) < 0.15)
        base = np.where(h[:, None], base * (0.72 + 0.5 * rough(x * 7, y * 7, z * 7))[:, None], base)
        base = np.where(st[:, None], rgb("#FFE08A"), base)
        k = m == BOOK
        for bx, by, hh, *_, col in PILE:
            s = k & (np.abs(y - by) < hh + 0.005)
            base = np.where(s[:, None], rgb(COVERS[col]) * (0.85 + 0.25 * rough(x * 9, y * 9))[:, None], base)
            g = s & (np.abs(np.abs(x - bx) - 0.62) < 0.035) & (z > 0.5) | s & (z > 0.5) & (np.abs(y - by) < 0.03) & (np.abs(x - bx) < 0.34)
            base = np.where(g[:, None], rgb("#E8BE5E"), base)
        base = np.where((m == PAGE)[:, None], base * (0.78 + 0.3 * (np.modf(np.abs(y * 34))[0] < 0.6))[:, None], base)
        base = np.where((m == SHELF)[:, None], base * grain(p, 0.6)[:, None], base)
        for b in ROW:
            on = (m == 11) & (x > b.x0 - 0.1) & (x < b.x1 + 0.1) & (y > b.y - 0.03) & (y < b.y + b.h + 0.03)
            if on.any():
                base[on] = b.color(x[on], y[on]) * 0.75
        wax = m == WAX
        emit = np.where(wax[:, None], rgb("#FFB45A") * (0.5 * np.exp(-np.clip(np.where(x < 0, 1.02, 0.62) - y, 0, 2) * 3.2))[:, None], emit)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, gloss=t * 0.25 + (m == BRASS) * 0.8, thin=wax * 0.3 + (m >= 80) * 0.15)
    return Scene(parts, surface, [((-8.2, -0.02, -2.02), (8.2, 6.6, 6.5))], fade([(0, "#2A1E40"), (1, "#1A1430")]), sun=(-0.35, 0.55, 0.76), warm="#C8A8E0", bright=0.55, cool="#6A58A8", dim=0.55, lamps=[((-1.72, 1.45, 1.35), "#FFB04A", 2.6), ((1.95, 1.05, 1.15), "#FFB04A", 1.7)])


stage, sheet, layers, PLAIN_ = home(shot, build, cast, up=218, down=0, wall=(6, 80))
layers += stage.act(sheet, 8, dict(shut=1), (0, 0), (0.42, 1), (0.442, 0), (0.80, 1), (0.822, 0), (0.85, 1), (0.872, 0), (1, 0))
layers += stage.act(sheet, 24, dict(see=(0.034, 0.030)), (0, 0), (0.05, 1), (0.13, 0), (1, 0))
layers += stage.act(sheet, 24, dict(see=(-0.034, 0.030)), (0, 0), (0.55, 1), (0.60, 0), (1, 0))
layers += stage.act(sheet, 4, dict(wag=-0.8), (0, 0), (0.25, 1), (0.5, 0), (1, 0))      # the tail: rest, one way, rest, the other way
layers += stage.act(sheet, 4, dict(wag=0.9), (0, 0), (0.75, 1), (1, 1))
flames = [(*shot.spot(-1.72, 1.10, 0.75), 0.92), (*shot.spot(1.95, 0.66, 0.45), 0.8)]
layers += halo(shot.at, [(flames[0][0], flames[0][1] - 8, 118), (flames[1][0], flames[1][1] - 8, 92)], "#FFB45A", 0.34)
for i, (x, y, s) in enumerate(flames):
    layers += burning(shot.at, (round(x, 1), round(y + 3, 1)), shot.cell, s, i * 0.4, 0.45)
for i in range(7):                                               # little lights that circle the hat
    a = along(12, lambda t, i=i: (12 + (92 + 7 * (i % 3)) * math.cos(6.28319 * (t + i / 7)), -190 + (17 + 4 * (i % 2)) * math.sin(6.28319 * (t + i / 7)) + 6 * math.sin(6.28319 * 2 * t + i)), 24, turn=False)
    big = i % 2 == 0
    layers.append(pixels(["..x..", "..x..", "xxxxx", "..x..", "..x.."] if big else [".x.", "xxx", ".x."], {"x": ("#FFE88A", "#FFFFFF", "#B8E0FF")[i % 3]}, shot.cell, 0.6, shot.at, (0, 0), moves=[*a, move("alpha", 3, 0.95, 0.35, 0.95, phase=i * 0.29 % 1)], _glow="fire"))
write(__file__, layers + [shot.under("#3A2430" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=1)
