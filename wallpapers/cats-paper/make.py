"""Writes live.json: Socks on the bathroom floor in a whole roll of unrolled paper, kicking, Tiny beside it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *
NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.79), (0, 3.4, 13), 0, 40, 205, 100)
FLOOR, WALL, TUB, PAPER, ROLL, CORE, METAL, MAT, TOWEL, DUCK, BEAK, PLANT, POT, FOOT = range(14)
RX, RY = -1.95, 1.95                                             # the holder on the wall


def cast(s):
    k = s.get("kick", 0)
    return [Cat(GRAY, (1.74, 0, -0.15, 1.08), turn=s.get("tiny", (-14, 12, -5)), gaze=s.get("see", (-0.02, -0.03)), closed=s.get("shut", 0) == 1, swing=s.get("tail", 0), way=[(-0.35, 0.12, -0.20), (-0.80, 0.10, 0.12), (-0.76, 0.09, 0.46), (-0.52, 0.09, 0.68)]),
            Cat(BLACK, (-0.42, 0.04, 0.95, 1.10), "flop", breath=k, turn=s.get("socks", (10, -4, 48)), closed=s.get("shut", 0) == 2, swing=s.get("flick", 0), way=[(0.95, 0.20, 0.05), (1.35, 0.13, 0.15), (1.52, 0.12, -0.12), (1.50, 0.12, -0.45)])]


def trail(x):                                                    # where the paper lies on the floor
    return 1.95 + 0.30 * np.sin(x * 1.7 + 0.6) - 0.05 * x


def build(s):
    who = cast(s)

    def parts(x, y, z):
        for i, c in enumerate(who):
            yield c.dist(x, y, z), 80 + i
        if s.get("alone"):
            return
        yield y, FLOOR
        yield z + 1.75, WALL
        # paper: down from the roll, along the floor, over the cat
        f = 0.05 * np.sin(y * 5)
        hang = np.maximum(np.maximum(np.abs(z + 1.35 - f * 0.6) - 0.018, np.abs(x - RX - f) - 0.24), np.maximum(y - RY, 0.05 - y))
        w = trail(x)
        lie = np.maximum(np.maximum(np.abs(y - 0.035 - 0.055 * np.abs(np.sin(x * 4.2))) - 0.016, np.abs(z - w) - 0.23), np.abs(x - 0.1) - 3.1) * 0.7
        z2 = np.interp(z, [-1.35, 1.9], [0, 1])
        run = np.maximum(np.maximum(np.abs(y - 0.03 - 0.05 * np.abs(np.sin(z * 4))) - 0.016, np.abs(x - RX + 0.75 * np.sin(z2 * 3.1416) * 0.6) - 0.24), np.maximum(-1.36 - z, z - 1.9)) * 0.7
        X = (x + 0.42) / 1.10                                    # a loop around its belly
        r = np.hypot((y - 0.46) / 1.0, (z - 0.95) / 1.05)
        loop_ = np.maximum(np.abs(r - 0.545 - 0.02 * np.sin(np.arctan2(y - 0.46, z - 0.95) * 5)) - 0.018, np.abs(X - 0.10 - 0.16 * np.sin(np.arctan2(y - 0.4, z - 0.95) + 0.6)) - 0.15) * 0.8
        pile = None                                              # shreds
        for i in range(7):
            a, b = float(chance(i, 1.0)) * 4.6 - 2.2, 2.05 + 0.9 * float(chance(i, 2.0))
            e = box(x - a, y - 0.05 - 0.05 * np.sin((x - a) * 9 + i), z - b - 0.3 * (x - a), 0.13, 0.014, 0.10)
            pile = e if pile is None else np.minimum(pile, e)
        yield np.min([hang, lie, run, loop_, pile * 0.5], 0), PAPER
        r = np.hypot(y - RY, z + 1.42)
        yield np.maximum(np.maximum(r - 0.17, np.abs(x - RX) - 0.25), 0.075 - r), ROLL
        yield np.maximum(np.abs(np.hypot(y - RY, z + 1.42) - 0.075) - 0.012, np.abs(x - RX) - 0.26), CORE
        yield np.minimum(np.maximum(np.hypot(y - RY, z + 1.42) - 0.03, np.abs(x - RX) - 0.34), np.minimum(stick(x, y, z, (RX + 0.33, RY, -1.42), (RX + 0.33, RY + 0.06, -1.75), 0.035), tube(np.hypot(x - RX - 0.33, y - RY - 0.06), z + 1.72, 0.10, 0.04))), METAL
        X, Z = x - 1.35, z + 1.05                                # the tub
        q = np.hypot(np.maximum(np.abs(X) - 1.15, 0), Z * 1.35)
        wide = np.interp(y, [0.25, 0.6, 1.45], [0.45, 0.66, 0.78])
        tub = np.maximum(np.maximum(q - wide, np.abs(y - 0.86) - 0.62), -np.maximum(q - wide + 0.08, 0.5 - y))
        yield np.minimum(tub, np.hypot(q - 0.80, y - 1.48) - 0.07) * 0.7, TUB
        yield np.min([ball(np.abs(X) - 1.0, y - 0.10, Z - 0.30, 0.13, 0.12, 0.13), ball(np.abs(X) - 1.0, y - 0.26, Z - 0.27, 0.10, 0.12, 0.10)], 0), FOOT
        yield np.min([stick(x, y, z, (2.95, 1.4, -1.2), (2.95, 2.15, -1.2), 0.045), stick(x, y, z, (2.95, 2.15, -1.2), (2.55, 2.15, -1.15), 0.045), stick(x, y, z, (2.55, 2.15, -1.15), (2.55, 1.98, -1.15), 0.05), ball(np.abs(x - 2.95) - 0.16, y - 1.75, z + 1.15, 0.07)], 0), METAL
        u = x + 0.38                                             # a towel on its rail
        yield np.maximum(np.maximum(np.abs(z + 1.60 - 0.03 * np.sin(x * 14)) - 0.05, np.abs(u) - 0.42), np.abs(y - 2.42) - 0.58) * 0.8, TOWEL
        yield np.minimum(np.maximum(np.hypot(y - 3.0, z + 1.60) - 0.035, np.abs(u) - 0.62), ball(np.abs(u) - 0.62, y - 3.0, z + 1.62, 0.07)), METAL
        d = melt(ball(x - 0.55, y - 1.68, z + 0.60, 0.17, 0.12, 0.13), ball(x - 0.45, y - 1.86, z + 0.58, 0.10), 0.04)
        yield np.minimum(d, ball(x - 0.38, y - 1.74, z + 0.60, 0.08, 0.05, 0.08)), DUCK
        yield ball(x - 0.36 + 0.02, y - 1.85, z + 0.51, 0.06, 0.03, 0.05), BEAK
        yield np.maximum(np.maximum(np.abs(x - 0.4) - 2.3, np.abs(z - 0.62) - 0.78), np.abs(y - 0.012) - 0.02) * 0.8, MAT

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ["#E0E8E4", "#8ABAB4", "#F8F6F0", "#FFFDF6", "#FFFDF6", "#C8A070", "#D8DCE0", "#5A9AA8", "#F0A07A", "#FFD23A", "#F0803A", "#4E9A54", "#C8683C", "#E8C060"] + ["#808080"] * 80])[m].copy()
        emit = np.zeros_like(base)
        i, j = np.floor(x / 0.52 + 40), np.floor(z / 0.52 + 40)       # eight-sided tiles with small ones between
        a, b = np.abs(x / 0.52 + 40 - i - 0.5), np.abs(z / 0.52 + 40 - j - 0.5)
        k = 1 - a - b
        c = np.where((k < 0.20)[:, None], rgb("#3E7E8A"), rgb("#ECEAE0") * (0.88 + 0.12 * chance(i, j))[:, None]) * np.where((np.abs(k - 0.20) < 0.025) | (np.maximum(a, b) > 0.475) & (k > 0.2), 0.62, 1)[:, None]
        base = np.where((m == FLOOR)[:, None], c, base)
        w = m == WALL
        i, j = np.floor(x / 0.48 + 0.5 * (np.floor(y / 0.24) % 2) + 40), np.floor(y / 0.24)
        a, b = np.abs(x / 0.48 + 0.5 * (j % 2) + 40 - i - 0.5), np.abs(y / 0.24 - j - 0.5)
        tile = rgb("#F2F0E8") * (0.88 + 0.12 * chance(i, j))[:, None] * np.where((a > 0.475) | (b > 0.45), 0.72, 1)[:, None]
        tile = np.where((np.abs(y - 1.80) < 0.10)[:, None], np.where((np.abs(np.modf(np.abs(x * 3.4 + 20))[0] - 0.5) + np.abs(y - 1.80) * 3.4 < 0.32)[:, None], rgb("#F2C868"), rgb("#4E8E98")), tile)
        base = np.where(w[:, None], np.where((y < 1.90)[:, None], tile * (0.55 if NIGHT else 0.85), base * (1.0 if NIGHT else 0.95) * (0.95 + 0.10 * (rough(x * 5, y * 5) - 0.5))[:, None]), base)
        k = m == PAPER                                           # dotted lines where it tears, small pressed flowers
        s_ = np.where((np.abs(z + 1.35) < 0.10) & (y > 0.12), y, np.where(np.abs(z - trail(x)) < 0.25, x, z))
        tear = k & (np.abs(np.modf(np.abs(s_ / 0.46 + 20))[0] - 0.5) < 0.035) & (np.modf(np.abs((x + z) * 11 + 20))[0] < 0.6)
        press = k & (np.hypot(np.modf(np.abs(s_ * 6.5 + 20))[0] - 0.5, np.modf(np.abs((x + z + y) * 6.5 + 20))[0] - 0.5) < 0.15)
        base = np.where((tear | press)[:, None], base * 0.80, base)
        g = m == ROLL
        base = np.where((g & (np.abs(x - RX) > 0.245))[:, None], base * (0.75 + 0.2 * np.sin(np.hypot(y - RY, z + 1.42) * 180))[:, None], base)
        t = m == TOWEL
        base = np.where((t & ((np.abs(y - 2.02) < 0.05) | (np.abs(y - 2.16) < 0.022)))[:, None], rgb("#FFF4E4"), base * np.where(t, 0.85 + 0.3 * chance(np.floor(x * 30), np.floor(y * 30)), 1)[:, None])
        q = m == MAT
        base = np.where(q[:, None], np.where(((np.abs(x - 0.4) > 2.14) | (np.abs(z - 0.62) > 0.66))[:, None], rgb("#F0E8D8"), base) * (0.75 + 0.45 * chance(np.floor(x * 26), np.floor(z * 22)))[:, None], base)
        eye = (m == DUCK) & (np.hypot(np.abs(x - 0.45) - 0.035, y - 1.90) < 0.020)
        base = np.where(eye[:, None], rgb("#16120F"), base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, thin=(m >= 80) * 0.15 + k * 0.3, gloss=((m == TUB) | (m == METAL) | (m == DUCK) | (m == FOOT)) * 0.8 + (m == FLOOR) * 0.3 + w * (y < 1.9) * 0.3, metal=((m == METAL) | (m == FOOT)) * 0.6)
    return Scene(parts, surface, [((-8.2, -0.02, -1.8), (8.2, 7.2, 3.05)), ((-8.2, -0.02, 3.0), (8.2, 0.12, 6.5))], fade([(0, "#8A9AA8"), (1, "#4A5A78")]), sun=(-0.45, 0.62, 0.64), warm="#B8C8F0", bright=0.62, cool="#6A88B0", dim=0.62, lamps=[((-0.2, 4.5, 2.6), "#FFD8A8", 3.8), ((3.2, 3.4, 1.6), "#FFC088", 1.7)])


stage, sheet, layers, PLAIN_ = home(shot, build, cast, keep=("#F2C040", "#C89428"))
layers += stage.act(sheet, 2, dict(kick=2.4), (0, 0), (0.5, 1), (1, 1), least=0.12)                         # happy kicks
layers += stage.act(sheet, 12, dict(shut=2), (0, 0), (0.30, 1), (0.318, 0), (0.70, 1), (0.78, 0), (1, 0))
layers += stage.act(sheet, 12, dict(tiny=(3, 2, 4), see=(0, 0)), (0, 0), (0.45, 1), (0.66, 0), (1, 0))
layers += stage.act(sheet, 12, dict(shut=1), (0, 0), (0.20, 1), (0.22, 0), (0.85, 1), (0.87, 0), (1, 0))
layers += stage.act(sheet, 4, dict(tail=1), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
write(__file__, layers + [shot.under("#8A9A98" if NIGHT else "#C0CCC8")], [PLAIN_, PLAIN_], [0, 1], L, still=0.4)
