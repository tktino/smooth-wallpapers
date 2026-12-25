"""Writes live.json: A child plays until late in a small room full of light; the cat on the bed only pretends to sleep. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from cats import *
from cats import dress
from rooms import *
L = 24
SKY_ = fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")])
LIGHT = dict(sun=(-0.30, 0.72, 0.62), warm="#FFEACB" if DAY else "#8A90E8", bright=1.0 if DAY else 0.36, cool="#B0B4E0" if DAY else "#5A58B0", dim=0.68 if DAY else 0.62)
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
class Orange(Cat):
    def coat(self, p, n):
        c, e = super().coat(p, n)
        x, Y, z = self.body(*p.T)
        u, v, w = self.skull(x, Y, z)
        eye = (np.abs(v - 0.02) < 0.17) & (np.abs(np.abs(u) - 0.20) < 0.15) & (w > 0.25)
        lum = c @ V(0.2126, 0.7152, 0.0722)
        fur = (lum < 0.52) & ~eye
        k = np.clip(lum / 0.30, 0, 1) ** 0.7
        o = np.stack([np.interp(k, [0, 0.4, 1], [t[i] for t in (rgb("#A8481A"), rgb("#D87A2C"), rgb("#F8B868"))]) for i in range(3)], 1)
        return np.where(fur[:, None], o, c), e



BED, SHEET_, PILLOW, DESK, SCREEN, CASE, KEYS, CHAIR, HOOD, SKIN, HAIR, PHONES, SHELFM, BOOK, ARC, ARCS, RUG, PAD, LAMPM, BULB, PLANT, POTM, POSTER, BLANK, TOY = range(10, 35)
BULBS = [(0.02, 2.30 - 0.16 * math.sin(math.pi * ((i / 2.5) % 1)), 0.25 + 0.36 * i, "l") for i in range(10)] + [(0.25 + 0.36 * i, 2.30 - 0.16 * math.sin(math.pi * ((i / 2.5) % 1)), 0.02, "r") for i in range(10)]


def cat_(s):
    w = R0.world(0.72, 0.62, 2.35)
    return Orange(GRAY, (w[0], w[1], w[2], 0.52), "curl", face=-20, closed=not s.get("peek"), wide=0.05, breath=s.get("breath", 0))


def things(a, y, b, x, z, s):
    # the bed along the wall on the left
    yield np.minimum(block(a, y, b, 0.04, 1.30, 0.10, 0.34, 1.75, 3.90, 0.03), least(block(a, y, b, 0.04, 1.30, 0, 0.80, 1.68, 1.77, 0.03), block(a, y, b, 0.04, 1.30, 0, 0.52, 3.86, 3.94, 0.03))), BED
    yield block(a, y, b, 0.08, 1.27, 0.32, 0.54, 1.80, 3.86, 0.06), PILLOW
    f = 0.02 * np.sin(b * 9 + a * 3) + 0.015 * np.sin(a * 13)
    yield block(a, y - f, b, 0.06, 1.33, 0.26, 0.60, 2.35, 3.88, 0.08) * 0.8, SHEET_
    yield ball(a - 0.62, y - 0.64, b - 2.02, 0.42, 0.13, 0.20), PILLOW
    if s.get("cat", 1):
        yield cat_(s).dist(x, y, z), 80
    # the desk, the screen, the machine
    yield np.minimum(block(a, y, b, 1.35, 2.85, 0.80, 0.87, 0.05, 0.80, 0.015), least(block(a, y, b, 1.38, 1.44, 0, 0.8, 0.10, 0.75), block(a, y, b, 2.42, 2.80, 0, 0.8, 0.08, 0.75))), DESK
    yield np.minimum(block(a, y, b, 1.62, 2.38, 1.00, 1.50, 0.22, 0.30, 0.02), least(post(a, y, b, 2.0, 0.24, 0.04, 0.87, 1.05), block(a, y, b, 1.85, 2.15, 0.86, 0.90, 0.15, 0.38))), CASE
    yield block(a, y, b, 1.66, 2.34, 1.04, 1.46, 0.28, 0.31, 0.005), SCREEN
    yield block(a, y, b, 1.72, 2.20, 0.87, 0.905, 0.50, 0.68, 0.01), KEYS
    yield np.minimum(block(a, y, b, 2.50, 2.78, 0.87, 1.30, 0.14, 0.58, 0.02), block(a, y, b, 1.42, 1.56, 0.87, 1.16, 0.20, 0.42, 0.02)), CASE
    # the child on the chair, seen from behind
    c = np.minimum(np.maximum(np.hypot(a - 1.98, b - 1.18) - 0.27, np.abs(y - 0.50) - 0.045), block(a, y, b, 1.76, 2.20, 0.62, 1.02, 1.38, 1.45, 0.03))
    c = np.min([c, post(a, y, b, 1.98, 1.18, 0.035, 0.08, 0.5), np.maximum(np.minimum(np.abs(a - 1.98), np.abs(b - 1.18)) - 0.03, np.maximum(np.hypot(a - 1.98, b - 1.18) - 0.28, np.abs(y - 0.06) - 0.025)), block(a, y, b, 1.94, 2.02, 0.45, 0.7, 1.38, 1.44)], 0)
    yield c, CHAIR
    q = 0.03 * s.get("nod", 0)
    A = a - 1.98
    yield np.min([np.maximum(np.hypot(A, (b - 1.16) * 1.25) - np.interp(y, [0.52, 0.75, 1.02, 1.12], [0.20, 0.175, 0.165, 0.08]), np.abs(y - 0.82) - 0.30), stick(np.abs(A), y, b, (0.17, 1.02, 1.14), (0.22, 0.86, 0.92), 0.062), stick(np.abs(A), y, b, (0.22, 0.86, 0.92), (0.11, 0.93 + 0.02 * s.get("tap", 0), 0.68), 0.055), stick(np.abs(A), y, b, (0.10, 0.56, 1.08), (0.11, 0.55, 0.80), 0.085)], 0), HOOD
    yield np.minimum(ball(A, y - 1.27, b - 1.12 + q, 0.150, 0.165, 0.155), np.minimum(ball(np.abs(A) - 0.10, y - 0.94 - 0.02 * s.get("tap", 0), b - 0.63, 0.045), stick(np.abs(A), y, b, (0.11, 0.5, 0.78), (0.11, 0.2, 0.76), 0.06))), SKIN
    yield np.maximum(ball(A, y - 1.30, b - 1.14 + q, 0.178, 0.185, 0.178) - 0.012 * np.sin(np.arctan2(A, b - 1.14) * 9), 0.98 - b + q + 0.0 * a), HAIR
    yield np.minimum(np.maximum(np.abs(np.hypot(A, y - 1.30) - 0.20) - 0.018, np.maximum(np.abs(b - 1.13 + q) - 0.03, 1.28 - y)), np.maximum(np.hypot(y - 1.26, b - 1.13 + q) - 0.075, np.abs(np.abs(A) - 0.185) - 0.035)), PHONES
    # the game cabinet
    p = np.where(y < 0.95, 3.90, np.where(y < 1.35, 3.90, 3.90))
    dep = np.interp(y, [0, 0.80, 0.86, 0.98, 1.05, 1.50, 1.56, 1.90], [0.72, 0.72, 0.88, 0.86, 0.60, 0.46, 0.66, 0.62])
    yield np.maximum(np.maximum(np.abs(a - 3.50) - 0.36, y - 1.90), np.maximum(0.05 - b, b - dep)) * 0.7, ARC
    yield np.maximum(np.maximum(np.abs(a - 3.50) - 0.28, np.abs(y - 1.27) - 0.20), np.abs(b - dep) - 0.012) * 0.7, ARCS
    yield np.minimum(least(stick(a, y, b, (3.34, 0.95, 0.76), (3.34, 1.06, 0.78), 0.016), ball(a - 3.34, y - 1.08, b - 0.78, 0.036)), np.min([ball(a - 3.50 - 0.09 * i, y - 0.99, b - 0.76, 0.030) for i in range(3)], 0)), TOY
    # a shelf with books on the left wall, toys on it
    yield np.minimum(block(a, y, b, 0.0, 0.34, 1.42, 1.47, 1.95, 3.35, 0.01), block(a, y, b, 0.0, 0.34, 1.90, 1.95, 2.25, 3.05, 0.01)), SHELFM
    yield books(b, y, a, 2.02, 2.85, 1.47, 0.03, 0.25, 0.32, 0.06, 1.0), BOOK
    yield np.min([ball(a - 0.17, y - 1.60, b - 3.12, 0.12), ball(a - 0.17, y - 1.76, b - 3.12, 0.085), ball(a - 0.17, y - 1.83, np.abs(b - 3.12) - 0.06, 0.035), block(a, y, b, 0.08, 0.26, 1.95, 2.13, 2.38, 2.60, 0.02), ball(a - 0.17, y - 2.05, b - 2.85, 0.095)], 0), TOY
    yield np.minimum(block(a, y, b, 1.62, 3.40, 0.0, 0.025, 1.85, 3.55, 0.01), 9), RUG
    yield np.min([block(a, y, b, 2.40, 2.68, 0.02, 0.09, 2.60, 2.78, 0.03), ball(a - 2.42, y - 0.06, b - 2.78, 0.06), ball(a - 2.66, y - 0.06, b - 2.78, 0.06), stick(a, y, b, (2.54, 0.04, 2.60), (2.50, 0.03, 2.1), 0.012)], 0), PAD
    # posters, a small lamp by the bed, a plant
    yield np.min([block(a, y, b, 1.62, 2.02, 1.52, 2.09, 0.0, 0.02), block(a, y, b, 2.24, 2.59, 1.70, 2.00, 0.0, 0.02), block(a, y, b, 0.0, 0.02, 1.15, 1.35, 0.6, 0.6)], 0), POSTER
    yield np.min([ball(a - A_, y - Y_, b - B_, 0.036) for A_, Y_, B_, _ in BULBS], 0), BULB
    yield post(a, y, b, 0.42, 0.42, 0.17 + 0.0 * y, 0.0, 0.34) - 0.02, POTM
    yield leaves(a, y, b, (0.42, 0.32, 0.42), 11, 0.95, 0.075), PLANT


GAME = 4
def paint(a, y, b, n, m, base, emit, s, x, z):
    f = m == FLOOR
    base[f] = boards("#9A6AA8", "#7A4E90", a[f], b[f])
    w = (m == LEFT) | (m == RIGHT)
    u = np.where(m == LEFT, b, a)
    st = np.modf(np.abs(u / 0.30))[0] < 0.5
    base[w] = np.where((y[w] < 0.95)[:, None], np.where(st[w][:, None], rgb("#6A5AB8"), rgb("#5E4EA8")), np.where((np.abs(y[w] - 0.97) < 0.03)[:, None], rgb("#B8A8F0"), rgb("#7A6AC8") * (0.95 + 0.08 * rough(u[w] * 3, y[w] * 3, 0.0, 3))[:, None]))
    k = m == SHEET_
    i, j = np.floor(a / 0.21), np.floor(b / 0.21)
    base[k] = np.where(((i + j) % 2 == 0)[k][:, None], rgb("#3AB8C0"), rgb("#58D0D0"))
    dot = np.hypot(np.modf(np.abs(a / 0.21))[0] - 0.5, np.modf(np.abs(b / 0.21))[0] - 0.5) < 0.16
    base[k & dot] = rgb("#F8F0C0")
    k = m == BOOK
    base[k] = bookcolor(b[k], y[k], 2.02, 1.47, 0.32, 0.06, 1.0)
    k = m == TOY
    base[k & (a < 1) & (y < 1.95)] = rgb("#C89058")
    base[k & (a < 1) & (y > 1.95) & (b < 2.7)] = rgb("#F0C040")
    base[k & (a > 1)] = np.where(((a[k & (a > 1)] - 3.40) < 0)[:, None], rgb("#F0404A"), np.where((a[k & (a > 1)] < 3.55)[:, None], rgb("#40C0F0"), np.where((a[k & (a > 1)] < 3.64)[:, None], rgb("#F8D040"), rgb("#60E080"))))
    k = m == SCREEN                                              # a little game of our own: a runner, hills, a sun
    if k.any():
        U, W = np.floor((2.34 - a[k]) / 0.68 * -34 + 34), np.floor((y[k] - 1.04) / 0.42 * 20)
        g = s.get("game", 0)
        c = np.where((W > 9)[:, None], rgb("#58C0F8"), rgb("#8AD8F8"))
        c = np.where((W < 6 + 2.5 * np.sin((U + g * 4.25) / 2.7))[:, None], rgb("#3A9A5A"), c)
        c = np.where((W < 4)[:, None], rgb("#8A5A34"), np.where((W == 4)[:, None], rgb("#7AE060"), c))
        c = np.where((np.hypot(U - 27, W - 16) < 2.4)[:, None], rgb("#FFF0A0"), c)
        jump = (0, 3, 4, 2)[g]
        c = np.where(((np.abs(U - 10) < 2) & (W > 4 + jump) & (W < 9 + jump))[:, None], rgb("#F04A4A"), c)
        c = np.where((((U + g * 4) % 17 < 2) & (W > 4) & (W < 7))[:, None], rgb("#FFD040"), c)
        emit[k] = c * (0.85 if DAY else 1.0)
    k = m == ARCS
    if k.any():
        U, W = np.floor((a[k] - 3.22) / 0.56 * 22), np.floor((y[k] - 1.07) / 0.40 * 16)
        g = s.get("game", 0)
        c = np.broadcast_to(rgb("#101038"), (k.sum(), 3)).copy()
        c = np.where((((U + (g % 2)) % 4 < 2) & (W > 8) & (W % 3 != 0))[:, None], rgb("#60F0A0"), c)
        c = np.where(((np.abs(U - 8 - g * 2) < 2) & (W < 3))[:, None], rgb("#F0F0F0"), c)
        c = np.where(((np.abs(U - 8 - g * 2) < 1) & (W > 3) & (W % 3 == g % 3))[:, None], rgb("#FF7A4A"), c)
        emit[k] = c
    k = (m == ARC) & (n[:, 2] > 0.4) & (y > 1.57)
    emit[k] = np.where((np.abs(np.modf(np.abs((a[k] - 3.5) * 5 + 20))[0] - 0.5) < 0.25)[:, None], rgb("#FFF0A0"), rgb("#FF7A3A")) * 0.95
    k = (m == ARC) & (np.abs(n[:, 0]) > 0.8)
    zg = np.abs(y - 0.9 - 0.35 * np.sin(b * 7)) < 0.10
    base[k & zg] = rgb("#F8D040")
    k = m == RUG
    r = np.maximum(np.abs(a - 2.51) / 0.89, np.abs(b - 2.70) / 0.85)
    base[k] = np.where((r[k] > 0.86)[:, None], rgb("#F8F0F8"), np.where((r[k] > 0.74)[:, None], rgb("#F070A8"), rgb("#F8A0C8"))) * (0.90 + 0.14 * chance(np.floor(a[k] * 26), np.floor(b[k] * 26)))[:, None]
    st = (np.abs(a - 2.1) + np.abs(b - 3.15) < 0.16) & k
    base[st] = rgb("#FFF0A0")
    k = m == BULB
    i = np.argmin([np.abs(a - q[0]) + np.abs(b - q[2]) for q in BULBS], 0)
    emit[k] = np.stack([rgb(c) for c in ("#FFD870", "#FF8AB8", "#80E0FF", "#A0F0A0")])[i[k] % 4]
    k = m == POSTER
    if k.any():
        A, Y = a[k], y[k]
        A, Y = A + 1.08, Y - 0.07
        c = np.where((A > 3.15)[:, None], rgb("#4AC0D0"), rgb("#F0608A"))
        c = np.where((np.hypot(A - 2.90, Y - 1.80) < 0.13)[:, None], rgb("#FFE080"), c)
        c = np.where(((Y < 1.68 + 0.10 * np.sin(A * 18)) & (A < 3.15))[:, None], rgb("#4A3A98"), c)
        c = np.where(((np.abs(A - 3.495) < 0.10) & (np.abs(Y - 1.78) < 0.07))[:, None], rgb("#F8F0F0"), c)
        base[k] = c
    k = m == PLANT
    base[k] *= (0.7 + 0.6 * rough(x[k] * 6, y[k] * 6, z[k] * 6, 2))[:, None]
    k = m == HOOD
    base[k & (np.abs(y - 0.86) < 0.05) & (b > 1.0)] = rgb("#F8F0F0")
    dress(np.stack([x, y, z], 1), np.stack([n[:, 0], n[:, 1], n[:, 2]], 1), m, base, emit, [cat_(s)])
    return dict(thin=np.where(m == PLANT, 0.3, 0))


def view(u, v, side):
    c = mix(rgb("#F0C8A8") if DAY else rgb("#3A3A8A"), rgb("#78B8E8") if DAY else rgb("#101440"), v)
    q = np.hypot((u - 0.62), (v - 0.70)) 
    c = np.where((q < 0.16)[:, None], rgb("#FFF4C8") if DAY else rgb("#F8F0D0"), c)
    if not DAY:
        c = np.where((chance(np.floor(u * 12), np.floor(v * 16)) < 0.05)[:, None], rgb("#FFFFFF"), c)
    h = 0.12 + 0.22 * chance(np.floor(u * 7 + 0.3), 2.0)
    on = v < h
    lit = (chance(np.floor(u * 21), np.floor(v * 20)) < (0.15 if DAY else 0.45)) & (np.modf(u * 21)[0] > 0.3) & (np.modf(v * 20)[0] > 0.3)
    return np.where(on[:, None], np.where(lit[:, None], rgb("#FFD070"), rgb("#7A88B8") if DAY else rgb("#22245A")), c)


COL = {FLOOR: "#8A5A9A", LEFT: "#7A6AC8", RIGHT: "#7A6AC8", EDGE: "#D8CCF8", FRAME: "#F0E8FF", TRIM: "#D8CCF8", VIEW: "#000000", BED: ("#D8A068", 0.1), PILLOW: "#F8F4FF", DESK: ("#F0E4F0", 0.15), CASE: ("#2A2840", 0.3), KEYS: "#F0F0F8",
       CHAIR: ("#4A7AE0", 0.2), HOOD: "#F0B040", SKIN: "#D89A70", HAIR: "#4A2A28", PHONES: ("#F05070", 0.3), SHELFM: ("#E0B080", 0.1), ARC: ("#D83A5A", 0.3), PAD: ("#F8F8FF", 0.2), POTM: ("#F0F0F8", 0.2), PLANT: "#48A868", TOY: ("#E05A5A", 0.3), BULB: "#FFFFFF"}


class R0:
    world = staticmethod(lambda a, y, b: ((a - b) * HALF, y, (a + b - 4) * HALF))


NL = [] if DAY else [((2.0, 1.25, 0.75), "#70C8FF", 0.85), ((3.5, 1.25, 1.1), "#FF90B0", 0.7), ((0.6, 2.2, 0.6), "#FFD890", 1.5), ((0.4, 2.2, 3.0), "#FFB0C8", 1.2)]
room = Room(things, paint, COL, LIGHT, SKY_, [("r", 0.82, 1.55, 0.36, 0.46)], view, NL)
ST = [dict(game=1, tap=1, nod=1), dict(game=2, nod=1), dict(game=3, tap=1), dict(peek=1, game=0)]
CH = room.also(*ST)
sheet = Sheet([(room.pic, room.mask)] + CH, 90)
layers = room.shade("#5A4A98" if DAY else "#08061E") + room.layers(sheet)
for i in range(3):
    ks = [(0, 0), ((i + 1) / 4, 1), ((i + 2) / 4, 0), (1, 0)] if i < 2 else [(0, 0), (0.75, 1), (1, 1)]
    layers += room.show(sheet, CH[i], 1, *ks)
layers += room.show(sheet, CH[3], 12, (0, 0), (0.30, 1), (0.46, 0), (0.50, 1), (0.60, 0), (1, 0))
C = room.shot.cell
x, y = room.spot(2.0, 1.25, 0.4)
if not DAY:
    layers += halo(room.shot.at, [(x, y, 60)], "#70C8FF", 0.24, every=3, depth=0.6, levels=4)
    x, y = room.spot(3.5, 1.3, 0.7)
    layers += halo(room.shot.at, [(x, y, 55)], "#FF90B0", 0.22, every=4, depth=0.6, levels=4)
kit.OWN.update(["#C8B8FF", "#FFD8F0"])
layers += rise(room.shot.at, (0, 90), C, 12, 320, 330, ("#C8B8FF", "#FFD8F0"), every=12, seed=3, size=(0.8, 1.2), most=0.6)
GR = ["#8A80D0", "#B0A0E0", "#E0C0E8"] if DAY else ["#141238", "#241E58", "#40307A"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.45, 1], L, still=2.6)
