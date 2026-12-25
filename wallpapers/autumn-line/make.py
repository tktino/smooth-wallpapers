"""Writes live.json: A little red train with a steam engine crosses a tall viaduct of stone, over a river and woods in all the colors of autumn. Run it after changing anything here, then tools/build.py."""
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
from rooms import *
from rooms import changed, showing
from world import Tree, together_trees, leaf_colors, smoke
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

SKY_ = fade([(0, "#FBE4C0"), (0.4, "#E8DCD0"), (1, "#9CC0D8")]) if DAY else fade([(0, "#5A5A98"), (0.4, "#303A78"), (1, "#10163E")])
AT = (0.5, 0.66)
shot = Shot(AT, (0, 5.0, 40), 0, 11.0, 112, 166, wide=490)
C = shot.cell
GRND, STONEM, TRACK, LEAFM, TRUNK, ROCKM, HUTM, HUTR, GLASSM, SHEEP, HEADM = range(11)
SPAN, DECK = 7.4, 1.6                                           # the width of an arch; the deck is the line where the train runs
r_ = np.random.RandomState(11)
TREES = []
for i in range(46):
    x, z = r_.uniform(-27, 27), r_.uniform(2.5, 17)
    if abs(x - 2.5 * math.sin(z * 0.22) - 1.0) < 3.4 - z * 0.02 or (abs(x) < 4.2 and z > 12):
        continue
    TREES.append((x, z, r_.uniform(0.95, 1.55), i))
for i in range(26):
    TREES.append((r_.uniform(-32, 32), r_.uniform(-13, -4.5), r_.uniform(1.0, 1.7), 50 + i))
TREES = [t for t in TREES if abs(t[0] - 2.5 * math.sin(t[1] * 0.22) - 1.0) > 2.9]


def river(x, z):
    return np.abs(x - 2.5 * np.sin(z * 0.22) - 1.0) - 1.9


def ground(x, z):
    s = river(x, z)
    up = np.clip(s, 0, 40)
    return -8.6 + 0.34 * up ** 1.12 + 0.35 * rough(x * 0.35, z * 0.35, 0.0, 3) * np.clip(s, 0, 1) + np.clip(s, -1, 0) * 0.5


TREES = [Tree(x, z, s, i, "fir" if i % 7 == 3 else "round", "autumn", ground=float(ground(np.array([x]), np.array([z]))[0]) - 0.1) for x, z, s, i in TREES]


