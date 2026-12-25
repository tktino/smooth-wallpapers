"""Writes live.json: Saint Lucy, 13 December: the crown of candles and saffron buns by a window, snow outside. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.685), (0, 4.7, 14), 0, 44, 212, 144)
CLOTH, LEAF, BERRY, WAX, CHINA, BUN, RAISIN, COFFEE, BRASS, RIBBON = range(10)            # decimetres
CROWN = (0.0, 0.42, -0.55)
SPOTS = [(CROWN[0] + 1.0 * math.cos(math.radians(a)), CROWN[2] + 1.0 * math.sin(math.radians(a))) for a in (90, 141.4, 192.9, 244.3, 295.7, 347.1, 38.6)]
TALL = 1.62
BUNS = [(-0.86, 0.22, 1.42, 24), (0.38, 0.22, 1.36, -22), (-0.70, 0.22, 2.24, -14), (0.42, 0.22, 2.20, 16), (-0.16, 0.66, 1.98, -14)]


def lie(x, y, z, b):
    """Into the space of one bun; the last one leans on the others and shows its face."""
    bx, by, bz, turn_ = b
    x, y, z = x - bx, y - by, z - bz
    if b is BUNS[-1]:
        y, z = spin(y, z, 58)
    u, w = spin(x / 1.3, z / 1.3, turn_)
    return u, y, w


def curl(u, w):
    """An S whose ends roll in: distance to its middle line."""
    s = np.where(u + w * 0.35 > 0, 1, -1)
    a, b = u * s, w * s                                          # both halves are the same, turned by half
    a, b = a - 0.24, b - 0.02
    r, t = np.hypot(a, b), np.arctan2(b, a)
    k = 0.215 - 0.030 * t / 3.14159
    ring = np.abs(r - k)
    core = np.abs(r - 0.055)
    return np.minimum(ring, core)


def parts(x, y, z):
    fold = 0.02 * np.sin(x * 1.5 + np.sin(z * 1.1) * 1.5)
    yield box(x, y + 0.1 - fold, z - 0.5, 14, 0.09, 2.9, 0.03), CLOTH
    yield np.maximum(np.abs(z - 3.42 - 0.04 * np.sin(x * 5) * np.clip(-y, 0, 1)) - 0.03, np.maximum(y, -5 - y)) * 0.9, CLOTH
    # the crown: lingonberry leaves and berries, seven candles
    X, Y, Z = x - CROWN[0], y - CROWN[1], z - CROWN[2]
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    t = np.arctan2(Y, r - 1.0)
    q = np.hypot(r - 1.0, Y)
    i, j = np.round(a * 9.0), np.round(t * 2.2 + (np.round(a * 9.0) % 2) * 0.5)
    f, g = a - i / 9.0, t - (j - (i % 2) * 0.5) / 2.2
    lift = 0.27 + 0.05 * chance(i, j)
    leafy = np.sqrt((f * r * 1.0) ** 2 / 0.055 ** 2 + (g * q) ** 2 / 0.095 ** 2 + (q - lift) ** 2 / 0.035 ** 2)
    yield np.minimum((leafy - 1) * 0.022, q - 0.25), LEAF
    i = np.round(a * 3.6)
    f = a - i / 3.6
    s = 0.9 + 1.4 * chance(i, 4)
    yield ball(f * r, Y - 0.31 * np.sin(s), r - 1.0 - 0.31 * np.cos(s), 0.062) * 0.8, BERRY
    d = e = None
    for cx, cz in SPOTS:
        c = np.hypot(x - cx, z - cz)
        v = tube(c, y - (TALL + 0.6) / 2, 0.075, (TALL - 0.6) / 2, 0.02)
        w = turned(c, y, [(0.60, 0.10), (0.66, 0.17), (0.74, 0.20), (0.77, 0.19)])
        d, e = (v, w) if d is None else (np.minimum(d, v), np.minimum(e, w))
    yield d, WAX
    yield e, BRASS
    # a red ribbon, tied in front
    u, v, w = x + 0.0, y - 0.38, z - (CROWN[2] + 1.28)
    s = np.abs(u)
    loop = np.abs(np.hypot((s - 0.24) / 1.5, v - 0.02 - s * 0.15) - 0.12) - 0.016
    yield np.maximum(loop, np.abs(w) - 0.055) * 0.7, RIBBON
    tail = np.maximum(np.maximum(np.abs(s - 0.10 - (0.0 - v) * 0.5) - 0.055, np.abs(w - 0.04) - 0.015), np.maximum(v, -0.34 - v))
    yield np.minimum(tail * 0.8, ball(u, v, w - 0.03, 0.075)), RIBBON
    # a plate of saffron buns
    r = np.hypot(x + 0.25, z - 1.80)
    yield turned(r, y, [(0, 0.8), (0.04, 0.85), (0.08, 1.1), (0.13, 1.32), (0.15, 1.32)]), CHINA
    d = e = None
    for b_ in BUNS:
        u, h, w = lie(x, y, z, b_)
        line = curl(u, w)
        body = (np.sqrt(line ** 2 + (h * 0.62 / 1.3) ** 2) - 0.092) * 1.3
        v = np.maximum(np.minimum(body, ball(u, (h + 0.04), w, 0.42, 0.09, 0.19)), np.hypot(u, w) - 0.62)
        d = v if d is None else np.minimum(d, v)
        v = np.minimum(ball(u - 0.24, h - 0.20, w - 0.02, 0.066, 0.07, 0.058), ball(u + 0.24, h - 0.20, w + 0.02, 0.066, 0.07, 0.058))
        e = v if e is None else np.minimum(e, v)
    yield d * 0.75, BUN
    yield e, RAISIN
    # coffee in a small cup with a saucer
    for cx, cz in ((1.62, 1.25), (-1.95, 0.85), (2.9, 1.9)):
        r = np.hypot(x - cx, z - cz)
        yield turned(r, y, [(0, 0.28), (0.03, 0.3), (0.06, 0.45), (0.10, 0.54), (0.115, 0.54)]), CHINA
        yield np.maximum(turned(r, y - 0.07, [(0, 0.17), (0.05, 0.18), (0.14, 0.27), (0.30, 0.33), (0.46, 0.35)]), -turned(r, y - 0.12, [(0.02, 0.1), (0.1, 0.22), (0.26, 0.30), (0.6, 0.325)])), CHINA
        yield tube(r, y - 0.42, 0.31, 0.02), COFFEE
        yield np.maximum(np.hypot(np.hypot(x - cx - 0.37, y - 0.31) - 0.11, z - cz) - 0.032, cx + 0.31 - x), CHINA


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F6F2EA", "#2E7A3A", "#D8202E", "#FBF3E2", "#FBFAF6", "#F0B428", "#3A1A20", "#4A2412", "#EDB548", "#D02032")])[m].copy()
    # red cross-stitch on the linen: stars and hearts in rows of small squares
    c = m == CLOTH
    v = np.where(z > 3.35, 3.4 - y, z)
    i, j = np.floor(x / 0.075), np.floor(v / 0.075)
    a, b = np.abs((i + 900) % 18 - 9), j - 43
    row = lambda k: np.abs(b - k)
    pattern = ((row(8) + a < 6) & ((row(8) + a) % 2 == 0)) | (row(16) == 0) & (i % 2 == 0) | (row(0) == 0) & (i % 2 == 0)
    pattern &= (v > 2.95) & (v < 4.9)
    base = np.where((c & pattern)[:, None], rgb("#C8283A"), base)
    base = np.where(c[:, None], base * (0.95 + 0.05 * np.sin(x * 55) * np.sin((z + y) * 55))[:, None], base)
    r, t = np.hypot(x + 0.25, z - 1.80), np.arctan2(z - 1.80, x + 0.25)
    china = m == CHINA
    deco = china & (r < 1.36) & (y < 0.2) & ((np.abs(r - 1.27) < 0.022) | (np.abs(r - 1.12 - 0.045 * np.cos(t * 18)) < 0.018))
    rim = china & (((y > 0.485) & (y < 0.525)) | (y > 0.22) & (y < 0.42) & (np.abs(np.modf(np.abs(np.arctan2(z % 1 - 0.5, x % 1 - 0.5)) * 2.4)[0] - 0.5) < 0.07))
    base = np.where((deco | rim)[:, None], rgb("#2F5FA8"), base)
    b = m == BUN
    up = np.clip((n[:, 1] * 0.8 + n[:, 2] * 0.5 - 0.35) * 1.6, 0, 1)
    groove = np.zeros(len(p), bool)
    for b_ in BUNS:
        u, h, w = lie(x, y, z, b_)
        groove |= (np.hypot(u, w) < 0.56) & (np.abs(h - 0.08) < 0.17) & (curl(u, w) > 0.056) & (np.hypot(np.abs(u) - 0.24, w) < 0.23)
    base = np.where(b[:, None], mix(rgb("#F8C83A"), rgb("#B8601A"), up * (0.30 + 0.65 * rough(x * 5, y * 5, z * 5))) * np.where(groove, 0.50, 1)[:, None], base)
    l = m == LEAF
    base = np.where(l[:, None], base * (0.45 + 1.0 * chance(np.round(np.arctan2(z - CROWN[2], x) * 9), np.round(y * 14)))[:, None], base)
    w = m == WAX
    glow = np.clip((y - TALL + 0.45) / 0.6, 0, 1) ** 2
    base = base + rgb("#FFB45A") * (glow * 1.0 * w)[:, None]
    return dict(base=base, metal=(m == BRASS) * 0.9, gloss=china * 0.7 + b * 0.5 + np.isin(m, (BERRY, COFFEE)) * 0.9 + l * 0.35, thin=w * 0.6)


night = fade([(0, "#4A3440"), (0.3, "#3A2A44"), (1, "#1E1A34")])
scene = Scene(parts, surface, [((-14, -5.1, -2.5), (14, 0.05, 3.6)), ((-2.6, 0, -2.0), (3.6, 1.75, 3.3))], night, sun=(-0.35, 0.75, 0.35), warm="#FFD0A0", bright=0.42, cool="#8088D0", dim=0.50, lamps=[((0, TALL + 0.45, CROWN[2]), "#FFA850", 2.6), ((0, TALL + 0.5, CROWN[2] + 1), "#FFB060", 1.7), ((0, 2.5, 7.0), "#FFC890", 2.6)])
WALL = "#3E1A28"


def pane(x, y):
    """The window: (the glass, the frame, how far from the edge of its part)."""
    a = np.abs(x)
    glass = (a < 2.35) & (y < 3.35)
    bars = (a < 0.09) | (np.abs(y - 1.75) < 0.07) | (a > 2.21) | (y > 3.21)
    case = (a < 2.75) & (y < 3.72) & ~glass
    return glass & ~bars, glass & bars | case, a


def room(o, d):
    b = (-4.5 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    glass, frame, a = pane(x, y)
    glow = np.exp(-((x / 4.2) ** 2 + ((y - 1.2) / 2.6) ** 2))
    i, j = x / 0.62, y / 0.62
    u, v = np.abs(np.modf(np.abs(i))[0] - 0.5), np.abs(np.modf(np.abs(j + 20))[0] - 0.5)
    motif = (u + v < 0.16) | (np.abs(u + v - 0.33) < 0.035)
    c = mix(rgb(WALL), rgb("#B8584A"), glow * 0.75) * np.where(motif & (glow > 0.03), 1.22, 1.0)[:, None]
    edge = np.minimum(np.abs(a - 2.55), np.abs(y - 3.53))
    wood = mix(rgb("#8A6A6A"), rgb("#FFEAD0"), np.clip(glow * 1.2 + 0.05, 0, 1)) * np.where((edge < 0.03) & (a > 2.35) | (np.abs(a - 0.045) < 0.02) | (np.abs(a - 2.35) < 0.04) & (y < 3.4) | (np.abs(y - 3.35) < 0.04) & (a < 2.4), 0.55, 1)[:, None]
    # a little snow lies on the bars
    c = np.where(frame[:, None], wood, c)
    lies = glass & ((y - 1.82 < 0.07 + 0.05 * np.sin(x * 5)) & (y > 1.8))
    c = np.where(lies[:, None], rgb("#DCE6FF"), c)
    return c, ~glass | lies


pic, cover, _ = shot.take(scene, room)
mask = cover > 0.5
H, W = mask.shape
Y = (np.arange(H) + 0.5 - shot.up)
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((Y + shot.up) / 26, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = Sheet([(pic, mask)], keep=("#C8283A", "#2F5FA8", "#F8C83A", WALL))
rows = sheet.rows(pic, mask)
rows[0] = "".join(SIGNS[len(sheet.pal) - 1] for _ in rows[0])
layers = shot.cut(sheet, rows, 0.3)
# ---- outside: the blue night, spruces under snow
x = (np.arange(W) + 0.5 - W / 2) / 44 * 18.5 / 14
y = ((-Y / 44) - 4.7) * 18.5 / 14 + 4.7
x, y = np.meshgrid(x, y)
out_ = np.zeros((H, W, 3))
on = np.zeros((H, W), bool)
for k, (many, high, c0, c1, base) in enumerate(((0.52, 2.2, "#3A4A86", "#7A8CC8", 0.6), (0.85, 3.1, "#1E3452", "#C8D6F6", -0.2))):
    i = np.floor(x / many + k * 0.5)
    f = np.abs(x / many + k * 0.5 - i - 0.5) * many
    top = base + high * (0.55 + 0.45 * chance(i, k + 3))
    q = (top - y) / high
    saw = 0.42 * many * np.clip(q * 1.5, 0, 1.1) * (0.62 + 0.38 * np.modf(np.clip(q, 0, 9) * 7)[0])
    tree = (q > 0) & (f < saw)
    snowy = np.modf(np.clip(q, 0, 9) * 7)[0] + 0.35 * (chance(np.floor(x * 14), np.floor(y * 14)) - 0.5) > 0.55
    c = np.where(snowy[..., None], rgb(c1), rgb(c0))
    out_, on = np.where(tree[..., None], c, out_), on | tree
drift = y < 0.35 + 0.25 * np.sin(x * 1.3 + 1) + 0.12 * np.sin(x * 3.1)
out_ = np.where(drift[..., None], mix(rgb("#8A9AD8"), rgb("#EAF0FF"), np.clip(0.5 + 0.5 * np.sin(x * 1.3 + 0.2), 0, 1)), out_)
on = (on | drift) & (np.abs(x) < 2.4) & (y < 3.4) & ~mask
out_ = np.clip(out_, 0, 1) ** (1 / 2.2)
far = Sheet([(out_, on)], 24)
trees = shot.cut(far, far.rows(out_, on, 0.04), 0.3)
flake = lambda s: [(rect(0, 0, s, s), "#FFFFFF")]
snow = falling(90, (16, 34), [flake(1.7), flake(1.7), flake(3.3)], L, seed=4, sway=(2, 6), depth=0.3, alpha=0.9)
cover_ = path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.3, shot.at)
flames, shine = [], []
for i, (x, z) in enumerate(sorted(SPOTS, key=lambda s: s[1])):
    u, v = shot.spot(x, TALL, z)
    shine.append((u, v - 8, 80))
    flames += burning(shot.at, (u, v + 3), shot.cell, 0.55, i * 0.37 % 1)
write(__file__, [*trees, *snow, cover_, *layers, *halo(shot.at, shine, levels=4), *flames, shot.under("#9A8482", 0.3)], ["#101A44", "#1C2C62", "#34488C"], [0, 0.36, 0.60], L, still=1)
