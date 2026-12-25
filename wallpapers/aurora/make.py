"""Writes live.json: Northern lights move in stepped curtains over snowy firs and a still lake that shines back at them; now and then a star falls. Run it after changing anything here, then tools/build.py."""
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
from rooms import *
from rooms import changed, showing
from world import Tree, together_trees, leaf_colors, smoke
L = 24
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

SKY_ = fade([(0, "#F0C8C8"), (0.4, "#A8B0E0"), (1, "#5A78C0")]) if DAY else fade([(0, "#1C5A68"), (0.35, "#123A5C"), (1, "#070E2C")])
AT = (0.5, 0.76)
shot = Shot(AT, (0, 2.0, 16), 0, 27, 150, 116, wide=480)
C = shot.cell
SNOWM, NEEDLE, TRUNK, WOODM, ROOFM, WIN, ROCKM = range(7)
r_ = np.random.RandomState(7)
SPOT = [(-7.4, -1.4, 1.35), (-5.7, -3.0, 1.15), (-4.4, -4.6, 1.0), (-9.4, -3.4, 1.45), (-11.5, -1.8, 1.5), (6.2, -3.4, 1.10), (7.6, -1.6, 1.40), (9.6, -3.2, 1.45), (11.8, -1.6, 1.5), (4.7, -5.2, 1.0), (-2.9, -6.8, 0.9), (1.2, -7.6, 0.85), (3.0, -6.8, 0.95), (-8.0, -6.0, 1.3), (8.4, -6.2, 1.3), (-0.9, -7.8, 0.8), (5.9, -7.4, 1.1), (-5.6, -7.6, 1.1), (-13.6, -4.0, 1.5), (13.8, -4.2, 1.5)]
TREES = [Tree(x, z, s, i, "fir", "winter", ground=0.25) for i, (x, z, s) in enumerate(SPOT)]
HUT = (2.1, -4.9)


def shore(x, z):
    """Below zero inside the lake."""
    e = np.sqrt((x / 6.6) ** 2 + ((z - 2.6) / 5.6) ** 2)
    return (1.0 + 0.10 * np.sin(np.arctan2(z - 2.6, x) * 5 + 1) + 0.05 * np.sin(np.arctan2(z - 2.6, x) * 11) - e) * -5.0


