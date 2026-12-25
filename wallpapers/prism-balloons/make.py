"""Writes live.json: three balloons shaped like the stone, over a sea of clouds at sunrise. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from prism import *

L = 24
GLASS, BASKET, ROPE, RIM = range(4)
AT = (0.5, 0.60)
sky = fade([(0, "#FFD0A8"), (0.2, "#F0A0B8"), (0.6, "#8088D0"), (1, "#4460B0")])


def balloon(yaw, dark):
    stone = Stone((0, 0, 0), 3.0, yaw, 8, 0.36)
    def parts(x, y, z):
        yield stone.dist(x, y, z), GLASS
        b = np.maximum(np.abs(x), np.abs(z))
        yield np.maximum(np.maximum(b - 0.27 - (y + 2.35) * 0.10, np.abs(y + 2.35) - 0.21), -np.maximum(b - 0.21, -(y + 2.42))) * 0.9, BASKET
        yield np.maximum(np.abs(b - 0.30) - 0.035, np.abs(y + 2.14) - 0.04), RIM
        d = None
        for a in (-1, 1):
            for c in (-1, 1):
                e = stick(x, y, z, (0.28 * a, -2.14, 0.28 * c), (0.66 * a + 0.10, -0.80, 0.24 * c), 0.022)
                d = e if d is None else np.minimum(d, e)
        yield d, ROPE
        yield np.minimum(tube(np.hypot(x, z), y + 1.72, 0.09, 0.10, 0.02), stick(np.abs(x), y, z, (0.28, -2.14, 0), (0.05, -1.78, 0), 0.02)), RIM
    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#FFFFFF", "#B87A44", "#5A4038", "#7A4A30")])[m].copy()
        weave = (np.floor((x + z) / 0.075) + np.floor(y / 0.06)) % 2
        base = np.where((m == BASKET)[:, None], base * (0.65 + 0.5 * weave)[:, None], base)
        u, v, w = stone.local(x, y, z)
        look = stone.look(p, n, 1.08, dark=dark)
        # seams, like on every balloon
        k = share(u, v) * 8
        seam = (np.abs(np.modf(np.clip(k, 0, 7.999))[0] - 0.5) > 0.455) & (np.hypot(u - APEX[0], v - APEX[1]) > 0.28) & (tri(u, v) < -0.05)
        look = np.where(seam[:, None], look * 0.80, look)
        return dict(base=base, emit=np.where((m == GLASS)[:, None], look, 0))
    return Scene(parts, surface, [((-1.9, -2.6, -0.9), (1.9, 1.9, 0.9))], sky, sun=(0.7, 0.35, 0.5), warm="#FFD0A0", bright=1.2, cool="#9088D0", dim=0.8, airy=(GLASS,))


pics = []
for size, yaw, dark in ((124, 10, "#D8B8D0"), (60, -14, "#D8B8D0"), (40, 16, "#D8B8D0")):
    s = size / 3.2
    w, h, up = int(s * 3.7), int(s * 4.5), int(s * 1.85)
    b = balloon(yaw, dark)
    set_ = []
    for v in ((0, 15, -15) if size > 100 else (0,)):
        SWING[0] = v
        set_.append(b.picture(w, h, (0, -0.8, 14), (0, -0.0, 0), s, (0.5, up / h)))
    SWING[0] = 0.0
    pics.append(set_)
sheet = Sheet([(p[0][0], p[0][1] > 0.5) for p in pics] + [(pics[0][0][0], pics[0][0][1] > 0.5)] * 2, 80, keep=("#FFFFFF",))
flying = []
for (set_, (x, y), bob, every, depth, drift) in zip(pics, ((-30, -36), (112, -106), (-122, -150)), (7, 5, 4), (12, 8, 24), (0.7, 0.45, 0.35), (5, 7, 9)):
    moves = [move("y", every, -bob, bob, -bob), move("x", 24, -drift, drift, -drift, phase=x * 0.013 % 1), move("turn", every * 2 if every < 24 else 24, -1.5, 1.5, -1.5)]
    p, a, _ = set_[0]
    make_ = lambda p, on, extra=(): dict(pixels(sheet.rows(p, on, 0.03), sheet.ink, 5 / 3, depth, AT, (x, y)), moves=[*moves, *extra])
    flying.append(make_(p, a > 0.5))
    for k, (q, b, _) in enumerate(set_[1:]):
        on = (np.abs(q - p).max(-1) > 0.07) & (a > 0.5)
        flying.append(make_(q, on, [move("alpha", 12, *((0, 1, 0, 0, 0) if k == 0 else (0, 0, 0, 1, 0)))]))

# ---- far below: mountains that stand out of a sea of clouds
shot = Shot((0.5, 0.80), (0, 0, 10), 0, 30, 100, 118)
W, H = 486, 218
x, y = np.meshgrid(np.arange(W) + 0.5 - W / 2, 100 - np.arange(H) - 0.5)
X, Y = x.ravel(), y.ravel()
c, on = np.zeros((W * H, 3), F), np.zeros(W * H, bool)
for top, high, wide, seed, light, dim, rock, mist in ((78, 62, 95, 3.0, "#F8D0C8", "#A88CC0", "#9080B8", "#E8B0C0"), (52, 58, 70, 8.0, "#FFE4D0", "#8070B4", "#6A60A4", "#D8A0C0")):
    a, b = mountains(X / 3 + 160, Y / 3 + 10, top / 3 + 10, high / 3, wide / 3, seed, light, dim, rock, mist, 0.42)
    c[b], on[b] = a[b], True


def bank(X, Y, line, seed, size):
    """One row of clouds: round heads that catch the light from the right."""
    best, col = np.full(len(X), -9.0), np.zeros((len(X), 3))
    puff = 1.5 * (rough(X / size * 4.5, Y / size * 4.5, seed, 3) - 0.5)
    for i in range(int(560 / size)):
        for j in range(3):
            a = -280 + (i + chance(i, j, seed)) * size
            r = size * (0.55 + 0.75 * chance(i, j, seed + 1)) * (1 - 0.18 * j)
            b = line - j * size * 0.55 + size * 0.35 * chance(i, j, seed + 2)
            q = 1 - ((X - a) ** 2 + ((Y - b) * 1.25) ** 2) / (r * r) * (1 + puff)
            h = np.sqrt(np.clip(q, 0, 1)) * r + j * size * 0.5
            hit = (q > 0) & (h > best)
            nx, ny = (X - a) / r, (Y - b) / r
            l = np.clip(0.42 + 0.42 * nx + 0.55 * ny + 0.65 * (rough(X / size * 5, Y / size * 5, seed) - 0.5), 0, 1)
            best, col = np.where(hit, h, best), np.where(hit[:, None], l[:, None], col)
    return col[:, 0], best > -9


for line, seed, size, hi, lo in ((14, 1.0, 34, "#FFDCC8", "#C890BC"), (-22, 2.0, 46, "#FFE8D4", "#B884BC"), (-68, 3.0, 60, "#FFF2E4", "#A47CBC")):
    l, b = bank(X, Y, line, seed, size)
    b |= Y < line - size * 0.9
    c[b], on[b] = mix(rgb(lo), rgb(hi), np.where(l > 0, l, 0.25))[b], True
land, mask = np.clip(c, 0, 1).reshape(H, W, 3) ** (1 / 2.2), on.reshape(H, W)
ls = Sheet([(land, mask)], 60)
rows = ls.rows(land, mask, 0.04)
ground = ls.cut(rows, 5 / 3, 0.2, (0.5, 0.80), (0, 0), (0.5, 100 / H))
wisps = []
for i, (y0, wide, a, p) in enumerate(((-62, 60, 0.35, 0), (18, 80, 0.4, 0.45), (70, 90, 0.4, 0.7))):
    xx, yy = np.meshgrid(np.arange(wide) - wide / 2 + 0.5, np.arange(12) - 6 + 0.5)
    v = np.exp(-(xx / wide * 3.4) ** 2 - (yy / (2.4 + 1.6 * np.sin(xx * 0.3 + i))) ** 2)
    wisps.append(pixels(["".join("x" if q else "." for q in r) for r in v + np.tile(BAYER, (3, wide // 4 + 1))[:, :wide] * 0.9 > 0.42], {"x": "#FFF4EA"}, 5 / 3, 0.75, (0.5, 0.80), (0, y0), alpha=a, moves=[move("x", 24, -300, 300, phase=p, ease="line"), move("alpha", 24, 0, 1, 1, 0, phase=p)]))
write(__file__, [*halo(AT, [(190, 30, 260)], "#FFF0C8", 0.45, every=12, depth=0.05), *ground, *flying[::-1][:2][::-1], *flying[:-2], *wisps, *glints(AT, [(-78, -80, 4), (30, -20, 3), (108, -140, 3)], 5 / 3), path(rect(-2000, 118 * 5 / 3 - 2, 4000, 2500), "#C090C0", 0.2, (0.5, 0.80))], ["#3C58AC", "#7484CC", "#E8A0B8", "#FFD0A8"], [0, 0.32, 0.56, 0.70], L, still=1)
