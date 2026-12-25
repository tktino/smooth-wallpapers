"""Writes live.json: An open car drives along the sea into the evening: the road, the wall and the palms pass by. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#FFC890"), (0.35, "#F89A8A"), (1, "#5A70B8")]) if DAY else fade([(0, "#4A4A98"), (1, "#101848")])
LIGHT = dict(sun=(-0.62, 0.42, 0.62), warm="#FFE0B0" if DAY else "#A8B4FF", bright=1.15 if DAY else 0.72, cool="#A898D8" if DAY else "#4A50A8", dim=0.72)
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

shot = Shot((0.5, 0.78), (0, 2.6, 14), 0, 40, 214, 100, wide=432)
PER = 432 / 40                                                   # metres after which the belts repeat
SEA_Y = 0.0


def far_back(o, d):
    """The bay: sun on the water, headlands, an island with a small lighthouse."""
    x, y, ok = far_away(d)
    sea = y < 0
    A = ("#3A78A8", "#F0A878", "#FFE8B8") if DAY else ("#1A2868", "#3A4A98", "#A8B8F0")
    k = np.exp(-((x + 6) / (3.0 + np.clip(-y, 0, 40) * 0.35)) ** 2)
    c = mix(rgb(A[0]), rgb(A[1]), np.clip(1 + y / 14, 0, 1) * 0.75)
    w = rough(x * 0.35, y * 5.0 / np.sqrt(np.clip(-y, 0.3, 40)), 0.0, 3)
    c = np.where((w > 0.60)[:, None], c * 1.22, c)
    c = np.where(((w > 0.47) & (chance(np.floor(x * 2.2), np.floor(y * 3.5)) < k * 0.9))[:, None], rgb(A[2]), c)
    h1 = 5.4 * np.clip(rough(x / 9 + 2, 1.0, 0.0, 5) - 0.18, 0, 1) * step(4, 17, x) * 2
    h2 = 6.5 * np.clip(rough(x / 7 + 8, 4.0, 0.0, 5) - 0.15, 0, 1) * step(-11, -22, x) * 2
    B = ("#8A6A98", "#B08898", "#5A5A88") if DAY else ("#2A3070", "#363E82", "#20285E")
    r = rough(x * 0.9, y * 0.9, 0.0, 4)
    sun_ = np.hypot(x + 6, y - 4.2) < 3.3
    lt = ((np.abs(x - 11.2) < 0.32) & (y < 6.3) & (y > 2)) | ((np.abs(x - 11.2) < 0.5) & (np.abs(y - 6.4) < 0.45))
    return layer([(far(np.broadcast_to(rgb("#FFF0B8" if DAY else "#F4F0FF") * 1.7, c.shape)), ok & sun_), (far(np.broadcast_to(rgb("#F8E8E0" if DAY else "#8A90C8"), c.shape)), ok & lt), (far(c), ok & sea), (far(mix(rgb(B[0]), rgb(B[1]), r)), ok & (y < h1) & (y >= -0.1)), (far(mix(rgb(B[2]), rgb(B[0]), r)), ok & (y < h2) & (y >= -0.1))])


def nothing(x, y, z):
    yield y + 50, 0


nope = Scene(nothing, lambda p, n, m: dict(base=np.zeros((len(p), 3), F)), [((-1, -60, -1), (1, -59, 1))], SKY_, **LIGHT)
back_, bm, _ = shot.take(nope, far_back)
bm = bm > 0.5
bm[218:] = False                                                 # the rest is behind the road
# ---- one belt: the wall, the road and what grows beside it, all repeating after PER metres; seen from straight ahead
ROAD, WALLM, CAPM, GRASS, AGAVE = range(5)
WZ, S_ = -2.3, 40


def wrap(x):
    return (x + PER * 50 + PER / 2) % PER - PER / 2


PIX = []


def belt():
    """The belt pixel by pixel, without perspective, so that its ends fit together exactly."""
    W, H, k = 216, 128, 3
    yy, xx = (np.mgrid[0:H * k, 0:W * k].astype(F) + 0.5) / k
    t = xx / W * 6.28319
    c = np.zeros((*xx.shape, 3), F)
    on = np.zeros(xx.shape, bool)
    ring_n = lambda f, v, s: rough(np.cos(t) * f + 9, np.sin(t) * f + 9, v / s, 4)   # noise that meets itself
    light = V(1.10, 0.98, 0.90) if DAY else V(0.36, 0.40, 0.70)
    # wall of stones, rows 22..58
    top = 22
    row = np.floor((yy - top - 6) / 8)
    u = xx / 18 + 0.5 * (row % 2) + 0.0
    st = np.floor(u) % 12
    edge_ = (np.abs(np.modf(u)[0] - 0.0) < 0.07) | (np.abs(np.modf((yy - top - 6) / 8 + 20)[0]) < 0.14)
    s = mix(rgb("#C8A888"), rgb("#E8D0B0"), chance(st, row)) * (0.80 + 0.35 * ring_n(13, yy, 5.0))[..., None]
    s = np.where(edge_[..., None], s * 0.62, s)
    w = (yy >= top + 5) & (yy < 60)
    c[w], on[w] = s[w], True
    cap = (yy >= top) & (yy < top + 6)
    cc = rgb("#F4E0C4") * (0.90 + 0.15 * ring_n(15, yy, 4.0))[..., None] * np.where(np.modf(xx / 36)[0] < 0.03, 0.7, 1.0)[..., None]
    cc = np.where((yy > top + 4.4)[..., None], cc * 0.72, cc)
    c[cap], on[cap] = cc[cap], True
    # curb and strip of grass, rows 58..68
    g = (yy >= 58 + 1.5 * np.sin(t) * 0) & (yy < 68)
    gg = mix(rgb("#6A9A48"), rgb("#A8BC58"), ring_n(10, yy, 3.0)) * (0.75 + 0.4 * chance(np.floor(xx), np.floor(yy / 2)))[..., None]
    c[g], on[g] = gg[g], True
    # tufts and flowers in front of the wall
    for i in range(23):
        x0 = (i * 0.618 % 1) * W
        h = 5 + 9 * (i * 0.382 % 1)
        dx = (xx - x0 + W / 2) % W - W / 2
        a = np.abs(np.modf(np.abs(dx * 0.45 + 20.5))[0] - 0.5) * 2
        tf = (np.abs(dx) < 5) & (yy < 64) & (yy > 64 - h * (1 - (dx / 5.5) ** 2) * (0.6 + 0.5 * a))
        c[tf], on[tf] = (rgb("#4E8A3E") * (0.7 + 0.5 * a[tf])[:, None]), True
        if i % 3 == 0:
            for q in range(4):
                fx, fy = dx - (q - 1.5) * 2.4, yy - (64 - h * 0.8 + 1.5 * (q % 2))
                fl = np.hypot(fx, fy) < 1.3
                c[fl], on[fl] = rgb(("#F05A8A", "#F8C040", "#FFFFFF")[i // 3 % 3]), True
    cu = (yy >= 68) & (yy < 73)
    k_ = rgb("#E8DCCC") * np.where(np.modf(xx / 24)[0] < 0.04, 0.65, 1.0)[..., None] * np.where(yy > 70.5, 0.72, 1.0)[..., None]
    c[cu], on[cu] = k_[cu], True
    # the road, with a line in the middle and tar in its cracks
    r = yy >= 73
    a = rgb("#7A7684") * (0.88 + 0.12 * chance(np.floor(xx * 1.0), np.floor(yy)) + 0.10 * ring_n(7, yy, 9.0))[..., None]
    crack = np.abs(ring_n(2.5, yy, 30.0) - 0.5) < 0.006
    a = np.where(crack[..., None], a * 0.72, a)
    ln = (np.abs(yy - 98) < 1.8) & (np.modf(xx / 72)[0] < 0.55)
    a = np.where((ln | (np.abs(yy - 76.5) < 0.9))[..., None], rgb("#F8EFD8") * 0.97, a)
    a = a * np.clip(0.86 + (yy - 73) / 250, 0, 1.1)[..., None]
    c[r], on[r] = a[r], True
    c = c * light
    m = on.reshape(H, k, W, k).mean((1, 3))
    q = (c * on[..., None]).reshape(H, k, W, k, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]
    return np.clip(q, 0, 1) ** (1 / 2.2), m > 0.5


bp, bo = belt()


# ---- palms that pass by, and the car
def palm(x, y, z):
    bend = 0.55 * (y / 5) ** 2
    q = np.hypot(x - bend, z)
    yield np.maximum(q - 0.17 * (1.25 - 0.09 * y) * (1 + 0.10 * np.sin(y * 19)) - 0.16 * np.exp(-y * 3), y - 5) * 0.8, 0
    X, Y, Z = x - 0.55, y - 5.0, z
    f = None
    for j in range(13):
        a = j * 2.4
        A, B = X * math.cos(a) + Z * math.sin(a), -X * math.sin(a) + Z * math.cos(a)
        s = 2.05 - 0.25 * (j % 3)
        t = np.clip(A / s, 0, 1)
        up = (0.95, 0.60, 0.25)[j % 3]
        y0 = s * (up * t - (up + 0.42) * t * t)
        tooth = 0.30 + 0.70 * (np.abs(np.modf(np.abs(A * 7 - np.abs(B) * 5 + 20))[0] - 0.5) < 0.32)
        w = 0.36 * np.sin(np.pi * np.clip(t, 0.04, 0.97)) ** 0.6 * tooth
        e = np.maximum(np.maximum(np.abs(B) - w, np.abs(Y - y0 + 0.55 * np.abs(B)) - 0.028), np.maximum(-A, A - s)) * 0.5
        f = e if f is None else np.minimum(f, e)
    yield f, 1
    yield np.min([ball(X - 0.16 * math.cos(k * 2.1), Y + 0.14, Z - 0.16 * math.sin(k * 2.1), 0.115) for k in range(3)], 0), 2


def palmcolor(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A88864", "#5AA84A", "#8A5A34")])[m] * (0.75 + 0.45 * rough(x * 7, y * 7, z * 7, 2))[:, None]
    base = np.where(((m == 0) & (np.modf(np.abs(y * 3))[0] < 0.25))[:, None], base * 0.68, base)
    return dict(base=base, gloss=np.full(len(x), 0.05), thin=np.where(m == 1, 0.4, 0))


pp = Shot(shot.at, (0, 2.6, 24), 0, 32, 186, 3, wide=150)
PA = pp.take(Scene(palm, palmcolor, [((-2.2, 0, -2.2), (2.9, 5.9, 2.2))], SKY_, **LIGHT), None, 3)[:2]
PA = (PA[0], PA[1] > 0.45)
BODY, CHROME, GLASS, SEAT, SKIN, HAIR, SHIRT, BLACK, LAMPM, SCARF = range(10)
WX, WY, WR = 1.32, 0.36, 0.35


def car(k):
    """An open two-seater that no factory ever built; k moves hair and scarf."""
    t = 6.28319 * k / 3
    def q(x, y, z):
        a = np.abs(z)
        top = np.interp(x, [-2.12, -2.0, -1.6, -0.8, -0.72, 0.72, 0.80, 1.5, 1.95, 2.14], [0.62, 0.80, 0.90, 0.93, 0.86, 0.86, 0.92, 0.86, 0.74, 0.56])
        bot = 0.26 + 0.10 * np.clip(np.abs(x) - 1.7, 0, 1)
        side = 0.80 - 0.10 * np.clip(np.abs(x) - 1.2, 0, 2) ** 1.6 - 0.09 * np.clip(y - 0.55, 0, 1)
        d = np.maximum(np.maximum(y - top, bot - y) * 0.85, a - side)
        d = np.maximum(d, np.abs(x) - 2.12) - 0.05
        for s in (-1, 1):                                        # round wings over the wheels
            d = melt(d, np.maximum(np.maximum(np.hypot(x - s * WX, y - WY - 0.02) - 0.52, a - 0.84), 0.62 - a), 0.05)
        d = np.maximum(d, -np.maximum(box(x + 0.05, y - 0.95, z, 0.70, 0.40, 0.58, 0.06), -9))
        for s in (-1, 1):
            d = np.maximum(d, -np.maximum(np.hypot(x - s * WX, y - WY) - 0.425, 0.42 - a))
        yield d * 0.8, BODY
        c = [np.maximum(np.maximum(np.abs(y - 0.40) - 0.055, np.abs(np.abs(x) - 2.16) - 0.06), a - 0.72), np.maximum(np.maximum(np.abs(y - 0.63) - 0.018, a - 0.845), np.maximum(np.abs(x) - 1.95, 0.70 - a)), stick(x, y, a, (0.70, 0.92, 0.62), (0.44, 1.32, 0.56), 0.022), stick(x, y, z, (0.44, 1.32, -0.56), (0.44, 1.32, 0.56), 0.022), np.maximum(np.abs(np.hypot(x - 2.06, y - 0.66) - 0.0) - 0.13, np.abs(a - 0.56) - 0.13), stick(x, y, a, (0.60, 0.98, 0.80), (0.56, 1.04, 0.92), 0.030)]
        yield np.min(c, 0), CHROME
        yield ball(x - 2.13, y - 0.66, a - 0.56, 0.09, 0.105, 0.105), LAMPM
        yield np.maximum(np.abs((x - 0.57) * 0.84 + (y - 1.12) * 0.54) - 0.008, np.maximum(np.maximum(a - 0.57, 0.92 - y), y - 1.31)), GLASS
        yield np.min([box(x + 0.46, y - 0.92, a - 0.29, 0.11, 0.30, 0.23, 0.07), box(x + 0.10, y - 0.66, a - 0.29, 0.34, 0.10, 0.23, 0.05)], 0), SEAT
        yield np.maximum(np.maximum(np.abs(x) - 1.9, np.abs(y - 0.40) - 0.10), a - 0.62), BLACK
        for s, h in ((0.29, 0.0), (-0.29, 0.03)):
            Z = z - s
            yield melt(ball(x + 0.26, y - 0.98 - h, Z, 0.16, 0.26, 0.20), stick(x, y, Z, (-0.24, 1.10 + h, 0.12), (0.10, 0.94 + h, 0.16), 0.070, 0.055), 0.04), SHIRT
            yield np.minimum(ball(x + 0.18, y - 1.39 - h, Z, 0.115, 0.135, 0.11), stick(x, y, Z, (0.10, 0.94 + h, 0.16), (0.40, 1.04, 0.10), 0.048, 0.042)), SKIN
            if s > 0:
                yield np.maximum(ball(x + 0.20, y - 1.44 - h, Z, 0.135, 0.125, 0.135), 0.30 * (x + 0.20) - (y - 1.40 - h)), HAIR
            else:
                w = 0.05 * math.sin(t)
                yield np.minimum(np.maximum(ball(x + 0.21, y - 1.43 - h, Z, 0.14, 0.13, 0.135), 0.4 * (x + 0.20) - (y - 1.38 - h)), stick(x, y, Z, (-0.28, 1.42 + h, 0), (-0.72, 1.40 + w, 0.02), 0.085, 0.02)), HAIR
                yield np.minimum(np.hypot(np.hypot(x + 0.22, Z) - 0.085, y - 1.235 - h) - 0.040, np.maximum(np.maximum(np.abs(y - 1.24 - 0.08 * np.sin((x + 0.3) * 8 - t) * np.clip(-x - 0.3, 0, 1) * 1.4) - 0.045, np.abs(Z - 0.05) - 0.014), np.maximum(x + 0.26, -1.05 - x))), SCARF
        yield np.hypot(np.hypot((x - 0.42) * 0.8 + (y - 1.02) * 0.6, z - 0.29) - 0.0, 0) + 9, BLACK
        yield np.maximum(np.abs(np.hypot((y - 1.02) - (x - 0.40) * 0.3, z - 0.29) - 0.15) - 0.018, np.abs(x - 0.40 + (y - 1.02) * 0.3) - 0.02), BLACK
        yield np.min([ball(x + 0.055 + 0.0, y - 1.405, np.abs(z - 0.29) - 0.05, 0.035, 0.034, 0.045), ball(x + 0.055, y - 1.435, np.abs(z + 0.29) - 0.05, 0.035, 0.034, 0.045)], 0), BLACK
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#3AB8B0", "#F0F0F4", "#BFE4EC", "#F4E4CC", "#E8B48C", "#6A3A28", "#FFFFFF", "#24222C", "#FFF4D0", "#F8D048")])[m].copy()
        b = m == BODY
        c = np.where((y < 0.60)[:, None], rgb("#FFF4E4"), rgb("#E8584A"))
        seam = ((np.abs(x - 0.74) < 0.012) | (np.abs(x + 0.74) < 0.012)) & (np.abs(z) > 0.7) & (y > 0.3) & (y < 0.88)
        c = np.where(seam[:, None], c * 0.55, c)
        base = np.where(b[:, None], c, base)
        s = m == SHIRT
        base = np.where((s & (z < 0))[:, None], rgb("#5AA8E8"), base)
        base = np.where((s & (z > 0) & (np.modf(np.abs(y * 14))[0] < 0.4))[:, None], rgb("#3A5AA8"), base)
        base = np.where(((m == SKIN) & (z < 0))[:, None], rgb("#8A5A3E"), base)
        base = np.where(((m == HAIR) & (z < 0))[:, None], rgb("#2A1A1E"), base)
        base = np.where(((m == SEAT) & (np.modf(np.abs(y * 9))[0] < 0.12))[:, None], base * 0.8, base)
        return dict(base=base, gloss=np.where(b | (m == CHROME), 0.45, np.where(m == GLASS, 0.6, 0.06)), emit=np.where((m == LAMPM)[:, None], rgb("#FFF0B8") * (0.0 if DAY else 2.0), 0.0))
    return Scene(q, f, [((-2.3, 0.2, -1.0), (2.3, 1.7, 1.0))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.12})


cs = Shot(shot.at, (0.6, 2.4, 14), 0, 44, 78, 6, wide=216)
CA = [cs.take(car(k), None, 3)[:2] for k in range(3)]
CA = [(a, b > 0.45) for a, b in CA]
def wheel():
    r = WR * 44
    w = 2 * round(r) + 4
    yy, xx = (np.mgrid[0:w * 4, 0:w * 4].astype(F) + 0.5) / 4 - w / 2
    q, a = np.hypot(xx, yy), np.arctan2(yy, xx) / 6.28319
    c = np.broadcast_to(rgb("#24242C"), (*q.shape, 3)).copy()
    c[q < r * 0.80] = rgb("#FFF8EC")
    c[q < r * 0.66] = rgb("#A8ACB8")
    sp_ = np.abs(np.modf(np.abs(a * 9 + 18))[0] - 0.5) < 0.22
    c[(q < r * 0.60) & sp_] = rgb("#F0F2F8")
    c[(q < r * 0.60) & ~sp_] = rgb("#5A5E6E")
    c[q < r * 0.24] = rgb("#E8584A")
    on = q < r
    c = c * (V(1.0, 0.94, 0.88) if DAY else V(0.40, 0.44, 0.74))
    m = on.reshape(w, 4, w, 4).mean((1, 3))
    return np.clip((c * on[..., None]).reshape(w, 4, w, 4, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None], 0, 1) ** (1 / 2.2), m > 0.45


WL = wheel()
sheet = Sheet([(back_, bm)], 60)
road = Sheet([(bp, bo)], 70)
toys = Sheet([PA, *CA, WL], 80)
kit.OWN.update([*sheet.ink.values(), *road.ink.values(), *toys.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else []
layers += shot.cut(sheet, sheet.rows(back_, bm), 0.1)
# palms behind the wall: they pass more slowly than the road
x0, y0 = shot.spot(0, 0.0, -2.9)
for i in range(3):
    layers.append(lone(toys.rows(*PA), toys.ink, C, 0.25, shot.at, (0, round(y0 + 6, 1)), pp.hold, moves=[move("x", 12, 540, -540, phase=i / 3 + 0.12, ease="line")]))
rows = road.rows(bp, bo)
W = round(216 * C, 3)
top = -62 * C                                                    # where row 0 of the belt lies
layers += [dict(l_, moves=[move("x", 3, 0, -W, ease="line")]) for l_ in [road.tile(rows, C, 0.30, shot.at, (0, round(top, 3)), (0.5, 0))[0]]]
x, y = shot.spot(0.05, 0.0, 1.6)
y = 34
bob = [move("y", 1.5, 0, -1.4, 0), move("x", 24, -5, 7, -5)]
kit.OWN.add("#3A3646" if DAY else "#0E1236")
sh = ["".join("x" if ((i - 95.5) / 96) ** 2 + ((j - 5.5) / 6) ** 2 < 1 else "." for i in range(180)) for j in range(12)]
layers.append(pixels(sh, {"x": "#3A3646" if DAY else "#0E1236"}, C, 0.4, shot.at, (round(x, 1), y), alpha=0.55, moves=[bob[1]]))
RW = [toys.rows(*q) for q in CA]
same, rest = common(RW)
layers += [dict(l_, moves=bob) for l_ in toys.cut(same, C, 0.45, shot.at, (round(x, 1), y), cs.hold, lap=0)]
for q, r in enumerate(rest):
    layers.append(lone(r, toys.ink, C, 0.45, shot.at, (round(x, 1), y), cs.hold, moves=[*bob, takes_turns(0.75, 3, q)]))
for s in (-1, 1):
    layers.append(lone(toys.rows(*WL), toys.ink, C, 0.46, shot.at, (round(x + (s * WX) * 44 * C, 1), round(y - WY * 44 * C - 2, 1)), (0.5, 0.5), moves=[bob[1], move("turn", 1, 0, 360, ease="line")]))
if not DAY:
    layers += halo(shot.at, [(x + 2.6 * 44 * C, y - 45, 70)], "#FFE8A8", 0.45, every=6, depth=0.46, levels=4)
# gulls
kit.OWN.add("#FFFFFF" if DAY else "#7A84C8")
for i in range(3):
    for q, r in enumerate((["x.....x", ".xx.xx.", "...x..."], ["...x...", ".xx.xx.", "x.....x"])):
        layers.append(pixels(r, {"x": "#FFFFFF" if DAY else "#7A84C8"}, C, 0.12, shot.at, (-60 + 90 * i, -250 + 26 * i), moves=[move("x", 24, 0, 34, -22, 0, phase=i * 0.3), move("y", 12, 0, -12, 8, 0, phase=i * 0.4), move("alpha", 1.5, *(((0, 1), (0.5, 0), (1, 1)) if q == 0 else ((0, 0), (0.5, 1), (1, 0))), ease="step", phase=i * 0.3)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(bp[-3:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#4A62B0", "#8A7AB8", "#F09A90", "#FFCB92"] if DAY else ["#0E1440", "#1E2A68", "#3E4490", "#5A5AA8"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low, start=round((top / C + 127)))]), GR, [0, 0.30, 0.50, 0.62], L, still=1.0)
