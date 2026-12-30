"""A lighthouse on the rocks, with the house of its keeper. Writes scenes/ (four seasons, four parts of the day) and live.json. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import *

shot = Shot((0.5, 0.68), (0.0, 3.6, 19), 0, 20, 124, 158)
ROCK, TOWER, RED, GLASS, WALL_, ROOF, METAL, WOOD_ = range(8)


def view(season, part):
    snow, on_ = season == "winter", LAMPS[part]
    night_light = {"dawn": 0.8, "day": 0.35, "dusk": 1.0, "night": 1.0}[part]

    def rock(x, y, z):
        top = 1.55 * np.exp(-((x - 1.6) / 5.2) ** 4 - ((z + 3.0) / 3.0) ** 4) - 0.75
        r = rough(x * 0.75, z * 0.75, y * 0.9, 5)
        ledge = np.round((top + 0.9 * (r - 0.5)) * 4) / 4
        return (y - 0.55 * (top + 0.9 * (r - 0.5)) - 0.45 * ledge - 0.16 * rough(x * 4, y * 4, z * 4, 3)) * 0.52

    def parts(x, y, z):
        yield rock(x, y, z), ROCK
        s = None
        for i, (a, b, q) in enumerate(((-4.6, 1.0, 0.9), (-6.4, -1.5, 1.2), (6.9, 1.2, 1.0), (-2.4, 2.6, 0.55), (4.3, 2.9, 0.7), (9.4, -2, 1.5), (-10, 0.5, 1.3))):
            e = (ball(x - a, y + 0.15, z - b, q, q * 0.75, q * 0.8) + 0.35 * (rough(x * 1.6, y * 1.6, z * 1.6 + i) - 0.5)) * 0.7
            s = e if s is None else np.minimum(s, e)
        yield s, ROCK
        X, Y, Z = x - 2.5, y - 0.70, z + 3.0
        r = np.hypot(X, Z)
        yield turned(r, Y, [(-0.4, 0.98), (0.5, 0.90), (2.0, 0.74), (4.05, 0.60)], False), TOWER
        gal = np.maximum(np.abs(Y - 4.10) - 0.07, r - 0.92)
        a = np.arctan2(Z, X)
        q = (np.modf(np.abs(a / 0.5236 + 9))[0] - 0.5) * 0.5236
        rail = np.minimum(np.maximum(np.abs(r - 0.86) - 0.022, np.abs(np.abs(Y - 4.36) - 0.12) - 0.018), np.maximum(np.maximum(np.abs(q) * 0.86 - 0.022, np.abs(r - 0.86) - 0.022), np.abs(Y - 4.3) - 0.19))
        frame_ = np.maximum(np.maximum(np.abs(r - 0.44) - 0.03, np.abs(Y - 4.52) - 0.38), 0.05 - np.abs(np.abs(q) - 0.2618) * 0.44) if False else np.maximum(np.maximum(np.abs(q) * 0.44 - 0.025, np.abs(r - 0.44) - 0.03), np.abs(Y - 4.52) - 0.38)
        yield np.minimum(np.minimum(gal, rail), frame_), METAL
        yield np.maximum(r - 0.41, np.abs(Y - 4.52) - 0.36), GLASS
        yield np.minimum(turned(r, Y, [(4.88, 0.60), (5.05, 0.44), (5.25, 0.14), (5.30, 0.05)], False), np.maximum(r - 0.02, np.abs(Y - 5.45) - 0.22)), RED
        X, Y, Z = x + 0.45, y - 0.62, z + 3.2
        X, Z = spin(X, Z, 8)
        body = np.minimum(box(X, Y - 0.62, Z, 1.35, 0.85, 0.95), np.maximum(np.maximum(np.abs(Z) * 0.75 + (Y - 2.28) * 0.66, 1.4 - Y), np.abs(X) - 1.35))
        yield body, WALL_
        roof = np.maximum(np.maximum(np.abs(np.abs(Z) * 0.75 + (Y - 2.34) * 0.66) - 0.06, np.abs(X) - 1.52), 1.24 - Y)
        yield np.minimum(roof + 0.012 * np.sin((Y + Z * 0.4) * 26), 9), ROOF
        yield box(X - 0.8, Y - 2.2, Z + 0.1, 0.19, 0.48, 0.19), WALL_
        # steps and a landing down to the sea
        t = np.clip((z + 1.7) / 3.2, 0, 1)
        sx = x - 0.9 + 0.7 * t
        step_ = np.maximum(np.maximum(np.abs(sx) - 0.42, y - (0.80 - 0.62 * np.floor(t * 9) / 9)), np.maximum(-1.75 - z, z - 1.55)) * 0.7
        yield step_, WALL_
        pier = np.minimum(np.maximum(box(x - 0.2, y - 0.24, z - 2.3, 0.62, 0.05, 1.0), -9), np.maximum(tube(np.hypot(np.abs(x - 0.2) - 0.55, (np.modf(np.abs(z / 0.9 + 9.2))[0] - 0.5) * 0.9), y, 0.065, 0.55), np.abs(z - 2.3) - 1.0))
        yield pier, WOOD_

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#7E7468", "#FBF8F0", "#D23A32", "#FFE9A8", "#F2EADA", "#3E5C80", "#38404E", "#7C5C42")])[m].copy()
        emit = np.zeros_like(base)
        g = m == ROCK
        c = base * (0.45 + 0.85 * rough(x * 2.4, y * 4.5, z * 2.4, 5))[:, None]
        green = np.clip((n[:, 1] - 0.62) * 5, 0, 1) * np.clip((y - 0.32) * 5, 0, 1) * np.clip(rough(x * 1.4, z * 1.4) * 3 - 0.75, 0, 1)
        c = mix(c, meadow(season, p, n, 0.16), green)
        c = mix(rgb("#3E4438") * (0.6 + 0.6 * rough(x * 6, y * 6, z * 6))[:, None], c, np.clip((y - 0.02 - 0.16 * rough(x * 3, z * 3)) * 9, 0, 1))
        base = np.where(g[:, None], c, base)
        X, Y, Z = x - 2.5, y - 0.70, z + 3.0
        t = m == TOWER
        stripe = (np.floor((Y + 0.40) / 0.90) % 2 == 1)
        base = np.where((t & stripe)[:, None], rgb("#D23A32"), base)
        base = np.where(t[:, None], base * (0.82 + 0.22 * rough(np.arctan2(Z, X) * 5, Y * 5) + 0.05 * (np.modf(np.abs(Y * 6))[0] > 0.1))[:, None], base)
        for cy in (0.95, 2.05, 3.1):
            w = t & (np.abs(X + 0.05) < 0.12) & (np.abs(Y - cy) < 0.19) & (Z > 0)
            base = np.where((t & (np.abs(X + 0.05) < 0.17) & (np.abs(Y - cy) < 0.24) & (Z > 0))[:, None], rgb("#38404E"), base)
            base = np.where(w[:, None], rgb("#33475F"), base)
            emit = np.where(w[:, None], rgb("#FFC868") * 1.2 * on_, emit)
        gl = m == GLASS
        emit = np.where(gl[:, None], mix(rgb("#8FC4E0") * 0.6, rgb("#FFF0B0") * 1.5, np.full(len(x), night_light) * np.exp(-((X / 0.3) ** 2 + ((Y - 4.5) / 0.3) ** 2) * 0.6)), emit)
        X, Y, Z = x + 0.45, y - 0.62, z + 3.2
        X, Z = spin(X, Z, 8)
        h = m == WALL_
        base = np.where(h[:, None], base * (0.84 + 0.25 * rough(x * 5, y * 5, z * 5))[:, None], base)
        front = h & (Z > 0.93) & (Y < 1.5) & (np.abs(X) < 1.36)
        for cx in (-0.85, 0.85):
            u, v = X - cx, Y - 0.72
            base = np.where((front & (np.abs(u) < 0.29) & (np.abs(v) < 0.33))[:, None], rgb("#3E5C80"), base)
            w = front & (np.abs(u) < 0.23) & (np.abs(v) < 0.27) & (np.abs(u) > 0.02) & (np.abs(v) > 0.02)
            base = np.where(w[:, None], rgb("#33475F"), base)
            emit = np.where(w[:, None], rgb("#FFC868") * 1.25 * on_, emit)
        base = np.where((front & (np.abs(X) < 0.27) & (Y < 1.02))[:, None], rgb("#C8463A") * (0.75 + 0.4 * (np.modf(np.abs(X * 8 + 9))[0] < 0.85))[:, None], base)
        r = m == ROOF
        base = np.where(r[:, None], base * (0.68 + 0.5 * chance(np.floor(X * 5 + 0.5 * (np.floor(Y * 6) % 2)), np.floor(Y * 6)))[:, None], base)
        w = m == WOOD_
        base = np.where(w[:, None], base * (0.62 + 0.65 * rough(x * 3, y * 9, z * 12))[:, None], base)
        if snow:
            keep = gl | (t & (n[:, 1] < 0.5))
            base = np.where(keep[:, None], base, snowy(base, n, p, 0.92 * np.clip((y - 0.05) * 6, 0, 1)))
        return dict(base=base, emit=emit, gloss=(m == GLASS) * 0.8, lamp=np.where(np.isin(m, (TOWER, WALL_, ROOF)), 0.15, 1.0))

    lamps = [((-0.45, 1.5, -1.6), "#FFB45A", 1.7 * on_)] if on_ else []
    lamps += [((2.5, 5.2, -1.9), "#FFE9A0", 1.2 * night_light)] if part != "day" else []
    scene = Scene(parts, surface, [((-12, -0.6, -7.5), (12, 1.75, 4.2)), ((-2.6, 0, -5.2), (4.2, 6.6, -1.4))], heaven(part), lamps=lamps, water=0.0, deep={"dawn": "#3E6088", "day": "#14688E", "dusk": "#3E3A70", "night": "#081A3A"}[part], ripple=2.2, airy=(GLASS,), **LIGHT[part])
    back = ridges(season, part, [(3.8, 2.6, 34, 13.0, 0.52, "rock"), (1.7, 1.6, 26, 17.0, 0.36, "wood")], 0.0)
    pic, cover, wet = shot.take(scene, back, SHARP)
    mask = cover > 0.5
    sheet = Sheet([(pic, mask)], 88)
    rows = sheet.rows(pic, mask)
    layers = shot.cut(sheet, rows, 0.3)
    H, W = mask.shape
    lake = (wet > 0.6) & (np.arange(H)[:, None] > shot.up + 40)
    cuts = [shot.up + 40, shot.up + 62, shot.up + 90, shot.up + 124, H]
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
        part_ = ["".join(c if q and a <= j < b else "." for c, q in zip(r, l)) for j, (r, l) in enumerate(zip(rows, lake))]
        if i % 2 == 0:
            layers += shot.cut(sheet, part_, 0.31, moves=[move("x", (6, 5, 6)[i // 2], -1.2 - 0.8 * i, 1.2 + 0.8 * i, -1.2 - 0.8 * i)])
    # waves with white tops roll in, each on its own
    foam = {"dawn": ("#FFE9E0", "#C8B0C4"), "day": ("#FFFFFF", "#9CD0E4"), "dusk": ("#FFC8A8", "#A878A4"), "night": ("#A8BCEC", "#46598E")}[part]
    crest = ["....aaaaaaa.........", "..aabbbbbbaaaaa.....", ".abb.......bbbaaaa..", "bb..............bbbb"]
    for i in range(7):
        y = 62 + i * 26
        layers.append(pixels(crest if i % 2 else [r[::-1] for r in crest], {"a": foam[0], "b": foam[1]}, shot.cell * (0.8 + 0.12 * i), 0.33, shot.at, (round((float(chance(i, 1.0)) - 0.5) * 320, 1), y), moves=[move("x", 10, -14, 14, phase=i * 0.29 % 1, ease="line"), move("y", 10, -3, 4, phase=i * 0.29 % 1), move("alpha", 10, (0, 0), (0.25, 0.75), (0.6, 0.6), (0.92, 0), (1, 0), phase=i * 0.29 % 1)]))
    lx, ly = shot.spot(2.5, 5.22, -3.0)
    # the beam sweeps around: two fans of light that grow and shrink as they turn to us and away
    if part != "day":
        for side_, ph in ((1, 0.0), (-1, 0.5)):
            for wide, al in ((26, 0.12), (13, 0.18)):
                fan = poly([(0, -2), (side_ * 250, -wide), (side_ * 250, wide * 0.7), (0, 2)])
                layers.append(path(fan, "#FFF0B4", 0.36, shot.at, (round(lx, 1), round(ly, 1)), alpha=al * night_light, moves=[move("alpha", 10, (0, 0), (0.06, 0.4), (0.25, 1), (0.44, 0.4), (0.5, 0), (1, 0), phase=ph), move("turn", 10, (0, 5 * side_), (0.5, -5 * side_), (1, 5 * side_), phase=ph)]))
        layers += halo(shot.at, [(lx, ly, 52)], "#FFE9A0", 0.42 * night_light, (0.5, 1, 0.5), every=5, depth=0.37, levels=4)
    if on_:
        wx, wy = shot.spot(-0.45, 1.35, -2.2)
        layers += halo(shot.at, [(wx, wy, 50)], "#FFB45A", 0.24 * on_, every=5, depth=0.35, levels=3)
    if part in ("day", "dawn"):
        gull = [["x......x", ".xx..xx.", "...xx..."], ["........", "xxx..xxx", "...xx..."]]
        for i in range(3):
            layers += frames(gull, {"x": "#FFFFFF" if part == "day" else "#FFEDE6"}, shot.cell * (1 + 0.15 * i), 1.5, 0.5, (0.5, 0.43), (0, i * 24), phase=i * 0.3, moves=[move("x", 20, -120 + i * 30, 60 + i * 20, -120 + i * 30, phase=i * 0.33), move("y", 10, -9, 9, -9, phase=i * 0.21)])
    layers.append(shot.under({"dawn": "#54688E", "day": "#1C6C92", "dusk": "#423C70", "night": "#0C1C3E"}[part]))
    return layers, 0


place(__file__, view)
