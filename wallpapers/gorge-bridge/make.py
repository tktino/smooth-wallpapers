"""Writes live.json: a stone bridge high over a gorge between two cliffs, a waterfall behind it, somebody with a lantern and a dog on the way across. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

L = 24
shot = Shot((0.5, 0.70), (0, 2.0, 15), 0, 32, 185, 135)
CLIFF, GRASS, STONE_, LEAF, BARK, LAMP, IRON = range(7)
DECK = lambda x: 0.95 - 0.045 * x * x * 0.55


def parts(x, y, z):
    n = rough(x * 0.55, y * 0.8, z * 0.55, 5) - 0.5
    q = np.abs(x + 0.15 * np.sin(y * 0.9))
    edge = 3.05 + 0.10 * (y + 4) * 0.7 - 0.55 * np.clip(-y - 2, 0, 9) * 0.35
    c = np.maximum(edge - q + 1.3 * n - 0.35 * np.abs(np.modf(np.abs(x * 0.9 + z * 0.7 + 20))[0] - 0.5), np.maximum(y - 0.85 - 0.35 * np.clip(q - 3, 0, 9) ** 0.8, np.abs(z + 0.6) - 2.6 - 0.8 * n))
    yield c * 0.5, CLIFF
    g = np.maximum(edge - 0.05 - q + 1.2 * n, np.maximum(np.abs(y - 0.88 - 0.35 * np.clip(q - 3, 0, 9) ** 0.8) - 0.12 - 0.08 * np.sin(x * 9), np.abs(z + 0.6) - 2.6 - 0.8 * n))
    yield g * 0.5, GRASS
    # the bridge: one bold arch, and two small ones in its shoulders
    d = DECK(x)
    span = np.abs(x) - 3.9
    body = np.maximum(np.maximum(np.abs(z) - 0.50, y - d), span)
    hole = np.hypot(x / 2.75, (y + 1.75) / 2.32) - 1
    s = np.maximum(body, -hole * 2.0)
    low = -2.2 - y
    s = np.maximum(s, low)
    small = np.minimum(np.hypot((np.abs(x) - 2.58) / 0.30, (y - 0.02) / 0.36) - 1, 9)
    s = np.maximum(s, -small * 0.28)
    rim = np.maximum(np.maximum(np.abs(hole * 2.0 - 0.13) - 0.13, np.abs(z) - 0.56), np.maximum(y - d + 0.1, span))
    s = np.minimum(s, np.maximum(rim, low))
    rail = np.maximum(np.maximum(np.abs(np.abs(z) - 0.46) - 0.07, np.abs(y - d - 0.14) - 0.17), span)
    s = np.minimum(s, rail)
    k = np.abs(np.modf(np.abs(x / 1.25 + 20.5))[0] - 0.5) * 1.25
    post = np.maximum(np.maximum(np.maximum(k - 0.10, np.abs(np.abs(z) - 0.46) - 0.10), np.abs(y - d - 0.22) - 0.32), span)
    s = np.minimum(s, post)
    yield s * 0.7, STONE_
    # lamps on two posts
    a = np.abs(x) - 1.875
    yield np.minimum(np.maximum(np.hypot(a, z - 0.46) - 0.022, np.abs(y - DECK(1.875) - 0.58) - 0.34), np.maximum(np.hypot(a, z - 0.46) - np.interp(y - DECK(1.875), [1.14, 1.26], [0.13, 0.01]), np.abs(y - DECK(1.875) - 1.20) - 0.06) * 0.7), IRON
    yield box(a, y - DECK(1.875) - 1.02, z - 0.46, 0.07, 0.10, 0.07, 0.01), LAMP
    b = f = None
    for a, c_, h, r in ((-4.2, -0.9, 1.35, 0.95), (-5.4, 0.3, 1.5, 0.9), (4.4, -0.8, 1.45, 1.05), (5.5, 0.4, 1.5, 0.9), (-3.55, 0.7, 1.05, 0.40), (3.75, 0.8, 1.1, 0.42)):
        big = r > 0.5
        e = np.maximum(np.hypot(x - a - 0.08 * np.sin(y * 3), z - c_) - (0.13 if big else 0.02), np.abs(y - h - 0.5) - 0.9)
        b = e if b is None else np.minimum(b, e)
        l = ball(x - a, y - h - (1.15 if big else 0.1), z - c_, r, r * 0.82, r)
        f = l if f is None else melt(f, l, 0.1)
    yield b, BARK
    yield (f + 0.42 * (rough(x * 3.4, y * 3.4, z * 3.4, 3) - 0.5) + 0.05 * np.sin(x * 19) * np.sin(y * 17)) * 0.6, LEAF


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#8A7C80", "#6AA84A", "#B4A89C", "#4A8E46", "#6A4C3A", "#FFD080", "#3A3442"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    c = m == CLIFF
    lay = 0.62 + 0.22 * np.sin(y * 7 + 5 * rough(x * 0.7, y * 0.7, z * 0.7)) + 0.7 * (rough(x * 3, y * 3, z * 3, 4) - 0.4)
    base = np.where(c[:, None], base * lay[:, None], base)
    moss = c & (n[:, 1] + (rough(x * 3, y * 2, z * 3) - 0.5) * 1.8 > 0.55)
    base = np.where(moss[:, None], mix(rgb("#3E7038"), rgb("#7EB04E"), rough(x * 12, y * 12, z * 12)), base)
    g = m == GRASS
    base = np.where(g[:, None], mix(rgb("#4A8A3E"), rgb("#A4D45A"), rough(x * 4, y * 4, z * 4)) * (0.8 + 0.4 * chance(np.floor(x * 18), np.floor(z * 14), np.floor(y * 14)))[:, None], base)
    s = m == STONE_
    a = np.arctan2((y + 1.75) / 2.32, x / 2.75)
    h = np.hypot(x / 2.75, (y + 1.75) / 2.32) - 1
    vous = s & (h > -0.01) & (h * 2 < 0.27) & (y < DECK(x) - 0.1)
    b = blocks(p, n, 0.42, 0.21, 0.03)
    j = np.floor(a * 9)
    wedge = (0.86 + 0.3 * chance(j, 3.0)) * np.where(np.abs(a * 9 - j - 0.5) > 0.44, 0.55, 1)
    base = np.where(s[:, None], base * np.where(vous, wedge, b)[:, None], base)
    ms = s & (rough(x * 2.4, y * 2.4, z * 2.4) + 0.5 * n[:, 1] * 0.3 > 0.60)
    base = np.where(ms[:, None], rgb("#6E9A4C") * (0.6 + 0.6 * rough(x * 12, y * 12, z * 12))[:, None], base)
    l = m == LEAF
    base = np.where(l[:, None], mix(rgb("#2A7040"), rgb("#94D05A"), np.clip(0.5 * rough(x * 5, y * 5, z * 5, 2) + 0.5 * chance(np.floor(x * 12), np.floor(y * 12), np.floor(z * 12)), 0, 1)), base)
    emit = np.where((m == LAMP)[:, None], rgb("#FFC870") * (1.25 if NIGHT else 0.35), emit)
    return dict(base=base, emit=emit, thin=l * 0.4)


scene = Scene(parts, surface, [((-8.4, -4.6, -3.6), (8.4, 4.9, 2.4))], fade([(0, "#8AA0D8"), (0.35, "#3E4E9E"), (1, "#121A4A")]), sun=(0.50, 0.62, 0.60), warm="#BCCCFF", bright=0.95, cool="#4A62B0", dim=0.58, lamps=[((s * 1.875, DECK(1.875) + 1.0, 0.75), "#FFB45A", 1.5) for s in (-1, 1)] if NIGHT else [], airy=(LAMP, IRON))


def back(o, d):                                                  # mist, mountains, and the wall where the water comes down
    x, y, ok = far_away(d)
    out = []
    for k, (t, h, w, c) in enumerate(((21, 16, 26, "#4E5EA6" if NIGHT else "#B4CCE8"), (10, 10, 17, "#3C4A92" if NIGHT else "#90B0D0"))):
        line = t - h * np.abs(rough(x / w + k * 5, k * 3.0, 0.0, 5) - 0.5) * 2.2
        sn = (line - y) < 2.6 + 3 * rough(x * 0.5, y * 0.5 + k)
        lit = 0.85 + 0.35 * (rough(x / w * 5 + 3, y * 0.15, k) - 0.5) * 2
        out.append((np.where((sn & (k == 0))[:, None], far("#B8C4F0" if NIGHT else "#FFFFFF"), far(c)) * lit[:, None], ok & (y < line)))
    f = np.clip((y + 34) / 34, 0, 1)
    out.append((mix(far("#5A6EB8" if NIGHT else "#D8E8F0"), far("#2A3676" if NIGHT else "#7E9EB0"), f) * (1 + (0.9 * rough(x * 0.5, y * 0.12, 4.0) - 0.45) * np.clip(f * 1.6, 0, 1))[:, None], ok & (y < 0.5 + 1.5 * rough(x * 0.2, 7.0))))
    return layer(out)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
C = shot.cell
# the bridge and the cliffs are one picture, what lies behind them another one, so that water can fall between the two
near = Scene(parts, surface, scene.boxes, scene.sky, sun=(0.50, 0.62, 0.60)).picture(shot.wide, shot.up + shot.down, shot.eye, (0, shot.floor, 0), shot.scale, shot.hold, 1)[1] > 0.5
layers = [*stars(110, 12, 0.5), *shot.cut(sheet, sheet.rows(pic, mask), 0.36)]
# the waterfall is only drawn where one looks through the arch, in threads that run down
W_, X0 = 54, shot.wide // 2 - 24
ROWS = [j for j in range(shot.up - 26, len(pic)) if not near[j, X0:X0 + W_].all()]
J0, H_ = ROWS[0], min(118, len(pic) - ROWS[0])
STEP = 24                                                        # so many rows until the pattern is the same again
thread = np.array([[chance(i, 1.0), chance(i, 2.0), chance(i // 3, 3.0)] for i in range(W_)])
for k in range(4):
    rows = []
    for j in range(H_):
        r = ""
        for i in range(W_):
            wide_ = 17 + 5 * j / H_ + 2.2 * math.sin(i * 0.9 + (j // 9) * 1.7) * 0.5
            in_ = abs(i - W_ / 2 + 0.5) < wide_ + 1.5 * (float(chance((j - k * STEP // 4) % STEP, i)) - 0.5)
            q = (j - k * STEP // 4) % STEP
            v = 0.46 + 0.30 * math.sin(6.28319 * (q / STEP + float(thread[i // 2, 0]))) + 0.45 * (float(thread[i, 2]) - 0.5) + 0.40 * (float(chance(q // 5, i // 2, 7.0)) - 0.5)
            r += "." if near[J0 + j, X0 + i] or not in_ else "w" if v > 0.72 else "b" if v > 0.34 else "d"
        rows.append(r)
    t0, t1 = k / 4, (k + 1) / 4
    layers.append(pixels(rows, {"w": "#D4E2FF" if NIGHT else "#FFFFFF", "b": "#94B4F0" if NIGHT else "#CDE6F8", "d": "#6C8CD4" if NIGHT else "#A0CAE6"}, C, 0.36, shot.at, (round((X0 + W_ / 2 - shot.wide / 2) * C, 2), round((J0 - shot.up) * C, 2)), (0.5, 0), moves=[move("alpha", 1, *([(0, 1), (t1, 0), (1, 0)] if k == 0 else [(0, 0), (t0, 1), (1, 1)] if k == 3 else [(0, 0), (t0, 1), (t1, 0), (1, 0)]), ease="step")]))
puff = ["...xxxx...", ".xxxxxxxx.", "xxxxxxxxxx", "xxxxxxxxxx", ".xxxxxxxx.", "...xxxx..."]
for q in range(9):                                               # mist where the water lands
    x0 = 6 - 50 + 100 * float(chance(q, 1.0))
    layers.append(pixels(puff, {"x": "#B0C4F8" if NIGHT else "#FFFFFF"}, 3.4, 0.41, shot.at, (round(x0, 1), 160 + 26 * float(chance(q, 2.0))), moves=[move("x", 12, -22, 22, -22, phase=q * 0.37 % 1), move("scale", 12, 1.2, 2.4, 1.2, phase=q * 0.618 % 1), move("alpha", 12, 0.12, 0.34, 0.12, phase=q * 0.29 % 1)]))
# somebody goes across, with a dog
HERO = [["...hhh....", "..hhhhh...", "..hhff....", "..hhff....", "..cccc....", ".cccccc...", ".ccccccs..", ".ccccc.s..", ".ccccc.y..", ".cccccyyy.", ".ccccc.y.."], ["...hhh....", "..hhhhh...", "..hhff....", "..hhff....", "..cccc....", ".cccccc...", ".ccccccs..", ".ccccc.s..", ".ccccc.y..", ".cccccyyy."]]
DOG = [["......oo.", "o....ookk", ".oooooo.."], [".......oo", "o....ookk", ".oooooo..", ".ooooo..."]]
INK = {"h": "#8A2E3E", "f": "#F0C8A0", "c": "#A83A46", "b": "#3A2A30", "s": "#5A4438", "y": "#FFE08A", "o": "#E8DCC8", "k": "#3A2A30"}
kit.OWN.update([*INK.values(), "#FFFFFF", "#CDE6F8", "#A0CAE6", "#D0E2EA"])       # by day these are the colors they should have already
def way(ahead):
    def f(t):
        x = -4.6 + 9.2 * t + ahead
        a, b = shot.spot(x, DECK(max(-3.9, min(3.9, x))) + 0.32, 0.5)
        return a, b
    return f
for art_, ahead in ((HERO, 0.0), (DOG, 0.62)):
    w = way(ahead)
    keys = [(k / 16, w(k / 16)) for k in range(17)]
    show = move("alpha", 24, (0, 0), (0.05, 0), (0.07, 1), (0.93, 1), (0.95, 0), (1, 0))
    layers += frames(art_, INK, C * 0.98, 0.35, 0.45, shot.at, (0, 0), (0.5, 1), moves=[move("x", 24, *[(k, round(v[0], 1)) for k, v in keys], ease="line"), move("y", 24, *[(k, round(v[1], 1)) for k, v in keys], ease="line"), show])
sp = [shot.spot(s * 1.875, DECK(1.875) + 1.0, 0.46) for s in (-1, 1)]
if NIGHT:
    layers += halo(shot.at, [(round(a, 1), round(b, 1), 66) for a, b in sp], "#FFB45A", 0.34, every=6, levels=4)
write(__file__, layers + [shot.under("#5468B0" if NIGHT else "#D0E2EA", start=134)], ["#070D2C", "#141E58", "#30408A", "#6A80C4"], [0, 0.35, 0.62, 1], L, still=11)
