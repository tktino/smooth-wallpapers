"""Writes live.json: Rosh Hashanah: a ram horn, apples, a pomegranate and a jar of honey. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import clouds as puffs

L, A, C, W, UP, DOWN = 12, (0.5, 0.62), 1.5, 540, 150, 212
APPLES = ((-1.62, 0.35, "#C81E2A", 0.9), (-0.82, 1.15, "#D8303A", 0.8), (2.05, 0.75, "#9CB83A", 0.82))
HORN, HONEY, GLASS, WOOD, APPLE, STEM, LEAF, FRUIT, CLOTH, LID, SEED = range(11)
line = [(-2.3, 2.75, 1.55, 0.07), (-1.5, 2.65, 0.10, 0.085)]
# the horn: straight and thin at the mouth, then wide and bent upwards, as rams grow them
t = np.linspace(0, 1, 15)
CURVE = [(1.55 - 2.6 * a if a < 0.62 else 1.55 - 2.6 * 0.62 - 0.72 * math.sin((a - 0.62) / 0.38 * 1.35), 0.16 + 0.10 * a if a < 0.62 else 0.222 + 1.05 * (1 - math.cos((a - 0.62) / 0.38 * 1.5)), 2.5 + 0.12 * a, 0.075 + 0.27 * a ** 1.25) for a in t]


def horn(x, y, z):
    d, along = None, np.zeros_like(x)
    best = np.full_like(x, 9)
    for i, (p, q) in enumerate(zip(CURVE, CURVE[1:])):
        v = stick(x, y, z, p[:3], q[:3], p[3], q[3])
        w = np.subtract(q[:3], p[:3])
        s = np.clip(((x - p[0]) * w[0] + (y - p[1]) * w[1] + (z - p[2]) * w[2]) / float(np.dot(w, w)), 0, 1)
        along = np.where(v < best, i + s, along)
        best = np.minimum(best, v)
    return best, along


def parts(x, y, z):
    fold = 0.025 * np.sin(x * 1.3 + np.sin(z * 0.9) * 1.7)
    yield box(x, y + 0.1 - fold, z - 0.6, 14, 0.09, 3.6, 0.03), CLOTH
    yield np.maximum(np.abs(z - 4.2 - 0.05 * np.sin(x * 4) * np.clip(-y, 0, 1)) - 0.03, np.maximum(y, -5 - y)) * 0.9, CLOTH
    h, a = horn(x, y, z)
    e, f = CURVE[-1], CURVE[-3]
    way = np.subtract(e[:3], f[:3]) / np.linalg.norm(np.subtract(e[:3], f[:3]))
    cut = (x - e[0]) * way[0] + (y - e[1]) * way[1] + (z - e[2]) * way[2]
    hole = stick(x, y, z, tuple(np.add(e[:3], way * 0.3)), tuple(np.subtract(e[:3], way * 0.7)), e[3] - 0.02, 0.10)
    yield np.maximum(np.maximum(h + 0.012 * np.sin(a * 9) * np.clip(a / 8 - 0.6, 0, 1), cut), -hole) * 0.8, HORN
    # the jar: honey inside a rim of glass, and the dipper
    r = np.hypot(x - 0.75, z + 0.1)
    b = np.maximum(np.hypot(r, 0) - 9, 0)
    yield turned(r, y, [(0.02, 0.6), (0.08, 0.72), (0.4, 0.84), (0.9, 0.84), (1.25, 0.76), (1.38, 0.64), (1.42, 0.62)]), HONEY
    yield np.maximum(turned(r, y, [(1.4, 0.62), (1.5, 0.61), (1.6, 0.68), (1.7, 0.7), (1.74, 0.68)]), 0.56 - r), GLASS
    yield stick(x, y, z, (0.62, 1.3, -0.1), (1.45, 2.95, -0.3), 0.05), WOOD
    u, v = spin(x - 0.75, y - 1.55, 0)
    # a bowl with honey and slices of apple
    for i, (cx, cz, _, s) in enumerate(APPLES):
        r = np.hypot(x - cx, z - cz)
        lobes = 1 + 0.018 * np.cos(np.arctan2(z - cz, x - cx) * 5)
        yield np.maximum(turned(r / lobes, y, [(k * s, w * s) for k, w in ((0.0, 0.22), (0.08, 0.42), (0.35, 0.68), (0.72, 0.78), (1.0, 0.68), (1.17, 0.46), (1.23, 0.24))]), -ball(r, (y - 1.27 * s), 0, 0.24 * s, 0.2 * s, 1)) * 0.9, APPLE
        yield stick(x, y, z, (cx, 1.05 * s, cz), (cx + 0.10, 1.5 * s, cz + 0.02), 0.03, 0.04), STEM
        yield ball(*spin(x - cx - 0.30, y - 1.42 * s, -25), z - cz - 0.05, 0.24, 0.03, 0.12) * 0.7, LEAF
    cx, cz = -0.35, -0.55                                        # the pomegranate wears a small crown
    r, a = np.hypot(x - cx, z - cz), np.arctan2(z - cz, x - cx)
    yield ball(x - cx, y - 0.86, z - cz, 0.88 + 0.012 * np.cos(a * 6)), FRUIT
    k = y - 1.62
    yield np.maximum(np.abs(r - 0.17 - k * 0.45) - 0.035, np.maximum(-k, k - 0.18 - 0.17 * np.abs(np.cos(a * 3)))) * 0.7, FRUIT
    # a halved pomegranate in front shows its seeds
    u, w = spin(y - 0.50, z - 1.75, -38)
    q = np.sqrt((x - 0.95) ** 2 + u ** 2 + w ** 2) - 0.52
    yield np.maximum(q, w - 0.08) * 0.9, SEED


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#C9A878", "#E88A10", "#DCE8EE", "#B07A40", "#C81E2A", "#5A3A1E", "#5E9A3A", "#B8283A", "#F6F1E6", "#C9A040", "#C02038")])[m].copy()
    bump = np.zeros(len(p), F)
    h, a = horn(x, y, z)
    g = rough(a * 1.3, np.arctan2(z - 2.55, y) * 2.2, 0)
    ridge = 0.5 + 0.5 * np.sin(a * 9 + g * 3)
    skin = mix(mix(rgb("#F0DDB4"), rgb("#8A6844"), np.clip((a - 4) / 6, 0, 1) * (0.45 + 0.6 * g)), rgb("#2E2018"), np.clip((a - 7) / 6, 0, 1) * ridge * 0.4)
    skin = np.where(((g > 0.62) & (a < 7))[:, None], rgb("#5A4030"), skin)
    base = np.where((m == HORN)[:, None], skin, base)
    bump = np.where(m == HORN, ridge * np.clip((a - 6) / 5, 0, 1), bump)
    for cx, cz, c, s in APPLES:
        t = np.arctan2(z - cz, x - cx)
        near = (m == APPLE) & (np.hypot(x - cx, z - cz) < 0.95 * s)
        streak = rough(t * 9, y * 1.2, cx)
        other = rgb("#F2C24A") if c != "#9CB83A" else rgb("#D8D468")
        col = mix(np.broadcast_to(rgb(c), p.shape), other, np.clip((streak - 0.5) * 1.1 + np.clip(y / s - 0.95, 0, 1) * 1.6 + np.clip(0.25 - y / s, 0, 1), 0, 0.6))
        dots = chance(np.floor(t * 14), np.floor(y * 16), cx) > 0.965
        base = np.where(near[:, None], np.where(dots[:, None], col * 0.6 + rgb("#FFF0C0") * 0.4, col), base)
    f = m == FRUIT
    base = np.where(f[:, None], base * (0.6 + 0.75 * rough(x * 2.4, y * 2.4, z * 2.4))[:, None], base)
    # seeds in the halved fruit, white skin between the chambers
    s = m == SEED
    v, w = spin(y - 0.50, z - 1.75, -38)
    face = s & (w > 0.06)
    X = x - 0.95
    r, t = np.hypot(X, v), np.arctan2(v, X)
    i, j = np.floor(X * 9 + 0.5 * (np.floor(v * 10) % 2)), np.floor(v * 10)
    q = np.hypot(X * 9 + 0.5 * (j % 2) - i - 0.5, v * 10 - j - 0.5)
    wall = (r > 0.45) | (np.abs(np.sin(t * 3)) * r < 0.035) | (r < 0.05)
    base = np.where(face[:, None], np.where(wall[:, None], rgb("#F2D8A8"), np.where((q < 0.40)[:, None], rgb("#D01838"), rgb("#8A1028"))) * 1.7, base)
    bump = np.where(face & ~wall, np.cos(q * 5), bump)
    c = m == CLOTH
    drop = c & (z > 4.1)
    k = (np.modf(np.abs(x) / 0.8 + 0.5)[0] - 0.5) * 0.8
    rr, tt = np.hypot(k, y + 0.72), np.arctan2(y + 0.72, k)
    fig = np.abs(rr - 0.18 - 0.03 * np.cos(tt * 8)) < 0.022
    seeds = (rr < 0.12) & (np.cos(tt * 5) > 0.1) & (rr > 0.05)
    base = np.where((drop & (fig | seeds | (np.abs(y + 0.36) < 0.025) | (np.abs(y + 1.08) < 0.025)))[:, None], rgb("#B8323C"), base)
    base = np.where(c[:, None], base * (0.95 + 0.05 * np.sin(x * 55) * np.sin((z + y) * 55))[:, None], base)
    base = np.where((m == WOOD)[:, None], base * (0.7 + 0.6 * rough(x * 9, y * 2))[:, None], base)
    honey = m == HONEY
    # light goes through honey: it is brightest on the side away from the sun
    glow = np.clip(0.35 + 0.65 * np.clip((x - 0.75) * 0.9 + 0.3, 0, 1), 0, 1) * np.clip(1.15 - np.abs(y - 0.6), 0.4, 1)
    comb = np.minimum(np.abs(np.modf(np.abs(x * 3.2))[0] - 0.5), 1)
    base = np.where(honey[:, None], mix(rgb("#A84A08"), rgb("#FFB52A"), glow) * 1.25, base)
    label = honey & (np.abs(y - 0.72) < 0.3) & (np.abs(x - 0.75) < 0.42) & (z > 0)
    edge = label & ((np.abs(y - 0.72) > 0.25) | (np.abs(x - 0.75) > 0.37))
    lx, ly = np.abs(x - 0.75), np.abs(y - 0.72)
    hexa = np.maximum(lx * 0.866 + ly * 0.5, ly)
    base = np.where(label[:, None], np.where((edge | (np.abs(hexa - 0.15) < 0.022) | (hexa < 0.06))[:, None], rgb("#B8761E"), rgb("#FBF0D4")), base)
    return dict(base=base, gloss=np.isin(m, (APPLE, HONEY, GLASS, SEED)) * 1.0 * (~label) + f * 0.5 + (m == HORN) * 0.4, bump=bump, thin=honey * 0.8 + (m == LEAF) * 0.6)


day = fade([(0, "#FBE3B4"), (0.2, "#F3C890"), (0.6, "#8FA8C8"), (1, "#5A7CB0")])
scene = Scene(parts, surface, [((-14, -5.1, -3.1), (14, 3.2, 4.4))], day, sun=(-0.62, 0.55, 0.45), warm="#FFDCA4", bright=1.35, cool="#A8B4DC", dim=0.62)
K = 46


def hills(o, d):
    """Vineyard hills in the haze of the evening."""
    x, y = d[:, 0] / -d[:, 2] * 100, d[:, 1] / -d[:, 2] * 100
    c, a = np.zeros((len(o), 3), F), np.zeros(len(o), F)
    for k, (h, w, col) in enumerate(((-8, 5, "#D8B4A0"), (-13, 6, "#B9A672"), (-19, 5, "#9AA050"), (-25, 4, "#7F9040"))):
        top = h + w * (rough(x * 0.018 + k * 9, k * 3.0, times=3) - 0.3) * 2
        on = y < top
        row = 0.88 + 0.12 * np.sin((y - top) * (1.5 + k) + x * 0.12 * (k - 1.5)) if k > 1 else 1.0
        tree = np.clip((rough(x * 0.35, y * 0.9 + k * 7, times=3) - 0.55) * 5, 0, 1) * (k > 0) * 0.45
        col = np.broadcast_to(rgb(col), (len(o), 3)) * (np.broadcast_to(row, len(o)) * (1 - tree))[:, None]
        c[on], a[on] = col[on], 1
    return c, a


pic, cover, _ = scene.picture(W, UP + DOWN, (0, 4.6, 14), (0, 0.7, 0), K, (0.5, UP / (UP + DOWN)), back=hills)
sheet = Sheet([(pic, cover > 0.5)], keep=("#FFE9A8", "#D01838", "#5E9A3A"))
layers = sheet.cut(sheet.rows(pic, cover > 0.5), C, 0.3, A, (0, 0), (0.5, UP / (UP + DOWN)))
# two bees on their round
BEE = [["..ww.ww..", ".wwwwwww.", "..kykyky.", ".kkykykyk", "..kykyky."], [".........", "..ww.ww..", "..kykyky.", ".kkykykyk", "..kykyky."]]
for k, (cx, cy, rx, ry) in enumerate(((70, -190, 46, 20), (-96, -150, 34, 26))):
    round_ = along(12, lambda t, rx=rx, ry=ry, k=k: (rx * math.sin(6.28319 * t), ry * math.sin(12.5664 * t + k)), 48, 0.3 * k, turn=False)
    layers += frames(BEE, {"w": "#F4F8FF", "k": "#2A1E18", "y": "#FFC42E"}, C, 0.2, 0.5, A, (cx, cy), moves=round_)
layers += [path(rect(-2000, DOWN * C - 2, 4000, 900), "#C9B08E", 0.3, A)]
# clouds that drift once round in 24 s
white, there = puffs(200, 40, 15, *(("#4A5A86", "#3E4C76", "#2E3A62") if MOOD == "night" else ("#FFFFFF", "#F2F4F6", "#C8D4E2")), many=2)
sky_ = Sheet([(white, there)], 10)
drift = sky_.cut(sky_.rows(white, there), 2.2, 0.05, A, (0, round((0.325 - A[1]) * 780)), most=250, lap=0, tile=True, moves=[move("x", 24, 0, 440, ease="line")])
write(__file__, [*drift, *layers], ["#3A5486", "#5A74A4", "#B8A0A8", "#F0C090", "#FBE0B0"], [0, 0.25, 0.36, 0.46, 0.52], L, still=1)
