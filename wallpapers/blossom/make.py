"""Writes live.json: A cherry branch in full bloom in front of a pale mountain and a lake; petals drift by on the wind. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#F8D8E0"), (1, "#8AB8E0")]) if DAY else fade([(0, "#4A4488"), (1, "#141C50")])
LIGHT = dict(sun=(-0.42, 0.66, 0.62), warm="#FFF4E8" if DAY else "#B8BCFF", bright=1.15 if DAY else 0.72, cool="#E0D8F4" if DAY else "#4A50A8", dim=0.95)

shot = Shot((0.5, 0.62), (0, 0, 14), 0, 46, 190, 186, wide=440)
BARK, FLOWER, BUD, CENTER = range(4)
r_ = np.random.RandomState(21)
# the branch grows from the right edge to the left; twigs leave it, flowers sit on them in bunches
MAIN = [(6.4, 1.3, -0.2), (4.4, 0.75, 0.0), (2.9, 0.95, 0.2), (1.5, 0.35, 0.1), (0.3, 0.55, 0.3), (-0.8, 0.10, 0.2), (-1.7, 0.25, 0.3), (-2.5, -0.05, 0.2)]
WOOD = [(MAIN[i], MAIN[i + 1], 0.27 - 0.033 * i, 0.27 - 0.033 * (i + 1)) for i in range(len(MAIN) - 1)]
TW = [((2.9, 0.95, 0.2), (2.2, 1.9, 0.5)), ((1.5, 0.35, 0.1), (0.9, -0.75, 0.5)), ((0.3, 0.55, 0.3), (-0.2, 1.45, 0.4)), ((-0.8, 0.10, 0.2), (-1.3, -0.95, 0.4)), ((2.2, 1.9, 0.5), (1.3, 2.35, 0.5)), ((0.9, -0.75, 0.5), (0.2, -1.45, 0.6)), ((-1.7, 0.25, 0.3), (-2.1, 1.0, 0.4)), ((4.4, 0.75, 0.0), (3.9, -0.6, 0.4)), ((3.9, -0.6, 0.4), (3.1, -1.35, 0.5)), ((4.4, 0.75, 0.0), (4.1, 2.0, 0.3)), ((0.9, -0.75, 0.5), (1.5, -1.65, 0.5))]
WOOD += [(a, b, 0.085, 0.045) for a, b in TW]
FL = []
def bunch(p, n, wide):
    for _ in range(n):
        q = np.array(p) + np.clip(r_.normal(0, 1, 3), -1.5, 1.5) * wide * [1, 0.85, 0.5] + [0, 0, 0.25]
        if all(np.linalg.norm((q - f[0]) * [1, 1, 0.6]) > 0.27 for f in FL):
            d = np.array([r_.uniform(-0.6, 0.6), r_.uniform(-0.5, 0.7), 1.0])
            FL.append((q, d / np.linalg.norm(d), r_.uniform(0.25, 0.33), r_.uniform(0, 6.28)))
for a, b in TW:
    bunch(b, 9, 0.26)
    bunch(np.array(a) * 0.45 + np.array(b) * 0.55, 5, 0.18)
for p in MAIN[1:]:
    bunch(p, 7, 0.28)
bunch((-2.75, -0.05, 0.3), 7, 0.2)
BUDS = [np.array(b) + np.clip(r_.normal(0, 1, 3), -1.4, 1.4) * 0.28 * [1, 1, 0.3] + [0, -0.25, 0.2] for _, b in TW for _ in range(3)]
# every flower and bud hangs on a thin stalk from the nearest wood
STALK = []
for q in [f[0] - f[1] * 0.05 for f in FL] + BUDS:
    best = None
    for a, b, *_ in WOOD:
        a, b = np.array(a), np.array(b)
        k = a + np.clip(np.dot(q - a, b - a) / np.dot(b - a, b - a), 0, 1) * (b - a)
        if best is None or np.linalg.norm(q - k) < np.linalg.norm(q - best):
            best = k
    STALK.append((best, q))
FRAMES_ = []
for q, d, s, t in FL:
    u = np.cross([0, 1, 0.1], d)
    u /= np.linalg.norm(u)
    FRAMES_.append((q.astype(F), d.astype(F), u.astype(F), np.cross(d, u).astype(F), s, t))


def one(x, y, z, f):
    """Five notched petals around a small middle."""
    q, d, u, v, s, t = f
    X, Y, Z = x - q[0], y - q[1], z - q[2]
    a, b, c = X * u[0] + Y * u[1] + Z * u[2], X * v[0] + Y * v[1] + Z * v[2], X * d[0] + Y * d[1] + Z * d[2]
    r = np.hypot(a, b) / s
    g = np.arctan2(b, a) + t
    k = (g + math.pi / 5) % (2 * math.pi / 5) - math.pi / 5
    edge_ = 1.0 - 0.36 * (np.abs(k) / 0.628) ** 3 - 0.10 * np.exp(-(k / 0.10) ** 2)
    return np.maximum((r - edge_) * s * 0.8, np.abs(c - 0.30 * s * r * r + 0.03 * np.abs(k)) - 0.014), r, k, c


def flowers(x, y, z):
    d = np.full(x.shape, 0.4, F)
    for f in FRAMES_:
        q = f[0]
        i = np.where((np.abs(x - q[0]) < 0.5) & (np.abs(y - q[1]) < 0.5) & (np.abs(z - q[2]) < 0.5))
        if len(i[0]):
            d[i] = np.minimum(d[i], one(x[i], y[i], z[i], f)[0])
    return d


def parts(x, y, z):
    d = None
    for a, b, w, v in WOOD:
        e = stick(x, y, z, a, b, w, v)
        d = e if d is None else melt(d, e, 0.05)
    yield (d + 0.05 * (rough(x * 2.2, y * 6, z * 6, 3) - 0.5)) * 0.8, BARK
    s = None
    for a, b in STALK:
        e = stick(x, y, z, a, b, 0.022, 0.018)
        s = e if s is None else np.minimum(s, e)
    yield s, CENTER
    yield flowers(x, y, z) * 0.75, FLOWER
    yield np.min([ball(x - b[0], y - b[1], z - b[2], 0.075, 0.11, 0.075) for b in BUDS], 0), BUD


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A4A48", "#FFE8F0", "#F06A9A", "#8A9A4A")])[m].copy()
    b = m == BARK
    v = rough(x * 3, y * 11, z * 11, 3)
    base = np.where(b[:, None], mix(rgb("#4A3238"), rgb("#9A7468"), np.clip(v * 1.7 - 0.35, 0, 1)), base)
    ring_ = b & (np.modf(np.abs(x * 5 + 0.6 * rough(x * 3, y * 3, z * 3) + 40))[0] < 0.12)
    base = np.where(ring_[:, None], base * 1.35, base)
    f = np.where(m == FLOWER)[0]
    if len(f):
        X, Y, Z = x[f], y[f], z[f]
        best, rr, kk = np.full(len(f), 9.0, F), np.ones(len(f), F), np.zeros(len(f), F)
        for q in FRAMES_:
            i = np.where((np.abs(X - q[0][0]) < 0.45) & (np.abs(Y - q[0][1]) < 0.45))[0]
            if len(i):
                d, r, k, _ = one(X[i], Y[i], Z[i], q)
                c = d < best[i]
                best[i[c]], rr[i[c]], kk[i[c]] = d[c], r[c], k[c]
        c = mix(rgb("#F8A0C0"), rgb("#FFF0F6"), np.clip(rr * 1.25 - 0.10, 0, 1))
        c = np.where((np.abs(np.modf(np.abs(kk * 7 + 20.5))[0] - 0.5) < 0.10)[:, None], c * 0.95, c)
        c = np.where((rr < 0.15)[:, None], rgb("#E04A7A"), np.where(((rr < 0.52) & (np.abs(np.modf(np.abs(kk * 5.6 + 20))[0] - 0.5) < 0.13) & (rr > 0.15))[:, None], rgb("#F8C8D8"), c))
        c = np.where(((np.abs(rr - 0.50) < 0.075) & (np.abs(np.modf(np.abs(kk * 5.6 + 20))[0] - 0.5) < 0.22))[:, None], rgb("#F0B030"), c)
        base[f] = c
    return dict(base=base, gloss=np.full(len(x), 0.04), thin=np.where(m == FLOWER, 0.45, 0.0))


def back(o, d):
    """Far away: a mountain with snow, woods, a lake that holds them both."""
    x, y, ok = far_away(d)
    hz = -6.0
    up = np.where(y > hz, y - hz, (hz - y) * 1.05)               # the lake shows it upside down
    w = y < hz
    X = x + np.where(w, 0.5 * np.sin(y * 9) * (hz - y) * 0.10, 0)
    r = np.abs(X + 2.2)
    top = 15.2 * np.exp(-(r / 9.5) ** 1.25) + 0.7 * (rough(X * 0.5, 3.0, 0.0, 4) - 0.5) * np.clip(r / 3, 0, 1) - 0.4
    top = np.minimum(top, 13.2 + 0.4 * np.sin(X * 1.9))
    snow = up > 8.4 + 1.9 * np.sin(X * 2.1 + 0.6) * rough(X * 0.9, 1.0, 0.0, 3) + 1.4 * (rough(X * 1.8, 5.0, 0.0, 3) - 0.5)
    A = ("#8AA0D0", "#A8B8E0", "#FFFFFF", "#D8DCF4") if DAY else ("#343C86", "#414A98", "#A8B0F0", "#7A84D0")
    side = rough(X * 1.1 + up * 0.35, up * 0.3, 0.0, 4) + 0.25 * (X > -2.2)
    c = np.where(snow[:, None], np.where((side > 0.62)[:, None], rgb(A[3]), rgb(A[2])), mix(rgb(A[0]), rgb(A[1]), np.clip(side * 1.6 - 0.4, 0, 1)))
    wood = 1.7 + 1.6 * rough(X * 0.35, 2.0, 0.0, 3) + 0.5 * rough(X * 3.0, 6.0, 0.0, 2)
    B = ("#5A8A8A", "#7AA89A") if DAY else ("#1E2A5E", "#26346E")
    g = mix(rgb(B[0]), rgb(B[1]), rough(X * 1.4, up * 2, 0.0, 3))
    lake = mix(rgb("#A8C8E8" if DAY else "#2A3480"), rgb("#F0D8E4" if DAY else "#4A4A98"), np.clip((hz - y) / 16, 0, 1))
    li = (rough(x * 0.3, y * 4.5, 0.0, 2) > 0.68)
    dim_ = np.where(w, 0.90, 1.0)[:, None]
    m1, m2 = ok & (up < top), ok & (up < wood)
    return layer([(far(lake), ok & w), (far(c * dim_), m1), (far(g * dim_), m2), (far(np.broadcast_to(rgb("#D8E4F4" if DAY else "#4A54A4"), lake.shape)), ok & w & li & (up > 0.4))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-3.9, -2.6, -0.8), (6.6, 3.2, 1.5))], SKY_, **LIGHT), back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
PE = [["..aa.", ".aaab", "aaabb", ".abb."], [".aa", "aab", "bb."], ["aa", "ab"]]
ink = {"a": "#FFE4EE", "b": "#F8A8C4"} if DAY else {"a": "#C8C0F0", "b": "#8A7AC8"}
kit.OWN.update(ink.values())
for i in range(26):
    t = (i * 0.618) % 1
    e = (12, 24, 8)[i % 3]
    x0 = -150 + 380 * ((i * i * 0.382 + 0.1) % 1)
    layers.append(pixels(PE[i % 3], ink, C * (0.8 + 0.2 * (i % 2)), 0.45 + 0.02 * (i % 12), shot.at, (round(x0, 1), 0), moves=[move("x", e, 60, 10, 0, -50, -70, phase=t), move("y", e, -170, -60, 60, 150, 290, phase=t), move("turn", e, 0, 140, 90, 260, 360, phase=t), move("alpha", e, (0, 0), (0.08, 1), (0.92, 1), (1, 0), phase=t)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
GR = ["#5A94D8", "#8AB8E8", "#C8D4F0", "#F8D8E4"] if DAY else ["#0E1440", "#1E2A68", "#3E4288", "#6A5A9E"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.48, 0.62], L, still=3.0)
