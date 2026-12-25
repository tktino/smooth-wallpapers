"""Writes live.json: Ridván: a garden by the river. Four avenues with rose hedges meet at a heap of roses under a round blue sky; nobody is shown. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.74), (0, 4.4, 13), 0, 40, 208, 120)
LAWN, PATH_, HEDGE, ROSE, TRUNK, CROWN, TENT, POLE, STONE, SHORE = range(10)
r = np.random.RandomState(9)
HEAP = [(0.95 * math.sqrt(q) * math.cos(i * 2.4), 0.10 + 0.80 * (1 - q) ** 0.8, 1.2 + 0.95 * math.sqrt(q) * math.sin(i * 2.4), 0.135 + 0.03 * r.rand()) for i, q in enumerate(np.linspace(0.0, 1.0, 74))]
HEAP = [h for h in HEAP if h[2] > 0.85 or h[1] > 0.4]
TREES = [(-3.9, -3.2, 1.25), (3.8, -3.6, 1.35), (-5.6, -0.6, 1.2), (5.7, -1.0, 1.2), (-2.6, -6.2, 1.1), (6.2, -6.0, 1.3), (-6.6, -5.4, 1.4), (2.3, -6.6, 1.0)]


HEAPS = np.array(HEAP, F)


def bud(X, Y, Z, s, turn):
    """A rose: petals wound around each other. How far, and how high on its petal (0 in the folds)."""
    R_ = np.sqrt(X * X + Y * Y + Z * Z) + 1e-5
    up = np.arccos(np.clip((Y * 0.80 + Z * 0.60) / R_, -1, 1))
    th = np.arctan2(X, Z * 0.80 - Y * 0.60) + turn
    k = np.modf(np.abs(up * 1.45 - th / 6.28319 * 1.0 + 0.10 * np.sin(th * 3) + 20))[0]
    return (R_ - s * (0.80 + 0.24 * k ** 1.6)) * 0.75, k


def heaped(x, y, z):
    d = (x[:, None] - HEAPS[:, 0]) ** 2 + (y[:, None] - HEAPS[:, 1]) ** 2 + (z[:, None] - HEAPS[:, 2]) ** 2
    i = d.argmin(1)
    return HEAPS[i], i


def parts(x, y, z):
    yield y + 0.02 * (rough(x * 3, z * 3) - 0.5) + 0.8 * step(-7.6, -8.4, z), LAWN
    Z = z - 1.2
    rr = np.hypot(x, Z)
    a, b = spin(x, Z, 45)
    way = np.minimum(np.minimum(np.abs(a), np.abs(b)) - 0.72, rr - 1.95)
    yield np.maximum(way, y - 0.03 - 0.0 * x), PATH_
    ring_ = np.maximum(np.minimum(np.abs(np.minimum(np.abs(a), np.abs(b)) - 1.05), 9) - 0.22, 2.20 - rr)
    ring_ = np.maximum(ring_, np.maximum(np.maximum(np.abs(a), np.abs(b)) - 6.8, -way + 0.10))
    hedge = np.maximum(ring_, np.abs(y - 0.30) - 0.30 - 0.05 * np.sin(x * 9) * np.sin(z * 9)) - 0.06 * rough(x * 6, y * 6, z * 6, 2)
    yield hedge * 0.8, HEDGE
    # roses on the hedges: one in each cell of a grid
    g = 0.42
    i, k = np.floor(x / g), np.floor(z / g)
    u = (i + 0.3 + 0.4 * chance(i, k, 1.0)) * g
    w = (k + 0.3 + 0.4 * chance(i, k, 2.0)) * g
    uu, ww = spin(u, w - 1.2, 45)
    q = np.minimum(np.abs(uu), np.abs(ww))
    on = (np.abs(q - 1.05) < 0.22) & (np.hypot(u, w - 1.2) > 2.25) & (np.maximum(np.abs(uu), np.abs(ww)) < 6.7) & (chance(i, k, 3.0) < 0.80)
    h = 0.58 + 0.10 * chance(i, k, 4.0)
    d = np.where(on, bud(x - u, y - h, z - w, 0.15, u * 9)[0], np.maximum(0.16, y - 0.9))
    heap = np.where(rr < 1.7, 9.0, rr - 1.35).astype(F)
    near = rr < 1.7
    if near.any():
        h_, j = heaped(x[near], y[near], z[near])
        heap[near] = bud(x[near] - h_[:, 0], y[near] - h_[:, 1], z[near] - h_[:, 2], h_[:, 3] * 1.22, j * 1.7)[0]
    yield np.minimum(d, heap) * 0.8, ROSE
    t = c = None
    for i_, (u, w, s) in enumerate(TREES):
        d = stick(x, y, z, (u, 0, w), (u + 0.1, 1.5 * s, w), 0.16 * s, 0.09 * s)
        e = np.min([ball(x - u - p * s, y - q_ * s, z - w - v * s, k_ * s) for p, q_, v, k_ in ((0, 2.35, 0, 0.85), (-0.55, 1.95, 0.1, 0.60), (0.58, 2.0, 0.0, 0.62), (0.1, 2.95, 0, 0.55))], 0)
        t, c = (d, e) if t is None else (np.minimum(t, d), np.minimum(c, e))
    yield t, TRUNK
    yield (c + 0.34 * (rough(x * 3.4, y * 3.4, z * 3.4, 3) - 0.5)) * 0.7, CROWN


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6AAE48", "#E8D4AC", "#3E8440", "#F0607E", "#7A5440", "#4E9A48", "#F6EEDC", "#C89A50", "#D8CCB4", "#C8B088")])[m].copy()
    l = m == LAWN
    c = mix(rgb("#4E983A"), rgb("#A6D45C"), rough(x * 1.8, z * 1.8, 0.0, 4)) * (0.86 + 0.26 * chance(np.floor(x * 16), np.floor(z * 9)))[:, None]
    fl = chance(np.floor(x * 15), np.floor(z * 10), 5.0) < 0.022
    c = np.where(fl[:, None], np.where((chance(np.floor(x * 9), np.floor(z * 6), 6.0) < 0.5)[:, None], rgb("#FFFFFF"), rgb("#FFE070")), c)
    base = np.where(l[:, None], c, base)
    q = m == PATH_
    c = base * (0.80 + 0.32 * rough(x * 5, z * 5, 0.0, 4))[:, None]
    pet = chance(np.floor(x * 13), np.floor(z * 9), 8.0) < 0.05 + 0.10 * np.exp(-((np.hypot(x, z - 1.2) - 1.3) / 0.5) ** 2)
    c = np.where(pet[:, None], rgb("#F490A8"), c)
    base = np.where(q[:, None], c, base)
    h = (m == HEDGE) | (m == CROWN)
    base = np.where(h[:, None], base * (0.62 + 0.75 * rough(x * 8, y * 8, z * 8, 3))[:, None], base)
    t = m == ROSE                                                # petals wound around each other
    h_, j = heaped(x, y, z)
    inner = np.hypot(x, z - 1.2) < 1.55
    g_ = 0.42
    i, k_ = np.floor(x / g_), np.floor(z / g_)
    u, w = (i + 0.3 + 0.4 * chance(i, k_, 1.0)) * g_, (k_ + 0.3 + 0.4 * chance(i, k_, 2.0)) * g_
    X, Y, Z = np.where(inner, x - h_[:, 0], x - u), np.where(inner, y - h_[:, 1], y - 0.58 - 0.10 * chance(i, k_, 4.0)), np.where(inner, z - h_[:, 2], z - w)
    sw = bud(X, Y, Z, 0.15, np.where(inner, j * 1.7, u * 9))[1]
    k = np.where(inner, chance(j, 7.0), chance(i, k_, 7.0))
    col = np.stack([rgb(c) for c in ("#E02848", "#F0607E", "#F8A0B0", "#FFF0E8", "#F8C048")])[np.digitize(k, (0.34, 0.60, 0.78, 0.93))]
    base = np.where(t[:, None], col * (0.45 + 0.75 * sw ** 0.8)[:, None], base)
    return dict(base=base, gloss=np.where(t, 0.12, 0.0))


scene = Scene(parts, surface, [((-9.5, -0.6, -8.5), (9.5, 0.95, 10.0)), ((-8.5, 0.0, -8.0), (8.5, 4.9, 0.8))], fade([(0, "#FBEEDC"), (0.35, "#9ACCEE"), (1, "#3E8CD4")]), sun=(-0.52, 0.52, 0.55), warm="#FFEAC4", bright=1.25, cool="#A8C0EC", dim=0.80, water=-0.45, deep="#2A7AA0", ripple=1.4)


def back(o, d):                                                  # palms and trees on the far side of the wide river
    x, y, ok = far_away(d)
    pics = []
    t = 0.4 + 4.0 * (rough(x / 6 + 4, 1.0, 0.0, 4) - 0.3)
    pics.append((far(mix(rgb("#7AA88C"), rgb("#B0CCA0"), rough(x * 0.9, y * 1.4))), ok & (y < t) & (y > -11.0)))
    for i in range(20):
        u, h = -50 + 100 * ((i * 0.618) % 1), 3.0 + 2.6 * ((i * i * 0.382 + 0.1) % 1)
        a, b = x - u, y + 4.5 - h
        ang = np.arctan2(b, a)
        fr = (np.hypot(a, b + 0.22 * a * a * 0.6) < 1.9) & (np.abs(np.modf(np.abs(ang * 1.6 + 20))[0] - 0.5) < 0.24)
        pics.append((far(np.broadcast_to(rgb("#8A8468"), (len(x), 3))), ok & (np.abs(a) < 0.16) & (b < 0) & (y > -6.0)))
        pics.append((far(np.broadcast_to(rgb("#5E9468"), (len(x), 3))), ok & fr))
    return layer(pics)


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
pic = tint(pic, wet, "#3A8ABA", "#B8E0EC", 0.6)
sheet = Sheet([(pic, mask)], 89)
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# nightingales: small brown birds that sing on the hedges, and one that crosses the garden
SING = [["..bbb...", ".bkbbo..", "bbbbbo..", "rbbccc..", "rrbccc..", ".r.ccb..", "r..f.f.."], ["..bbb.o.", ".bkbbo..", "bbbbbb..", "rbbcccb.", "rrbccc..", ".r.ccb..", "r..f.f.."]]
BC = {"b": "#8A5A38", "k": "#1E1410", "o": "#F0B050", "r": "#A8522C", "c": "#E8D0A8", "f": "#6A4A30"}
kit.OWN.update([]) if DAY else None
for i, (x, y, z, f) in enumerate(((-2.35, 0.72, 2.05, 0), (2.62, 0.72, 0.15, 1), (0.10, 1.08, 1.2, 0))):
    a, b = shot.spot(x, y, z)
    rows = SING if not f else [[r[::-1] for r in q] for q in SING]
    layers += frames(rows, BC, C, (1, 1.5, 1)[i], 0.5, shot.at, (round(a, 1), round(b, 1)), (0.5, 1), phase=i * 0.3, moves=[move("y", 8, (0, 0), (0.40, 0), (0.44, -6), (0.48, 0), (0.70, 0), (0.74, -5), (0.78, 0), (1, 0), phase=i * 0.33)])
    for k in range(3):                                           # the song
        ph = i * 0.33 + k * 0.14
        layers.append(pixels([".xx", ".x.", "xx.", "xx."], {"x": ("#FFFFFF", "#FFE48A")[k % 2]}, C * 0.8, 0.55, shot.at, (round(a + (12 if not f else -12), 1), round(b - 16, 1)), moves=[move("y", 4, 0, -40, phase=ph, ease="line"), move("x", 4, 0, 12 if not f else -12, 4, 18 if not f else -18, phase=ph), move("alpha", 4, (0, 0), (0.12, 0.9), (0.7, 0.7), (1, 0), phase=ph)]))
for i in range(22):                                              # rose petals in the wind
    ph, t = i * 0.618 % 1, (12, 8)[i % 2]
    layers.append(pixels((["xx", ".x"], ["xx"], [".xx", "xxx"])[i % 3], {"x": ("#F05070", "#F8A0B4", "#FFE4E8")[i % 3]}, C, 0.6, shot.at, (round(-200 + 380 * ((i * i * 0.382 + 0.1) % 1), 1), -150), moves=[move("y", t, 0, 330, phase=ph, ease="line"), move("x", t, 0, 40, 16, 62, phase=ph), move("turn", t, 0, 360, phase=ph, ease="line"), move("alpha", t, (0, 0), (0.1, 1), (0.88, 1), (1, 0), phase=ph)]))
for i in range(10):
    a, b = shot.spot(-7.0 + 14.0 * ((i * 0.618) % 1), -0.45, -10 - 10 * ((i * i * 0.382 + 0.1) % 1))
    layers.append(pixels(["xxx"], {"x": "#FFFFFF"}, C, 0.29, shot.at, (round(a, 1), round(b, 1)), moves=[move("alpha", (3, 4)[i % 2], 0, 0.9, 0, phase=i * 0.38 % 1)]))
for i in range(2):                                               # butterflies
    p = lambda t, i=i: ((-60, 80)[i] + 46 * math.sin(6.28319 * t), (20, -10)[i] + 24 * math.sin(12.56637 * t + 1))
    layers += frames([["w.w", "wkw", "w.w"], [".w.", ".k.", ".w."]], {"w": ("#FFD84A", "#FFFFFF")[i], "k": "#3A2A20"}, C * 1.1, 0.5, 0.6, shot.at, moves=along(12, p, 24, phase=i * 0.4, turn=False))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#3E8CD4", "#74B2E4", "#BCDCF0", "#FBEEDC"], [0, 0.32, 0.50, 0.62], L, still=2.4)
