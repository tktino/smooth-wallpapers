"""Writes live.json: Vesak in Sri Lanka: the white dome of Ruwanwelisaya under the full moon, paper lanterns, lotus lights on the water. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.665), (0, 4, 62), 0, 5.5, 176, 158)
WHITE, WALL, CLOTH, GOLD, TREE, BANK, CORE = range(7)          # metres
SEA = -1.2


def parts(x, y, z):
    r = np.hypot(x, z)
    a, b = np.abs(x), np.abs(z)
    yield box(x, y + 0.2, z, 19.0, 1.4, 19.0, 0.1), WALL         # the platform with its row of elephants
    yield box(x, y - 1.25, z, 19.4, 0.16, 19.4, 0.05), WHITE
    for R, h in ((14.2, 1.7), (13.4, 2.6), (12.7, 3.5)):
        yield tube(r, y - h + 0.5, R, 0.5, 0.12), WHITE
    yield turned(r, y, [(3.4, 12.0), (4.2, 12.2)]), CLOTH
    yield turned(r, y, [(4.1, 11.8), (6.0, 12.1), (8.5, 11.8), (11.0, 10.4), (13.0, 8.2), (14.5, 5.4), (15.2, 3.0), (15.5, 1.0)]), WHITE
    yield box(x, y - 16.6, z, 3.1, 1.6, 3.1, 0.05), WHITE
    yield box(x, y - 18.3, z, 3.45, 0.2, 3.45, 0.05), WHITE
    yield box(x, y - 15.1, z, 3.45, 0.2, 3.45, 0.05), WHITE
    yield turned(r, y, [(18.4, 1.9), (19.8, 1.85), (19.9, 2.1), (20.2, 2.1)]), WHITE
    ringed = 0.09 * np.sin(np.clip(y - 20, 0, 9) * 7)
    yield turned(r, y, [(20.1, 1.75), (24, 1.05), (28, 0.5), (28.6, 0.42)]) - ringed * 0.6, WHITE
    yield turned(r, y, [(28.5, 0.6), (29.0, 0.7), (29.6, 0.35), (31.2, 0.07)]), GOLD
    u, w = a - 16.2, b - 16.2                                    # small stupas at the corners
    s = np.hypot(u, w)
    yield turned(s, y - 1.3, [(0, 1.7), (0.5, 1.7), (0.6, 1.4), (1.6, 1.35), (2.4, 0.7), (2.6, 0.5), (3.2, 0.5), (3.3, 0.3), (5.2, 0.05)]), WHITE
    yield box(x, y + 0.75, z + 4, 90, 0.75, 27, 0.2) - 0.1 * np.sin(x * 0.7), BANK
    k = np.clip(np.round((a - 25) / 6.0), 0, 9)
    h = 5.5 + 3.5 * chance(k, 6, np.sign(x))
    yield (ball(a - 25 - k * 6.0, y - h * 0.8, z + 8 + 5 * chance(k, 2), 4.2, h * 0.75, 4.2) + 1.8 * (rough(x * 0.6, y * 0.6, z * 0.6, 3) - 0.5)) * 0.6, TREE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F2F0EE", "#CFC6BE", "#E8641E", "#F6C04A", "#1E3A34", "#2A3E34", "#FFD890")])[m].copy()
    w = m == WHITE
    g = rough(x * 0.6, y * 0.6, z * 0.6)
    base = np.where(w[:, None], base * (0.90 + 0.14 * g)[:, None], base)
    q = np.where(np.abs(n[:, 2]) > np.abs(n[:, 0]), x, z)
    square = w & (np.abs(y - 16.6) < 1.45) & (np.maximum(np.abs(x), np.abs(z)) > 3.0)
    base = np.where((square & (np.abs(np.modf(np.abs(q) / 0.9)[0] - 0.5) < 0.13))[:, None], base * 0.5, base)
    # elephants side by side: head, ears, trunk
    e = (m == WALL) & (np.abs(n[:, 1]) < 0.5)
    f, h = (np.modf(np.abs(q) / 1.5 + 0.5)[0] - 0.5) * 1.5, y - 0.15
    head = np.hypot(f / 0.36, (h - 0.15) / 0.42) < 1
    ear = np.hypot((np.abs(f) - 0.42) / 0.22, (h - 0.2) / 0.38) < 1
    trunk = (np.abs(f) < 0.12) & (h < 0) & (h > -0.95)
    leg = (np.abs(np.abs(f) - 0.32) < 0.12) & (h < -0.25) & (h > -1.0)
    base = np.where((e & ~(head | ear | trunk | leg))[:, None], base * 0.30, base)
    base = np.where((e & ear & ~head)[:, None], base * 0.7, base)
    base = np.where((m == CLOTH)[:, None], base * (0.8 + 0.3 * (np.sin(np.arctan2(z, x) * 90) > 0))[:, None], base)
    base = np.where(np.isin(m, (TREE, BANK))[:, None], base * (0.4 + 1.2 * rough(x * 1.3, y * 1.3, z * 1.3))[:, None], base)
    return dict(base=base, metal=(m == GOLD) * 0.8, size=3.5)


sky = fade([(0, "#6A6CAE"), (0.12, "#42488E"), (0.4, "#1E2660"), (1, "#0F1438")])


def view(o, d):
    """The full moon, with its dark seas."""
    x, y, ok = far_away(d)
    u, v = (x - 20.5) / 4.6, (y - 31.5) / 4.6
    r = np.hypot(u, v)
    sea = np.clip((rough(u * 1.5 + 3, v * 1.5 + 7, 2.0, 4) - 0.47) * 6, 0, 1)
    disc = mix(rgb("#FFF6D8") * 1.25, rgb("#CDB88E"), sea * 0.7) * (1.05 - 0.25 * np.clip(r, 0, 1) ** 4)[:, None]
    return layer([(disc, ok & (r < 1))])


lit = [((x, 1.2, 21.5), "#FFC878", 7.5) for x in (-13, 0, 13)]
scene = Scene(parts, surface, [((-90, -2, -32), (90, 0.2, 24)), ((-20, -1.4, -20), (20, 7, 20)), ((-13, 3, -13), (13, 31.5, 13)), ((-86, -1, -22), (-20, 13, 3)), ((20, -1, -22), (86, 13, 3))], sky, sun=(0.42, 0.5, 0.66), warm="#F2F0FF", bright=0.85, cool="#7480D8", dim=0.55, lamps=lit, water=SEA, deep="#161E50", ripple=1.0, steps=130)
pic, cover, wet = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#FFF6D8", "#E8641E", "#F6C04A"))
low = int(np.where((wet > 0.5).mean(1) > 0.5)[0].min())
code = sheet.rows(pic, mask)
layers = shot.cut(sheet, [r if i <= low else "." * shot.wide for i, r in enumerate(code)], 0.3)
layers += [shot.under("#1A2258", 0.2, low - shot.up), *shot.water(sheet, code, low, (8, 20, 38, 62, 96))]
x, y = (20.5 * 0.62) * shot.scale * shot.cell, -(31.5 * 0.62 + 4) * shot.scale * shot.cell
layers += halo(shot.at, [(x, y, 78)], "#D8D4FF", 0.30, every=8, depth=0.05, levels=4)


# ---- lanterns: a frame of split bamboo in the form of a cut cube, paper on it, a light inside, a tail of paper strips
def lantern(paper, trim, seed):
    def shape(x, y, z):
        u, w = spin(x, z, 24 + seed)
        a, b, c = np.abs(u), np.abs(y), np.abs(w)
        yield np.maximum(np.maximum(np.maximum(a, b), c) - 1.0, (a + b + c - 2.0) * 0.577), 0
        for s, h, k in ((1.0, 0.0, 0), (-1.0, 0.0, 0)):
            q = np.hypot(np.abs(u) - 1.18, np.abs(w) - 1.18)
            yield np.maximum(ball(np.abs(u) - 1.12, y, np.abs(w) - 1.12, 0.30, 0.42, 0.30), -9) * 0.8, 1
        t = np.arctan2(w, u)
        r = np.hypot(u, w)
        strip = np.abs(np.modf(np.abs(t) * 12 / 3.14159)[0] - 0.5) * 0.26 * np.maximum(r, 0.1)
        far = r - 0.62 - 0.08 * np.sin(y * 3 + np.floor(t * 12 / 3.14159))
        yield np.maximum(np.maximum(np.abs(far) - 0.02, strip - 0.045), np.maximum(y + 0.9, -3.3 - y)) * 0.55, 2
        yield stick(x, y, z, (0, 1, 0), (0, 2.1, 0), 0.035), 3
        yield tube(r, y - 1.05, 0.5, 0.08), 2

    def look(p, n, m):
        x, y, z = p.T
        u, w = spin(x, z, 24 + seed)
        a, b, c = np.abs(u), np.abs(y), np.abs(w)
        corner = (a + b + c) > 1.985
        big = np.maximum(np.maximum(a, b), c)
        base = np.where(corner[:, None], rgb(trim), rgb(paper))
        face = np.sort(np.stack([a, b, c]), 0)
        rim = np.where(corner, (big > 0.93), (face[0] + face[1] > 0.93))
        flower = ~corner & (np.hypot(face[0], face[1]) < 0.42 + 0.10 * np.cos(4 * np.arctan2(face[0], face[1])))
        base = np.where(flower[:, None], rgb(trim), base)
        warm = np.clip(1.25 - np.sqrt(x * x + y * y + z * z) * 0.45, 0.25, 1)
        glow = base * warm[:, None] * 1.5 + rgb("#FFB24A") * (warm ** 3 * 0.35)[:, None]
        glow = np.where(rim[:, None], base * 0.35, glow)
        side = np.stack([rgb(trim), rgb(trim), rgb(paper), rgb("#D8C8A8")])[m] * np.where(m == 2, np.clip(1.25 + y * 0.28, 0.35, 1), 0.85)[:, None]
        return dict(base=base, emit=np.where((m == 0)[:, None], glow, side) + 1e-4)
    s = Scene(shape, look, [((-1.7, -3.4, -1.7), (1.7, 2.2, 1.7))], sky)
    return s.picture(66, 104, (0, -1.5, 14), (0, 0, 0), 18, (0.5, 0.39))


for (paper, trim, seed), px, py, way, t in ((("#E83A4A", "#FFD24A", 0), -112, 0.445, -1, 6), (("#2FA0C8", "#FFF0B0", 20), 118, 0.535, 1, 8)):
    img, on, _ = lantern(paper, trim, seed)
    kudu = Sheet([(img, on > 0.5)], 34)
    B = (0.5, py)
    edge = way * 176
    layers += [path(rect(edge - 3, -64, 6, 1500), "#2A2030", 0.45, B), path(rect(min(edge, px) - 2, -66, abs(edge - px) + 4, 5), "#3A2C36", 0.45, B), path(rect(edge - 3, -64, 2, 1500), "#5A4650", 0.46, B)]
    layers += halo(B, [(px, 0, 84)], paper, 0.30, every=t, depth=0.44, levels=4)
    layers += kudu.cut(kudu.rows(img, on > 0.5, 0.03), shot.cell, 0.5, B, (px, 0), (0.5, 0.39), moves=[move("x", t, -1.6, 1.6, -1.6)])


# ---- lotus lights that float on the water
def flower(x, y, z):
    d, h = lotus(x, y, z)
    yield d, 0
    yield h, 1
    r, t = np.hypot(x, z), np.arctan2(z, x)
    yield np.maximum(r - 1.28 - 0.05 * np.sin(t * 7), np.abs(y + 0.03) - 0.02), 2


def bloom_(p, n, m):
    r = np.sqrt((p ** 2).sum(1))
    base = np.where((m == 0)[:, None], petals(p), np.where((m == 1)[:, None], rgb("#FFE08A"), rgb("#2E6A4A")))
    return dict(base=base, thin=(m == 0) * 1.0, emit=np.where((m == 1)[:, None], rgb("#FFE9A8") * 1.2, 0))


buds = Scene(flower, bloom_, [((-1.4, -0.1, -1.4), (1.4, 1.2, 1.4))], sky, sun=(0.4, 0.5, 0.7), warm="#E8E4FF", bright=0.6, cool="#A49CEC", dim=0.8, lamps=[((0, 0.62, 0.15), "#FFB45A", 1.7), ((0, 0.9, 1.6), "#FFB080", 1.0)])
for size, spots in ((17, ((-96, 0.795, 0.0), (74, 0.77, 0.5), (232, 0.80, 0.3), (-270, 0.78, 0.6))), (30, ((20, 0.905, 0.25),))):
    w, h = round(size * 2.8), round(size * 1.7)
    img, on, _ = buds.picture(w, h, (0, 4.2, 12), (0, 0, 0), size, (0.5, 0.70))
    one = Sheet([(img, on > 0.5)], 44)
    code = one.rows(img, on > 0.5, 0.03)
    for x, y, p in spots:
        B = (0.5, y)
        layers += halo(B, [(x, -size * 0.6, size * 3.0)], "#FFA45A", 0.34, every=4, depth=0.52, levels=2)
        layers += one.cut(code, shot.cell, 0.55, B, (x, 0), (0.5, 0.70), moves=[move("y", 6, -1.1, 1.1, -1.1, phase=p), move("x", 12, -2.2, 2.2, -2.2, phase=p)])
write(__file__, [*stars(90, 9, 0.45), *layers, shot.under("#141C48", 0.24)], ["#0D1234", "#1B2258", "#3A4088", "#6A6CAE"], [0, 0.28, 0.46, 0.60], L, still=3)
