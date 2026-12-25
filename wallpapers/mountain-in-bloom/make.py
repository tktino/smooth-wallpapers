"""Writes live.json: Shavuot: the story tells that the desert mountain burst into flower; cloud and light on its top, sheep at its foot. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.745), (0, 2.0, 18), 0, 33, 200, 155)
EARTH, WOOL, FACE, STEM, BLOOM, TREE = range(6)
SHEEP = [(-1.35, 3.6, 25, 1.0), (0.55, 2.2, 160, 0.95), (2.0, 4.0, 200, 1.0), (-3.2, 1.6, 10, 0.95), (4.4, 2.6, 170, 1.0), (-0.35, 4.7, 40, 0.62)]
INK = ["#E8407A", "#FFC83A", "#FFFFFF", "#8A5AE0", "#F0704A", "#4A8AE8"]
FLOWERS = []
for i in range(34):
    a, b = -7.4 + 14.8 * ((i * 0.618) % 1), 5.6 + 3.6 * float(chance(i, 2.0))
    FLOWERS.append((a, b, 0.32 + 0.30 * float(chance(i, 4.0)), i % 6))


def lie(x, z):
    """The meadow, and behind it the mountain with its ridges."""
    r = np.hypot((x - 0.3) * 0.92, (z + 15) * 0.85)
    a = np.arctan2(z + 15, x)
    ridge = np.abs(rough(np.cos(a) * 2.2 + 3, np.sin(a) * 2.2 + r * 0.10, 4.0, 4) - 0.5) * 2
    k = np.clip(1 - r / 8.6, 0, 1)
    peak = 7.0 * k ** 1.25 - 1.5 * ridge * np.clip(k * 3, 0, 1) * (1 - k * 0.5) + 0.55 * (rough(x * 1.6, z * 1.6, 6.0, 4) - 0.5) * np.clip(k * 4, 0, 1)
    side = 2.6 * np.exp(-((x + 8.5) / 3.6) ** 2 - ((z + 17) / 4) ** 2) + 3.0 * np.exp(-((x - 9.5) / 4) ** 2 - ((z + 18) / 4) ** 2)
    return np.maximum(peak, 0) + side + 0.16 * rough(x * 0.5, z * 0.5, 1.0)


def parts(x, y, z):
    yield (y - lie(x, z)) * 0.42, EARTH
    w, f = None, None
    for i, (a, b, turn, s) in enumerate(SHEEP):
        g = float(lie(np.array([a]), np.array([b]))[0])
        X, Z = spin((x - a) / s, (z - b) / s, turn)
        Y = (y - g) / s
        body = ball(X, Y - 0.52, Z, 0.46, 0.33, 0.31) - 0.075 * np.sin(X * 22) * np.sin(Y * 22) * np.sin(Z * 22) - 0.02
        body = np.minimum(body, ball(X - 0.47, Y - 0.80, Z, 0.13, 0.09, 0.13) - 0.02)
        w = body * s * 0.7 if w is None else np.minimum(w, body * s * 0.7)
        h = np.minimum(stick(X, Y, Z, (0.46, 0.72, 0), (0.68, 0.56, 0), 0.115, 0.075), np.minimum(ball(X - 0.47, Y - 0.71, np.abs(Z) - 0.16, 0.05, 0.035, 0.09), stick(np.abs(X) , Y, np.abs(Z), (0.26, 0.40, 0.15), (0.27, 0.0, 0.15), 0.052, 0.042)))
        f = h * s if f is None else np.minimum(f, h * s)
    yield w, WOOL
    yield f, FACE
    v, e = None, None
    for i, (a, b, h, k) in enumerate(FLOWERS):
        g = float(lie(np.array([a]), np.array([b]))[0])
        q = stick(x, y, z, (a, g - 0.05, b), (a, g + h, b), 0.018, 0.013)
        for j in (0, 1):
            q = np.minimum(q, stick(x, y, z, (a, g + 0.05, b), (a + (-1) ** j * 0.15, g + h * 0.55, b + 0.03), 0.026, 0.006))
        v = q if v is None else np.minimum(v, q)
        X, Y, Z = x - a, y - g - h, z - b
        Y, Z = spin(Y, Z, 52)
        r, t = np.hypot(X, Z), np.arctan2(Z, X)
        q = np.maximum(np.abs(Y - 0.5 * r * r) - 0.014, r - 0.155 * (0.72 + 0.28 * np.abs(np.cos(t * (2.5 if k % 2 else 3))))) * 0.7
        q = np.minimum(q, ball(X, Y - 0.01, Z, 0.045, 0.035, 0.045))
        e = q if e is None else np.minimum(e, q)
    yield v, STEM
    yield e, BLOOM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8AAA54", "#FBF4E8", "#4A3A38", "#5E9040", "#FFFFFF", "#5A8A48")])[m].copy()
    e = m == EARTH
    high = step(-6.0, -8.0, z) * step(0.2, 0.7, y)
    rock = mix(rgb("#B87C5C"), rgb("#E0AC80"), rough(x * 0.9, y * 2.6, z * 0.9, 4)) * (0.80 + 0.3 * rough(x * 4, y * 4, z * 4))[:, None]
    green = mix(rgb("#7EA64C"), rgb("#B4C468"), rough(x * 0.7, z * 0.7, 3.0)) * (0.74 + 0.45 * chance(np.floor(x * 22), np.floor(z * 10)))[:, None]
    patch = step(0.44, 0.54, rough(x * 1.2, y * 1.2, z * 1.2 + 4, 4) + 0.10 * (1 - np.clip(y / 6, 0, 1)))
    slope = mix(rock, rgb("#6E9A4C") * (0.8 + 0.4 * chance(np.floor(x * 9), np.floor(y * 9)))[:, None], patch * 0.85)
    ground = mix(green, slope, high)
    # flowers in drifts of one color, dense where the green is
    i, j = np.floor(x * np.where(high > 0.5, 11, 15)), np.where(high > 0.5, np.floor(y * 11), np.floor(z * 8))
    drift = (rough(x * 0.55, np.where(high > 0.5, y, z) * 0.38, 9.0, 2) * 11).astype(int)
    hue = np.where(chance(i, j, 3.0) < 0.92, drift, (chance(i, j, 4.0) * 6).astype(int)) % 6
    much = np.where(high > 0.5, 0.03 + 0.46 * patch * step(0.42, 0.56, rough(x * 1.7, y * 1.7, 3.0, 3)), 0.055)
    pal = np.stack([rgb(c) for c in INK])
    ground = np.where((chance(i, j, 5.0) < much)[:, None], pal[hue], ground)
    base = np.where(e[:, None], ground, base)
    for a, b, h, k in FLOWERS:
        q = np.hypot(x - a, z - b)
        on = (m == BLOOM) & (q < 0.2)
        core = np.hypot(x - a, (y - float(lie(np.array([a]), np.array([b]))[0]) - h)) < 0.048
        base = np.where(on[:, None], np.where(core[:, None], rgb("#FFD040" if k != 1 else "#A8501E"), rgb(INK[k])), base)
    return dict(base=base, thin=(m == BLOOM) * 0.55 + (m == WOOL) * 0.3)


sky = fade([(0, "#FFF0CC"), (0.14, "#F4DCD8"), (0.36, "#A4CCEC"), (1, "#4E94D0")])
scene = Scene(parts, surface, [((-24, -0.1, -26), (24, 7.2, 15)), ((-8, 0, 0.8), (8, 1.4, 9.4))], sky, sun=(-0.55, 0.56, 0.42), warm="#FFE2B0", bright=1.35, cool="#94A8E8", dim=0.62, steps=170)


def back(o, d):
    x, y, ok = far_away(d)
    return layer([(rgb("#D8B4B0"), ok & (y < 7 + 6 * rough(x * 0.05, 3.0))), (rgb("#C89C94"), ok & (y < 4 + 5 * rough(x * 0.07, 7.0)))])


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

tx, ty = shot.spot(0.3, 6.1, -15)
# ---- a cloud that rests on the top and slowly turns over itself, with light in it
W_, H_ = 128, 46
xx, yy = np.meshgrid(np.arange(W_), np.arange(H_))
U, V_ = (xx - W_ / 2) / (W_ / 2), (yy - H_ * 0.52) / (H_ * 0.48)
puffs = []
for c in range(3):
    v = rough(U * 3.2 + c * 7, V_ * 1.7 + c * 3, 2.0 + c, 5) + 0.34 - 0.95 * (U * U + V_ * V_ * 1.0)
    v = v + (np.tile(BAYER, (H_ // 4 + 1, W_ // 4 + 1))[:H_, :W_] - 0.5) * 0.10
    shade = rough(U * 3.2 + c * 7, (V_ + 0.22) * 1.7 + c * 3, 2.0 + c, 5) - rough(U * 3.2 + c * 7, V_ * 1.7 + c * 3, 2.0 + c, 5) + (np.tile(BAYER, (H_ // 4 + 1, W_ // 4 + 1))[:H_, :W_] - 0.5) * 0.06
    rows_ = ["".join("." if a < 0.52 else "s" if b > 0.03 else "m" if b > -0.02 else "l" for a, b in zip(r, q)) for r, q in zip(v, shade)]
    puffs.append(pixels(rows_, {"s": "#E4B8B4", "m": "#FBE0C8", "l": "#FFF8E8"}, shot.cell, 0.42, shot.at, (round(tx, 1), round(ty - 2, 1)), alpha=0.92, moves=[move("alpha", 24, (0, 1), (1 / 3, 0.25), (2 / 3, 0.25), (1, 1), phase=c / 3), move("x", 24, -7, 7, -7, phase=c / 3)]))
rays = [path(poly([(tx - 2, ty), (tx + 2, ty), (tx + 420 * math.sin(a + 0.09), ty - 420 * math.cos(a + 0.09)), (tx + 420 * math.sin(a - 0.09), ty - 420 * math.cos(a - 0.09))]), "#FFF4CC", 0.1, shot.at, alpha=0.10, moves=[move("alpha", 12, 1, 0.35, 1, phase=i * 0.31 % 1)]) for i, a in enumerate((-1.25, -0.8, -0.35, 0.1, 0.55, 1.0, 1.42))]
write(__file__, [*rays, *layers, *halo(shot.at, [(tx, ty - 8, 120)], "#FFF4CC", 0.45, every=12, depth=0.41), *puffs, *blow(12, ("#FF9ABA", "#FFD860", "#FFFFFF", "#B89AF0"), -140, 90), shot.under("#7EA04C")], ["#4688C8", "#94C2E8", "#E8D8DC", "#FFF0CC"], [0, 0.34, 0.56, 0.68], L, still=3)
