"""A cottage by a lake. Writes scenes/ (four seasons, four parts of the day) and live.json. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import *

shot = Shot((0.5, 0.675), (0.0, 3.4, 17), 0, 23, 126, 156)
LAND, WALL_, ROOF, WOOD_, STONE_, LEAF, PANE, BOAT, WHITE = range(9)


def view(season, part):
    trees = [Tree(-4.9, -2.9, 1.22, 1, "round", season, True, 0.55), Tree(5.9, -3.4, 1.22, 5, "fir", season, ground=0.55), Tree(7.8, -1.9, 0.95, 6, "fir", season, ground=0.5), Tree(-7.6, -2.6, 1.2, 7, "fir", season, ground=0.5), Tree(4.2, -6.2, 1.10, 8, "tall", season, ground=0.6), Tree(-2.6, -6.4, 1.15, 9, "fir", season, ground=0.6), Tree(10.2, -4.0, 1.2, 4, "round", season, ground=0.5)]

    def land(x, z):
        shore = -0.4 + 0.7 * np.sin(x * 0.5 + 1) + 0.35 * np.sin(x * 1.3) + 0.05 * x * x * 0.25
        return np.clip((shore - z) * 0.42, -1.4, 0.62) + 0.35 * np.clip((-z - 5) / 6, 0, 1) + 0.05 * rough(x * 2, z * 2)

    def parts(x, y, z):
        yield (y - land(x, z)) * 0.80, LAND
        X, Y, Z = x - 1.2, y - 0.55, z + 3.6
        body = box(X, Y - 1.0, Z, 1.95, 1.15, 1.35)
        gable = np.maximum(np.maximum(np.abs(Z) * 0.80 + (Y - 3.55) * 0.60, 2.0 - Y), np.abs(X) - 1.95)
        porch = np.minimum(box(X + 0.75, Y - 0.05, Z - 1.75, 0.75, 0.10, 0.45), 9)
        yield np.minimum(np.minimum(body, gable), 99), WALL_
        roof = np.maximum(np.abs(np.abs(Z) * 0.80 + (Y - 3.62) * 0.60) - 0.075, np.abs(X) - 2.25)
        roof = np.maximum(roof, 1.72 - Y)
        q = np.abs(X - 0.85)
        dormer = np.maximum(np.maximum(q * 0.70 + (Y - 3.45) * 0.71, Z - 1.25), 2.2 - Y)
        roof = np.minimum(roof, np.maximum(np.maximum(np.abs(q * 0.70 + (Y - 3.50) * 0.71) - 0.05, Z - 1.38), np.maximum(-Z, 2.55 - Y)))
        roof = np.minimum(roof, np.maximum(np.abs((Z - 1.75) * 0.42 + (Y - 1.95) * 0.91) - 0.04, np.maximum(np.abs(X + 0.75) - 0.85, np.abs(Z - 1.75) - 0.55)))
        yield roof + 0.012 * np.sin((Y + Z * 0.4) * 26), ROOF
        yield np.maximum(dormer, q - 0.62), WALL_
        posts = np.minimum(box(np.abs(X + 0.75) - 0.70, Y - 0.95, Z - 2.12, 0.05, 1.0, 0.05), porch)
        # the jetty and the fence
        jx, jz = x + 2.0, z - 1.7
        jetty = box(jx, y - 0.34, jz, 0.52, 0.05, 2.5)
        piles = tube(np.hypot(np.abs(jx) - 0.50, (np.modf(np.abs(jz / 1.2 + 20))[0] - 0.5) * 1.2), y - 0.12, 0.07, 0.42)
        jetty = np.minimum(jetty, np.maximum(piles, np.abs(jz) - 2.5))
        fx = np.modf(np.abs(x / 0.42 + 40))[0] - 0.5
        fence = np.minimum(box(fx * 0.42, y - 0.92, z + 1.55, 0.06, 0.34, 0.03), box(x, y - 1.02, z + 1.58, 30, 0.035, 0.025))
        fence = np.maximum(fence, np.maximum(3.45 - x, x - 6.2))
        yield np.minimum(np.minimum(posts, jetty), fence), WOOD_
        r = np.modf(np.abs(x * 0.9 + 30))[0] - 0.5
        i = np.floor(x * 0.9 + 30)
        zs = -0.15 + 0.7 * np.sin(x * 0.5 + 1) + 0.35 * np.sin(x * 1.3) + 0.0125 * x * x + 0.3 * chance(i, 2.0)
        rocks = ball(r / 0.9, y + 0.04, z - zs, 0.25 + 0.20 * chance(i), 0.16 + 0.12 * chance(i, 1.0), 0.24) * 0.6
        chim = box(X + 1.15, Y - 3.35, Z + 0.35, 0.24, 0.85, 0.24, 0.02)
        yield np.minimum(rocks, chim), STONE_
        # the boat, tied to the jetty
        bx, bz = spin(x - 0.05, z - 3.2, 14)
        h = np.sqrt(np.clip(1 - (bx / 1.25) ** 2, 0, 1))
        hull = np.maximum(np.abs(bz) - 0.46 * h ** 0.8 * (0.72 + 0.5 * (y + 0.05)), np.maximum(np.maximum(y - 0.26 - 0.12 * (bx / 1.25) ** 2, -0.2 - y), np.abs(bx) - 1.25))
        inner = np.maximum(np.abs(bz) - 0.38 * h ** 0.8, 0.02 - y)
        yield np.minimum(np.maximum(hull, -inner), np.maximum(box(np.abs(bx) - 0.42, y - 0.16, bz, 0.09, 0.02, 0.42), hull)) * 0.75, BOAT
        yield together_trees(trees, "wood", x, y, z), WOOD_
        yield together_trees(trees, "leaf", x, y, z), LEAF

    snow = season == "winter"
    on_ = LAMPS[part]

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#5FAE42", "#E9DCC4", "#8C3B34", "#7C5A40", "#8C8C94", "#4A9236", "#26364E", "#C24A3C", "#FFFFFF")])[m].copy()
        emit = np.zeros_like(base)
        g = m == LAND
        grass = meadow(season, p, n)
        bank_ = np.clip((0.30 - y + 0.12 * (rough(x * 3, z * 3) - 0.5)) * 9, 0, 1)
        earth = mix(rgb("#A08A66"), rgb("#6C5A46"), rough(x * 5, z * 5))
        way = np.clip(1.6 - np.abs(x - 0.45 + 0.9 * np.clip(z + 2, -9, 9) * 0.55) / 0.32, 0, 1) * ((z > -2.0) & (z < 0.6))
        grass = mix(grass, rgb("#C9B084") * (0.8 + 0.3 * rough(x * 7, z * 7))[:, None], way * (0.35 if snow else 0.9))
        base = np.where(g[:, None], mix(grass, earth, bank_), base)
        X, Y, Z = x - 1.2, y - 0.55, z + 3.6
        w = m == WALL_
        base = np.where(w[:, None], base * (0.86 + 0.22 * rough(x * 3, y * 3, z * 3) - 0.10 * (np.modf(np.abs(y * 4.2))[0] < 0.10))[:, None], base)
        low = w & (Y < 0.22)
        base = np.where(low[:, None], rgb("#8A8078") * (0.7 + 0.5 * chance(np.floor(x * 3 + np.floor(y * 5) * 0.5), np.floor(y * 5)))[:, None], base)
        front = w & (n[:, 2] > 0.7)

        def window(cx, cy, a, b, seed):
            nonlocal base, emit
            u, v = X - cx, Y - cy
            shut = front & (np.abs(np.abs(u) - a - 0.22) < 0.15) & (np.abs(v) < b + 0.04)
            base = np.where(shut[:, None], rgb("#3E7A6C") * (0.75 + 0.4 * (np.modf(np.abs(v * 9))[0] < 0.6))[:, None], base)
            fr = front & (np.abs(u) < a + 0.06) & (np.abs(v) < b + 0.06)
            base = np.where(fr[:, None], rgb("#FBF6EA"), base)
            gl = front & (np.abs(u) < a) & (np.abs(v) < b) & (np.abs(u) > 0.022) & (np.abs(v - 0.06) > 0.022)
            base = np.where(gl[:, None], rgb("#3A5270") * (0.7 + 0.5 * (u + v > 0.05))[:, None], base)
            if on_ > 0:
                emit = np.where(gl[:, None], rgb("#FFC868") * (1.25 * on_ * (0.75 + 0.35 * np.exp(-(u * u + (v - 0.1) ** 2) * 12)))[:, None], emit)
        window(0.85, 1.12, 0.30, 0.38, 1)
        window(0.85, 2.78, 0.21, 0.26, 2)
        u, v = X + 0.75, Y - 0.85
        door = front & (np.abs(u) < 0.36) & (v < 0.80) & (v > -0.75)
        base = np.where((front & (np.abs(u) < 0.43) & (v < 0.87) & (v > -0.75))[:, None], rgb("#FBF6EA"), base)
        base = np.where(door[:, None], rgb("#3E7A6C") * (0.8 + 0.3 * (np.abs(np.modf(np.abs(u * 4 + 9))[0] - 0.5) < 0.42))[:, None], base)
        dg = door & (np.abs(u) < 0.2) & (np.abs(v - 0.42) < 0.2)
        base = np.where(dg[:, None], rgb("#3A5270"), base)
        if on_ > 0:
            emit = np.where(dg[:, None], rgb("#FFC868") * on_, emit)
        r = m == ROOF
        row = np.floor(z * 6 + y * 2)
        base = np.where(r[:, None], base * (0.70 + 0.45 * chance(np.floor(x * 4.5 + 0.5 * (row % 2)), row) + 0.15 * rough(x * 2, y * 2))[:, None], base)
        k = m == WOOD_
        base = np.where(k[:, None], base * (0.66 + 0.6 * rough(x * 9, y * 9, z * 3))[:, None], base)
        s = m == STONE_
        base = np.where(s[:, None], base * (0.6 + 0.65 * rough(x * 5, y * 5, z * 5))[:, None], base)
        l = m == LEAF
        if l.any():
            base[l] = leaf_colors(trees, p[l], n[l])
        b = m == BOAT
        base = np.where((b & (y > 0.12) & (np.abs(n[:, 1]) < 0.5))[:, None], rgb("#F6EEDC"), base)
        base = np.where((b & (n[:, 1] > 0.5))[:, None], rgb("#A87A4E"), base)
        if snow:
            up = r | l | k | s | b | (m == WALL_)
            base = np.where(up[:, None], snowy(base, n, p, 0.95), base)
        return dict(base=base, emit=emit, thin=l * 0.35, lamp=np.where(np.isin(m, (WALL_, ROOF)), 0.15, 1.0))

    lamps = [((1.9, 1.4, -1.0), "#FFB45A", 1.7 * on_), ((0.4, 1.9, -1.2), "#FFB45A", 1.4 * on_)] if on_ else []
    scene = Scene(parts, surface, [((-15, -1.3, -11), (15, 5.9, 5.9))], heaven(part), lamps=lamps, water=0.0, deep={"dawn": "#4A5E8C", "day": "#1E6A92", "dusk": "#4A3A72", "night": "#0A1838"}[part], ripple=0.5 if snow else 1.0, airy=(PANE,), **LIGHT[part])
    back = ridges(season, part, [(10.5, 4.6, 26, 3.0, 0.42, "rock"), (6.8, 2.8, 18, 8.0, 0.30, "wood"), (3.8, 1.7, 14, 5.0, 0.16, "wood")], 0.0)
    pic, cover, wet = shot.take(scene, back, SHARP)
    mask = cover > 0.5
    sheet = Sheet([(pic, mask)], 88)
    rows = sheet.rows(pic, mask)
    layers = shot.cut(sheet, rows, 0.3)
    # the lake: only what is water moves, over the picture that stands still
    H, W = mask.shape
    from paint import Image
    lake = (wet > 0.6) & (np.arange(H)[:, None] > shot.up + 34)
    cuts = [shot.up + 34, shot.up + 56, shot.up + 86, shot.up + 124, H]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        part_ = ["".join(c if q and a <= j < b else "." for c, q in zip(r, l)) for j, (r, l) in enumerate(zip(rows, lake))]
        if i % 2 == 0:
            layers += shot.cut(sheet, part_, 0.31, moves=[move("x", (6, 5, 6)[i // 2], -0.7 - 0.5 * i, 0.7 + 0.5 * i, -0.7 - 0.5 * i)])
    glint = {"dawn": "#FFE6D6", "day": "#FFFFFF", "dusk": "#FFC89A", "night": "#C4D4FF"}[part]
    for i in range(4 if part == "night" else 6):                 # at night the sky needs layers of its own: 38 at most, and a storm has 26
        layers.append(pixels(["xxxx" if i % 2 else "xxxxxxx"], {"x": glint}, shot.cell, 0.32, shot.at, (round((float(chance(i, 1.0)) - 0.5) * 330, 1), 70 + 190 * float(chance(i, 2.0))), moves=[move("x", 10, -8, 8, -8, phase=i * 0.3 % 1), move("alpha", (3, 4, 5)[i % 3], (0, 0), (0.3, 0.75), (0.6, 0), (1, 0), phase=i * 0.37 % 1)]))
    sx, sy = shot.spot(0.05, 4.85, -3.95)
    layers += smoke(shot.at, (round(sx, 1), round(sy, 1)), shot.cell, part)
    if on_:
        wx, wy = shot.spot(2.05, 1.67, -2.2)
        layers += halo(shot.at, [(wx, wy, 60)], "#FFB45A", 0.26 * on_, every=5, depth=0.35, levels=3)
    layers += air(season, part, (shot.at[0], 0.36), 300)
    layers.append(shot.under({"dawn": "#5A668E", "day": "#2E6E92", "dusk": "#4A3E70", "night": "#101C3E"}[part]))
    return layers, 0


place(__file__, view)
