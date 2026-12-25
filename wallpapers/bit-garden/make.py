"""Writes live.json: a little robot waters flowers made of cubes of light, on a garden bed that is a circuit board; a chip city stands behind it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

L = 24
shot = Shot((0.5, 0.76), (0, 1.9, 12), 0, 46, 215, 110)
BOARD, CUBE, CAN, BED, STEM, CHIP, PIN = range(7)
bot = Robot(-0.95, 0.0, 0.55, 28, hands=((-0.30, 0.42, 0.22), (0.50, 0.62, 0.30)), size=1.35)
r = np.random.RandomState(4)
cubes = Cubes()
FLOWERS = [(0.62, 1.55, 0.35, "#FF6A9E", "#FFE08A", 0.115), (1.55, 2.35, -0.3, "#6AD8FF", "#FFFFFF", 0.13), (2.25, 1.35, 0.5, "#FFB04A", "#FF6A5A", 0.11), (1.15, 0.80, 0.95, "#B48CFF", "#FFE08A", 0.085), (-2.15, 1.75, -0.4, "#FF8A5A", "#FFF0A0", 0.12), (-1.75, 0.80, 0.98, "#6AF0C0", "#FFFFFF", 0.085), (0.1, 2.05, -0.9, "#B48CFF", "#FFD0F0", 0.115), (-2.75, 0.95, 0.5, "#FF6A9E", "#FFE08A", 0.09), (1.95, 0.65, 1.15, "#FF8CC8", "#FFE08A", 0.075), (2.9, 1.95, -0.4, "#6AF0C0", "#FFF0A0", 0.12)]
for i, (x, h, z, a, b, s) in enumerate(FLOWERS):
    kind = i % 3
    d = s * 2.22
    q = [(0, h, 0.03, s * 1.05, b, 0.95)]
    if kind == 0:                                                # four petals and four corners
        q += [(u * d, h + v * d, 0, s, a, 0.62) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))] + [(u * d * 0.92, h + v * d * 0.92, -0.06, s * 0.72, a, 0.42) for u in (-1, 1) for v in (-1, 1)]
    elif kind == 1:                                              # a tulip
        q = [(u * d, h + v * d, 0, s, a, 0.4 + 0.14 * v) for u, v in ((0, 0), (-1, 0), (1, 0), (-1, 1), (1, 1), (0, 1))] + [(-d, h + 2 * d, 0, s * 0.8, b, 0.8), (d, h + 2 * d, 0, s * 0.8, b, 0.8), (0, h + 1.9 * d, -0.1, s * 0.8, b, 0.7)]
    else:                                                        # a round one, like a dandelion
        q += [(1.9 * d * math.cos(t), h + 1.9 * d * math.sin(t), 0, s * 0.62, a, 0.75) for t in [6.28319 * k / 9 for k in range(9)]] + [(1.02 * d * math.cos(t), h + 1.02 * d * math.sin(t), 0.02, s * 0.62, b, 0.5) for t in [6.28319 * k / 5 + 0.3 for k in range(5)]]
    q += [((-1) ** k * s * 1.5, h * (0.30 + 0.24 * k), 0, s * 0.70, "#4ED88A", 0.22) for k in range(2 if h < 1.2 else 3)]
    q += [((-1) ** k * s * 2.6, h * (0.30 + 0.24 * k) + s * 0.9, 0, s * 0.50, "#7AF0A0", 0.34) for k in range(2 if h < 1.2 else 3)]
    cubes.add(q, turn=(-20, 14, 26, -12)[i % 4], at=(x, 0.10, z))


def parts(x, y, z):
    yield from bot.parts(x, y, z)
    yield y + 0.02, BOARD
    yield cubes.dist(x, y, z), CUBE
    stem = np.min([np.maximum(np.maximum(np.abs(x - a), np.abs(z - c)) - s * 0.26, np.abs(y - h / 2) - h / 2) for a, h, c, _, _, s in FLOWERS], 0)
    yield stem, STEM
    yield np.minimum(box(x - 1.5, y - 0.05, z - 0.25, 1.75, 0.10, 1.15, 0.03), box(x + 2.3, y - 0.05, z - 0.25, 0.80, 0.10, 1.05, 0.03)), BED
    # the watering can in its right hand
    hx, hz = bot.at[0] + 1.35 * (0.50 * math.cos(math.radians(28)) + 0.30 * math.sin(math.radians(28))), bot.at[2] + 1.35 * (0.30 * math.cos(math.radians(28)) - 0.50 * math.sin(math.radians(28)))
    a, b = spin(x - hx - 0.10, y - 0.86, -24)
    c = z - hz
    d = tube(np.hypot(a, c), b, 0.155 - 0.10 * 0, 0.15, 0.03)
    d = np.minimum(d, stick(a, b, c, (0.12, -0.08, 0), (0.42, 0.16, 0), 0.040, 0.030))
    d = np.minimum(d, stick(a, b, c, (0.40, 0.145, 0), (0.46, 0.19, 0), 0.050, 0.085))
    d = np.minimum(d, np.maximum(np.abs(np.hypot(a + 0.12, b - 0.10) - 0.15) - 0.022, np.abs(c) - 0.022))
    yield d, CAN
    # chips that lie about like stones
    q = np.minimum(box(x + 0.35, y - 0.10, z - 2.15, 0.36, 0.09, 0.26, 0.02), box(x - 2.55, y - 0.09, z - 2.3, 0.42, 0.08, 0.30, 0.02))
    yield q, CHIP
    u = np.abs(np.modf(np.abs(x * 7.0 + 50))[0] - 0.5) / 7.0
    pins = np.minimum(np.maximum(np.abs(x + 0.35) - 0.33, np.abs(np.abs(z - 2.15) - 0.30) - 0.06), np.maximum(np.abs(x - 2.55) - 0.39, np.abs(np.abs(z - 2.3) - 0.34) - 0.06))
    yield np.maximum(np.maximum(pins, u - 0.032), np.abs(y - 0.05) - 0.04), PIN


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#1E6A5A", "#FFFFFF", "#F0B848", "#7A4E3A", "#38B070", "#2C3148", "#E8EAF4"]
    base = np.stack([rgb(tab[k]) if k < 7 else V(1, 1, 1) for k in range(95)])[m].copy()
    emit, gloss = np.zeros_like(base), np.where(m == CAN, 0.8, 0.1).astype(F)
    robot_paint(p, m, base, emit, gloss)
    b = m == BOARD
    t = traces(x, z, 0.42)
    c = mix(rgb("#14584E"), rgb("#22806A"), rough(x * 1.5, z * 1.5, 0.0, 3))
    c = np.where((t == 1)[:, None], rgb("#4FC89A"), np.where((t == 2)[:, None], rgb("#F0C860"), c))
    base = np.where(b[:, None], c, base)
    g = m == BED
    grid = (np.abs(np.modf(np.abs(x * 5.5 + 50))[0] - 0.5) > 0.44) | (np.abs(np.modf(np.abs(z * 5.5 + 50))[0] - 0.5) > 0.44)
    soil = rgb("#5A3A3E") * (0.75 + 0.55 * chance(np.floor(x * 5.5), np.floor(z * 5.5)))[:, None] * np.where(grid, 0.62, 1)[:, None]
    base = np.where(g[:, None], np.where((n[:, 1] > 0.6)[:, None], soil, rgb("#C88A5A")), base)
    k = m == CUBE
    if k.any():
        col, lit = cubes.paint(p[k])
        edge = 0.86 + 0.14 * np.abs(n[k]).max(1)
        base[k] = col
        if NIGHT:
            emit[k] = col * (lit * edge * (0.62 + 0.38 * np.clip(n[k, 1] * 0.6 + n[k, 2] * 0.5 + 0.35, 0, 1)))[:, None] * 1.7
    base = np.where(((m == CHIP) & (np.hypot(x + 0.60, z - 2.0) < 0.035))[:, None], rgb("#E8EAF4"), base)
    return dict(base=base, emit=emit, gloss=gloss)


glow_ = [((a, h + 0.1, c + 0.7), k, 0.55) for a, h, c, k, _, _ in FLOWERS[:5]] if NIGHT else []
scene = Scene(parts, surface, [((-6.4, -0.05, -1.3), (6.4, 3.2, 1.8)), ((-6.4, -0.05, 1.7), (6.4, 0.4, 9.5)), ((-6.4, -0.05, -8.0), (6.4, 0.02, -1.2))], fade([(0, "#8A6AD8"), (0.35, "#3A3AA0"), (1, "#141C5A")]), sun=(-0.55, 0.62, 0.56), warm="#C8C4FF" if NIGHT else "#FFF2DA", bright=0.80 if NIGHT else 1.2, cool="#5A62D0", dim=0.62, lamps=glow_)
kit.MOOD_ = kit.MOOD


def back(o, d):                                                  # a city of chips, far behind
    x, y, ok = far_away(d)
    out = []
    for row in range(3):
        w = (9.0, 7.0, 5.6)[row]
        u = x / w + row * 0.43
        i = np.floor(u)
        f = (u - i - 0.5) * w
        top = (13, 7.5, 2.5)[row] + (9, 7, 5)[row] * chance(i, row, 3.0)
        half = w * (0.34 + 0.12 * chance(i, row, 2.0))
        g = w / 8
        j, k = np.floor(f / g), np.floor(y / (g * 1.2))
        win = (np.abs(f / g - j - 0.5) < 0.30) & (np.abs(y / (g * 1.2) - k - 0.5) < 0.28) & (chance(j + i * 9, k, row + 1) < 0.42)
        c = rgb(("#4A48A0", "#36388C", "#282C74")[row] if NIGHT else ("#C4D4F0", "#A8C0E8", "#8CAADC")[row]) * (0.85 + 0.3 * chance(i, 5.0, row))[:, None] * np.where(f > half * 0.4, 0.80, 1)[:, None]
        tint = np.stack([rgb(q) for q in (("#6AE4FF", "#FF8CC8", "#FFD07A") if NIGHT else ("#F4FAFF", "#FFFFFF", "#DCEcFF"))])[(chance(i, 8.0, row) * 3).astype(int) % 3]
        c = np.where(win[:, None], tint * (0.45 + 0.5 * chance(k, j, i))[:, None], c)
        pole = (np.abs(f) < 0.16) & (y < top + 3.5) & (chance(i, 9.0) < 0.45)
        out.append((c, ok & (((np.abs(f) < half) & (y < top)) | pole)))
    a, b = layer(out)
    return (a if NIGHT else np.maximum(a - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)), b


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
C = shot.cell
layers = [*stars(60, 12, 0.32)] if NIGHT else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.4)
layers += blink(bot, shot, C, 0.42, 6, 0.1)
# drops of light from the can on the flower
sx, sy = shot.spot(0.42, 1.12, 0.65)
INK = ("#8CF4FF", "#FFFFFF", "#6AD8FF")
kit.OWN.update(INK)
for i in range(9):
    layers.append(pixels(["xx", "xx"] if i % 3 else ["x"], {"x": INK[i % 3]}, C, 0.6, shot.at, (round(sx + (i % 4) * 2.2 - 3, 1), round(sy, 1)), moves=[move("y", 1.5, (0, 0), (0.3, 6), (0.6, 24), (0.95, 62), (1, 62), phase=i / 9, ease="line"), move("x", 1.5, 0, 9 + 3 * (i % 3), phase=i / 9, ease="line"), move("alpha", 1.5, (0, 0), (0.04, 1), (0.88, 1), (0.95, 0), (1, 0), phase=i / 9)]))
# each flower sends small lights up into the evening
for i, (x, h, z, a, b, s) in enumerate(FLOWERS):
    X, Y = shot.spot(x, h + 0.35, z)
    kit.OWN.add(a)
    for k in range(2):
        layers.append(pixels(["xx", "xx"], {"x": a if k else b}, C * 0.9, 0.55, shot.at, (round(X + (k * 14 - 7), 1), round(Y, 1)), moves=[move("y", (8, 6)[k], 0, -46 - 5 * (i % 4), phase=(i * 0.618 + k * 0.5) % 1, ease="line"), move("x", (8, 6)[k], 0, 6, -5, 4, 0, phase=(i * 0.618 + k * 0.5) % 1), move("turn", (8, 6)[k], 0, 90, phase=(i * 0.618 + k * 0.5) % 1, ease="line"), move("alpha", (8, 6)[k], (0, 0), (0.15, 0.9), (0.6, 0.7), (1, 0), phase=(i * 0.618 + k * 0.5) % 1)]))
if NIGHT:
    layers += halo(shot.at, [(*[round(v, 1) for v in shot.spot(x, h + 0.1, z)], 46) for x, h, z, *_ in FLOWERS[:5]], "#C89CFF", 0.22, every=8, levels=3)
# a butterfly of two leaves of light
FLY = [["o.o", "oko", "o.o"], [".o.", ".k.", ".o."]]
kit.OWN.update(["#FFE08A", "#FF8CC8"])
for i, col in enumerate(("#FFE08A", "#FF8CC8")):
    layers += frames(FLY, {"o": col, "k": "#2A2450"}, C, 0.4, 0.6, shot.at, (0, 0), moves=along(12, lambda t, i=i: (60 - 150 * i + 36 * math.cos(6.28319 * (t + i * 0.4)), -150 - 12 * i + 16 * math.sin(6.28319 * 2 * (t + i * 0.27))), 24, turn=False))
write(__file__, [*layers, shot.under("#17324E" if NIGHT else "#1E7262")], ["#10143E", "#2A2A80", "#5A48B0", "#8A6AD8"], [0, 0.35, 0.58, 0.80], L, still=5)
