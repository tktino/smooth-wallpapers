"""Writes live.json: Grounation Day: the three Nyabinghi drums by a night fire in the hills: the big bass with its mallet, the funde, and the repeater. No person is shown. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.76), (0, 3.6, 13), 0, 40, 216, 112)
WOOD, SKIN_D, ROPE, PEG, GROUND, STONE, LOG, EMBER, BENCH, MALLET, CLOTH_ = range(11)
FIRE = (-0.10, 0.0, -1.35)


def parts(x, y, z):
    yield y - 0.05 * (rough(x * 1.6, z * 1.6) - 0.5), GROUND
    # the bass: a big barrel that lies on a stand, its head to us
    X, Z = spin(x + 1.36, z - 1.35, 24)
    Y = y - 0.98
    R_ = np.hypot(X, Y)
    a = np.arctan2(Y, X)
    body = np.maximum(R_ - 0.80 + 0.22 * (Z / 0.75) ** 2 * 0.5, np.abs(Z) - 0.68)
    yield body, WOOD
    yield np.maximum(R_ - 0.70, np.abs(np.abs(Z) - 0.69) - 0.02), SKIN_D
    r1 = np.maximum(np.abs(R_ - 0.735) - 0.045, np.abs(np.abs(Z) - 0.62) - 0.055)
    z1 = np.abs(np.modf(np.abs(a / 6.28319 * 10 + 20))[0] - 0.5) * 2         # ropes in zigzag along the body
    r2 = np.maximum(np.abs((z1 - 0.5) * 1.05 - Z) * 0.42 - 0.018, np.maximum(np.abs(R_ - 0.815 + 0.11 * (Z / 0.75) ** 2) - 0.022, np.abs(Z) - 0.58))
    rope = np.minimum(r1, r2)
    st = np.min([stick(X, y, Z, (-0.80, 0.0, k), (0.42, 0.42, k), 0.06) for k in (-0.42, 0.42)] + [stick(X, y, Z, (0.80, 0.0, k), (-0.42, 0.42, k), 0.06) for k in (-0.42, 0.42)], 0)
    yield st, BENCH
    # funde and repeater: slim and tall, they stand and lean a little
    peg = None
    for u, w, h, s, t in ((0.80, 2.05, 1.30, 0.40, -5), (1.88, 1.45, 1.05, 0.34, 7)):
        A, B = spin(x - u, y, t)
        r_ = np.hypot(A, z - w)
        an = np.arctan2(z - w, A)
        q = B / h
        rad = s * np.interp(q, [0, 0.12, 0.45, 0.80, 1.0], [0.80, 0.84, 1.02, 1.08, 1.02])
        d = np.maximum(r_ - rad, np.abs(B - h / 2) - h / 2)
        yield d * 0.9, WOOD
        yield np.maximum(r_ - s * 1.03, np.abs(B - h - 0.015) - 0.02), SKIN_D
        k = np.abs(np.modf(np.abs(an / 6.28319 * 8 + 20))[0] - 0.5) * 2
        e = np.maximum(np.abs(r_ - rad) - 0.028, np.abs(np.abs(B - h * 0.86) - 0.0) - 0.045)
        e = np.minimum(e, np.maximum(np.abs((k - 0.5) * 0.55 * h + h * 0.55 - B) * 0.5 - 0.016, np.maximum(np.abs(r_ - rad) - 0.022, np.abs(B - h * 0.56) - h * 0.28)))
        rope = np.minimum(rope, e)
        ang = (np.floor(an / 6.28319 * 8) + 0.5) / 8 * 6.28319
        g = ball(A - (s * 1.10) * np.cos(ang), B - h * 0.86, z - w - (s * 1.10) * np.sin(ang), 0.045, 0.085, 0.045)
        peg = g if peg is None else np.minimum(peg, g)
    yield rope * 0.75, ROPE
    yield peg * 0.8, PEG
    # the mallet: a stick with a padded head
    yield stick(x, y, z, (-0.55, 0.06, 2.85), (0.05, 0.14, 2.55), 0.030), MALLET
    yield ball(x - 0.14, y - 0.18, z - 2.50, 0.17, 0.16, 0.17), CLOTH_
    # the fire: stones in a ring, logs
    X, Z = x - FIRE[0], z - FIRE[2]
    s = None
    for i in range(12):
        t = 6.28319 * i / 12
        q = ball(X - 0.92 * math.cos(t), y - 0.13, Z - 0.80 * math.sin(t), 0.23, 0.18 + 0.03 * (i % 3), 0.20)
        s = q if s is None else np.minimum(s, q)
    yield s + 0.05 * (rough(x * 6, y * 6, z * 6, 2) - 0.5), STONE
    l = np.min([stick(X, y, Z, (0.70 * math.cos(t), 0.08, 0.60 * math.sin(t)), (-0.10 * math.cos(t), 0.62, -0.10 * math.sin(t)), 0.095, 0.08) for t in (0.3, 1.5, 2.6, 3.7, 5.1)], 0)
    yield l, LOG
    yield np.maximum(np.hypot(X, Z * 1.1) - 0.72, np.abs(y - 0.06 - 0.08 * rough(x * 5, z * 5)) - 0.04), EMBER
    b = np.minimum(stick(x, y, z, (-4.6, 0.26, -1.4), (-2.9, 0.26, -2.9), 0.26), stick(x, y, z, (2.7, 0.26, -2.7), (4.4, 0.26, -1.2), 0.26))
    yield b, LOG


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#9A4E2A", "#EAD8B4", "#E8DCC0", "#C89A5A", "#7A6A48", "#8A8078", "#6A4630", "#3A1810", "#7A4E30", "#B88450", "#D8C8A0")])[m].copy()
    emit = np.zeros_like(base)
    w = m == WOOD
    big = w & (x < -0.25)
    A, B = spin(x + 1.36, z - 1.35, 24)
    s = np.where(x < -0.25, B, y)
    a = np.where(x < -0.25, np.arctan2(y - 0.98, A), np.arctan2(z - 1.8, x - np.where(x > 1.45, 1.88, 0.80)))
    c = base * (0.80 + 0.34 * rough(a * 6, s * 1.5, 2.0, 3))[:, None] * np.where(np.abs(np.modf(np.abs(a / 6.28319 * 18 + 20))[0] - 0.5) > 0.46, 0.65, 1)[:, None]
    # painted bands: green, gold and red
    t = np.where(x < -0.25, np.abs(B) / 0.68, np.abs(y - np.where(x > 1.45, 0.20, 0.24)) / 0.30)
    for lo, hi, col in ((0.10, 0.26, "#D8302E"), (0.26, 0.42, "#F4C030"), (0.42, 0.58, "#2E9A48")):
        c = np.where((w & ((t > lo) & (t < hi) & big) | (w & ~big & (t > lo * 1.4) & (t < hi * 1.4) & (y < 0.62)))[:, None], rgb(col) * (0.82 + 0.25 * rough(a * 6, s * 5, 2.0, 2))[:, None], c)
    base = np.where(w[:, None], c, base)
    k = m == SKIN_D
    R_ = np.where(x < -0.25, np.hypot(A, y - 0.98), np.hypot(x - np.where(x > 1.45, 1.78, 0.90), z - np.where(x > 1.45, 1.45, 2.05)))
    base = np.where(k[:, None], base * (0.80 + 0.26 * rough(x * 4, y * 4, z * 4, 3))[:, None] * np.where(R_ < np.where(x < -0.25, 0.26, 0.15), 0.84, 1)[:, None], base)
    g = m == GROUND
    c = mix(rgb("#5A5230"), rgb("#A08C5A"), rough(x * 1.8, z * 1.8, 0.0, 4)) * (0.80 + 0.32 * chance(np.floor(x * 20), np.floor(z * 11)))[:, None]
    tuft = rough(x * 1.3 + 4, z * 1.3, 0.0, 3) + 0.02 * np.abs(z - 1) > 0.60
    c = np.where(tuft[:, None], mix(rgb("#3E6A34"), rgb("#7AA04E"), chance(np.floor(x * 20), np.floor(z * 11), 3.0)), c)
    base = np.where(g[:, None], c, base)
    e = m == EMBER
    v = rough(x * 7, y * 7, z * 7, 3)
    emit = np.where(e[:, None], mix(rgb("#8A1A08"), rgb("#FFB040"), np.clip((v - 0.35) * 3.4, 0, 1)) * 1.2, emit)
    l = m == LOG
    base = np.where(l[:, None], base * (0.65 + 0.6 * rough(x * 9, y * 9, z * 9, 2))[:, None], base)
    hot = l & (np.hypot(x - FIRE[0], z - FIRE[2]) < 0.45)
    emit = np.where((hot & (v > 0.52))[:, None], rgb("#FF7A2A") * 0.8, emit)
    return dict(base=base, emit=emit, gloss=np.where(w, 0.35, 0.04))


scene = Scene(parts, surface, [((-5.2, -0.1, -3.4), (5.2, 2.1, 3.2)), ((-7.5, -0.1, -9.0), (7.5, 0.08, 9.5))], fade([(0, "#6A4A8A"), (0.35, "#28307A"), (1, "#0A1038")]), sun=(-0.35, 0.70, 0.55), warm="#8AA0F0", bright=0.36, cool="#4A58B8", dim=0.52, lamps=[((-0.1, 1.15, -0.5), "#FF9A40", 3.6), ((0.3, 2.4, 4.4), "#FFA868", 2.6)] if not DAY else [((-0.1, 0.8, -0.8), "#FF9A40", 0.9)])


def back(o, d):                                                  # hills of the island, palms and a round of trees
    x, y, ok = far_away(d)
    pics = []
    for k, (b, a, u, v, w) in enumerate(((3.0, 9, "#3A3A80", "#4E4A90", 15.0), (-2.5, 7, "#22285C", "#2E3870", 9.0), (-9.0, 5, "#141C3C", "#22304E", 4.0)) if not DAY else ((3.0, 9, "#8CB0C8", "#B0CCD0", 15.0), (-2.5, 7, "#5E9A74", "#9AC48C", 9.0), (-9.0, 5, "#3E7E44", "#7AB05A", 4.0))):
        t = b + a * (rough(x / w + 5 * k + 2, k * 2.0, 0.0, 4) - 0.38) * 2
        pics.append((far(mix(rgb(u), rgb(v), rough(x * 0.7, y * 1.1 + k, 0.0, 4))), ok & (y < t)))
    dark, lit = ("#101630", "#2A3A54") if not DAY else ("#5A4A38", "#4E9048")
    for i, (u, h, s) in enumerate(((-20, 12, 1.0), (-14.5, 7, 0.8), (21.5, 10, 1.0), (28, 13, 1.0), (-36, 13, 1.0), (40, 11, 1.0))):
        q = y + 12
        cx = u + 0.012 * q * q * (1 if u < 0 else -1)
        pics.append((far(np.broadcast_to(rgb(dark), (len(x), 3))), ok & (np.abs(x - cx) < 0.42 * s) & (q > 0) & (q < h + 6)))
        X, Y = x - (u + 0.012 * (h + 6) ** 2 * (1 if u < 0 else -1)), q - h - 6
        for k in range(9):
            t = math.radians(-35 + 250 * k / 8)
            l = 6.6 * s
            a_ = X * math.cos(t) + Y * math.sin(t)
            b_ = -X * math.sin(t) + Y * math.cos(t)
            sag = -0.075 * a_ * a_ * (1 if math.cos(t) >= 0 else -1) * abs(math.cos(t)) ** 0.5
            f = (a_ > 0) & (a_ < l) & (np.abs(b_ - sag) < 0.85 * s * np.maximum(np.sin(np.pi * np.clip(a_ / l, 0, 1)), 0) ** 0.6 * (0.55 + 0.45 * (np.modf(np.abs(a_ * 1.6))[0] > 0.35)))
            pics.append((far(np.broadcast_to(rgb(lit) * (0.75 + 0.35 * (k % 2)), (len(x), 3))), ok & f))
    return layer(pics)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [] if DAY else [*stars(80, 12, 0.42)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
X, Y = shot.spot(-0.10, 0.30, -1.2)
if not DAY:
    layers += halo(shot.at, [(round(X, 1), round(Y - 26, 1), 170)], "#FF9A40", 0.36, every=3, levels=5)
for i, (u, s) in enumerate(((-20, 1.7), (20, 1.6), (0, 2.5), (-9, 1.2), (12, 1.1))):
    layers += burning(shot.at, (round(X + u, 1), round(Y + (6 if i > 2 else 0), 1)), C * 1.0, s * (0.62 if DAY else 1), phase=i * 0.27 % 1, depth=0.31, every=(1, 1.5, 1, 1, 1.5)[i])
for i in range(20):                                              # sparks rise and go out
    ph = i * 0.618 % 1
    layers.append(dict(pixels(["x"], {"x": ("#FFD070", "#FF9A40", "#FFE8A0")[i % 3]}, C, 0.34, shot.at, (round(X - 26 + 52 * ((i * i * 0.382 + 0.1) % 1), 1), round(Y - 50, 1)), moves=[move("y", 4, 0, -120, phase=ph, ease="line"), move("x", 4, 0, 12 - 24 * (i % 2), -8 + 16 * (i % 2), 18 - 36 * ((i * 0.7) % 1), phase=ph), move("alpha", 4, (0, 0), (0.08, 1), (0.6, 0.8), (1, 0), phase=ph)]), _glow="fire"))
# ---- the heartbeat of the bass (one, two), the funde answers, the repeater dances above
def ring_(w, h):
    y, x = np.mgrid[0:h, 0:w] + 0.5
    q = np.hypot((x - w / 2) / (w / 2), (y - h / 2) / (h / 2))
    return ["".join("x" if v else "." for v in r) for r in (q < 1) & (q > 1 - 5.0 / w)]
kit.OWN.update(["#FFE2A8"])
def sound(x, y, z, w, h, every, hits, most, grow):
    a, b = shot.spot(x, y, z)
    for t0 in hits:
        e = min(0.98, t0 + 0.34)
        k = [(0, 0)] if t0 > 0 else []
        layers.append(pixels(ring_(w, h), {"x": "#FFE2A8"}, C, 0.42, shot.at, (round(a, 1), round(b, 1)), moves=[move("scale", every, (0, 0.96), (0.34, grow), (0.6, grow), (0.61, 0.96), (1, 0.96), phase=-t0 % 1), move("alpha", every, (0, most), (0.34, 0), (0.95, 0), (1, most), phase=-t0 % 1)]))
sound(-1.10, 0.98, 1.98, 58, 62, 2, (0.0, 0.22), 0.8, 1.55)
sound(0.91, 1.32, 2.05, 38, 13, 2, (0.5, 0.72), 0.7, 1.6)
sound(1.76, 1.08, 1.45, 32, 11, 2, (0.10, 0.35, 0.61, 0.85), 0.6, 1.5)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#0A1038", "#1C2668", "#3E3C86", "#6A4A8A"], [0, 0.35, 0.60, 0.80], L, still=3)