def parts(x, y, z):
    yield (y - ground(x, z)) * 0.75, GRND
    # the viaduct: piers that get wider downwards, round arches, a cornice and a wall on each side
    k = np.round(x / SPAN - 0.5) + 0.5
    X = np.abs(x - k * SPAN)                                     # from the middle of the pier... of the arch
    k2 = np.round(x / SPAN)
    P = np.abs(x - k2 * SPAN)                                    # a pier stands here
    wide_ = 0.78 + 0.035 * np.clip(-1.0 - y, 0, 9)
    wall = np.maximum(np.abs(z) - 1.15 - 0.03 * np.clip(-y, 0, 9), y - DECK)
    r = SPAN / 2 - 0.80
    ar = np.where(y > -2.45, np.hypot(X, y + 2.45) - r, np.maximum(X - (SPAN / 2 - wide_), -9))
    v = np.maximum(np.maximum(wall, -ar), -11 - y)
    v = np.min([v, np.maximum(np.maximum(np.abs(y - 1.42) - 0.13, np.abs(z) - 1.42), -9), np.maximum(np.maximum(np.abs(np.abs(z) - 1.28) - 0.10, np.abs(y - 1.86) - 0.36), -9), np.maximum(np.maximum(P - wide_ - 0.18, np.abs(z) - 1.36), np.abs(y + 2.45) - 0.13)], 0)
    v = np.minimum(v, np.maximum(np.maximum(P - 0.42, np.abs(z) - 1.42), np.abs(y - 1.95) - 0.50))
    yield v * 0.8, STONEM
    yield np.minimum(np.maximum(np.abs(np.abs(z) - 0.55) - 0.05, np.abs(y - DECK - 0.08) - 0.07), np.maximum(np.maximum(np.abs(np.modf(np.abs(x / 0.8) + 0.5)[0] - 0.5) * 0.8 - 0.14, np.abs(z) - 0.95), np.abs(y - DECK) - 0.05)), TRACK
    yield together_trees(TREES, "leaf", x, y, z), LEAFM
    yield together_trees(TREES, "wood", x, y, z), TRUNK
    ro = None
    for i in range(16):
        t = i * 1.9 - 10
        s = 1 if i % 2 else -1
        u = 2.5 * math.sin(t * 0.22) + 1.0 + s * (1.75 + 0.3 * math.sin(i * 7))
        a = 0.32 + 0.22 * ((i * 0.618) % 1)
        e = ball(x - u, y + 8.55, z - t, a, a * 0.75, a)
        ro = e if ro is None else np.minimum(ro, e)
    yield ro + 0.05 * (rough(x * 4, y * 4, z * 4, 2) - 0.5), ROCKM
    X, Z = x + 5.6, z - 13.2
    Y = y - float(ground(np.array([-5.6]), np.array([13.2]))[0])
    yield np.minimum(box(X, Y - 0.75, Z, 1.15, 0.85, 0.85), box(X - 0.6, Y - 2.2, Z, 0.16, 0.6, 0.16)), HUTM
    yield np.maximum(np.maximum(np.abs(Z) * 0.62 + (Y - 2.35) * 0.78, 1.45 - Y), np.abs(X) - 1.35), HUTR
    yield np.min([box(X - u, Y - 0.85, Z - 0.86, 0.19, 0.24, 0.03) for u in (-0.65, 0.65)] + [box(X, Y - 0.62, Z - 0.86, 0.22, 0.55, 0.03)], 0), GLASSM
    s = h = None
    for u, w in ((5.9, 14.6), (7.0, 13.6), (6.6, 15.8)):
        g = float(ground(np.array([u]), np.array([w]))[0])
        e = np.minimum(ball(x - u, y - g - 0.42, z - w, 0.38, 0.26, 0.26), np.maximum(np.hypot(np.abs(x - u) - 0.2, np.abs(z - w) - 0.1) - 0.04, np.abs(y - g - 0.12) - 0.16))
        s = e if s is None else np.minimum(s, e)
        e = ball(x - u + 0.40, y - g - 0.46, z - w - 0.05, 0.14, 0.12, 0.11)
        h = e if h is None else np.minimum(h, e)
    yield s, SHEEP
    yield h, HEADM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A8A860", "#C8B49C", "#6A4E40", "#E08030", "#5E4434", "#A8A0A0", "#F4E8D4", "#B85038", "#4A5A7A", "#FFFAF0", "#3A3034")])[m].copy()
    emit = np.zeros_like(base)
    k = rough(x * 0.8, z * 0.8, 0.0, 4)
    t = m == GRND
    c = mix(rgb("#8A9A48"), rgb("#D0B860"), np.clip(k * 1.8 - 0.4, 0, 1)) * (0.84 + 0.28 * chance(np.floor(x * 9), np.floor(z * 5)))[:, None]
    q = chance(np.floor(x * 6), np.floor(z * 3.4), 3.0)
    c = np.where((q < 0.16)[:, None], np.stack([rgb(v) for v in ("#E07030", "#C8402A", "#F0B838", "#A85A2A")])[(q * 991 % 4).astype(int)], c)
    c = np.where((river(x, z) < 0.25)[:, None], mix(rgb("#B8A078"), rgb("#D8C8A0"), k), c)
    base[t] = c[t]
    t = m == STONEM
    r = np.floor(y / 0.42)
    q = (np.modf(np.abs(y / 0.42) + 20)[0] < 0.13) | (np.modf(np.abs((x + z) / 0.85 + 0.5 * (r % 2)) + 60)[0] < 0.07)
    c = np.where(q[:, None], rgb("#8E7C70"), mix(rgb("#B49E8A"), rgb("#E4D4BC"), chance(np.floor((x + z) / 0.85 + 0.5 * (r % 2) + 60), r)))
    k3 = np.round(x / SPAN - 0.5) + 0.5
    X, Y = x - k3 * SPAN, y + 2.45
    d = np.hypot(X, Y) - (SPAN / 2 - 0.80)
    vo = (np.abs(d - 0.28) < 0.30) & (Y > 0) & (n[:, 2] > 0.5)
    vq = np.modf(np.abs(np.arctan2(Y, X) * 8.3) + 9)[0] < 0.12
    c = np.where(vo[:, None], np.where(vq[:, None], rgb("#8E7C70"), rgb("#F0E0C8")), c)
    st = rough(x * 1.4, y * 0.35, z, 3) > 0.62
    c = np.where((st & (y < 1.2))[:, None], c * 0.80, c)
    iv = (rough(x * 1.2 + 4, y * 1.0, z, 3) > 0.60 + 0.05 * (y + 9)) & (y < -3.5)
    c = np.where(iv[:, None], np.where((chance(np.floor(x * 6), np.floor(y * 6)) > 0.5)[:, None], rgb("#C84A30"), rgb("#8A9848")), c)
    base[t] = c[t]
    t = m == LEAFM
    c = leaf_colors(TREES, p, n)
    who, best = np.zeros(len(p), int), np.full(len(p), np.inf)
    for i, tr in enumerate(TREES):
        if tr.kind == "fir":
            continue
        d = np.hypot(x - tr.x, z - tr.z) / tr.s
        who, best = np.where(d < best, i, who), np.minimum(d, best)
    leafy = (c[:, 0] > c[:, 1])[:, None]                         # some trees are red, some golden, some still a little green
    tint = np.array([(1.0, 1.0, 1.0), (0.95, 0.48, 0.65), (1.12, 1.55, 1.2), (0.98, 0.62, 0.7), (0.80, 1.30, 0.8), (1.10, 1.25, 1.0)], F)[(who * 5 + who // 3) % 6]
    base[t] = np.where(leafy, np.clip(c * tint, 0, 1), c)[t]
    t = m == GLASSM
    emit[t] = rgb("#FFC868") * (0.25 if DAY else 1.3)
    t = m == HUTR
    base[t & (np.modf(np.abs(x * 4))[0] < 0.2)] *= 0.7
    return dict(base=base, emit=emit, gloss=np.full(len(x), 0.04, F), thin=np.where(m == LEAFM, 0.35, 0))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = [(far(np.broadcast_to(rgb("#FFF4D4" if DAY else "#F4F0FF") * (1.4 if DAY else V(8.0, 5.6, 2.5)), (len(x), 3))), ok & (np.hypot(x - 12, y - 6.5) < (4.0 if DAY else 3.0)))]
    pal = [("#C0B8CC", "#E4D4D4"), ("#C89A88", "#E8BC98"), ("#B07048", "#E09850")] if DAY else [("#3A4286", "#525AA0"), ("#363670", "#4C4884"), ("#3A2E58", "#54406C")]
    for k, (h, a, w) in enumerate(((0.5, 13.0, 26), (-3.5, 8.0, 15), (-9.0, 6.0, 10))):
        e = h + a * (rough(x / w + 3.1 * k + 3, k * 5.0, 0.0, 4) - 0.25)
        if k == 2:
            e = e + 0.9 * chance(np.floor(x * 1.2)) - 0.8 * np.abs(np.modf(np.abs(x * 1.2) + 90)[0] - 0.5)
        t = rough(x * (0.5 + 0.9 * (k == 2)), y * (0.8 + k), k, 3)
        out.append((far(mix(rgb(pal[k][0]), rgb(pal[k][1]), np.clip(t * 1.8 - 0.4, 0, 1))), ok & (y < e) & (y > -24.5)))
    return layer(out)


LIGHT = dict(sun=(0.42, 0.50, 0.66), warm="#FFE8C0" if DAY else "#A8B4FF", bright=1.12 if DAY else 0.46, cool="#A8B8E0" if DAY else "#4A58B8", dim=0.72 if DAY else 0.56)
pic, cover, wet = shot.take(Scene(parts, surface, [((-33, -11, -14), (33, 0.5, 23.5)), ((-33, 0.3, -14), (33, 2.7, 1.6)), ((-33, 0.3, 1.6), (-14, 4.0, 18)), ((14, 0.3, 1.6), (33, 4.0, 18))], SKY_, water=-8.62, ripple=0.7, deep="#4A7888" if DAY else "#161E50", **LIGHT), far_back)
mask = cover > 0.5
w = (wet > 0.6)[..., None]                                       # the river is clear and blue-green, whatever hangs over it
yy_, xx_ = np.mgrid[0:pic.shape[0], 0:pic.shape[1]].astype(F)
tq = np.array([0.36, 0.60, 0.66] if DAY else [0.12, 0.18, 0.40], F) * (0.86 + 0.28 * rough(xx_ / 7, yy_ / 2.2, 1.0, 3))[..., None]
pic = np.where(w, pic * 0.34 + tq * 0.66, pic)


# ---- the train: an engine with a tall chimney, a tender and red cars, seen from the side
RED, CREAM, ROOFC, BLACK, BRASS, WINDOW, WHEEL, COAL = range(8)
def wheels(x, y, z, at, r=0.32):
    return np.min([np.maximum(np.abs(np.hypot(x - u, y - r) - 0.0) - r, np.abs(np.abs(z) - 0.62) - 0.06) for u in at], 0)
def car(x, y, z):
    yield np.maximum(box(x, y - 1.25, z, 3.05, 0.78, 0.85, 0.05), -9), RED
    yield np.maximum(np.hypot((y - 1.62) / 0.62, z / 0.98) - 1, np.maximum(np.abs(x) - 3.15, 1.98 - y)) * 0.6, ROOFC
    k = np.clip(np.round((x + 0.0) / 0.78), -3, 3)
    yield box(x - k * 0.78, y - 1.48, np.abs(z) - 0.86, 0.26, 0.27, 0.04), WINDOW
    yield np.minimum(box(x, y - 0.92, np.abs(z) - 0.87, 3.06, 0.055, 0.02), box(x, y - 1.92, np.abs(z) - 0.87, 3.06, 0.035, 0.02)), CREAM
    yield np.min([wheels(x, y, z, (-2.3, -1.5, 1.5, 2.3), 0.27), box(x, y - 0.42, z, 2.9, 0.09, 0.55), box(x, y - 0.55, z, 3.45, 0.04, 0.08)], 0), BLACK
def engine(x, y, z):                                             # it runs to the right
    r = np.hypot(y - 1.32, z)
    yield np.min([np.maximum(r - 0.58, np.abs(x - 0.75) - 1.95), box(x + 0.4, y - 0.62, z, 3.1, 0.10, 0.62), np.maximum(np.hypot(x - 2.15, z) - np.interp(y, [1.8, 2.5, 2.75], [0.17, 0.17, 0.29]), np.abs(y - 2.25) - 0.5), np.maximum(np.abs(x - 2.70) - 0.05, r - 0.62)], 0), BLACK
    yield np.minimum(box(x + 2.05, y - 1.55, z, 0.85, 1.0, 0.80, 0.03), box(x - 2.85, y - 0.55, z, 0.08, 0.20, 0.72)), RED
    yield np.maximum(np.hypot((y - 2.30) / 0.42, z / 0.95) - 1, np.maximum(np.abs(x + 2.05) - 1.05, 2.52 - y)) * 0.4, ROOFC
    yield np.minimum(box(x + 1.75, y - 1.92, np.abs(z) - 0.81, 0.30, 0.30, 0.03), box(x + 2.50, y - 1.92, np.abs(z) - 0.81, 0.20, 0.30, 0.03)), WINDOW
    yield np.min([np.maximum(np.hypot(x - 0.95, z) - 0.24, np.abs(y - 1.95) - 0.22), ball(x - 0.95, y - 2.16, z, 0.24, 0.18, 0.24), ball(x + 0.15, y - 1.98, z, 0.19, 0.22, 0.19)] + [np.maximum(np.abs(r - 0.58) - 0.03, np.abs(x - u) - 0.045) for u in (-0.6, 0.5, 1.6)] + [np.maximum(np.hypot(y - 1.95, z) - 0.17, np.abs(x - 2.78) - 0.10)], 0), BRASS
    yield np.min([wheels(x, y, z, (-0.95, 0.15, 1.25), 0.50), wheels(x, y, z, (2.3, -2.2), 0.28)], 0), WHEEL
def tender(x, y, z):
    yield box(x, y - 1.10, z, 1.45, 0.55, 0.80, 0.04), RED
    yield np.minimum(box(x, y - 0.90, np.abs(z) - 0.82, 1.46, 0.05, 0.02), box(x, y - 1.55, np.abs(z) - 0.82, 1.46, 0.04, 0.02)), CREAM
    yield ball(x, y - 1.60, z, 1.25, 0.32, 0.65) + 0.10 * (rough(x * 7, y * 7, z * 7, 2) - 0.5), COAL
    yield np.min([wheels(x, y, z, (-0.95, 0, 0.95), 0.29), box(x, y - 0.45, z, 1.7, 0.08, 0.5)], 0), BLACK
def coat(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D83A34", "#FFE8B8", "#5A5058", "#33303C", "#F0C050", "#5A7090", "#C8483A", "#1E1C24")])[m].copy()
    emit = np.zeros_like(base)
    t = m == WINDOW
    emit[t] = rgb("#FFD880") * (0.30 if DAY else 1.35)
    t = (m == RED) & (np.modf(np.abs(x / 0.78) + 0.5)[0] < 0.05)
    base[t] *= 0.75
    return dict(base=base, emit=emit, gloss=np.where((m == BLACK) | (m == BRASS), 0.5, 0.18))
def shoot(what, half):
    s = Shot(AT, (0, 3.4, 40), 0, 11.0, 34, 1, wide=int(half * 22) + 3)
    a, b, _ = s.take(Scene(what, coat, [((-half, -0.05, -1.0), (half, 2.95, 1.0))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1 if DAY else 1.3)}), None, 4)
    return a, b > 0.5, s.hold
TR = [shoot(engine, 3.35), shoot(tender, 1.75), shoot(car, 3.5)]
sheet = Sheet([(pic, mask)], 90)
toys = Sheet([q[:2] for q in TR], 32)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
layers = [] if DAY else [*stars(90, 8, 0.40)]
from world import clouds as puffs_
clo, cm = puffs_(300, 40, 9, *(("#FFFAF0", "#F8E8D8", "#E0D0D0") if DAY else ("#4A5298", "#3A4084", "#2C326C")), many=3)
cs_ = Sheet([(clo, cm)], 12)
kit.OWN.update(cs_.ink.values())
layers += [dict(q_, moves=[move("x", 24, -10, 10, -10)]) for q_ in cs_.cut(cs_.rows(clo, cm), 2.2, 0.04, AT, (0, -236))]
rows = sheet.rows(pic, mask)
layers += shot.cut(sheet, rows, 0.3)
# the train goes over the bridge, behind its front wall
EVERY = 12
_, ty = shot.spot(0, DECK + 0.10, 0.0)
_, py = shot.spot(0, 2.22, 1.38)
run = [move("x", EVERY, -760, 760, phase=0.30, ease="line")]
off = [0, -5.35 * 11 * C, *[-(10.75 + 7.0 * i) * 11 * C for i in range(3)]]
off = [round(o + 14 * 11 * C, 1) for o in off]
sc = "#FFFFFF" if DAY else "#9AA2D8"
kit.OWN.add(sc)
PUFF = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
for i in range(8):                                               # steam stays behind while the engine runs on
    ph = i / 8
    layers.append(pixels(PUFF, {"x": sc}, C, 0.34, AT, (round(off[0] + 2.15 * 11 * C, 1), round(ty - 2.8 * 11 * C, 1)), moves=[*run, move("x", 2, 0, -150, phase=ph, ease="line"), move("y", 2, 0, -34, phase=ph), move("scale", 2, 0.5, 2.2, phase=ph, ease="line"), move("alpha", 2, (0, 0), (0.06, 0.85), (0.55, 0.45), (1, 0), phase=ph)]))
for i, o in enumerate(off):
    a, b, hold = TR[min(i, 2)]
    layers.append(lone(toys.rows(a, b), toys.ink, C, 0.35, AT, (o, round(ty, 1)), hold, moves=[*run, move("y", 0.5, 0, -0.7, 0, phase=i * 0.23 % 1)]))
# the front wall again, over the wheels
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]]
_, wy = shot.spot(0, 2.22, 1.28)
_, wb = shot.spot(0, 1.20, 1.28)
ro_ = lambda v: int(round(v / C + 112))
from_, to_ = ro_(wy), ro_(wb)
sel = np.zeros_like(mask)
sel[from_ - 3:to_] = True
# only what is stone there: ask the scene
def only(p, n, m):
    d = surface(p, n, m)
    d["emit"] = np.where((m == STONEM)[:, None], np.array([9.0, 0, 9.0], F), d.get("emit", 0))
    return d
