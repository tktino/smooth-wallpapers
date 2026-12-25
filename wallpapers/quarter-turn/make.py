"""Writes live.json: Glazed tiles in bold colors below a shelf; one after another they lift a little, turn a quarter and lie down again. Run it after changing anything here, then tools/build.py."""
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
L = 48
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


AT = (0.5, 0.34)
C, T = 5 / 3, 54                                                    # a tile has 54 pixels
INK, RED, SUN, BLUE, PINK, SAND = "#22303C", "#E4572E", "#F2B134", "#2E6F95", "#F3B8A8", "#F4EBDA"
r = np.random.RandomState(23)
yy, xx = (np.mgrid[0:T * 3, 0:T * 3].astype(F) + 0.5) / 3
X, Y = (xx / T) * 2 - 1, (yy / T) * 2 - 1                           # -1..1
SUNV = np.array((-0.50, 0.62, 0.60), F) / np.linalg.norm((-0.50, 0.62, 0.60))


def shape(k):
    """How far inside the colored part (in halves of a tile)."""
    if k == 0:
        return 1.90 - np.hypot(X + 1, Y + 1)
    if k == 1:
        return np.where(Y < 0, np.minimum(0.93 - np.hypot(X, Y), -Y - 0.03), np.minimum(0.93 - np.hypot(X, Y - 1), 0.97 - Y))
    if k == 2:
        return -(X + Y) / 1.4142 - 0.02
    if k == 3:
        return np.maximum(0.95 - np.hypot(X + 1, Y + 1), 0.95 - np.hypot(X - 1, Y - 1))
    if k == 4:
        return np.maximum(np.minimum(1.90 - np.hypot(X + 1, Y + 1), np.hypot(X + 1, Y + 1) - 1.38), 0.86 - np.hypot(X + 1, Y + 1))
    return np.where(X * Y < 0, 0.84 - np.hypot(np.abs(X) - 0.0, np.abs(Y) - 0.0), -1) * 1.0


def tile(k, turn, ink, ground, seed):
    """A tile of clay under thick glaze: soft edges, a raised line between the colors, fine cracks, and light from the upper left."""
    s = np.rot90(shape(k), -turn)
    e = 1 - np.maximum(np.abs(X), np.abs(Y))
    cx, cy = np.clip(np.abs(X) - 0.88, 0, 1), np.clip(np.abs(Y) - 0.88, 0, 1)
    ed = np.minimum(e, 0.12 - np.hypot(cx, cy))                     # round corners
    on = ed > 0
    line_ = np.exp(-(s / 0.030) ** 2)
    n1 = rough(X * 3 + seed, Y * 3, 0.0, 4)
    h = 0.10 * np.clip(ed / 0.14, 0, 1) ** 0.5 + 0.020 * line_ + 0.05 * n1 + 0.03 * np.clip(np.abs(s) / 0.10, 0, 1)
    gy, gx = np.gradient(h, 2 / (T * 3))
    N = np.stack([-gx * 0.55, gy * 0.55, np.ones_like(h)], -1)
    N /= np.linalg.norm(N, axis=-1, keepdims=True)
    c = np.where((s > 0)[..., None], rgb(ink), rgb(ground)) * (0.86 + 0.30 * n1)[..., None]
    c = mix(c, rgb("#FFF6E4"), line_ * 0.62)
    # fine cracks: the edges between random places
    p = np.random.RandomState(seed).uniform(-1.1, 1.1, (26, 2)).astype(F)
    d = np.sort(np.sqrt((X[..., None] - p[:, 0]) ** 2 + (Y[..., None] - p[:, 1]) ** 2), -1)
    c = c * (1 - 0.16 * np.exp(-((d[..., 1] - d[..., 0]) / 0.020) ** 2))[..., None]
    li = np.clip(N @ SUNV, 0, 1)
    H_ = SUNV + np.array((0, 0, 1), F)
    sp__ = np.clip(N @ (H_ / np.linalg.norm(H_)), 0, 1)
    warm, cool = (rgb("#FFF4E0") * 1.12, rgb("#C8D0F0") * 0.42) if DAY else (rgb("#FFC890") * 0.40, rgb("#6A74D8") * 0.36)
    c = c * (warm * li[..., None] + cool)
    c = c + (0.55 if DAY else 0.30) * (sp__ ** 60)[..., None] * rgb("#FFFFFF")
    c = c * on[..., None]
    c = c.reshape(T, 3, T, 3, 3).mean((1, 3))
    m = on.reshape(T, 3, T, 3).mean((1, 3))
    return np.clip(c / np.maximum(m, 1e-3)[..., None], 0, 1) ** (1 / 2.2), m > 0.5


