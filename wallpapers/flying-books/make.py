"""Writes live.json: a round library with a ladder; books leave the shelves and flap their covers. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 3.0, 13), 0, 36, 205, 95)
FLOOR, WALL, WOOD, RUG, CHAIR, GOLD, LAMP, SKY_, LEAD, BOOKS = range(10)
R = np.random.RandomState(5)
LEVEL = [0.42, 1.27, 2.12, 2.97]
ROWS = []
for i, h in enumerate(LEVEL):
    for a, b in ((-7.3, -4.62), (-4.38, -1.62), (1.62, 4.38), (4.62, 7.3)):
        ROWS.append(Books(a, b, h + 0.05, -1.62, i * 7 + int(a * 3) + 40, 0.62, 0.115, 0.20))


def parts(x, y, z):
    yield y, FLOOR
    wall_ = z + 1.95
    win = arched(x, y, 1.12, 0.95, 2.75)                          # a tall round window in the middle
    yield np.maximum(wall_, -np.maximum(win, -0.4 - wall_)), WALL
    yield z + 2.30, SKY_
    frame_ = np.maximum(np.abs(win - 0.06) - 0.10, np.abs(z + 1.92) - 0.12)
    yield frame_, WOOD
    bars = np.minimum(np.abs(x) - 0.03, np.abs(np.modf(np.abs(y - 0.95) / 0.62 + 0.5)[0] - 0.5) * 0.62 - 0.03)
    bars = np.minimum(bars, np.maximum(np.abs(np.hypot(x, y - 2.75) - 0.56) - 0.03, 2.75 - y))
    yield np.maximum(np.maximum(bars, win), np.abs(z + 2.05) - 0.04), LEAD
    q = np.abs(x)
    shelf = None
    for h in LEVEL + [3.82]:
        e = box(q - 4.5, y - h, z + 1.60, 2.98, 0.05, 0.36)
        shelf = e if shelf is None else np.minimum(shelf, e)
    ups = np.min([box(q - a, y - 1.95, z + 1.60, 0.10, 1.95, 0.38) for a in (1.52, 4.5, 7.42)], 0)
    crown = box(q - 4.5, y - 3.94, z + 1.60, 3.10, 0.08, 0.46, 0.02)
    foot = box(q - 4.5, y - 0.18, z + 1.60, 3.02, 0.20, 0.42)
    yield np.min([shelf, ups, crown, foot], 0), WOOD
    yield np.min([b.dist(x, y, z) for b in ROWS], 0), BOOKS
    # the ladder leans on the right case
    s = 0.86
    d = None
    for a in (2.55, 3.15):
        e = stick(x, y, z, (a, 0.0, 0.10), (a, 3.75, -1.15), 0.05)
        d = e if d is None else np.minimum(d, e)
    for i in range(9):
        t = 0.08 + i * 0.105
        d = np.minimum(d, stick(x, y, z, (2.55, 3.75 * t, 0.10 - 1.25 * t), (3.15, 3.75 * t, 0.10 - 1.25 * t), 0.035))
    yield d, GOLD
    # an armchair, a small table with a lamp
    X, Z = spin(x + 1.55, z - 0.55, -24)
    seat = np.min([box(X, y - 0.36, Z, 0.62, 0.18, 0.56, 0.12), box(X, y - 0.86, Z + 0.52, 0.62, 0.66, 0.16, 0.14), box(np.abs(X) - 0.62, y - 0.52, Z, 0.14, 0.34, 0.54, 0.12)], 0)
    yield seat, CHAIR
    yield ball(X - 0.05, y - 0.74, Z + 0.24, 0.30, 0.24, 0.12), RUG + 20
    r = np.hypot(x - 0.95, z - 0.65)
    yield np.minimum(turned(r, y, [(0, 0.30), (0.05, 0.28), (0.10, 0.06), (0.78, 0.05), (0.84, 0.42), (0.90, 0.42)], False), box(x - 0.95, y - 0.97, z - 0.65, 0.26, 0.07, 0.19)), WOOD
    yield turned(r, y, [(1.04, 0.13), (1.10, 0.07), (1.42, 0.03), (1.46, 0.05)], False), GOLD
    yield np.maximum(np.abs(r - np.interp(y, [1.40, 1.80], [0.34, 0.17])) - 0.025, np.abs(y - 1.60) - 0.20) * 0.8, LAMP
    yield np.maximum(np.hypot(x / 1.35, z - 0.7) - 1.75, np.abs(y - 0.015) - 0.02), RUG


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#7A4E34", "#4E3A5E", "#6E4428", "#9A3A4A", "#3E7A6E", "#C89A4A", "#FFD890", "#1A2460", "#2A2230", "#808080"]
    base = np.stack([rgb(c) for c in tab + ["#E8B84E"] * 20])[m].copy()
    emit = np.zeros_like(base)
    f = m == FLOOR
    base = np.where(f[:, None], base * (planks(x, z, 0.42, 2.6) * 1.05)[:, None], base)
    base = np.where((m == WALL)[:, None], base * (2.0 if NIGHT else 3.6) * (0.85 + 0.2 * (np.abs(np.modf(np.abs(x / 0.45 + 20))[0] - 0.5) < 0.25))[:, None], base)
    w = m == WOOD
    base = np.where(w[:, None], base * grain(p, 0.7)[:, None], base)
    r = np.hypot(x / 1.35, z - 0.7)
    g = m == RUG
    a = np.arctan2(z - 0.7, x / 1.35)
    c = np.where((r > 1.55)[:, None], rgb("#E8B84E"), np.where((r > 1.35)[:, None], rgb("#3A2A5E"), np.where((np.abs(np.sin(a * 6)) * 0.35 + 0.55 > r)[:, None], rgb("#E8B84E"), rgb("#9A3A4A"))))
    base = np.where(g[:, None], c * (0.75 + 0.4 * chance(np.floor(x * 20), np.floor(z * 12)))[:, None], base)
    ch = m == CHAIR
    but = ch & (np.hypot(np.modf(np.abs(x * 4 + 20))[0] - 0.5, np.modf(np.abs(y * 4 + 0.1))[0] - 0.5) < 0.13) & (y > 0.75)
    base = np.where(ch[:, None], base * (0.85 + 0.25 * rough(x * 8, y * 8, z * 8))[:, None] * np.where(but, 0.6, 1)[:, None], base)
    for b in ROWS:
        on = (m == BOOKS) & (x > b.x0 - 0.1) & (x < b.x1 + 0.1) & (y > b.y - 0.03) & (y < b.y + b.h + 0.03)
        if on.any():
            base[on] = b.color(x[on], y[on])
    s = m == SKY_
    if NIGHT:
        moon_ = np.hypot(x - 0.30, y - 2.85)
        c = mix(rgb("#5A5AB8"), rgb("#101848"), (y - 0.9) / 2.6)
        c = np.where((moon_ < 0.42)[:, None], rgb("#FFF6D8") * (0.86 + 0.2 * rough(x * 5, y * 5))[:, None], c + rgb("#A8B0FF") * (0.5 * np.exp(-np.clip(moon_ - 0.42, 0, 9) * 2.6))[:, None])
        c = np.where((s & (chance(np.floor(x * 16), np.floor(y * 16)) < 0.02))[:, None], rgb("#FFFFFF"), c)
    else:
        c = mix(rgb("#D8EEF8"), rgb("#5AA8E8"), (y - 0.9) / 2.6)
        c = mix(c, rgb("#FFFFFF"), np.clip(rough(x * 1.2, y * 2.4, 0.0) * 5 - 2.5, 0, 0.9))
    emit = np.where(s[:, None], c, emit)
    emit = np.where((m == LAMP)[:, None], rgb("#FFD080") * (0.8 + 0.5 * np.exp(-((y - 1.55) / 0.12) ** 2))[:, None], emit)
    return dict(base=base, emit=emit, gloss=f * 0.25 + (m == GOLD) * 0.3)


scene = Scene(parts, surface, [((-8.2, -0.02, -2.32), (8.2, 7.2, 6.5))], fade([(0, "#2A2048"), (1, "#1A1638")]), sun=(0.30, 0.55, 0.78), warm="#A8A0E8", bright=0.55, cool="#6050A0", dim=0.60, lamps=[((0.95, 1.75, 1.05), "#FFB860", 3.0), ((-5.0, 2.6, 1.4), "#FFB860", 1.6), ((5.0, 2.6, 1.4), "#FFB860", 1.6)], airy=(LAMP,))
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 46)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
lx, ly = shot.spot(0.95, 1.6, 0.65)
layers += halo(shot.at, [(round(lx, 1), round(ly, 1), 120)], "#FFC070", 0.30)
# a book in flight: the covers beat like wings
OPEN = [["cc...............cc", "ccp.............pcc", "cppp...........pppc", ".cpppp.......ppppc.", ".ccpppp.....ppppcc.", "..ccpppp.s.ppppcc..", "...cccpppspppccc...", ".....cccpspccc.....", ".......ccscc.......", "..................."],
        ["...................", "...................", "ccc.............ccc", "cpppcc.......ccpppc", "cpppppp.....ppppppc", ".ccppppppsppppppcc.", "...cccppspsppccc...", ".....cccpspccc.....", ".......ccscc.......", "..................."],
        ["...................", "...................", "...................", "......ppp.ppp......", "...ppppppspppppp...", ".pppppppspsppppppp.", "cppppcccpspcccppppc", "cpppcc.ccscc.ccpppc", "cccc...........cccc", "cc...............cc"],
        ["...................", "...................", "ccc.............ccc", "cpppcc.......ccpppc", "cpppppp.....ppppppc", ".ccppppppsppppppcc.", "...cccppspsppccc...", ".....cccpspccc.....", ".......ccscc.......", "..................."]]
for i, (x0, y0, rx, ry, t, c) in enumerate(((-10, -178, 78, 20, 12, "#C8404E"), (6, -128, 66, 26, 24, "#3E86B8"), (0, -218, 52, 9, 24, "#E0A03A"), (18, -96, 92, 14, 12, "#5EAE6A"))):
    s = -1 if i % 2 else 1
    a = along(t, lambda q, i=i: (x0 + rx * math.cos(6.28319 * s * (q + i * 0.29)), y0 + ry * math.sin(6.28319 * 2 * s * (q + i * 0.29) + i)), 32, turn=False)
    tilt = move("turn", t, *[round(-10 * s * math.sin(6.28319 * s * (k / 16 + i * 0.29)), 2) for k in range(17)], ease="line")
    layers += frames(OPEN, {"c": c, "p": "#FFF4DC", "s": "#C8A878"}, 1.9, (0.8, 1.0, 0.75, 0.8)[i], 0.6, shot.at, (0, 0), moves=[*a, tilt], phase=i * 0.3)
for i in range(6):                                               # loose letters fall out of them
    layers.append(pixels(["xx", "x.", "xx"] if i % 2 else ["x.x", ".x.", "x.x"], {"x": "#FFE8A8"}, 1.25, 0.55, shot.at, (round(-85 + 34 * i + 9 * float(chance(i)), 1), -170), moves=[move("y", 12, 0, 120, phase=i * 0.618 % 1, ease="line"), move("x", 12, 0, 9, -6, 8, phase=i * 0.618 % 1), move("alpha", 12, (0, 0), (0.1, 0.9), (0.7, 0.6), (1, 0), phase=i * 0.618 % 1)]))
write(__file__, layers + [shot.under("#2E2028" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=1)
