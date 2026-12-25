"""Writes live.json: Three koi circle under lily pads, seen from above; their bodies bend as they swim. Run it after changing anything here, then tools/build.py."""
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
LIGHT = dict(sun=(-0.52, 0.50, 0.62), warm="#FFF0D0" if DAY else "#A8B0F0", bright=1.10 if DAY else 0.62, cool="#90B0E0" if DAY else "#5058B0", dim=0.62)
SKY_ = fade([(0, "#A8C8E8"), (1, "#A8C8E8")])
L = 24
def moonlit(sh, by=(0.74, 0.80, 1.0)):
    """The colors of a small picture by night."""
    if not DAY:
        sh.ink = {k: "#%02X%02X%02X" % tuple(int(int(v[i:i + 2], 16) * f) for i, f in zip((1, 3, 5), by)) for k, v in sh.ink.items()}
    return sh

shot = Shot((0.5, 0.62), (0, 0, 60), 0, 27, 180, 178, wide=364)
BED, STONE, MOSS = range(3)
r_ = np.random.RandomState(9)
ST = []
for i in range(900):
    a, b, s = r_.uniform(-9, 9), r_.uniform(-7, 11), 0.25 + 0.55 * r_.rand() ** 2
    if any(np.hypot(a - q[0], b - q[1]) < (s + q[2]) * 0.86 for q in ST):
        continue
    ST.append((a, b, s, r_.rand()))
ST = np.array(ST, F)
EDGE = lambda x, y: np.hypot(x / 5.2, (y + 0.7) / 6.3) + 0.16 * (rough(x * 0.35, y * 0.35, 0.0, 3) - 0.5)


def near(x, y):
    """The two nearest stones for each place."""
    out = np.zeros(x.shape + (2,), int)
    f = x.ravel(), y.ravel()
    o = out.reshape(-1, 2)
    for a in range(0, f[0].size, 60000):
        d = np.hypot(f[0][a:a + 60000, None] - ST[:, 0], f[1][a:a + 60000, None] - ST[:, 1]) - ST[:, 2]
        o[a:a + 60000] = np.argpartition(d, 1, 1)[:, :2]
    return out


def parts(x, y, z):
    e = EDGE(x, y)
    deep = -1.6 * np.clip((1.02 - e) * 5, 0, 1)
    yield z - deep + 0.05, BED
    k = near(x, y)
    d = np.full(x.shape, 9.0, F)
    for j in (0, 1):
        q = ST[k[..., j]]
        flat = np.where(EDGE(q[..., 0], q[..., 1]) < 0.98, 0.45, 0.85)
        d = np.minimum(d, ball(x - q[..., 0], y - q[..., 1], z - deep, q[..., 2], q[..., 2], q[..., 2] * flat))
    yield (d + 0.03 * (rough(x * 6, y * 6, z * 6, 2) - 0.5)) * 0.8, STONE


def surface(p, n, m):
    x, y, z = p.T
    e = EDGE(x, y)
    k = ST[near(x, y)[:, 0], 3]
    st = np.stack([rgb(c) for c in ("#8A8E98", "#A09A90", "#6E7684", "#B8AE9E", "#7E8A86")])[(k * 4.99).astype(int)] * (0.8 + 0.4 * rough(x * 7, y * 7, z * 7, 3))[:, None]
    c = np.where((m == BED)[:, None], rgb("#4A5A50") * (0.7 + 0.5 * rough(x * 5, y * 5, 0.0, 3))[:, None], st)
    mo = (e > 1.0) & ((m == BED) | (rough(x * 1.4, y * 1.4, 3.0, 4) > 0.55))
    c = np.where(mo[:, None], mix(rgb("#4A7A34"), rgb("#8AB84A"), rough(x * 8, y * 8, 0.0, 3)) * (0.8 + 0.35 * chance(np.floor(x * 24), np.floor(y * 24)))[:, None], c)
    wet = np.clip((1.02 - e) * 5, 0, 1)
    d = np.clip(wet * (0.50 + 0.22 * rough(x * 0.5, y * 0.5, 7.0, 2)) + 0.08, 0, 0.74) * (wet > 0)
    c = mix(c, np.broadcast_to(rgb("#1E6A78"), c.shape), d)
    # light that dances on the bed
    v = np.abs(rough(x * 1.1 + 0.5 * np.sin(y), y * 1.1, 2.0, 3) - 0.5)
    c = np.where(((v < 0.020) & (wet > 0.8))[:, None], c * 1.45, c)
    return dict(base=c, gloss=np.where(wet > 0, 0.05, 0.10))


