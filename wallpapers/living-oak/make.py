"""An old oak on a hill, with a swing and a bench. Writes scenes/ (four seasons, four parts of the day) and live.json. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import *

shot = Shot((0.5, 0.70), (0.0, 2.6, 15), 0.3, 23, 128, 142)
LAND, WOOD_, LEAF, ROPE, STONE_, FENCE, CLOTH = range(7)


def view(season, part):
    oak = Tree(-0.5, -1.0, 1.62, 21, "round", season, False, 0.55, 1.45)
    trees = [oak, Tree(7.6, -9, 1.3, 2, "round", season, True, 0.2), Tree(9.6, -8, 1.1, 3, "tall", season, False, 0.1), Tree(-8.8, -9, 1.4, 4, "round", season, True, 0.1), Tree(-11.5, -7, 1.2, 5, "fir", season, False, 0.0), Tree(12.4, -7, 1.3, 6, "fir", season, False, 0.0)]

    def land(x, z):
        return 1.05 * np.exp(-((x + 0.4) ** 2) / 26 - (z + 0.5) ** 2 / 20) - 0.45 + 0.10 * np.sin(x * 0.7 + z * 0.4) + 0.05 * rough(x * 2, z * 2) + 0.35 * np.clip((-z - 5) / 8, 0, 1)

    def parts(x, y, z):
        yield (y - land(x, z)) * 0.85, LAND
        yield together_trees(trees, "wood", x, y, z), WOOD_
        yield together_trees(trees, "leaf", x, y, z), LEAF
        roots = None
        for i in range(6):
            a = i * 1.05 + 0.3
            e = stick(x + 0.5, y - 0.55, z + 1.0, (0.12 * math.cos(a), 0.42, 0.12 * math.sin(a)), (0.95 * math.cos(a), -0.16, 0.95 * math.sin(a)), 0.17, 0.05)
            roots = e if roots is None else melt(roots, e, 0.08)
        yield roots, WOOD_
        # a bench in the shade
        X, Y, Z = x - 3.0, y - 0.12, z - 0.7
        X, Z = spin(X, Z, 14)
        slats = np.minimum(np.maximum(box(X, Y - 0.52, Z, 0.92, 0.035, 0.24), 0.02 - np.abs(np.modf(np.abs(Z * 6.3 + 20))[0] - 0.5) * 0.16), np.maximum(box(X, Y - 0.92, Z + 0.27, 0.92, 0.23, 0.03), 0.02 - np.abs(np.modf(np.abs(Y * 5.5))[0] - 0.5) * 0.18))
        legs = np.minimum(box(np.abs(X) - 0.78, Y - 0.2, Z, 0.05, 0.36, 0.20), box(np.abs(X) - 0.78, Y - 0.72, Z + 0.24, 0.04, 0.42, 0.04))
        # a fence down the hill
        fx = np.modf(np.abs(x / 1.5 + 40))[0] - 0.5
        g = land(x, 4.4 + 0 * x)
        fence = np.minimum(box(fx * 1.5, y - g - 0.35, z - 4.4, 0.07, 0.55, 0.07, 0.02), np.minimum(np.abs(y - g - 0.68), np.abs(y - g - 0.36)) * 0.9 + np.abs(z - 4.40) * 0.45 - 0.045)
        fence = np.maximum(fence, 2.1 - np.abs(x + 1.2))
        yield np.minimum(np.minimum(slats, legs), fence), FENCE
        i = np.floor(x * 0.6 + 20)
        r = (np.modf(np.abs(x * 0.6 + 20))[0] - 0.5) / 0.6
        zr = 2.2 + 2.6 * chance(i, 3.0)
        yield ball(r, y - land(x, zr + 0 * x) - 0.02, z - zr, 0.16 + 0.22 * chance(i), 0.10 + 0.13 * chance(i, 1.0), 0.2) * 0.6, STONE_

    snow = season == "winter"

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#5FAE42", "#6E523C", "#4A9236", "#D8C49A", "#8E9098", "#9A7350", "#C84A4A")])[m].copy()
        g = m == LAND
        c = meadow(season, p, n, 0.16)
        way = np.clip(1.5 - np.abs(x + 1.2 - 0.55 * np.sin(z * 0.6) - 0.12 * z) / (0.36 + 0.05 * np.clip(z, 0, 9)), 0, 1) * (z > 0.2)
        c = mix(c, rgb("#D2B88A") * (0.76 + 0.35 * rough(x * 6, z * 6))[:, None], way * (0.30 if snow else 0.92))
        if season == "autumn":                                   # leaves lie under the tree
            k = chance(np.floor(x * 8), np.floor(z * 5), 2.0) < 0.55 * np.exp(-((x + 0.5) ** 2 + (z + 0.6) ** 2) / 9)
            c = np.where(k[:, None], np.stack([rgb(q) for q in LEAVES["autumn"]])[(chance(np.floor(x * 8), np.floor(z * 5)) * 3).astype(int) % 3], c)
        base = np.where(g[:, None], c, base)
        w = m == WOOD_
        a = np.arctan2(z + 1, x + 0.5)
        base = np.where(w[:, None], base * (0.50 + 0.85 * rough(a * 7 + x * 2, y * 2.4, z * 5, 4))[:, None], base)
        f = m == FENCE
        base = np.where(f[:, None], base * (0.66 + 0.6 * rough(x * 3, y * 14, z * 9))[:, None], base)
        s = m == STONE_
        base = np.where(s[:, None], base * (0.6 + 0.7 * rough(x * 5, y * 5, z * 5))[:, None], base)
        l = m == LEAF
        if l.any():
            base[l] = leaf_colors(trees, p[l], n[l])
        if snow:
            base = np.where((~g)[:, None], snowy(base, n, p, 0.95), base)
        return dict(base=base, thin=l * 0.40)

    scene = Scene(parts, surface, [((-16, -1.0, -12), (16, 6.6, 12.2))], heaven(part), airy=(ROPE,), **LIGHT[part])
    back = ridges(season, part, [(12, 6, 30, 1.0, 0.46, "wood"), (7.2, 3, 22, 4.0, 0.32, "field"), (4.0, 2.0, 16, 9.0, 0.20, "wood"), (1.6, 1.4, 18, 6.0, 0.10, "field")])
    pic, cover, _ = shot.take(scene, back, SHARP)
    mask = cover > 0.5
    sheet = Sheet([(pic, mask)], 90)
    layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
    # the swing hangs from a branch and never quite stops
    ax, ay = shot.spot(-2.15, 2.75, -0.4)
    dark = part == "night"
    rope, seat, edge = ("#8A8CB4", "#5A5478", "#8C86AC") if dark else ("#EAD9B0", "#B4793E", "#F0C080")
    H, W = 46, 27
    grid = [["."] * W for _ in range(H)]
    for y in range(H - 4):
        for x in (4, W - 5):
            grid[y][x] = "r"
    for x in range(1, W - 1):
        grid[H - 5][x], grid[H - 4][x], grid[H - 3][x] = "e", "s", "s"
    if snow:
        for x in range(2, W - 2):
            grid[H - 6][x] = "w"
    layers.append(pixels(["".join(r) for r in grid], {"r": rope, "s": seat, "e": edge, "w": "#F4F7FF" if not dark else "#A9B8E0"}, shot.cell * 0.95, 0.5, shot.at, (round(ax, 1), round(ay, 1)), (0.5, 0), moves=[move("turn", 5, -5, 5, -5)]))
    if part in ("day", "dawn") and season != "winter":
        for i in range(3):
            wing = [["x.....x", ".xx.xx.", "...x..."], [".......", "xxxxxxx", "...x..."]]
            layers += frames(wing, {"x": "#4A5878" if part == "day" else "#6A5A80"}, shot.cell, 1, 0.1, (0.5, 0.42), (0, i * 11 - 10), phase=i * 0.3, moves=[move("x", 60, -420 - i * 16, 420 - i * 16, phase=0.2, ease="line"), move("y", 6, -4, 4, -4, phase=i * 0.3)])
    layers += air(season, part, (shot.at[0], 0.40), 330)
    layers.append(shot.under({"spring": "#4E8E3A", "summer": "#3E7A30", "autumn": "#7A6E38", "winter": "#DCE4F2"}[season] if part == "day" else {"dawn": "#6E7A5A", "dusk": "#5A4A50", "night": "#121C30"}[part] if not snow else {"dawn": "#C8C0D4", "dusk": "#A08CB0", "night": "#2A3864"}[part]))
    return layers, 0


place(__file__, view)
