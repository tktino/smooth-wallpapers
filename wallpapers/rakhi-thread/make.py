"""Writes live.json: Raksha Bandhan: a rakhi on red threads around a carved box, and a brass plate with a lamp, sweets, rice and vermilion. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.71), (0, 2.0, 6.2), 0, 88, 186, 165)
SILK, BOX, BRASS, BAND, RAKHI, GEM, SWEET, CUT, RICE, RED, FLOWER, LEAF = range(12)
BY, BZ = 1.02, -0.20
LADDU = [(-0.62, 1.22, 0.0), (-0.40, 1.38, 0.0), (-0.38, 1.10, 0.0), (-0.47, 1.23, 0.17)]
BARFI = [(0.40, 1.36, 0.0, 20), (0.62, 1.18, 0.0, 65), (0.36, 1.10, 0.0, 40), (0.47, 1.22, 0.075, 10)]
BLOOMS = [(-1.02, 0.55, 0.22, 0), (1.02, 0.55, 0.22, 1), (-1.10, 0.98, 0.16, 1), (1.12, 0.98, 0.16, 0), (-0.80, 0.30, 0.18, 1), (0.80, 0.30, 0.18, 0), (-1.45, 0.7, 0.2, 0), (1.45, 0.7, 0.2, 1), (-1.8, 1.0, 0.2, 1), (1.8, 1.0, 0.2, 0)]


def parts(x, y, z):
    fold = 0.020 * np.sin(x * 5 + 2 * np.sin(z * 3)) + 0.012 * np.sin(z * 9 + x * 4)
    yield (y - fold) * 0.8, SILK
    # a carved wooden box with a domed lid
    X, Z = x, z - BZ
    b = box(X, y - 0.60, Z, 0.70, 0.58, 0.40, 0.02)
    lid = np.maximum(np.maximum(np.hypot(Z, (y - 1.16) * 1.25) - 0.44, np.abs(X) - 0.74), 1.16 - y)
    base = box(X, y - 0.09, Z, 0.76, 0.06, 0.46, 0.02)
    yield np.minimum(np.minimum(b, lid), base), BOX
    e = np.minimum(box(X, y - 1.17, Z, 0.755, 0.022, 0.455, 0.006), np.maximum(np.maximum(np.abs(np.hypot(Z, (y - 1.16) * 1.25) - 0.44) - 0.014, np.abs(np.abs(X) - 0.68) - 0.03), 1.16 - y))
    e = np.minimum(e, box(np.abs(X) - 0.68, y - 0.60, Z, 0.032, 0.56, 0.412, 0.006))
    e = np.minimum(e, turned(np.hypot(X, Z), y - 1.50, [(0, 0.07), (0.03, 0.08), (0.07, 0.03), (0.12, 0.055), (0.17, 0.02), (0.19, 0.005)]))
    # the threads: twisted silk around the box, tassels at the knot
    t = None
    for k in range(3):
        yy = BY - 0.24 + 0.055 * (k - 1) + 0.012 * np.sin(X * 6 + k)
        q = box(X, 0, Z, 0.735, 1, 0.425, 0.03)
        d = np.hypot(np.where(np.abs(X) < 0.735, Z - 0.44, np.abs(q)), y - yy) - 0.024 - 0.006 * np.sin((X + y) * 90 + k)
        t = d if t is None else np.minimum(t, d)
    t = np.maximum(t, np.abs(X) - 0.76)
    for s in (-1, 1):
        for j in range(5):
            g = 0.030 * (j - 2)
            t = np.minimum(t, stick(X, y, Z, (s * 0.52, BY - 0.26, 0.47), (s * (0.52 + 0.02 * s * 0) + g, BY - 0.56, 0.49), 0.016, 0.013))
        t = np.minimum(t, ball(X - s * 0.52, y - BY + 0.27, Z - 0.47, 0.055))
    yield t * 0.8, BAND
    yield e, BRASS
    # the rakhi: layers of petals, beads and a stone
    U, V_, W = X, y - BY + 0.24, Z - 0.46
    r, a = np.hypot(U, V_), np.arctan2(V_, U)
    d = None
    for n_, R, h, tw in ((16, 0.385, 0.010, 0.0), (16, 0.315, 0.040, 0.5), (10, 0.235, 0.070, 0.0)):
        w = 6.28319 / n_
        f = np.abs(a - (np.round(a / w - tw) + tw) * w) / (w / 2)
        q = np.maximum(r - R * (0.76 + 0.24 * np.sqrt(np.clip(1 - f * f, 0, 1))), np.abs(W - h - 0.05 * r + 0.0) - 0.018)
        d = q if d is None else np.minimum(d, q)
    yield d * 0.7, RAKHI
    w = 6.28319 / 18
    f = a - np.round(a / w) * w
    g = ball(r * np.cos(f) - 0.165, r * np.sin(f), W - 0.095, 0.026)
    w = 6.28319 / 16
    f = a - (np.round(a / w - 0.5) + 0.5) * w
    g = np.minimum(g, ball(r * np.cos(f) - 0.365, r * np.sin(f), W - 0.045, 0.022))
    g = np.minimum(g, ball(U, V_, W - 0.08, 0.115, 0.115, 0.075))
    yield g, GEM
    # the plate
    q = np.hypot(x, z - 1.25)
    p = turned(q, y - 0.02, [(0, 0.72), (0.02, 0.82), (0.05, 0.92), (0.10, 0.96), (0.11, 0.94)])
    d = np.hypot(x, z - 1.50)
    lamp = np.maximum(turned(d, y - 0.05, [(0, 0.09), (0.03, 0.10), (0.06, 0.05), (0.10, 0.07), (0.15, 0.15), (0.19, 0.17)]), -np.maximum(d - 0.145, 0.19 - y))
    for a_, c in ((-0.17, 0.98), (0.17, 0.98)):
        s = np.hypot(x - a_, z - c)
        lamp = np.minimum(lamp, np.maximum(turned(s, y - 0.05, [(0, 0.07), (0.03, 0.12), (0.10, 0.135)]), -np.maximum(s - 0.115, 0.11 - y)))
    yield np.minimum(p, lamp), BRASS
    d = None
    for a_, c, h in LADDU:
        e = ball(x - a_, y - 0.165 - h, z - c, 0.118) + 0.018 * (rough(x * 26, y * 26, z * 26, 2) - 0.5)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.9, SWEET
    d = None
    for a_, c, h, turn in BARFI:
        A, B = spin(x - a_, z - c, turn)
        e = np.maximum((np.abs(A) * 0.86 + np.abs(B) * 1.2) - 0.125, np.abs(y - 0.095 - h) - 0.036) * 0.7
        d = e if d is None else np.minimum(d, e)
    yield d, CUT
    yield ball(x + 0.17, y - 0.15, z - 0.98, 0.112, 0.07, 0.112) - 0.012 * chance(np.floor(x * 60), np.floor(z * 60)), RED
    yield ball(x - 0.17, y - 0.15, z - 0.98, 0.112, 0.07, 0.112) - 0.016 * chance(np.floor(x * 60), np.floor(y * 60), np.floor(z * 60)), RICE
    d, l = None, None
    for i, (a_, c, s, k) in enumerate(BLOOMS):
        q = np.hypot(np.hypot(x - a_, (y - s * 0.62) * 1.25), z - c)
        e = q - s * 0.86 - 0.022 * np.sin(x * 48) * np.sin(y * 48) - 0.022 * np.sin(z * 48 + 1) * np.sin(y * 48 + 1)
        d = e * 0.6 if d is None else np.minimum(d, e * 0.6)
        A, B = spin(x - a_, z - c, i * 73.0)
        e = ball(A - s * 1.0, y - 0.035, B, s * 0.75, 0.018, s * 0.28)
        l = e if l is None else np.minimum(l, e)
    yield d, FLOWER
    yield l, LEAF


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8306A", "#7A3E24", "#F0BC50", "#D81E34", "#FFFFFF", "#FFFFFF", "#F4A028", "#FBF2E4", "#FFF6E4", "#E01E24", "#FFA41E", "#3E8A44")])[m].copy()
    s = m == SILK
    u, v = np.modf(np.abs(x + 9) / 0.42)[0] - 0.5, np.modf(np.abs(z + 9 + 0.21 * (np.floor(np.abs(x + 9) / 0.42) % 2)) / 0.42)[0] - 0.5
    r = np.hypot(u, v * 0.75)
    a = np.arctan2(v, u)
    motif = (r < 0.17 * (0.7 + 0.3 * np.abs(np.cos(a * 4)))) & (r > 0.05)
    edge = (np.abs(np.abs(z - 1.15) - 2.35) < 0.05) | (np.abs(np.abs(z - 1.15) - 2.48) < 0.02)
    base = np.where((s & (motif | edge))[:, None], rgb("#F8C858"), base)
    b = m == BOX
    X, Y = x, y
    base = np.where(b[:, None], base * (0.62 + 0.75 * rough(x * 2.2, y * 16, z * 3, 3))[:, None], base)
    # carved vines in the panels
    front = b & (z > BZ + 0.36) & (y < 1.14) & (y > 0.18)
    cu = np.modf(np.abs(X) / 0.21 + 0.5)[0] - 0.5
    cv = np.modf(np.abs(Y + 0.07) / 0.21)[0] - 0.5
    rr = np.hypot(cu, cv)
    carve = (np.abs(rr - 0.36) < 0.055) | (rr < 0.17 * (0.65 + 0.35 * np.abs(np.cos(np.arctan2(cv, cu) * 3))))
    base = np.where((front & carve)[:, None], rgb("#C8854A"), base)
    base = np.where((b & (y > 1.2) & (np.abs(np.modf(np.abs(x + 9) / 0.17)[0] - 0.5) < 0.10))[:, None], rgb("#C8854A"), base)
    k = m == BAND
    base = np.where(k[:, None], np.where((np.modf(np.abs((x + y) * 15 + 90))[0] < 0.42)[:, None], rgb("#F8C848"), rgb("#D81E34")), base)
    # rings of the rakhi by how far out they are
    U, V_ = x, y - BY + 0.24
    r = np.hypot(U, V_)
    q = m == RAKHI
    lay = np.where(z - BZ - 0.46 - 0.05 * r > 0.070, 2, np.where(z - BZ - 0.46 - 0.05 * r > 0.040, 1, 0))
    pal = np.stack([rgb("#F0A020"), rgb("#D8204A"), rgb("#1E9A8A")])
    a = np.arctan2(V_, U)
    vein = np.abs(np.modf(np.abs(a / 6.28319 * np.where(lay == 2, 10, 16) + np.where(lay == 1, 0.5, 0) + 80))[0] - 0.5)
    tipc = r > np.where(lay == 2, 0.200, np.where(lay == 1, 0.278, 0.348))
    base = np.where(q[:, None], np.where(tipc[:, None], rgb("#FFE48A"), pal[lay] * (0.80 + 0.35 * (vein < 0.44))[:, None]), base)
    g = m == GEM
    base = np.where((g & (r < 0.13))[:, None], np.where((r < 0.085)[:, None], rgb("#E0183A"), rgb("#F8D060")), base)
    w = m == SWEET
    base = np.where(w[:, None], np.stack([rgb("#F8B030"), rgb("#E88A1E"), rgb("#FFCC58"), rgb("#5E9A3A")])[np.minimum((chance(np.floor(x * 38), np.floor(y * 38), np.floor(z * 38)) * 3.15).astype(int), 3)], base)
    c = m == CUT
    leaf = c & (n[:, 1] > 0.6) & (chance(np.floor(x * 40), np.floor(z * 40)) < 0.22)
    silver = c & (n[:, 1] > 0.6) & (rough(x * 9, z * 9, 2.0, 2) > 0.5)
    base = np.where(leaf[:, None], rgb("#7AAA4A"), np.where(silver[:, None], rgb("#E4E8F0"), base))
    f = m == FLOWER
    for i, (a_, c_, s_, k_) in enumerate(BLOOMS):
        on = f & (np.hypot(x - a_, z - c_) < s_ * 1.2)
        rings = 0.66 + 0.55 * rough(x * 30, y * 30, z * 30, 2)
        base = np.where(on[:, None], rgb("#FF9A1E" if k_ else "#FFC828") * rings[:, None], base)
    rim = (m == BRASS) & (np.abs(np.hypot(x, z - 1.25) - 0.88) < 0.02) & (y < 0.14)
    base = np.where(rim[:, None], rgb("#A8641E"), base)
    return dict(base=base, metal=(m == BRASS) * 0.9 + (g & (r > 0.13)) * 0.3, gloss=g * 1.0 + b * 0.4 + q * 0.35 + s * 0.25, thin=f * 0.3 + (m == CUT) * 0.2)


sky = fade([(0, "#F8C898"), (0.5, "#C87A8A"), (1, "#5A2A5A")])
scene = Scene(parts, surface, [((-6, -0.05, -1.6), (6, 0.05, 5)), ((-0.8, 0, -0.75), (0.8, 1.72, 0.45)), ((-2.1, 0, 0.05), (2.1, 0.46, 2.3))], sky, sun=(-0.48, 0.66, 0.58), warm="#FFE4C0", bright=1.12, cool="#B08AD8", dim=0.68, lamps=[((0, 0.55, 1.5), "#FFB050", 0.30), ((1.5, 1.9, 1.5), "#FFC890", 0.7)])
WALL = "#4A1A3E"


def back(o, d):
    b = (-1.6 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    glow = np.exp(-(x / 1.6) ** 2 - ((y - 1.0) / 1.0) ** 2)
    # a painted wall with an arch of small flowers
    c = mix(rgb("#8A2A58"), rgb("#F09A78"), glow * 0.8) * (0.86 + 0.22 * rough(x * 2, y * 2))[:, None]
    u, v = np.modf(np.abs(x + 9) / 0.30)[0] - 0.5, np.modf(np.abs(y + 9 + 0.15 * (np.floor(np.abs(x + 9) / 0.30) % 2)) / 0.30)[0] - 0.5
    r, a = np.hypot(u, v), np.arctan2(v, u)
    c = np.where((r < 0.20 * (0.62 + 0.38 * np.abs(np.cos(a * 2.5))))[:, None], c * 1.28, c)
    # strings of marigold that hang on the wall
    k = np.round(x / 0.52)
    f = x - k * 0.52
    low = 0.55 + 0.35 * np.abs(np.sin(k * 1.7)) + 0.10 * np.abs(k)
    bead = np.hypot(f, (np.modf(np.abs(y + 9) / 0.115)[0] - 0.5) * 0.115)
    col = np.where((np.floor(np.abs(y + 9) / 0.115) % 4 == 0)[:, None], rgb("#FFF4E0"), np.where((k % 2 == 0)[:, None], rgb("#FF9A20"), rgb("#FFC428")))
    on = (bead < 0.056) & (y > low)
    c = np.where(on[:, None], col * (0.55 + 0.6 * glow + 0.3 * (f < 0.01))[:, None], c)
    return mix(c, np.broadcast_to(rgb(WALL), c.shape), step(1.95, 2.55, y)), np.ones(len(x), bool)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 34, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = Sheet([(pic, mask)], 88, keep=(WALL,))
rows = sheet.rows(pic, mask)
rows[0] = SIGNS[len(sheet.pal) - 1] * W
layers = shot.cut(sheet, rows, 0.4)

fx, fy = shot.spot(0, 0.24, 1.50)
fire = burning(shot.at, (round(fx, 1), round(fy, 1)), shot.cell * 0.8, 1.0, 0.0, 0.7, 1.0)
fallen = []
for i in range(16):
    a, t = float(chance(i, 3.0)), (12, 24)[i % 2]
    fallen.append(pixels(["xx.", ".xx"] if i % 2 else [".x", "xx"], {"x": ("#FFB02A", "#FF7A4A", "#FFE07A", "#FF9AB8")[i % 4]}, shot.cell, 0.75, shot.at, (round(-125 + 250 * float(chance(i, 6.0)), 1), -240), moves=[move("y", t, 0, 380, phase=i / 16, ease="line"), move("x", 6, -10, 10, -10, phase=a), move("turn", 6, 0, 360, ease="line"), move("alpha", t, (0, 0), (0.12, 1), (0.8, 1), (1, 0), phase=i / 16)]))
shine = []
for i, (a, b, c) in enumerate(((0, BY - 0.24, 0.36), (-0.27, BY - 0.02, 0.3), (0.30, BY - 0.40, 0.3), (0.68, 1.17, 0.25), (-0.66, 1.17, 0.25), (0, 1.62, -0.2))):
    x, y = shot.spot(a, b, c)
    shine.append(pixels(["..x..", "..x..", "xxwxx", "..x..", "..x.."], {"x": "#FFE8B0", "w": "#FFFFFF"}, shot.cell, 0.7, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", 6, (0, 0), (0.10, 1), (0.22, 0), (1, 0), phase=i * 0.29 % 1)]))
write(__file__, [path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.4, shot.at), *layers, *halo(shot.at, [(fx, fy - 12, 75)], "#FFB85A", 0.34, every=3, depth=0.5, levels=4), *fire, *fallen, *shine, shot.under("#B8285A")], [WALL, WALL], [0, 1], L, still=3)