pic, cover, _ = shot.take(Scene(parts, surface, [((-10, -8, -1.8), (10, 12, 1.0))], SKY_, **LIGHT))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 3, 54, "#24504A" if DAY else "#101E34")
# ---- pads and flowers that lie on the water
PAD, BLOOM = 0, 1
PADS = [(-2.9, 2.6, 0.95, 40), (-3.5, 1.3, 0.62, 200), (-2.0, 3.6, 0.60, 300), (2.9, -3.4, 1.0, 130), (3.7, -2.1, 0.66, 20), (2.2, -4.7, 0.70, 250), (3.6, 3.1, 0.75, 170), (-3.6, -3.9, 0.72, 80), (-0.5, -5.6, 0.62, 10), (2.5, 4.3, 0.55, 90), (-5.0, -1.2, 0.8, 10), (5.2, 0.8, 0.8, 200)]
FL = [(-2.75, 2.75, 0.46), (3.0, -3.2, 0.50), (-0.4, -5.5, 0.32)]


def pads(x, y, z):
    d = None
    for a, b, r, t in PADS:
        q = np.hypot(x - a, y - b)
        g = np.arctan2(y - b, x - a) - math.radians(t)
        g = np.abs((g + math.pi) % (2 * math.pi) - math.pi)
        e = np.maximum(np.maximum(q - r - 0.02 * np.sin(g * 9), np.abs(z - 0.02 - 0.05 * (q / r) ** 4) - 0.02), (0.16 - g) * q)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.7, PAD
    f = None
    for a, b, s in FL:
        e = np.minimum(*lotus(x - a, z - 0.06, -(y - b), s, 1.0))
        f = e if f is None else np.minimum(f, e)
    yield f * 0.8, BLOOM


def padcolor(p, n, m):
    x, y, z = p.T
    k = np.argmin([np.hypot(x - a, y - b) / r for a, b, r, _ in PADS], 0)
    q = np.array(PADS)[k]
    a = np.arctan2(y - q[:, 1], x - q[:, 0]) - np.radians(q[:, 3])
    r = np.hypot(x - q[:, 0], y - q[:, 1]) / q[:, 2]
    c = mix(rgb("#3E8A42"), rgb("#7AB84E"), np.clip(rough(x * 3, y * 3, 0.0, 3) * 1.5 - 0.3, 0, 1))
    v = np.abs(np.modf(np.abs(a * 13 / 6.28319 + 20.5))[0] - 0.5) * r < 0.035
    c = np.where(v[:, None], c * 1.28, c)
    c = np.where((r > 0.93)[:, None], rgb("#A85A48"), c)
    j = np.argmin([np.hypot(x - a, y - b) for a, b, _ in FL], 0)
    f = np.array(FL)[j]
    d = np.hypot(x - f[:, 0], y - f[:, 1]) / f[:, 2]
    b = mix(rgb("#F8E070"), rgb("#FFF0F4"), step(0.18, 0.34, d))
    b = mix(b, np.broadcast_to(rgb("#F07AA8"), b.shape), np.clip((d - 0.5) * 1.3, 0, 1))
    return dict(base=np.where((m == BLOOM)[:, None], b, c), gloss=np.where(m == PAD, 0.12, 0.05), thin=np.where(m == BLOOM, 0.4, 0))


