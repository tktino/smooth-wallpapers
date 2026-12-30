"""A cafe on the corner of an old street. Writes scenes/ (four seasons, four parts of the day) and live.json. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import *

shot = Shot((0.5, 0.72), (0.0, 2.5, 15), 0, 22.5, 132, 126)
STREET, PLASTER, TRIM, ROOF, WOOD_, METAL, LEAF, CLOTH, POT, BRICK = range(10)


def view(season, part):
    snow, on_ = season == "winter", LAMPS[part]
    trees = [Tree(-3.9, 0.7, 0.84, 31, "round", season, True, 0.15), Tree(5.4, 0.9, 0.80, 32, "round", season, True, 0.15)]

    def parts(x, y, z):
        curb = 0.14 * np.clip((1.75 - z) * 14, 0, 1)
        yield y - curb, STREET
        X, Z = x - 0.7, z + 2.4
        body = np.maximum(box(X, y - 2.4, Z, 2.55, 2.4, 1.9), ((X + Z) * 0.7071 - 2.75))   # the corner is cut off
        yield body, PLASTER
        band = lambda h, e, o: np.maximum(np.abs(y - h) - e, np.maximum(np.maximum(np.abs(X) - 2.55 - o, np.abs(Z) - 1.9 - o), (X + Z) * 0.7071 - 2.75 - o))
        trim = np.minimum(np.minimum(band(2.18, 0.07, 0.10), band(4.78, 0.09, 0.16)), band(0.28, 0.20, 0.04))
        for cx in (-1.55, 0.05, 1.45):                            # frames of the windows upstairs, and their boxes
            f = np.maximum(box(X - cx, y - 3.35, Z - 1.92, 0.42, 0.66, 0.06), -box(X - cx, y - 3.35, Z - 1.92, 0.33, 0.57, 0.2))
            trim = np.minimum(trim, np.minimum(f, box(X - cx, y - 2.66, Z - 1.99, 0.52, 0.04, 0.14)))
        yield trim, TRIM
        rz = np.abs(Z) * 0.70 + (y - 6.00) * 0.71
        roof = np.maximum(np.maximum(np.maximum(rz, np.abs(X) * 0.80 + (y - 6.20) * 0.60 - 0.45), 4.84 - y), (X + Z) * 0.7071 - 2.95 + (y - 4.84) * 0.8)
        yield roof + 0.012 * np.sin(y * 30), ROOF
        dorm = np.minimum(np.maximum(np.maximum(np.abs(X + 0.7) - 0.36, np.abs(Z - 0.9) - 0.75), np.maximum(y - 5.72 + np.abs(X + 0.7) * 0.7, 4.8 - y)), 9)
        yield dorm, PLASTER
        yield np.maximum(np.maximum(np.abs(y - 5.80 + np.abs(X + 0.7) * 0.7) - 0.05, np.abs(X + 0.7) - 0.48), np.abs(Z - 0.95) - 0.78), ROOF
        yield box(X - 1.5, y - 5.75, Z + 0.4, 0.22, 0.60, 0.3), BRICK
        # neighbors on both sides
        yield box(x + 5.6, y - 2.05, z + 3.0, 2.35, 2.05, 1.6), BRICK
        yield np.maximum(np.abs(z + 3.0) * 0.62 + (y - 5.15) * 0.78, np.maximum(np.abs(x + 5.6) - 2.5, 4.0 - y)), ROOF
        yield box(x - 6.6, y - 2.35, z + 3.2, 2.3, 2.35, 1.6), BRICK
        yield np.maximum(np.abs(z + 3.2) * 0.62 + (y - 5.75) * 0.78, np.maximum(np.abs(x - 6.6) - 2.45, 4.6 - y)), ROOF
        # the awning with its edge
        t = np.clip((Z - 1.9) / 1.05, 0, 1)
        aw = np.maximum(np.abs(y - (2.02 - 0.52 * t)) - 0.03, np.maximum(np.abs(X + 0.62) - 1.88, np.maximum(1.9 - Z, Z - 2.95)))
        lip = np.maximum(np.maximum(np.abs(Z - 2.95) - 0.02, np.abs(X + 0.62) - 1.88), np.maximum(y - 1.51, 1.33 - 0.05 * np.abs(np.sin(X * 9.4)) - y))
        yield np.minimum(aw, lip) * 0.85, CLOTH
        # two tables, their chairs, and a sign that stands on the street
        d, w = None, None
        for tx, tz in ((-1.0, 1.05), (1.15, 1.15)):
            r = np.hypot(x - tx, z - tz)
            e = np.minimum(np.maximum(r - 0.36, np.abs(y - 0.86) - 0.025), np.minimum(np.maximum(r - 0.028, np.abs(y - 0.5) - 0.36), np.maximum(r - 0.20, np.abs(y - 0.17) - 0.02)))
            d = e if d is None else np.minimum(d, e)
            for s in (-1, 1):
                cx = x - tx - s * 0.62
                e = box(cx, y - 0.60, z - tz, 0.19, 0.022, 0.19, 0.01)
                e = np.minimum(e, np.maximum(box(cx - s * 0.18, y - 0.86, z - tz, 0.02, 0.26, 0.19), 0.03 - np.abs(np.modf(np.abs((z - tz) * 8 + 20))[0] - 0.5) * 0.12))
                e = np.minimum(e, box(np.abs(cx) - 0.16, y - 0.36, np.abs(z - tz) - 0.16, 0.016, 0.24, 0.016))
                w = e if w is None else np.minimum(w, e)
        yield w, WOOD_
        by, bz = spin(y - 0.55, z - 1.45, 12)
        yield np.maximum(box(x - 2.55, by, bz, 0.30, 0.42, 0.025), -9), WOOD_
        r = np.hypot(x + 2.75, z - 1.35)                           # the lamp post
        lamp = np.minimum(np.minimum(tube(r, y - 1.6, 0.045, 1.6), turned(r, y, [(0.1, 0.17), (0.35, 0.13), (0.6, 0.06), (0.7, 0.05)])), np.minimum(turned(r, y, [(3.10, 0.05), (3.16, 0.16), (3.20, 0.12)], False), turned(r, y, [(3.62, 0.24), (3.70, 0.17), (3.84, 0.04), (3.92, 0.02)], False)))
        yield np.minimum(d, lamp), METAL
        yield turned(r, y, [(3.18, 0.12), (3.40, 0.18), (3.62, 0.20)], False), 10
        p_ = None
        for t_ in trees:
            q = np.hypot(x - t_.x, z - t_.z)
            e = np.maximum(turned(q, y, [(0.10, 0.36), (0.62, 0.46), (0.70, 0.48)], False), 0 * y - 9)
            p_ = e if p_ is None else np.minimum(p_, e)
        for bx in (-2.0, 1.95):
            p_ = np.minimum(p_, box(x - bx, y - 0.34, z + 0.25, 0.42, 0.22, 0.18, 0.02))
        yield p_, POT
        yield together_trees(trees, "wood", x, y, z), WOOD_
        l = together_trees(trees, "leaf", x, y, z)
        b = None                                                 # flowers in the boxes
        for bx, by_, bz_, k in ((-2.0, 0.66, -0.25, 0.36), (1.95, 0.66, -0.25, 0.36), (-0.85, 2.84, -0.36, 0.44), (0.75, 2.84, -0.36, 0.44), (2.15, 2.84, -0.36, 0.44)):
            e = ball(x - bx, y - by_, z - bz_, k, 0.15, 0.14)
            b = e if b is None else np.minimum(b, e)
        b = (b + 0.16 * (rough(x * 9, y * 9, z * 9, 2) - 0.5)) * 0.6
        yield np.minimum(l, b), LEAF

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#9A9088", "#F0D9A8", "#FBF6EC", "#7A4A44", "#8A5A38", "#2E3A40", "#4A9236", "#C8323C", "#B4643E", "#A86A54", "#FFE0A0")])[m].copy()
        emit = np.zeros_like(base)
        X, Z = x - 0.7, z + 2.4
        s = m == STREET
        walk = z < 1.75
        j = np.floor(z * 3.4)
        tile = chance(np.floor(x * 1.6 + 0.5 * (np.floor(z * 1.6) % 2)), np.floor(z * 1.6))
        line = (np.modf(np.abs(x * 1.6 + 0.5 * (np.floor(z * 1.6) % 2) + 80))[0] < 0.05) | (np.modf(np.abs(z * 1.6 + 80))[0] < 0.06)
        side = rgb("#C9BEB0") * (0.82 + 0.25 * tile)[:, None] * np.where(line, 0.62, 1)[:, None]
        u, v = np.modf(np.abs(x * 3.0 + 0.5 * (j % 2) + 90))[0] - 0.5, np.modf(np.abs(z * 3.4 + 90))[0] - 0.5
        stone = np.clip((0.50 - np.maximum(np.abs(u) ** 1.5 * 1.4, np.abs(v) ** 1.5 * 1.4)) * 5, 0.25, 1)
        cob = mix(rgb("#8A8690"), rgb("#B0A8A4"), chance(np.floor(x * 3.0 + 0.5 * (j % 2) + 90), j)) * stone[:, None] * (0.8 + 0.3 * rough(x * 4, z * 4))[:, None]
        base = np.where(s[:, None], np.where(walk[:, None], side, cob), base)
        base = np.where((s & (np.abs(z - 1.72) < 0.09))[:, None], rgb("#D8D0C4"), base)
        gloss = s * 0.35
        w = m == PLASTER
        base = np.where(w[:, None], base * (0.84 + 0.24 * rough(x * 2.5, y * 2.5, z * 2.5) + 0.05 * rough(x * 14, y * 14))[:, None], base)
        b = m == BRICK
        base = np.where((b & (x < 0))[:, None], rgb("#8FA9A8"), np.where((b & (x > 4))[:, None], rgb("#C98A72"), base))
        row = np.floor(y * 7)
        base = np.where(b[:, None], base * (0.74 + 0.32 * chance(np.floor(x * 3.4 + 0.5 * (row % 2)), row) - 0.14 * (np.modf(np.abs(y * 7))[0] < 0.14))[:, None], base)
        front = (n[:, 2] > 0.6)

        def window(on, u, v, a, h, cross, bright, tint="#FFC868"):
            nonlocal base, emit
            fr, gl = on & (np.abs(u) < a + 0.06) & (np.abs(v) < h + 0.06), on & (np.abs(u) < a) & (np.abs(v) < h) & (np.abs(u) > cross) & (np.abs(v - h * 0.3) > cross)
            base = np.where(fr[:, None], rgb("#FBF6EC"), base)
            base = np.where(gl[:, None], mix(rgb("#2C3C52"), rgb("#8FB4CC"), np.clip((u + v) * 0.8 + 0.3, 0, 0.7)), base)
            emit = np.where(gl[:, None], rgb(tint) * (bright * on_ * (0.75 + 0.4 * np.exp(-(u * u + (v + 0.1) ** 2) * 5)))[:, None], emit)
        for i, cx in enumerate((-1.55, 0.05, 1.45)):
            window(w & front & (y > 2.3) & (y < 4.6), X - cx, y - 3.35, 0.32, 0.56, 0.022, 1.15 * (i != 1))
            c = w & front & (np.abs(np.abs(X - cx) - 0.60) < 0.17) & (np.abs(y - 3.35) < 0.62)
            base = np.where(c[:, None], rgb("#4E8A86") * (0.7 + 0.45 * (np.modf(np.abs(y * 11))[0] < 0.6))[:, None], base)
        window(w & front & (y > 4.85), X + 0.7, y - 5.16, 0.17, 0.22, 0.02, 1.2)
        # the shop: dark green wood, two big panes, a glass door
        shop = w & front & (y < 2.12) & (y > 0.45) & (np.abs(X + 0.62) < 1.85)
        base = np.where(shop[:, None], rgb("#28604E") * (0.8 + 0.3 * rough(x * 3, y * 12))[:, None], base)
        for cx, a in ((-1.72, 0.62), (0.52, 0.58)):
            window(shop, X - cx, y - 1.22, a, 0.52, 0.018, 1.35)
        u, v = X + 0.60, y - 1.02
        window(shop, u, v - 0.12, 0.27, 0.62, 0.0, 1.35)
        # shapes inside the bright panes: shelves, cups, a plant
        if on_ or True:
            in_ = shop & (y > 0.75) & (y < 1.7) & ((np.abs(X + 1.72) < 0.6) | (np.abs(X - 0.52) < 0.56))
            sh = in_ & (np.abs(y - 1.02) < 0.022) | in_ & (np.modf(np.abs(X * 5.2 + 9))[0] < 0.42) & (y > 1.02) & (y < 1.15)
            emit = np.where(sh[:, None], emit * 0.25, emit)
            base = np.where(sh[:, None], rgb("#5A3A28"), base)
        for sgn, x0 in ((b & front & (x < 0), -5.6), (b & front & (x > 4), 6.6)):
            for cx in (-1.4, 0.0, 1.4):
                for k, cy in enumerate((1.25, 3.0)):
                    window(sgn & (np.abs(x - x0 - cx) < 0.5) & (np.abs(y - cy) < 0.7), x - x0 - cx, y - cy, 0.27, 0.45, 0.02, 1.05 * (chance(cx * 3 + 9, k, x0) > 0.4))
        c = m == CLOTH
        base = np.where(c[:, None], np.where((np.modf(np.abs(X * 2.66 + 20))[0] < 0.5)[:, None], rgb("#D8383F"), rgb("#FFF6E8")), base)
        r = m == ROOF
        base = np.where(r[:, None], base * (0.66 + 0.5 * chance(np.floor(x * 5 + 0.5 * (np.floor(y * 6) % 2)), np.floor(y * 6)))[:, None], base)
        k = m == WOOD_
        base = np.where(k[:, None], base * (0.68 + 0.55 * rough(x * 9, y * 9, z * 9))[:, None], base)
        board = k & (np.abs(x - 2.55) < 0.25) & (np.abs(y - 0.55) < 0.35) & (z > 1.40) & (z < 1.62)
        chalk = board & (((np.abs(y - 0.75) < 0.035) & (np.abs(x - 2.55) < 0.17)) | ((np.abs(y - 0.40) < 0.018) & (np.abs(x - 2.50) < 0.13)) | ((np.abs(y - 0.33) < 0.018) & (np.abs(x - 2.57) < 0.12)) | (np.abs(np.hypot((x - 2.55) / 1.3, y - 0.57) - 0.065) < 0.02))
        base = np.where(board[:, None], rgb("#22302C"), base)
        base = np.where(chalk[:, None], rgb("#FFF6E8"), base)
        q = m == POT
        base = np.where(q[:, None], base * (0.8 + 0.3 * rough(x * 6, y * 6))[:, None], base)
        l = m == LEAF
        if l.any():
            col = leaf_colors(trees, p[l], n[l])
            box_ = (np.min([np.hypot(p[l][:, 0] - t.x, p[l][:, 2] - t.z) for t in trees], 0) > 1.6 * 0.95) | (p[l][:, 1] < 0.9)
            kk = chance(np.floor(p[l][:, 0] * 12), np.floor(p[l][:, 1] * 12), np.floor(p[l][:, 2] * 12))
            fl = np.stack([rgb(c_) for c_ in {"spring": ("#F47AB0", "#FFE14A", "#FFFFFF"), "summer": ("#F2463C", "#FF8AA0", "#F2463C"), "autumn": ("#E07A2A", "#B85AA8", "#EDB83E"), "winter": ("#D8343C", "#2F6B44", "#2F6B44")}[season]])
            col = np.where(box_[:, None], np.where((kk < 0.42)[:, None], fl[(kk * 7.1 * 3).astype(int) % 3], rgb("#3E7E3A") * (0.7 + 0.5 * kk)[:, None]), col)
            base[l] = col
        g = m == 10
        emit = np.where(g[:, None], mix(rgb("#C8D4D8") * 0.7, rgb("#FFD98A") * 1.5, np.full(len(x), min(1, on_ * 1.1))), emit)
        if snow:
            up = ~(s | g)
            base = np.where(up[:, None], snowy(base, n, p, 0.95), base)
            lane = np.clip(0.35 + 1.2 * (rough(x * 0.7, z * 1.6, 3.0) - 0.35), 0, 1)
            base = np.where(s[:, None], mix(base, rgb("#EEF3FC"), lane * np.where(walk, 0.75, 0.9)), base)
        if season == "autumn":
            f = s & (chance(np.floor(x * 7), np.floor(z * 5), 2.0) < 0.05 + 0.25 * np.exp(-((np.abs(x - 0.75) - 4.6) / 1.0) ** 2 - ((z - 1.0) / 1.2) ** 2))
            base = np.where(f[:, None], np.stack([rgb(q_) for q_ in LEAVES["autumn"]])[(chance(np.floor(x * 7), np.floor(z * 5)) * 3).astype(int) % 3], base)
        return dict(base=base, emit=emit, thin=l * 0.35, gloss=gloss, lamp=np.where(np.isin(m, (PLASTER, TRIM, BRICK, ROOF)), 0.15, 1.0))

    lamps = [((-2.75, 3.4, 1.9), "#FFC468", 2.1 * on_), ((-1.0, 1.4, 1.0), "#FFB45A", 1.5 * on_), ((1.2, 1.3, 0.8), "#FFB45A", 1.4 * on_)] if on_ else []
    scene = Scene(parts, surface, [((-12, -0.02, -5.5), (12, 0.2, 12.2)), ((-8.6, 0, -5.2), (9.4, 7.1, 1.9))], heaven(part), lamps=lamps, airy=(10,), **LIGHT[part])

    def back(o, d):                                              # roofs of the town behind
        x, y, ok = far_away(d)
        pics = []
        for k, (w, low, high, haze) in enumerate(((9, 9, 9, 0.42), (7, 6, 7, 0.26))):
            i = np.floor(x / w + k * 0.4)
            f = (x / w + k * 0.4 - i - 0.5) * w
            top = low + high * chance(i, k, 2.0)
            on = ok & (y < top - np.abs(f) * 0.75 * (chance(i, k) > 0.35))
            wall_ = np.stack([rgb(c) for c in ("#C8A890", "#A8B4B0", "#D8C49A", "#B89098")])[(chance(i, k, 5.0) * 4).astype(int) % 4]
            c = np.where((y > top - np.abs(f) * 0.75 - 1.6)[:, None], rgb("#EEF3FC" if snow else "#8A5A50"), wall_)
            c = far_color(c * (0.85 + 0.2 * (f < 0))[:, None], part, haze)
            win = on & (np.abs(np.modf(np.abs(f / 1.9 + 20))[0] - 0.5) < 0.2) & (np.abs(np.modf(np.abs(y / 2.6 + 20))[0] - 0.5) < 0.22) & (y < top - np.abs(f) * 0.75 - 2.4)
            c = np.where(win[:, None], np.where((chance(np.floor(f / 1.9), np.floor(y / 2.6), i) < 0.5)[:, None], rgb("#FFC868") * max(on_, 0.0) + rgb("#4A5870") * (1 - on_) * 0.6, c * 0.6), c)
            pics.append((c, on))
        return layer(pics)

    pic, cover, _ = shot.take(scene, back, SHARP)
    mask = cover > 0.5
    sheet = Sheet([(pic, mask)], 90)
    layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
    if on_:
        a, b, c = shot.spot(-2.75, 3.4, 1.35), shot.spot(-1.0, 1.2, -0.4), shot.spot(1.2, 1.2, -0.4)
        layers += halo(shot.at, [(*a, 66)], "#FFCF80", 0.44 * on_, (0.85, 1, 0.92, 1, 0.85), every=5, depth=0.36, levels=4)
        layers += halo(shot.at, [(*b, 74), (*c, 66)], "#FFB45A", 0.20 * on_, every=6, depth=0.35, levels=3)
    for tx, tz in ((-0.85, 1.15), (1.28, 1.25)):                  # cups that steam
        a = shot.spot(tx, 0.89, tz)
        layers.append(pixels(["www.", "wwwh", "ssh.", "www."], {"w": {"day": "#FFFFFF", "dawn": "#FFE8DC", "dusk": "#F4C8B0", "night": "#C8C4DC"}[part], "s": "#B8A0A0", "h": "#D8C8C8"}, shot.cell, 0.5, shot.at, (round(a[0], 1), round(a[1], 1)), (0.5, 1)))
        layers += smoke(shot.at, (round(a[0], 1), round(a[1] - 6, 1)), 1.0, part, 4, 26, 2, 4, 0.52)
    sx, sy = shot.spot(2.2, 6.4, -2.8)
    layers += smoke(shot.at, (round(sx, 1), round(sy, 1)), shot.cell, part, 26, 46, 4)
    layers += air(season, part, (shot.at[0], 0.42), 270)
    layers.append(shot.under({"dawn": "#6A5E6A", "day": "#7C7674" if not snow else "#C4CCDA", "dusk": "#4A3A50", "night": "#161A34"}[part]))
    return layers, 0


place(__file__, view)
