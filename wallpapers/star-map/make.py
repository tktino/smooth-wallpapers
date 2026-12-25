"""Writes live.json: Made-up constellations draw themselves over a mountain with a small observatory: a cat, a teapot, a whale, a kite. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#F0A890"), (0.35, "#8A78B8"), (1, "#3E4A90")]) if DAY else fade([(0, "#4A4A98"), (1, "#101848")])
LIGHT = dict(sun=(-0.62, 0.42, 0.62), warm="#FFD0A8" if DAY else "#A8B4FF", bright=0.95 if DAY else 0.52, cool="#8A88D0" if DAY else "#4A50A8", dim=0.60)
AT = (0.5, 0.87)
shot = Shot(AT, (0, 2.0, 14), 0, 34, 122, 62, wide=376)
GROUND, DOME, WALLB, SLIT, TUBE_, DOOR, TREE, TRUNK, ROCK, PATHM, MAN, COAT = range(12)
hill = lambda x, z: 0.95 * np.exp(-((x - 1.2) / 2.3) ** 2 - ((z + 0.8) / 2.6) ** 2) - 0.10 * np.maximum(z, 0) + 0.35 * (rough(x * 0.45 + 3, z * 0.45, 0.0, 3) - 0.5)
r_ = np.random.RandomState(4)
TREES = [(-4.6, -1.2, 1.7), (-3.7, -2.0, 1.4), (-3.0, 0.2, 1.25), (-5.2, 0.8, 1.5), (-2.3, -1.5, 1.1), (4.3, -1.0, 1.5), (5.1, 0.2, 1.7), (3.8, 1.4, 1.1), (-4.1, 1.9, 1.2), (5.0, 1.9, 1.3)]
DX, DZ = 1.2, -0.9
G0 = float(hill(np.array(DX), np.array(DZ)))


def parts(x, y, z):
    yield (y - hill(x, z)) * 0.8, GROUND
    X, Y, Z = x - DX, y - G0, z - DZ
    q = np.hypot(X, Z)
    yield np.minimum(np.maximum(q - 0.95, np.abs(Y - 0.42) - 0.45), np.maximum(q - 1.03, np.abs(Y - 0.88) - 0.05)), WALLB
    A, B = spin(X, Z, 35)
    dome = np.abs(np.sqrt(X * X + (Y - 0.92) ** 2 + Z * Z) - 0.95) - 0.03
    slit = np.maximum(np.abs(A) - 0.20, np.minimum(-B, 9) + 0.0 - (Y > 1.75) * 0.5)
    yield np.maximum(np.maximum(dome, 0.92 - Y), -slit) * 0.8, DOME
    yield np.maximum(np.maximum(np.abs(np.abs(A) - 0.23) - 0.035, np.abs(np.sqrt(X * X + (Y - 0.92) ** 2 + Z * Z) - 0.99) - 0.03), np.maximum(-B, 0.92 - Y)), SLIT
    s = np.array([-math.sin(math.radians(35)), 0, math.cos(math.radians(35))])
    p0, p1 = (0, 1.05, 0), (0.0 + s[0] * -0.80 * -1, 1.92, s[2] * 0.80)
    yield np.minimum(stick(X, Y, Z, p0, p1, 0.115, 0.135), stick(X, Y, Z, p0, (0, 0.9, 0), 0.10)), TUBE_
    yield np.maximum(np.maximum(np.abs(X + 0.25) - 0.15, np.abs(Y - 0.27) - 0.28), np.abs(q - 0.95) - 0.03), DOOR
    d = t = None
    for u, v, h in TREES:
        g = float(hill(np.array(u), np.array(v)))
        yy = (y - g) / h
        r = np.hypot(x - u, z - v)
        f = np.clip(1 - (yy - 0.12) / 0.88, 0, 1)
        lay = np.modf(np.abs(yy * 6.5))[0]
        a = np.arctan2(z - v, x - u)
        w = h * 0.30 * f * (0.70 + 0.42 * (1 - lay)) * (1 + 0.10 * np.sin(a * 7 + np.floor(yy * 6.5) * 2))
        e = np.maximum(r - w, np.maximum(0.12 - yy, yy - 1) * h) * 0.55
        k = np.maximum(r - 0.05 * h, np.abs(y - g - 0.08 * h) - 0.10 * h)
        d, t = (e, k) if d is None else (np.minimum(d, e), np.minimum(t, k))
    yield d, TREE
    yield t, TRUNK
    # somebody with a small telescope of their own, and a lamp
    g = float(hill(np.array(-0.95), np.array(1.2)))
    U, W, T = x + 0.95, y - g, z - 1.2
    yield np.min([stick(U, W, T, (0, 0.34, 0), (0.03, 0.62, 0), 0.105, 0.080), stick(U, W, T, (-0.04, 0.02, 0.04), (-0.02, 0.34, 0.02), 0.045), stick(U, W, T, (0.07, 0.02, -0.03), (0.03, 0.34, -0.02), 0.045), stick(U, W, T, (0.03, 0.60, 0.07), (0.22, 0.62, 0.05), 0.032)], 0), COAT
    yield ball(U - 0.06, W - 0.78, T, 0.085, 0.095, 0.085), MAN
    yield np.min([stick(U, W, T, (0.20, 0.70, 0), (0.62, 1.02, 0), 0.030, 0.055)] + [stick(U, W, T, (0.40, 0.82, 0), (0.40 + a, 0.0, b), 0.013) for a, b in ((0.17, 0.05), (-0.12, 0.12), (-0.02, -0.16))], 0), TUBE_


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A7A5A", "#E8ECF4", "#E0D4C4", "#98A0B4", "#C89A4A", "#7A4A34", "#2E5E52", "#5A4034", "#8A8A98", "#C8B090", "#E8B090", "#C8483E")])[m].copy()
    emit = np.zeros_like(base)
    g = m == GROUND
    k = rough(x * 3, z * 3, 0.0, 4)
    c = mix(rgb("#3E6248"), rgb("#7A9A62"), np.clip(k * 1.5 - 0.25, 0, 1))
    c = np.where((rough(x * 1.1, z * 1.1, 4.0, 3) > 0.60)[:, None], mix(rgb("#7A7A88"), rgb("#A0A0B0"), rough(x * 6, z * 6)), c)
    way = np.abs(x - (0.95 - 0.55 * (z + 0.2) - 0.35 * np.sin(z * 1.4))) < 0.17 + 0.05 * rough(x * 5, z * 5)
    c = np.where((way & (z > -0.1))[:, None], mix(rgb("#A89070"), rgb("#C8B090"), k), c)
    base = np.where(g[:, None], c, base)
    d = m == DOME
    a = np.arctan2(z - DZ, x - DX)
    base = np.where((d & (np.abs(np.modf(np.abs(a / 0.35 + 40))[0] - 0.5) < 0.05))[:, None], base * 0.72, base)
    w = m == WALLB
    br = (np.modf(np.abs(y * 9))[0] < 0.14) | (np.modf(np.abs(a * 6 + 0.5 * (np.floor(y * 9) % 2) + 40))[0] < 0.07)
    base = np.where((w & br)[:, None], base * 0.78, base)
    wn = w & (np.hypot((a - 0.95) * 0.95, y - G0 - 0.45) < 0.12) | w & (np.hypot((a - 2.65) * 0.95, y - G0 - 0.45) < 0.12)
    emit = np.where(wn[:, None], rgb("#FFD070"), emit)
    t = m == TREE
    base = np.where(t[:, None], base * (0.7 + 0.6 * rough(x * 8, y * 8, z * 8, 2))[:, None], base)
    h = (m == MAN) & ((y - hill(np.array(-0.95), np.array(1.2)) > 0.80) | (x < -0.93))
    base = np.where(h[:, None], rgb("#4A3028"), base)
    return dict(base=base, emit=emit, gloss=np.where(d | (m == TUBE_), 0.35, 0.03), thin=np.where(t, 0.2, 0))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    for i, (h, a, s, c1, c2) in enumerate(((2.6, 5.2, 3.0, "#8A7AB8", "#A890C0") if DAY else (2.6, 5.2, 3.0, "#3A4488", "#4A5498"), (0.7, 4.0, 8.0, "#5E5E98", "#7A74A8") if DAY else (0.7, 4.0, 8.0, "#262E68", "#323C7A"))):
        e = h + a * (rough(x / 6 + s, s, 0.0, 5) - 0.42)
        k = rough(x * 0.8 + s, y * 0.8 + x * 0.3, 0.0, 4)
        c = np.where(((y > e - 1.0 - 1.4 * k) & (i == 0))[:, None], rgb("#F8D8D8" if DAY else "#8A94D0"), mix(rgb(c1), rgb(c2), np.clip(k * 2 - 0.5, 0, 1)))
        out.append((far(c), ok & (y < e)))
    return layer(out)


bp, bc, _ = shot.take(Scene(parts, surface, [((-6.5, -1.5, -3.5), (6.5, 3.6, 5.2))], SKY_, **LIGHT, lamps=[((-0.55, 1.0, 1.7), "#FFC070", 0.8), ((DX, G0 + 1.4, DZ), "#FFB060", 0.5)]), far_back)
mask = bc > 0.5
sheet = Sheet([(bp, mask)], 64)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = []
# ---- the sky: many small stars and the Milky Way, thin and quiet behind the clock
H, W = 402, 376
yy, xx = np.mgrid[0:H, 0:W].astype(F)
u = (xx - 188) * 0.75 + (yy - 200) * 0.62
band = np.exp(-((u - 20) / 46) ** 2) * (0.35 + 1.1 * rough(xx / 26, yy / 26, 2.0, 5))
quiet = step(200, 262, yy)                                       # almost nothing where the clock is
val = band * (0.12 + 0.88 * quiet)
bay = np.tile(BAYER, (H // len(BAYER) + 1, W // len(BAYER) + 1))[:H, :W] + 0.5
lv = np.floor(np.clip(val - 0.38, 0, 1) * 5 + bay * 0.9)
ch = np.full((H, W), ".")
ch[lv >= 1] = "a"; ch[lv >= 2] = "b"; ch[lv >= 3] = "c"
st = chance(xx, yy)
ch[st < 0.0012 + 0.003 * (0.3 + band) * quiet] = "d"
ch[st < 0.0004 + 0.0005 * quiet] = "e"
ch[(yy < 215) & (st >= 0.0007) & (st < 0.02) & (ch == "d")] = "."
ch[(yy < 215) & (ch == "e")] = "d"
if DAY:
    ch[(yy < 215) & (ch == "d")] = "c"
INK = dict(a="#5A5498", b="#7A6CAC", c="#9A84BC", d="#D8D0F0", e="#FFFFFF") if DAY else dict(a="#1E2A66", b="#2C387A", c="#40488E", d="#8A9ADC", e="#E8F0FF")
kit.OWN.update(INK.values())
ch[:200, 188:] = ch[:200, :188]                                  # above, half of the sky is used twice
rows = ["".join(r) for r in ch]
kit.OWN.update(["#FFFFFF", "#FFE9A8", "#A8C8FF", "#7A9AF0"])
for a0, b0 in [(a, 0) for a in range(0, W, 47)] + [(0, 200), (188, 200)]:
    if True:
        part = [r[a0:a0 + (188 if b0 else 47)].rstrip(".") or "." for r in rows[b0:b0 + 202 if b0 else 200]]
        part[0] = part[0].ljust(188 if b0 else 47, ".")
        layers.append(pixels(part, INK, C, 0.02, (0.5, 0), (round((a0 - W / 2) * C, 2), round(b0 * C, 2)), (0, 0)))
# ---- the pictures in the stars: points (x, y) around their middle and which are joined, in the order they are drawn
CAT = ([(-34, -8), (-28, -30), (-16, -20), (-4, -20), (8, -32), (12, -10), (4, 4), (18, 16), (22, 40), (-14, 40), (-12, 14), (-22, 4), (40, 30), (48, 8)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 0), (8, 12), (12, 13)])
POTS = ([(-26, -10), (22, -10), (30, 22), (-32, 22), (-2, -24), (-54, -12), (-46, 6), (44, -4), (42, 14)], [(0, 1), (1, 2), (2, 3), (3, 0), (0, 4), (4, 1), (0, 6), (6, 5), (5, 3), (1, 7), (7, 8), (8, 2)][:12])
WHALE = ([(-56, 2), (-40, -18), (-8, -24), (22, -10), (42, 2), (60, -20), (62, 8), (20, 16), (-20, 22), (-44, 16), (-14, -40), (-2, -46), (-26, -44)], [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 4), (4, 7), (7, 8), (8, 9), (9, 0), (2, 10), (10, 11), (10, 12)])
KITE = ([(0, -40), (22, -10), (0, 28), (-22, -10), (6, 44), (-6, 56), (8, 70)], [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2), (3, 1), (2, 4), (4, 5), (5, 6)])
def drawn(points, joins, k):
    """Bitmap of all lines up to number k, and only of line k."""
    xs, ys = [q[0] for q in points], [q[1] for q in points]
    x0, y0, w, h = min(xs) - 3, min(ys) - 3, max(xs) - min(xs) + 7, max(ys) - min(ys) + 7
    g = [["."] * w for _ in range(h)]
    a, b = joins[k]
    p, q = points[a], points[b]
    n = max(abs(p[0] - q[0]), abs(p[1] - q[1]))
    for i in range(n + 1):
        if 3 <= i <= n - 3 and i % 4 != 3:
            g[round(p[1] + (q[1] - p[1]) * i / n) - y0][round(p[0] + (q[0] - p[0]) * i / n) - x0] = "l"
    return ["".join(r) for r in g], x0, y0
SHOWN = [(CAT, -92, -372, 0), (POTS, 72, -290, 0.25), (WHALE, -84, -246, 0.5), (KITE, 100, -424, 0.75)]
for (pts, joins), ox, oy, ph in SHOWN:
    n = len(joins)
    # the stars themselves stay all the time
    x0, y0 = min(q[0] for q in pts) - 3, min(q[1] for q in pts) - 3
    g = [["."] * (max(q[0] for q in pts) - x0 + 4) for _ in range(max(q[1] for q in pts) - y0 + 4)]
    for x, y in pts:
        i = (x * 7 + y * 3) % 5
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) <= (2 if i < 2 else 1):
                    g[y + dy - y0][x + dx - x0] = "w" if dx == dy == 0 or (i < 2 and abs(dx) + abs(dy) == 1 and dx) else "b" if i % 2 else "a"
    layers.append(lone(["".join(q) for q in g], {"a": "#A8C8FF", "b": "#FFE9A8", "w": "#FFFFFF"}, 1.12, 0.06, AT, (ox + (x0 - 0.5) * 1.12, oy + (y0 - 0.5) * 1.12), (0, 0)))
    # lines come in groups, so that there are not too many layers
    size = math.ceil(n / 4)
    for g in range(0, n, size):
        full = [drawn(pts, joins, k) for k in range(g, min(n, g + size))]
        rows_ = ["".join(next((c for c in q if c != "."), ".") for q in zip(*r)) for r in zip(*[f[0] for f in full])]
        t0 = 0.03 + 0.05 * g / size
        layers.append(lone(rows_, {"l": "#7A9AF0"}, 1.12, 0.05, AT, (ox + (full[0][1] - 0.5) * 1.12, oy + (full[0][2] - 0.5) * 1.12), (0, 0), moves=[move("alpha", 24, (0, 0), (round(t0, 3), 0), (round(t0 + 0.04, 3), 1), (0.70, 1), (0.82, 0), (1, 0), phase=ph)]))
layers += shot.cut(sheet, sheet.rows(bp, mask), 0.3)
x, y = shot.spot(DX, G0 + 1.2, DZ)
layers += halo(AT, [(x, y, 60)], "#FFC070", 0.24, every=12, depth=0.4, levels=4)
# a shooting star now and then
for i, (x, y, e) in enumerate(((150, -350, 12), (90, -230, 24))):
    layers.append(pixels(["w.......", ".wx.....", "..xx....", "....xl..", "......l.", ".......l"][::1], {"w": "#FFFFFF", "x": "#A8C8FF", "l": "#7A9AF0"}, C * 1.4, 0.08, AT, (x, y), moves=[move("x", e, (0, 0), (0.30, 0), (0.36, -170), (1, -170), phase=0.37 * i), move("y", e, (0, 0), (0.30, 0), (0.36, -118), (1, -118), phase=0.37 * i) if False else move("y", e, (0, 0), (0.30, 0), (0.36, 0 - 118), (1, -118), phase=0.37 * i), move("alpha", e, (0, 0), (0.30, 0), (0.32, 1), (0.36, 0), (1, 0), phase=0.37 * i)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(bp[-3:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#3A4488", "#5E5A9C", "#A87CA8", "#F0A890"] if DAY else ["#0B1138", "#141C50", "#2A326E", "#4A4A90"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.40, 0.66, 0.84], L, still=6.0)
