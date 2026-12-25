"""Writes live.json: A panda sits in a bamboo grove and eats; its cub climbs about beside it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]

SKY_ = fade([(0, "#D8F0B8"), (1, "#9AD0A0")]) if DAY else fade([(0, "#2A4A6A"), (1, "#101C40")])
LIGHT = dict(sun=(-0.40, 0.72, 0.58), warm="#FFF6D0" if DAY else "#8AA8F0", bright=1.12 if DAY else 0.60, cool="#88B890" if DAY else "#3A5090", dim=0.72)
shot = Shot((0.5, 0.80), (0, 2.6, 13), 0, 42, 214, 92)
GRASS, CANE, LEAFM, STONE, PATHM = range(5)
r_ = np.random.RandomState(6)
CANES = []
for i in range(260):
    x, z = r_.uniform(-6.5, 6.5), r_.uniform(-11, -1.4)
    if len(CANES) < 46 and all(np.hypot(x - c[0], z - c[1]) > 0.42 for c in CANES) and (abs(x) > 1.2 or z < -4.5):
        CANES.append((x, z, r_.uniform(0.07, 0.12), r_.uniform(-0.05, 0.05), r_.rand()))
CANES += [(-2.75, 1.4, 0.11, 0.03, 0.3), (2.8, 0.9, 0.12, -0.03, 0.8), (3.25, 1.9, 0.10, -0.05, 0.5), (-3.3, 0.4, 0.12, 0.02, 0.6)]
LV = []
for x, z, w, l, s in CANES:
    for k in range(5 if z > -6 else 3):
        y = r_.uniform(1.7, 6.6)
        a = r_.uniform(0, 6.28)
        for j in range(4):
            b = a + r_.uniform(-0.7, 0.7)
            LV.append((x + l * y + 0.30 * math.cos(a), y + 0.12, z + 0.30 * math.sin(a), b, r_.uniform(0.45, 0.8), r_.uniform(-0.9, -0.1)))


def parts(x, y, z):
    b = 0.16 * chance(np.floor(x * 16), np.floor(z * 10)) * (0.5 + rough(x * 0.8, z * 0.8)) * (np.hypot(x / 2.0, (z - 1.2) / 1.6) > 1)
    yield (y - b - 0.10 * rough(x * 0.6, z * 0.6)) * 0.5, GRASS
    d = np.full(x.shape, 0.5, F)
    for u, w, r, l, s in CANES:
        q = np.hypot(x - u - l * y, z - w)
        i = np.where(q < 0.6)
        if len(i[0]):
            k = np.abs(np.modf(np.abs(y[i] / 0.62 + s))[0] - 0.5)
            d[i] = np.minimum(d[i], q[i] - r * (1 + 0.22 * np.exp(-((0.5 - k) / 0.05) ** 2)))
    yield d * 0.9, CANE
    f = np.full(x.shape, 0.5, F)
    for u, v, w, a, s, t in LV:
        i = np.where((np.abs(x - u) < 0.95) & (np.abs(y - v) < 0.95) & (np.abs(z - w) < 0.95))
        if not len(i[0]):
            continue
        X, Y, Z = x[i] - u, y[i] - v, z[i] - w
        A, B = X * math.cos(a) + Z * math.sin(a), -X * math.sin(a) + Z * math.cos(a)
        h = np.clip(A / s, 0.0, 1)
        f[i] = np.minimum(f[i], np.maximum(np.maximum(np.abs(B) - 0.085 * np.sin(np.pi * np.clip(h, 0.03, 0.97)) ** 0.7, np.abs(Y - t * A * 0.7 + 0.25 * A * A) - 0.013), np.maximum(-A, A - s)) * 0.6)
    yield f, LEAFM
    yield np.min([ball(x - u, y, z - w, s, s * 0.6, s * 0.8) for u, w, s in ((-2.0, 3.0, 0.42), (2.1, 3.4, 0.30), (2.55, 3.1, 0.2), (-3.2, -1.0, 0.5))], 0) + 0.10 * (rough(x * 3, y * 3, z * 3, 3) - 0.5), STONE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A9A42", "#7AB04A", "#5AA044", "#8A9088", "#C8B078")])[m].copy()
    g = m == GRASS
    c = mix(rgb("#3E8038"), rgb("#8ABC4E"), np.clip(rough(x * 1.5, z * 1.5, 0.0, 4) * 1.6 - 0.3, 0, 1)) * (0.72 + 0.4 * chance(np.floor(x * 16), np.floor(z * 10)))[:, None]
    lit = chance(np.floor(x * 7), np.floor(z * 5), 6.0) < 0.10
    c = np.where(lit[:, None], mix(rgb("#B89A58"), rgb("#D8C078"), chance(np.floor(x * 7), np.floor(z * 5))), c)
    base = np.where(g[:, None], c, base)
    k = m == CANE
    if k.any():
        q = np.array([[a, b, l, s] for a, b, _, l, s in CANES], F)
        i = np.hypot(x[k][:, None] - q[:, 0] - q[:, 2] * y[k][:, None], z[k][:, None] - q[:, 1]).argmin(1)
        f = np.modf(np.abs(y[k] / 0.62 + q[i, 3]))[0]
        c = np.stack([rgb("#6AA83E"), rgb("#8ABC50"), rgb("#A8BC58")])[(q[i, 3] * 2.99).astype(int)]
        c = np.where((np.abs(f - 0.0) < 0.05)[:, None] | (f > 0.95)[:, None], rgb("#D8DC98"), np.where(((f > 0.05) & (f < 0.12))[:, None], c * 0.70, c))
        base[k] = c * (0.88 + 0.2 * rough(x[k] * 20, y[k] * 2, z[k] * 20, 2))[:, None]
    l = m == LEAFM
    base = np.where(l[:, None], mix(rgb("#3E8A3A"), rgb("#96CC52"), chance(np.floor(x * 5), np.floor(y * 5), np.floor(z * 5))), base)
    s = m == STONE
    base = np.where(s[:, None], np.where((n[:, 1] > 0.6)[:, None], rgb("#6A9A48"), base * (0.8 + 0.4 * rough(x * 7, y * 7, z * 7, 3))[:, None]), base)
    d = np.clip((-z - 2.5) / 10, 0, 0.75)
    base = mix(base, np.broadcast_to(rgb("#C8E8B0" if DAY else "#2A4A78"), base.shape), d)
    return dict(base=base, gloss=np.where(k, 0.15, 0.03), thin=np.where(l, 0.5, 0))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#A8D8A0", "#D0ECB8") if DAY else ("#182C54", "#24406A")
    k = np.abs(np.modf(np.abs(x * 0.33 + 40))[0] - 0.5) < 0.05 + 0.05 * chance(np.floor(x * 0.33 + 40))
    c = mix(rgb(a), rgb(b), np.exp(-(x / 16) ** 2 - ((y - 6) / 14) ** 2))
    return layer([(far(c), ok), (far(c * 0.82), ok & k)])


pic, cover, _ = shot.take(Scene(parts, surface, [((-7, -0.05, -11.8), (7, 7.4, 7.4))], SKY_, **LIGHT), back)
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 3, 74, "#8AC094" if DAY else "#14244A")
# ---- the panda; its arm goes from the lap to the mouth, its jaw works
WHITE, BLACK, NOSE, EYE, BAMB, LF, TONG = range(7)


def panda(up, bite, s_=1.0, look=0.0):
    hand = (0.30 + 0.0 * up, 0.62 + 0.86 * up, 0.86 + 0.06 * up)
    el = (0.78 - 0.02 * up, 0.72 + 0.22 * up, 0.42)
    def q(x, y, z):
        yield melt(ball(x, y - 0.78, z, 0.80, 0.80, 0.64), ball(x, y - 0.45, z - 0.10, 0.82, 0.50, 0.66), 0.10) + 0.03 * (rough(x * 9, y * 9, z * 9, 2) - 0.5), WHITE
        X, Z = spin(x, z - 0.12, look)
        Y = y - 1.92
        head = melt(ball(X, Y, Z, 0.66, 0.56, 0.52), ball(X, Y + 0.16, Z - 0.38, 0.27, 0.20 + 0.02 * bite, 0.22), 0.10)
        cheeks = ball(np.abs(X) - 0.36, Y + 0.16, Z - 0.14, 0.32, 0.30, 0.34)
        yield melt(head, cheeks, 0.10) + 0.025 * (rough(X * 9, Y * 9, Z * 9, 2) - 0.5), WHITE
        ears = np.maximum(ball(np.abs(X) - 0.50, Y - 0.46, Z + 0.06, 0.20, 0.21, 0.13), -ball(np.abs(X) - 0.50, Y - 0.46, Z - 0.10, 0.10, 0.11, 0.08))
        A, B = spin(np.abs(X) - 0.26, Y - 0.02, 38)
        patch = ball(A, B, Z - 0.42, 0.125, 0.185, 0.115)
        shoulder = np.maximum(ball(x, y - 1.32, z - 0.02, 0.72, 0.30, 0.56), 0.06 - np.abs(y - 1.32) * 0 - 0.4)
        yield np.min([ears, patch, shoulder], 0), BLACK
        yield ball(np.abs(X) - 0.235, Y - 0.05, Z - 0.525, 0.052), EYE
        yield ball(X, Y + 0.06, Z - 0.60, 0.095, 0.062, 0.05), NOSE
        yield ball(X, Y + 0.245 + 0.03 * bite, Z - 0.545, 0.10, 0.018 + 0.05 * bite, 0.05), TONG
        # legs stretched forward, soles to us
        a = np.abs(x)
        legs = np.minimum(stick(a, y, z, (0.46, 0.34, 0.20), (0.74, 0.27, 0.92), 0.30, 0.25), ball(a - 0.76, y - 0.32, z - 1.02, 0.25, 0.29, 0.14))
        left = melt(stick(x, y, z, (-0.60, 1.24, 0.08), (-0.80, 0.72, 0.48), 0.24, 0.20), stick(x, y, z, (-0.80, 0.72, 0.48), (-0.28, 0.62, 0.84), 0.20, 0.17), 0.05)
        right = melt(stick(x, y, z, (0.60, 1.24, 0.08), el, 0.24, 0.20), stick(x, y, z, el, hand, 0.20, 0.17), 0.05)
        yield np.min([legs, left, right], 0) + 0.02 * (rough(x * 9, y * 9, z * 9, 2) - 0.5), BLACK
        # the cane it holds
        h = np.array(hand)
        t = 0.30 + 0.5 * up
        p1, p2 = h + np.array([0.42, 0.10 + 0.05 * up, 0.10]) * 1.1, h - np.array([0.55, -0.04 * up + 0.10, -0.10]) * (1 - 0.45 * up)
        yield stick(x, y, z, tuple(p1), tuple(p2), 0.050), BAMB
        lv = None
        for k, (u, v) in enumerate(((0.35, 0.5), (0.50, -0.2), (0.62, 0.25), (0.44, -0.6))):
            b = h + np.array([u, 0.10 + 0.1 * k, 0.1])
            e = stick(x, y, z, tuple(b), tuple(b + np.array([0.34, v * 0.5, 0.05])), 0.052, 0.008)
            lv = e if lv is None else np.minimum(lv, e)
        yield lv, LF
        yield np.min([stick(x, y, z, (1.05 + 0.05 * k, 0.06, 0.3 + 0.2 * k), (1.75 - 0.1 * k, 0.09 + 0.04 * k, 0.5 + 0.16 * k), 0.05) for k in range(4)], 0), BAMB
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#FFF8EC", "#2C2A36", "#1A1820", "#0C0A12", "#8AB848", "#5AA840", "#D8808A")])[m].copy()
        w = m == WHITE
        v = rough(x * 16, y * 7, z * 16, 3)
        base = np.where(w[:, None], base * (0.88 + 0.18 * v)[:, None], base)
        band = w & (y < 1.40) & (y > 1.12 + 0.05 * np.sin(x * 9))
        base = np.where((band & (np.abs(x) > 0.0))[:, None], rgb("#2C2A36"), base)
        b = m == BLACK
        base = np.where(b[:, None], base * (0.8 + 0.6 * v)[:, None], base)
        sole = b & (z > 1.06) & (np.abs(np.abs(x) - 0.76) < 0.3) & (y < 0.7)
        pad = sole & ((np.hypot(np.abs(x) - 0.76, y - 0.26) < 0.115) | (np.min([np.hypot(np.abs(x) - 0.76 - u, y - v_) for u, v_ in ((-0.13, 0.42), (-0.045, 0.485), (0.05, 0.485), (0.135, 0.42))], 0) < 0.042))
        base = np.where(pad[:, None], rgb("#8A7A84"), base)
        c = m == BAMB
        base = np.where((c & (np.modf(np.abs(x * 3.6 + 40))[0] < 0.10))[:, None], rgb("#D8DC98"), base)
        glint = (m == EYE) & (n[:, 1] > 0.45) & (n[:, 0] < 0.2)
        return dict(base=base, gloss=np.where((m == EYE) | (m == NOSE), 0.6, 0.03), emit=np.where(glint[:, None], 1.5, 0.0) * np.ones(3))
    return Scene(q, f, [((-1.35, -0.05, -0.7), (1.9, 2.75, 1.35))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.08})


ps = Shot(shot.at, (0, 2.6, 13), 0, 42, 124, 14, wide=160)
POSE = [(0.0, 0, 0), (0.5, 0, 0), (1.0, 0, 0), (1.0, 1, 0)]
PA = [ps.take(panda(u, b, look=l), None, 3)[:2] for u, b, l in POSE]
PA = [(a, b > 0.45) for a, b in PA]


def cub(k):
    """The cub from behind and the side, on all fours: it shuffles."""
    t = 6.28319 * k / 4
    def q(x, y, z):
        yield ball(x + 0.05, y - 0.42, z, 0.46, 0.33, 0.32) + 0.03 * (rough(x * 12, y * 12, z * 12, 2) - 0.5), WHITE
        yield melt(ball(x - 0.52, y - 0.60 - 0.03 * math.sin(t), z - 0.06, 0.29, 0.27, 0.27), ball(x - 0.72, y - 0.52 - 0.03 * math.sin(t), z - 0.14, 0.14, 0.11, 0.13), 0.06), WHITE
        Y = y - 0.03 * math.sin(t)
        yield np.min([ball(x - 0.42, Y - 0.86, z - 0.24, 0.10), ball(x - 0.44, Y - 0.86, z + 0.16, 0.10), ball(x - 0.655, Y - 0.63, z - 0.25, 0.07, 0.09, 0.06)], 0), BLACK
        yield ball(x - 0.69, Y - 0.64, z - 0.29, 0.030), EYE
        yield ball(x - 0.85, Y - 0.545, z - 0.16, 0.045, 0.035, 0.05), NOSE
        d = np.maximum(ball(x - 0.22, y - 0.45, z, 0.17, 0.36, 0.34), -9)
        for s in (-1, 1):
            a, b = 0.12 * math.sin(t + (0 if s > 0 else 3.14)), 0.12 * math.sin(t + (3.14 if s > 0 else 0))
            d = np.minimum(d, stick(x, y, z, (0.24, 0.36, s * 0.17), (0.28 + a, 0.09 + 0.05 * max(0, math.cos(t + (0 if s > 0 else 3.14))), s * 0.20), 0.13, 0.11))
            d = np.minimum(d, stick(x, y, z, (-0.28, 0.32, s * 0.17), (-0.28 + b, 0.09 + 0.05 * max(0, math.cos(t + (3.14 if s > 0 else 0))), s * 0.20), 0.14, 0.11))
        yield d, BLACK
        yield ball(x + 0.50, y - 0.48, z, 0.075), WHITE
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#FFF8EC", "#2C2A36", "#1A1820", "#0C0A12", "#8AB848", "#5AA840", "#D8808A")])[m] * (0.86 + 0.2 * rough(x * 18, y * 18, z * 18, 2))[:, None]
        return dict(base=base, gloss=np.where(m == EYE, 0.6, 0.03))
    return Scene(q, f, [((-0.65, -0.05, -0.45), (0.98, 1.05, 0.5))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.08})


cs = Shot(shot.at, (0, 2.6, 13), 0, 46, 52, 8, wide=84)
CU = [cs.take(cub(k), None, 3)[:2] for k in range(4)]
CU = [(a, b > 0.45) for a, b in CU]
sheet = Sheet([(pic, mask)], 88, (wall_,))
toys = Sheet([*PA, *CU], 60)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
kit.OWN.add("#24482A" if DAY else "#0C1830")
def shade_(w, h):
    return ["".join("x" if ((i - w / 2 + .5) / (w / 2)) ** 2 + ((j - h / 2 + .5) / (h / 2)) ** 2 < 1 else "." for i in range(w)) for j in range(h)]
DK = {"x": "#24482A" if DAY else "#0C1830"}
px, py = shot.spot(-0.35, 0.0, 1.0)
layers.append(pixels(shade_(120, 24), DK, C, 0.31, shot.at, (round(px + 10, 1), round(py + 2, 1)), alpha=0.45))
RW = [toys.rows(*q) for q in PA]
same, rest = common(RW)
MEAL = [0, 0, 1, 2, 3, 2, 3, 2, 3, 2, 3, 2, 1, 0, 0, 0, 0, 0, 1, 2, 3, 2, 3, 2, 3, 2, 2, 1, 0, 0, 0, 0]
layers += toys.cut(same, C, 0.42, shot.at, (round(px, 1), round(py, 1)), ps.hold, lap=0)
for q, r in enumerate(rest):
    layers.append(lone(r, toys.ink, C, 0.42, shot.at, (round(px, 1), round(py, 1)), ps.hold, moves=[played(12, MEAL, q)]))
# the cub comes along in front, stops, tumbles once and goes on
cx, cy = shot.spot(0.0, 0.0, 3.4)
go = [move("x", 24, (0, -520), (0.22, -40), (0.30, 26), (0.52, 70), (0.60, 84), (0.86, 520), (1, 520), ease="line"), move("y", 0.5, 0, -1.5, 0)]
roll = move("turn", 24, (0, 0), (0.34, 0), (0.44, 360), (1, 360))
layers.append(pixels(shade_(56, 10), DK, C, 0.43, shot.at, (0, round(cy, 1)), alpha=0.45, moves=[go[0]]))
WALK = [(i % 4 if (i / 96 < 0.30 or i / 96 > 0.60) else 0) for i in range(96)]
for q, k in enumerate(CU):
    layers.append(lone(toys.rows(*k), toys.ink, C, 0.44, shot.at, (0, round(cy - 34, 1)), (0.46, 0.55), moves=[*go, roll, played(24, WALK, q)]))
# leaves that come down slowly
kit.OWN.update(["#A8C858", "#6A9A3A"] if DAY else ["#4A6A7A", "#34506A"])
for i in range(7):
    t = (i * 0.618) % 1
    layers.append(pixels(["..aa..", "aaaabb", "..bb.."], dict(zip("ab", ("#A8C858", "#6A9A3A") if DAY else ("#4A6A7A", "#34506A"))), C, 0.6, shot.at, (round(-150 + 300 * ((i * 0.382 + 0.1) % 1), 1), -180), moves=[move("x", 12, 0, 22, -4, 18, phase=t), move("y", 12, 0, 80, 150, 225, phase=t), move("turn", 12, 0, 120, 60, 200, phase=t), move("alpha", 12, (0, 0), (0.08, 1), (0.9, 1), (1, 0), phase=t)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=2.5)
