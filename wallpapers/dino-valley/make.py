"""Writes live.json: A green valley of long ago: a long-necked giant, a three-horned friend, a volcano that smokes, and a nest where one egg moves. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.80), (0, 2.8, 13), 0, 40, 216, 92, wide=404)
GRASS, WATER_, FERN, TRUNK, FROND, NEST, EGG, STONE = range(8)
r_ = np.random.RandomState(3)
FERNS = [(-2.55, 2.4, 0.75, 0), (2.9, 1.2, 0.85, 1), (3.2, 2.9, 0.7, 2), (-3.4, 0.4, 0.9, 3), (-2.3, -4.0, 0.8, 4), (2.2, -5.0, 0.8, 5)]
PALMS = [(-3.7, -3.6, 3.6, 0.24), (3.9, -2.6, 3.3, 0.22), (4.8, -5.5, 4.0, 0.24), (-5.2, -6.0, 4.2, 0.24)]
EGGS = [(0.10, 3.35, 0), (0.62, 3.25, 1), (0.36, 3.0, 2)]


def parts(x, y, z):
    lake = np.hypot((x + 0.6) / 3.4, (z + 5.6) / 1.5) + 0.12 * np.sin(x * 2)
    b = 0.13 * chance(np.floor(x * 14), np.floor(z * 9)) * (0.5 + rough(x * 0.8, z * 0.8)) * (lake > 1.1)
    yield (y - b - 0.35 * step(1.0, 1.6, lake) * 0 + 0.22 * step(1.1, 0.95, lake)) * 0.55, GRASS
    yield np.maximum(y + 0.05, lake - 1.12) * 0.7, WATER_
    f = np.full(x.shape, 0.6, F)
    def frond(X, Y, Z, n, s, up, down, turn, wide):
        q = None
        for j in range(n):
            a = j * 6.28319 / n + turn
            A, B = X * math.cos(a) + Z * math.sin(a), -X * math.sin(a) + Z * math.cos(a)
            t = np.clip(A / s, 0, 1)
            y0 = s * (up * t - down * t * t)
            tooth = 0.35 + 0.65 * (np.abs(np.modf(np.abs(A / s * 11 - np.abs(B) / s * 5 + 20))[0] - 0.5) < 0.30)
            w = s * wide * np.sin(np.pi * np.clip(t, 0.03, 0.97)) ** 0.6 * tooth
            e = np.maximum(np.maximum(np.abs(B) - w, np.abs(Y - y0 + 0.30 * np.abs(B)) - 0.024), np.maximum(-A, A - s)) * 0.55
            q = e if q is None else np.minimum(q, e)
        return q
    for u, w, s, k in FERNS:
        i = np.where((np.hypot(x - u, z - w) < 1.4 * s) & (y < 1.7 * s))
        if len(i[0]):
            f[i] = np.minimum(f[i], frond(x[i] - u, y[i], z[i] - w, 9, 1.15 * s, 1.2, 0.95, k, 0.20))
    yield f, FERN
    g, t = np.full(x.shape, 0.9, F), None
    for u, w, h, r in PALMS:
        q = np.hypot(x - u - 0.05 * y * np.sin(u), z - w)
        e = np.maximum(q - r * (1.15 - 0.10 * y) * (1 + 0.10 * np.sin(y * 17)), y - h)
        t = e if t is None else np.minimum(t, e)
        i = np.where((np.hypot(x - u, z - w) < 2.4) & (np.abs(y - h) < 1.9))
        if len(i[0]):
            g[i] = np.minimum(g[i], frond(x[i] - u - 0.05 * h * np.sin(u), y[i] - h + 0.1, z[i] - w, 11, 2.1, 0.75, 1.15, u, 0.15))
    yield t * 0.8, TRUNK
    yield g, FROND
    q, a = np.hypot(x - 0.36, z - 3.2), np.arctan2(z - 3.2, x - 0.36)
    yield (np.hypot(q - 0.62, y - 0.10) - 0.17 - 0.035 * np.sin(a * 23 + y * 25) * np.sin(q * 28 + a * 7)) * 0.7, NEST
    e = np.maximum(q - 0.6, np.abs(y - 0.06) - 0.03)
    yield e, NEST
    yield np.min([ball(x - u, y - 0.30, z - w, 0.19, 0.25 - 0.03 * (y > 0.3) * 0, 0.19) for u, w, k in EGGS if k], 0), EGG
    yield np.min([ball(x - u, y, z - w, s, s * 0.6, s * 0.8) for u, w, s in ((-1.6, 3.8, 0.22), (-3.0, -1.6, 0.5), (3.4, -0.6, 0.4), (2.4, -3.4, 0.35))], 0) + 0.10 * (rough(x * 3, y * 3, z * 3, 3) - 0.5), STONE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A9A42", "#4AA8C8", "#4E9A44", "#8A6A4A", "#5AAE4A", "#A8844E", "#F4E8D0", "#8A8A90")])[m].copy()
    g = m == GRASS
    c = mix(rgb("#3E8038"), rgb("#9AC452"), np.clip(rough(x * 1.2, z * 1.2, 0.0, 4) * 1.7 - 0.35, 0, 1)) * (0.74 + 0.4 * chance(np.floor(x * 14), np.floor(z * 9)))[:, None]
    fl = chance(np.floor(x * 8), np.floor(z * 5.5), 3.0) < 0.035
    c = np.where(fl[:, None], np.stack([rgb("#FFFFFF"), rgb("#F8D040"), rgb("#F08AB0")])[(chance(np.floor(x * 8), np.floor(z * 5.5), 7.0) * 2.99).astype(int)], c)
    lake = np.hypot((x + 0.6) / 3.4, (z + 5.6) / 1.5) + 0.12 * np.sin(x * 2)
    c = np.where((lake < 1.28)[:, None], rgb("#D8C48A"), c)
    base = np.where(g[:, None], c, base)
    w = m == WATER_
    li = rough(x * 1.2, z * 7, 0.0, 2) > 0.60
    base = np.where(w[:, None], np.where(li[:, None], rgb("#A8E0EC"), mix(rgb("#3A98C0"), rgb("#6AC0D0"), rough(x, z * 3, 1.0, 2))), base)
    t = m == TRUNK
    base = np.where(t[:, None], base * np.where(np.modf(np.abs(y * 2.7))[0] < 0.25, 0.70, 1.0)[:, None], base)
    k = (m == FROND) | (m == FERN)
    base = np.where(k[:, None], base * (0.75 + 0.5 * rough(x * 6, y * 6, z * 6, 2))[:, None], base)
    ns = m == NEST
    base = np.where(ns[:, None], base * (0.6 + 0.7 * rough(x * 14, y * 14, z * 14, 2))[:, None], base)
    e = m == EGG
    base = np.where((e & (rough(x * 9 + 3, y * 9, z * 9, 1) > 0.60))[:, None], rgb("#6AB8A8"), base)
    d = np.clip((-z - 3.0) / 13, 0, 0.6)
    base = mix(base, np.broadcast_to(rgb("#A8D0D8" if DAY else "#3A4480"), base.shape), d)
    return dict(base=base, gloss=np.where(w, 0.4, np.where(e, 0.15, 0.03)), thin=np.where(k, 0.4, 0))


def back(o, d):
    x, y, ok = far_away(d)
    r = np.abs(x - 6.5)
    top = 12.6 * np.exp(-(r / 11) ** 1.25) + 0.8 * (rough(x * 0.6, 3.0, 0.0, 4) - 0.5) - 0.6
    top = np.minimum(top, 9.4 + 0.35 * np.sin(x * 2.3))
    a, b = ("#7A7C98", "#9A98AC") if DAY else ("#2E326A", "#3C4080")
    s = rough(x * 1.1 + y * 0.4, y * 0.4, 0.0, 4)
    lava = (np.abs(x - 6.5 - 0.7 * np.sin(y * 0.9)) < 0.28 + 0.05 * (9 - y)) & (y > 2.4)
    c = np.where(lava[:, None], rgb("#F07A3A"), mix(rgb(a), rgb(b), np.clip(s * 1.6 - 0.3, 0, 1)))
    e, f = ("#5E9A5A", "#8ABC78") if DAY else ("#22305E", "#30427A")
    t2 = 1.0 + 6 * (rough(x / 13 + 3, 2.0, 0.0, 5) - 0.36) * 2
    return layer([(far(c), ok & (y < top)), (far(mix(rgb(e), rgb(f), rough(x * 0.6, y * 0.9, 0.0, 4))), ok & (y < t2))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-8, -0.3, -9), (8, 5.4, 6.0))], SKY_, **LIGHT), back)
mask = cover > 0.5
SK, BELLY, EYE_, HORN, FRILL, MOUTH, SHELL_ = range(7)


def giant(k):
    """The one with the long neck: neck and tail sway."""
    t = 6.28319 * k / 6
    a, b = 0.20 * math.sin(t), 0.12 * math.sin(t + 1)
    neck = [(1.25, 1.75, 0), (1.95, 2.55, 0.05), (2.25 + a * 0.4, 3.45, 0.12), (2.55 + a, 4.05 + b, 0.2)]
    tail = [(-1.25, 1.45, 0), (-2.1, 1.05, 0), (-2.8, 0.85 + a * 0.6, 0.1), (-3.5, 1.05 + a * 1.6, 0.2)]
    def q(x, y, z):
        d = ball(x, y - 1.55, z, 1.55, 0.86, 0.78)
        for c, r in ((neck, (0.50, 0.33, 0.25, 0.20)), (tail, (0.45, 0.26, 0.14, 0.05))):
            for i in range(3):
                d = melt(d, stick(x, y, z, c[i], c[i + 1], r[i], r[i + 1]), 0.12)
        h = neck[-1]
        head = melt(ball(x - h[0] - 0.12, y - h[1] - 0.02, z - h[2], 0.30, 0.22, 0.21), ball(x - h[0] - 0.42, y - h[1] + 0.07, z - h[2], 0.24, 0.145, 0.17), 0.06)
        d = melt(d, head, 0.05)
        for u, s in ((0.85, 1), (-0.85, 1), (0.95, -1), (-0.75, -1)):
            d = melt(d, stick(x, y, z, (u, 1.15, s * 0.40), (u + 0.05, 0.12, s * 0.46), 0.36, 0.27), 0.10)
        yield d * 0.85, SK
        yield ball(x - h[0] - 0.20, y - h[1] - 0.09, z - h[2] - 0.185, 0.050), EYE_
        yield np.min([ball(x - u - 0.05 - 0.16 * j, y - 0.10, z - 0.72, 0.075, 0.06, 0.05) for u in (0.85, -0.85) for j in (-1, 0, 1)], 0), HORN
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#5AA88A", "#D8E8B0", "#14141C", "#F0E8D0", "#E88A4A", "#D86A6A", "#F4E8D0")])[m].copy()
        s = m == SK
        low = s & (n[:, 1] < -0.25)
        sp_ = rough(x * 2.4, y * 2.4, z * 2.4, 2)
        c = mix(rgb("#4A9A80"), rgb("#7AC49A"), np.clip(rough(x * 7, y * 7, z * 7, 3) * 1.6 - 0.3, 0, 1))
        c = np.where(((sp_ > 0.60) & (n[:, 1] > 0.0))[:, None], rgb("#2E7A72"), c)
        c = np.where(low[:, None], rgb("#D0E0A8"), c)
        base = np.where(s[:, None], c, base)
        return dict(base=base, gloss=np.where(m == EYE_, 0.6, 0.06))
    return Scene(q, f, [((-3.8, 0, -1.0), (3.5, 4.7, 1.0))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.05})


gs = Shot(shot.at, (0, 2.8, 13), 0, 34, 164, 6, wide=256)
GI = [gs.take(giant(k), None, 3)[:2] for k in range(6)]
GI = [(a, b > 0.45) for a, b in GI]


YAW = 38


def three(k):
    """The one with three horns, eating: its head goes down and up."""
    u = (0, 0.5, 1.0)[k]
    ox, oy = -0.98, 0.92 - 0.36 * u
    def q(x, y, z):
        d = ball(x - 0.25, y - 0.92, z, 1.05, 0.66, 0.56)
        d = melt(d, stick(x, y, z, (1.1, 0.90, 0), (2.0, 0.42, 0), 0.36, 0.05), 0.10)
        for a, s in ((-0.45, 1), (0.85, 1), (-0.35, -1), (0.95, -1)):
            d = melt(d, stick(x, y, z, (a, 0.65, s * 0.30), (a, 0.10, s * 0.33), 0.24, 0.20), 0.08)
        X, z = spin(x - ox, z, YAW)
        X, Y = spin(X, y - oy, 12 - 26 * u)
        head = melt(ball(X, Y, z, 0.46, 0.32, 0.30), stick(X, Y, z, (-0.25, -0.05, 0), (-0.66, -0.16, 0), 0.21, 0.09), 0.06)
        yield melt(d, head, 0.08) * 0.85, SK
        fr = np.hypot((Y - 0.24) / 0.62, z / 0.62)
        ed = 1 + 0.06 * np.cos(np.arctan2(Y - 0.24, z) * 12)
        yield np.maximum((fr - ed) * 0.5, np.abs(X - 0.30 - 0.18 * fr) - 0.05) * 0.7, FRILL
        h = np.min([stick(X, Y, np.abs(z), (-0.12, 0.24, 0.15), (-0.62, 0.62, 0.22), 0.075, 0.012), stick(X, Y, z, (-0.52, 0.04, 0), (-0.72, 0.28, 0), 0.07, 0.012), stick(X, Y, z, (-0.60, -0.12, 0), (-0.74, -0.24, 0), 0.075, 0.03)], 0)
        yield h, HORN
        yield ball(X + 0.18, Y - 0.08, np.abs(z) - 0.27, 0.050), EYE_
    def f(p, n, m):
        x, y, z = p.T
        X, z2 = spin(x - ox, z, YAW)
        X, Y = spin(X, y - oy, 12 - 26 * u)
        base = np.stack([rgb(c) for c in ("#D8884A", "#F0D8A8", "#14141C", "#F4ECD8", "#E8A050", "#D86A6A", "#F4E8D0")])[m].copy()
        s = m == SK
        c = mix(rgb("#C8743A"), rgb("#EAA868"), np.clip(rough(x * 7, y * 7, z * 7, 3) * 1.6 - 0.3, 0, 1))
        c = np.where(((np.modf(np.abs(x * 1.5 + 40 + 0.4 * rough(x * 2, y * 2, z * 2)))[0] < 0.26) & (n[:, 1] > 0.1))[:, None], rgb("#A0522E"), c)
        c = np.where((n[:, 1] < -0.3)[:, None], rgb("#F0D8A8"), c)
        base = np.where(s[:, None], c, base)
        fr = np.hypot((Y - 0.24) / 0.62, z2 / 0.62)
        k_ = m == FRILL
        base = np.where((k_ & (fr > 0.86))[:, None], rgb("#FFF0B8") * 1.5, np.where((k_ & (np.abs(fr - 0.62) < 0.10))[:, None], rgb("#4AA0A8") * 1.5, np.where(k_[:, None], base * 1.5, base)))
        return dict(base=base, gloss=np.where(m == EYE_, 0.6, 0.05))
    return Scene(q, f, [((-1.95, 0, -0.75), (2.1, 1.9, 0.75))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.05})


ts = Shot(shot.at, (-2.0, 2.4, 9), 0, 40, 80, 6, wide=176)
TH = [ts.take(three(k), None, 3)[:2] for k in range(3)]
TH = [(a, b > 0.45) for a, b in TH]


def hatch(k):
    """The third egg: whole; cracked; the top lifted with two eyes below it."""
    up = (0, 0, 0.20, 0.31)[k]
    def q(x, y, z):
        Y = y - 0.26
        e = ball(x, Y, z, 0.20, 0.26, 0.20)
        cut_ = 0.035 + 0.030 * np.abs(np.modf(np.abs(np.arctan2(z, x) * 2.6 + 20))[0] * 2 - 1)
        if k < 2:
            yield e, SHELL_
        else:
            yield np.maximum(np.maximum(e, Y - cut_), -ball(x, Y, z, 0.17, 0.23, 0.17)), SHELL_
            Y2 = Y - up
            yield np.maximum(np.maximum(ball(x, Y2, z, 0.20, 0.26, 0.20), cut_ - Y2), -ball(x, Y2, z, 0.17, 0.23, 0.17)), SHELL_
            yield melt(ball(x, Y - up * 0.62, z, 0.155, 0.17, 0.155), ball(x, Y - up * 0.62 + 0.04, z - 0.13, 0.08, 0.05, 0.06), 0.03), SK
            yield ball(np.abs(x) - 0.070, Y - up * 0.62 - 0.01, z - 0.140, 0.036), EYE_
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#7AD0A0", "#D8E8B0", "#14141C", "#F0E8D0", "#E88A4A", "#D86A6A", "#F4E8D0")])[m].copy()
        s = m == SHELL_
        base = np.where((s & (rough(x * 9 + 7, y * 9, z * 9, 1) > 0.60))[:, None], rgb("#F0A05A"), base)
        if k == 1:
            c = np.abs(y - 0.31 - 0.030 * np.abs(np.modf(np.abs(np.arctan2(z, x) * 2.6 + 20))[0] * 2 - 1)) < 0.014
            base = np.where((s & c)[:, None], rgb("#5A4A44"), base)
        gl = (m == EYE_) & (n[:, 1] > 0.4) & (n[:, 0] < 0.3)
        return dict(base=base, gloss=np.where(m == EYE_, 0.6, 0.12), emit=np.where(gl[:, None], 1.4, 0.0) * np.ones(3))
    return Scene(q, f, [((-0.24, -0.02, -0.24), (0.24, 0.95, 0.24))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.1})


hs = Shot(shot.at, (0, 2.8, 13), 0, 56, 52, 4, wide=28)
HA = [hs.take(hatch(k), None, 4)[:2] for k in range(4)]
HA = [(a, b > 0.45) for a, b in HA]
sheet = Sheet([(pic, mask)], 89)
toys = Sheet([*GI, *TH, *HA], 70)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else []
# smoke from the volcano, far away
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
x, y = shot.spot(-0.55, 0, -2.4)
RW = [toys.rows(*q) for q in GI]
same, rest = common(RW)
cc = round(C * 0.92, 3)
layers += toys.cut(same, cc, 0.40, shot.at, (round(x, 1), round(y, 1)), gs.hold, lap=0)
for q, r in enumerate(rest):
    layers += [dict(l_, moves=[takes_turns(6, 6, q)]) for l_ in toys.cut(r, cc, 0.40, shot.at, (round(x, 1), round(y, 1)), gs.hold, lap=0)]
x, y = shot.spot(1.55, 0, 1.3)
RW = [toys.rows(*q) for q in TH]
same, rest = common(RW)
layers += toys.cut(same, C, 0.45, shot.at, (round(x, 1), round(y, 1)), ts.hold, lap=0)
MEAL = [0, 0, 0, 1, 2, 2, 2, 2, 1, 0, 0, 0]
for q, r in enumerate(rest):
    layers.append(lone(r, toys.ink, C, 0.45, shot.at, (round(x, 1), round(y, 1)), ts.hold, moves=[played(8, MEAL, q)]))
u, w, _ = EGGS[0]
x, y = shot.spot(u, 0.03, w)
PLAY = [0] * 10 + [1] * 8 + [2, 2, 3, 3, 3, 3, 2, 2, 3, 3, 3, 3, 3, 2, 2] + [1] * 5 + [0] * 10
for q, k in enumerate(HA):
    layers.append(lone(toys.rows(*k), toys.ink, round(C * 0.94, 3), 0.50, shot.at, (round(x, 1), round(y, 1)), hs.hold, moves=[move("turn", 24, (0, 0), (0.06, 0), (0.08, -9), (0.10, 9), (0.12, -7), (0.14, 0), (0.24, 0), (0.26, 8), (0.28, -8), (0.30, 6), (0.32, 0), (0.80, 0), (0.83, 5), (0.86, 0), (1, 0)), played(24, PLAY, q)]))
# flyers far away
kit.OWN.add("#4A4A6A" if DAY else "#0C1238")
UPW = ["xx...........xx", ".xxxx.....xxxx.", "...xxxxxxxxx...", "......xxxxxx...", "......xx...xx.."]
DNW = ["......x........", ".....xxx..xxxx.", "..xxxxxxxxxx...", ".xxx.xxxx.xxx..", "xx....x.....xx."]
for i in range(3):
    ph = (0.2 + i * 0.045) % 1
    for q, r in enumerate((UPW, DNW)):
        layers.append(pixels(r, {"x": "#4A4A6A" if DAY else "#0C1238"}, round(C * (1 - 0.12 * i), 3), 0.1, shot.at, (0, -285 + 14 * i), moves=[move("x", 24, -440, 440, phase=ph, ease="line"), move("y", 6, 0, 9, 0, phase=i * 0.3), move("alpha", 1.5, *(((0, 1), (0.6, 0), (1, 1)) if q == 0 else ((0, 0), (0.6, 1), (1, 0))), ease="step", phase=i * 0.3)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=13.0)
