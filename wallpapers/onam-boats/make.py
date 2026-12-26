"""Writes live.json: Onam: a snake boat with its high stern on the backwaters, a carpet of flowers and brass lamps on the bank. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import clouds as puffs

def frond(x, y, z, at, turn, long, up, wide=0.42):
    """One palm leaf from `at`: it rises by `up` and bends down under its own weight; cut into narrow leaflets."""
    X, Z = spin(x - at[0], z - at[2], turn)
    Y = y - at[1]
    u = np.clip(X / long, 0, 1)
    line = long * (up * u - (up + 0.55) * u * u * 0.8)
    v = np.abs(Z)
    w = wide * np.sin(np.pi * np.clip(0.10 + 0.88 * u, 0, 1)) ** 0.7
    k = np.modf(np.abs(X - v * 0.9 + 9) / 0.115)[0] - 0.5
    leaf_ = np.maximum(np.maximum(np.abs(Y - line + v * 0.55) - 0.012, v - w), (np.abs(k) - 0.33 + 0.12 * v / wide) * 0.115)
    rib = np.maximum(np.hypot(Y - line, Z) - 0.022, 0)
    d = np.minimum(leaf_, rib)
    return np.maximum(d, np.maximum(-X, X - long)) * 0.6


L = 24
shot = Shot((0.5, 0.765), (0, 2.6, 15), 0, 38, 200, 130)
BANK, HULL, BRASS, SEAT, LEAF, TRUNK, HUT, TILE, PETALS, UMB, FAR, FRUIT = range(12)
PALMS = [(-2.35, -7.6, 4.3, 7), (2.75, -8.2, 4.9, -8), (-4.4, -8.4, 5.2, -4), (4.6, -7.6, 4.3, 6), (0.75, -9.4, 4.4, 5), (-7.6, -8, 4.6, 6), (7.6, -8.2, 5.0, -6), (-1.0, -9.8, 4.9, -6), (10.5, -8, 4.6, 5), (-10.8, -8, 5.0, -5)]
TURN = 24
LAMPS = [(-1.75, 5.1), (1.75, 5.1)]


def boat(x, z):
    """Along the boat (the stern is at +), and across it."""
    return spin(x - 0.2, z + 1.2, TURN)


def rise(u):
    return 0.40 + 2.55 * np.clip((u - 0.6) / 1.9, 0, 1.12) ** 2.3 + 0.42 * np.clip((-u - 5.5) / 2.5, 0, 1) ** 2


def parts(x, y, z):
    yield np.minimum(box(x, y + 0.02, z - 7.6, 30, 0.16, 3.4, 0.05) - 0.02 * rough(x * 2, z * 2), 9), BANK
    yield y - 0.35 - 0.25 * rough(x * 0.7, z * 0.7) + 0.9 * step(-7.4, -6.2, z + 0.4 * np.sin(x)), FAR
    U, V_ = boat(x, z)
    top = rise(U)
    half = 0.46 * np.clip(1 - np.clip((U - 0.2) / 2.5, 0, 1) ** 1.6 * 0.80, 0, 1) * np.clip(1 - np.clip((-U - 5) / 3.2, 0, 1) ** 2, 0.05, 1)
    keel = -0.22 + (top - 0.55) * np.clip((U - 0.6) / 1.9, 0, 1) ** 0.9
    deep = np.clip((y - keel) / np.maximum(top - keel, 0.1), 0, 1)
    hull = np.maximum(np.maximum(np.abs(V_) - half * (0.35 + 0.65 * deep ** 0.6), y - top), np.maximum(keel - y, np.maximum(U - 2.62, -8 - U)))
    inside = np.maximum(np.maximum(np.abs(V_) - half + 0.07, 0.16 - y), np.maximum(U - 1.0, -7.4 - U))
    yield np.maximum(hull, -inside) * 0.62, HULL
    rim = np.maximum(np.hypot(np.abs(V_) - half, y - top) - 0.030, np.maximum(U - 2.6, -8 - U)) * 0.6
    # brass on the stern: bosses in a row, a crest at its tip
    k = np.round(np.clip((U - 0.9) / 0.27, 0, 6))
    uu = 0.9 + 0.27 * k
    b = ball(U - uu, y - rise(uu) + 0.17, np.abs(V_) - 0.46 * np.clip(1 - np.clip((uu - 0.2) / 2.5, 0, 1) ** 1.6 * 0.80, 0, 1) * 0.92, 0.060)
    tip = np.minimum(ball(U - 2.60, y - 3.08, V_, 0.10, 0.13, 0.10), np.minimum(ball(U - 2.68, y - 3.27, V_, 0.065), stick(U, y, V_, (2.68, 3.27, 0), (2.74, 3.50, 0), 0.03, 0.008)))
    yield np.minimum(np.minimum(rim, b * 0.8), tip), BRASS
    yield np.maximum(np.maximum(np.abs(np.modf(np.abs(U + 40) / 0.62)[0] - 0.5) * 0.62 - 0.06, np.abs(y - 0.33) - 0.03), np.maximum(np.abs(V_) - half + 0.04, np.maximum(U - 0.8, -7 - U))) * 0.7, SEAT
    # a silk umbrella amidships
    X, Z = U + 1.5, V_
    q, t = np.hypot(X, Z), np.arctan2(Z, X)
    dome = np.sqrt(np.clip(1 - (q / 0.80) ** 2, 0, 1)) * 0.42
    yield np.minimum(np.maximum(np.abs(y - 2.0 - dome) - 0.025, q - 0.80) * 0.55, np.maximum(np.abs(q - 0.79) - 0.02, np.abs(y - 1.92 + 0.02 * np.sin(t * 14)) - 0.10) * 0.8), UMB
    yield np.minimum(np.maximum(q - 0.022, np.abs(y - 1.25) - 1.0), turned(q, y - 2.42, [(0, 0.05), (0.06, 0.05), (0.16, 0.012)])), BRASS
    # houses with tiled roofs under the palms
    h, r = None, None
    for a, b_, w in ((-0.9, -8.6, 1.15), (4.6, -9.2, 1.2), (-5.8, -9.0, 1.2)):
        X, Z = np.abs(x - a), z - b_
        e = box(X, y - 0.85, Z, w * 0.8, 0.60, 0.7, 0.01)
        h = e if h is None else np.minimum(h, e)
        e = np.maximum(np.maximum((y - 1.35) * 0.80 + np.maximum(np.abs(Z) * 0.62, (X - w * 0.45) * 0.62) - 0.42, 1.28 - y), np.maximum(X - w, np.abs(Z) - 0.98))
        r = e if r is None else np.minimum(r, e)
    yield h, HUT
    yield r - 0.012 * np.sin(x * 40), TILE
    d, t_ = None, None
    for i, (a, b_, hh, lean) in enumerate(PALMS):
        k = math.sin(math.radians(lean)) * 0.45
        X = x - a - k * np.clip(y, 0, 9) ** 1.4
        e = np.maximum(np.hypot(X, z - b_) - 0.13 - 0.02 * np.abs(np.modf(np.abs(y) / 0.20)[0] - 0.5) * 2 + 0.008 * y, y - hh)
        t_ = e if t_ is None else np.minimum(t_, e)
        cx = a + k * hh ** 1.4
        near = np.maximum(np.hypot(np.hypot(x - cx, y - hh), z - b_) - 2.2, 0.3)
        w = near < 0.8
        e = np.array(near)
        if w.any():
            v = np.full(int(w.sum()), 9.0)
            for j in range(11):
                v = np.minimum(v, frond(x[w], y[w], z[w], (cx, hh - 0.05, b_), j * 137.5 + i * 40, 1.5 + 0.4 * float(chance(j, i)), (0.9, 0.4, 0.0)[j % 3], 0.36))
            for j in range(4):
                v = np.minimum(v, ball(x[w] - cx - 0.17 * math.cos(j * 1.6), y[w] - hh + 0.18, z[w] - b_ - 0.17 * math.sin(j * 1.6), 0.13))
            e[w] = v
        d = e if d is None else np.minimum(d, e)
    yield t_, TRUNK
    yield d, LEAF
    # the flower carpet on the bank, and two standing lamps
    yield np.maximum(np.hypot(x, z - 6.25) - 1.12, np.abs(y - 0.165) - 0.025 - 0.012 * chance(np.floor(x * 30), np.floor(z * 30))), PETALS
    l = None
    for a, b_ in LAMPS:
        q = np.hypot(x - a, z - b_)
        e = turned(q, y - 0.14, [(0, 0.24), (0.05, 0.25), (0.10, 0.10), (0.22, 0.05), (0.40, 0.045), (0.46, 0.09), (0.52, 0.045), (0.90, 0.04), (0.98, 0.10), (1.03, 0.24), (1.07, 0.26), (1.09, 0.10), (1.20, 0.05), (1.28, 0.08), (1.40, 0.02), (1.44, 0.006)])
        l = e if l is None else np.minimum(l, e)
    yield l, BRASS


RINGS = ["#FFFFFF", "#8A2AA8", "#FFC020", "#E8303A", "#FF8A1E", "#FFF0D0", "#3A9A4A", "#FFC020", "#E83A7A", "#FF7A1E"]


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B88458", "#3A2420", "#F4BE50", "#8A5A38", "#4E9A3C", "#9A8066", "#F4E8D4", "#C8593A", "#FFFFFF", "#D8203A", "#5E9A48", "#8A6A38")])[m].copy()
    b = m == BANK
    base = np.where(b[:, None], mix(rgb("#B88458"), rgb("#7A9A48"), step(0.5, 0.62, rough(x * 0.9, z * 0.9, 5.0))) * (0.76 + 0.4 * rough(x * 6, z * 6) + 0.1 * chance(np.floor(x * 26), np.floor(z * 14)))[:, None], base)
    f = m == PETALS
    X, Z = x, z - 6.25
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    k8 = np.abs(np.modf(np.abs(a / 6.28319 * 8 + 16))[0] - 0.5) * 2
    k16 = np.abs(np.modf(np.abs(a / 6.28319 * 16 + 32))[0] - 0.5) * 2
    e = np.array([0.10, 0.20, 0.20 + 0.0, 0.46, 0.52, 0.60, 0.80, 0.90, 1.0, 1.2])
    q = np.where(r < 0.09, 2, np.where(r < 0.17, 1, np.where(r < 0.22 + 0.22 * (1 - k8), 0, np.where(r < 0.47, 3, np.where(r < 0.53, 5, np.where(r < 0.58 + 0.20 * (1 - k16), 7, np.where(r < 0.80, 6, np.where(r < 0.87, 0, np.where(r < 0.98, 4, 8)))))))))
    pal = np.stack([rgb(c) for c in RINGS])
    base = np.where(f[:, None], pal[q] * (0.72 + 0.5 * chance(np.floor(x * 30), np.floor(z * 30)))[:, None], base)
    h = m == HULL
    U, V_ = boat(x, z)
    base = np.where(h[:, None], base * (0.8 + 0.5 * rough(U * 1.4, y * 9, V_ * 9, 3))[:, None], base)
    top = rise(U)
    line = h & (np.abs(y - top + 0.30) < 0.018) & (U > 0.4) | h & (np.abs(y - top + 0.08) < 0.016)
    base = np.where(line[:, None], rgb("#F0C050"), base)
    t = m == TILE
    base = np.where(t[:, None], base * (0.72 + 0.45 * (np.modf(np.abs(y * 7 + 0.3 * np.sin(x * 40)))[0]) + 0.2 * chance(np.floor(x * 9), np.floor(y * 7)))[:, None], base)
    d = (m == HUT) & (n[:, 2] > 0.6) & (np.abs(np.modf(np.abs(x + 20) / 0.62)[0] - 0.5) < 0.17) & (y < 1.15)
    base = np.where(d[:, None], rgb("#6A4434"), base)
    l = m == LEAF
    base = np.where(l[:, None], base * (0.65 + 0.7 * rough(x * 3, z * 3, y * 3))[:, None], base)
    g = m == FAR
    base = np.where(g[:, None], base * (0.65 + 0.7 * rough(x * 2.5, y * 4, z * 2.5))[:, None], base)
    u = m == UMB
    X, Z = U + 1.5, V_
    a = np.arctan2(Z, X)
    q = np.hypot(X, Z)
    gold = (np.abs(np.modf(np.abs(a / 6.28319 * 10 + 20))[0] - 0.5) > 0.46) | (np.abs(q - 0.62) < 0.02) | (np.abs(q - 0.35) < 0.015) | (y < 1.99) & (np.modf(np.abs(a + 9) * 9)[0] < 0.6)
    base = np.where((u & gold)[:, None], rgb("#FFD860"), base)
    return dict(base=base, metal=(m == BRASS) * 0.9, gloss=h * 0.55 + u * 0.3, thin=l * 0.5 + u * 0.35)


sky = fade([(0, "#FFF2D4"), (0.15, "#D0ECEC"), (0.45, "#7CC4E0"), (1, "#3A94CC")])
scene = Scene(parts, surface, [((-26, -0.3, 4.1), (26, 0.22, 11.5)), ((-14, -0.1, -13), (14, 1.1, -5.6)), ((-7.6, 0, -10.6), (6.6, 2.1, -7.4)), ((-13, 0, -11.8), (13, 7.2, -5.6)), ((-8.2, -0.3, -2.8), (3.2, 3.7, 3.8)), ((-2.1, 0, 4.8), (2.1, 1.65, 5.4))], sky, sun=(0.50, 0.60, 0.56), warm="#FFECC4", bright=1.3, cool="#90B4E4", dim=0.68, water=0.0, deep="#1E6A62", ripple=0.9, steps=130)


def back(o, d):
    x, y, ok = far_away(d)
    return layer([(rgb("#9CC4C0"), ok & (y > 0) & (y < 3.6 + 3.4 * rough(x * 0.06, 1.0))), (rgb("#6EA088") * (0.8 + 0.4 * rough(x * 0.8, y * 0.8))[:, None], ok & (y > 0) & (y < 1.6 + 2.0 * rough(x * 0.13, 4.0)))])


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90, keep=("#8A2AA8",))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
glitter = []
pool = np.argwhere((wet > 0.9) & (np.abs(np.arange(shot.wide) - shot.wide / 2)[None] < 190))
for i in range(24):
    b, a = pool[int(chance(i, 7.0) * len(pool))]
    glitter.append(pixels(["xxx"] if i % 3 else ["x"], {"x": "#FFFFFF"}, shot.cell, 0.45, shot.at, (round((a - shot.wide / 2) * shot.cell, 1), round((b - shot.up) * shot.cell, 1)), moves=[move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.12, 0.9), (0.3, 0), (1, 0), phase=i * 0.381 % 1), move("x", 8, -3, 3, -3, phase=i * 0.2 % 1)]))
fire = []
for i, (a, b) in enumerate(LAMPS):
    for j, dx in enumerate((-0.19, 0.19)):
        x, y = shot.spot(a + dx, 1.22, b)
        fire += burning(shot.at, (round(x, 1), round(y, 1)), shot.cell * 0.6, 0.55, (i * 0.29 + j * 0.4) % 1, 0.6, 1.0)
heron = [["..x.....x..", "...x...x...", "....xxx....", ".....x....."], ["...........", ".xx.....xx.", "...xxxxx...", ".....x....."], ["...........", "....xxx....", "..xxxxxxx..", ".x...x...x."], ["...........", ".xx.....xx.", "...xxxxx...", ".....x....."]]
birds = [l for p, y in ((0, -300), (0.03, -314), (0.06, -290)) for l in frames(heron, {"x": "#FFFFFF"}, shot.cell, 1.2, 0.3, shot.at, (0, y), moves=[move("x", 24, -240, 240, phase=p, ease="line"), move("y", 12, 0, -10, 0, phase=p)])]
# clouds that drift once round in 24 s
white, there = puffs(200, 40, 5, *(("#4A5A86", "#3E4C76", "#2E3A62") if MOOD == "night" else ("#FFFFFF", "#F2F4F6", "#C8D4E2")), many=2)
sky_ = Sheet([(white, there)], 10)
drift = sky_.cut(sky_.rows(white, there), 2.2, 0.05, shot.at, (0, -318), most=250, lap=0, tile=True, moves=[move("x", 24, 0, 440, ease="line")])
write(__file__, [*drift, *birds, *layers, *glitter, *fire, shot.under("#A87C50")], ["#3288C4", "#74BCDC", "#C4E6E8", "#FFF2D4"], [0, 0.36, 0.58, 0.70], L, still=3)