top_, tc, _ = shot.take(Scene(pads, padcolor, [((-7, -8, -0.1), (7, 6, 0.8))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.08}))
tm = tc > 0.5
# ---- a koi from above in eight pictures of one beat of its tail; it looks to the right
def koi(k, coat):
    ph = 6.28319 * k / 4
    def bend(x):
        t = np.clip((0.75 - x) / 2.0, 0, 1.2)
        return 0.26 * t ** 1.6 * np.sin(ph - t * 2.6) + 0.02 * np.sin(ph)
    def q(x, y, z):
        Y = y - bend(x)
        w = np.interp(x, [-0.95, -0.7, -0.2, 0.35, 0.72, 0.95, 1.05], [0.045, 0.075, 0.19, 0.265, 0.225, 0.13, 0.0])
        yield np.maximum(np.hypot(Y, z * 0.9) - w, np.abs(x - 0.05) - 1.02) * 0.6, 0
        u = np.clip((-0.80 - x) / 0.75, 0, 1)
        fan = np.maximum(np.maximum(np.abs(Y) - 0.05 - 0.30 * u + 0.16 * np.clip(u - 0.55, 0, 1) * (np.abs(Y) < 0.10), np.maximum(x + 0.80, -1.55 - x)), np.abs(z - 0.02) - 0.014)
        s = np.abs(Y)
        a, b = spin(x - 0.42, s - 0.18, -38 + 9 * math.sin(ph))
        side = np.maximum(np.maximum(np.hypot((a + 0.24) / 0.34, b / 0.15) - 1, -9) * 0.14, np.abs(z + 0.03) - 0.012)
        a2, b2 = spin(x + 0.28, s - 0.10, -30)
        side2 = np.maximum((np.hypot((a2 + 0.13) / 0.20, b2 / 0.08) - 1) * 0.08, np.abs(z + 0.03) - 0.012)
        back_ = np.maximum(np.abs(Y) - 0.02, np.maximum(np.abs(x + 0.02) - 0.34, np.abs(z - w - 0.01) - 0.02))
        yield np.min([fan * 0.6, side, side2, back_ * 0.7], 0), 1
        yield ball(x - 0.80, s - 0.155, z - 0.10, 0.042), 2
        yield np.min([stick(x, s, z, (1.0, 0.07 + float(bend(np.array(0.9))), 0), (1.14, 0.15, 0), 0.014)], 0), 1
    def f(p, n, m):
        x, y, z = p.T
        Y = y - bend(x)
        c = coat(x, Y)
        sc = (np.modf(np.abs(x * 8 + 40 + 0.5 * (np.floor(Y * 12) % 2)))[0] < 0.16) & (np.abs(x) < 0.72)
        c = np.where(sc[:, None], c * 0.90, c)
        c = np.where((m == 1)[:, None], np.where((np.modf(np.abs((np.arctan2(Y, x + 0.4)) * 9 + 40))[0] < 0.3)[:, None], c * 0.5 + 0.40, c * 0.6 + 0.34), c)
        return dict(base=np.where((m == 2)[:, None], rgb("#1A1A24"), c), gloss=np.where(m == 0, 0.35, 0.05), thin=np.where(m == 1, 0.4, 0))
    return Scene(q, f, [((-1.6, -0.75, -0.3), (1.2, 0.75, 0.35))], SKY_, sun=(-0.3, 0.45, 0.85), warm="#FFF4E0", bright=1.05, cool="#8ABAC8", dim=0.7)
def kohaku(x, y):
    v = rough(x * 1.7 + 3.1, y * 1.9, 1.0, 3)
    return np.where(((v > 0.44) & (x < 0.95))[:, None], rgb("#F0582A"), rgb("#FFF6EC"))