def parts(x, y, z):
    s = shore(x, z)
    yield (y - np.clip(s * 0.55, -0.6, 0.30) - 0.06 * rough(x * 0.8, z * 0.8, 0.0, 3)) * 0.7, SNOWM
    yield together_trees(TREES, "leaf", x, y, z), NEEDLE
    yield together_trees(TREES, "wood", x, y, z), TRUNK
    X, Z, Y = x - HUT[0], z - HUT[1], y - 0.25
    yield np.minimum(box(X, Y - 0.62, Z, 1.05, 0.65, 0.8) + 0.02 * np.cos(Y * 28), box(X + 0.55, Y - 1.75, Z + 0.1, 0.13, 0.40, 0.13)), WOODM
    ro = np.maximum(np.maximum(np.abs(X) * 0.62 + (Y - 1.98) * 0.78, 1.05 - Y), np.abs(Z) - 1.02)
    yield np.maximum(ro, -(np.abs(X) * 0.62 + (Y - 1.98) * 0.78 + 0.13)), ROOFM
    yield np.min([box(X - u, Y - v, Z - 0.80, a, b, 0.03) for u, v, a, b in ((-0.45, 0.70, 0.19, 0.20), (0.48, 0.70, 0.19, 0.20), (0.0, 1.38, 0.12, 0.12))], 0), WIN
    yield np.min([ball(x - u, y - 0.05, z - w, a, a * 0.7, a * 0.9) for u, w, a in ((-3.9, 6.0, 0.42), (-3.1, 6.6, 0.25), (4.6, 4.8, 0.40), (3.4, 6.8, 0.3), (-5.4, 3.6, 0.35))], 0) + 0.06 * (rough(x * 5, y * 5, z * 5, 2) - 0.5), ROCKM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#E8F0FC", "#3A6A60", "#5A4438", "#7A5238", "#7A5238", "#FFD070", "#6A7488")])[m].copy()
    emit = np.zeros_like(base)
    k = rough(x * 5, y * 5, z * 5, 2)
    t = m == SNOWM
    base[t] *= (0.90 + 0.14 * k)[t][:, None]
    t = m == NEEDLE
    base[t] = leaf_colors(TREES, p, n)[t]
    sn = ((m == NEEDLE) & (n[:, 1] > 0.10 + 0.5 * (k - 0.5)) & (rough(x * 3, y * 3, z * 3, 2) > 0.40)) | ((m == ROOFM) & (n[:, 1] > 0.35)) | ((m == ROCKM) & (n[:, 1] > 0.45)) | ((m == WOODM) & (n[:, 1] > 0.8))
    base[sn] = rgb("#EAF2FF")
    t = (m == WOODM) & (np.modf(np.abs((y - 0.25) * 4.45))[0] < 0.14)
    base[t] *= 0.55
    t = m == WIN
    mu = (np.abs(np.modf(np.abs(x * 5.2) + 0.1)[0] - 0.5) > 0.42)
    emit[t & ~mu] = rgb("#FFC860") * (0.7 if DAY else 1.35)
    base[t & mu] = rgb("#4A3020")
    return dict(base=base, emit=emit, gloss=np.where(m == SNOWM, 0.06, 0.03))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    for k, (h, a, w) in enumerate(((6.0, 13.0, 26), (2.0, 7.0, 15))):
        e = h + a * (rough(x / w + 3.1 * k + 2, k * 5.0, 0.0, 5) - 0.25)
        f = lambda q: rough((q + y * 0.5) / w * 3 + k, y / a * 0.9, k, 4)
        lit = np.clip(0.5 + (f(x - 0.4) - f(x + 0.4)) * 6, 0, 1)
        c = (("#8898C8", "#E8ECFC"), ("#7088B0", "#C8D8F0"))[k] if DAY else (("#1C3466", "#4A78A0"), ("#12284E", "#2C5478"))[k]
        out.append((far(mix(rgb(c[0]), rgb(c[1]), lit)), ok & (y < e) & (y > 0)))
    return layer(out)