ROWS_ = 7
def pick():
    ground = [RED, SUN, BLUE, PINK, INK, SAND, SAND][r.randint(7)]
    ink = [c for c in (RED, SUN, BLUE, PINK, INK, SAND) if c != ground and {c, ground} not in ({RED, PINK}, {INK, BLUE})]
    return ink[r.randint(len(ink))], ground
GRID = [[(r.randint(6), r.randint(4), *pick(), int(r.randint(1, 9999))) for i in range(4)] for j in range(ROWS_)]
# the wall of tiles that lie still, four wide, and the grout between them
G = np.broadcast_to((rgb("#D8CCBC") * (1.0 if DAY else 0.20) * (V(1, 1, 1) if DAY else V(0.8, 0.85, 1.4))) ** (1 / 2.2), (ROWS_ * T, 4 * T, 3)).copy()
G *= (0.94 + 0.12 * rough(*np.meshgrid(np.arange(4 * T) * 0.5, np.arange(ROWS_ * T) * 0.5), 0.0, 2))[..., None].astype(F)
TILES = {}
for j in range(ROWS_):
    for i in range(4):
        k, t, a, b, s = GRID[j][i]
        p, m = tile(k, t, a, b, s)
        TILES[j, i] = p, m
        G[j * T:(j + 1) * T, i * T:(i + 1) * T][m] = p[m]
# a shelf of wood over the tiles with small things on it
shelf = Shot(AT, (0, 1.2, 14), 0, 40, 60, 16, wide=440)
SH, POT, LF, CUPM, BOTTLE, BR = range(6)
def parts(x, y, z):
    yield box(x, y + 0.12, z - 0.25, 9, 0.10, 0.42, 0.02), SH
    yield np.min([np.maximum(box(x - q, y + 0.32, z - 0.05, 0.05, 0.14, 0.16, 0.02), 0 * x - 9) for q in (-4.2, -1.4, 1.4, 4.2)], 0), BR
    d, e, f, g = None, None, None, None
    for q in (-5.4, 0.0, 5.4):
        X = x - q + 1.95
        d1 = np.maximum(np.hypot(X, z - 0.22) - np.interp(y, [-0.02, 0.42], [0.15, 0.21]), np.abs(y - 0.20) - 0.21) * 0.9
        e1 = leaves(X, y, z - 0.22, (0, 0.38, 0), 12, 0.50, 0.09, up=1.2, fall=0.8, seed=2.0)
        X = x - q - 1.80
        f1 = np.min([np.maximum(np.maximum(np.hypot(X - 0.02 * s, z - 0.22) - 0.17, np.abs(y - 0.13 - 0.0 * s) - 0.14), -9) for s in (0,)] + [np.hypot(np.hypot(X - 0.20, y - 0.14) - 0.08, z - 0.22) - 0.022], 0)
        X = x - q - 1.25
        g1 = np.maximum(np.hypot(X, z - 0.2) - np.interp(y, [0, 0.42, 0.55, 0.78, 0.80], [0.14, 0.15, 0.055, 0.05, 0.065]), np.abs(y - 0.39) - 0.41) * 0.7
        d, e, f, g = [w if v is None else np.minimum(v, w) for v, w in zip((d, e, f, g), (d1, e1, f1, g1))]
    yield d, POT
    yield e, LF
    yield f, CUPM
    yield g, BOTTLE
