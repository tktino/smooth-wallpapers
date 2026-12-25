"""Writes live.json: Nowruz: the table of the seven S on a terrace in spring. Sabzeh, samanu, senjed, serkeh, sib, sir and somaq, with a mirror, candles, painted eggs, coins, hyacinths and goldfish. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.74), (0, 3.6, 11), 0.2, 44, 214, 112)
CLOTHS, POT, GRASS_, RIBBON, BOWL, PASTE, FRUIT, GLASS, VINEGAR, APPLE, GARLIC, SPICE, FRAME, MIRROR, WAX, HOLDER, EGG, COIN, LEAF, BLOOM, WATER, WALL = range(22)
r = np.random.RandomState(6)
BOWLS = [(-1.70, 1.35, PASTE), (-0.62, 1.72, FRUIT), (0.50, 1.72, SPICE)]
SENJED = [(-0.62 + 0.24 * a * math.cos(b), 0.36 + 0.10 * (1 - a), 1.72 + 0.24 * a * math.sin(b)) for a, b in [(q, i * 2.4) for i, q in enumerate((0.0, 0.5, 0.55, 0.5, 0.9, 0.95, 0.9, 0.95, 0.9, 0.9, 0.95, 0.9))]]
EGGS = [(1.55, 1.95), (1.85, 1.75), (1.98, 2.08), (1.70, 2.25)]
HYA = [(-2.05, 0.05, 1.0), (-1.80, -0.10, 1.18), (-2.32, -0.08, 0.90)]


def parts(x, y, z):
    yield np.minimum(box(x, y + 0.10, z - 0.9, 3.5, 0.10, 1.95, 0.05), np.maximum(np.abs(z - 2.85 - 0.03 * np.sin(x * 7)) - 0.03, np.maximum(np.abs(x) - 3.5, np.abs(y + 0.75) - 0.75))), CLOTHS
    yield box(x, y + 0.55, z + 3.2, 9.0, 0.75, 0.25, 0.04), WALL
    # sabzeh: green sprouts in a dish with a red ribbon
    rr = np.hypot(x + 0.75, z - 0.55)
    yield np.maximum(rr - 0.50, np.abs(y - 0.13) - 0.13), POT
    yield np.maximum(rr - 0.47, np.abs(y - 0.45) - 0.24 - 0.07 * chance(np.floor(x * 26), np.floor(z * 26))) * 0.6, GRASS_
    q = np.maximum(np.abs(rr - 0.50) - 0.025, np.abs(y - 0.42) - 0.045)
    for s in (-1, 1):
        a, b = spin(x + 0.75 - s * 0.13, y - 0.44, s * 24)
        q = np.minimum(q, np.maximum(np.abs(np.hypot(a / 0.13, b / 0.065) - 1) * 0.065 - 0.022, np.abs(z - 1.07) - 0.035))
        q = np.minimum(q, stick(x, y, z, (-0.75, 0.42, 1.07), (-0.75 + s * 0.13, 0.20, 1.08), 0.03, 0.045))
    yield q * 0.8, RIBBON
    # three bowls
    b = None
    for u, w, k in BOWLS:
        s = np.hypot(x - u, z - w)
        d = np.maximum(np.abs(s - np.interp(y, [0.0, 0.05, 0.12, 0.34], [0.17, 0.17, 0.27, 0.40])) - 0.022, np.abs(y - 0.17) - 0.17) * 0.75
        b = d if b is None else np.minimum(b, d)
    yield b, BOWL
    s = np.hypot(x + 1.70, z - 1.35)
    yield np.maximum(s - 0.36, np.abs(y - 0.25 - 0.012 * np.sin(s * 40)) - 0.02) * 0.8, PASTE
    yield np.minimum(np.min([ball(x - p, y - q_, z - w, 0.085, 0.062, 0.062) for p, q_, w in SENJED], 0), np.maximum(np.hypot(x + 0.62, z - 1.72) - 0.33, np.abs(y - 0.24) - 0.03)), FRUIT
    s = np.hypot(x - 0.50, z - 1.72)
    yield np.maximum(s + (y - 0.27) * 1.5 - 0.33, 0.25 - y) * 0.6, SPICE
    # vinegar in a bottle
    s = np.hypot(x - 0.62, z - 0.30)
    yield s - 0.02 - np.interp(y, [0.0, 0.02, 0.40, 0.62, 0.74, 1.02, 1.04, 1.10, 1.12], [0.0, 0.24, 0.26, 0.16, 0.075, 0.075, 0.10, 0.10, 0.0]) + 9.0 * (y > 1.13) + 9.0 * (y < 0), VINEGAR
    yield np.maximum(s - 0.07, np.abs(y - 1.17) - 0.07), HOLDER
    # apples
    d = np.min([ball(x - u, y - 0.21 + 0.10 * np.exp(-((x - u) ** 2 + (z - w) ** 2) * 60) * (y > 0.2), z - w, 0.24, 0.215, 0.24) for u, w in ((1.42, 1.00), (1.92, 0.95))], 0)
    yield d, APPLE
    yield np.min([stick(x, y, z, (u, 0.34, w), (u + 0.04, 0.52, w), 0.018) for u, w in ((1.42, 1.00), (1.92, 0.95))], 0), HOLDER
    # garlic
    g = None
    for u, w in ((-1.62, 2.12), (-1.25, 2.38)):
        X, Z = x - u, z - w
        d = np.maximum(np.hypot(X, Z) - np.interp(y, [0, 0.05, 0.16, 0.28, 0.38, 0.56], [0.10, 0.19, 0.225, 0.15, 0.05, 0.035]) * (1 - 0.09 * np.abs(np.cos(np.arctan2(Z, X) * 3.5))), np.abs(y - 0.28) - 0.28)
        g = d if g is None else np.minimum(g, d)
    yield g * 0.7, GARLIC
    # the mirror in a golden frame, candles at both sides
    X, Y, Z = x - 0.10, y - 1.35, z + 0.55 + 0.12 * (y - 1.3)
    o = np.hypot(X / 0.78, Y / 1.02)
    yield np.maximum((o - 0.98) * 0.78, np.abs(Z) - 0.04), MIRROR
    f = np.maximum((np.abs(o - 1.05) - 0.075 - 0.025 * np.sin(np.arctan2(Y, X) * 22)) * 0.78, np.abs(Z) - 0.09)
    f = np.minimum(f, np.min([ball(X - 0.14 * k, Y - 1.18 + 0.05 * abs(k), Z, 0.11 - 0.015 * abs(k), 0.15 - 0.03 * abs(k), 0.07) for k in (-1, 0, 1)], 0))
    f = np.minimum(f, box(X, y - 0.10, z + 0.45, 0.42, 0.10, 0.18, 0.05))
    yield f * 0.8, FRAME
    c = h = None
    for u in (-1.28, 1.42):
        s = np.hypot(x - u, z + 0.25)
        d = np.maximum(s - 0.075, np.abs(y - 1.05) - 0.42)
        e = np.maximum(s - np.interp(y, [0, 0.06, 0.10, 0.22, 0.30, 0.42, 0.52, 0.58, 0.64], [0.24, 0.22, 0.09, 0.07, 0.13, 0.07, 0.07, 0.17, 0.17]), np.abs(y - 0.32) - 0.32) * 0.7
        c, h = (d, e) if c is None else (np.minimum(c, d), np.minimum(h, e))
    yield c, WAX
    yield h, HOLDER
    yield np.min([ball(x - u, y - 0.15, z - w, 0.125, 0.155, 0.125) for u, w in EGGS], 0), EGG
    yield np.min([np.maximum(np.hypot(x - u, z - w) - 0.095, np.abs(y - 0.02 - 0.03 * i % 0.09) - 0.012) for i, (u, w) in enumerate(((-0.18, 2.32), (0.05, 2.44), (-0.08, 2.52), (0.28, 2.38), (0.44, 2.50)))], 0), COIN
    # hyacinths in a pot
    s = np.hypot(x + 2.05, z + 0.05)
    yield np.maximum(s - 0.36 - 0.12 * y, np.abs(y - 0.22) - 0.22), POT
    l = b = None
    for u, w, t in HYA:
        d = np.maximum(np.hypot(x - u, z - w) - 0.155 * np.sqrt(np.clip(1.15 - np.abs(y - t) / 0.40, 0, 1)) + 0.045 * np.sin(np.arctan2(z - w, x - u) * 5 + np.floor(y * 11) * 1.3) * np.sin(y * 34), np.abs(y - t) - 0.40) * 0.6
        e = stick(x, y, z, (u, 0.4, w), (u, t, w), 0.035)
        for k in range(3):
            a = 2.1 * k + u * 9
            e = np.minimum(e, stick(x, y, z, (u, 0.42, w), (u + 0.30 * math.cos(a), 0.92, w + 0.22 * math.sin(a)), 0.06, 0.012))
        b, l = (d, e) if b is None else (np.minimum(b, d), np.minimum(l, e))
    yield l, LEAF
    yield b, BLOOM
    # the goldfish bowl: only its rim and foot; water and fish are sprites
    s = np.hypot(x - 2.02, z - 0.10)
    e = np.hypot(s, y - 0.50)
    yield np.maximum(np.abs(np.hypot(s - 0.30, (y - 0.94) * 1.0)) - 0.030, -9.0), GLASS
    yield np.maximum(s - 0.22, np.abs(y - 0.03) - 0.03), GLASS
    yield np.maximum(e - 0.48, y - 0.80), WATER


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F4EDE0", "#3E88A8", "#6CC03A", "#D8283A", "#3A78B8", "#8A4A24", "#A8562E", "#D8ECF4", "#7A2430", "#D8222E", "#F6EEE0", "#8E1E34", "#E8B040", "#BCD4E4", "#FFF6E0", "#C8923A", "#FFFFFF", "#F0C048", "#4E9A3E", "#8A6AD8", "#7CC4E0", "#D8C0A0")])[m].copy()
    c = m == CLOTHS                                              # a printed cloth: a border and paisley drops
    fr = c & (z > 2.8)
    u = np.where(fr, x, x)
    v = np.where(fr, y, z)
    base = np.where((fr & (np.modf(np.abs(x * 9 + 90))[0] < 0.42) & (y < -1.32))[:, None], rgb("#D8A040"), base)
    bord = (fr & (np.abs(y + 0.30) < 0.17)) | (c & ~fr & (np.abs(z - 2.55) < 0.10))
    base = np.where(bord[:, None], rgb("#1E6A8A"), base)
    a, b = (np.modf(np.abs(x / 0.42 + 40))[0] - 0.5) * 0.42, np.where(fr, y + 0.30, z - 2.55)
    dr = bord & (np.hypot(a * 1.3, b + 0.02) < 0.075)
    base = np.where(dr[:, None], rgb("#F0B840"), base)
    base = np.where((bord & (np.hypot(a * 1.3, b + 0.02) < 0.035))[:, None], rgb("#D8303E"), base)
    a, b = np.modf(np.abs(x / 0.62 + 40 + 0.5 * (np.floor(np.where(fr, y, z) / 0.5) % 2)))[0] - 0.5, np.modf(np.abs(np.where(fr, y, z) / 0.5 + 40))[0] - 0.5
    pai = c & ~bord & (np.hypot(a * 0.62 - 0.10 * b, b * 0.5) < 0.055)
    base = np.where((pai & (np.hypot(a * 0.62 - 0.10 * b, b * 0.5) > 0.024))[:, None], rgb("#D86A5A"), base)
    g = m == GRASS_
    base = np.where(g[:, None], mix(rgb("#4A9A28"), rgb("#B8E860"), np.clip((y - 0.25) * 2.2 + 0.4 * chance(np.floor(x * 26), np.floor(z * 26)), 0, 1)), base)
    pt = (m == POT) | (m == BOWL)
    ang = np.arctan2(z - 0.6, x - np.where(x < -1.2, -1.85, np.where(x < 0, -0.68, 0.5)))
    base = np.where((pt & (np.abs(np.modf(np.abs(ang * 4.5 + 20))[0] - 0.5) + np.abs(np.modf(np.abs(y * 6.5))[0] - 0.5) < 0.30))[:, None], rgb("#F4F0E0"), base)
    base = np.where(((m == BOWL) & (y > 0.315))[:, None], rgb("#F0C050"), base)
    ap = m == APPLE
    base = np.where((ap & (rough(np.arctan2(z - 1.0, x - np.where(x > 1.67, 1.92, 1.42)) * 5, y * 1.5, 1.0) > 0.60))[:, None], rgb("#F0A840"), base)
    e = m == EGG
    k = np.argmin(np.stack([np.hypot(x - u, z - w) for u, w in EGGS]), 0)
    col = np.stack([rgb(c) for c in ("#E84A5A", "#3AA0D8", "#F8C030", "#6ABE5A")])[k]
    zig = np.abs(y - 0.15 - 0.03 * np.sign(np.sin(ang * 0 + (x + z) * 48))) < 0.028
    base = np.where(e[:, None], np.where((zig | (np.abs(np.abs(y - 0.15) - 0.085) < 0.010))[:, None], rgb("#FFF8E8"), col), base)
    bl = m == BLOOM
    base = np.where(bl[:, None], mix(rgb("#6A4AC0"), rgb("#D8C0FF"), chance(np.floor(x * 18), np.floor(y * 18), np.floor(z * 18))), base)
    q = m == MIRROR                                              # it shows the spring sky and a branch
    t = np.clip((y - 0.4) / 1.9, 0, 1)
    ref = mix(rgb("#E4F2FA"), rgb("#7EBCE8"), t)
    ref = np.where((rough(x * 3.2, y * 4.5, 0.0) > 0.58)[:, None], rgb("#F4B0C8"), ref)
    base = np.where(q[:, None], ref * (0.8 if not DAY else 1), base)
    w = m == WALL
    base = np.where(w[:, None], base * blocks(p, n)[:, None], base)
    return dict(base=base, gloss=np.where((m == GLASS) | (m == VINEGAR) | (m == FRAME) | (m == APPLE) | (m == HOLDER) | (m == COIN) | (m == WATER) | (m == BOWL), 0.65, 0.05), metal=np.where((m == FRAME) | (m == HOLDER) | (m == COIN), 0.35, 0.0))


scene = Scene(parts, surface, [((-3.6, -1.55, -1.1), (3.6, 2.8, 2.95)), ((-9.0, -1.4, -3.5), (9.0, 0.25, -2.9))], fade([(0, "#F0F2EC"), (0.35, "#8CC8EE"), (1, "#3A88D0")]), sun=(-0.50, 0.60, 0.62), warm="#FFF0D4", bright=1.2, cool="#B0C4EC", dim=0.80, lamps=[((-1.28, 1.8, 0.3), "#FFB860", 1.5), ((1.42, 1.8, 0.3), "#FFB860", 1.5)] if not DAY else [])


def back(o, d):                                                  # snow on far mountains, green hills with blossoming trees
    x, y, ok = far_away(d)
    pics = []
    t = 5.0 + 8 * np.abs(rough(x / 13 + 4, 1.0, 0.0, 5) - 0.32) * 2
    rock = mix(rgb("#8AA4CC"), rgb("#F6FAFF"), np.clip((y - t + 7.5) / 5 + 1.6 * (rough(x * 0.5, y * 0.5) - 0.4), 0, 1))
    pics.append((far(mix(rock, np.broadcast_to(rgb("#D4E4EE"), rock.shape), np.clip((4 - y) / 9, 0, 0.8))), ok & (y < t)))
    t = -3.5 + 7 * (rough(x / 15 + 9, 2.0, 0.0, 4) - 0.35)
    pics.append((far(mix(rgb("#6AA84A"), rgb("#B4D870"), rough(x * 0.5, y * 0.9))), ok & (y < t)))
    for i in range(26):                                          # almond trees
        u, w = -48 + 96 * ((i * 0.618) % 1), 1.6 + 1.5 * ((i * i * 0.382 + 0.1) % 1)
        v = -6.5 - 4.0 * ((i * 0.27) % 1)
        e = np.hypot((x - u) / w, (y - v) / w / 0.85) + 0.9 * (rough(x * 1.1 + i, y * 1.1) - 0.5)
        pics.append((far(np.broadcast_to(rgb("#6A4A3A"), (len(x), 3))), ok & (np.abs(x - u) < 0.22) & (y < v) & (y > v - w * 1.3)))
        pics.append((far(mix(rgb("#D880A4"), rgb("#FFE6EE"), np.clip(0.5 + (y - v) / w * 0.4 + 1.1 * (rough(x * 1.6 + i, y * 1.6) - 0.5), 0, 1))), ok & (e < 0.92)))
    return layer(pics)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89, )
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3) if DAY else [*stars(50, 12, 0.35), *shot.cut(sheet, sheet.rows(pic, mask), 0.3)]
for i, u in enumerate((-1.28, 1.42)):
    a, b = shot.spot(u, 1.48, -0.25)
    if not DAY:
        layers += halo(shot.at, [(round(a, 1), round(b - 10, 1), 78)], "#FFB860", 0.30, every=3, levels=3)
    layers += burning(shot.at, (round(a, 1), round(b, 1)), C, 0.62, phase=i * 0.3)
# two goldfish swim round in the bowl; the glass shines above them
FISH = ["..ooo...", ".ooooo.o", "okooowoo", ".ooooo.o", "..oo...."]
a, b = shot.spot(2.02, 0.48, 0.55)
for i in range(2):
    t, ph = (8, 6)[i], i * 0.45
    y0 = b + (-9 + 15 * i)
    for f in (0, 1):
        rows = FISH if f == 0 else [r[::-1] for r in FISH]
        layers.append(pixels(rows, {"o": "#F87A1E", "k": "#201418", "w": "#FFD8A0"}, C * (0.95 if i else 1.1), 0.5, shot.at, (round(a, 1), round(y0, 1)), moves=[move("x", t, (0, 20), (0.5, -20), (1, 20), phase=ph), move("y", t, 0, -5, 4, 0, phase=ph), move("alpha", t, *([(0, 1), (0.5, 0), (1, 0)] if f == 0 else [(0, 0), (0.5, 1), (1, 1)]), phase=ph, ease="step")]))
layers.append(pixels(["..xxx", ".xx..", "xx...", "x....", "x...."], {"x": "#FFFFFF"}, C, 0.51, shot.at, (round(a - 26, 1), round(b - 14, 1)), alpha=0.8))
kit.OWN.update(["#F87A1E", "#201418", "#FFD8A0", "#FFFFFF"])
P1, P2 = ("#FFE4EE", "#F8B4CC")
for i in range(16):                                              # blossoms in the wind
    ph, t = i * 0.618 % 1, (12, 8)[i % 2]
    layers.append(pixels([".x", "xx"] if i % 2 else ["xx"], {"x": (P1, P2)[i % 2]}, C, 0.6, shot.at, (round(-190 + 380 * ((i * i * 0.382 + 0.1) % 1), 1), -170), moves=[move("y", t, 0, 330, phase=ph, ease="line"), move("x", t, 0, 34, 12, 54, phase=ph), move("turn", t, 0, 360, phase=ph, ease="line"), move("alpha", t, (0, 0), (0.1, 1), (0.85, 1), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#3A88D0", "#74B4E6", "#B4DAF2", "#F0F2EC"], [0, 0.32, 0.52, 0.66], L, still=2.4)
