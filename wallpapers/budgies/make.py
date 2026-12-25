"""Writes live.json: Four budgies on a wire over the gardens; the fifth flies loops and then hangs upside down. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.80), (0, 4.4, 14), 0, 42, 205, 92)
HEDGE, TRUNK, ROOF_, WALLS, WIN, BLOOM, POLE = range(7)
r_ = np.random.RandomState(9)
CROWN = []
for u, w, h, s in ((-3.6, -3.0, 1.7, 1.35), (3.5, -2.6, 1.5, 1.25), (-1.1, -6.0, 1.3, 1.2)):
    for _ in range(9):
        a, e = r_.rand() * 6.28, r_.rand() ** 0.5
        CROWN.append((u + s * 0.75 * e * math.cos(a), h + s * (0.55 * r_.rand() - 0.1), w + s * 0.5 * e * math.sin(a), s * (0.38 + 0.2 * r_.rand())))


def parts(x, y, z):
    g = 0.35 * (rough(x * 0.8, z * 0.8, 0.0, 3) - 0.5) - 0.03 * z
    hed = y - g - 0.22 * rough(x * 3.4, z * 3.4, 0.0, 3)
    yield hed * 0.6, HEDGE
    t = None
    for u, v, w, s in CROWN:
        d = ball(x - u, y - v, z - w, s)
        t = d if t is None else melt(t, d, 0.08)
    yield (t + 0.24 * (rough(x * 3.2, y * 3.2, z * 3.2, 3) - 0.5)) * 0.7, BLOOM
    yield np.min([stick(x, y, z, (u, -0.2, w), (u, h, w), 0.16, 0.10) for u, w, h in ((-3.6, -3.0, 1.6), (3.5, -2.6, 1.4), (-1.1, -6.0, 1.2))], 0), TRUNK
    h = r = w = None
    for u, d, s, t_ in ((1.6, -7.5, 1.0, 12), (-4.4, -9.0, 1.2, -16), (5.2, -8.0, 1.0, -8), (-0.6, -11.5, 1.2, 8)):
        X, Z = spin(x - u, z - d, t_)
        a = box(X, y - 0.9 * s, Z, 1.1 * s, 0.9 * s, 0.9 * s)
        b = np.maximum(np.abs(np.abs(Z) * 0.70 + (y - 2.55 * s) * 0.72) - 0.06, np.maximum(np.abs(X) - 1.28 * s, np.abs(Z) - 1.15 * s))
        e = np.min([box(X - q * s, y - 1.0 * s, Z - 0.9 * s, 0.17 * s, 0.24 * s, 0.03) for q in (-0.6, 0.0, 0.6)], 0)
        h, r, w = (a, b, e) if h is None else (np.minimum(h, a), np.minimum(r, b), np.minimum(w, e))
    yield h, WALLS
    yield r * 0.9, ROOF_
    yield w, WIN


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6AA848", "#6A4A38", "#D8704A", "#F8ECD4", "#5A7A9A", "#F8B8CC", "#8A6A50")])[m].copy()
    emit = np.zeros_like(base)
    g = m == HEDGE
    base = np.where(g[:, None], mix(rgb("#4A8A3A"), rgb("#A8D060"), np.clip(rough(x * 4, y * 4, z * 4, 3) * 1.8 - 0.4, 0, 1)), base)
    f = g & (chance(np.floor(x * 17), np.floor(z * 11)) < 0.07)
    base = np.where(f[:, None], np.stack([rgb("#FFFFFF"), rgb("#F8D040"), rgb("#F07A9A")])[(chance(np.floor(x * 17), np.floor(z * 11), 3.0) * 2.99).astype(int)], base)
    b = m == BLOOM
    k = rough(x * 6, y * 6, z * 6, 3)
    base = np.where(b[:, None], np.where((k < 0.40)[:, None], rgb("#E888A8"), np.where((k > 0.58)[:, None], rgb("#FFE4EC"), base)), base)
    r = m == ROOF_
    base = np.where(r[:, None], base * (0.75 + 0.45 * chance(np.floor(x * 4), np.floor(y * 6)))[:, None], base)
    l = m == WIN
    if not DAY:
        emit = np.where(l[:, None], rgb("#FFC060") * 1.1, emit)
    return dict(base=base, emit=emit, gloss=np.where(l, 0.5, 0.03))


SKY_ = fade([(0, "#D8F0F8"), (1, "#5AA8E8")]) if DAY else fade([(0, "#7A6AB0"), (1, "#1A2058")])
SUN_ = dict(sun=(-0.45, 0.64, 0.60), warm="#FFF4DC" if DAY else "#A8B0F0", bright=1.12 if DAY else 0.72, cool="#90B0E0" if DAY else "#5A60B8", dim=0.62)


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#8AB8A0", "#B8D8B0") if DAY else ("#2E3A70", "#46508A")
    t1 = -8.0 + 7 * (rough(x / 16 + 3, 2.0, 0.0, 4) - 0.36) * 2
    t2 = -3.0 + 9 * (rough(x / 22 + 9, 5.0, 0.0, 3) - 0.36) * 2
    c, e = ("#A8CCD0", "#C0DCDC") if DAY else ("#3A447E", "#4E5896")
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.7, y * 0.7, 0.0, 4))), ok & (y < t1)), (far(mix(rgb(c), rgb(e), rough(x * 0.3, y * 0.3, 0.0, 3))), ok & (y < t2))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-9, -0.9, -12.8), (9, 3.4, 5.5))], SKY_, **SUN_), back)
mask = cover > 0.5
# ---- a budgie: body, wing with its fine bars, long tail, small hooked beak, cheek spots
BODY, HEAD_, WING, TAIL, BEAK, EYE_, FOOT = range(7)
KIND = [("#5AC83A", "#F8E040", "#2A3A2A", "#2A5AB0"), ("#4AA8F0", "#FFFFFF", "#3A3E4E", "#2A3A9A"), ("#F8D838", "#FFF08A", "#C8A028", "#F0F0E0"), ("#8A7AE0", "#FFFFFF", "#4A4460", "#4A3AA0"), ("#38C8B0", "#FFF4A0", "#2E4A4A", "#1E6A9A")]


def bird(k, s):
    """s: sit, look (the head turned away), up or down (the wings, in flight)."""
    fly = s in ("up", "down")
    side = -1 if s == "look" else 1
    def q(x, y, z):
        b = ball(x, y - 0.72, z, 0.27, 0.44, 0.27)
        b = melt(b, ball(x + 0.04, y - 0.42, z, 0.18, 0.28, 0.20), 0.10)
        yield b, BODY
        yield melt(ball(x - 0.04 * side, y - 1.20, z, 0.235, 0.225, 0.225), ball(x, y - 1.02, z, 0.20, 0.20, 0.20), 0.08), HEAD_
        if fly:
            t = 0.55 if s == "up" else -0.35
            wg = np.min([np.maximum(np.maximum(np.abs(y - 0.92 - t * np.abs(x) + 0.05 * np.abs(x) ** 2) - 0.03 - 0.0 * x, np.hypot((np.abs(x) - 0.62) / 0.66, (z - 0.0) / 0.30) * 1.0 - 1), -9) * 0.3], 0)
            wg = np.minimum(wg, 9)
            wv = np.maximum(np.abs(z + 0.05) - 0.035, np.maximum(np.hypot((np.abs(x) - 0.55) / 0.62, (y - 0.86 - t * np.abs(x)) / 0.24) - 1, 0) * 0.3 + np.where(np.hypot((np.abs(x) - 0.55) / 0.62, (y - 0.86 - t * np.abs(x)) / 0.24) < 1, -0.01, 0))
            yield wv, WING
        else:
            A, B = spin(x + 0.13, y - 0.62, 8)
            yield np.minimum(ball(A, B, z - 0.17, 0.17, 0.47, 0.15), ball(x - 0.13, y - 0.62, z + 0.17, 0.17, 0.45, 0.15)), WING
        yield np.min([stick(x, y, z, (-0.03, 0.35, -0.02), (-0.16, -0.72, -0.05), 0.085, 0.030), stick(x, y, z, (0.0, 0.35, -0.02), (-0.06, -0.45, -0.05), 0.075, 0.030)], 0), TAIL
        yield melt(ball(x - 0.245 * side, y - 1.16, z - 0.05, 0.075, 0.085, 0.075), ball(x - 0.265 * side, y - 1.09, z - 0.05, 0.045, 0.06, 0.045), 0.03), BEAK
        yield ball(x - 0.12 * side, y - 1.25, np.abs(z) - 0.195, 0.045), EYE_
        if not fly:
            yield np.min([np.hypot(np.hypot(y - 0.29, z - 0.02) - 0.055, x - u) - 0.030 for u in (-0.10, 0.10)], 0), FOOT
    a, b, c, t = KIND[k]
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(v) for v in (a, b, b, t, "#F0B860", "#141018", "#D8A0A0")])[m].copy()
        h = rough(x * 14, y * 9, z * 14, 2)
        base = np.where(((m == BODY) | (m == HEAD_))[:, None], base * (0.86 + 0.24 * h)[:, None], base)
        w = m == WING
        bar = np.modf(np.abs((y + 0.35 * np.abs(np.modf(np.abs(x * 6 + 20))[0] - 0.5)) * 9.5 + 20))[0]
        base = np.where((w & (bar < 0.50))[:, None], rgb(c), base)
        base = np.where((w & (y < 0.40) & ~np.array(fly))[:, None], rgb(c), base)
        hd = m == HEAD_
        nape = hd & (x * side < -0.02) & (np.modf(np.abs(y * 13 + 20))[0] < 0.45)
        base = np.where(nape[:, None], rgb(c), base)
        cheek = hd & (np.hypot(x - 0.13 * side, y - 1.06) < 0.055) & (np.abs(z) > 0.08)
        base = np.where(cheek[:, None], rgb("#5A4AC8"), base)
        spot = hd & (np.min([np.hypot(x - u * side, y - 0.985) for u in (0.02, 0.21)], 0) < 0.026) & (z > 0)
        base = np.where(spot[:, None], rgb("#1E1A28"), base)
        cere = (m == BEAK) & (y > 1.185)
        base = np.where(cere[:, None], rgb("#5A9AF0") if k % 2 == 0 else rgb("#C89A80"), base)
        base = np.where(((m == EYE_) & (np.hypot(x - 0.135 * side, y - 1.268) < 0.018))[:, None], rgb("#FFFFFF"), base)
        return dict(base=base, gloss=np.where((m == EYE_) | (m == BEAK), 0.6, 0.06))
    return Scene(q, f, [((-1.35, -0.8, -0.5), (1.35, 1.5, 0.5))], SKY_, **{**SUN_, "bright": SUN_["bright"] * (1.0 if DAY else 1.35)})


FINE = 0.9
bs = Shot(shot.at, (0, 0.6, 14), 0, 47 / FINE, 86, 46, wide=124, cell=shot.cell * FINE)
PIC = {}
for k in range(5):
    for s in ("sit", "look") if k < 4 else ("sit", "up", "down"):
        a, b, _ = bs.take(bird(k, s))
        PIC[k, s] = (a, b > 0.5)
sheet = Sheet([(pic, mask), *PIC.values(), *PIC.values()], 90)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else []
light = dict(light="#FFFFFF", body="#E8F2FA", shade="#B8D0E8") if DAY else dict(light="#6A6AB0", body="#4A4E90", shade="#343A78")
clo, cm = puffs(300, 84, 4, light["light"], light["body"], light["shade"], many=3)
cs = Sheet([(clo, cm)], 14)
kit.OWN.update(cs.ink.values())
for k in range(-1, 2):
    layers += cs.cut(cs.rows(clo, cm), 3.0, 0.08, shot.at, (k * 900, -275), moves=[move("x", L, 0, 0)]) if False else []
layers += [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), C * 1.5, 0.08, shot.at, (0, -300))]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.25)
WY_ = -196                                                       # the wire: one long bow
bow = lambda x: WY_ + 16 * (1 - (x / 405) ** 2)
w = 243
rows = [["."] * w for _ in range(11)]
for i in range(w):
    x = (i + 0.5 - w / 2) * C
    rows[min(10, round((bow(x) - WY_) / C))][i] = "k"
kit.OWN.update(["#2E2A3A"])
layers.append(pixels(["".join(v) for v in rows], {"k": "#2E2A3A"}, C, 0.45, shot.at, (0, round(WY_ + 5.5 * C, 1))))
layers.append(pixels(["".join(v) for v in rows], {"k": "#2E2A3A"}, C, 0.40, shot.at, (0, round(WY_ + 5.5 * C + 15, 1)), alpha=0.6))
FOOTY = 0.35 * 47 * C                                            # the feet are here above the floor of its picture
def put(k, s, x, y, more, depth=0.5):
    a, b = PIC[k, s]
    return lone(sheet.rows(a, b), sheet.ink, C * FINE, depth, shot.at, (round(x, 1), round(y + FOOTY, 1)), bs.hold, moves=more)
KEYS = [((0.18, 0.34), (0.60, 0.66)), ((0.30, 0.42), (0.80, 0.92)), ((0.05, 0.16), (0.52, 0.72)), ((0.40, 0.55), (0.88, 0.95))]
for k, x in enumerate((-128, -72, 22, 78)):
    y = bow(x)
    hop = [move("y", 12, (0, 0), (0.30, 0), (0.32, -9), (0.34, 0), (0.36, -6), (0.38, 0), (1, 0), phase=k * 0.27 % 1), move("turn", (6, 8, 4, 6)[k], -2.5, 2.5, -2.5, phase=k * 0.3)]
    (a, b), (c, d) = KEYS[k]
    layers.append(put(k, "sit", x, y, [*hop, move("alpha", 12, (0, 1), (a, 0), (b, 1), (c, 0), (d, 1), (1, 1), ease="step")]))
    layers.append(put(k, "look", x, y, [*hop, move("alpha", 12, (0, 0), (a, 1), (b, 0), (c, 1), (d, 0), (1, 0), ease="step")]))
# the fifth: flies its loops, lands head down, swings, and lets go
HX, HY = 134, bow(134)
def way(t):
    u = min(1, t / 0.56)
    a = 6.28319 * 2 * u
    e = math.sin(math.pi * u) ** 0.6 if 0 < u < 1 else 0
    return (HX - e * (120 + 105 * math.cos(a * 0.5) * 0 + 95 * math.cos(a)), HY - 14 * 0 + e * (18 + 62 * math.sin(a) - 20 * math.cos(2 * a)) * 1.0)
P = [way(i / 60 * 0.56) for i in range(61)]
xs = [(round(0.56 * i / 60, 4), round(p[0] - HX, 2)) for i, p in enumerate(P)]
ys = [(round(0.56 * i / 60, 4), round(p[1] - HY, 2)) for i, p in enumerate(P)]
air = [move("x", L, *xs, (1, 0), ease="line"), move("y", L, *ys, (1, 0), ease="line"), move("turn", L, (0, 0), (0.05, 14), (0.15, -12), (0.28, 14), (0.42, -12), (0.52, 8), (0.56, 0), (1, 0))]
FLAPS = 26                                                       # it beats its wings 26 times on its way, then sits
def flap(i):
    ks = [(round(0.56 * k / (2 * FLAPS), 5), 1 if k % 2 == i else 0) for k in range(2 * FLAPS)]
    return move("alpha", L, *ks, (0.56, 0), (1, 1 if i == 0 else 0), ease="step")
for i, s in enumerate(("up", "down")):
    q_ = put(4, s, HX, HY, [*air, flap(i)], 0.55)
    layers.append(q_)
a, b = PIC[4, "sit"]
rows = [v[::-1] for v in sheet.rows(a, b)[::-1]]
hy = 1 - bs.hold[1]
s = lone(rows, sheet.ink, C * FINE, 0.55, shot.at, (HX, round(HY - FOOTY + 1, 1)), (0.5, hy), moves=[move("alpha", L, (0, 0), (0.56, 1), (1, 1), ease="step"), move("turn", 3, -5, 5, -5), move("x", 3, 5, -5, 5)])
layers.append(s)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
GROUND = ["#3A90DC", "#6AB4EC", "#A8D8F4", "#D8F0F8"] if DAY else ["#10164A", "#22296A", "#4A4A90", "#7A6AB0"]
write(__file__, [*layers, shot.under(low)], GROUND, [0, 0.35, 0.60, 0.80], L, still=5)
