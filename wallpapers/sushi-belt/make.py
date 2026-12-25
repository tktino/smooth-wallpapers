"""Writes live.json: A belt with little plates of sushi goes by in a small restaurant; tea steams in front of it. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.76), (0, 4.6, 11), 0, 46, 226, 106)
COUNTER, WALL, RAILM, POSTM, CLOTH, SHELF, CUPM, TEA, DISH, SOY, WOODM, PLATE, RICE, FISH, NORI, EGG, ROE, GREEN, SHRIMP, SWEET, BOTTLE = range(21)
BY = 0.62                                                        # the belt: how high, where, how deep
BZ0, BZ1 = -1.55, 0.35
LAMPS = [((-2.6, 3.0, -1.6), "#FFB45C", 3.0), ((0, 3.0, -1.6), "#FFB45C", 3.0), ((2.6, 3.0, -1.6), "#FFB45C", 3.0), ((0.0, 3.4, 2.4), "#FFC888", 3.0)]
SKY_ = fade([(0, "#5A3A2A"), (1, "#2A1A1A")])
LIGHT = dict(sun=(-0.40, 0.70, 0.52), warm="#FFF0D8" if DAY else "#B8A0E0", bright=1.0 if DAY else 0.42, cool="#8A90C0" if DAY else "#6A58A0", dim=0.58, lamps=[] if DAY else LAMPS)
COL = ("#8A5434", "#7A4A32", "#C8CCD4", "#5A3020", "#2A4A7A", "#6A4028", "#4A6A5A", "#8AA84A", "#3A4A6A", "#2A1410", "#D8A868", "#F4F0E8", "#FBF8F0", "#F88A50", "#1E2A22", "#F8D048", "#F8602A", "#6AA83A", "#F8A890", "#F8C0D0", "#C83A2E")


def parts(x, y, z):
    yield np.minimum(y + 0.0 * x, box(x, y - 0.28, z + 0.6, 12, 0.28, 1.18, 0.02)), COUNTER
    yield z + 3.6, WALL
    yield np.minimum(box(x, y - 0.63, z - 0.46, 12, 0.07, 0.05, 0.02), box(x, y - 0.63, z + 1.68, 12, 0.07, 0.05, 0.02)), RAILM
    # noren: cloth with slits, hanging from a rod
    fold = 0.05 * np.sin(x * 5.0)
    slit = np.abs(np.modf(np.abs((x + 20.45) / 0.90))[0] - 0.5) * 0.90 - 0.02
    yield np.maximum(np.maximum(np.abs(z + 3.0 + fold) - 0.03, np.abs(y - 3.02) - 0.50), np.minimum(0.45 - np.abs(slit - 0.43 + 0.02) - 0.44, 0) * 0 - np.minimum(slit + 0.0, 9) * 0 + np.where(y < 3.25, 0.03 - (0.45 - np.abs(np.modf(np.abs(x / 0.90 + 20))[0] - 0.5) * 0.90 * 1.0) + 0.0, -9) * 0 - 0.01) * 0.8, CLOTH
    yield np.min([np.hypot(y - 3.55, z + 3.0) - 0.045, box(np.abs(x) - 4.4, y - 2, z + 3.1, 0.12, 2, 0.12)], 0), POSTM
    yield box(x, y - 1.85, z + 3.25, 9, 0.05, 0.34, 0.01), SHELF
    c = None
    for i, u in enumerate(np.arange(-5.2, 5.3, 0.62)):
        r = np.hypot(x - u, z + 3.2)
        h = (0.20, 0.16, 0.26, 0.18)[i % 4]
        d = np.maximum(r - np.interp(y, [1.90, 1.90 + 2 * h], [0.13, 0.20]), np.abs(y - 1.90 - h) - h)
        c = d if c is None else np.minimum(c, d)
    yield c, CUPM
    # in front: tea, chopsticks on a rest, soy
    r = np.hypot(x + 1.75, z - 2.35)
    yield np.maximum(np.abs(r - np.interp(y, [0, 0.10, 0.85], [0.34, 0.42, 0.46])) - 0.045, np.abs(y - 0.43) - 0.43) * 0.85, CUPM
    yield np.maximum(r - 0.44, np.abs(y - 0.68) - 0.02), TEA
    r = np.hypot(x - 1.75, z - 2.45)
    yield np.maximum(np.abs(y - 0.05 - 0.22 * np.clip(r - 0.35, 0, 1)) - 0.035, r - 0.62) * 0.8, DISH
    yield np.maximum(r - 0.44, np.abs(y - 0.085) - 0.02), SOY
    yield np.minimum(stick(x, y, z, (-0.85, 0.14, 3.15), (1.15, 0.13, 3.05), 0.045, 0.028), stick(x, y, z, (-0.85, 0.14, 3.32), (1.15, 0.13, 3.18), 0.045, 0.028)), WOODM
    yield box(x - 0.85, y - 0.05, z - 3.13, 0.09, 0.06, 0.22, 0.03), DISH
    r = np.hypot(x - 2.75, z - 1.55)
    yield np.maximum(r - np.interp(y, [0, 0.62, 0.80, 0.90], [0.26, 0.26, 0.12, 0.12]), np.abs(y - 0.45) - 0.45) * 0.75, BOTTLE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in COL])[m].copy()
    emit = np.zeros_like(base)
    t = m == COUNTER
    base = np.where(t[:, None], base * (planks(z + y, x, 1.4, 7.0) * (0.78 + 0.36 * rough(x * 0.9, (z + y) * 9)))[:, None], base)
    w = m == WALL
    base = np.where(w[:, None], base * planks(x, y, 0.55, 9.0)[:, None], base)
    c = m == CLOTH
    a, b = x / 0.90 + 20, (y - 2.95)
    u = np.modf(np.abs(a))[0] - 0.5
    q = np.hypot(u * 0.9, b)
    wave = c & ((np.abs(q - 0.26) < 0.022) | (np.abs(q - 0.17) < 0.020) | (q < 0.07)) & (np.floor(a) % 2 == 0)
    circ = c & (np.floor(a) % 2 == 1) & (np.abs(np.modf(np.abs(b * 7 + 0.35 * np.sin(u * 14) + 20))[0] - 0.5) < 0.14) & (np.abs(b) < 0.24) & (np.abs(u) < 0.36)
    base = np.where(c[:, None], base * (0.85 + 0.25 * np.sin(x * 5.0 + 1.2))[:, None], base)
    base = np.where((wave | circ)[:, None], rgb("#F0EAD8"), base)
    base = np.where((c & (np.abs(u) > 0.475) & (y < 3.28))[:, None], rgb("#121A2E"), base)
    k = m == CUPM
    i = np.floor((x + 5.51) / 0.62) * (z < 0)
    cc = np.stack([rgb(v) for v in ("#4A6A5A", "#E8E0D0", "#3A5A8A", "#A85A3A")])[(np.abs(i).astype(int) % 4)]
    base = np.where(k[:, None], cc * (0.85 + 0.25 * rough(x * 8, y * 8, z * 8))[:, None], base)
    base = np.where((k & (z > 0) & (y > 0.66) & (y < 0.80 + 0.04 * np.sin(np.arctan2(z - 2.35, x + 1.75) * 7)))[:, None], rgb("#D8E4D0"), base)
    s = m == BOTTLE
    base = np.where((s & (y > 0.62))[:, None], rgb("#C83A2E"), np.where(s[:, None], np.where((np.abs(y - 0.32) < 0.14)[:, None], rgb("#F4ECD8"), rgb("#3A1A14")), base))
    base = np.where((m == SHELF)[:, None] | (m == WOODM)[:, None], base * grain(p, 0.5)[:, None], base)
    return dict(base=base, emit=emit, gloss=np.where(k | s | (m == DISH) | (m == TEA) | (m == SOY) | (m == RAILM), 0.45, np.where(t, 0.18, 0.03)), metal=(m == RAILM) * 0.4)


scene = Scene(parts, surface, [((-6.6, -0.02, -3.65), (6.6, 5.4, 5.0))], SKY_, **LIGHT)
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 4, 58)


# ---- the plates, each a picture of its own
def nigiri(x, y, z, u, w, h=0.10):
    r = np.maximum(box(x - u, y - 0.20 - h, z - w, 0.34, 0.12, 0.17, 0.09), -9)
    bend = 0.20 * (x - u) ** 2
    f = box(x - u, y - 0.36 - h + bend * 1.6, z - w, 0.43, 0.055, 0.205, 0.05)
    return r, f


def dish(kind):
    X0, Z0 = 0.0, (BZ0 + BZ1) / 2
    def q(x, y, z):
        y, z = y - BY, z - Z0
        r = np.hypot(x, z)
        yield np.maximum(np.abs(y - 0.055 - 0.13 * step(0.42, 0.80, r)) - 0.032, r - 0.80) * 0.8, PLATE
        if kind in (0, 1, 2, 3):
            a, f = nigiri(x, y, z, -0.02, -0.24)
            b, g = nigiri(x, y, z, 0.02, 0.24)
            yield np.minimum(a, b) + 0.02 * (rough(x * 16, y * 16, z * 16, 2) - 0.5), RICE
            yield np.minimum(f, g), (FISH, FISH, SHRIMP, EGG)[kind]
            if kind == 3:
                yield np.maximum(np.minimum(box(x + 0.02, y - 0.30, z + 0.24, 0.07, 0.185, 0.225, 0.04), box(x - 0.02, y - 0.30, z - 0.24, 0.07, 0.185, 0.225, 0.04)), 0.04 - y), NORI
            if kind == 2:
                yield np.minimum(ball(x - 0.50, y - 0.40, z + 0.24, 0.13, 0.035, 0.12), ball(x - 0.54, y - 0.40, z - 0.24, 0.13, 0.035, 0.12)), ROE
        elif kind == 4:
            d = e = None
            for u, w in ((-0.33, -0.18), (0.10, -0.30), (0.42, 0.02), (-0.12, 0.20), (0.24, 0.36)):
                rr = np.hypot(x - u, z - w)
                k = np.maximum(rr - 0.20, np.abs(y - 0.27) - 0.17)
                d = k if d is None else np.minimum(d, k)
            yield d, NORI
        elif kind == 5:
            d = e = None
            for u, w in ((-0.30, -0.10), (0.32, 0.06)):
                rr = np.hypot((x - u) * 0.85, z - w)
                k = np.maximum(rr - 0.235, np.abs(y - 0.28) - 0.18)
                v = np.minimum(np.maximum(rr - 0.20, np.abs(y - 0.43) - 0.03), np.min([ball(x - u - 0.085 * a, y - 0.48 - 0.02 * ((a * 3 + b) % 2), z - w - 0.085 * b - 0.04 * (a % 2), 0.055) for a in (-2, -1, 0, 1, 2) for b in (-1.6, -0.6, 0.4, 1.4) if a * a + b * b < 5.2], 0))
                d, e = (k, v) if d is None else (np.minimum(d, k), np.minimum(e, v))
            yield d, NORI
            yield e, ROE
        else:
            yield np.min([ball(x - u, y - 0.27, z - w, 0.215, 0.19, 0.215) for u, w in ((-0.27, -0.10), (0.22, -0.18), (0.0, 0.25))], 0), SWEET
        yield np.min([ball(x + 0.55, y - 0.17, z - 0.20, 0.10, 0.07, 0.09)] + [box(x - 0.58, y - 0.19, z + 0.22 - 0.05 * i, 0.012, 0.09 - 0.02 * (i % 2), 0.03) for i in range(3)], 0) if kind not in (4, 6) else r * 0 + 9, GREEN

    def f(p, n, m):
        x, y, z = p.T
        y, z = y - BY, z - Z0
        base = np.stack([rgb(c) for c in COL])[m].copy()
        r = np.hypot(x, z)
        rim = rgb(("#3A6AB8", "#C83A3A", "#3A6AB8", "#D8A030", "#3A9A6A", "#7A3A8A", "#E86A9A")[kind])
        s = m == PLATE
        base = np.where((s & ((np.abs(r - 0.73) < 0.055) | (np.abs(r - 0.60) < 0.014)))[:, None], rim, base)
        fi = m == FISH
        c0, c1 = (("#FF8A4A", "#FFD0A8"), ("#D8303E", "#F07A7A"))[kind if kind < 2 else 0]
        st = np.modf(np.abs(x * 5.5 + np.abs(np.modf(np.abs(z * 4))[0] - 0.5) * 1.6 + 40))[0]
        base = np.where(fi[:, None], mix(rgb(c0), rgb(c1), (st < 0.20) * 1.0), base)
        sh = m == SHRIMP
        base = np.where(sh[:, None], np.where((np.modf(np.abs(x * 5 + 40))[0] < 0.45)[:, None], rgb("#F8704A"), rgb("#FFF0E4")), base)
        no = m == NORI
        if kind == 4 and no.any():
            P = ((-0.33, -0.18), (0.10, -0.30), (0.42, 0.02), (-0.12, 0.20), (0.24, 0.36))
            rr = np.stack([np.hypot(x - u, z - w) for u, w in P], 0).min(0)
            top = no & (y > 0.425)
            base = np.where(top[:, None], np.where((rr < 0.075)[:, None], rgb("#F8844A"), np.where((rr < 0.105)[:, None], rgb("#7AC04A"), np.where((rr < 0.172)[:, None], rgb("#FBF8F0") * (0.86 + 0.18 * chance(np.floor(x * 40), np.floor(z * 40)))[:, None], rgb("#1E2A22")))), base)
        sw = m == SWEET
        if sw.any():
            i = np.stack([np.hypot(x - u, z - w) for u, w in ((-0.27, -0.10), (0.22, -0.18), (0.0, 0.25))], 0).argmin(0)
            base = np.where(sw[:, None], np.stack([rgb(v) for v in ("#F8B8CC", "#C8E0A0", "#FFF6EA")])[i] * (0.93 + 0.1 * chance(np.floor(x * 50), np.floor(z * 50)))[:, None], base)
        eg = m == EGG
        base = np.where((eg & (np.modf(np.abs(y * 16))[0] < 0.25))[:, None], rgb("#E8B030"), base)
        return dict(base=base, gloss=np.where((m == PLATE) | fi | (m == ROE) | sh, 0.5, 0.06), thin=(m == ROE) * 0.4)
    li = dict(LIGHT)
    if not DAY:
        li["lamps"] = [((-1.2, 3.2, 0.6), "#FFC078", 3.6), ((1.2, 3.2, 0.6), "#FFC078", 3.6)]
    return Scene(q, f, [((-0.95, BY - 0.02, BZ0 - 0.05), (0.95, BY + 0.75, BZ1 + 0.05))], SKY_, **li)


ds = Shot(shot.at, shot.eye, 0, shot.scale, 70, 4, wide=92)
DISH_ = [ds.take(dish(k)) for k in range(7)]
DISH_ = [(a, b > 0.5) for a, b, _ in DISH_]
sheet = Sheet([(pic, mask), *DISH_, *DISH_], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the belt itself: dark scales that go with the plates
N, D = 7, 980.0
top, bot = shot.spot(0, BY, BZ0)[1], shot.spot(0, BY, BZ1)[1]
h = round((bot - top) / C)
P = 28                                                           # one scale, in pixels: 28 * 5/3 = 46.67 = D / 21
yy, xx = np.mgrid[0:h, 0:196]
v = (yy + 0.5) / h * 2 - 1
u = np.modf((xx + 0.5) / P + 0.42 * np.sqrt(np.clip(1 - v * v * 0.92, 0, 1)))[0]
lum = 0.30 + 0.20 * u - 0.20 * (u < 0.07) + 0.10 * (u > 0.93)
pal = ("#1E2028", "#2C2E38", "#383B47", "#454956", "#5A5F70") if not DAY else ("#30343E", "#444955", "#565C6A", "#676E7E", "#808898")
kit.OWN.update(pal)
rows = ["".join("abcde"[int(np.clip((lum[j, i] - 0.10) / 0.5 * 5, 0, 4))] for i in range(196)) for j in range(h)]
for k in range(-2, 3):
    layers.append(pixels(rows, dict(zip("abcde", pal)), C, 0.31, shot.at, (round(k * 196 * C, 3), round((top + bot) / 2, 1)), moves=[move("x", 8, 0, round(7 * P * C, 3), ease="line")]))
for k, (a, b) in enumerate(DISH_):
    s = lone(sheet.rows(a, b), sheet.ink, C, 0.35, shot.at, (0, 0), ds.hold, moves=[move("x", L, -D / 2, D / 2, phase=k / N, ease="line")])
    layers.append(s)
STEAM = ["..xxx...", ".xxxxxx.", "xxxxxxxx", "xxxxxxxx", ".xxxxxx.", "..xxx..."]
kit.OWN.add("#FFF0E0")
a, b = shot.spot(-1.75, 0.85, 2.35)
for k in range(4):
    layers.append(pixels(STEAM, {"x": "#FFF0E0"}, C, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", 8, 0, -90, phase=k / 4, ease="line"), move("x", 8, 0, 7, -6, 8, phase=k / 4), move("scale", 8, 0.6, 2.2, phase=k / 4), move("alpha", 8, (0, 0), (0.2, 0.22), (0.6, 0.12), (1, 0), phase=k / 4)]))
LAN = ["....kk....", "..rrrrrr..", ".rroooorr.", "rrooyyoorr", "rkkkkkkkkr", "rooyyyyoor", "rooyyyyoor", "rkkkkkkkkr", "rrooyyoorr", ".rroooorr.", "..rrrrrr..", "....kk....", "....rr....", "....rr...."]
LI = {"k": "#5A1E18", "r": "#C8301E", "o": "#F0602A", "y": "#FFC060"}
kit.OWN.update(LI.values())
for i, x in enumerate((-300, -150, 0, 150, 300)):
    if not DAY:
        layers += halo(shot.at, [(x, -322 + 0, 60)], "#FF9A48", 0.34, every=(6, 4)[i % 2], levels=3)
    layers.append(hang(LAN, LI, C * 1.5, 0.36, shot.at, (x, -345), (6, 8)[i % 2], -3, 4, -3, phase=i * 0.3 % 1))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], [wall_, wall_], [0, 1], L, still=3)
