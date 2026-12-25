"""Writes live.json: Socks hides in a cardboard box and pops up again, Tiny keeps watch beside it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *
NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.79), (0, 3.0, 13), 0, 40, 205, 100)
FLOOR, WALL, BOX, RUG_, SKIRT, MOUSE, EAR, PAPER, SHELF, POT, LEAF, LAMP, FEATHER, STICK = range(14)
BX, BZ, BW, BH, BD = -1.05, 0.05, 1.18, 1.02, 0.80
ROW = [Books(1.0, 1.9, 2.62, -1.35, 4, 0.50, 0.12), Books(-2.3, -1.45, 2.62, -1.35, 8, 0.50, 0.12)]


def cast(s):
    hide = s.get("hide", 0)
    return [Cat(GRAY, (1.45, 0, 0.25, 1.12), turn=s.get("tiny", (-20, 6, -6)), gaze=s.get("see", (-0.030, -0.010)), closed=s.get("shut", 0) == 1, swing=s.get("tail", 0), way=[(-0.35, 0.12, -0.20), (-0.80, 0.10, 0.12), (-0.76, 0.09, 0.46), (-0.52, 0.09, 0.68)]),
            Cat(BLACK, (BX, 1.62 - 0.50 * hide, 0.36 - 0.10 * hide, 1.14), "peek", turn=s.get("socks", (0, 4, -9)), paws=not hide, closed=s.get("shut", 0) == 2, gaze=s.get("look", (0, 0)))]


def build(s):
    who = cast(s)

    def parts(x, y, z):
        for i, c in enumerate(who):
            d = c.dist(x, y, z)
            if i:                                                # what is in the box stays in the box
                d = np.maximum(d, np.where(y < BH, np.maximum(np.maximum(np.abs(x - BX) - BW + 0.05, z - BZ - BD + 0.03), 0.12 - y), -9) * 0.9) if s.get("hide") else np.maximum(d, np.where((y < BH - 0.02) & (z < BZ + BD), np.maximum(np.abs(x - BX) - BW + 0.05, 0.12 - y), -9) * 0.9)
            yield d, 80 + i
        if s.get("alone"):
            return
        yield y, FLOOR
        yield np.minimum(z + 1.7, 9), WALL
        yield box(x, y - 0.14, z + 1.68, 9, 0.14, 0.06, 0.02), SKIRT
        X, Z = x - BX, z - BZ
        hull = np.maximum(box(X, y - BH / 2, Z, BW, BH / 2, BD, 0.01), -box(X, y - BH / 2 - 0.10, Z, BW - 0.04, BH / 2 + 0.08, BD - 0.04))
        q = np.abs(X) - BW                                       # three flaps stand open, the fourth is folded in
        u, v = spin(q, y - BH, -38)
        side = np.maximum(np.maximum(np.abs(v) - 0.022, np.abs(u - 0.33) - 0.33), np.abs(Z) - BD + 0.02)
        u, v = spin(-Z - BD, y - BH, 48)
        behind = np.maximum(np.maximum(np.abs(v) - 0.022, np.abs(u - 0.30) - 0.30), np.abs(X) - BW + 0.02)
        yield np.minimum(np.minimum(hull, side), behind) * 0.85, BOX
        yield np.maximum(np.hypot((x - 0.2) / 1.45, z - 0.75) - 1.95, np.abs(y - 0.02) - 0.03) * 0.7, RUG_
        mx, mz = 0.42, 1.55                                      # a toy mouse
        d = melt(ball(x - mx, y - 0.17, z - mz, 0.27, 0.17, 0.17), ball(x - mx + 0.22, y - 0.14, z - mz - 0.02, 0.13, 0.10, 0.11), 0.08)
        t = np.maximum(np.hypot(y - 0.07, z - mz - 0.10 * np.sin((x - mx) * 9)) - 0.020, np.abs(x - mx - 0.48) - 0.26) * 0.7
        yield np.minimum(d, t), MOUSE
        yield np.minimum(ball(x - mx + 0.10, y - 0.32, z - mz - 0.10, 0.075, 0.085, 0.03), ball(x - mx + 0.10, y - 0.32, z - mz + 0.10, 0.075, 0.085, 0.03)), EAR
        d = None
        for i in range(7):                                       # crumpled paper that was in the box
            a, b = -2.35 + 0.30 * (i % 4) + 0.1 * (i // 4), 1.32 + 0.24 * (i // 4)
            e = ball(x - a, y - 0.12, z - b, 0.17, 0.12, 0.14) + 0.07 * (rough(x * 9 + i, y * 9, z * 9, 2) - 0.5)
            d = e if d is None else np.minimum(d, e)
        yield d * 0.7, PAPER
        yield np.minimum(box(np.abs(x + 0.13) - 1.65, y - 2.55, z + 1.40, 0.82, 0.05, 0.30, 0.01), 9), SHELF
        yield np.min([b.dist(x, y, z) for b in ROW], 0), 14
        r = np.hypot(x - 2.18, z + 1.38)
        yield turned(r, y - 2.60, [(0, 0.15), (0.26, 0.21), (0.28, 0.23), (0.34, 0.23)], False), POT
        d = None
        for i in range(8):                                       # a plant that hangs down
            g = i * 0.79
            e = None
            for k in range(4):
                a = 0.16 + 0.10 * k
                w = ball(x - 2.18 - a * math.cos(g) * (0.8 + 0.3 * float(chance(i))), y - 2.98 - 0.10 * math.sin(k * 1.4) + 0.16 * k * k * 0.35 * (0.5 + float(chance(i, 2.0))), z + 1.38 - a * abs(math.sin(g)) * 0.8, 0.085, 0.065, 0.07)
                e = w if e is None else np.minimum(e, w)
            d = e if d is None else np.minimum(d, e)
        yield d, LEAF

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ["#9A6238", "#C08A5A", "#C8955A", "#4A7A8A", "#F0E4D0", "#A8A8B4", "#F0A0A8", "#F2EEE4", "#8A5A34", "#E8E0D0", "#4E9A54", "#FFFFFF", "#E8503C", "#C8A060"] + ["#808080"] * 80])[m].copy()
        emit = np.zeros_like(base)
        base = np.where((m == FLOOR)[:, None], base * planks(x, z, 0.45, 2.8)[:, None], base)
        base = np.where((m == SHELF)[:, None], base * grain(p, 0.6)[:, None], base)
        w = m == WALL
        base = np.where(w[:, None], base * ((1.0 if NIGHT else 1.12) * np.where(np.abs(np.modf(np.abs(x / 0.46 + 20))[0] - 0.5) < 0.24, 1.10, 1))[:, None], base)
        b = m == BOX
        X, Z = x - BX, z - BZ
        rib = np.abs(np.modf(np.abs(X * 16 + 40))[0] - 0.5)
        c = base * (0.88 + 0.12 * (rib < 0.3) + 0.24 * (rough(x * 4, y * 4, z * 4) - 0.5))[:, None]
        face_ = b & (Z > BD - 0.03) & (y < BH - 0.01)
        tape = face_ & (np.abs(X) < 0.10)
        # printed on it: this way up, and a fish
        ax, ay = np.abs(np.abs(X - 0.72) - 0.13), y - 0.50
        arrow = face_ & ((ax < 0.028) & (np.abs(ay) < 0.18) | (np.abs(ay - 0.17 + ax * 1.1) < 0.036) & (ax < 0.10))
        under = face_ & (np.abs(y - 0.25) < 0.022) & (np.abs(X - 0.72) < 0.27)
        u, v = X + 0.62, y - 0.50
        fish = face_ & ((np.hypot(u / 0.27, v / 0.15) < 1) | (np.abs(v) < (u - 0.16) * 0.9) & (u > 0.2) & (u < 0.40)) & ~(np.hypot(u + 0.14, v - 0.03) < 0.028)
        c = np.where(tape[:, None], rgb("#E0C08A"), c)
        c = np.where((arrow | under | fish)[:, None], rgb("#7A4A2A"), c)
        base = np.where(b[:, None], c, base)
        r = np.hypot((x - 0.2) / 1.45, z - 0.75)
        a = np.arctan2(z - 0.75, (x - 0.2) / 1.45)
        c = np.where((r > 1.80)[:, None], rgb("#F2E2C4"), np.where((np.abs(r - 1.50 - 0.08 * np.sin(a * 24)) < 0.05)[:, None], rgb("#F0B85A"), np.where((np.abs(r - 1.12) < 0.05)[:, None], rgb("#F2E2C4"), base)))
        base = np.where((m == RUG_)[:, None], c * (0.75 + 0.4 * chance(np.floor(x * 26), np.floor(z * 20)))[:, None], base)
        base = np.where((m == LEAF)[:, None], mix(rgb("#2A7A44"), rgb("#8ACA62"), rough(x * 9, y * 9, z * 9)), base)
        k = m == 14
        if k.any():
            base[k] = np.where((x[k] > 0)[:, None], ROW[0].color(x[k], y[k]), ROW[1].color(x[k], y[k]))
        eye = (m == MOUSE) & (np.hypot(x - 0.13, y - 0.18) < 0.025)
        base = np.where(eye[:, None], rgb("#16120F"), base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, thin=((m >= 80) * 0.15 + (m == LEAF) * 0.4), gloss=(m == FLOOR) * 0.2 + tape * 0.3 + (m == POT) * 0.4)
    return Scene(parts, surface, [((-8.2, -0.02, -1.75), (8.2, 7.2, 1.95)), ((-8.2, -0.02, 1.9), (8.2, 0.10, 6.5))], fade([(0, "#6A5A58"), (1, "#3A3040")]), sun=(-0.45, 0.60, 0.66), warm="#B4BCF0", bright=0.60, cool="#6A68A8", dim=0.62, lamps=[((-0.6, 4.4, 2.9), "#FFC080", 4.2), ((3.4, 3.2, 1.6), "#FFB470", 1.9)])


stage, sheet, layers, PLAIN_ = home(shot, build, cast)
# up, down, only the eyes: left, right. And up again.
low = dict(hide=1, tiny=(-24, 16, -4), see=(-0.03, -0.03))
low["look"] = (0.035, 0)
layers += stage.act(sheet, 12, low, (0, 0), (0.40, 1), (0.72, 0), (1, 0))
layers += stage.act(sheet, 12, {**low, "look": (-0.035, 0)}, (0, 0), (0.52, 1), (0.64, 0), (1, 0), over=low)
layers += stage.act(sheet, 12, dict(shut=2), (0, 0), (0.14, 1), (0.158, 0), (0.86, 1), (0.878, 0), (1, 0))
layers += stage.act(sheet, 12, dict(tiny=(0, 3, 4), see=(0, 0)), (0, 0), (0.22, 1), (0.36, 0), (1, 0))
layers += stage.act(sheet, 12, dict(shut=1), (0, 0), (0.05, 1), (0.07, 0), (0.78, 1), (0.80, 0), (1, 0))
layers += stage.act(sheet, 4, dict(tail=1), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
write(__file__, layers + [shot.under("#3A2418" if NIGHT else "#8A5A38")], [PLAIN_, PLAIN_], [0, 1], L, still=0.4)