s2 = Shot(AT, (0, 5.0, 40), 0, 11.0, 112, 166, wide=490)
q2, c2, _ = s2.take(Scene(lambda x, y, z: ((v, m) for v, m in parts(x, y, z) if m == STONEM), only, [((-33, 1.15, 1.0), (33, 2.7, 1.6))], SKY_, **LIGHT), None, 1)
sel &= c2 > 0.5
layers += shot.cut(sheet, sheet.rows(pic, sel), 0.36)
# leaves come down, light plays on the river
LV = [["..a.b", ".aabb", "aaab.", ".aa.."], [".a.", "aab", "abb", ".b."], ["aa..", "aaab", ".abb"]]
cs = (("#E8742A", "#FFB04A"), ("#C8402A", "#F07A3A"), ("#E0A52E", "#FFD868")) if DAY else (("#7A4A58", "#A8706A"), ("#8A5A50", "#B08468"))
kit.OWN.update([v for q in cs for v in q])
r = np.random.RandomState(6)
for i in range(13):
    T_ = (12, 8, 12, 24)[i % 4]
    ph = round(r.rand(), 3)
    a, b = cs[i % len(cs)]
    layers.append(pixels(LV[i % 3], {"a": a, "b": b}, C * (0.8 + 0.5 * r.rand()), 0.6, AT, (round(r.uniform(-190, 150), 1), 0), moves=[move("y", T_, -170, 260, phase=ph, ease="line"), move("x", T_, 0, 60, phase=ph, ease="line"), move("x", T_ / (3 if T_ < 24 else 6), -14, 14, -14, phase=round(r.rand(), 2)), move("turn", T_ / (3 if T_ < 24 else 6), -60, 60, -60, phase=round(r.rand(), 2)), move("alpha", T_, (0, 0), (0.10, 1), (0.88, 1), (1, 0), phase=ph)]))
gc = "#FFF8E0" if DAY else "#A8B8F8"
kit.OWN.add(gc)
for i in range(9):
    z = r.uniform(2, 17)
    a, b = shot.spot(2.5 * math.sin(z * 0.22) + 1.0 + r.uniform(-1.3, 1.3), -8.6, z)
    layers.append(pixels(["x" * int(r.randint(2, 6))], {"x": gc}, C, 0.32, AT, (round(a, 1), round(b, 1)), moves=[move("alpha", 4, 0, 0.85, 0, phase=round(r.rand(), 2))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#8CB4D0", "#B8D0D8", "#E8DCCC", "#FBE4C0"] if DAY else ["#0C1234", "#1C2660", "#3A4488", "#5A5A98"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.45, 0.56], L, still=2.4)
