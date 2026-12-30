"""A garden with a red bridge, a pond and a tea house. Writes scenes/ (four seasons, four parts of the day) and live.json. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import *

shot = Shot((0.5, 0.69), (0.0, 3.4, 16), 0, 23, 128, 152)
LAND, RED, WALL_, ROOF, WOOD_, LEAF, STONE_, PAPER, PAD = range(9)


def view(season, part):
    snow, on_ = season == "winter", LAMPS[part]
    trees = [Tree(-4.5, -2.7, 1.30, 41, "round", season, True, 0.35, 1.25), Tree(5.6, -1.7, 1.05, 42, "round", season, True, 0.35, 1.2), Tree(8.3, -4.4, 1.25, 43, "round", season, False, 0.35, 1.1), Tree(-8.2, -4.6, 1.2, 44, "fir", season, False, 0.3), Tree(-1.6, -6.8, 1.15, 45, "fir", season, False, 0.4), Tree(6.0, -7.0, 1.2, 46, "fir", season, False, 0.4)]
    clip_ = [(-3.0, 0.15, 0.55), (-6.6, 0.0, 0.75), (3.6, -0.3, 0.50), (7.4, 0.1, 0.7), (0.0, -2.0, 0.42)]

    def land(x, z):
        shore = -0.2 + 0.75 * np.sin(x * 0.55 + 0.6) + 0.35 * np.sin(x * 1.5 + 2)
        near = z - (9.6 + 0.5 * np.sin(x * 0.6) - 0.012 * x * x)
        return np.maximum(np.clip((shore - z) * 0.55, -1.2, 0.42), np.clip(near * 0.5, -1.2, 0.25)) + 0.04 * rough(x * 2, z * 2)

    def parts(x, y, z):
        yield (y - land(x, z)) * 0.80, LAND
        # the tea house on short posts
        X, Y, Z = x - 1.6, y - 0.42, z + 4.2
        yield box(X, Y - 1.15, Z, 1.55, 0.85, 1.05), PAPER
        q = np.modf(np.abs(X / 0.775 + 20))[0] - 0.5
        beams = np.minimum(np.maximum(np.maximum(np.abs(q) * 0.775 - 0.05, np.abs(Y - 1.0) - 1.05), np.abs(np.abs(Z) - 1.08) - 0.05), np.minimum(box(X, Y - 0.24, Z, 1.95, 0.05, 1.45), box(X, Y - 1.98, Z, 1.62, 0.07, 1.12)))
        beams = np.maximum(beams, np.abs(X) - 1.95)
        yield beams, WOOD_

        def roof(w, l, base_, high, lift):
            r = np.maximum(np.abs(X) / w, np.abs(Z) / l)
            c = base_ + high * (1 - np.clip(r, 0, 1)) ** 1.55 + lift * np.clip(np.minimum(np.abs(X) / w, 1) * np.minimum(np.abs(Z) / l, 1), 0, 1) ** 3
            return np.maximum(np.maximum(np.abs(Y - c) - 0.07, np.abs(X) - w), np.abs(Z) - l) * 0.62
        yield np.minimum(roof(2.25, 1.75, 2.05, 1.15, 0.30), roof(1.05, 0.85, 3.12, 0.85, 0.22)), ROOF
        yield box(X, Y - 2.85, Z, 0.75, 0.42, 0.55), PAPER
        yield turned(np.hypot(X, Z), Y, [(3.9, 0.10), (4.05, 0.12), (4.12, 0.05), (4.45, 0.03)]), WOOD_
        # the bridge: a high red bow
        bx, bz = x + 0.9, z - 1.9
        bx, bz = spin(bx, bz, 12)
        c = 0.42 + 0.92 * np.clip(1 - (bx / 2.75) ** 2, -0.4, 1)
        deck = np.maximum(np.maximum(np.abs(y - c) - 0.06, np.abs(bx) - 2.75), np.abs(bz) - 0.52) * 0.8
        k = np.modf(np.abs(bx / 0.78 + 20.5))[0] - 0.5
        rail = np.minimum(np.abs(y - c - 0.62) - 0.04, np.abs(y - c - 0.34) - 0.028)
        rail = np.minimum(rail, np.maximum(np.abs(k) * 0.78 - 0.045, np.maximum(y - c - 0.74, c - y)))
        rail = np.maximum(np.maximum(rail, np.abs(np.abs(bz) - 0.50) - 0.045), np.abs(bx) - 2.78) * 0.8
        leg = np.maximum(np.maximum(np.abs(np.abs(bx) - 1.17) - 0.055, np.abs(np.abs(bz) - 0.42) - 0.055), np.maximum(y - c, -0.6 - y))
        yield np.minimum(rail, leg), RED
        yield deck, WOOD_
        # a stone lantern
        r, r4 = np.hypot(x - 3.15, z - 0.0), np.maximum(np.abs(x - 3.15), np.abs(z - 0.0))
        lan = np.minimum(turned(r, y - 0.18, [(0, 0.24), (0.12, 0.24), (0.18, 0.10), (0.66, 0.09), (0.74, 0.21), (0.82, 0.22)], False), np.minimum(np.maximum(np.maximum(np.abs(y - 1.14) - 0.14, r4 - 0.155), 0.075 - np.minimum(np.abs(x - 3.15), np.abs(z))), np.maximum((r - 0.36) * 0.6 + (y - 1.36) * 0.8, 1.27 - y)))
        yield np.minimum(lan, ball(x - 3.15, y - 1.62, z, 0.06)), STONE_
        yield box(x - 3.15, y - 1.14, z, 0.10, 0.12, 0.10), 9
        i = np.floor(x * 1.0 + 30)
        f = np.modf(np.abs(x * 1.0 + 30))[0] - 0.5
        zs = 0.05 + 0.75 * np.sin(x * 0.55 + 0.6) + 0.35 * np.sin(x * 1.5 + 2) + 0.2 * chance(i, 2.0)
        yield ball(f, y - 0.02, z - zs, 0.24 + 0.22 * chance(i), 0.15 + 0.17 * chance(i, 1.0), 0.25) * 0.6, STONE_
        b = None                                                 # clipped bushes
        for a, c_, s in clip_:
            e = ball(x - a, y - 0.42, z - c_ + 1.35, s, s * 0.72, s * 0.8)
            b = e if b is None else np.minimum(b, e)
        yield (b + 0.10 * (rough(x * 7, y * 7, z * 7, 3) - 0.5)) * 0.8, 10
        yield together_trees(trees, "wood", x, y, z), WOOD_
        yield together_trees(trees, "leaf", x, y, z), LEAF
        if not snow:                                             # lily pads
            i, j = np.floor(x * 0.9 + 40), np.floor(z * 0.9)
            u, v = np.modf(np.abs(x * 0.9 + 40))[0] - 0.5 - 0.3 * (chance(i, j) - 0.5), np.modf(np.abs(z * 0.9 + 40))[0] - 0.5
            there = (chance(i, j, 4.0) < 0.42) & (np.abs(x + 1.0) > 1.6) & (z > 2.4) & (z < 9)
            pad = np.maximum(np.hypot(u, v) / 0.9 - 0.20 - 0.16 * chance(i, j, 6.0), np.abs(y - 0.040) - 0.022)
            yield np.where(there & (y < 0.6), pad, np.maximum(0.3, np.abs(y) - 0.1)) * 0.8, PAD

    maple = ("#B81E2A", "#E2402C", "#FF7A3A")

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#5FAE42", "#D8342C", "#F4EAD4", "#4A5A66", "#6E4A34", "#4A9236", "#8E9294", "#FFF1D2", "#4E9E4A", "#FFE0A0", "#4A8A3C")])[m].copy()
        emit = np.zeros_like(base)
        g = m == LAND
        c = meadow(season, p, n, 0.10)
        moss = mix(rgb("#4E8A3E"), rgb("#86B24E"), rough(x * 3, z * 3)) if not snow else c
        c = mix(c, moss, np.full(len(x), 0.4 if season != "autumn" else 0.15))
        path_ = (np.abs(x - 1.6 + 0.9 * np.sin((z + 2.9) * 0.9)) < 0.42) & (z < 0.4) & (z > -3.2)
        st = path_ & (np.hypot(np.modf(np.abs(z * 1.7 + 20))[0] - 0.5, (x - 1.6 + 0.9 * np.sin((z + 2.9) * 0.9)) * 1.2) < 0.44)
        c = np.where(st[:, None], rgb("#B4B2AC") * (0.75 + 0.4 * rough(x * 7, z * 7))[:, None], c)
        c = mix(c, rgb("#6A5C46") * (0.7 + 0.5 * rough(x * 6, z * 6))[:, None], np.clip((0.12 - y) * 9, 0, 1))
        if season in ("spring", "autumn"):
            k = chance(np.floor(x * 9), np.floor(z * 6), 2.0) < 0.42 * np.exp(-np.minimum((x + 4.5) ** 2 + (z + 2) ** 2, (x - 5.6) ** 2 + (z + 1.2) ** 2) / 4)
            fall_ = np.stack([rgb(q) for q in (BLOSSOM if season == "spring" else maple)])
            c = np.where(k[:, None], fall_[(chance(np.floor(x * 9), np.floor(z * 6)) * 3).astype(int) % 3], c)
        base = np.where(g[:, None], c, base)
        X, Y, Z = x - 1.6, y - 0.42, z + 4.2
        w = m == PAPER
        low = Y < 2.1
        grid = (np.modf(np.abs(X / 0.258 + 20))[0] < 0.13) | (np.modf(np.abs(Y / 0.28 + 0.2))[0] < 0.13)
        panel = w & low & (Y > 0.55)
        base = np.where((panel & grid)[:, None], rgb("#7C5236"), base)
        base = np.where((w & low & (Y <= 0.55))[:, None], rgb("#8A5E3E"), base)
        lit = panel & ~grid & (n[:, 2] > 0.5)
        emit = np.where(lit[:, None], rgb("#FFC272") * (1.15 * on_ * (0.7 + 0.45 * np.exp(-(X * X * 0.5 + (Y - 1.1) ** 2 * 2))))[:, None], emit)
        base = np.where((w & ~low)[:, None], np.where((np.modf(np.abs(X * 4 + 20))[0] < 0.3)[:, None], rgb("#7C3A30"), rgb("#F4EAD4")), base)
        r = m == ROOF
        base = np.where(r[:, None], base * (0.62 + 0.55 * (np.modf(np.abs(np.where(np.abs(X) / 2.25 > np.abs(Z) / 1.75, Z, X) * 5.5 + 40))[0] < 0.66) + 0.15 * rough(x * 5, z * 5))[:, None], base)
        k = m == WOOD_
        base = np.where(k[:, None], base * (0.66 + 0.6 * rough(x * 9, y * 9, z * 5))[:, None], base)
        d = m == RED
        base = np.where(d[:, None], base * (0.85 + 0.22 * rough(x * 5, y * 5, z * 5))[:, None], base)
        s = m == STONE_
        base = np.where(s[:, None], mix(base * (0.58 + 0.65 * rough(x * 6, y * 6, z * 6))[:, None], rgb("#6E8A4A"), np.clip(rough(x * 3, y * 3, z * 3) * 3 - 1.7, 0, 0.6)), base)
        l = m == LEAF
        if l.any():
            q = leaf_colors(trees, p[l], n[l])
            if season == "autumn":
                k2 = np.clip(0.5 * rough(x[l] * 7, y[l] * 7, z[l] * 7, 2) + 0.5 * chance(np.floor(x[l] * 13), np.floor(y[l] * 13), np.floor(z[l] * 13)), 0, 1)
                red = np.where((k2 < 0.5)[:, None], mix(rgb(maple[0]), rgb(maple[1]), k2 * 2), mix(rgb(maple[1]), rgb(maple[2]), k2 * 2 - 1))
                q = np.where((np.minimum(np.hypot(x[l] + 4.5, z[l] + 2.7), np.hypot(x[l] - 5.6, z[l] + 1.7)) < 2.8)[:, None], red, q)
            base[l] = q
        h = m == 10
        if h.any():
            az = season == "spring"
            kk = chance(np.floor(x * 9), np.floor(y * 9), np.floor(z * 9))
            q = mix(rgb("#2F6B36"), rgb("#5E9E48"), kk)
            q = np.where((az & (kk < 0.45))[:, None], np.where((x < -1)[:, None], rgb("#E8509A"), rgb("#FF8AB8")), q)
            base = np.where(h[:, None], q, base)
        o_ = m == PAD
        fl = o_ & (chance(np.floor(x * 0.9 + 40), np.floor(z * 0.9), 8.0) < 0.35) & (np.hypot(np.modf(np.abs(x * 0.9 + 40))[0] - 0.5 - 0.3 * (chance(np.floor(x * 0.9 + 40), np.floor(z * 0.9)) - 0.5), np.modf(np.abs(z * 0.9 + 40))[0] - 0.5) < 0.10)
        base = np.where((fl & (season in ("spring", "summer")))[:, None], rgb("#FFC4DC"), base)
        f = m == 9
        emit = np.where(f[:, None], rgb("#FFC868") * (1.4 * on_) + rgb("#3A3A40") * 0.4 * (on_ == 0), emit)
        if snow:
            base = np.where((~(g | f))[:, None], snowy(base, n, p, 0.95), base)
        return dict(base=base, emit=emit, thin=(l | h) * 0.35, lamp=np.where(np.isin(m, (WALL_, PAPER, ROOF)), 0.15, 1.0))

    lamps = [((1.6, 1.6, -2.3), "#FFB45A", 1.7 * on_), ((3.15, 1.2, 0.5), "#FFB45A", 1.0 * on_)] if on_ else []
    scene = Scene(parts, surface, [((-14, -1.1, -11), (14, 0.7, 12.5)), ((-10, 0, -9), (10.5, 5.7, 3.2))], heaven(part), lamps=lamps, water=0.0, deep={"dawn": "#46608A", "day": "#1C6470", "dusk": "#46386A", "night": "#0A1836"}[part], ripple=0.45, airy=(9,), **LIGHT[part])
    back = ridges(season, part, [(9.5, 4.2, 30, 23.0, 0.50, "rock"), (6.0, 2.8, 20, 27.0, 0.34, "wood"), (3.4, 1.6, 15, 29.0, 0.20, "wood")], 0.0)
    pic, cover, wet = shot.take(scene, back, SHARP)
    mask = cover > 0.5
    sheet = Sheet([(pic, mask)], 90)
    rows = sheet.rows(pic, mask)
    layers = shot.cut(sheet, rows, 0.3)
    # carp under the water, slow and never in a hurry
    fish = [["..aaa....a", ".aabbaaaaa", "aabbbbaaa.", ".aabbaaaaa", "..aaa....a"], ["..aaa...a.", ".aabbaaaa.", "aabbbbaaaa", ".aabbaaaa.", "..aaa...a."]]
    if not snow:
        for i in range(3):
            c = [("#FF7A32", "#FFFFFF"), ("#FFF4E8", "#F2482E"), ("#FFC23A", "#FFE9A8")][i]
            dim_ = {"day": 0.9, "dawn": 0.75, "dusk": 0.62, "night": 0.40}[part]
            cx, cy, rx, ry = (62, 118, 74, 22) if i < 2 else (-78, 150, 60, 18)
            a = along(30, lambda t, i=i: (cx + rx * math.cos(6.28319 * (t + i * 0.4)), cy + ry * math.sin(6.28319 * (t + i * 0.4))), 24)
            layers += frames(fish, {"a": c[0], "b": c[1]}, shot.cell * 0.95, 0.75, 0.315, shot.at, (0, 0), moves=a, alpha=dim_)
    glint = {"dawn": "#FFE6D6", "day": "#FFFFFF", "dusk": "#FFC89A", "night": "#C4D4FF"}[part]
    for i in range(5):
        layers.append(path(oval(0, 0, 16, 5), None, 0.32, shot.at, (round((float(chance(i, 1.0)) - 0.5) * 300, 1), round(88 + 74 * float(chance(i, 2.0)), 1)), stroke=glint, width=1.2, moves=[move("scale", 6, 0.15, 1.7, phase=i * 0.37 % 1, ease="line"), move("alpha", 6, (0, 0), (0.08, 0.5), (0.7, 0), (1, 0), phase=i * 0.37 % 1)]))
    if on_:
        a, b = shot.spot(1.6, 1.55, -3.1), shot.spot(3.15, 1.14, 0.1)
        layers += halo(shot.at, [(*a, 76), (*b, 40)], "#FFB45A", 0.28 * on_, every=5, depth=0.35, levels=3)
    layers += air(season, part, (shot.at[0], 0.42), 300)
    layers.append(shot.under({"dawn": "#566A80", "day": "#2A6E74", "dusk": "#463A66", "night": "#0E1C3A"}[part]))
    return layers, 0


place(__file__, view)