def paint_(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B47A4C", "#F2B134", "#4E9A58", "#F4EBDA", "#2E6F95", "#C8A050")])[m].copy()
    t = m == SH
    base[t] = mix(rgb("#8A5434"), rgb("#D09868"), rough(x * 1.2, y * 14, z * 12, 4))[t]
    t = m == CUPM
    base[t & (np.abs(y - 0.16) < 0.05)] = rgb("#E4572E")
    t = m == LF
    base[t] = mix(rgb("#2E7A48"), rgb("#8AC868"), rough(x * 8, y * 8, z * 8, 2))[t]
    return dict(base=base, gloss=np.where((m == SH) | (m == LF), 0.06, 0.5))
SKY_ = fade([(0, "#F0E8E0"), (1, "#D0D8F0")]) if DAY else fade([(0, "#5A4A78"), (1, "#141838")])
LIGHT = dict(sun=(-0.50, 0.62, 0.60), warm="#FFF4E0" if DAY else "#FFC890", bright=1.12 if DAY else 0.42, cool="#C8D0F0" if DAY else "#5A64C8", dim=0.75 if DAY else 0.55)
sp_, sc, _ = shelf.take(Scene(parts, paint_, [((-9, -0.6, -0.3), (9, 1.5, 0.8))], SKY_, **LIGHT), None)
# the shade of the shelf on the first row
sha = np.clip(1 - np.arange(ROWS_ * T) / 26, 0, 1)[:, None, None]
G = G * (1 - 0.45 * sha)
flat = Sheet([(G, np.ones(G.shape[:2], bool))], 78)
kit.OWN.update(flat.ink.values())
all_ = flat.rows(G, np.ones(G.shape[:2], bool))
layers = flat.tile(all_[:4 * T], C, 0.2, AT, (0, 16), (0.5, 0)) + flat.tile(all_[4 * T:], C, 0.2, AT, (0, 16 + 4 * T * C), (0.5, 0))
# those that turn: a dark place below, a shadow, and the tile on top. A turn of a quarter is only seen where the tile was turned by hand, so each one goes on until it is back.
MOVE = [(3, 0), (1, 3), (1, 0), (2, 2), (3, 1), (3, 3), (4, 0), (5, 2), (5, 1), (2, 0), (4, 3)]
hole = "#4A4038" if DAY else "#0C0C20"
kit.OWN.update([hole, "#1A1210"])
for q, (j, i) in enumerate(MOVE):
    x0, y0 = (i - 1.5) * T * C, 16 + (j + 0.5) * T * C
    p, m = TILES[j, i]
    p = p * (1 - 0.45 * sha[j * T:(j + 1) * T]) if j == 0 else p
    when = q / len(MOVE)
    ks, lift_ = [(0, 0)], [(0, 1)]
    for s in range(4):
        a = s * 0.25 + 0.02
        ks += [(round(a, 4), s * 90), (round(a + 0.055, 4), s * 90 + 90)]
        lift_ += [(round(a - 0.012, 4), 1), (round(a + 0.010, 4), 1.07), (round(a + 0.045, 4), 1.07), (round(a + 0.066, 4), 1)]
    ks.append((1, 360))
    lift_.append((1, 1))
    mv = [move("turn", L, *ks, phase=round(-when * 0.25 % 1, 4)), move("scale", L, *lift_, phase=round(-when * 0.25 % 1, 4))]
    w = T * C - 2.6
    layers.append(path(rect(-w / 2, -w / 2, w, w), hole, 0.22, AT, (x0, y0)))
    layers.append(path(rect(-w / 2, -w / 2, w, w), "#1A1210", 0.24, AT, (x0 + 4, y0 + 5), alpha=0.35 if DAY else 0.5, moves=[*mv, move("alpha", L, *[(k_, 0 if v == 1 else 1) for k_, v in lift_], phase=round(-when * 0.25 % 1, 4))]))
    layers.append(lone(flat.rows(p, m), flat.ink, C, 0.3 + 0.01 * q, AT, (x0, y0), (0.5, 0.5), moves=mv))
ss = Sheet([(sp_, sc > 0.5)], 44)
kit.OWN.update(ss.ink.values())
layers += shelf.cut(ss, ss.rows(sp_, sc > 0.5), 0.5)
wall_ = "#F1E6D4" if DAY else "#1E1C38"
kit.OWN.add(wall_)
write(__file__, fit(layers), [wall_, wall_], [0, 1], L, still=1.0)
