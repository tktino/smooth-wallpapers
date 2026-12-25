"""Writes live.json: a Christmas tree by the fire, with presents and a small wooden train. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

def fir(x, y, z, high, wide, seed=0.0):
    """A Christmas tree: rows of hanging branches."""
    k = np.clip(y / high, 0, 1)
    a, r = np.arctan2(z, x), np.hypot(x, z)
    row = k * 9.0 + 0.32 * np.sin(a * 5 + seed) + 0.22 * np.sin(a * 11 + seed * 2)
    f = np.modf(np.abs(row) + 1)[0]
    edge = wide * (1 - k) ** 0.92 * (0.72 + 0.36 * (1 - f) ** 1.3) * (1 + 0.09 * np.sin(a * 17 + np.floor(row) * 2.1)) + 0.02
    return np.maximum(r - edge - 0.09 * (rough(x * 9, y * 9, z * 9, 2) - 0.5), np.maximum(-y, y - high)) * 0.45


L = 24
shot = Shot((0.5, 0.79), (0, 2.5, 14), 0, 41, 236, 122)
FLOOR, RUG, TREE, BALL, STAR, GIFT, BOW, TRUNK, HEARTH, MANTEL, SOCK, LOGS, RAIL, POT = range(14)
TX, TZ, HIGH, WIDE = -0.35, -0.9, 3.95, 1.62
GIFTS = [(-1.75, 0.55, 0.42, 0.36, 0.36, 12, "#C82A3A", "#F6E2A8"), (-1.05, 0.95, 0.34, 0.24, 0.30, -16, "#2A6AB0", "#F4F4FF"), (0.55, 0.85, 0.40, 0.30, 0.34, 20, "#2E8A5A", "#E84A4A"), (1.18, 0.35, 0.30, 0.46, 0.30, -8, "#E8B040", "#A82038"), (-0.25, 1.15, 0.26, 0.17, 0.24, 6, "#8A4AA8", "#F8E8A0"), (-2.35, 0.95, 0.24, 0.20, 0.24, 30, "#F0EAE0", "#2E8A5A")]
FX = 2.95


def spots(n_, turn, up, seed):
    """Places on the tree, along a spiral."""
    out = []
    for i in range(n_):
        t = (i + 0.5) / n_
        k = t ** 1.25 * 0.90 + 0.03
        a = turn * t * 6.283 + seed
        r = WIDE * (1 - k) ** 0.92 * 0.93 + 0.05
        out.append((TX + r * math.cos(a), 0.55 + k * HIGH + up, TZ + r * math.sin(a), k))
    return out


BALLS = [b for b in spots(58, 7.6, 0, 0.4) if b[2] > TZ - 0.5]
LIGHTS = [b for b in spots(74, 5.0, 0.10, 1.4) if b[2] > TZ + 0.02]


def parts(x, y, z):
    yield y, FLOOR
    q = np.hypot(x + 0.1, (z - 0.4) * 1.15)
    yield np.maximum(q - 3.0, np.abs(y - 0.03) - 0.035), RUG
    yield fir(x - TX, y - 0.55, z - TZ, HIGH, WIDE), TREE
    yield tube(np.hypot(x - TX, z - TZ), y - 0.5, 0.13, 0.5), TRUNK
    yield turned(np.hypot(x - TX, z - TZ), y, [(0, 0.36), (0.36, 0.46), (0.42, 0.50), (0.48, 0.47)]), POT
    d = None
    for i, (a, b, c, k) in enumerate(BALLS):
        e = ball(x - a, y - b, z - c, 0.105 - 0.035 * k)
        d = e if d is None else np.minimum(d, e)
    yield d, BALL
    X, Y = x - TX, y - 0.55 - HIGH - 0.13
    r, a = np.hypot(X, Y), np.arctan2(X, Y)
    w = 6.28319 / 5
    f = np.abs(a - np.round(a / w) * w)
    yield np.maximum(r * np.cos(f - 0.628) * 1.0 - 0.105 - np.clip(0.628 - f, 0, 1) * 0.0 - 0.16 * np.clip(1 - f / 0.628, 0, 1) * r / 0.3, np.abs(z - TZ) - 0.045 + r * 0.10) * 0.6, STAR
    for gx, gz, a, b, c, turn, _, _ in GIFTS:
        X, Z = spin(x - gx, z - gz, turn)
        yield np.minimum(box(X, y - b, Z, a, b, c, 0.015), box(X, y - 2 * b + 0.05, Z, a + 0.02, 0.055, c + 0.02, 0.01)), GIFT
        B = y - 2 * b - 0.07
        s = np.abs(X)
        yield np.minimum(np.maximum(np.abs(np.hypot((s - 0.105) * 0.8, B) - 0.062) - 0.018, np.abs(Z) - 0.05), ball(X, B, Z, 0.05)), BOW
    # the fireplace on the right
    X, Z = x - FX, z + 2.35
    open_ = np.maximum(np.where(y > 1.0, np.hypot(X, y - 1.0), np.abs(X)) - 0.62, -(Z + 0.15))
    yield np.maximum(box(X, y - 1.0, Z, 1.15, 1.0, 0.45, 0.02), -np.maximum(open_, 0.12 - y)), HEARTH
    yield box(X, y - 2.08, Z - 0.06, 1.34, 0.085, 0.58, 0.02), MANTEL
    yield box(X, y - 0.05, Z - 0.7, 1.3, 0.06, 0.40, 0.02), HEARTH
    yield np.minimum(stick(X, y, Z, (-0.38, 0.22, 0.12), (0.36, 0.24, 0.05), 0.085), np.minimum(stick(X, y, Z, (-0.30, 0.22, -0.06), (0.40, 0.21, -0.1), 0.08), stick(X, y, Z, (-0.26, 0.40, 0.02), (0.28, 0.36, 0.0), 0.075))), LOGS
    d = None
    for i, a in enumerate((-0.80, 0.0, 0.80)):
        S = X - a
        e = melt(box(S, y - 1.70, Z - 0.56, 0.10, 0.26, 0.05, 0.04), stick(S, y, Z, (-0.02, 1.45, 0.56), (-0.17, 1.40, 0.58), 0.095, 0.085), 0.05)
        d = e if d is None else np.minimum(d, e)
    yield d, SOCK
    # the rails of the toy train, straight across the room
    yield np.minimum(box(x, y - 0.045, np.abs(z - 2.35) - 0.13, 30, 0.025, 0.018), np.maximum(np.maximum(np.abs(np.modf(np.abs(x + 40) / 0.24)[0] - 0.5) * 0.24 - 0.045, np.abs(y - 0.015) - 0.02), np.abs(z - 2.35) - 0.22)), RAIL


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#9A6844", "#A8283A", "#2E6E44", "#FFFFFF", "#FFD860", "#FFFFFF", "#FFFFFF", "#6A4A32", "#A8583E", "#7A4A2E", "#C82A3A", "#5A3A2A", "#8A8494", "#B07848")])[m].copy()
    f = m == FLOOR
    i = np.floor(z / 0.42)
    a = x / 2.4 + chance(i, 1.0)
    seam = (np.abs(np.modf(np.abs(z + 42) / 0.42)[0] - 0.5) > 0.465) | (np.abs(np.modf(np.abs(a + 30))[0] - 0.5) > 0.492)
    base = np.where(f[:, None], base * (0.76 + 0.30 * chance(i, np.floor(a)) + 0.2 * rough(x * 0.8, z * 8, 1.0, 2))[:, None] * np.where(seam, 0.55, 1)[:, None], base)
    r = np.hypot(x + 0.1, (z - 0.4) * 1.15)
    t = np.arctan2(z - 0.4, x + 0.1)
    c = m == RUG
    gold = (np.abs(r - 2.86) < 0.035) | (np.abs(r - 2.42) < 0.03) | (np.abs(np.abs(np.modf(np.abs(t + 9) * 5.1)[0] - 0.5) * 0.5 + np.abs(r - 2.64) - 0.14) < 0.035)
    base = np.where((c & (r > 2.42))[:, None], rgb("#24604A"), base)
    base = np.where((c & gold)[:, None], rgb("#F0CC78"), base) * np.where(c, 0.85 + 0.25 * chance(np.floor(x * 24), np.floor(z * 24)), 1)[:, None]
    g = m == TREE
    base = np.where(g[:, None], base * (0.45 + 1.1 * rough(x * 7, y * 9, z * 7))[:, None], base)
    # garland of gold beads around the tree
    k = np.clip((y - 0.55) / HIGH, 0, 1)
    turn = np.modf(np.abs(k * 6.4 + np.arctan2(z - TZ, x - TX) / 6.283 + 3))[0]
    base = np.where((g & (np.abs(turn - 0.5) < 0.055) & (np.modf(np.abs(x + 9) * 9)[0] < 0.7))[:, None], rgb("#FFD870") * 1.1, base)
    who, near = np.zeros(len(x), int), np.full(len(x), 9.0)
    if (m == BALL).any():
        for i, (a, b, c_, _) in enumerate(BALLS):
            q = (x - a) ** 2 + (y - b) ** 2 + (z - c_) ** 2
            who, near = np.where(q < near, i, who), np.minimum(near, q)
        pal = np.stack([rgb(v) for v in ("#E0243A", "#F4C040", "#E8ECF8", "#2A7AC8", "#C84AA0")])
        base = np.where((m == BALL)[:, None], pal[who % 5], base)
    for gx, gz, a, b, c_, turn_, col, rib in GIFTS:
        X, Z = spin(x - gx, z - gz, turn_)
        on = (np.abs(X) < a + 0.05) & (np.abs(Z) < c_ + 0.05) & (y < 2 * b + 0.22)
        band = (np.abs(X) < 0.05) | (np.abs(Z) < 0.05)
        dots = np.hypot(np.modf(np.abs(X + 5) / 0.16)[0] - 0.5, np.modf(np.abs(np.where(n[:, 1] > 0.5, Z + 5, y)) / 0.16)[0] - 0.5) < 0.17
        paper = np.where(dots[:, None], mix(rgb(col), rgb(rib), np.full(len(x), 0.45)), rgb(col))
        base = np.where((on & (m == GIFT))[:, None], np.where(band[:, None], rgb(rib), paper), base)
        base = np.where((on & (m == BOW))[:, None], rgb(rib), base)
    h = m == HEARTH
    s = np.where(np.abs(n[:, 0]) > 0.6, z, x)
    i = np.floor(y / 0.145)
    a = s / 0.32 + 0.5 * (i % 2)
    joint = (np.abs(np.modf(np.abs(a + 40))[0] - 0.5) > 0.45) | (np.abs(np.modf(np.abs(y / 0.145 + 9))[0] - 0.5) > 0.40)
    base = np.where(h[:, None], np.where(joint[:, None], rgb("#C8B0A0"), base * (0.7 + 0.5 * chance(np.floor(a), i))[:, None]), base)
    dark = h & (np.where(y > 1.0, np.hypot(x - FX, y - 1.0), np.abs(x - FX)) < 0.60) & (y > 0.12)
    base = np.where(dark[:, None], rgb("#3A2020"), base)
    k = m == SOCK
    base = np.where((k & (y > 1.84))[:, None], rgb("#F8F2EA"), np.where((k & (np.abs(x - FX) < 0.3))[:, None], rgb("#2E7A54"), base))
    hot = (m == LOGS) & (rough(x * 9, y * 9, z * 9) > 0.55)
    return dict(base=base, metal=(m == STAR) * 0.5 + (m == RAIL) * 0.5, gloss=(m == BALL) * 1.0 + (m == GIFT) * 0.35 + f * 0.35, thin=(m == TREE) * 0.2, emit=np.where(hot[:, None], rgb("#FF7A30") * 1.1, np.where((m == STAR)[:, None], rgb("#FFE48A") * (0.8 + 0.5 * n[:, 2:3]), 0)))


sky = fade([(0, "#C88A5A"), (0.5, "#6A4A6A"), (1, "#3A2A50")])
lamps = [((TX + 0.9, 1.3, 1.0), "#FFC070", 1.4), ((TX - 1.2, 2.2, 0.8), "#FFB060", 1.4), ((FX, 0.55, -1.4), "#FF8A3A", 1.5), ((TX, 3.4, 0.6), "#FFD890", 1.1)]
scene = Scene(parts, surface, [((-14, -0.05, -3), (14, 0.12, 10)), ((-2.7, 0, -2.7), (1.8, 5.1, 1.7)), ((1.5, 0, -2.9), (4.5, 2.25, -0.9))], sky, sun=(-0.4, 0.62, 0.66), warm="#FFD8A8", bright=0.62, cool="#7C78B8", dim=0.62, lamps=lamps, steps=130)
WALL = "#1E2A4A"


def back(o, d):
    b = (-2.9 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    glow = np.exp(-((x - TX) / 2.6) ** 2 - ((y - 2.0) / 2.2) ** 2) + 0.5 * np.exp(-((x - FX) / 1.6) ** 2 - ((y - 1.0) / 1.3) ** 2)
    a, c = np.modf(np.abs(x + 40) / 0.62)[0] - 0.5, np.modf(np.abs(y + 0.4 * (np.floor(np.abs(x + 40) / 0.62) % 2) + 8) / 0.8)[0] - 0.5
    leafy = (np.abs(a) + np.abs(c) * 1.2 < 0.20) & (np.abs(a) > 0.02)
    col = mix(rgb("#24345C"), rgb("#8A6A5E"), glow * 0.75) * np.where(leafy, 1.45, 1)[:, None]
    low = y < 1.0
    pan = np.abs(np.modf(np.abs(x + 40) / 0.8)[0] - 0.5) > 0.46
    col = np.where(low[:, None], rgb("#C8B8A8") * (0.35 + 0.55 * glow)[:, None] * np.where(pan, 0.7, 1)[:, None], col)
    col = np.where((np.abs(y - 1.04) < 0.05)[:, None], rgb("#E8DCC8") * (0.4 + 0.6 * glow)[:, None], col)
    col = mix(col, np.broadcast_to(rgb(WALL), col.shape), step(3.9, 5.3, y))
    return col, np.ones(len(x), bool)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
if MOOD == "day":                                                # by day the wall is lighter than its paint: the plain part above takes its color from there
    from tale import plain_wall
    WALL = plain_wall(pic, mask, 4, 60)
    OWN.add(WALL)
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 22, 0, 1)[:, None, None]
tree_ = np.zeros((H, W, 1))
pic = pic * k + flat * (1 - k)
# ---- the train: drawn on its own, so that it can drive
ENG, WHEEL, BRASS, CAR, LOAD, STACK = range(6)
CARS = [(-0.62, "#2A6AB0", "#F4C040"), (-1.42, "#E8B040", "#C82A3A"), (-2.22, "#2E8A5A", "#F0EAE0")]


def tparts(x, y, z):
    yield np.minimum(box(x - 0.10, y - 0.20, z, 0.36, 0.05, 0.16, 0.02), box(x + 0.10, y - 0.44, z, 0.15, 0.24, 0.16, 0.02)), ENG
    yield np.maximum(np.hypot(y - 0.36, z) - 0.135, np.abs(x - 0.25) - 0.22), STACK
    yield np.minimum(box(x + 0.10, y - 0.70, z, 0.20, 0.025, 0.20, 0.01), np.minimum(turned(np.hypot(x - 0.36, z), y - 0.46, [(0, 0.05), (0.12, 0.05), (0.18, 0.09), (0.22, 0.09)]), ball(x - 0.16, y - 0.50, z, 0.06))), BRASS
    d = None
    for a, r in ((0.36, 0.09), (0.12, 0.09), (-0.12, 0.12), *[(c + s, 0.09) for c, _, _ in CARS for s in (-0.2, 0.2)]):
        e = np.maximum(np.hypot(x - a, y - r) - r, np.abs(np.abs(z) - 0.17) - 0.025)
        d = e if d is None else np.minimum(d, e)
    yield d, WHEEL
    for a, _, _ in CARS:
        yield np.maximum(box(x - a, y - 0.29, z, 0.32, 0.14, 0.17, 0.02), -box(x - a, y - 0.42, z, 0.27, 0.13, 0.12)), CAR
        yield np.minimum(box(x - a + 0.08, y - 0.44, z, 0.13, 0.11, 0.10, 0.01), ball(x - a - 0.15, y - 0.43, z, 0.095)), LOAD
        yield box(x - a - 0.40, y - 0.18, z, 0.10, 0.018, 0.02), WHEEL


def tsurface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#C82A3A", "#3A3440", "#F0B848", "#FFFFFF", "#E8ECF8", "#2E7A54")])[m].copy()
    base = np.where(((m == ENG) & (np.abs(x + 0.10) < 0.08) & (np.abs(y - 0.52) < 0.08))[:, None], rgb("#FFE8A0") * 1.3, base)
    for a, c, l in CARS:
        base = np.where(((m == CAR) & (np.abs(x - a) < 0.36))[:, None], rgb(c), base)
        base = np.where(((m == LOAD) & (np.abs(x - a) < 0.36))[:, None], rgb(l), base)
        base = np.where(((m == CAR) & (np.abs(x - a) < 0.36) & (np.abs(y - 0.29) < 0.025))[:, None], rgb("#FBF4E0"), base)
    return dict(base=base, metal=(m == BRASS) * 0.9, gloss=0.5 * (m != LOAD))


train = Scene(tparts, tsurface, [((-2.7, 0, -0.25), (0.6, 0.8, 0.25))], sky, sun=(-0.4, 0.62, 0.66), warm="#FFD8A8", bright=0.85, cool="#7C78B8", dim=0.7, lamps=[((-1, 1.5, 1.0), "#FFC070", 1.4)])
ts = 41 * 14 / (14 - 2.35)
tw, th = int(3.4 * ts), int(0.95 * ts)
tpic, tcov, _ = train.picture(tw, th, (-1.05, 2.5, 14), (-1.05, 0, 0), ts, (0.5, 0.92))
sheet = Sheet([(pic, mask), (tpic, tcov > 0.5)], 70, keep=("#FFFFFF", WALL))
rows = sheet.rows(pic, mask)
rows[0] = SIGNS[len(sheet.pal) - 1] * W
layers = shot.cut(sheet, rows, 0.4)
tx, ty = shot.spot(0, 0.07, 2.35)
engine = sheet.tile(sheet.rows(tpic, tcov > 0.5), shot.cell, 0.7, shot.at, (0, ty), (0.5, 0.92))[0]
engine.pop("tile")
engine["moves"] = [move("x", 24, (0, -560), (0.75, 560), (1, 560), ease="line"), move("y", 0.5, 0, -0.6, 0)]
puffs = []
for i in range(5):
    puffs.append(pixels([".xx.", "xxxx", "xxxx", ".xx."], {"x": "#E8E4F0"}, shot.cell, 0.69, shot.at, (66, ty - 40), alpha=0.5, moves=[move("x", 24, (0, -560), (0.75, 560), (1, 560), ease="line"), move("x", 2, 0, -34, phase=i / 5, ease="line"), move("y", 2, 0, -20, phase=i / 5, ease="line"), move("alpha", 2, 0, 1, 0.6, 0, phase=i / 5)]))
lamps_ = []
for c, (col, soft) in enumerate((("#FFF0B0", "#FFC850"), ("#FF9A8A", "#FF4A4A"), ("#A8E0FF", "#4AA8FF"), ("#B8FFC0", "#4AE07A"))):
    for half in range(2):
        l = LIGHTS[c::4][half::2]
        pts = [shot.spot(a, b, z_ + 0.12) for a, b, z_, _ in l]
        c_ = shot.cell
        beat = [move("alpha", (4, 6, 3, 8)[c], 1, 0.30, 1, phase=half * 0.5)]
        lamps_.append(path("".join(rect(round(u - 1.5 * c_, 1), round(v - 0.5 * c_, 1), 5, 1.7) + rect(round(u - 0.5 * c_, 1), round(v - 1.5 * c_, 1), 1.7, 5) for u, v in pts), soft, 0.6, shot.at, moves=beat))
        lamps_.append(path("".join(rect(round(u - 0.5 * c_, 1), round(v - 0.5 * c_, 1), 1.7, 1.7) for u, v in pts), col, 0.6, shot.at, moves=beat))
fx, fy = shot.spot(FX, 0.42, -2.3)
fire = [l for i, (a, s_) in enumerate(((-16, 1.1), (0, 1.5), (15, 1.2), (-7, 1.2), (8, 1.0))) for l in burning(shot.at, (fx + a, fy), shot.cell * 0.72, s_, i * 0.23 % 1, 0.55, 1.0)]
stx, sty = shot.spot(TX, 0.55 + HIGH + 0.13, TZ)
write(__file__, [path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.4, shot.at), *layers, *fire, *lamps_, *halo(shot.at, [(stx, sty, 60), (fx, fy - 12, 80)], "#FFC070", 0.40, every=3, depth=0.58, levels=3), *puffs, engine, shot.under("#6A4430")], [WALL, WALL], [0, 1], L, still=9)
