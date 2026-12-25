"""Writes live.json: The dragon boat festival: a long boat with a dragon head, paddlers and a drummer on a river between steep green mountains; rice dumplings in leaves on the shore. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.72), (0, 2.8, 15), 0, 36, 215, 130)
ROCK, GRASS_, LEAFW, STRING, BOARD, BASKET = range(6)


def parts(x, y, z):                                              # the shore in front, with a bamboo tray
    yield np.maximum(y + 0.58 - 0.12 * (rough(x * 1.2, z * 1.2) - 0.5) + 0.75 * step(5.3, 4.1, z + 0.3 * np.sin(x * 1.3)), -9) * 0.8, GRASS_
    a, b, c = x - 0.35, y + 0.52, z - 5.9
    rr = np.hypot(a * 0.86, c)
    yield np.maximum(np.abs(b + 0.02 - 0.16 * np.clip(rr - 0.9, 0, 1)) - 0.035, rr - 1.22) * 0.8, BASKET
    d = s = None
    for u, w, h, t in ((-0.52, 0.10, 0.0, 10), (0.12, 0.38, 0.0, 70), (0.62, -0.10, 0.0, 130), (0.05, -0.38, 0.0, 200), (0.08, 0.02, 0.34, 40)):
        X, Z = spin(a - u, c - w, t)
        Y = b - h - 0.05
        # a bundle with four corners, bound with a string
        k = np.max([X * 0.94 * math.cos(q) + Z * 0.94 * math.sin(q) + Y * 0.42 for q in (0.0, 2.0944, 4.18879)], 0) - 0.27
        k = np.maximum(k, -Y)
        k = k - 0.05
        d = k if d is None else np.minimum(d, k)
        e = np.maximum(np.abs(k) - 0.018, np.minimum(np.abs(Y - 0.13), np.abs(Y - 0.30)) - 0.020)
        s = e if s is None else np.minimum(s, e)
    yield d * 0.8, LEAFW
    yield s * 0.8, STRING


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A8A80", "#6AAE4A", "#5A8A3E", "#E8D8A0", "#8A5A3A", "#D8A860")])[m].copy()
    g = m == GRASS_
    c = mix(rgb("#4A9238"), rgb("#A8D45C"), rough(x * 3, z * 3, y * 3)) * (0.8 + 0.4 * chance(np.floor(x * 20), np.floor(z * 12)))[:, None]
    c = np.where((z < 4.95 - 0.3 * np.sin(x * 1.3))[:, None], rgb("#C8B088") * (0.7 + 0.5 * rough(x * 5, y * 5, z * 5))[:, None], c)
    base = np.where(g[:, None], c, base)
    l = m == LEAFW
    base = np.where(l[:, None], mix(rgb("#3E6E30"), rgb("#8AB856"), rough(x * 4 + z * 13, y * 13 + x * 9, z * 3)), base)
    b = m == BASKET
    base = np.where(b[:, None], base * (0.72 + 0.4 * ((np.floor(x * 12) + np.floor(z * 12)) % 2))[:, None], base)
    return dict(base=base, gloss=l * 0.3)


SKY_ = fade([(0, "#E4F0F4"), (0.35, "#8AC4EC"), (1, "#3078C8")])
LIGHT_ = dict(sun=(-0.48, 0.60, 0.62), warm="#FFF0D0", bright=1.25, cool="#A0C0EC", dim=0.80)
scene = Scene(parts, surface, [((-7.0, -1.5, 3.4), (7.0, 0.45, 9.8))], SKY_, water=-0.75, deep="#3E9A9A", ripple=1.5, **LIGHT_)


BANK = -math.degrees(math.atan(3.55 / 42.0))


def back(o, d):                                                  # steep mountains of limestone, one behind the other
    x, y, ok = far_away(d)
    pics = []
    for k, (many, tall, a, b, base_) in enumerate(((13, 21, "#B4CCDC", "#CADCE6", -16), (15, 17, "#86B0B4", "#A8C8C4", -17), (17, 13, "#4E9068", "#86BC7C", -18))):
        top, near = np.full(x.shape, -99.0, F), np.zeros(x.shape, F)
        for i in range(many):
            q = 100 * (i + 0.5 * float(chance(i, k, 1.0))) / many - 50
            h, w = tall * (0.45 + 0.65 * float(chance(i, k, 2.0))), 3.4 + 3.4 * float(chance(i, k, 3.0))
            u = (x - q) / w
            t = base_ + (h - base_ - 8) * np.clip(1 - np.abs(u) ** 2.6, 0, 1) ** 0.42 * (np.abs(u) < 1)
            on = t > top
            top, near = np.where(on, t, top), np.where(on, u, near)
        top = top + 1.6 * (rough(x * 0.7 + k * 9, k * 3.0, 0.0, 4) - 0.5)
        n = rough(x * 0.55 + k * 5, y * 0.28, k * 2.0, 5)
        c = mix(rgb(a), rgb(b), np.clip(0.5 - near * 0.55 + (n - 0.5) * 2.0, 0, 1))
        cliff = (n > 0.66) & (y < top - 2.0)
        c = np.where(cliff[:, None], mix(c, np.broadcast_to(rgb("#D8D0C0"), c.shape), np.full(len(x), 0.30 + 0.15 * k)), c)
        c = mix(c, np.broadcast_to(rgb("#DCEAF0"), c.shape), np.clip((base_ + 9 - y) / 14, 0, 0.8 - 0.15 * k))
        pics.append((far(c), ok & (y < top) & (y > BANK)))
    return layer(pics)


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
pic = tint(pic, wet, "#1E7A86", "#7ACCC4", 0.62)

# ---- the boat: 11 wide, a head with horns and a beard, a tail, eight paddlers and a drummer
HULL, SCALE, HORN, EYE_, MOUTH, PADDLE, DRUM_, MANE, GOLD_ = range(9)
SEATS = [-2.55 + 0.68 * i for i in range(7)]


def crew(k):
    """The paddlers in picture k of 4: they reach forward, pull, and lift."""
    a = (0.0, 0.55, 1.0, 0.45)[k]
    fw, dn = (0.42 - 0.62 * a), (0.62, 0.42, 0.55, 0.95)[k]
    l = [Person((x, -0.28, 0.0), 78, 0.78, robe="#E8403A", sash="#F8D050", hair="#241A20", hands=((-0.10, dn + 0.35, 0.20 + fw), (0.30, dn, 0.12 + fw)), hat="band", sit=True, lean=(16, 6, -6, 4)[k]) for x in SEATS]
    l.append(Person((2.45, -0.02, 0.0), -84, 0.82, robe="#F8C030", sash="#C8302E", hands=((-0.20, 1.00 + 0.40 * (k % 2), 0.42), (0.22, 1.40 - 0.40 * (k % 2), 0.42)), hat="band", sit=True))
    return l


def boat(people, k, col):
    a = (0.0, 0.55, 1.0, 0.45)[k]
    def q(x, y, z):
        yield from crowd(people, x, y, z)
        t = x / 3.7
        w = 0.40 * np.clip(1 - np.abs(t) ** 3.2, 0, 1) ** 0.6
        keel = -0.42 + 0.34 * np.abs(t) ** 3
        rail = 0.16 + 0.20 * np.abs(t) ** 3
        s = np.clip((y - keel) / (rail - keel), 0, 1)
        d = np.maximum(np.abs(z) - np.maximum(w, 0.02) * s ** 0.5, np.maximum(np.maximum(y - rail, keel - y), np.abs(x) - 3.62))
        d = np.maximum(d, -np.maximum(np.abs(z) - np.maximum(w - 0.05, 0), 0.0 - y))
        yield d * 0.6, HULL
        yield np.maximum(np.maximum(np.abs(np.abs(z) - np.maximum(w, 0.02) * s ** 0.5) - 0.025, np.abs(y - rail + 0.02) - 0.03), np.abs(x) - 3.62) * 0.6, GOLD_
        # neck and head
        n = np.min([stick(x, y, z, p, r_, g, h) for p, r_, g, h in (((3.35, 0.02, 0), (3.95, 0.38, 0), 0.24, 0.24), ((3.95, 0.38, 0), (4.10, 0.92, 0), 0.24, 0.23), ((4.10, 0.92, 0), (4.28, 1.25, 0), 0.23, 0.26))], 0)
        head = melt(ball(x - 4.38, y - 1.36, z, 0.36, 0.27, 0.26), box(x - 4.78, y - 1.34, z, 0.28, 0.085, 0.15, 0.07), 0.10)
        jaw = stick(x, y, z, (4.45, 1.18, 0), (4.96, 1.02, 0), 0.095, 0.070)
        head = np.minimum(np.minimum(head, jaw), ball(x - 5.02, y - 1.44, np.abs(z) - 0.075, 0.075))
        tail = np.min([stick(x, y, z, p, r_, g, h) for p, r_, g, h in (((-3.35, 0.05, 0), (-3.85, 0.42, 0), 0.20, 0.17), ((-3.85, 0.42, 0), (-4.05, 0.92, 0), 0.17, 0.12), ((-4.05, 0.92, 0), (-3.82, 1.30, 0), 0.12, 0.05))], 0)
        yield np.minimum(np.minimum(melt(n, head, 0.06), tail), 9.0), SCALE
        yield np.minimum(stick(x, y, np.abs(z), (4.25, 1.58, 0.13), (3.98, 1.95, 0.24), 0.05, 0.035), stick(x, y, np.abs(z), (4.08, 1.82, 0.20), (4.12, 2.05, 0.30), 0.035, 0.015)), HORN
        yield ball(x - 4.52, y - 1.52, np.abs(z) - 0.19, 0.075), EYE_
        teeth = np.maximum(np.abs(np.modf(np.abs(x * 9 + 0.2))[0] - 0.5) / 9 - 0.022, np.maximum(np.abs(y - 1.20) - 0.045, np.maximum(np.abs(np.abs(z) - 0.10) - 0.02, np.abs(x - 4.82) - 0.18)))
        yield np.minimum(teeth, box(x - 4.72, y - 1.17, z, 0.22, 0.02, 0.07)) , MOUTH
        mane = np.min([np.maximum(np.hypot((x - u) * 0.9, (y - v)) - 0.20 - 0.05 * np.sin(np.arctan2(y - v, x - u) * 7), np.abs(z) - 0.05 - 0.10 * (i % 2)) for i, (u, v) in enumerate(((3.98, 1.42), (3.86, 1.10), (3.76, 0.76), (3.60, 0.50), (-3.98, 1.38), (-4.14, 1.12)))], 0)
        beard = np.min([stick(x, y, z, (4.80, 0.98, s_), (4.66 + 0.1 * i, 0.70, s_), 0.035, 0.01) for i, s_ in enumerate((-0.05, 0.0, 0.05))], 0)
        yield np.minimum(mane * 0.7, beard), MANE
        r2 = np.hypot(x - 2.92, z)
        yield np.maximum(r2 - 0.25 - 0.05 * np.cos((y - 0.36) * 6), np.abs(y - 0.36) - 0.23), DRUM_
        pd = None
        for x0 in SEATS:                                         # one paddle for everybody, on our side
            hx, hy = x0 + (0.18 + 0.42 - 0.62 * a) * 0.78, (0.62, 0.42, 0.55, 0.95)[k] * 0.78 - 0.28
            up = (0.10, 0.10, 0.12, 0.40)[k]
            e = (hx + (0.10, -0.12, -0.34, -0.10)[k], -0.62 + up, 0.62)
            g = np.minimum(stick(x, y, z, (hx - 0.06, hy + 0.42, 0.10), e, 0.026), ball(x - e[0], y - e[1], z - e[2], 0.095, 0.22, 0.03))
            pd = g if pd is None else np.minimum(pd, g)
        yield pd, PADDLE
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in (col, col, "#F8E8C0", "#FFFFFF", "#FFF8F0", "#C88A4A", "#D8382E", "#F0503A", "#F8C840")] + [V(1, 1, 1)] * 76)[m].copy()
        dress(people, p, m, base)
        s = (m == SCALE) | (m == HULL)
        i = np.floor(y * 9.0)
        u = x * 7.5 + 0.5 * (i % 2)
        r_ = np.hypot(np.modf(np.abs(u + 90))[0] - 0.5, (y * 9.0 - i) - 0.9)
        base = np.where(s[:, None], base * np.where(r_ < 0.42, 1.18, np.where(r_ < 0.62, 0.66, 0.92))[:, None], base)
        belly = (m == SCALE) & (x > 3.3) & (((x - 3.95) - 0.55 * (y - 0.5) > 0.12) & (y < 1.05))
        base = np.where(belly[:, None], rgb("#F8D060") * np.where(np.modf(np.abs(y * 8))[0] < 0.2, 0.7, 1)[:, None], base)
        lip = (m == SCALE) & (x > 4.4) & (np.abs(y - 1.27) < 0.035)
        base = np.where(lip[:, None], rgb("#D8302E"), base)
        base = np.where(((m == MOUTH) & (y < 1.185))[:, None], rgb("#E8506A"), base)
        base = np.where(((m == EYE_) & (np.hypot(x - 4.55, y - 1.52) < 0.038))[:, None], rgb("#181018"), base)
        base = np.where(((m == DRUM_) & (y > 0.56))[:, None], rgb("#F8ECD0"), base)
        return dict(base=base, gloss=np.where(s | (m == GOLD_), 0.35, 0.05))
    return Scene(q, f, [((-4.4, -0.75, -0.75), (5.2, 2.15, 0.95))], SKY_, **LIGHT_)


bv = Shot(shot.at, (0.4, 1.6, 15), 0, 25, 60, 20, wide=252)
ONE, TWO = [], []
for k in range(3):
    a, b, _ = bv.take(boat(crew(k), k, "#2E9A5A"))
    ONE.append((a, b > 0.5))
sv = Shot(shot.at, (0.4, 1.6, 15), 0, 15.5, 37, 13, wide=156)          # the same boat, farther away
for k in (0, 2):
    a, b, _ = sv.take(boat(crew(k), k, "#2E9A5A"))
    TWO.append((a, b > 0.5))
bs = Sheet(ONE[:2], 70)
other = {}                                                       # the second boat: the same one, in blue and with other shirts
for k_, c in bs.ink.items():
    r_, g_, b_ = (int(c[i:i + 2], 16) for i in (1, 3, 5))
    if g_ > r_ * 1.15 and g_ > b_ * 1.1:
        r_, g_, b_ = r_, int(g_ * 0.66), min(255, int(g_ * 1.12))
    elif r_ > g_ * 1.6 and r_ > b_ * 1.5:
        r_, g_, b_ = int(r_ * 0.98), int(r_ * 0.52), int(b_ * 0.7)
    other[k_] = "#%02X%02X%02X" % (r_, g_, b_)
kit.OWN.update([*bs.ink.values(), *other.values()])
sheet = Sheet([(pic, mask)], 88)
C = shot.cell
rows = sheet.rows(pic, mask)
layers = shot.cut(sheet, rows, 0.2)
def row_boat(ink, cell, y, x0, depth, ph, pics, v, t=2):
    out = []
    pull = [move("x", t, (0, 0), (0.45, 7), (1, 0), phase=ph)]
    go = [move("x", 24, (0, x0 - 16), (0.5, x0 + 16), (1, x0 - 16)), move("y", 4, 0, 1.6, 0)]
    for i, pic_ in enumerate(pics):
        a, b = i / len(pics), (i + 1) / len(pics)
        keys = [(0, 1), (b, 0), (1, 0)] if i == 0 else [(0, 0), (a, 1), (1, 1)] if i == len(pics) - 1 else [(0, 0), (a, 1), (b, 0), (1, 0)]
        out.append(lone(bs.rows(*pic_), ink, cell, depth, shot.at, (0, y), v.hold, moves=go + pull + [move("alpha", t, *keys, phase=ph, ease="step")]))
    return out
def foam(y, x0, s, depth, ph, t=2):
    out = []
    for i in range(7):                                           # where the paddles go in
        x = x0 + (SEATS[i] - 0.15 - 0.4) * 25 * C * s
        out.append(pixels(["..xx.x..", ".xxxxxx.", "xx.xx.xx"], {"x": "#FFFFFF"}, C * s, depth, shot.at, (round(x, 1), round(y, 1)), (0.5, 1), moves=[move("x", 24, -16, 16, -16), move("alpha", t, (0, 0.2), (0.22, 1), (0.6, 0.6), (0.9, 0), (1, 0.2), phase=ph), move("scale", t, (0, 0.5), (0.25, 1.1), (0.7, 1.3), (1, 0.5), phase=ph)]))
    return out
layers += row_boat(other, C, -38, -40, 0.25, 0.3, TWO, sv) + foam(-27, -40, 0.62, 0.26, 0.3)
layers += row_boat(bs.ink, C * 1.0, 26, -4, 0.4, 0.0, ONE, bv) + foam(45, -4, 1.0, 0.41, 0.0)
WAVE = ["..xxxxxxx...", "xx.......xxx"]
for i in range(12):
    y = -40 + 125 * ((i * 0.618) % 1)
    layers.append(pixels(WAVE if i % 2 else ["xxxxxx"], {"x": "#F0FCFF"}, C * (0.7 + 0.5 * (y + 40) / 125), 0.22, shot.at, (0, round(y, 1)), alpha=0.75, moves=[move("x", 24, 440, -440, phase=i * 0.382 % 1, ease="line"), move("alpha", 4, 0.8, 0.3, 0.8, phase=i * 0.38 % 1)]))
BIRD = [["b.....b", ".bb.bb.", "...b..."], [".......", "bbb.bbb", "...b..."], ["...b...", ".bb.bb.", "b.....b"], [".......", "bbb.bbb", "...b..."]]
for i, (y, p) in enumerate(((-205, 0.0), (-196, 0.03), (-214, 0.05))):
    layers += frames(BIRD, {"b": "#FFFFFF"}, C * 0.85, 0.8, 0.3, shot.at, (0, y), moves=[move("x", 24, 215, -215, phase=0.6 + p, ease="line"), move("y", 8, 5, -5, 5, phase=i * 0.3)])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#3078C8", "#62A4E4", "#A8D2F0", "#E4F0F4"], [0, 0.32, 0.50, 0.62], L, still=2.4)
