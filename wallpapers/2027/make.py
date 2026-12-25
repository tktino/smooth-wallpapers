"""Writes live.json: Big golden numbers with bulbs in the snow above a town. The old year sinks into the snow, the new one jumps out, and the fireworks go up. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.71), (0, 2.6, 13), 0, 41, 205, 136)
SNOW, GOLD, BULB, TREE, SIDE_, MAN, COAL, NOSE, SCARF, GIFT, GIFT2, BOW, LAMPF, LAMPL = range(14)
ARC = lambda cx, cy, a, b, u, v, n=9: [(cx + a * math.cos(math.radians(u + (v - u) * i / n)), cy + b * math.sin(math.radians(u + (v - u) * i / n))) for i in range(n + 1)]
GLYPH = {"2": ARC(0, 1.36, 0.36, 0.36, 170, -28) + [(-0.36, 0.20), (0.40, 0.20)],
         "0": ARC(0, 0.96, 0.36, 0.76, 90, 450, 16),
         "7": [(-0.38, 1.72), (0.38, 1.72), (-0.10, 0.20)],
         "6": [(0.26, 1.72), (-0.08, 1.38), (-0.30, 0.98)] + ARC(0, 0.62, 0.36, 0.42, 165, 525, 13)}
XS = (-1.80, -0.61, 0.58, 1.77)


def bulbs(g, gap=0.235):
    p, out, left = GLYPH[g], [], 0.0
    for (a, b), (c, d) in zip(p, p[1:]):
        l = math.hypot(c - a, d - b)
        while left <= l:
            out.append((a + (c - a) * left / l, b + (d - b) * left / l))
            left += gap
        left -= l
    if g in "06" and math.dist(out[-1], out[0] if g == "0" else (9, 9)) < gap * 0.7:
        out.pop()
    return out


def digit(g, x0):
    pts, bs = GLYPH[g], bulbs(g)
    def f(x, y, z):
        u, v = x - x0, y - 0.12
        d = None
        for (a, b), (c, e) in zip(pts, pts[1:]):
            t = np.clip(((u - a) * (c - a) + (v - b) * (e - b)) / ((c - a) ** 2 + (e - b) ** 2), 0, 1)
            q = np.hypot(u - a - t * (c - a), v - b - t * (e - b))
            d = q if d is None else np.minimum(d, q)
        body = np.maximum(d - 0.185, np.abs(z) - 0.20)
        rim = np.maximum(np.abs(d - 0.185) - 0.022, np.abs(z - 0.20) - 0.045)
        yield np.minimum(body, rim), GOLD
        yield np.min([ball(u - a, v - b, z - 0.21, 0.062) for a, b in bs], 0), BULB
    return f


def ground_(x, z):
    return 0.10 * np.sin(x * 0.8 + 1) + 0.16 * step(0.25, 0.9, z) - 0.03 * (z - 1) * (z > 1) + 0.06 * (rough(x * 1.1, z * 1.1) - 0.5) - 0.30 * np.clip(-z - 0.8, 0, 9)


def base_(x, y, z):
    yield (y - ground_(x, z)) * 0.8, SNOW
    t = s = None
    for u, w, h in ((-3.05, -1.4, 1.5), (3.15, -1.2, 1.3), (-4.4, -0.6, 1.9), (4.6, -0.9, 2.0), (-5.6, -2.0, 1.7), (5.9, -2.2, 1.5)):
        X, Z = x - u, z - w
        R_, a = np.hypot(X, Z), np.arctan2(Z, X)
        q = np.clip((y + 0.1) / h, 0, 1)
        k = np.modf(q * 4.0)[0]
        d = np.maximum(R_ - (0.60 * (1 - q) + 0.13 * (1 - k) * (1 - q * 0.6)) * (1 + 0.10 * np.sin(a * 7 + np.floor(q * 4) * 2)), np.maximum(y - h, 0.12 - y)) * 0.6
        t = d if t is None else np.minimum(t, d)
    yield t, TREE
    # a snowman with a sparkler, presents, two lanterns
    X, Z = spin((x + 1.32) / 0.58, (z - 4.5) / 0.58, 18)
    g = float(ground_(np.float32(-1.32), np.float32(4.5)))
    Y = (y - g) / 0.58
    yield (melt(melt(ball(X, Y - 0.36, Z, 0.46, 0.42, 0.46), ball(X, Y - 0.92, Z, 0.33), 0.05), ball(X, Y - 1.36, Z, 0.24), 0.04)) * 0.58, MAN
    hat = np.minimum(tube(np.hypot(X, Z), Y - 1.55, 0.31, 0.02, 0.01), tube(np.hypot(X, Z), Y - 1.73, 0.19, 0.18, 0.02))
    dots = np.minimum(np.min([ball(np.abs(X) - 0.085, Y - 1.42, Z - 0.215, 0.030)] + [ball(X, Y - v, Z - w_, 0.036) for v, w_ in ((0.80, 0.325), (0.98, 0.335), (0.50, 0.445))], 0), np.min([ball(X - 0.035 * k, Y - 1.27 - 0.010 * k * k * 0.5, Z - 0.215, 0.018) for k in (-2, -1, 0, 1, 2)], 0))
    arms = np.minimum(np.minimum(stick(X, Y, Z, (0.28, 0.98, 0.05), (0.66, 1.28, 0.15), 0.026, 0.018), stick(X, Y, Z, (-0.28, 0.98, 0.05), (-0.62, 0.78, 0.18), 0.026, 0.018)), stick(X, Y, Z, (0.62, 1.20, 0.15), (0.74, 1.62, 0.18), 0.012))
    yield (np.minimum(np.minimum(hat, dots), arms)) * 0.58, COAL
    yield (stick(X, Y, Z, (0, 1.35, 0.22), (0.03, 1.33, 0.44), 0.040, 0.008)) * 0.58, NOSE
    yield (np.minimum(np.hypot(np.hypot(X, Z) - 0.235, Y - 1.145) - 0.062, box(X + 0.13, Y - 0.93, Z - 0.335, 0.065, 0.19, 0.03, 0.02))) * 0.58, SCARF
    a, c = spin(x - 1.55, z - 2.9, 24)
    h = float(ground_(np.float32(1.55), np.float32(2.9)))
    yield box(a, y - h - 0.26, c, 0.34, 0.27, 0.34, 0.015), GIFT
    b = np.minimum(np.minimum(np.maximum(np.minimum(np.abs(a), np.abs(c)) - 0.05, box(a, y - h - 0.26, c, 0.35, 0.28, 0.35)), ball(np.abs(a) - 0.11, y - h - 0.61, c, 0.12, 0.07, 0.06)), 9.0 + 0 * a)
    a, c = spin(x - 0.98, z - 3.5, -20)
    yield box(a, y - h - 0.15, c, 0.25, 0.17, 0.22, 0.015), GIFT2
    b = np.minimum(b, np.minimum(np.maximum(np.minimum(np.abs(a), np.abs(c)) - 0.04, box(a, y - h - 0.15, c, 0.26, 0.18, 0.23)), ball(np.abs(a) - 0.09, y - h - 0.37, c, 0.10, 0.055, 0.05)))
    yield b, BOW
    f = l = None
    for u, w in ((-0.45, 4.2), (2.05, 4.0)):
        k = float(ground_(np.float32(u), np.float32(w)))
        U, V_, W = np.abs(x - u), y - k, np.abs(z - w)
        q = np.minimum(np.minimum(box(U - 0.15, V_ - 0.26, W - 0.15, 0.022, 0.24, 0.022), box(U, V_ - 0.03, W, 0.19, 0.03, 0.19)), np.maximum(np.maximum(U, W) - 0.21 * np.clip((0.70 - V_) / 0.18, 0, 1), np.maximum(0.50 - V_, V_ - 0.70)))
        e = box(U, V_ - 0.24, W, 0.13, 0.20, 0.13)
        f, l = (q, e) if f is None else (np.minimum(f, q), np.minimum(l, e))
    yield f, LAMPF
    yield l, LAMPL


def parts(x, y, z):
    yield from base_(x, y, z)
    a = b = None
    for g, x0 in zip("202", XS):
        (p, _), (q, _) = digit(g, x0)(x, y, z)
        a, b = (p, q) if a is None else (np.minimum(a, p), np.minimum(b, q))
    yield a, GOLD
    yield b, BULB


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F4F8FF", "#F4B032", "#FFF2C8", "#2E6A54", "#B87818", "#F6F9FF", "#241E2A", "#F07A20", "#D8283A", "#3A8AE0", "#E83A5A", "#FFD860", "#3A3448", "#FFC060")])[m].copy()
    emit = np.zeros_like(base)
    g = m == GOLD
    base = np.where((g & (n[:, 2] < 0.6))[:, None], rgb("#D8262E"), base)
    s = m == SNOW
    base = np.where(s[:, None], base * (0.93 + 0.12 * rough(x * 5, z * 5))[:, None] * np.where(chance(np.floor(x * 30), np.floor(z * 18)) < 0.02, 1.25, 1)[:, None], base)
    t = m == TREE
    base = np.where(t[:, None], np.where((n[:, 1] + 0.7 * (rough(x * 8, y * 8, z * 8, 2) - 0.5) > 0.42)[:, None], rgb("#F0F6FF"), base * (0.7 + 0.6 * rough(x * 12, y * 12, z * 12, 2))[:, None]), base)
    st = (m == SCARF) & (np.modf(np.abs(y * 9 + x * 6 + 40))[0] < 0.4)
    base = np.where(st[:, None], rgb("#FFF0E0"), base)
    b = m == BULB
    emit = np.where((m == LAMPL)[:, None], mix(rgb("#FF9A40"), rgb("#FFF0B8"), np.clip(1 - np.abs(y - 0.15) * 3, 0, 1)) * (1.3 if not DAY else 0.35), emit)
    emit = np.where(b[:, None], rgb("#FFE9A8") * (1.5 if not DAY else 0.5), emit)
    return dict(base=base, emit=emit, gloss=np.where(g, 0.75, np.where(s, 0.12, 0.03)), metal=np.where(g & (n[:, 2] > 0.6), 0.35, 0.0))


BOX_ = [((-7.0, -1.2, -3.2), (7.0, 2.3, 5.4)), ((-7.0, -1.2, 5.3), (7.0, 0.8, 9.6))]
LIGHT = dict(sun=(-0.42, 0.62, 0.62), warm="#A8B8FF" if not DAY else "#FFF4E0", bright=0.62 if not DAY else 1.15, cool="#5A6AD0", dim=0.62, lamps=[((-1.2, 1.1, 1.5), "#FFC060", 1.9), ((1.2, 1.1, 1.5), "#FFC060", 1.9), ((-0.45, 0.5, 4.6), "#FFA848", 1.3), ((2.0, 0.5, 4.4), "#FFA848", 1.3)] if not DAY else [])
SKY_ = fade([(0, "#7A5AA8"), (0.35, "#2A2E80"), (1, "#0C1242")])
pic, cover, _ = shot.take(Scene(parts, surface, BOX_, SKY_, **LIGHT), town(far=60, tall=(2, 7), wide=4.2, wall="#1E2258", lit="#FFC66E", share=0.32, mist="#4A3E86"))
mask = cover > 0.5
LAST = {}
for g in "67":                                                   # the last number alone, twice
    d = Shot(shot.at, shot.eye, 0, shot.scale, 98, 6, wide=244)
    a, b, _ = d.take(Scene(digit(g, XS[3]), surface, [((1.0, 0.0, -0.4), (2.6, 2.3, 0.5))], SKY_, **LIGHT))
    LAST[g] = (d, a, b > 0.5)
sheet = Sheet([(pic, mask), *[(a, b) for _, a, b in LAST.values()]], 88)
kit.OWN.update(sheet.ink.values())
C = shot.cell
rows = sheet.rows(pic, mask)
layers = [*stars(70, 12, 0.42)] if not DAY else []
G, R_, B_, V_, W_ = ("#FFE08A", "#FFC040", "#FFF6D8"), ("#FF8AA0", "#F0405E", "#FFE0D8"), ("#9AD8FF", "#4A9CF8", "#F0FAFF"), ("#D8A8FF", "#9A5CF0", "#F8ECFF"), ("#A8F0C0", "#3CC878", "#F0FFF4")
if not DAY:
    layers += fireworks(shot.at, [(-92, -262, 5.2, 1.05, G), (88, -246, 5.9, 0.95, R_), (6, -280, 6.7, 1.05, B_), (-120, -212, 7.6, 0.8, V_), (126, -276, 8.4, 0.85, W_), (-34, -236, 9.6, 0.95, R_), (62, -286, 11.2, 0.9, G), (-104, -270, 13.0, 0.95, W_), (104, -226, 15.0, 0.9, V_), (-6, -262, 17.0, 1.0, G)], L, C)
layers += shot.cut(sheet, rows, 0.3)
if not DAY:
    layers += halo(shot.at, [(-70, -70, 130), (70, -70, 130)], "#FFC060", 0.22, every=4, levels=3)
# the change: 7 sinks, 6 looks out for a moment, sinks, and 7 jumps up again
LOW = 146
for g, ys in (("7", [(0, 0), (0.02, 0), (0.05, -6), (0.09, LOW), (0.185, LOW), (0.215, -30), (0.238, 0), (0.252, -9), (0.268, 0), (1, 0)]), ("6", [(0, LOW), (0.085, LOW), (0.12, -8), (0.135, 0), (0.158, 0), (0.168, -5), (0.19, LOW), (1, LOW)])):
    d, a, b = LAST[g]
    layers.append(lone(sheet.rows(a, b), sheet.ink, C, 0.3, shot.at, (0, 0), d.hold, moves=[move("y", L, *ys)]))
# the snow in front of the last number once more
X0 = round(shot.wide / 2 + (XS[3] - 0.75) * 41)
X1 = X0 + 66
gy = shot.up - round((0.12 - 2.6) * 13 / (13 - 0.45) * 41 + 2.6 * 41)
line = [int(np.argmax([rows[j][i] != "." and pic[j, i].min() > 0.0 and j >= gy - 4 for j in range(len(rows))])) for i in range(shot.wide)]
only, _, _ = None, None, None
_, snow, _ = shot.take(Scene(lambda x, y, z: [((y - ground_(x, z)) * 0.8, SNOW)], surface, [((1.0, -1.2, 0.36), (2.7, 0.8, 5.4))], SKY_, **LIGHT))
front = (snow > 0.5) & (np.arange(shot.wide)[None, :] >= X0) & (np.arange(shot.wide)[None, :] < X1)
layers += shot.cut(sheet, sheet.rows(pic, front), 0.31)
# bulbs that run along the numbers
for g, x0 in zip("202", XS):
    for i, (u, v) in enumerate(bulbs(g)):
        if i % 3 == 0:
            a, b = shot.spot(x0 + u, v + 0.12, 0.27)
            layers.append(dict(pixels([".x.", "xxx", ".x."], {"x": "#FFFFFF"}, C, 0.3, shot.at, (round(a, 1), round(b, 1)), moves=[move("alpha", 1.5, 0, 1, 0, phase=-i / 15 % 1)]), _glow="fire"))
a, b = shot.spot(-1.32 + 0.45, 0.94 + float(ground_(np.float32(-1.32), np.float32(4.5))), 4.45)
SPK = [["..x...x..", "...x.x...", "x...w...x", ".x.www.x.", "..wwwww..", ".x.www.x.", "x...w...x", "...x.x...", "..x...x.."], [".x..x..x.", "...x.x...", "..x.w.x..", "x..www..x", ".x.www.x.", "x..www..x", "..x.w.x..", "...x.x...", ".x..x..x."]]
layers += frames(SPK, {"x": "#FFD870", "w": "#FFFFFF"}, C, 0.5, 0.33, shot.at, (round(a, 1), round(b, 1)), _glow="fire")
kit.OWN.add("#FFD870")
if not DAY:
    layers += halo(shot.at, [(round(a, 1), round(b, 1), 48)], "#FFD870", 0.34, every=1.5, levels=3)
puff = [".xx.x.", "xxxxxx", ".xxxx."]
for i in range(8):                                               # snow flies when it lands
    a, b = shot.spot(XS[3], 0.15, 0.4)
    s = -1 if i % 2 else 1
    layers.append(pixels(puff if i % 3 else ["xx", "xx"], {"x": "#F4F8FF"}, C, 0.32, shot.at, (round(a + s * 6 * i, 1), round(b, 1)), moves=[move("y", L, (0, 0), (0.203, 0), (0.225, -26 - 4 * i), (0.26, 4), (1, 0)), move("x", L, (0, 0), (0.203, 0), (0.26, s * (14 + 5 * i)), (1, 0)), move("alpha", L, (0, 0), (0.200, 0), (0.206, 1), (0.235, 0.9), (0.262, 0), (1, 0))]))
FLAKE = [["x"], ["xx", "xx"], [".x.", "xxx", ".x."]]
if DAY:
    for i in range(26):                                          # by day: paper confetti
        ph = i * 0.618 % 1
        layers.append(pixels(FLAKE[1], {"x": ("#F0405E", "#F8B830", "#3A9CF0", "#3CC878", "#9A5CF0")[i % 5]}, C, 0.6, shot.at, (round(-180 + 360 * ((i * i * 0.382 + 0.1) % 1), 1), -330), moves=[move("y", (12, 8)[i % 2], 0, 520, phase=ph, ease="line"), move("x", (12, 8)[i % 2], 0, 18, -12, 10, 0, phase=ph), move("turn", (12, 8)[i % 2], 0, 360, phase=ph, ease="line"), move("alpha", (12, 8)[i % 2], (0, 0), (0.12, 1), (0.9, 1), (1, 0), phase=ph)]))
else:
    for i in range(18):
        ph = i * 0.618 % 1
        layers.append(pixels(FLAKE[i % 2], {"x": "#E8F0FF"}, C * (0.8 + 0.1 * (i % 3)), 0.6, shot.at, (round(-180 + 360 * ((i * i * 0.382 + 0.1) % 1), 1), -300), alpha=0.85, moves=[move("y", (12, 24)[i % 2], 0, 520, phase=ph, ease="line"), move("x", (12, 24)[i % 2], 0, 18, -12, 10, 0, phase=ph), move("alpha", (12, 24)[i % 2], (0, 0), (0.15, 1), (0.9, 1), (1, 0), phase=ph)]))
kit.OWN.update(["#F4F8FF", "#FFFFFF"])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0A0F3C", "#1E2468", "#3E3C90", "#7A5AA8"], [0, 0.35, 0.58, 0.76], L, still=7.3)
