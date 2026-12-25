"""Writes live.json: Vaisakhi: a big two-headed drum with its sticks and marigolds on an embroidered cloth, in the ripe wheat. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.755), (0, 1.75, 10), 0, 60, 190, 135)
EARTH, BALE, CLOTH, DRUM, SKIN, ROPE, STICK, GOLD, STRAW, EAR, STRAP = range(11)
DY, DZ = 1.32, 1.2


def rows(x, y, z, k):
    """One row of wheat: thin stalks and full ears that nod; each stalk stands and leans its own way."""
    zr, step_, high = WHEAT[k]
    i = np.round((x + k * 0.13) / step_)
    best, ear = None, None
    for di in (-1, 0, 1):
        j = i + di
        a = chance(j, k * 3.1 + 1.0)
        b = chance(j, k * 5.3 + 2.0)
        px = j * step_ - k * 0.13 + (a - 0.5) * step_ * 0.7
        h = high * (0.84 + 0.26 * b)
        lean = (a - 0.4) * 0.34
        t = np.clip(y / h, 0, 1)
        zz = zr + (b - 0.5) * 0.34
        q = np.hypot(x - px - lean * t * t, z - zz)
        s = np.maximum(q - 0.012, y - h)
        U, V_ = x - px - lean * 1.18, y - h - 0.12
        U, V_ = spin(U, V_, 0)
        grain = 0.016 * np.sin((y - h) * 70) * np.sign(U + 0.001)
        e = ball(U - 0.4 * lean * V_ + grain * 0.4, V_, z - zz, 0.050, 0.17, 0.045)
        w = np.maximum(np.abs(np.abs(U - 0.4 * lean * V_) - 0.030 - 0.22 * np.clip(V_ - 0.02, 0, 1)) - 0.005, np.maximum(np.abs(z - zz) - 0.008, np.maximum(-V_, V_ - 0.34)))
        e = np.minimum(e, w)
        best = s if best is None else np.minimum(best, s)
        ear = e if ear is None else np.minimum(ear, e)
    return best * 0.8, ear * 0.7


WHEAT = [(-0.9, 0.15, 1.30), (-1.6, 0.17, 1.42), (-2.5, 0.20, 1.52), (-3.7, 0.24, 1.60), (-5.2, 0.30, 1.72)]
SIDE = [(3.3, 0.16, 0.92), (4.1, 0.17, 0.80)]


def parts(x, y, z):
    yield y - 0.06 * rough(x * 2, z * 2, 2.0), EARTH
    b = box(x, y - 0.36, z - DZ, 1.18, 0.36, 0.62, 0.08) - 0.05 * (rough(x * 3, y * 22, z * 22, 2) - 0.5)
    yield b * 0.85, BALE
    fold = 0.012 * np.sin(x * 15) * np.clip(0.75 - y, 0, 0.4)
    yield np.maximum(box(x, y - 0.44, z - DZ, 0.86, 0.32, 0.665, 0.09) - fold, -9) * 0.9, CLOTH
    # the drum lies on its side: a wooden barrel, two skins laced together
    X, Y, Z = x, y - DY, z - DZ
    X, Z = spin(X, Z, -13)
    r, t = np.hypot(Y, Z), np.arctan2(Z, Y)
    yield np.maximum(r - 0.555 + 0.30 * X * X, np.abs(X) - 0.74), DRUM
    e = np.maximum(np.abs(r - 0.415) - 0.035, np.abs(np.abs(X) - 0.745) - 0.04)
    e = np.minimum(e, np.maximum(r - 0.40, np.abs(np.abs(X) - 0.755) - 0.012))
    yield e, SKIN
    k = np.abs(np.modf(np.abs(t / 6.28319 * 11 + 22))[0] - 0.5) * 2
    line = np.abs(np.abs(X) / 0.72 - k) * 0.20
    rope = np.maximum(np.hypot(line, r - 0.575 + 0.30 * X * X) - 0.019, np.abs(X) - 0.72)
    ring = np.maximum(np.abs(np.abs(X) - 0.36 ) - 0.03, np.abs(r - 0.56 + 0.30 * X * X) - 0.018)
    yield rope * 0.7, ROPE
    yield ring, GOLD
    # a strap of woven colors, the bent stick and the thin one
    d = None
    prev = None
    for i in range(13):
        g = i / 12
        q = (-0.72 + 1.44 * g, 0.56 + 0.46 * math.sin(g * math.pi) + 0.04, -0.10 - 0.10 * math.sin(g * math.pi))
        if prev:
            e = stick(X, Y, Z, prev, q, 0.042)
            d = e if d is None else np.minimum(d, e)
        prev = q
    yield np.maximum(d, np.abs(Z + 0.15) - 0.09), STRAP
    s1 = np.minimum(stick(x, y, z, (-0.62, 0.80, DZ + 0.62), (0.28, 0.80, DZ + 0.72), 0.030, 0.026), stick(x, y, z, (0.28, 0.80, DZ + 0.72), (0.46, 0.90, DZ + 0.70), 0.028, 0.034))
    s2 = stick(x, y, z, (-0.30, 0.785, DZ + 0.78), (0.72, 0.785, DZ + 0.60), 0.012, 0.010)
    yield np.minimum(s1, s2), STICK
    # marigolds around the drum
    d = None
    for a, sag in ((0.62, 0.16), (0.62, 0.0)):
        t_ = np.clip(X / a, -1, 1)
        yy = -0.10 - sag - 0.30 * (1 - t_ * t_)
        zz = np.sqrt(np.clip(0.60 ** 2 - yy ** 2, 0.02, 1)) + 0.03
        e = np.maximum(np.hypot((Y - yy) / np.sqrt(1 + (0.97 * t_) ** 2), Z - zz) - 0.058 - 0.018 * np.sin(X * 44) * np.sin(Y * 44) - 0.012 * np.sin(Z * 44), np.abs(X) - a)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.6, GOLD + 100
    s, e = None, None
    for k in range(len(WHEAT)):
        a, b = rows(x, y, z, k)
        s, e = (a, b) if s is None else (np.minimum(s, a), np.minimum(e, b))
    for k, (zr, st, hi) in enumerate(SIDE):
        WHEAT.append((zr, st, hi))
        a, b = rows(x, y, z, len(WHEAT) - 1)
        WHEAT.pop()
        cut = 1.72 - 0.20 * k - np.abs(x)                           # only at both sides, so that the drum is free
        s, e = np.minimum(s, np.maximum(a, cut)), np.minimum(e, np.maximum(b, cut))
    yield s, STRAW
    yield e, EAR


def surface(p, n, m):
    x, y, z = p.T
    flower = m == GOLD + 100
    m = np.where(flower, GOLD, m)
    base = np.stack([rgb(c) for c in ("#A87C48", "#E0B45A", "#C82A4A", "#A8482A", "#F6EAD0", "#F8EED8", "#8A5A34", "#F0B840", "#D8B050", "#F0C050", "#2A5AA0")])[m].copy()
    e = m == EARTH
    base = np.where(e[:, None], base * (0.70 + 0.5 * rough(x * 5, z * 5) + 0.15 * chance(np.floor(x * 26), np.floor(z * 16)))[:, None], base)
    straw = e & (chance(np.floor(x * 9 + z * 5), np.floor(z * 26 - x * 6)) < 0.18)
    base = np.where(straw[:, None], rgb("#E8C46A"), base)
    b = m == BALE
    base = np.where(b[:, None], np.stack([rgb("#F0C868"), rgb("#C8943E"), rgb("#E0B050")])[(chance(np.floor(x * 5 + y * 9), np.floor(y * 40), np.floor(z * 40)) * 3).astype(int) % 3], base)
    # phulkari: bright silk flowers in rows
    c = m == CLOTH
    s_ = np.where(n[:, 1] > 0.6, z, y)
    u, v = np.modf(np.abs(x + 9) / 0.215)[0] - 0.5, np.modf(np.abs(s_ + 9) / 0.215)[0] - 0.5
    q = np.abs(u) + np.abs(v)
    i = (np.floor(np.abs(x + 9) / 0.215) + np.floor(np.abs(s_ + 9) / 0.215)).astype(int)
    pal = np.stack([rgb("#FFC030"), rgb("#FF8A2A"), rgb("#FFF0D0"), rgb("#3AB08A")])
    col = np.where((q < 0.14)[:, None], rgb("#C82A4A"), pal[i % 4])
    on = (q < 0.42) & ((np.abs(u) > 0.03) & (np.abs(v) > 0.03))
    hem = (n[:, 1] < 0.6) & (np.abs(y - 0.16) < 0.03)
    base = np.where(c[:, None], np.where((on | hem)[:, None], col, base), base)
    d = m == DRUM
    base = np.where(d[:, None], base * (0.62 + 0.75 * rough(x * 1.8, y * 13, z * 13, 3))[:, None], base)
    X, Z = spin(x, z - DZ, -13)
    r = np.hypot(y - DY, Z)
    k = m == SKIN
    base = np.where((k & (r < 0.17))[:, None], rgb("#4A3024"), np.where((k & (np.abs(r - 0.19) < 0.012))[:, None], rgb("#C8A070"), base))
    s = m == STRAP
    base = np.where(s[:, None], np.stack([rgb("#D8303A"), rgb("#FFC838"), rgb("#2A8A5A"), rgb("#FFF0D8")])[np.floor(np.abs(X + 9) * 11).astype(int) % 4], base)
    base = np.where(flower[:, None], np.where((np.modf(np.abs(X * 4.5 + 40))[0] < 0.5)[:, None], rgb("#FF8E1E"), rgb("#FFC828")) * (0.75 + 0.45 * rough(x * 30, y * 30, z * 30, 2))[:, None], base)
    w = m == EAR
    base = np.where(w[:, None], base * (0.72 + 0.5 * chance(np.floor(x * 34), np.floor(y * 20), np.floor(z * 5)))[:, None], base)
    g = m == STRAW
    base = np.where(g[:, None], mix(rgb("#9A7A34"), rgb("#E8C464"), np.clip(y / 1.2, 0, 1)), base)
    return dict(base=base, metal=((m == GOLD) & ~flower) * 0.8, gloss=d * 0.55, thin=(w | g) * 0.6)


sky = fade([(0, "#FFECB4"), (0.14, "#FFDC9A"), (0.36, "#B8DCE4"), (1, "#4A9ED4")])
scene = Scene(parts, surface, [((-12, -0.02, -6), (12, 0.10, 7)), ((-1.35, 0, 0.3), (1.35, 2.45, 2.25)), ((-10, 0, -5.6), (10, 2.35, -0.6)), ((-6, 0, 2.95), (6, 1.55, 4.45))], sky, sun=(-0.45, 0.50, 0.55), warm="#FFDCA0", bright=1.35, cool="#A0B4E0", dim=0.70, steps=130)


def back(o, d):
    x, y, ok = far_away(d)
    field = ok & (y < 0.6 + 0.35 * rough(x * 0.6, 1.0))
    trees = ok & (y < 1.4 + 1.9 * rough(x * 0.22, 3.0) + 1.0 * rough(x * 0.9, 6.0))
    far = ok & (y < 3.0 + 2.0 * rough(x * 0.09, 8.0))
    hut = ok & (np.abs(x - 5.4) < 1.15) & (y < 2.0) | ok & (np.abs(x - 5.4) < 1.35) & (np.abs(y - 2.05) < 0.12)
    door = ok & (np.abs(x - 5.2) < 0.28) & (y < 1.5)
    return layer([(rgb("#B4C8B8"), far), (rgb("#6E8E58") * (0.72 + 0.6 * rough(x * 1.4, y * 1.4))[:, None], trees), (rgb("#E8A07A"), hut), (rgb("#6A4038"), door), (rgb("#E8BC58") * (0.8 + 0.35 * chance(np.floor(x * 5), np.floor(y * 9)))[:, None], field)])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)

def blow(n_, colors, top, low, way=1, seed=2.0, fall_=0):
    """Small petals that the wind carries across; each comes back after the loop."""
    out = []
    for i in range(n_):
        a = float(chance(i, seed))
        t = (12, 24, 24)[i % 3]
        out.append(pixels(["xx.", ".xx"] if i % 2 else [".x", "xx"], {"x": colors[i % len(colors)]}, shot.cell, 0.7, shot.at, (0, round(top + (low - top) * a, 1)), moves=[move("x", t, -235 * way, 235 * way, phase=i / n_, ease="line"), move("y", t, 0, fall_, phase=i / n_, ease="line"), move("y", 6, 0, -9, 0, phase=a), move("turn", 6, 0, 360, ease="line")]))
    return out

chaff = blow(18, ("#FFE08A", "#F0C050", "#FFF4C8"), -200, 60, seed=4.0, fall_=20)
bird = [["..x.....x..", "...x...x...", "....xxx....", ".....x....."], ["...........", ".xx.....xx.", "...xxxxx...", ".....x....."], ["...........", "....xxx....", "..xxxxxxx..", ".x...x...x."], ["...........", ".xx.....xx.", "...xxxxx...", ".....x....."]]
birds = [l for p, y in ((0, -290), (0.03, -302), (0.55, -270)) for l in frames(bird, {"x": "#6A7A94"}, 1.2, 0.8, 0.3, shot.at, (0, y), moves=[move("x", 24, 240, -240, phase=p, ease="line"), move("y", 12, 0, -10, 0, phase=p)])]
write(__file__, [*halo(shot.at, [(-85, -215, 160)], "#FFF8DC", 0.6, every=12, depth=0.1), *birds, *layers, *chaff, shot.under("#9A7444")], ["#4496D0", "#8CC4DC", "#E4E0C0", "#FFECB4"], [0, 0.36, 0.58, 0.70], L, still=3)
