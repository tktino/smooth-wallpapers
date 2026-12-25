"""Writes live.json: Socks pushes a mug to the edge of the kitchen table, Tiny looks on. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *
NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.79), (0, 3.0, 13), 0, 40, 198, 100)
TABLE, WALL, SHELF, JAR, MUG, PLATE, COOKIE, LEG, FLOOR, WINDOW, FRAME, LEAF, POT, COFFEE = range(14)
MX, MZ = 0.30, 1.12
JARS = [(-2.35, 0.24, 0.52, "#E8B04A"), (-1.78, 0.20, 0.40, "#C8503C"), (-1.32, 0.17, 0.56, "#6A8E4E"), (1.42, 0.22, 0.44, "#4A7AA8"), (1.95, 0.19, 0.60, "#D8783A"), (2.45, 0.23, 0.38, "#A85A7E")]


def cast(s):
    push = s.get("push", 0)
    return [Cat(GRAY, (1.66, 0, 0.10, 1.06), turn=s.get("tiny", (-26, 4, -5)), gaze=s.get("see", (-0.030, -0.020)), closed=s.get("shut", 0) == 1, swing=s.get("tail1", 0)),
            Cat(BLACK, (-1.18, 0, 0.12, 1.12), turn=(22, 12, 4) if s.get("eye") else (6, 2, -7), gaze=(0.030, -0.025) if s.get("eye") else (0, 0), lid=0.18 if s.get("eye") else 0.42, paw=(0.92 + push, 0.50, 0.72), swing=s.get("tail2", 0), closed=s.get("shut", 0) == 2, way=[(-0.35, 0.12, -0.20), (-0.80, 0.14, 0.02), (-0.94, 0.13, 0.36), (-0.74, 0.12, 0.66)])]


def build(s):
    who, lean = cast(s), s.get("lean", 0)

    def parts(x, y, z):
        for i, c in enumerate(who):
            yield c.dist(x, y, z), 80 + i
        if s.get("alone"):
            return
        yield np.minimum(box(x, y + 0.10, z - 0.15, 3.35, 0.10, 1.32, 0.05), box(x, y + 0.36, z - 0.10, 3.0, 0.18, 1.10, 0.02)), TABLE
        yield box(np.abs(x) - 2.75, y + 1.5, z - 0.95, 0.13, 1.4, 0.13, 0.03), LEG
        yield y + 1.75, FLOOR
        win = np.maximum(np.abs(x - 0.05) - 0.95, np.abs(y - 2.45) - 0.95)
        yield np.maximum(z + 1.6, -np.maximum(win, -1.95 - z)), WALL
        yield z + 1.90, WINDOW
        yield np.minimum(np.maximum(np.abs(win - 0.03) - 0.075, np.abs(z + 1.56) - 0.09), np.maximum(np.minimum(np.abs(x - 0.05) - 0.03, np.abs(y - 2.6) - 0.03), np.maximum(win, np.abs(z + 1.7) - 0.03))), FRAME
        q = np.abs(np.abs(x) - 2.02) - 0.92
        yield np.minimum(np.maximum(np.maximum(q, np.abs(y - 2.35) - 0.045), np.abs(z + 1.35) - 0.28), np.maximum(np.maximum(np.abs(np.abs(np.abs(x) - 2.02) - 0.6) - 0.035, np.abs(y - 2.22) - 0.11), np.abs(z + 1.42) - 0.16)), SHELF
        for i, (a, r, h, _) in enumerate(JARS):
            yield turned(np.hypot(x - a, z + 1.33), y - 2.40, [(0, r), (h * 0.8, r), (h * 0.86, r * 0.8), (h * 0.9, r * 0.92), (h, r * 0.92)], False), 40 + i
        u, v = spin(x - MX - 0.24, y - 0.01, -lean)              # the mug stands on the edge of its foot
        u = u + 0.24
        r = np.hypot(u, z - MZ)
        cup = np.maximum(np.maximum(r - 0.27 - 0.03 * v, np.abs(v - 0.31) - 0.31), -np.maximum(r - 0.235 - 0.03 * v, 0.06 - v))
        ear = np.maximum(np.hypot(np.hypot(u - 0.33, (v - 0.32) * 0.85) - 0.155, z - MZ) - 0.042, 0.24 - u)
        yield np.minimum(cup, ear) * 0.8, MUG
        yield np.maximum(r - 0.24, np.abs(v - 0.50) - 0.01), COFFEE
        r = np.hypot(x + 0.02, z - 0.10)
        yield turned(r, y, [(0, 0.24), (0.03, 0.26), (0.08, 0.46), (0.11, 0.47)], False), PLATE
        d = None
        for i, (a, h, b) in enumerate(((-0.16, 0.13, 0.12), (0.16, 0.13, 0.05), (0.0, 0.21, 0.12))):
            e = tube(np.hypot(x + 0.02 - a, z - b), y - h, 0.21, 0.045, 0.03)
            d = e if d is None else np.minimum(d, e)
        yield d, COOKIE
        d = None
        for i in range(9):
            g, k = i * 2.4, float(chance(i, 7.0))
            e = ball(x + 0.62 - 0.20 * math.cos(g), y - 1.86 - 0.22 * k, z + 1.42 - 0.10 * math.sin(g), 0.13, 0.085, 0.09)
            d = e if d is None else np.minimum(d, e)
        yield d, LEAF
        yield turned(np.hypot(x + 0.62, z + 1.42), y - 1.50, [(0, 0.13), (0.28, 0.18), (0.30, 0.20), (0.35, 0.20)], False), POT

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ["#B07A48", "#7C9A8C", "#9A6638", "#FFFFFF", "#F4F0E4", "#5A86B8", "#C08A4A", "#8A5A34", "#8A5636", "#FFFFFF", "#F4ECDC", "#4E9A54", "#C8683C", "#3A2016"] + ["#808080"] * 26 + [c for *_, c in JARS] + ["#808080"] * 40])[m].copy()
        emit = np.zeros_like(base)
        t = (m == TABLE) | (m == LEG) | (m == SHELF)
        base = np.where(t[:, None], base * grain(p, 0.55)[:, None], base)
        top = (m == TABLE) & (n[:, 1] > 0.6)
        base = np.where(top[:, None], rgb("#B8824E") * planks(z, x, 0.42, 4.0)[:, None] * 1.1, base)
        w = m == WALL
        i, j = np.floor(x / 0.42 + 40), np.floor(y / 0.42 + 40)
        a, b = np.abs(x / 0.42 + 40 - i - 0.5), np.abs(y / 0.42 + 40 - j - 0.5)
        tile = rgb("#E8E4D4") * (0.86 + 0.14 * chance(i, j))[:, None]
        tile = np.where(((np.hypot(a, b) < 0.17) & ((i + j) % 2 > 0))[:, None], rgb("#5A8AA8"), tile)
        tile = np.where((np.maximum(a, b) > 0.46)[:, None], rgb("#A8A48E"), tile)
        base = np.where(w[:, None], np.where((y < 1.50)[:, None], tile * (0.5 if NIGHT else 0.9), base * (1.4 if NIGHT else 1.25)), base)
        base = np.where((m == FLOOR)[:, None], base * planks(x, z, 0.5, 2.6)[:, None], base)
        s = m == WINDOW
        if NIGHT:
            c = mix(rgb("#4E58A8"), rgb("#1A2460"), (y - 1.5) / 1.8)
            c = np.where((np.hypot(x - 0.52, y - 3.02) < 0.20)[:, None], rgb("#FFF4D0"), c)
            c = np.where((chance(np.floor(x * 18), np.floor(y * 18)) < 0.025)[:, None], rgb("#FFFFFF"), c)
        else:
            c = mix(rgb("#E4F4FA"), rgb("#6AB4EC"), (y - 1.5) / 1.8)
        c = np.where((y < 1.98 + 0.42 * rough(x * 3.0, 1.0))[:, None], rgb("#2A3A5E" if NIGHT else "#6AAE64") * (0.8 + 0.4 * rough(x * 9, y * 9))[:, None], c)
        emit = np.where(s[:, None], c, emit)
        for i, (a, r, h, _) in enumerate(JARS):
            e = m == 40 + i
            label = e & (np.abs(y - 2.40 - h * 0.42) < h * 0.17) & (np.abs(x - a) < r * 0.62)
            base = np.where(label[:, None], rgb("#F8F0DC"), base)
            base = np.where((e & (y > 2.40 + h * 0.86))[:, None], rgb("#A87A48"), base)
        g = m == MUG                                             # a fish on it
        u, v = spin(x - MX - 0.24, y - 0.01, -s_lean)
        u = u + 0.24
        fish = g & (z > MZ + 0.05) & ((np.hypot((u + 0.03) / 0.115, (v - 0.33) / 0.07) < 1) | (np.abs(v - 0.33) < (u - 0.05) * 0.9) & (u > 0.05) & (u < 0.15))
        band = g & ((np.abs(v - 0.085) < 0.022) | (np.abs(v - 0.575) < 0.022))
        base = np.where((fish | band)[:, None], rgb("#D8503C"), base)
        k = m == COOKIE
        chip = k & (chance(np.floor(x * 16), np.floor(y * 16), np.floor(z * 16)) < 0.20)
        base = np.where(chip[:, None], rgb("#4A2818"), base * np.where(k, 0.8 + 0.4 * rough(x * 14, y * 14, z * 14), 1)[:, None])
        dress(p, n, m, base, emit, who)
        jar = (m >= 40) & (m < 50)
        return dict(base=base, emit=emit, gloss=(g | jar | (m == PLATE) | (m == COFFEE)) * 0.7 + top * 0.12 + w * (y < 1.5) * 0.25, thin=(m == LEAF) * 0.4 + (m >= 80) * 0.15)
    s_lean = lean
    return Scene(parts, surface, [((-8.2, -1.76, -1.92), (8.2, 7.0, 1.5)), ((-8.2, -1.76, 1.45), (8.2, -1.60, 6.5))], fade([(0, "#4A5A78"), (1, "#2A3A5A")]), sun=(-0.42, 0.62, 0.66), warm="#C0C4F0", bright=0.62, cool="#6470A8", dim=0.60, lamps=[((0.3, 4.3, 2.6), "#FFC888", 4.4), ((-3.2, 2.6, 2.6), "#FFB070", 1.8)])


stage, sheet, layers, PLAIN_ = home(shot, build, cast, down=34)
# it pushes, the mug tips and rocks back; then a look at us: nobody saw that
A = dict(push=0.07, lean=4)
B = dict(push=0.17, lean=15)
layers += stage.act(sheet, 12, dict(eye=1), (0, 0), (0.19, 1), (0.60, 0), (1, 0), least=0.12)
layers += stage.act(sheet, 12, A, (0, 0), (0.20, 1), (0.23, 0), (0.26, 1), (0.28, 0), (0.40, 1), (0.43, 0), (0.55, 1), (0.59, 0), (1, 0), least=0.14)
layers += stage.act(sheet, 12, B, (0, 0), (0.23, 1), (0.26, 0), (0.43, 1), (0.55, 0), (1, 0), least=0.14)
layers += stage.act(sheet, 12, dict(shut=2), (0, 0), (0.70, 1), (0.715, 0), (0.74, 1), (0.755, 0), (1, 0))
layers += stage.act(sheet, 12, dict(shut=1), (0, 0), (0.08, 1), (0.10, 0), (0.62, 1), (0.64, 0), (1, 0))
layers += stage.act(sheet, 12, dict(tiny=(-4, 6, 0), see=(0, 0)), (0, 0), (0.80, 1), (0.95, 0), (1, 0), least=0.12)
layers += stage.act(sheet, 4, dict(tail2=1), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
layers += stage.act(sheet, 4, dict(tail2=-1), (0, 0), (0.75, 1), (1, 1))
write(__file__, layers + [shot.under("#3A2418" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=0.4)