LIGHT = dict(sun=(-0.35, 0.70, 0.55), warm="#FFE4D0" if DAY else "#90F0D0", bright=1.0 if DAY else 0.42, cool="#90A8E0" if DAY else "#4068B8", dim=0.72 if DAY else 0.52)
pic, cover, wet = shot.take(Scene(parts, surface, [((-15.6, -0.7, -9.4), (15.6, 2.2, 12.6)), ((-15.8, 2.0, -9.2), (15.8, 6.6, 0.4))], SKY_, water=0.0, ripple=0.5, deep="#4A78A8" if DAY else "#0C3850", lamps=[((HUT[0], 0.9, HUT[1] + 1.5), "#FFB860", 0.6 if DAY else 2.4)], **LIGHT), far_back)
mask = cover > 0.5
# the lake shines back what is in the sky
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]].astype(F)
w = wet > 0.6
gl = rough(xx / 9, yy / 2.4, 1.0, 3)
if not DAY:
    g = np.clip((gl - 0.42) * 3, 0, 1) * np.clip(1 - np.abs(xx - 240) / 190, 0, 1)
    g = np.floor(g * 5) / 5
    pic = np.where(w[..., None], np.clip(pic + g[..., None] * np.array([0.08, 0.42, 0.32], F), 0, 1), pic)
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
layers = [] if DAY else [*stars(110, 8, 0.55)]
# ---- the curtains: each has four pictures that melt into each other
W, CC = 126, C * 2
def curtain(seed, high, bend, rise, step, inks, strong):
    r = np.random.RandomState(seed)
    a = [r.uniform(0, 6.28) for _ in range(8)]
    x = np.arange(W) / W * 2 * math.pi
    s = step * math.pi / 2                                       # after four steps it is where it began
    foot = high - 8 - bend * (0.5 + 0.30 * np.sin(x + a[0] + 0.5 * math.sin(s)) + 0.20 * np.sin(2 * x + a[1] + 0.8 * math.cos(s)))
    ray = 0.55 + 0.20 * np.sin(5 * x + a[2] + s) + 0.14 * np.sin(11 * x + a[3] - s) + 0.16 * np.sin(23 * x + a[4] + s)
    ray = np.clip(ray, 0.12, 1)
    yy = np.arange(high)[:, None]
    up = foot[None] - yy
    v = np.where(up >= 0, np.exp(-up / (rise * (0.35 + 0.9 * ray[None]))) * (0.35 + 0.75 * ray[None]), np.exp(up / 1.6) * 0.9 * ray[None])
    v = np.clip(v * strong, 0, 0.999)
    bay = np.tile(BAYER, (high // 4 + 1, W // 4 + 1))[:high, :W]
    n = len(inks)
    k = np.clip(np.floor(v * (n + 1) + bay * 0.55), 0, n).astype(int)
    return ["".join("." if q == 0 else "abcdef"[q - 1] for q in row) for row in k]
SETS = [(3, 62, 16, 22, ("#24407E", "#2E5C9A", "#3A86A8", "#58C4B8"), 0.92, -196, 0.42, 0.04), (11, 66, 22, 24, ("#14605E", "#1E8C74", "#34C488", "#8CF4B4"), 1.0, -128, 0.62, 0.07), (24, 50, 16, 17, ("#4A2C78", "#7A3C94", "#B85AA0", "#F090B0"), 0.95, -66, 0.50, 0.10)]
for i, (seed, high, bend, rise_, inks, strong, y, al, dep) in enumerate(SETS):
    if DAY:
        al *= 0.42
    kit.OWN.update(inks)
    for q in range(4):
        rows = curtain(seed, high, bend, rise_, q, inks, strong)
        k = [(0, 0), (0.25, 1), (0.5, 0), (1, 0)]
        layers.append(pixels(rows, dict(zip("abcdef", inks)), CC, dep, AT, (0, y), (0.5, 1), tile=True, alpha=al, _glow="aurora", moves=[move("alpha", 24, *k, phase=q / 4, ease="line"), move("x", 24, 0, round(W * CC, 3) * (1 if i % 2 else -1), ease="line")]))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
a, b = shot.spot(HUT[0] - 0.55, 2.45, HUT[1])
layers += smoke(AT, (round(a, 1), round(b, 1)), C, "day" if DAY else "night", wind=16, high=46, n=4, every=12, depth=0.31)
r = np.random.RandomState(5)
gc = "#FFFFFF" if DAY else "#8CF4C4"
kit.OWN.update([gc, "#FFFFFF", "#E8F0FF"])
for i in range(12):
    layers.append(pixels(["x" * int(r.randint(3, 10))], {"x": gc}, C, 0.32, AT, (round(r.uniform(-120, 120), 1), round(18 + 110 * r.rand(), 1)), moves=[move("alpha", 6, 0, 0.75, 0, phase=round(r.rand(), 2)), move("x", 12, -4, 4, -4, phase=round(r.rand(), 2))]))
if not DAY:
    layers.append(pixels(["x..........", ".xx........", "...xxx.....", "......xxxxx"], {"x": "#FFFFFF"}, C, 0.02, AT, (0, 0), moves=[move("x", 24, (0, -110), (0.40, -110), (0.43, 10), (1, 10)), move("y", 24, (0, -330), (0.40, -330), (0.43, -280), (1, -280)), move("alpha", 24, (0, 0), (0.40, 0), (0.41, 0.8), (0.43, 0), (1, 0))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#5A78C0", "#98A8DC", "#D0BCDC", "#F0C8C8"] if DAY else ["#050A22", "#0A1C3E", "#123A5C", "#1C5A68"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.35, 0.55, 0.70], L, still=3.0)
