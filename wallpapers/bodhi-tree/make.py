"""Writes live.json: Bodhi Day: the great fig tree at dawn, its golden stone railing, flags, lamps and the morning star. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.82), (0, 2.4, 16), 0, 22, 252, 96)
FLOOR, STEP, RAIL, BARK, LEAF, CLOTH, BRASS, FLAG = range(8)                             # metres
LIMBS = [((0, 0, 0), (0.15, 2.6, 0), 1.05, 0.72), ((0.1, 2.3, 0), (-1.9, 4.3, 0.5), 0.52, 0.34), ((0.15, 2.4, 0), (2.1, 4.1, 0.4), 0.55, 0.34), ((0.1, 2.5, 0), (0.3, 5.4, -0.3), 0.55, 0.34), ((-1.9, 4.3, 0.5), (-4.3, 5.2, 0.8), 0.34, 0.16), ((-1.9, 4.3, 0.5), (-2.4, 6.6, 0), 0.28, 0.14), ((2.1, 4.1, 0.4), (4.6, 4.8, 0.8), 0.34, 0.15), ((2.1, 4.1, 0.4), (2.8, 6.5, 0), 0.28, 0.14), ((0.3, 5.4, -0.3), (-0.6, 7.6, 0), 0.30, 0.13), ((0.3, 5.4, -0.3), (1.2, 7.4, 0), 0.26, 0.12), ((-4.3, 5.2, 0.8), (-6.2, 5.3, 1.0), 0.16, 0.08), ((4.6, 4.8, 0.8), (6.6, 5.1, 1.0), 0.15, 0.08)]
ROOTS = [((math.cos(a) * 0.5, 0.75, math.sin(a) * 0.5), (math.cos(a) * 1.75, 0.0, math.sin(a) * 1.5), 0.36, 0.10) for a in (0.2, 1.0, 1.75, 2.5, 3.2)]
TUFTS = [(0.2, 8.2, -0.3, 2.0), (-2.3, 7.4, 0.0, 1.8), (2.6, 7.3, 0.0, 1.8), (-4.4, 6.2, 0.6, 1.6), (4.7, 6.0, 0.6, 1.7), (-6.3, 5.6, 0.8, 1.25), (6.6, 5.5, 0.8, 1.3), (0.1, 6.6, -1.6, 1.9), (-3.0, 5.7, -1.4, 1.4), (3.2, 5.6, -1.4, 1.4), (-1.0, 9.0, -0.5, 1.2), (1.5, 8.9, -0.5, 1.2)]


def parts(x, y, z):
    yield y, FLOOR
    for k in range(2):
        yield box(x, y - 0.14 - 0.28 * k, z - 0.2, 5.3 - 0.35 * k, 0.14, 3.0 - 0.35 * k, 0.03), STEP
    X, Y, Z = x, y - 0.5, z + 0.5
    # the trunk and its limbs
    d = None
    for p, q, a, b in LIMBS + ROOTS:
        v = stick(X, Y, Z, p, q, a, b)
        d = v if d is None else melt(d, v, 0.22)
    t = np.arctan2(Z, X)
    yield (d - 0.07 * np.sin(t * 9 + np.sin(Y * 1.2) * 1.5) * np.clip(3.4 - Y, 0, 1) - 0.05 * (rough(x * 3, y * 1.2, z * 3, 3) - 0.5)) * 0.62, BARK
    # leaves: clouds of small tufts with holes between them
    d = None
    for cx, cy, cz, r in TUFTS:
        v = ball(X - cx, Y - cy, Z - cz, r, r * 0.74, r * 0.9)
        d = v if d is None else np.minimum(d, v)
    rough_ = np.where(d < 1.2, 1.35 * (rough(x * 0.95, y * 1.15, z * 0.95, 3) - 0.46) + 0.30 * (noise(x * 4.6, y * 4.6, z * 4.6) - 0.5), 0)
    yield (d + rough_) * 0.50, LEAF
    # cloth round the trunk, orange and gold
    r = np.hypot(X - 0.06, Z)
    band = np.abs(r - 0.98 + (Y - 0.9) * 0.12 - 0.025 * np.sin(t * 26)) - 0.03
    yield np.maximum(band, np.abs(Y - 1.25) - 0.42) * 0.7, CLOTH
    # the railing of golden stone: posts with lotus caps, three round bars
    F_ = z - 2.35
    k = np.clip(np.round(x / 1.45 - 0.5), -4, 3) + 0.5
    f = x - k * 1.45
    yield box(f, y - 1.42, F_, 0.17, 0.88, 0.17, 0.02), RAIL
    yield turned(np.hypot(f, F_), y, [(2.30, 0.20), (2.36, 0.24), (2.44, 0.20), (2.54, 0.21), (2.70, 0.13), (2.82, 0.03)]), RAIL
    bars = np.minimum(np.minimum(np.hypot((y - 0.92) , F_ * 1.8), np.hypot(y - 1.38, F_ * 1.8)), np.hypot(y - 1.84, F_ * 1.8)) - 0.135
    yield np.maximum(bars * 0.7, np.abs(x) - 5.0), RAIL
    yield box(x, y - 2.16, F_, 5.15, 0.10, 0.15, 0.05), RAIL
    # a string of flags along it
    g = np.modf(np.abs(x) / 1.45)[0] - 0.5
    line = 2.12 - 0.16 * (1 - (g * 2) ** 2)
    i = np.modf(np.abs(x) / 0.29)[0] - 0.5
    fl = np.maximum(np.maximum(np.abs(F_ - 0.22 - 0.02 * np.sin(x * 30 + y * 9)) - 0.012, (np.abs(i) - 0.43) * 0.29), np.maximum(y - line, line - 0.40 - y))
    yield np.maximum(fl, np.abs(x) - 5.0) * 0.7, FLAG
    # lamps on the step
    k = np.clip(np.round(x / 0.62), -7, 7)
    yield np.maximum(turned(np.hypot(x - k * 0.62, z - 2.95), y - 0.28, [(0, 0.12), (0.03, 0.13), (0.07, 0.05), (0.13, 0.05), (0.18, 0.15), (0.27, 0.19)]), -ball(x - k * 0.62, y - 0.58, z - 2.95, 0.16, 0.10, 0.16)), BRASS


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B8A89C", "#D8C8B0", "#D8A850", "#7A6250", "#4E8A3A", "#F08A1E", "#EDB548", "#FFFFFF")])[m].copy()
    f = m == FLOOR
    j = np.floor(z / 1.1)
    u, v = np.modf(np.abs(x / 1.6 + 0.5 * (j % 2) + 40))[0], np.modf(np.abs(z / 1.1))[0]
    base = np.where(f[:, None], base * ((0.80 + 0.25 * chance(np.floor(x / 1.6 + 0.5 * (j % 2)), j) + 0.15 * (rough(x * 2, z * 2) - 0.5)) * np.where((np.minimum(u, 1 - u) < 0.025) | (np.minimum(v, 1 - v) < 0.04), 0.62, 1))[:, None], base)
    s = m == STEP
    base = np.where(s[:, None], base * (0.85 + 0.25 * rough(x * 2, y * 5, z * 2))[:, None], base)
    petal = s & (n[:, 2] > 0.5) & (np.abs(np.modf(np.abs(x) / 0.34)[0] - 0.5) > 0.42)
    base = np.where(petal[:, None], base * 0.72, base)
    b = m == BARK
    base = np.where(b[:, None], base * (0.45 + 1.0 * rough(np.arctan2(z + 0.5, x) * 5, y * 1.1, 2.0))[:, None], base)
    l = m == LEAF
    k = chance(np.floor(x * 7), np.floor(y * 7), np.floor(z * 7))
    base = np.where(l[:, None], mix(rgb("#1E5A34"), rgb("#A8CC58"), np.clip(k * 0.75 + (y - 7.2) * 0.07 + 0.25 * n[:, 1], 0, 1)), base)
    r = m == RAIL
    g = (np.modf(np.abs(x) / 1.45)[0] - 0.5)
    post = r & (n[:, 2] > 0.6) & (y < 2.2)
    q = np.abs(x - (np.clip(np.round(x / 1.45 - 0.5), -4, 3) + 0.5) * 1.45)
    disc = post & (q < 0.18) & ((np.abs(np.hypot(q, y - 1.42) - 0.11) < 0.022) | (np.hypot(q, y - 1.42) < 0.05) | (np.abs(np.abs(y - 1.42) - 0.36) < 0.03))
    base = np.where(r[:, None], base * (0.80 + 0.35 * rough(x * 3, y * 3, z * 3))[:, None], base)
    base = np.where(disc[:, None], base * 0.55, base)
    c = m == CLOTH
    base = np.where((c & ((np.abs(y - 1.42) < 0.06) | (np.abs(y - 2.08) < 0.05)))[:, None], rgb("#F8D050"), base)
    w = m == FLAG
    i = np.floor(np.abs(x) / 0.29)
    colors = np.stack([rgb(v) for v in ("#2A5AC0", "#F6CE3A", "#D8303A", "#FFFFFF", "#F08A2A")])
    base = np.where(w[:, None], colors[(i % 5).astype(int)], base)
    return dict(base=base, metal=(m == BRASS) * 0.9 + r * 0.25, gloss=f * 0.25, thin=l * 0.9 + w * 0.6, size=1.2)


sky = fade([(0, "#FFC49A"), (0.10, "#F0A0A0"), (0.26, "#9A7CB8"), (0.6, "#3A4488"), (1, "#1A2458")])


def view(o, d):
    x, y, ok = far_away(d)
    out_ = []
    for k, (h, s, c0, c1) in enumerate(((9.5, 0.03, "#A884A8", "#B894B0"), (7.0, 0.07, "#6A5A86", "#8A709A"), (4.8, 0.11, "#3E4A62", "#5E6A78"))):
        top = h * (0.55 + 0.6 * rough(x * s + k * 9, k * 2.0, times=4 if k else 2))
        out_.append((mix(rgb(c0), rgb(c1), rough(x * 0.8, y * 0.8, k)), ok & (y > -60) & (y < top)))
    return layer(out_)


scene = Scene(parts, surface, [((-20, -0.05, -9), (20, 0.05, 14.5)), ((-5.4, 0, -3), (5.4, 0.72, 3.4)), ((-5.2, 0.5, 2.0), (5.2, 2.9, 2.8)), ((-8.6, 0.3, -4), (8.8, 11.4, 1.95))], sky, sun=(0.62, 0.40, 0.30), warm="#FFCFA0", bright=1.15, cool="#8A8CD8", dim=0.58, lamps=[((-2.0, 0.9, 3.3), "#FFA84A", 1.5), ((2.0, 0.9, 3.3), "#FFA84A", 1.5), ((0, 1.2, 1.4), "#FFB060", 1.3)])
pic, cover, _ = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#2A5AC0", "#F6CE3A", "#D8303A", "#F08A1E"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
C = shot.cell
small = [["..o..", "..o..", ".oyo.", ".oyo.", ".ywy.", "..w.."], [".....", ".o...", ".oy..", ".oyo.", ".ywy.", "..w.."], ["..o..", "..o..", "..yo.", ".oyo.", ".ywy.", "..w.."], [".....", "...o.", "..yo.", ".oyo.", ".ywy.", "..w.."]]
flames = []
for g in range(3):                                               # every third lamp flickers together
    spots = [shot.spot(k * 0.62, 0.52, 2.95) for k in range(-7, 8) if (k + 7) % 3 == g]
    x0 = min(s[0] for s in spots)
    n_ = round((max(s[0] for s in spots) - x0) / C) + 5
    pics = []
    for q in small:
        rows = [["."] * n_ for _ in q]
        for s in spots:
            a = round((s[0] - x0) / C)
            for j, r in enumerate(q):
                for i, c in enumerate(r):
                    if c != ".":
                        rows[j][a + i] = c
        pics.append(["".join(r) for r in rows])
    flames += frames(pics, {"o": "#FF9A32", "y": "#FFD25A", "w": "#FFF6D2"}, C, 1, 0.32, shot.at, (x0 - 2.5 * C, spots[0][1]), (0, 1), phase=g * 0.31)
u, v = shot.spot(0, 0.6, 2.95)
shine = halo(shot.at, [(u + k * 75, v, 80) for k in (-2, -1, 0, 1, 2)], "#FFB45A", 0.34, every=6, levels=4)
# ---- the morning star, and leaves with their long tips that come down now and then
STAR = ["....x....", "....x....", "....y....", "...ywy...", "xxywwwyxx", "...ywy...", "....y....", "....x....", "....x...."]
star_ = [pixels(STAR, {"x": "#C8D0FF", "y": "#F0F2FF", "w": "#FFFFFF"}, C, 0.1, (0.5, 0.345), (128, 0), moves=[move("alpha", 6, 1, 0.55, 1), move("scale", 6, 1, 0.85, 1)])]
LEAF_ = [[".gg.gg.", "ggglggg", "ggglggg", ".gglgg.", "..glg..", "...l...", "...l..."], [".......", "..ggg..", ".gglgg.", ".gglgg.", "..lg...", "..l....", ".l....."]]
fall = []
for i, (x, p) in enumerate(((-90, 0.0), (55, 0.27), (120, 0.55), (-30, 0.78))):
    fall += frames(LEAF_, {"g": "#A8C850", "l": "#E8E88A"}, C, 3, 0.5, shot.at, (x, -250), phase=p, moves=[move("y", 12, 0, 245, phase=p, ease="line"), move("alpha", 12, (0, 0), (0.08, 1), (0.9, 1), (1, 0), phase=p), move("x", 4, -9, 9, -9, phase=p)])
write(__file__, [*stars(60, 9, 0.35), *star_, *layers, *shine, *flames, *fall, shot.under("#6A5C64", 0.3)], ["#1A2458", "#3A4488", "#9A7CB8", "#F0A0A0", "#FFC49A"], [0, 0.26, 0.46, 0.60, 0.70], L, still=2)