def gold(x, y):
    v = rough(x * 3 + 7, y * 4, 2.0, 3)
    return mix(rgb("#F8A828"), rgb("#FFD870"), np.clip(v * 2 - 0.5, 0, 1))
def showa(x, y):
    v, w = rough(x * 1.9 + 9.3, y * 2.2, 1.0, 3), rough(x * 2.6 + 1.0, y * 2.8, 6.0, 3)
    c = np.where((v > 0.45)[:, None], rgb("#E8402A"), rgb("#FFF6EC"))
    return np.where((w > 0.52)[:, None], rgb("#2A2A38"), c)
ks = Shot(shot.at, (0, 0, 60), 0, 27, 26, 26, wide=88)
FISH = [[ks.take(koi(k, c), None, 3)[:2] for k in range(4)] for c in (kohaku, gold, showa)]
FISH = [[(a, b > 0.45) for a, b in f] for f in FISH]
sheet = Sheet([(pic, mask), (top_, tm), (top_, tm)], 88, (wall_,))
fs = moonlit(Sheet([q for f in FISH for q in f], 60))
kit.OWN.update([*sheet.ink.values(), *fs.ink.values()])
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
kit.OWN.add("#0E3440")
WAYS = [(2.55, 3.5, 0.0, 24, 0.0, 1, 1.0), (2.0, 2.35, 0.7, 24, 0.42, -1, 0.92), (3.3, 4.4, -0.5, 24, 0.68, 1, 1.12)]
for f, (a, b, off, every, ph, way_, big) in zip(FISH, WAYS):
    def spot(t, a=a, b=b, off=off, way_=way_):
        t = 6.28319 * t * way_
        r = 1 + 0.13 * math.sin(3 * t + off)
        return shot.spot(a * r * math.cos(t) + 0.1, b * r * math.sin(t) - 0.8 + off * 0.3, 0)
    go = along(every, spot, 36, phase=ph)
    rs = [fs.rows(*q) for q in f]
    dark_ = ["".join("x" if s != "." else "." for s in r) for r in rs[0]]
    layers.append(lone(dark_, {"x": "#0E3440"}, C * big, 0.32, shot.at, (12, 16), (0.5, 0.5), alpha=0.35, moves=go))
    for q, r in enumerate(rs):
        s = [(0, 1), (0.25, 0), (1, 0)] if q == 0 else [(0, 0), (0.75, 1), (1, 1)] if q == 3 else [(0, 0), (q / 4, 1), ((q + 1) / 4, 0), (1, 0)]
        layers.append(lone(r, fs.ink, C * big, 0.34, shot.at, (0, 0), (0.5, 0.5), moves=[*go, move("alpha", 1.5, *s, phase=ph, ease="step")]))
# pads and flowers over them, with their shadow
low_ = tm & True
rows = sheet.rows(top_, tm)
layers += shot.islands(sheet, rows, 0.5)
# rings where something touches the water
def ring_(r):
    w = 2 * r + 1
    return ["".join("x" if abs(math.hypot(i - r, j - r) - r + 0.4) < 0.55 else "." for i in range(w)) for j in range(w)]
kit.OWN.add("#CFF4F4" if DAY else "#7A9AD8")
for i, (a, b) in enumerate(((1.0, 1.8), (-1.3, -2.4), (0.6, -4.2), (-1.2, 1.0))):
    x, y = shot.spot(a, b, 0)
    for j in range(2):
        layers.append(pixels(ring_(9), {"x": "#CFF4F4" if DAY else "#7A9AD8"}, C, 0.45, shot.at, (round(x, 1), round(y, 1)), moves=[move("scale", 6, 0.15, 2.4, phase=(i * 0.27 + j * 0.16) % 1, ease="line"), move("alpha", 6, (0, 0), (0.05, 0.7), (0.7, 0.2), (1, 0), phase=(i * 0.27 + j * 0.16) % 1)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=3.0)
