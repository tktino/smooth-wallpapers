"""Writes live.json: Mid-Autumn: the full moon with the rabbit in its shadows, mooncakes, tea, a pomelo and lanterns on a table outside. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.55, 0.80), (0, 3.4, 11), 0, 56, 105, 92)
TABLE, PLATE, CAKE, POT, TEA, FRUIT, LEAF, STEM, RAIL, FLOWER = range(10)
CAKES = [(-0.95, 0.36, 0.62, 0), (-0.42, 0.36, 0.95, 1), (-1.42, 0.36, 1.05, 2), (-0.88, 0.36, 1.32, 3), (-0.93, 0.63, 0.98, 4)]
CUPS = [(0.62, 1.35), (1.28, 1.50)]


def parts(x, y, z):
    yield np.maximum(box(x, y - 0.12, z - 0.8, 3.6, 0.10, 1.75, 0.03), -9), TABLE
    yield np.minimum(np.minimum(box(x, y + 0.10, z - 2.52, 3.55, 0.13, 0.05, 0.02), box(x, y + 1.4, z - 2.46, 3.5, 1.3, 0.04)), box(np.abs(x) - 3.3, y + 1.4, z - 2.4, 0.12, 1.5, 0.12, 0.03)), TABLE
    rr = np.hypot(x + 0.93, z - 0.98)
    yield np.maximum(np.abs(y - 0.25 - 0.07 * np.clip(rr - 0.7, 0, 1) ** 1.0) - 0.022, rr - 1.10) * 0.9, PLATE
    c = None
    for a, b, q, k in CAKES:
        s = np.hypot(x - a, z - q)
        t = np.arctan2(z - q, x - a)
        d = np.maximum(s - 0.255 - 0.022 * np.abs(np.sin(t * 6)), np.abs(y - b - 0.02) - 0.115)
        g = 0.016 * np.clip(np.sin(s * 44) + np.sin(t * 8), -0.4, 0.6) * (y > b + 0.10) * (s < 0.20)
        d = d - g
        c = d if c is None else np.minimum(c, d)
    yield c * 0.75, CAKE
    # a teapot of clay
    a, b, q = x - 1.25, y - 0.55, z - 0.55
    d = ball(a, b, q, 0.44, 0.33, 0.44)
    d = melt(d, stick(a, b, q, (-0.30, -0.02, 0.10), (-0.66, 0.24, 0.20), 0.10, 0.055), 0.06)
    d = np.minimum(d, np.maximum(np.abs(np.hypot(a - 0.46, b - 0.03) - 0.19) - 0.042, np.abs(q) - 0.045))
    d = np.minimum(d, np.minimum(ball(a, b - 0.30, q, 0.23, 0.06, 0.23), ball(a, b - 0.40, q, 0.06)))
    d = np.minimum(d, tube(np.hypot(a, q), b + 0.29, 0.22, 0.04, 0.02))
    t = w = None
    for u, v in CUPS:
        s = np.hypot(x - u, z - v)
        e = np.maximum(np.abs(s - np.interp(y, [0.22, 0.28, 0.46], [0.09, 0.15, 0.19])) - 0.018, np.abs(y - 0.34) - 0.12)
        f = np.maximum(s - 0.17, np.abs(y - 0.40) - 0.01)
        t, w = (e, f) if t is None else (np.minimum(t, e), np.minimum(w, f))
    yield np.minimum(d, t * 0.8), POT
    yield w, TEA
    # a pomelo with a leaf, and two persimmons
    f = np.minimum(np.minimum(ball(x - 2.35, y - 0.62, z - 0.55, 0.42, 0.40, 0.42), ball(x + 2.35, y - 0.42, z - 0.95, 0.26, 0.20, 0.26)), ball(x + 2.78, y - 0.42, z - 0.65, 0.26, 0.20, 0.26))
    yield f + 0.004 * np.sin(x * 70) * np.sin(y * 70), FRUIT
    l = np.minimum(np.maximum(ball(x - 2.52, y - 1.06, z - 0.62, 0.20, 0.03, 0.09), -9), np.min([ball(x + a + 0.09 * math.cos(k * 1.57), y - 0.61, z - b - 0.09 * math.sin(k * 1.57), 0.09, 0.025, 0.055) for a, b in ((2.35, 0.95), (2.78, 0.65)) for k in range(4)], 0))
    yield l * 0.8, LEAF
    yield np.minimum(stick(x, y, z, (2.35, 1.0, 0.55), (2.40, 1.10, 0.57), 0.025), np.min([stick(x, y, z, p, q, 0.035, 0.02) for p, q in BRANCH], 0)), STEM
    yield np.min([ball(x - a, y - b, z - c, 0.045) for a, b, c in OSM], 0), FLOWER


# a branch of osmanthus lies on the table
BRANCH = [((-0.1, 0.27, 1.95), (0.75, 0.33, 2.05)), ((0.75, 0.33, 2.05), (1.7, 0.30, 1.98)), ((0.5, 0.31, 2.02), (0.85, 0.36, 1.75)), ((1.2, 0.32, 2.0), (1.5, 0.35, 2.28))]
r = np.random.RandomState(4)
OSM = [(0.2 + 1.45 * r.rand(), 0.30 + 0.10 * r.rand(), 1.85 + 0.36 * r.rand()) for _ in range(30)]


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#7A2E2A", "#E8F0F8", "#D8954A", "#8A4030", "#C8A040", "#D8D060", "#4A8A44", "#5A4030", "#6A2A28", "#FFB83A"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    t = m == TABLE
    base = np.where(t[:, None], base * grain(p, 0.7)[:, None], base)
    edge = t & (z > 2.45) & (y < 0.02)
    u, v = np.modf(np.abs(x * 2.2 + 40))[0], (y + 0.23) / 0.26
    key = edge & (((np.abs(v - 0.5) > 0.30) & (np.abs(v - 0.5) < 0.42)) | ((np.abs(u - 0.25) < 0.05) & (v < 0.7) & (v > 0.15)) | ((np.abs(v - 0.62) < 0.08) & (u > 0.25) & (u < 0.70)) | ((np.abs(u - 0.68) < 0.05) & (v > 0.35) & (v < 0.62)))
    base = np.where(key[:, None], rgb("#F0C060"), base)
    rr = np.hypot(x + 0.93, z - 0.98)
    blue = (m == PLATE) & ((np.abs(rr - 1.02) < 0.03) | ((np.abs(rr - 0.90) < 0.06) & (np.sin(np.arctan2(z - 0.98, x + 0.93) * 18) > 0)))
    base = np.where(blue[:, None], rgb("#2A5AB0"), base)
    c = m == CAKE
    top = c & (n[:, 1] > 0.5)
    base = np.where(c[:, None], mix(rgb("#B8662A"), rgb("#EBB05E"), np.clip(0.35 + 0.5 * n[:, 1] + 0.5 * (rough(x * 9, y * 9, z * 9) - 0.5), 0, 1)), base)
    f = (m == FRUIT) & (x < 0)
    base = np.where(f[:, None], rgb("#F07A28"), base)
    return dict(base=base, gloss=np.where((m == POT) | (m == PLATE) | (m == FRUIT) | (m == CAKE), 0.5, 0.15))


SKY_ = fade([(0, "#F0B080"), (0.3, "#5A4A9A"), (1, "#141C50")])
scene = Scene(parts, surface, [((-3.8, -0.4, -1.1), (3.8, 1.3, 2.7)), ((-3.5, -3.0, 2.2), (3.5, 0.0, 2.6))], SKY_, sun=(-0.30, 0.62, 0.55), warm="#FFE6B8", bright=0.95, cool="#6A68C8", dim=0.62, lamps=[((-3.3, 2.6, 1.4), "#FF7A3A", 1.6), ((3.3, 2.4, 1.6), "#FF8A3A", 1.5)] if not DAY else [])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 86)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(70, 12, 0.42)] if not DAY else []
# ---- the moon, with the rabbit as its own shadows: it stands by a mortar and holds a pestle
w = 96
y, x = (np.mgrid[0:w * 3, 0:w * 3].astype(F) + 0.5) / 3 - w / 2
rad = np.hypot(x, y)
RAD = 45.0
light = 0.93 + 0.10 * (rough(x / 10 + 3, y / 10, 0.0, 5) - 0.5) - 0.22 * np.clip(rad / RAD, 0, 1) ** 5
c = mix(rgb("#E8A85A"), rgb("#FFF6D4"), np.clip(light, 0, 1).ravel()).reshape(*x.shape, 3)
def el(cx, cy, a, b, t=0.0):
    u, v = spin(x - cx, y - cy, t)
    return np.hypot(u / a, v / b) - 1
rab = np.min([el(-3, 9, 11, 12.5, 14), el(3.5, -7.5, 7.4, 6.4, -12), el(-1.5, -20, 2.7, 10, 12), el(4.0, -20.5, 2.6, 9.5, -8), el(-1.5, 19.5, 12.0, 4.6), el(-14, 13, 3.6, 3.6), el(9.0, 2.5, 8.2, 2.6, 24)], 0)
mort = np.minimum(np.maximum(np.abs(x - 20) - 7.5 + 0.18 * (y - 10), np.abs(y - 17) - 7), np.maximum(np.abs(x - 20) - 5.0, np.abs(y - 25) - 1.6))
pest = np.minimum(np.maximum(np.abs(x - 18.2 - 0.06 * y) - 1.3, np.abs(y + 1) - 12.5), el(18.0, -13, 2.6, 3.4))
sh = np.minimum(np.minimum(rab, mort / 9), pest / 5) + 0.16 * (rough(x / 3.2, y / 3.2, 2.0, 3) - 0.5)
d = np.clip(-sh * 5.0, 0, 1) * 0.62
sea = np.clip((rough(x / 13 + 9, y / 13 + 2, 0.0, 4) - 0.53) * 5, 0, 1) * 0.30
d = np.maximum(d, sea * (sh > 0.25))
c = c * (1 - d[..., None]) + rgb("#C07A3C") * d[..., None]
eye = np.hypot(x - 6.5, y + 9) < 1.05
c[eye] = rgb("#FFF0C8")
on = rad < RAD
m_ = on.reshape(w, 3, w, 3).mean((1, 3))
c = (c * on[..., None]).reshape(w, 3, w, 3, 3).mean((1, 3)) / np.maximum(m_, 1e-3)[..., None]
moon = (np.clip(c, 0, 1) ** (1 / 2.2), m_ > 0.5)
ms = Sheet([moon], 40)
if DAY:
    ms.ink = {k: "#%02X%02X%02X" % tuple(int(0.55 * int(v[i:i + 2], 16) + 0.45 * q) for i, q in ((1, 250), (3, 252), (5, 255))) for k, v in ms.ink.items()}
kit.OWN.update(ms.ink.values())
MOON = (0.5, 0.435)
if not DAY:
    layers += halo(MOON, [(0, 0, 150)], "#FFD89A", 0.34, every=12, depth=0.06, levels=5, alpha=(0.8, 1, 0.8))
layers += ms.cut(ms.rows(*moon), C, 0.08, MOON)
# thin clouds pass below and in front of it
cl = puffs(180, 40, 8.0, *(("#FFE4C0", "#B890B8", "#5A4A8C") if not DAY else ("#FFFFFF", "#E4ECF8", "#B8CCE8")), many=3, big=0.5)
cs = Sheet([cl], 20)
kit.OWN.update(cs.ink.values())
for y_, a in ((58, 0.85),):
    W2 = 180 * C * 1.35
    layers += [pixels(cs.rows(*cl), cs.ink, C * 1.35, 0.12, MOON, (round((k - 0.5) * W2, 1), y_), alpha=a, moves=[move("x", 24, 0, -W2, ease="line")]) for k in (0, 1, 2)]
# hills in the mist behind the table
hx = np.arange(216)
def ridge_(h0, amp, seed, col, light_, depth, y0):
    H_ = 60
    t = H_ - (h0 + amp * rough(hx / 38 + seed, seed * 3.0, 0.0, 4))
    yy, xx = np.mgrid[0:H_, 0:216]
    on = yy > t[None, :]
    k = np.clip((yy - t[None, :]) / 34, 0, 1)
    cc = (mix(rgb(col), rgb(light_), k.ravel()).reshape(H_, 216, 3) * (0.9 + 0.2 * rough(xx / 5.0, yy / 5.0 + seed))[..., None]) ** (1 / 2.2)
    s_ = Sheet([(cc, on)], 14)
    kit.OWN.update(s_.ink.values())
    return s_.cut(s_.rows(cc, on), C, depth, shot.at, (0, y0), (0.5, 1))
A, B, D, E = ("#4A3E86", "#8A5E9A", "#2C2A66", "#5A4684") if not DAY else ("#9AB8DC", "#C4D8EC", "#6A98A8", "#A8C8D0")
layers += ridge_(14, 40, 2.0, A, B, 0.15, -30) + ridge_(6, 36, 5.0, D, E, 0.2, 10)
layers.append(path(rect(-2000, 8, 4000, 60), E, 0.2, shot.at))
kit.OWN.add(E)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.45)
# lanterns at both sides: round, pleated, lit from inside
def lampion(w_, h_, a, b):
    Y, X = (np.mgrid[0:h_ * 3, 0:w_ * 3] + 0.5) / 3
    X, Y = X - w_ / 2, Y - h_ / 2
    k = np.hypot(X / (w_ * 0.48), Y / (h_ * 0.33))
    on = k < 1
    rib = 0.80 + 0.20 * np.cos(np.arcsin(np.clip(X / (w_ * 0.48 * np.sqrt(np.clip(1 - (Y / (h_ * 0.33)) ** 2, 0.02, 1))), -1, 1)) * 9)
    c = mix(rgb(a), rgb(b), np.clip(1.15 - k * 1.05, 0, 1).ravel()).reshape(*X.shape, 3) * rib[..., None]
    for y0 in (-1, 1):
        cap = (np.abs(Y - y0 * h_ * 0.32) < 1.5) & (np.abs(X) < w_ * 0.20)
        c[cap], on = rgb("#F0C050"), on | cap
    t = (np.abs(X) < 1.6) & (Y > h_ * 0.33) & (Y < h_ * 0.49)
    c[t], on = np.where((np.floor(X * 1.2) % 2 == 0)[..., None], rgb("#F0B040"), rgb("#C04028"))[t], on | t
    s_ = (np.abs(X) < 0.5) & (Y < -h_ * 0.33)
    c[s_], on = rgb("#6A3A30"), on | s_
    m = on.reshape(h_, 3, w_, 3).mean((1, 3))
    c = (c * on[..., None]).reshape(h_, 3, w_, 3, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]
    return np.clip(c, 0, 1) ** (1 / 2.2), m > 0.5
LA = [lampion(36, 50, "#B81E20", "#FFB04A"), lampion(28, 40, "#C83A18", "#FFC868")]
ls = Sheet(LA, 40)
kit.OWN.update(ls.ink.values())
for i, (x_, y_, k, s) in enumerate(((-158, -205, 0, 1.1), (124, -216, 0, 1.0), (-170, -118, 1, 1.0), (132, -132, 1, 1.0))):
    if not DAY:
        layers += halo((0.5, 0.80), [(x_, y_ + 42, 64)], "#FF8A3A", 0.26, every=6, levels=3)
    layers.append(hang(ls.rows(*LA[k]), ls.ink, C * s, 0.5, shot.at, (x_, y_), (6, 8, 6, 8)[i], -3, 3, -3, phase=i * 0.3))
STEAM = ["..xx..", ".xxxx.", "xxxxxx", ".xxxx."]
for i, (a, b, c_) in enumerate(((CUPS[0][0], 0.5, CUPS[0][1]), (CUPS[1][0], 0.5, CUPS[1][1]), (0.56, 0.82, 0.76))):
    X, Y = shot.spot(a, b, c_)
    for k in range(2):
        layers.append(pixels(STEAM, {"x": "#FFF4E8"}, C, 0.6, shot.at, (round(X, 1), round(Y, 1)), moves=[move("y", 6, 0, -46, phase=k / 2 + i * 0.2, ease="line"), move("x", 6, 0, 5, -4, 6, phase=k / 2 + i * 0.2), move("scale", 6, 0.5, 1.7, phase=k / 2 + i * 0.2), move("alpha", 6, (0, 0), (0.2, 0.42), (1, 0), phase=k / 2 + i * 0.2)]))
for i in range(12):                                              # osmanthus petals in the wind
    ph = i * 0.618 % 1
    layers.append(pixels(["x.", "xx"] if i % 2 else ["xx"], {"x": "#FFC04A"}, C, 0.7, shot.at, (round(-150 + 300 * ((i * i * 0.382 + 0.1) % 1), 1), -200), moves=[move("y", (12, 8)[i % 2], 0, 260, phase=ph, ease="line"), move("x", (12, 8)[i % 2], 0, 26, 6, 40, phase=ph), move("turn", (12, 8)[i % 2], 0, 360, phase=ph, ease="line"), move("alpha", (12, 8)[i % 2], (0, 0), (0.1, 1), (0.85, 1), (1, 0), phase=ph)]))
kit.OWN.update(["#FFC04A", "#FFF4E8"])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#0E1442", "#28286E", "#6A4A8E", "#C08890"], [0, 0.35, 0.62, 0.82], L, still=3)
