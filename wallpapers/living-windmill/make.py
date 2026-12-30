"""A windmill between fields and a canal. Writes scenes/ (four seasons, four parts of the day) and live.json. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import *

shot = Shot((0.5, 0.71), (0.0, 3.0, 17), 0, 22.5, 132, 134)
LAND, BRICK, THATCH, CAP, WOOD_, LEAF, WHITE, REED = range(8)
HUB = (0.9, 4.55, -0.35)


def view(season, part):
    trees = [Tree(7.4, -5.5, 1.0, 12, "tall", season), Tree(8.9, -5.0, 1.1, 13, "round", season, True), Tree(-8.6, -8, 1.1, 14, "tall", season), Tree(-7.0, -8.5, 1.2, 15, "round", season), Tree(-10.2, -7, 1.1, 16, "tall", season)]

    def land(x, z):
        c = np.abs(x + 3.1 + 0.16 * z + 0.4 * np.sin(z * 0.3))    # the canal runs to the horizon
        return np.where(z < -9.0, 0.22, np.clip((c - 1.05) * 0.9, -0.9, 0.22)) + 0.03 * rough(x * 3, z * 3) + 0.25 * np.exp(-((x - 0.9) ** 2 + (z + 3) ** 2) / 9)

    def tall_(x, z):                                             # what stands in the fields
        i = np.modf(np.abs(z * 1.05 + 40))[0]
        row = (np.abs(i - 0.5) < 0.30) & (z > -1.0) & (x > -1.4 + 0.0 * z) & (np.abs(x - 2.0 - 0.06 * z * z * 0.2) > 0.42)
        high = {"spring": 0.40, "summer": 0.62, "autumn": 0.09, "winter": 0.0}[season]
        return np.where(row, high * (0.72 + 0.45 * chance(np.floor(x * np.where(z > 5, 26, 15)), np.floor(z * 1.05 + 40))), 0.0)

    def parts(x, y, z):
        g = land(x, z)
        yield np.minimum((y - g) * 0.8, 9), LAND
        if season != "winter":
            t = (y - g - tall_(x, z)) * 0.30
            yield np.where(z > -1.4, np.maximum(t, -9), 9.0), REED
        X, Y, Z = x - 0.9, y - 0.3, z + 2.6
        a = np.arctan2(Z, X)
        r8 = np.hypot(X, Z) * np.cos((np.modf(np.abs(a / 0.7854 + 8.5))[0] - 0.5) * 0.7854) / 0.98
        yield turned(r8, Y, [(0, 1.62), (0.55, 1.58), (1.10, 1.55)], False), BRICK
        yield turned(r8, Y, [(1.25, 1.50), (2.6, 1.15), (4.0, 0.88)], False), THATCH
        stage = np.maximum(np.abs(Y - 1.18) - 0.05, r8 - 2.25)
        q = np.modf(np.abs(a / 0.3927 + 8))[0] - 0.5
        rail = np.minimum(np.maximum(np.abs(r8 - 2.18) - 0.03, np.abs(Y - 1.62) - 0.025), np.maximum(np.maximum(np.abs(q) * 0.3927 * r8 - 0.03, np.abs(r8 - 2.18) - 0.03), np.abs(Y - 1.42) - 0.22))
        prop = np.maximum(np.maximum(np.abs(q) * 0.3927 * r8 - 0.04, np.abs((r8 - 1.55) - (Y - 0.45) * 0.95) * 0.7 - 0.05), np.maximum(0.45 - Y, Y - 1.18))
        shaft = tube(np.hypot(X, Y - 4.25), Z - 1.6, 0.10, 0.95)
        yield np.minimum(np.minimum(stage, rail), np.minimum(prop, shaft)), WOOD_
        cap = np.maximum(ball(X, Y - 4.0, Z + 0.05, 0.95, 0.85, 1.25), 3.98 - Y)
        yield cap, CAP
        yield np.maximum(np.abs(r8 - 0.93) - 0.05, np.abs(Y - 4.0) - 0.06), WHITE
        # a small bridge over the canal
        bx, bz = x + 3.35, z + 1.4
        arch = 0.42 - 0.11 * bx * bx
        bridge = np.maximum(np.abs(y - 0.18 - arch) - 0.05, np.maximum(np.abs(bx) - 1.75, np.abs(bz) - 0.55)) * 0.8
        rails = np.maximum(np.minimum(np.abs(y - 0.72 - arch) - 0.03, np.maximum(np.abs(np.modf(np.abs(bx / 0.58 + 20))[0] - 0.5) * 0.58 - 0.035, np.maximum(y - 0.72 - arch, arch - y))), np.maximum(np.abs(np.abs(bz) - 0.52) - 0.03, np.abs(bx) - 1.75)) * 0.8
        yield rails, WHITE
        yield bridge, WOOD_
        yield together_trees(trees, "wood", x, y, z), WOOD_
        yield together_trees(trees, "leaf", x, y, z), LEAF

    snow, on_ = season == "winter", LAMPS[part]

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#5FAE42", "#B8604A", "#A88A62", "#5A6076", "#6E4C34", "#4A9236", "#F6F2E8", "#5FAE42")])[m].copy()
        emit = np.zeros_like(base)
        g, h = m == LAND, land(x, z)
        c = meadow(season, p, n, 0.06)
        earth = rgb("#7A5C42") * (0.62 + 0.55 * rough(x * 7, z * 7))[:, None]
        field = (z > -1.2) & (x > -1.4)
        furrow = np.abs(np.modf(np.abs(z * 1.05 + 40))[0] - 0.5) < 0.30
        if snow:
            c = np.where((field & ~furrow & (chance(np.floor(x * 9), np.floor(z * 9)) < 0.55))[:, None], mix(earth, c, np.full(len(x), 0.45)), c)
        else:
            c = np.where(field[:, None], earth, c)
        way = np.abs(x - 2.0 - 0.06 * z * z * 0.2) < 0.42
        c = np.where((way & (z > -2.2))[:, None], rgb("#D8C49A" if not snow else "#DCE2EE") * (0.78 + 0.3 * rough(x * 7, z * 7))[:, None], c)
        c = mix(c, earth, np.clip((0.10 - h) * 7, 0, 1) * (0.5 if snow else 1))
        base = np.where(g[:, None], c, base)
        r = m == REED
        if r.any():
            up = np.clip((y - h) / np.maximum(tall_(x, z), 0.05), 0, 1)
            band = np.floor(np.abs(z * 1.05 + 40)).astype(int)
            if season == "spring":
                head = np.stack([rgb(q) for q in ("#E8324A", "#FFD23A", "#F46AA8", "#FF8A2A", "#B565E0", "#FFF4F0")])[band % 6] * (0.70 + 0.55 * chance(np.floor(x * np.where(z > 5, 26, 15)), band))[:, None]
                q = np.where((up > 0.50)[:, None], head, rgb("#4E9A44") * (0.6 + 0.6 * chance(np.floor(x * 22), band))[:, None])
            elif season == "summer":
                q = mix(rgb("#B8862E"), rgb("#FFDC78"), up * 0.8 + 0.35 * chance(np.floor(x * 24), np.floor(y * 14), band) - 0.1)
                poppy = (chance(np.floor(x * np.where(z > 5, 22, 12)), band, 4.0) < 0.035) & (up > 0.75)
                q = np.where(poppy[:, None], rgb("#F0442E"), q)
            else:
                q = mix(rgb("#8A6A3C"), rgb("#D8B468"), chance(np.floor(x * 16), np.floor(z * 12)))
            base = np.where(r[:, None], np.where((tall_(x, z) > 0.02)[:, None], q, np.where(field[:, None], earth, c)), base)
        X, Y, Z = x - 0.9, y - 0.3, z + 2.6
        a = np.arctan2(Z, X)
        b = m == BRICK
        row = np.floor(Y * 9)
        base = np.where(b[:, None], np.where(((np.modf(np.abs(Y * 9))[0] < 0.16) | (np.modf(np.abs(a * 9 + 0.5 * (row % 2) + 40))[0] < 0.10))[:, None], rgb("#CDB9A0"), base * (0.72 + 0.5 * chance(np.floor(a * 9 + 0.5 * (row % 2) + 40), row))[:, None]), base)
        t = m == THATCH
        base = np.where(t[:, None], base * (0.52 + 0.75 * rough(a * 26, Y * 2.2, 1.0, 3) + 0.12 * (np.modf(np.abs(Y * 2.6))[0] < 0.12))[:, None], base)

        def window(cy, half, high, mat):
            nonlocal base, emit
            at = (np.abs(X) < half + 0.05) & (np.abs(Y - cy) < high + 0.05) & (Z > 0.3) & (m == mat)
            base = np.where(at[:, None], rgb("#F6F2E8"), base)
            gl = (np.abs(X) < half) & (np.abs(Y - cy) < high) & (Z > 0.3) & (m == mat) & (np.abs(X) > 0.02) & (np.abs(Y - cy) > 0.02)
            base = np.where(gl[:, None], rgb("#33475F"), base)
            emit = np.where(gl[:, None], rgb("#FFC868") * 1.25 * on_, emit)
        window(2.0, 0.17, 0.22, THATCH)
        window(3.1, 0.13, 0.17, THATCH)
        door = b & (np.abs(X) < 0.32) & (Y < 0.95) & (Z > 0)
        base = np.where((b & (np.abs(X) < 0.40) & (Y < 1.02) & (Z > 0))[:, None], rgb("#F6F2E8"), base)
        base = np.where(door[:, None], rgb("#2F6B58") * (0.7 + 0.4 * (np.modf(np.abs(X * 9 + 9))[0] < 0.85))[:, None], base)
        w = m == WOOD_
        base = np.where(w[:, None], base * (0.65 + 0.6 * rough(x * 8, y * 8, z * 4))[:, None], base)
        c_ = m == CAP
        base = np.where(c_[:, None], base * (0.8 + 0.35 * (np.modf(np.abs(a * 7 + 20))[0] < 0.8))[:, None], base)
        l = m == LEAF
        if l.any():
            base[l] = leaf_colors(trees, p[l], n[l])
        if snow:
            base = np.where((~g)[:, None], snowy(base, n, p, 0.95), base)
        return dict(base=base, emit=emit, thin=(l | r) * 0.40, lamp=np.where(np.isin(m, (BRICK, THATCH, CAP)), 0.15, 1.0))

    lamps = [((0.9, 1.4, 0.6), "#FFB45A", 1.6 * on_)] if on_ else []
    scene = Scene(parts, surface, [((-60, -0.9, -60), (60, 0.95, 14)), ((-3.2, 0, -5.2), (3.4, 5.6, 0.3)), ((-13, 0, -11), (-5, 5.0, -5)), ((5.4, 0, -8), (11.5, 5.0, -3))], heaven(part), lamps=lamps, water=0.0, deep={"dawn": "#4A5E8C", "day": "#1E6A92", "dusk": "#4A3A72", "night": "#0A1838"}[part], ripple=0.5, airy=(REED,), **LIGHT[part])
    back = ridges(season, part, [(4.2, 1.6, 26, 3.0, 0.42, "wood"), (2.4, 1.2, 20, 7.0, 0.26, "wood"), (1.2, 0.5, 24, 5.0, 0.12, "field")], 0.0)
    pic, cover, _ = shot.take(scene, back, SHARP)
    mask = cover > 0.5
    # ---- the sails: a cross of lattice and cloth that turns. Drawn flat, turned by the launcher
    N = 126
    u, v = np.meshgrid(np.arange(N) + 0.5 - N / 2, N / 2 - np.arange(N) - 0.5)
    sail, on = np.zeros((N, N, 3), F), np.zeros((N, N), bool)
    for k in range(4):
        a, b = spin(u, v, 90 * k + 0.001)
        spar = (np.abs(b) < 1.3) & (a > 0) & (a < 61)
        cloth = (b > 1.2) & (b < 11.5) & (a > 13) & (a < 60)
        grid = cloth & ((np.modf(np.abs(a / 5.2))[0] < 0.20) | (np.abs(b - 11) < 0.8) | (np.abs(b - 6.2) < 0.55))
        full = cloth & (b < 11) & (a < 47)
        sail[full], on = mix(rgb("#EADFC6"), rgb("#FFFBEF"), rough(a / 9, b / 4))[full], on | full
        sail[grid], on = rgb("#8A5C3C"), on | grid
        sail[spar], on = rgb("#6A4630"), on | spar
    hub = np.hypot(u, v) < 4.5
    sail[hub], on = rgb("#4A3428"), on | hub
    tone_ = LIGHT[part]
    sail = np.clip(sail * (rgb(tone_["warm"]) * tone_["bright"] * 0.62 + rgb(tone_["cool"]) * tone_["dim"] * 0.75), 0, 1) ** (1 / 2.2)
    sheet = Sheet([(pic, mask), (sail, on)], 90)
    layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
    hx, hy = shot.spot(*HUB)
    layers += sheet.cut(sheet.rows(sail, on), shot.cell, 0.5, shot.at, (0, 0), (0.5, 0.5))
    layers[-1]["off"], layers[-1]["hold"] = [round(hx, 1), round(hy, 1)], [0.5, 0.5]
    layers[-1]["moves"] = [move("turn", 20, 360, 0, ease="line")]
    glint = {"dawn": "#FFE6D6", "day": "#FFFFFF", "dusk": "#FFC89A", "night": "#C4D4FF"}[part]
    if on_:
        wx, wy = shot.spot(0.9, 2.3, -1.3)
        layers += halo(shot.at, [(wx, wy, 44)], "#FFB45A", 0.24 * on_, every=5, depth=0.35, levels=3)
    if part in ("day", "dawn") and not snow:
        wing = [["x.....x", ".xx.xx.", "...x..."], [".......", "xxxxxxx", "...x..."]]
        for i in range(3):
            layers += frames(wing, {"x": "#4A5878" if part == "day" else "#6A5A80"}, shot.cell, 1, 0.1, (0.5, 0.44), (0, i * 11 - 10), phase=i * 0.3, moves=[move("x", 60, 420 + i * 16, -420 + i * 16, phase=0.6, ease="line"), move("y", 6, -4, 4, -4, phase=i * 0.3)])
    layers += air(season, part, (shot.at[0], 0.44), 260)
    layers.append(shot.under({"spring": "#5A4634", "summer": "#8A6428", "autumn": "#5A4634", "winter": "#C4CCDC"}[season] if part == "day" else {"dawn": "#5E4A48", "dusk": "#46303E", "night": "#10142A"}[part]))
    return layers, 0


place(__file__, view)
