"""Writes live.json: Holi: plates with heaps of colored powder on the steps of a courtyard, clay pots, garlands, and clouds of color in the air. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.78), (0, 2.5, 12), 0, 44, 215, 100)
WALL, FLOOR, PLATE, HEAP, POT, WATER, PETAL, LEAF, DARK, TRIM = range(10)
COLORS = ("#E8246E", "#F8B414", "#2A8CE0", "#38B04A", "#8A3CC8", "#F06A1E")
HEAPS = [(-1.05, 0.62, 1.10, 0), (-0.42, 0.62, 1.30, 1), (0.20, 0.62, 1.05, 2), (-0.75, 0.62, 1.78, 3), (-0.05, 0.62, 1.72, 5), (1.55, 0.0, 2.35, 4), (-2.15, 0.0, 2.55, 1)]
r = np.random.RandomState(3)
BLOOMS = [(-2.75 + 0.28 * i, 3.05 - 0.34 * math.sin(math.pi * ((i * 0.28) % 1.40) / 1.40), -0.62) for i in range(20)]


def parts(x, y, z):
    yield y + 0.0 * x, FLOOR
    yield np.minimum(box(x, y - 0.13, z - 1.0, 9.0, 0.15, 1.25, 0.03), box(x, y - 0.40, z - 0.3, 9.0, 0.15, 0.85, 0.03)), WALL
    # a courtyard wall with three arches
    w = box(x, y - 1.95, z + 1.0, 9.0, 1.55, 0.32, 0.02)
    u = x - np.floor(x / 1.9 + 0.5) * 1.9
    arch = np.where(y > 1.75, np.maximum(np.hypot(np.abs(u) + 0.28, y - 1.75) - 0.86, 0 * y - 9), np.abs(u) - 0.58)
    w = np.maximum(w, -np.maximum(arch, 0.55 - y))
    yield w, WALL
    yield box(x, y - 1.6, z + 1.55, 9, 1.9, 0.05), DARK
    e = np.minimum(np.maximum(np.abs(arch) - 0.045, np.maximum(np.abs(z + 0.68) - 0.05, 0.55 - y)), np.minimum(box(x, y - 3.32, z + 0.72, 9.0, 0.05, 0.12, 0.01), box(x, y - 3.52, z + 0.80, 9.0, 0.09, 0.20, 0.02)))
    b = np.maximum(np.abs(np.modf(np.abs(x / 0.30 + 60))[0] - 0.5) * 0.30 - 0.10, np.maximum(np.abs(z + 0.75) - 0.10, np.maximum(3.58 - y, np.hypot(np.abs(np.modf(np.abs(x / 0.30 + 60))[0] - 0.5) * 0.30, y - 3.68) - 0.11)))
    yield np.minimum(e, b), TRIM
    # the great plate and two bowls with heaps of powder
    p = turned(np.hypot(x + 0.42, z - 1.42), y, [(0.0, 0.565), (1.15, 0.565), (1.32, 0.66), (1.28, 0.67), (1.12, 0.60), (0.0, 0.60)]) if False else np.minimum(tube(np.hypot(x + 0.42, z - 1.42), y - 0.585, 1.18, 0.02), np.maximum(np.abs(np.hypot(x + 0.42, z - 1.42) - 1.18 - (y - 0.58) * 0.8) - 0.03, np.abs(y - 0.63) - 0.06))
    for a, h, c, _ in HEAPS[5:]:
        rr = np.hypot(x - a, z - c)
        p = np.minimum(p, np.maximum(np.abs(rr - 0.30 - 0.34 * np.sqrt(np.clip(y, 0, 0.4))) - 0.03, np.abs(y - 0.17) - 0.17))
    yield p * 0.7, PLATE
    h = None
    for a, b_, c, k in HEAPS:
        rr = np.hypot(x - a, z - c)
        s = 0.34 if b_ else 0.44
        t = b_ if b_ else 0.26
        q = (rr * 0.86 + (y - t) * 0.52 - s * 0.86 + 0.02 * np.sin(np.arctan2(z - c, x - a) * 5 + a * 7)) * 0.9
        q = np.maximum(melt(q, ball(rr, y - t - s * 1.40, 0 * y, 0.08), 0.06), t - 0.08 - y)
        h = q if h is None else np.minimum(h, q)
    yield h + 0.02 * (rough(x * 12, y * 12, z * 12, 2) - 0.5), HEAP
    # two clay pots with colored water
    q = v = None
    for a, c, s in ((1.62, 0.55, 1.0), (2.45, 1.05, 0.8), (-2.55, 0.75, 0.95)):
        rr, Y = np.hypot(x - a, z - c) / s, (y - 0.55 if c < 1.0 else y - 0.28) / s
        d = np.maximum(np.abs(rr - np.interp(Y, [0, 0.12, 0.42, 0.72, 0.84, 0.94], [0.20, 0.36, 0.48, 0.36, 0.26, 0.33])) - 0.03, np.abs(Y - 0.47) - 0.47) * s * 0.65
        f = np.maximum(rr - 0.30, np.abs(Y - 0.84) - 0.02) * s
        q, v = (d, f) if q is None else (np.minimum(q, d), np.minimum(v, f))
    yield q, POT
    yield v, WATER
    g = np.min([ball(x - a, y - b, z - c, 0.105, 0.105, 0.08) for a, b, c in BLOOMS], 0)
    g = np.minimum(g, np.min([ball(x - a, y - b, z - c, 0.085, 0.055, 0.085) for a, b, c in STREWN], 0))
    yield (g + 0.035 * (rough(x * 26, y * 26, z * 26, 2) - 0.5)) * 0.8, PETAL


STREWN = [(-2.0 + 4.6 * r.rand(), 0.31, 1.95 + 0.2 * r.rand()) for _ in range(7)] + [(-2.6 + 5.2 * r.rand(), 0.03, 2.7 + 1.6 * r.rand()) for _ in range(9)]


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#F0DCC0", "#E0BE96", "#D8A048", "#FFFFFF", "#B85A34", "#E8246E", "#F89A1C", "#3A7A34", "#8A5A60", "#C8604A"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    w = m == WALL
    c = base * (0.84 + 0.30 * rough(x * 1.4, y * 1.4, z * 1.4))[:, None]
    # splashes of color on the wall, the steps and the floor
    for k, col in enumerate(COLORS):
        s = rough(x * 0.9 + k * 11.3, y * 0.9 + k * 3.1, z * 0.9, 5)
        c = np.where(((w | (m == FLOOR)) & (s > 0.655))[:, None], c * 0.25 + rgb(col) * 0.75, c)
        d = (w | (m == FLOOR)) & (chance(np.floor(x * 17), np.floor(y * 17 + z * 17), k) < 0.008)
        c = np.where(d[:, None], rgb(col), c)
    tile = (np.abs(np.modf(np.abs(x * 1.4 + 40))[0] - 0.5) > 0.475) | (np.abs(np.modf(np.abs(z * 1.4 + 40))[0] - 0.5) > 0.475)
    c = np.where(((m == FLOOR) & tile)[:, None], c * 0.72, c)
    base = np.where((w | (m == FLOOR))[:, None], c, base)
    h = m == HEAP
    d = np.stack([np.hypot(x - a, z - q) + (0.0 if (b > 0) == True else 0.0) for a, b, q, _ in HEAPS], 0).argmin(0)
    col = np.stack([rgb(c) for c in COLORS])[np.array([q[3] for q in HEAPS])[d]]
    base = np.where(h[:, None], col * (0.85 + 0.35 * rough(x * 14, y * 14, z * 14, 2))[:, None], base)
    g = m == POT
    band = g & (np.abs(np.modf(np.abs(y * 5.2))[0] - 0.5) < 0.16)
    dots = band & (np.modf(np.abs(np.arctan2(z - 0.6, x - np.where(x > 2.05, 2.45, np.where(x > 0, 1.62, -2.55))) * 3.2 + 20))[0] < 0.5)
    base = np.where(dots[:, None], rgb("#FFF0D8"), base)
    base = np.where(((m == WATER) & (x < 0))[:, None], rgb("#2A8CE0"), np.where(((m == WATER) & (x > 2.05))[:, None], rgb("#F8B414"), base))
    q = m == PETAL
    base = np.where((q & (chance(np.floor(x * 3.6 + 40)) < 0.45))[:, None], rgb("#F8C824"), base)
    base = np.where(q[:, None], base * (0.75 + 0.45 * chance(np.floor(x * 38), np.floor(y * 38)))[:, None], base)
    t = (m == TRIM) & (np.modf(np.abs(x * 4 + 40))[0] < 0.18) & (y > 3.4)
    base = np.where(t[:, None], rgb("#F0C050"), base)
    return dict(base=base, gloss=np.where((m == PLATE) | (m == WATER), 0.7, 0.05), metal=np.where(m == PLATE, 0.5, 0.0))


scene = Scene(parts, surface, [((-6.4, -0.05, -1.62), (6.4, 3.85, 3.0)), ((-6.4, -0.05, 2.9), (6.4, 0.12, 8.5))], fade([(0, "#CFE8FA"), (0.35, "#7AB8EC"), (1, "#2E74C8")]), sun=(-0.52, 0.66, 0.55), warm="#FFF0D4", bright=1.25, cool="#A8C0EC", dim=0.80)
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
def powder(w, h, seed, light, body, shade):
    """A burst of powder: thick in the middle, torn at the edge, lit from the upper left."""
    y, x = np.mgrid[0:h, 0:w].astype(F)
    u, v = (x + 0.5) / w * 2 - 1, (y + 0.5) / h * 2 - 1
    a = np.arctan2(v, u)
    def thick(du, dv):
        n = rough((x + du) / 11 + seed, (y + dv) / 11, seed, 5) - 0.5
        m = rough(np.cos(a) * 2.2 + seed, np.sin(a) * 2.2, seed + 4, 3) - 0.5
        return 1.02 - np.hypot(u, v) * 1.22 + 1.5 * n * np.clip(np.hypot(u, v) * 1.6, 0.3, 1) + 0.9 * m * np.hypot(u, v)
    t = thick(0, 0)
    k = np.clip(0.52 + (t - thick(-4.0, -5.0)) * 1.5 + 0.30 * (-u * 0.5 - v * 0.8), 0, 1)
    c = np.where((k < 0.5)[..., None], mix(rgb(shade), rgb(body), k.ravel() * 2).reshape(h, w, 3), mix(rgb(body), rgb(light), k.ravel() * 2 - 1).reshape(h, w, 3)) ** (1 / 2.2)
    d = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w]
    return c, (t + d * 0.30 > 0.20) & (np.hypot(u, v) < 0.98)


# clouds of powder: thrown up, they open, drift and settle
TINT = {0: ("#FF9CC4", "#F0508E", "#C02468"), 1: ("#FFE488", "#FCC434", "#E09414"), 2: ("#9CD0FA", "#4A9CEC", "#2468C0"), 3: ("#A8E8A0", "#54C45E", "#2A8C40"), 4: ("#D0A8F4", "#9A5CDC", "#6A30B0")}
for i, (k, x, y, s, t, ph) in enumerate(((0, -112, -150, 2.3, 12, 0.00), (1, 104, -176, 2.5, 12, 0.36), (2, 6, -206, 2.2, 8, 0.66), (4, 128, -96, 1.7, 8, 0.15), (3, -60, -100, 1.7, 12, 0.72))):
    c, on = powder(64, 54, 3.0 + i * 2.7, *TINT[k])
    sh = Sheet([(c, on)], 14)
    rows = sh.rows(c, on)
    for q, (a0, d) in enumerate(((0.85, 0.0), (0.45, 0.03))):    # the cloud itself, and a wider, thinner one after it
        z = s * (1 + 0.28 * q)
        layers.append(pixels(rows if not q else [w[::-1] for w in rows], sh.ink, C * 0.80, 0.5, shot.at, (x + q * 12, y), moves=[
            move("scale", t, (0, 0.12 * z), (0.14, 0.72 * z), (0.75, 1.0 * z), (1, 1.05 * z), phase=ph + d), move("y", t, (0, 95), (0.13, 0), (0.75, 14), (1, 34), phase=ph + d), move("x", t, 0, 6, -4 + 8 * (i % 2), phase=ph + d),
            move("alpha", t, (0, 0), (0.02, a0), (0.40, a0 * 0.85), (0.86, 0), (1, 0), phase=ph + d)]))
for i in range(26):                                              # grains
    k = i % 5
    t, ph = (8, 12, 6)[i % 3], i * 0.618 % 1
    layers.append(pixels(["xx", "xx"] if i % 3 else ["x"], {"x": TINT[k][1]}, C, 0.6, shot.at, (round(-170 + 340 * ((i * i * 0.382 + 0.1) % 1), 1), -40 - 18 * (i % 4)), moves=[move("y", t, (0, 30), (0.3, -90 - 12 * (i % 5)), (1, 60), phase=ph), move("x", t, 0, 18, -10, 8, phase=ph), move("alpha", t, (0, 0), (0.06, 1), (0.85, 0.9), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#2E74C8", "#5E9EE0", "#A4D0F2", "#CFE8FA"], [0, 0.32, 0.50, 0.62], L, still=2.4)
