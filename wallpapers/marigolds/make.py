"""Writes live.json: Day of the Dead: a home altar with a sugar skull, marigolds, candles, sweet bread, a cup, and paper flags that move above it. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.75), (0, 3.2, 11), 0.2, 48, 190, 112)
CLOTH, SKULL, FLOWER, WAX, BREAD, CUP, LEAF, HOLE, PLATE, GEM, WALLB = range(11)
r = np.random.RandomState(5)
MG = []
for i in range(150):                                             # a wide wreath on the steps, a crown on the skull
    t = i * 0.618 % 1
    u = -3.4 + 6.8 * t
    w = 0.35 + 1.75 * ((i * i * 0.382 + 0.1) % 1)
    if abs(u) < 0.95 and w > 0.55 or abs(u - 1.62) < 0.62 and 0.9 < w < 2.2 or abs(u + 1.62) < 0.55 and 0.9 < w < 2.2:
        continue
    MG.append((u, 0.14 + 0.62 * max(0, 1 - w / 1.1) + 0.05 * r.rand(), w, 0.215 + 0.05 * r.rand()))
for i in range(13):
    a = math.radians(-6 + 192 * i / 12)
    MG.append((0.70 * math.cos(a), 1.48 + 0.36 * math.sin(a), 0.72, 0.20 + 0.05 * math.sin(a)))
MG = np.array(MG, F)
CAND = [(-1.30, 0.62, 0.95, "#F06A9A"), (-1.68, 0.55, 0.70, "#F4E8D0"), (1.32, 0.60, 1.05, "#8A5CD8"), (1.72, 0.55, 0.75, "#F4E8D0"), (-2.15, 0.75, 0.85, "#F8B030"), (2.18, 0.75, 0.90, "#3AB0A8")]


def nearest(x, y, z):
    return ((x[:, None] - MG[:, 0]) ** 2 + (y[:, None] - MG[:, 1]) ** 2 + (z[:, None] - MG[:, 2]) ** 2).argmin(1)


def skull_(x, y, z):
    X, Y, Z = x, y - 0.95, z - 0.95
    d = melt(ball(X, Y - 0.12, Z + 0.05, 0.66, 0.60, 0.64), box(X, Y + 0.50, Z - 0.12, 0.27, 0.24, 0.26, 0.14), 0.22)
    d = melt(d, ball(np.abs(X) - 0.38, Y + 0.26, Z - 0.30, 0.20, 0.13, 0.20), 0.10)
    eye = ball(np.abs(X) - 0.245, Y - 0.02, Z - 0.60, 0.195, 0.205, 0.20)
    nose = np.maximum(np.hypot((np.abs(X) - 0.045) * 1.3, Y + 0.26 + 0.35 * np.abs(X)) - 0.075, 0.3 - Z)
    d = np.maximum(d, -np.minimum(eye, nose))
    teeth = np.maximum(np.maximum(np.abs(Y + 0.53) - 0.012, np.abs(X) - 0.25), 0.2 - Z)
    slit = np.maximum(np.maximum(np.abs(np.modf(np.abs(X * 9 + 20.5))[0] - 0.5) / 9 - 0.007, np.abs(Y + 0.53) - 0.10), 0.2 - Z)
    return np.maximum(d, -np.minimum(teeth, slit)), eye


def parts(x, y, z):
    yield np.minimum(box(x, y + 0.10, z - 0.9, 4.4, 0.10, 1.9, 0.04), np.maximum(np.abs(z - 2.80 - 0.03 * np.sin(x * 7)) - 0.03, np.maximum(np.abs(x) - 4.4, np.abs(y + 0.75) - 0.75))), CLOTH
    d, eye = skull_(x, y, z)
    yield d, SKULL
    yield np.maximum(ball(np.abs(x) - 0.245, y - 0.97, z - 1.43, 0.10), -9.0), GEM
    f = np.full(x.shape, 9.0, F)
    i = nearest(x, y, z)
    q = MG[i]
    X, Y, Z = x - q[:, 0], y - q[:, 1], z - q[:, 2]
    R_ = np.sqrt(X * X + (Y * 1.12) ** 2 + Z * Z)
    a, b = np.arctan2(Y, X), np.arctan2(np.hypot(X, Y), Z + 0.3 * Y)
    ruff = (0.35 + 0.65 * np.abs(np.sin(a * 4.5 + np.floor(b * 3.6) * 0.9))) * np.modf(np.abs(b * 3.6))[0] ** 0.8
    yield (R_ - q[:, 3] * (0.80 + 0.20 * ruff)) * 0.7, FLOWER
    yield np.min([candle(x, y, z, (u, 0.0, w), h, 0.115) for u, w, h, _ in CAND], 0), WAX
    # bread with crossed bones of dough and sugar, on a plate; a cup of chocolate
    X, Z = x - 1.62, z - 1.65
    rr = np.hypot(X, Z)
    yield np.maximum(np.abs(y - 0.05 - 0.12 * np.clip(rr - 0.4, 0, 1)) - 0.02, rr - 0.62), PLATE
    b = ball(X, y - 0.10, Z, 0.50, 0.34, 0.50)
    for t in (45, 135):
        A, B = spin(X, Z, t)
        h_ = 0.10 + 0.34 * np.sqrt(np.clip(1 - (A / 0.50) ** 2, 0, 1))
        b = np.minimum(b, np.maximum(np.hypot(B, y - h_) - 0.055 - 0.028 * np.cos(np.abs(A) * 17), np.abs(A) - 0.47) * 0.8)
    b = np.minimum(b, ball(X, y - 0.47, Z, 0.095))
    yield b, BREAD
    rr = np.hypot(x + 1.62, z - 1.65)
    c = np.maximum(np.abs(rr - np.interp(y, [0.0, 0.06, 0.20, 0.52], [0.19, 0.23, 0.29, 0.31])) - 0.028, np.abs(y - 0.26) - 0.26) * 0.8
    c = np.minimum(c, np.maximum(np.abs(np.hypot(x + 1.62 + 0.36, y - 0.28) - 0.13) - 0.032, np.abs(z - 1.65) - 0.035))
    yield c, CUP
    yield np.maximum(rr - 0.29, np.abs(y - 0.43) - 0.012), HOLE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A2A7A", "#FBF6EC", "#F88A14", "#F4E8D0", "#D8924A", "#3A8AA8", "#4A8A3A", "#5A2E1E", "#F4F0E8", "#E8407A", "#FFFFFF")])[m].copy()
    c = m == CLOTH
    s = np.where(z > 2.7, y, z - 2.8)
    b1 = c & (np.abs(s + 0.32) < 0.18)
    a, b = np.modf(np.abs(x / 0.40 + 40))[0] - 0.5, (s + 0.32) / 0.36
    fl = b1 & (np.hypot(a, b) < 0.20 + 0.16 * np.abs(np.cos(np.arctan2(b, a) * 3)))
    base = np.where(b1[:, None], rgb("#E8407A"), base)
    base = np.where(fl[:, None], np.where((np.hypot(a, b) < 0.12)[:, None], rgb("#F8D040"), rgb("#FFF4E0")), base)
    base = np.where((c & (np.abs(np.abs(s + 0.32) - 0.20) < 0.018))[:, None], rgb("#F8C030"), base)
    k = m == SKULL
    if k.any():
        X, Y = x[k], y[k] - 0.95
        ax = np.abs(X)
        _, eye = skull_(x[k], y[k], z[k])
        e = np.hypot(ax - 0.245, Y - 0.02)
        t = np.arctan2(Y - 0.02, ax - 0.245)
        front = z[k] > 1.0
        col = np.broadcast_to(rgb("#FBF6EC"), (k.sum(), 3)).copy()
        pet = front & (e > 0.20) & (e < 0.255 + 0.055 * np.abs(np.cos(t * 5)))
        col = np.where(pet[:, None], np.where((np.modf(np.abs(t * 10 / 6.28319 + 20))[0] < 0.5)[:, None], rgb("#E8407A"), rgb("#3AB0C0")), col)
        col = np.where((eye < 0.012)[:, None], rgb("#3A2048"), col)
        # icing on the forehead, chin and cheeks: a flower, dots and curls
        u, v = X, Y - 0.40
        q = np.hypot(u, v)
        col = np.where((front & (q < 0.055 + 0.075 * np.abs(np.cos(np.arctan2(v, u) * 2.5))))[:, None], np.where((q < 0.035)[:, None], rgb("#F8C030"), rgb("#E8407A")), col)
        for dx, dy, cc, s_ in ((0.17, 0.36, "#F88A14", 0.030), (0.27, 0.33, "#38A858", 0.026), (0.0, 0.24, "#38A858", 0.028), (0.0, 0.17, "#F88A14", 0.022), (0.40, -0.20, "#E8407A", 0.036), (0.47, -0.10, "#F8C030", 0.026), (0.32, -0.27, "#3AB0C0", 0.026), (0.0, -0.68, "#8A5CD8", 0.034), (0.09, -0.66, "#F88A14", 0.024), (0.17, -0.63, "#38A858", 0.022)):
            col = np.where((front & (np.hypot(ax - dx, Y - dy) < s_))[:, None], rgb(cc), col)
        cur = np.hypot(ax - 0.44, Y - 0.26)
        ca = np.arctan2(Y - 0.26, ax - 0.44)
        col = np.where((front & (cur < 0.13) & (np.abs(np.modf(np.abs(cur / 0.062 - ca / 6.28319 + 20))[0] - 0.5) < 0.17))[:, None], rgb("#3A8AE0"), col)
        base[k] = col
    f = m == FLOWER
    if f.any():
        i = nearest(x[f], y[f], z[f])
        q = MG[i]
        X, Y, Z = x[f] - q[:, 0], y[f] - q[:, 1], z[f] - q[:, 2]
        b = np.arctan2(np.hypot(X, Y), Z + 0.3 * Y)
        a = np.arctan2(Y, X)
        ruff = (0.35 + 0.65 * np.abs(np.sin(a * 4.5 + np.floor(b * 3.6) * 0.9))) * np.modf(np.abs(b * 3.6))[0] ** 0.8
        kind = chance(i, 3.0)
        col = np.where((kind < 0.42)[:, None], rgb("#F87A10"), np.where((kind < 0.80)[:, None], rgb("#FFA41C"), rgb("#FFC83A")))
        base[f] = col * (0.58 + 0.62 * ruff)[:, None]
    w = m == WAX
    i = np.stack([np.hypot(x - q[0], z - q[1]) for q in CAND], 0).argmin(0)
    top = np.array([q[2] for q in CAND], F)[i]
    base = np.where(w[:, None], np.stack([rgb(q[3]) for q in CAND])[i], base)
    gl = w * np.clip(1 - (top - y) * 2.2, 0, 1)
    b = m == BREAD
    base = np.where(b[:, None], base * (0.72 + 0.45 * rough(x * 5, y * 5, z * 5))[:, None], base)
    base = np.where((b & (chance(np.floor(x * 40), np.floor(y * 40), np.floor(z * 40)) < 0.16) & (n[:, 1] > 0.2))[:, None], rgb("#FFFFFF"), base)
    q = m == CUP
    base = np.where((q & (np.abs(y - 0.28 - 0.045 * np.sign(np.sin(np.arctan2(z - 1.65, x + 1.62) * 9))) < 0.03))[:, None], rgb("#F8D040"), base)
    return dict(base=base, emit=base * (gl * (0.9 if not DAY else 0.2))[:, None], gloss=np.where((m == SKULL) | (m == GEM) | q | (m == PLATE), 0.35, 0.05))


LA = [((-1.6, 1.6, 1.5), "#FFA848", 1.9), ((1.6, 1.7, 1.5), "#FFA848", 1.9), ((0, 1.1, 2.9), "#FFB868", 1.2)]
scene = Scene(parts, surface, [((-4.4, -1.6, -1.05), (4.4, 2.15, 2.9))], fade([(0, "#8A3A7A"), (1, "#3A1A50")]), sun=(-0.40, 0.62, 0.62), warm="#D8A8F0" if not DAY else "#FFF2DC", bright=0.45 if not DAY else 1.1, cool="#8A4AA0", dim=0.62, lamps=LA if not DAY else [])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = []
if not DAY:
    layers += halo(shot.at, [(0, -120, 220)], "#FF9A50", 0.30, every=6, depth=0.1, levels=5)
# paper flags, each cut like lace: a flower, a sun, a bird's wings, diamonds
def flag(k, w=33, h=25):
    rows = []
    for j in range(h):
        s = ""
        for i in range(w):
            u, v = i - w // 2, j - 11
            q, a = math.hypot(u, v), math.atan2(v, u)
            hole = False
            if k % 3 == 0:
                hole = 2.2 < q < 3.6 + 3.6 * abs(math.cos(a * 4)) and abs(math.sin(a * 4)) < 0.86
            elif k % 3 == 1:
                hole = (3.2 < q < 4.6) or (5.6 < q < 8.4 and math.cos(a * 10) > 0.35)
            else:
                hole = abs(abs(u) - 6) + abs(v) < 4 and abs(abs(u) - 6) + abs(v) > 1 or abs(u) + abs(v) < 3
            hole = hole or (j > h - 7 and j < h - 3 and i % 4 == 1) or (j == 2 and i % 3 == 1) or (i in (1, w - 2) and j % 3 == 1)
            edge = j >= h - 2 and (i // 2) % 2 == 0
            s += "." if hole or edge else ("d" if j < 1 else "x")
        rows.append(s)
    return rows
PAP = [("#F0408A", "#A82060"), ("#F8A020", "#B86A10"), ("#38B0A0", "#1E7A70"), ("#8A58D8", "#5A34A0"), ("#F05A3A", "#A83420"), ("#4A9AE8", "#2A66A8")]
kit.OWN.update([c for q in PAP for c in q] + ["#E8D8C0"])
for row, (y0, sag, sh) in enumerate(((-300, 14, 0), (-244, 12, 3))):
    n = 7
    for i in range(n):
        x = (i - 3) * 60 + (30 if row else 0)
        t = (x + 210) / 420
        y = y0 + sag * math.sin(math.pi * min(1, max(0, t)))
        layers.append(hang(flag(i + row), {"x": PAP[(i * 5 + sh) % 6][0], "d": PAP[(i * 5 + sh) % 6][1]}, C, 0.18 + 0.1 * row, shot.at, (x, round(y, 1)), (4, 6, 8)[(i + row) % 3], -4, 5, -4, phase=i * 0.17 + row * 0.3, alpha=1.0))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.35)
for i, (u, w, h, _) in enumerate(CAND):
    a, b = shot.spot(u, h + 0.03, w)
    layers += burning(shot.at, (round(a, 1), round(b, 1)), C, 0.72, phase=i * 0.382 % 1, every=(1, 1.5, 1)[i % 3])
STEAM = ["..xx..", ".xxxx.", "xxxxxx", ".xxxx."]
a, b = shot.spot(-1.62, 0.52, 1.65)
kit.OWN.update(["#FFF0E0", "#FF9A20", "#FFC040"])
for k in range(3):
    layers.append(pixels(STEAM, {"x": "#FFF0E0"}, C, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", 6, 0, -46, phase=k / 3, ease="line"), move("x", 6, 0, 5, -4, 6, phase=k / 3), move("scale", 6, 0.6, 1.7, phase=k / 3), move("alpha", 6, (0, 0), (0.2, 0.40), (1, 0), phase=k / 3)]))
for i in range(16):
    ph, t = i * 0.618 % 1, (12, 8)[i % 2]
    layers.append(pixels(["xx", ".x"] if i % 2 else ["xx"], {"x": ("#FF9A20", "#FFC040")[i % 2]}, C, 0.6, shot.at, (round(-190 + 370 * ((i * i * 0.382 + 0.1) % 1), 1), -190), moves=[move("y", t, 0, 300, phase=ph, ease="line"), move("x", t, 0, 24, 8, 34, phase=ph), move("turn", t, 0, 360, phase=ph, ease="line"), move("alpha", t, (0, 0), (0.12, 1), (0.86, 1), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
wall_ = ["#2A1240", "#46205C", "#7A3470", "#8A3A6A"] if not DAY else ["#7A4E92", "#8E5CA0", "#B87CB0", "#C890B4"]
kit.OWN.update(wall_)
write(__file__, fit([*layers, shot.under(low)]), wall_, [0, 0.35, 0.56, 0.74], L, still=3)
