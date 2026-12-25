"""Writes live.json: May Day: a flower-crowned pole on a village green, dancers who weave colored ribbons around it, cottages and blossoming hawthorn. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.76), (0, 3.9, 15), 0, 37, 215, 112, wide=430)
GRASS_, POLE, WREATH, LEAFS, WALLS, THATCH, BEAM, GLASS_, DOOR_, TRUNK, CROWN, HEDGE_ = range(12)
TOP = (0.0, 5.05, -0.6)
r = np.random.RandomState(3)
CROWN_ = [(0.62 * math.cos(6.28319 * i / 16), 4.78 + 0.05 * (i % 2), -0.6 + 0.62 * math.sin(6.28319 * i / 16), i) for i in range(16)] + [(0.17 * math.cos(2.4 * i), 5.16 + 0.10 * (i % 3), -0.6 + 0.17 * math.sin(2.4 * i), 20 + i) for i in range(9)]
CR = np.array(CROWN_, F)
HOUSES = [(-4.6, -5.2, 1.7, 1.25, 12), (4.9, -5.6, 1.9, 1.35, -14)]
TREES = [(-2.3, -7.2, 1.15), (2.2, -7.8, 1.2), (-7.4, -4.0, 1.2), (7.6, -4.2, 1.2), (0.2, -9.0, 1.1)]


def parts(x, y, z):
    yield y - 0.03 * (rough(x * 1.4, z * 1.4) - 0.5), GRASS_
    yield tube(np.hypot(x, z + 0.6), y - 2.5, 0.075, 2.5), POLE
    i = ((x[:, None] - CR[:, 0]) ** 2 + (y[:, None] - CR[:, 1]) ** 2 + (z[:, None] - CR[:, 2]) ** 2).argmin(1)
    q = CR[i]
    a = np.arctan2(y - q[:, 1], x - q[:, 0])
    yield (np.sqrt((x - q[:, 0]) ** 2 + (y - q[:, 1]) ** 2 + (z - q[:, 2]) ** 2) - 0.115 - 0.03 * np.cos(a * 5)) * 0.8, WREATH
    rr = np.hypot(x, z + 0.6)
    yield np.minimum(np.hypot(rr - 0.60, y - 4.72) - 0.085 - 0.04 * np.sin(np.arctan2(z + 0.6, x) * 22), np.minimum(np.maximum(np.minimum(np.abs(x), np.abs(z + 0.6)) - 0.02, np.maximum(rr - 0.6, np.abs(y - 4.72) - 0.02)), ball(x, y - 5.05, z + 0.6, 0.16, 0.14, 0.16))), LEAFS
    w = t = b = g = d = None
    for u, v, a, h, s in HOUSES:
        X, Z = spin(x - u, z - v, s)
        k = box(X, y - h / 2, Z, a, h / 2, 1.0, 0.02)
        gable = np.maximum(np.maximum(np.abs(Z) * 0.75 + (y - h) * 0.66 - 0.75, np.abs(X) - a + 0.02), h - 0.1 - y)
        k = np.minimum(k, gable)
        roof = np.maximum(np.abs(np.abs(Z) * 0.75 + (y - h) * 0.66 - 0.86 - 0.02 * np.sin(X * 20)) - 0.10, np.maximum(np.abs(X) - a - 0.18, h - 0.32 - y)) * 0.9
        roof = np.minimum(roof, box(X - a * 0.55, y - h - 1.25, Z, 0.17, 0.42, 0.17, 0.02) + 0.0)
        bm = np.min([np.maximum(np.abs(X - q_) - 0.05, np.maximum(np.abs(Z - 1.0) - 0.03, np.abs(y - h / 2) - h / 2)) for q_ in (-a + 0.05, -a / 3, a / 3, a - 0.05)] + [np.maximum(np.abs(y - q_) - 0.045, np.maximum(np.abs(Z - 1.0) - 0.03, np.abs(X) - a)) for q_ in (h - 0.05, 0.08, h * 0.52)], 0)
        gl = np.min([box(X - q_, y - h * 0.72, Z - 1.0, 0.24, 0.19, 0.04) for q_ in (-a * 0.66, a * 0.66)], 0)
        dr = box(X, y - 0.48, Z - 1.0, 0.24, 0.48, 0.045)
        w, t, b, g, d = (k, roof, bm, gl, dr) if w is None else (np.minimum(w, k), np.minimum(t, roof), np.minimum(b, bm), np.minimum(g, gl), np.minimum(d, dr))
    yield w, WALLS
    yield t, THATCH
    yield b, BEAM
    yield g, GLASS_
    yield d, DOOR_
    t = c = None
    for u, v, s in TREES:
        d = stick(x, y, z, (u, 0, v), (u + 0.1, 1.3 * s, v), 0.15 * s, 0.09 * s)
        e = np.min([ball(x - u - a * s, y - b_ * s, z - v - c_ * s, k * s) for a, b_, c_, k in ((0, 1.95, 0, 0.80), (-0.62, 1.60, 0.1, 0.55), (0.62, 1.66, 0.0, 0.58), (0.1, 2.5, 0, 0.50))], 0)
        t, c = (d, e) if t is None else (np.minimum(t, d), np.minimum(c, e))
    yield t, TRUNK
    yield (c + 0.34 * (rough(x * 3.6, y * 3.6, z * 3.6, 3) - 0.5)) * 0.7, CROWN
    yield (box(x, y - 0.28, z + 7.6, 9.5, 0.30, 0.25, 0.1) + 0.25 * (rough(x * 4, y * 4, z * 4, 3) - 0.5)) * 0.7, HEDGE_


RIB = ("#E83A5A", "#F8C030", "#3A9AE0", "#52B85A", "#9A5CD8", "#F47A30")


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6AB048", "#F4ECDC", "#F0607E", "#3E8A3C", "#F4E8D0", "#C8A05A", "#6A4630", "#A8D0E4", "#3A7A9A", "#7A5A44", "#F4DCE4", "#4E9A48")])[m].copy()
    emit = np.zeros_like(base)
    g = m == GRASS_
    c = mix(rgb("#519A3A"), rgb("#A8D85C"), rough(x * 1.4, z * 1.4, 0.0, 4)) * (0.84 + 0.28 * chance(np.floor(x * 18), np.floor(z * 10)))[:, None]
    k = chance(np.floor(x * 13), np.floor(z * 8), 5.0)
    c = np.where((k < 0.035)[:, None], np.where((k < 0.018)[:, None], rgb("#FFFFFF"), rgb("#FFE04A")), c)
    ring_ = np.abs(np.hypot(x / 1.05, z + 0.6) - 2.75) < 0.34
    c = np.where((ring_ & (k > 0.035))[:, None], c * V(0.90, 0.90, 0.80), c)
    base = np.where(g[:, None], c, base)
    q = m == POLE                                                # woven ribbons on the pole, tighter where they start
    a = np.arctan2(z + 0.6, x) / 6.28319
    w = np.floor(np.modf(np.abs(y * 1.5 + a + 20))[0] * 6).astype(int)
    w2 = np.floor(np.modf(np.abs(y * 1.5 - a + 20))[0] * 6).astype(int)
    over = np.modf(np.abs(y * 9 + 0.5 * w))[0] < 0.5
    base = np.where((q & (y > 2.55))[:, None], np.stack([rgb(c) for c in RIB])[np.where(over, w, w2) % 6], base)
    f = m == WREATH
    if f.any():
        i = ((x[f][:, None] - CR[:, 0]) ** 2 + (y[f][:, None] - CR[:, 1]) ** 2 + (z[f][:, None] - CR[:, 2]) ** 2).argmin(1)
        R_ = np.sqrt((x[f] - CR[i, 0]) ** 2 + (y[f] - CR[i, 1]) ** 2)
        base[f] = np.where((R_ < 0.045)[:, None], rgb("#FFE060"), np.stack([rgb(c) for c in ("#F0507A", "#FFFFFF", "#F8C030", "#F898B8", "#8A9CF4")])[CR[i, 3].astype(int) % 5])
    t = m == THATCH
    base = np.where(t[:, None], base * (0.66 + 0.55 * rough(x * 14, y * 3.0, z * 3.0, 3))[:, None] * np.where(np.modf(np.abs(y * 2.6))[0] < 0.08, 0.7, 1)[:, None], base)
    base = np.where((t & (np.abs(n[:, 1]) < 0.2) & (y > 2.0))[:, None], rgb("#A8604A") * (0.7 + 0.4 * blocks(p, n, 0.16, 0.08))[:, None], base)
    c = m == CROWN                                               # hawthorn: green leaves under white and rose blossom
    fl = rough(x * 9, y * 9, z * 9, 2)
    base = np.where(c[:, None], np.where((fl > 0.47)[:, None], mix(rgb("#F0B0C8"), rgb("#FFFFFF"), chance(np.floor(x * 12), np.floor(y * 12), np.floor(z * 12))), rgb("#5A9A4A")), base)
    h = m == HEDGE_
    base = np.where(h[:, None], base * (0.62 + 0.75 * rough(x * 8, y * 8, z * 8, 3))[:, None], base)
    gl = m == GLASS_
    if kit.MOOD == "night":
        emit = np.where(gl[:, None], rgb("#FFC060") * 1.0, emit)
    return dict(base=base, emit=emit, gloss=np.where(gl | q, 0.4, 0.02))


NIGHT_ = kit.MOOD == "night"
SKY_ = fade([(0, "#EAF2F0"), (0.35, "#8ACAF0"), (1, "#3486D4")])
scene = Scene(parts, surface, [((-0.95, 0.0, -1.5), (0.95, 5.6, 0.4)), ((-9.6, -0.05, -10.5), (9.6, 4.2, -2.9)), ((-9.6, -0.05, -3.0), (9.6, 0.05, 11.0))], SKY_, sun=(-0.48, 0.62, 0.60), warm="#FFF0D0", bright=1.25, cool="#A8C4F0", dim=0.82, lamps=[((-2.4, 1.6, 2.2), "#FFA850", 2.2), ((2.4, 1.6, 2.2), "#FFA850", 2.2), ((0, 3.6, 0.8), "#FFB868", 1.6)] if NIGHT_ else [])


def back(o, d):
    x, y, ok = far_away(d)
    pics = []
    for k, (b, a, u, v) in enumerate(((0.5, 5.0, "#A0C4C8", "#C8DCC8"), (-4.0, 4.0, "#74AC5E", "#BCD878"))):
        t = b + a * (rough(x / 14 + 5 * k + 1, k * 2.0, 0.0, 4) - 0.36) * 2
        c = mix(rgb(u), rgb(v), rough(x * 0.4, y * 0.9 + k, 0.0, 4))
        if k:                                                    # hedges between the fields
            c = np.where((np.abs(np.modf(np.abs(x / 7 + y * 0.35 + 20))[0] - 0.5) > 0.47)[:, None], rgb("#4E8A48"), c)
        pics.append((far(c), ok & (y < t)))
    return layer(pics)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
C = shot.cell
rows = sheet.rows(pic, mask)
layers = [] if not NIGHT_ else [*stars(60, 12, 0.38)]
layers += shot.cut(sheet, rows, 0.3)
if NIGHT_:
    for x_ in (-2.4, 2.4):
        a, b = shot.spot(x_, 0.0, 2.6)
        layers += halo(shot.at, [(round(a, 1), round(b - 60, 1), 90)], "#FFA850", 0.28, every=3, levels=4)
        layers.append(pixels(["xx"] * 32, {"x": "#6A4630"}, C, 0.44, shot.at, (round(a, 1), round(b, 1)), (0.5, 1)))
        layers += burning(shot.at, (round(a, 1), round(b - 52, 1)), C, 0.9, phase=x_ % 1)
# ---- six dancers go around; each holds a ribbon that hangs from the crown
SETS = [("#F8F4EC", RIB[0], "#8A4A2A", "#F4C8A4"), ("#4A88C8", RIB[1], "#2A1E1A", "#A8703E"), ("#F8E8A0", RIB[2], "#C88A3A", "#F0C09A"), ("#C85A6A", RIB[3], "#3A2418", "#C88A62"), ("#A8D8C0", RIB[4], "#6A3A20", "#F0C8A8"), ("#E8B0C8", RIB[5], "#1E1618", "#7A4A2E")]


def dancer(front, step_, robe, sash, hair, skin):
    s = Person((0, 0, 0), 62 if front else 118, 1.0, robe=robe, sash=sash, hair=hair, skin=skin, long_hair=True, lean=5, hands=((-0.30, 1.52, 0.18), (0.24, 1.00 + 0.14 * step_, 0.26)), hat="band")
    s.c[HAT] = "#F8A8C0"
    def f(p, n, m):
        base = np.ones((len(p), 3), F)
        dress([s], p, m, base, 0.07)
        return dict(base=base)
    v = Shot(shot.at, (0, 2.6, 15), 0, 37, 66, 5, wide=44)
    a, b, _ = v.take(Scene(lambda x, y, z: s.parts(x, y, z), f, [((-0.8, -0.05, -0.8), (0.8, 2.0, 0.8))], SKY_, sun=(-0.48, 0.62, 0.60), warm="#FFF0D0", bright=1.15, cool="#A8C4F0", dim=0.82))
    return a, b > 0.5


PICS = [[dancer(True, 0, *c), dancer(True, 1, *c), dancer(False, 0, *c)] for c in SETS]
ds = Sheet([p for q in PICS for p in q], 36)
kit.OWN.update(ds.ink.values())
MANY = 6
KS = [k / 16 for k in range(17)]
way = lambda t: (2.85 * math.cos(6.28319 * t), -0.6 + 2.60 * math.sin(6.28319 * t))
P = [shot.spot(way(k)[0], 0.0, way(k)[1]) for k in KS]
Z_ = [15 / (15 - way(k)[1]) for k in KS]
P[-1], Z_[-1] = P[0], Z_[0]
tx, ty = shot.spot(0, 4.62, -0.6)
hand = lambda i, k: (P[k][0] + (-0.30 if 0 else 0.0), P[k][1] - 1.50 * 37 * C * Z_[k])
FRONT, BACK_ = [], []
for i in range(MANY):
    ph = i / MANY
    # the ribbon: a band of dots from the crown to the hand; it turns and stretches as the dancer goes around
    ang, lng = [], []
    for k in range(17):
        hx, hy = hand(i, k)
        ang.append(math.degrees(math.atan2(hx - tx, hy - ty)) * -1)
        lng.append(math.hypot(hx - tx, hy - ty))
    top = max(lng)
    n = 82
    rib = [("." * (2 + round(1.4 * math.sin(math.pi * j / n) * math.sin(j / n * 7))) + ("xx" if j % 9 else "xy")).ljust(7, ".") for j in range(n)]
    cell_ = top / n
    q = pixels(rib, {"x": RIB[i], "y": "#FFFFFF"}, round(cell_, 4), 0.40, shot.at, (round(tx, 1), round(ty, 1)), moves=[move("x", 24, *[(k, round((hand(i, j)[0] - tx) / 2, 1)) for j, k in enumerate(KS)], phase=ph, ease="line"), move("y", 24, *[(k, round((hand(i, j)[1] - ty) / 2, 1)) for j, k in enumerate(KS)], phase=ph, ease="line"), move("turn", 24, *[(k, round(a, 2)) for k, a in zip(KS, ang)], phase=ph, ease="line"), move("scale", 24, *[(k, round(l / top, 4)) for k, l in zip(KS, lng)], phase=ph, ease="line")])
    see = lambda f: move("alpha", 24, *([(0, 1), (0.5, 0), (1, 0)] if f else [(0, 0), (0.5, 1), (1, 1)]), phase=ph, ease="step")
    beat = lambda u: move("alpha", 1.5, *([(0, 1), (0.5, 0), (1, 0)] if u == 0 else [(0, 0), (0.5, 1), (1, 1)]), phase=(i % 2) * 0.5, ease="step")
    a = [ds.rows(*z) for z in PICS[i]]
    a = [[w[::-1] for w in z] for z in a]
    BACK_ += [dict(q, moves=q["moves"] + [see(False)], depth=0.34), stroll(lone(a[2], ds.ink, C, 0.35, shot.at, (0, 0), (0.5, 66 / 71)), 24, KS, P, Z_, ph, [see(False)])]
    FRONT += [stroll(lone(a[0], ds.ink, C, 0.45, shot.at, (0, 0), (0.5, 66 / 71)), 24, KS, P, Z_, ph, [see(True), beat(0)]), stroll(lone(a[1], ds.ink, C, 0.45, shot.at, (0, 0), (0.5, 66 / 71)), 24, KS, P, Z_, ph, [see(True), beat(1)]), dict(q, moves=q["moves"] + [see(True)], depth=0.46)]
mid = 430 // 2
pole = ["." * (mid - 26) + "".join(c if (abs(i + 0.5 - 26) < 3.2 and j > 215 - 5.2 * 36 * 0.90 and j < 220) or j < 215 - 158 else "." for i, c in enumerate(r[mid - 26:mid + 26])) + "." * (430 - mid - 26) for j, r in enumerate(rows)]
pole = [w if any(m_) or True else w for w, m_ in zip(pole, mask)]
layers += BACK_ + shot.cut(sheet, pole, 0.38) + FRONT
for i in range(10):                                              # hawthorn petals
    ph, t = i * 0.618 % 1, (12, 8)[i % 2]
    layers.append(pixels(["xx"] if i % 2 else [".x", "xx"], {"x": "#FFFFFF" if i % 2 else "#F8C0D4"}, C * 0.9, 0.6, shot.at, (round(-200 + 380 * ((i * i * 0.382 + 0.1) % 1), 1), -170), moves=[move("y", t, 0, 330, phase=ph, ease="line"), move("x", t, 0, 40, 16, 62, phase=ph), move("alpha", t, (0, 0), (0.1, 1), (0.88, 1), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#3486D4", "#6EB2E8", "#B4DCF2", "#EAF2F0"], [0, 0.32, 0.50, 0.62], L, still=2.4)
