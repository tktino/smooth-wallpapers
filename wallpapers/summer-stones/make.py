"""Writes live.json: Litha: the sun of the longest day rises between very old stones, an original circle, with oxeye daisies, St John's wort and a ring of flowers on the grass. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.75), (0, 1.75, 13), 0, 44, 205, 118)
STONE, GRASS_, DAISY, YOLK, WORT, STEM, FERN = range(7)
RING = [(-2.70, -0.9, 0.52, 2.55, 0.36, 8), (2.75, -0.7, 0.50, 2.35, 0.38, -10), (-1.18, -3.6, 0.46, 3.15, 0.34, 3), (1.18, -3.6, 0.48, 3.10, 0.34, -4), (-3.5, -4.6, 0.55, 2.6, 0.40, 20), (3.7, -4.9, 0.60, 2.2, 0.42, -24), (-4.6, -2.2, 0.50, 1.5, 0.40, 40), (5.0, -2.4, 0.55, 2.7, 0.40, -40), (5.7, -5.5, 0.6, 2.4, 0.5, 10), (-6.2, -5.0, 0.6, 2.9, 0.5, 10)]
r = np.random.RandomState(17)
WREATH = [(0.05 + 0.92 * math.cos(6.28319 * i / 26), 0.21 + 0.03 * (i % 2), 4.35 + 0.80 * math.sin(6.28319 * i / 26), 0.155, i) for i in range(26)]
WILD = [(-3.3 + 6.6 * ((i * 0.618) % 1), 0.34 + 0.34 * r.rand(), 1.2 + 6.2 * ((i * i * 0.382 + 0.1) % 1), 0.125 + 0.03 * r.rand(), 100 + i) for i in range(46)]
WILD = [w for w in WILD if math.hypot((w[0] - 0.05), (w[2] - 4.35)) > 1.35 and not (abs(w[0]) < 1.0 and w[2] < 3)]
ALL = np.array(WREATH + WILD, F)
FACE_ = np.array([[0, 0.72, 0.694]] * len(WREATH) + [[0.25 * math.sin(i * 1.7), 0.42, 0.88] for i in range(len(WILD))], F)


def nearest(x, y, z):
    return ((x[:, None] - ALL[:, 0]) ** 2 + (y[:, None] - ALL[:, 1]) ** 2 + (z[:, None] - ALL[:, 2]) ** 2).argmin(1)


def around(x, y, z, i):
    q, f = ALL[i], FACE_[i]
    a = np.stack([x - q[:, 0], y - q[:, 1], z - q[:, 2]], 1)
    up = (a * f).sum(1)
    side = a - up[:, None] * f
    e1 = np.stack([np.ones(len(i), F), np.zeros(len(i), F), np.zeros(len(i), F)], 1)
    e1 = e1 - (e1 * f).sum(1)[:, None] * f
    e1 /= np.linalg.norm(e1, axis=1)[:, None]
    u = (side * e1).sum(1)
    v = (side * np.cross(f, e1)).sum(1)
    return up, np.hypot(u, v), np.arctan2(v, u) + q[:, 4], q[:, 3], q[:, 4]


def parts(x, y, z):
    yield y - 0.05 * (rough(x * 1.1, z * 1.1) - 0.5) - 0.03 * chance(np.floor(x * 22), np.floor(z * 14)) * (z > 0.5), GRASS_
    d = None
    rug = 0.16 * (rough(x * 1.7, y * 1.3, z * 1.7, 4) - 0.5) + 0.035 * (rough(x * 9, y * 9, z * 9, 2) - 0.5)
    for u, w, a, h, b, t in RING:
        X, Z = spin(x - u, z - w, t)
        k = np.clip(y / h, 0, 1)
        q = box(X - 0.05 * np.sin(y * 2 + u), y - h / 2, Z, a * (1.0 - 0.20 * k ** 2), h / 2, b * (1 - 0.15 * k), 0.13)
        d = q if d is None else np.minimum(d, q)
    # one great stone lies across the two behind
    d = np.minimum(d, box(x + 0.02, y - 3.36 - 0.03 * np.sin(x * 1.4), z + 3.6, 1.85, 0.25, 0.42, 0.12))
    d = np.minimum(d, box(*(lambda s: (s[0], y - 0.24, s[1]))(spin(x + 1.95, z - 1.25, 24)), 1.0, 0.27, 0.34, 0.14))
    yield (d + rug) * 0.72, STONE
    f = np.maximum(np.maximum(1.05 - z, y - 0.95), 0.12).astype(F)
    near = (z > 0.9) & (y < 1.0)
    c = f.copy()
    if near.any():
        i = nearest(x[near], y[near], z[near])
        up, R_, a, s, n_ = around(x[near], y[near], z[near], i)
        wort = (n_ % 3 == 1)
        many = np.where(wort, 5, 14)
        pet = np.where(wort, 0.52 + 0.55 * np.abs(np.cos(a * 2.5)) ** 0.7, 0.74 + 0.32 * np.abs(np.cos(a * 7)) ** 0.6)
        f[near] = np.maximum(np.abs(up - 0.25 * R_ * R_ / s) - 0.014, R_ - s * pet) * 0.6
        c[near] = np.maximum(np.hypot(R_, up * 1.6) - s * np.where(wort, 0.20, 0.33), -up) * 0.7
    yield f, DAISY
    yield c, YOLK
    e = np.maximum(np.maximum(1.05 - z, y - 0.8), 0.2).astype(F)
    w_ = near & (np.hypot(x - 0.05, z - 4.35) > 1.2)
    if w_.any():
        q = ALL[len(WREATH):]
        X, Z = x[w_][:, None] - q[:, 0], z[w_][:, None] + 0.04 - q[:, 2]
        top = q[:, 1]
        g = np.maximum(np.hypot(X - 0.03 * np.sin(y[w_][:, None] * 6 + q[:, 4]), Z) - 0.016, y[w_][:, None] - top)
        lf = np.maximum(np.abs(np.hypot(X, Z) - 0.10) - 0.085, np.maximum(np.abs(y[w_][:, None] - 0.14 - 0.5 * np.hypot(X, Z)) - 0.02, 0.018 - np.abs(np.sin(np.arctan2(Z, X) * 2 + q[:, 4])) * 0.05))
        e[w_] = np.minimum(g, lf * 0.6).min(1)
    rr = np.hypot((x - 0.05) / 0.92, (z - 4.35) / 0.80)
    a = np.arctan2(z - 4.35, x - 0.05)
    e = np.minimum(e, np.hypot((rr - 1) * 0.84, y - 0.10) - 0.085 - 0.04 * np.abs(np.sin(a * 26)))
    yield e * 0.8, STEM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A8A49C", "#6AAE44", "#FFFFFF", "#F8B828", "#F8D030", "#4A8A34", "#4A8A34")])[m].copy()
    s = m == STONE
    c = mix(rgb("#8A8680"), rgb("#CEC6B4"), rough(x * 1.6, y * 1.6, z * 1.6, 5)) * (0.80 + 0.34 * rough(x * 8, y * 8, z * 8, 2))[:, None]
    li = rough(x * 3.4 + 7, y * 3.4, z * 3.4, 3)
    c = np.where((li > 0.63)[:, None], mix(rgb("#D8A840"), rgb("#E8D8A0"), np.clip((li - 0.63) * 8, 0, 1)), c)
    li = rough(x * 2.8 + 19, y * 2.8, z * 2.8, 3)
    c = np.where((li > 0.62)[:, None], rgb("#B8C4A4"), c)
    c = np.where((y < 0.30 + 0.35 * rough(x * 3, z * 3))[:, None], c * 0.5 + rgb("#6A9A48") * 0.42, c)
    # a spiral, cut in long ago
    X, Y = x - 2.72, y - 1.35
    R_, a = np.hypot(X, Y), np.arctan2(Y, X)
    cut = s & (R_ < 0.36) & (z > -0.75) & (np.abs(np.modf(np.abs(R_ / 0.105 - a / 6.28319 + 20))[0] - 0.5) < 0.17)
    c = np.where(cut[:, None], c * 0.50, c)
    X, Y = x + 2.70, y - 1.55
    R_ = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    cut = s & (x < -2) & (z > -1.0) & (((np.abs(R_ - 0.20) < 0.030) | (R_ < 0.055)) | ((R_ > 0.27) & (R_ < 0.40) & (np.abs(np.modf(np.abs(a / 6.28319 * 10 + 20))[0] - 0.5) < 0.12)))
    c = np.where(cut[:, None], c * 0.50, c)
    base = np.where(s[:, None], c, base)
    g = m == GRASS_
    c = mix(rgb("#4C9034"), rgb("#B0D85A"), rough(x * 1.8, z * 1.8, 0.0, 4)) * (0.84 + 0.26 * chance(np.floor(x * 22), np.floor(z * 14)))[:, None]
    dot = chance(np.floor(x * 11), np.floor(z * 6), 5.0) < 0.06 * (z < 1.2)
    c = np.where(dot[:, None], rgb("#FFFFFF"), c)
    base = np.where(g[:, None], c, base)
    f = (m == DAISY) | (m == YOLK)
    if f.any():
        i = nearest(x[f], y[f], z[f])
        up, R_, a, s_, n_ = around(x[f], y[f], z[f], i)
        wort = n_ % 3 == 1
        blue = n_ % 9 == 5
        col = np.where(wort[:, None], rgb("#FFD028"), np.where(blue[:, None], rgb("#8A9CF4"), rgb("#FFFFFF"))) * (0.74 + 0.30 * np.clip(R_ / s_, 0, 1))[:, None]
        col = np.where((m[f] == YOLK)[:, None], np.where(wort[:, None], rgb("#F0902A"), rgb("#FFBE20")) * (0.8 + 0.3 * chance(np.floor(x[f] * 70), np.floor(y[f] * 70)))[:, None], col)
        base[f] = col
    return dict(base=base, gloss=0.02 + 0 * x)


NIGHT_ = kit.MOOD == "night"
SKY_ = fade([(0, "#FFE0A0"), (0.10, "#FFC890"), (0.40, "#8CB8E8"), (1, "#3A78CC")])
scene = Scene(parts, surface, [((-7.6, -0.1, -7.0), (7.6, 4.0, 1.9)), ((-7.6, -0.1, 1.8), (7.6, 1.0, 9.5)), ((-22, -0.1, -24), (22, 0.1, -6.9))], SKY_, sun=(-0.42, 0.44, 0.58), warm="#FFE2A8", bright=1.25, cool="#A0B0F0", dim=0.80, lamps=[((0.0, 1.3, -5.6), "#FFC060", 3.2)] if not NIGHT_ else [])


def back(o, d):
    x, y, ok = far_away(d)
    pics = []
    for k, (b, a, u, v) in enumerate(((2.2, 4.0, "#A8B0D0", "#D8C8C0"), (-0.5, 3.0, "#7AA47C", "#C0CC84"))):
        t = b + a * (rough(x / 15 + 6 * k + 3, k * 2.0, 0.0, 4) - 0.40) * 2
        pics.append((far(mix(rgb(u), rgb(v), rough(x * 0.5, y * 0.9 + k, 0.0, 4))), ok & (y < t)))
    return layer(pics)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
C = shot.cell
layers = [] if not NIGHT_ else [*stars(70, 12, 0.42)]
# ---- the sun in the gate: it stands low behind the stones, its light comes in waves
X, Y = shot.spot(0.0, 2.25, -3.6)
if not NIGHT_:
    kit.OWN.update(["#FFF6D0", "#FFE08A", "#FFC860"])
    layers += halo(shot.at, [(round(X, 1), round(Y, 1), 190)], "#FFD880", 0.42, every=6, depth=0.12, levels=5)
    n = 12
    W_ = 210
    yy, xx = np.mgrid[0:W_, 0:W_].astype(F) + 0.5 - W_ / 2
    A, R_ = np.arctan2(yy, xx), np.hypot(xx, yy)
    k = np.abs(np.modf(np.abs(A / 6.28319 * n + 40.5))[0] - 0.5) * 2
    d_ = np.tile(BAYER, (W_ // 4 + 1, W_ // 4 + 1))[:W_, :W_]
    o_ = (R_ > 17) & (R_ < W_ / 2 - 1) & (k < 0.36) & (d_ + 0.5 < np.clip(1.0 - R_ / (W_ / 2), 0, 1) * 0.95)
    layers.append(pixels(["".join("x" if v else "." for v in q) for q in o_], {"x": "#FFE08A"}, C, 0.12, shot.at, (round(X, 1), round(Y, 1)), moves=[move("turn", 24, 0, 16, 0), move("alpha", 6, 0.55, 0.9, 0.55)]))
    layers.append(pixels(disc(18), {"x": "#FFF6D0"}, C, 0.12, shot.at, (round(X, 1), round(Y, 1)), moves=[move("scale", 6, 1, 1.04, 1)]))
else:                                                            # by night the full moon stands in the gate
    kit.OWN.update(["#F4F0DC", "#D8D4C8"])
    layers += halo(shot.at, [(round(X, 1), round(Y, 1), 120)], "#C8D8FF", 0.36, every=8, depth=0.12, levels=5)
    layers.append(pixels(disc(17), {"x": "#F4F0DC"}, C, 0.12, shot.at, (round(X, 1), round(Y, 1))))
    for a, b, q in ((-8, -6, 7), (9, 4, 5), (-3, 11, 4), (6, -13, 3)):
        layers.append(pixels(disc(round(q / C)), {"x": "#D8D4C8"}, C, 0.12, shot.at, (round(X + a, 1), round(Y + b, 1))))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# bees and butterflies by day, glowworms by night; seeds in the light
if NIGHT_:
    for i in range(22):
        a, b = -160 + 320 * ((i * 0.618) % 1), -70 + 220 * ((i * i * 0.382 + 0.1) % 1)
        layers.append(dict(pixels(["x"] if i % 3 else ["xx", "xx"], {"x": "#E4FF7A"}, C * 1.15, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("x", 12, 0, 22, -14, 0, phase=i * 0.38 % 1), move("y", 8, 0, -16, 10, 0, phase=i * 0.38 % 1), move("alpha", (4, 6)[i % 2], 0, 1, 0, phase=i * 0.618 % 1)]), _glow="fire"))
else:
    for i in range(3):
        p = lambda t, i=i: ((-80, 70, 10)[i] + 52 * math.sin(6.28319 * t), (60, 84, 30)[i] + 22 * math.sin(12.56637 * t + i))
        layers += frames([["w.w", "wkw", "w.w"], [".w.", ".k.", ".w."]], {"w": ("#FFFFFF", "#6A9CF8", "#FFC83A")[i], "k": "#3A2A20"}, C * 1.1, 0.5, 0.6, shot.at, moves=along(12, p, 24, phase=i * 0.4, turn=False))
    for i in range(18):
        ph = i * 0.618 % 1
        layers.append(pixels(["x"] if i % 2 else ["xx"], {"x": "#FFF6D0"}, C, 0.5, shot.at, (0, round(-150 + 300 * ((i * i * 0.382 + 0.1) % 1), 1)), moves=[move("x", (12, 24)[i % 2], -200, 200, phase=ph, ease="line"), move("y", (12, 24)[i % 2], 0, -18, 12, 0, phase=ph), move("alpha", (12, 24)[i % 2], (0, 0), (0.1, 0.9), (0.9, 0.9), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#3A78CC", "#6EA6E0", "#C4CCDC", "#FFDCA0"], [0, 0.34, 0.52, 0.66], L, still=2.4)
