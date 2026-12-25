"""Writes live.json: A clearing at night between old trees, ferns and mushrooms, and the small lights that live there. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24

SKY_ = fade([(0, "#1A3A5A"), (1, "#0C1A3A")]) if not DAY else fade([(0, "#C8E8C0"), (1, "#7AB890")])
LIGHT = dict(sun=(-0.30, 0.80, 0.52), warm="#7AA8E8" if not DAY else "#FFF4C8", bright=0.95 if not DAY else 1.10, cool="#3A6A9A" if not DAY else "#78A888", dim=0.70)
shot = Shot((0.5, 0.80), (0, 2.8, 13), 0, 42, 232, 92)
GRASS, BARK, FERN, CAP, STEM, STONE = range(6)
TREES = [(-2.75, -0.6, 0.62, 1), (2.9, -2.0, 0.55, 2), (-1.55, -6.0, 0.42, 3), (1.55, -7.5, 0.40, 4), (-4.3, -5.0, 0.55, 5), (4.6, -5.6, 0.5, 6), (0.1, -10.5, 0.36, 7), (-3.0, -9.5, 0.4, 8), (3.2, -10.8, 0.42, 9)]
FERNS = [(-1.75, 1.6, 0.95, 0), (2.1, 1.0, 1.0, 1), (-2.6, 3.2, 0.8, 2), (2.6, 3.4, 0.75, 3), (-0.9, -3.4, 0.8, 4), (1.4, -4.2, 0.9, 5)]
MUSH = [(-1.05, 2.9, 0.34, 0.26), (-0.72, 3.25, 0.22, 0.17), (-1.35, 3.35, 0.18, 0.14), (1.55, 3.6, 0.30, 0.23), (1.86, 3.35, 0.18, 0.15), (2.35, -0.7, 0.30, 0.22)]


def parts(x, y, z):
    h = 0.22 * (rough(x * 0.5, z * 0.5, 0.0, 3) - 0.5) + 0.30 * np.clip(np.abs(x) - 2.2, 0, 2) * 0.5
    b = 0.10 * chance(np.floor(x * 17), np.floor(z * 11)) * (1 - 0.6 * (np.hypot(x / 1.5, (z + 1) / 4) < 1))
    yield (y - h - b) * 0.55, GRASS
    d = None
    for u, w, r, s in TREES:
        a = np.arctan2(z - w, x - u)
        q = np.hypot(x - u - 0.12 * np.sin(y * 0.7 + s), z - w)
        root = 0.55 * r * np.exp(-np.clip(y, 0, 9) * 2.6 / (r + 0.4)) * (1 + 0.7 * np.cos(a * 5 + s))
        e = q - r * (1 - 0.03 * y) - root + 0.035 * np.sin(a * 13 + 2.5 * np.sin(y * 1.3 + s))
        d = e if d is None else np.minimum(d, e)
    br = None
    for (p1, p2, w1, w2) in (((-2.7, 4.4, -0.6), (-1.2, 5.6, 0.0), 0.22, 0.07), ((2.9, 4.0, -2.0), (1.3, 5.0, -1.4), 0.20, 0.06), ((-1.7, 5.2, -0.2), (-0.9, 5.3, 0.4), 0.09, 0.03)):
        e = stick(x, y, z, p1, p2, w1, w2)
        br = e if br is None else np.minimum(br, e)
    yield np.minimum(d, br) * 0.7, BARK
    f = np.full(x.shape, 0.6, F)
    for u, w, s, k in FERNS:
        R = np.hypot(x - u, z - w)
        i = np.where((R < 1.5 * s) & (y < 1.8 * s))
        if not len(i[0]):
            continue
        X, Y, Z = x[i] - u, y[i], z[i] - w
        q = None
        for j in range(8):
            a = j * 0.785 + k
            A, B = X * math.cos(a) + Z * math.sin(a), -X * math.sin(a) + Z * math.cos(a)
            t = np.clip(A / (1.15 * s), 0, 1)
            y0 = s * (1.35 * t - 1.05 * t * t) + 0.05
            tooth = 0.35 + 0.65 * (np.abs(np.modf(np.abs(A / s * 9 - np.abs(B) / s * 4 + 20))[0] - 0.5) < 0.30)
            wide = s * 0.24 * np.sin(np.pi * np.clip(t, 0.02, 0.98)) ** 0.7 * tooth
            e = np.maximum(np.maximum(np.abs(B) - wide, np.abs(Y - y0 + 0.25 * np.abs(B)) - 0.022), np.maximum(-A, A - 1.15 * s)) * 0.55
            q = e if q is None else np.minimum(q, e)
        f[i] = np.minimum(f[i], q)
    yield f, FERN
    c = np.min([np.maximum(ball(x - u, y - h_ - 0.02, z - w, r * 1.1, r * 0.75, r * 1.1), h_ - y) for u, w, h_, r in MUSH], 0)
    yield c, CAP
    yield np.min([np.maximum(np.hypot(x - u, z - w) - r * 0.30, np.abs(y - h_ / 2) - h_ / 2) for u, w, h_, r in MUSH], 0), STEM
    yield np.min([ball(x - u, y, z - w, s, s * 0.55, s * 0.8) for u, w, s in ((0.75, 4.1, 0.24), (-2.0, 0.5, 0.35), (1.0, -2.6, 0.3))], 0) + 0.06 * (rough(x * 4, y * 4, z * 4, 2) - 0.5), STONE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#4E8A42", "#6A5444", "#5AA048", "#E0503A", "#F0E4CC", "#7A8088")])[m].copy()
    g = m == GRASS
    c = mix(rgb("#3A7A3A"), rgb("#7AAE4A"), np.clip(rough(x * 1.3, z * 1.3, 0.0, 4) * 1.6 - 0.3, 0, 1)) * (0.70 + 0.45 * chance(np.floor(x * 17), np.floor(z * 11)))[:, None]
    fl = chance(np.floor(x * 8), np.floor(z * 5.5), 3.0) < 0.03
    c = np.where(fl[:, None], np.stack([rgb("#D8E8FF"), rgb("#F8F0B8")])[(chance(np.floor(x * 8), np.floor(z * 5.5), 7.0) * 1.99).astype(int)], c)
    base = np.where(g[:, None], c, base)
    b = m == BARK
    v = rough(x * 6, y * 1.3, z * 6, 4)
    base = np.where(b[:, None], mix(rgb("#4A3A34"), rgb("#8A7460"), np.clip(v * 1.8 - 0.4, 0, 1)), base)
    mo = b & (rough(x * 1.7, y * 1.1, z * 1.7, 3) + 0.10 * np.clip(1.6 - y, -1, 1.6) - 0.12 * n[:, 0] > 0.60)
    base = np.where(mo[:, None], rgb("#5E9A44") * (0.7 + 0.5 * rough(x * 12, y * 12, z * 12, 2))[:, None], base)
    k = m == CAP
    i = np.argmin([np.hypot(x - u, z - w) for u, w, _, _ in MUSH], 0)
    q = np.array(MUSH)[i]
    a, r = np.arctan2(z - q[:, 1], x - q[:, 0]), np.hypot(x - q[:, 0], z - q[:, 1]) / q[:, 3]
    dot = (np.hypot(np.modf(np.abs(a * 1.1 + 20))[0] - 0.5, (r - 0.62) * 1.6) < 0.22) | (r < 0.2)
    base = np.where((k & dot)[:, None], rgb("#FFF4E0"), base)
    f = m == FERN
    base = np.where(f[:, None], base * (0.75 + 0.5 * rough(x * 5, y * 5, z * 5, 2))[:, None], base)
    d = np.clip((-z - 2.0) / 10, 0, 0.78)
    base = mix(base, np.broadcast_to(rgb("#3A7A9A" if not DAY else "#B8DCA8"), base.shape), d)
    return dict(base=base, gloss=np.where(k, 0.2, 0.03), thin=np.where(f, 0.4, 0))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#122A48", "#1E4A68") if not DAY else ("#8AC090", "#C0E4B0")
    tr = np.abs(np.modf(np.abs(x * 0.21 + 40 + 0.1 * np.sin(y * 0.1)))[0] - 0.5) < 0.10 + 0.06 * chance(np.floor(x * 0.21 + 40))
    glow = np.exp(-(x / 13) ** 2 - ((y - 4) / 12) ** 2)
    c = mix(rgb(a), rgb(b), glow)
    return layer([(far(c), ok & (y < 22)), (far(c * 0.72), ok & tr & (y < 22))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-7, -0.3, -12), (7, 7.8, 5.6))], SKY_, **LIGHT), back)
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 6, 62, "#0C1A34" if not DAY else "#4E8A6A")
sheet = Sheet([(pic, mask)], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
layers += [dict(q, moves=q["moves"]) for q in halo(shot.at, [(0, -120, 170)], "#5AA0C8" if not DAY else "#F8F8C8", 0.22, every=12, depth=0.31, levels=5, alpha=(0.7, 1, 0.7))]
# the lights: each wanders on its own closed way, goes on and off
kit.OWN.update(["#F0FF9A", "#FFF8C8", "#C8E860"])
BUG = ["....d....", "..d.d.d..", ".d.ddd.d.", "..dyyyd..", "dddywyddd", "..dyyyd..", ".d.ddd.d.", "..d.d.d..", "....d...."]
for i in range(26):
    x, y = -180 + 360 * ((i * 0.618) % 1), -205 + 300 * ((i * i * 0.382 + 0.1) % 1)
    e = (12, 24, 8)[i % 3]
    big = i % 3 == 0
    layers.append(dict(pixels(BUG if big else [".d.", "dyd", ".d."], {"y": "#F0FF9A", "w": "#FFF8C8", "d": "#C8E860"} if big else {"y": "#F0FF9A", "d": "#C8E860"}, C * (1.0 if big else 0.7 + 0.2 * (i % 2)), 0.5 + 0.02 * (i % 10), shot.at, (round(x, 1), round(y, 1)), moves=[move("x", e, 0, 22, -8, -26, 0, phase=i * 0.38 % 1), move("y", (8, 12, 24)[i % 3], 0, -18, 10, 0, phase=i * 0.27 % 1), move("alpha", (4, 6, 3)[i % 3], 0.0, 1, 0.75, 0.0, phase=i * 0.41 % 1)]), _glow="fire"))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=2.2)
