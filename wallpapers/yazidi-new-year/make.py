"""Writes live.json: The Yazidi New Year in April: fluted stone cones of an old valley shrine, small oil lamps at dusk on the wall, dyed eggs and red anemones. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.74), (0, 3.0, 13), 0, 42, 216, 118)
STONE, CONE, DOOR, LAMP, FLAMEPOT, EGG, BLOOM, STEM, GROUND, TRUNK, CROWN, GOLD, HEART, NEST = range(14)
CONES = [(-1.55, 1.75, -2.6, 0.92, 2.35), (1.05, 1.95, -3.1, 1.12, 2.80), (3.75, 1.35, -2.4, 0.72, 2.1), (-4.1, 1.45, -3.0, 0.70, 2.1)]
r = np.random.RandomState(12)
FLOWERS = [(-3.1 + 6.4 * ((i * 0.618) % 1), 0.28 + 0.26 * r.rand(), 1.7 + 4.0 * ((i * i * 0.382 + 0.1) % 1)) for i in range(44)]
FLOWERS = [f for f in FLOWERS if not (abs(f[0] - 0.1) < 1.25 and f[2] > 3.2)]
EGGS = [(-0.42, 0.22, 4.30, 0), (0.02, 0.22, 4.52, 1), (0.48, 0.22, 4.28, 2), (0.20, 0.24, 4.02, 3), (-0.20, 0.24, 4.00, 4), (0.04, 0.46, 4.26, 5)]
LAMPS = [(-3.4 + 0.85 * i, 0.70, 0.42) for i in range(9)]


def parts(x, y, z):
    yield y - 0.02 - 0.10 * (rough(x * 0.9, z * 0.9) - 0.5), GROUND
    # a terrace wall with niches, the shrine behind it
    w = box(x, y - 0.20, z - 0.35, 9.0, 0.42, 0.30, 0.03)
    yield w, STONE
    h = np.minimum(box(x - 0.2, y - 0.95, z + 2.7, 3.1, 1.00, 1.5, 0.02), np.minimum(box(x + 4.3, y - 0.7, z + 2.9, 1.4, 0.75, 1.1, 0.02), box(x - 4.0, y - 0.65, z + 2.4, 1.2, 0.72, 1.0, 0.02)))
    dr = np.maximum(np.maximum(np.abs(x - 0.10) - 0.42, y - 1.15), 0.2 - y)
    dr = np.minimum(dr, np.maximum(np.hypot(x - 0.10, y - 1.15) - 0.42, 0 * x - 9))
    ni = np.minimum(np.maximum(np.abs(np.abs(x - 0.10) - 1.55) - 0.20, np.abs(y - 1.05) - 0.24), np.hypot(np.abs(x - 0.10) - 1.55, y - 1.29) - 0.20)
    front = z + 1.45
    h = np.maximum(h, -np.maximum(np.minimum(dr, ni), np.abs(z + 1.2) - 0.35))
    yield h, STONE
    yield box(x - 0.10, y - 0.8, z + 1.62, 0.5, 0.85, 0.05), DOOR
    e = np.minimum(np.maximum(np.abs(dr - 0.05) - 0.05, np.abs(z + 1.19) - 0.05), box(x - 0.2, y - 1.92, z + 2.7, 3.2, 0.06, 1.62, 0.02))
    yield e, STONE
    c = g = None
    for u, b, w_, s, t in CONES:                                 # folded like cloth, up to a point
        X, Z = x - u, z - w_
        a = np.arctan2(Z, X)
        R_, k = np.hypot(X, Z), np.clip((y - b - 0.30) / t, 0, 1)
        fold = 1 - 0.085 * np.abs(np.sin(a * 12))
        d = np.maximum(R_ - s * (1 - k) ** 0.94 * fold - 0.02, np.maximum(b + 0.28 - y, y - b - 0.3 - t)) * 0.75
        d = np.minimum(d, np.maximum(np.maximum(np.maximum(np.abs(X), np.abs(Z)), (np.abs(X) + np.abs(Z)) * 0.74) - s * 1.08, np.abs(y - b - 0.12) - 0.20))
        top = b + 0.30 + t
        q = np.min([ball(X, y - top - v, Z, m_) for v, m_ in ((0.02, 0.085), (0.18, 0.065), (0.31, 0.045))], 0)
        q = np.minimum(q, stick(X, y, Z, (0, top + 0.3, 0), (0, top + 0.55, 0), 0.02, 0.01))
        c, g = (d, q) if c is None else (np.minimum(c, d), np.minimum(g, q))
    yield c, CONE
    yield g, GOLD
    l = np.min([np.maximum(ball(x - u, y - v, z - w_, 0.17, 0.09, 0.15), y - v - 0.045) for u, v, w_ in LAMPS], 0)
    yield l, LAMP
    # olive trees
    t = q = None
    for u, w_, s in ((-5.6, -1.3, 1.1), (5.6, -1.0, 1.15), (3.0, -5.2, 1.0), (-3.0, -5.4, 1.1)):
        d = np.minimum(stick(x, y, z, (u, 0, w_), (u + 0.18 * s, 0.9 * s, w_), 0.20 * s, 0.13 * s), stick(x, y, z, (u + 0.18 * s, 0.9 * s, w_), (u - 0.25 * s, 1.6 * s, w_), 0.12 * s, 0.07 * s))
        e = np.min([ball(x - u - a_ * s, y - b_ * s, z - w_ - c_ * s, k_ * s) for a_, b_, c_, k_ in ((0, 2.1, 0, 0.72), (-0.65, 1.75, 0.1, 0.52), (0.65, 1.85, 0, 0.55), (0.15, 2.6, 0, 0.45))], 0)
        t, q = (d, e) if t is None else (np.minimum(t, d), np.minimum(q, e))
    yield t, TRUNK
    yield (q + 0.36 * (rough(x * 4, y * 4, z * 4, 3) - 0.5)) * 0.65, CROWN
    # a flat basket with dyed eggs
    rr = np.hypot(x - 0.03, z - 4.24)
    yield np.maximum(np.abs(y - 0.12 - 0.22 * np.clip(rr - 0.55, 0, 1)) - 0.04, rr - 0.95) * 0.8, NEST
    yield np.min([ball(x - u, y - v, z - w_, 0.175, 0.20, 0.175) for u, v, w_, _ in EGGS], 0), EGG
    f = s = k = None
    for i, (u, v, w_) in enumerate(FLOWERS):                     # anemones: six broad petals like a bowl
        X, Y, Z = x - u, (y - v) * 0.55 + (z - w_) * 0.835, (z - w_) * 0.55 - (y - v) * 0.835
        R_ = np.hypot(X, Z)
        a = np.arctan2(Z, X) + i
        e = np.maximum(np.abs(Y - 0.9 * R_ * R_ / 0.2 * 0.8) - 0.018, R_ - 0.15 - 0.045 * np.abs(np.cos(a * 3)))
        g_ = np.minimum(stick(x, y, z, (u, 0, w_ - 0.03), (u, v, w_), 0.022), ball(x - u, y - 0.10, z - w_, 0.17, 0.05, 0.14))
        h_ = ball(X, Y - 0.025, Z, 0.052)
        f, s, k = (e, g_, h_) if f is None else (np.minimum(f, e), np.minimum(s, g_), np.minimum(k, h_))
    yield f * 0.6, BLOOM
    yield s, STEM
    yield k, HEART


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8C8A8", "#E4D8BC", "#5A3A2A", "#B8743E", "#B8743E", "#FFFFFF", "#FF2A34", "#5A9A3E", "#84B050", "#6A5040", "#8AA068", "#F0C050", "#1E1428", "#C89A5A")])[m].copy()
    emit = np.zeros_like(base)
    s = (m == STONE) | ((m == CONE) & (n[:, 1] < 0.1) & False)
    base = np.where(s[:, None], base * blocks(p, n, 0.52, 0.27)[:, None] * (0.86 + 0.26 * rough(x * 3, y * 3, z * 3))[:, None], base)
    c = m == CONE
    lay = np.modf(np.abs(y * 3.6))[0]
    base = np.where(c[:, None], base * (0.88 + 0.22 * rough(x * 4, y * 2, z * 4))[:, None] * np.where(lay < 0.10, 0.82, 1)[:, None], base)
    g = m == GROUND
    gr = mix(rgb("#5C9A3C"), rgb("#B4D468"), rough(x * 2.2, z * 2.2, 0.0, 4)) * (0.84 + 0.28 * chance(np.floor(x * 20), np.floor(z * 11)))[:, None]
    red = chance(np.floor(x * 15), np.floor(z * 9), 5.0) < 0.035
    gr = np.where(red[:, None], rgb("#E83038"), gr)
    way = np.abs(x - 0.10 - 0.25 * np.sin(z * 0.9)) < 0.62 + 0.10 * np.sin(z * 3)
    gr = np.where((way & (z < 3.0))[:, None], rgb("#D8C49C") * (0.80 + 0.32 * rough(x * 5, z * 5))[:, None], gr)
    base = np.where(g[:, None], gr, base)
    h = (m == CROWN)
    base = np.where(h[:, None], base * (0.62 + 0.75 * rough(x * 8, y * 8, z * 8, 3))[:, None], base)
    e = m == EGG
    k = np.argmin(np.stack([np.sqrt((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) for q in EGGS]), 0)
    base = np.where(e[:, None], np.stack([rgb(c) for c in ("#D8283A", "#F8B828", "#2E8AD8", "#3AA04E", "#E8641E", "#8A4AC0")])[k] * (0.86 + 0.26 * rough(x * 9, y * 9, z * 9, 2))[:, None], base)
    b = m == NEST
    base = np.where(b[:, None], base * (0.70 + 0.42 * ((np.floor(np.arctan2(z - 4.24, x) * 9) + np.floor(np.hypot(x, z - 4.24) * 14)) % 2))[:, None], base)
    d = m == DOOR
    emit = np.where(d[:, None], rgb("#FF9A40") * np.clip(1.2 - np.hypot(x - 0.10, y - 0.55), 0, 1)[:, None] * (1.0 if not DAY else 0.30), emit)
    w = m == BLOOM
    white = w & (chance(np.floor(x * 1.0)) < 0.0)
    return dict(base=base, emit=emit, gloss=np.where(e | (m == GOLD), 0.55, 0.03), metal=np.where(m == GOLD, 0.4, 0.0))


scene = Scene(parts, surface, [((-7.4, -0.1, -7.0), (7.4, 0.95, 9.0)), ((-7.4, 0.8, -7.0), (7.4, 6.4, 0.75))], fade([(0, "#FBE8D0"), (0.35, "#92C8EC"), (1, "#3A86D0")]), sun=(-0.55, 0.52, 0.55), warm="#FFEAC8", bright=1.25, cool="#A8BCEC", dim=0.78, lamps=[((-2.2, 1.3, 0.9), "#FFA850", 1.5), ((0.4, 1.3, 0.9), "#FFA850", 1.5), ((2.8, 1.3, 0.9), "#FFA850", 1.5), ((0.1, 0.9, -0.9), "#FF9A48", 1.4)] if not DAY else [])


def back(o, d):                                                  # the green, wooded sides of the valley
    x, y, ok = far_away(d)
    pics = []
    for k, (base_, a, u, v) in enumerate(((3.0, 13, "#A4C0C8", "#C8D8D0"), (-3.0, 15, "#6E9E70", "#A4C480"))):
        t = base_ + a * (np.clip(np.abs(x - (6 if k else -8)) / 40, 0, 1) ** 1.3) + 3.5 * (rough(x / 9 + 4 * k, k * 2.0, 0.0, 4) - 0.4) * 2
        c = mix(rgb(u), rgb(v), np.clip(rough(x * 0.45, y * 0.6 + k, 0.0, 4) * 1.5 - 0.25, 0, 1))
        dot = k * (chance(np.floor(x * 1.15), np.floor(y * 1.35), 4.0) < 0.30)
        c = np.where((dot > 0)[:, None], c * 0.72, c)
        pics.append((far(c), ok & (y < t)))
    return layer(pics)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89, keep=("#E8303A",))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [] if DAY else [*stars(60, 12, 0.35)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
for i, (u, v, w) in enumerate(LAMPS):                            # a small flame in each lamp of olive oil
    a, b = shot.spot(u + 0.10, v + 0.03, w + 0.08)
    if not DAY and i % 2 == 0:
        layers += halo(shot.at, [(round(a, 1), round(b - 6, 1), 52)], "#FFA850", 0.30, every=(3, 4)[i // 2 % 2], levels=3)
    if abs(a) < 250:
        layers += burning(shot.at, (round(a, 1), round(b, 1)), C, 0.42, phase=i * 0.38 % 1)
if not DAY:
    a, b = shot.spot(0.10, 0.8, -1.2)
    layers += halo(shot.at, [(round(a, 1), round(b, 1), 60)], "#FF9A48", 0.34, every=4, levels=3)
BIRD = [["b.....b", ".bb.bb.", "...b..."], [".......", "bbb.bbb", "...b..."], ["...b...", ".bb.bb.", "b.....b"], [".......", "bbb.bbb", "...b..."]]
for i, (y, p) in enumerate(((-196, 0.0), (-188, 0.03), (-206, 0.05), (-192, 0.08))):
    if DAY:
        layers += frames(BIRD, {"b": "#FFFFFF"}, C * 0.85, 0.75, 0.25, shot.at, (0, y), moves=[move("x", 24, -215, 215, phase=0.4 + p, ease="line"), move("y", 8, 5, -5, 5, phase=i * 0.3)])
for i in range(12):                                              # seeds and petals drift through the valley
    ph, t = i * 0.618 % 1, (12, 24)[i % 2]
    layers.append(pixels(["xx"] if i % 3 else ["x.", "xx"], {"x": "#FFFFFF" if i % 3 else "#F05058"}, C * 0.9, 0.55, shot.at, (0, round(-120 + 260 * ((i * i * 0.382 + 0.1) % 1), 1)), moves=[move("x", t, -200, 200, phase=ph, ease="line"), move("y", t, 0, -14, 10, -6, 0, phase=ph), move("alpha", t, (0, 0), (0.1, 0.85), (0.9, 0.85), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#3A86D0", "#74B2E4", "#B8DAEE", "#FBE8D0"], [0, 0.32, 0.50, 0.62], L, still=2.4)
