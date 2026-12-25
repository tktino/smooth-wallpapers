"""Writes live.json: Three tacos on a plate, two limes, a bowl of salsa and one of guacamole on a terrace in the evening, under a string of lights. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.75), (0, 5.0, 11), 0, 46, 200, 112)
TABLE, PLATE, SHELL, FILL, LIME, BOWL, SALSA, GUAC, CHIP, CLOTH, POT, CACTUS, RAIL, FLOWER = range(14)
TA = [(-1.12, 0.10, 13), (0.0, 0.22, 0), (1.12, 0.10, -13)]
r_ = np.random.RandomState(2)


def local(x, y, z, q):
    a, b = spin(x - q[0], z - q[1] - 0.45, q[2] + 74 if False else q[2])
    b, c = spin(b, y - 0.16, 20)
    return a, b, c                                               # along, deep, up


def parts(x, y, z):
    yield y + 0.0 * x, TABLE
    r = np.hypot(x * 0.72, z - 0.75)
    yield np.maximum(np.abs(y - 0.07 - 0.16 * step(1.25, 1.75, r)) - 0.045, r - 1.75) * 0.8, PLATE
    s = f = None
    for i, q in enumerate(TA):
        a, b, c = local(x, y, z, q)
        a = a * 1.0
        R = np.hypot(a / 0.80, c / 1.12) - 1.0                    # a folded round: the fold is below, the round edge up
        gap = 0.10 + 0.26 * np.clip(c, 0, 2) + 0.03 * np.sin(a * 7 + i)
        sh = np.maximum(np.maximum(np.abs(np.abs(b) - gap) - 0.030, R * 0.8 + np.where(b > 0, 0.16, 0.0)), -c)
        sh = np.minimum(sh, np.maximum(np.maximum(np.hypot(np.abs(b) - 0.0, c - 0.10) - 0.125, np.abs(a) - 0.80), c - 0.10))
        wob = 0.10 * rough(a * 7 + i * 3, b * 7, c * 5, 3)
        fi = np.maximum(np.maximum(np.abs(b) - gap + 0.01, R * 0.8 - 0.10 - wob), 0.05 - c)
        s, f = (sh, fi) if s is None else (np.minimum(s, sh), np.minimum(f, fi))
    yield s * 0.75, SHELL
    yield f * 0.65, FILL
    l = None
    for u, w, t in ((-1.75, 2.75, 20), (-0.95, 3.05, -35)):
        p, q = spin(x - u, z - w, t)
        d = np.maximum(ball(p, y - 0.30, q, 0.42, 0.34, 0.36), -(q * 0.55 - (y - 0.38)) if False else (y - 0.40) + 0.25 * -q)
        l = d if l is None else np.minimum(l, d)
    yield l, LIME
    for u, w, m in ((-2.35, -0.95, SALSA), (2.35, -0.95, GUAC)):
        rr = np.hypot(x - u, z - w)
        yield np.maximum(np.abs(rr - np.interp(y, [0.0, 0.12, 0.55], [0.36, 0.55, 0.78])) - 0.05, np.abs(y - 0.28) - 0.28) * 0.75, BOWL
        yield np.maximum(rr - 0.74, np.abs(y - 0.42 - 0.07 * (rough(x * 5, z * 5, 0.0, 3) - 0.3)) - 0.04) * 0.7, m
    c = None
    for u, w, h, t, e in ((1.75, 2.75, 0.10, 20, 8), (2.25, 2.55, 0.16, 75, -14), (2.05, 3.15, 0.12, 130, 12), (1.35, 3.2, 0.08, 200, 5), (2.55, -0.65, 0.70, 30, 62), (2.15, -1.1, 0.72, 80, 66)):
        p, q = spin(x - u, z - w, t)
        q, v = spin(q, y - h, e)
        tri = np.max([-q - 0.20, q * 0.5 + p * 0.866 - 0.20, q * 0.5 - p * 0.866 - 0.20], 0)
        d = np.maximum(tri, np.abs(v - 0.08 * p * p * 3) - 0.018)
        c = d if c is None else np.minimum(c, d)
    yield c * 0.8, CHIP
    yield box(x, y - 0.012, z - 0.9, 0.95 * 3.2, 0.014, 2.0, 0.01), CLOTH
    # the railing with pots behind the table
    yield np.minimum(box(x, y - 1.25, z + 4.2, 8, 0.07, 0.12, 0.02), np.maximum(np.abs(np.modf(np.abs(x * 1.1 + 40))[0] - 0.5) / 1.1 - 0.05, np.maximum(np.abs(z + 4.2) - 0.05, np.abs(y - 0.2) - 1.05))), RAIL
    pt = np.min([np.maximum(np.hypot(x - u, z + 4.2) - np.interp(y, [1.32, 1.85], [0.27, 0.38]), np.abs(y - 1.60) - 0.27) for u in (-2.6, -1.0, 1.5, 3.0)], 0)
    yield pt * 0.8, POT
    k = np.minimum(stick(x, y, z, (-2.6, 1.8, -4.2), (-2.6, 2.75, -4.2), 0.22, 0.19), np.minimum(stick(x, y, z, (-2.6, 2.10, -4.2), (-2.18, 2.22, -4.2), 0.09), stick(x, y, z, (-2.18, 2.22, -4.2), (-2.16, 2.62, -4.2), 0.10, 0.09)))
    k = np.minimum(k, ball(x - 1.5, y - 2.10, z + 4.2, 0.36, 0.36, 0.36))
    lv = np.min([stick(x, y, z, (u, 1.8, -4.2), (u + 0.55 * math.cos(a), 2.15 + 0.35 * math.sin(a), -4.2 + 0.2 * math.sin(a * 3)), 0.08, 0.01) for u in (-1.0, 3.0) for a in (0.1, 0.6, 1.1, 1.6, 2.1, 2.6, 3.05)], 0)
    yield np.minimum(k, lv), CACTUS
    yield np.min([ball(x - u, y - v, z + 4.05, 0.10) for u, v in ((-2.6, 2.98), (1.5, 2.48), (1.30, 2.40), (-2.16, 2.72))], 0), FLOWER


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A05A34", "#3A7AA0", "#FFCF6A", "#6A3A20", "#8AC83A", "#C85A38", "#D83A24", "#8CB03E", "#F0B04A", "#C83A58", "#C8683E", "#4A8A50", "#3A2A40", "#F05A9A")])[m].copy()
    t = m == TABLE
    base = np.where(t[:, None], base * (planks(z, x, 0.8, 5.0) * (0.75 + 0.4 * rough(x, z * 8)))[:, None], base)
    c = m == PLATE
    r = np.hypot(x * 0.72, z - 0.75)
    a = np.arctan2(z - 0.75, x * 0.72)
    base = np.where((c & (r > 1.42))[:, None], np.where((np.abs(np.modf(np.abs(a * 5.1 + 40))[0] - 0.5) * 0.4 + np.abs(r - 1.58) < 0.13)[:, None], rgb("#F8D050"), rgb("#2A5A8A")), base)
    s = m == SHELL
    ch = rough(x * 6, y * 6, z * 6, 3)
    base = np.where(s[:, None], base * (0.92 + 0.30 * ch)[:, None], base)
    base = np.where((s & (ch > 0.64))[:, None], rgb("#C07A30"), base)
    f = m == FILL
    if f.any():
        i = np.stack([np.hypot(x[f] - q[0], z[f] - q[1] - 0.45) for q in TA], 0).argmin(0)
        L_ = [local(x[f], y[f], z[f], q) for q in TA]
        A, B, D = (np.stack([v[j] for v in L_], 0)[i, np.arange(f.sum())] for j in range(3))
        R = np.hypot(A / 0.80, D / 1.12)
        g = chance(np.floor(A * 8.5 + 0.7 * np.floor(B * 9)), np.floor(B * 9), i)
        s_ = np.modf(np.abs((A * 0.7 + B * 1.6 + D) * 9 + 40))[0]
        col = np.where((g < 0.38)[:, None], mix(rgb("#3E8A2E"), rgb("#A8D858"), s_), np.where((g < 0.60)[:, None], rgb("#E03A2A"), np.where((g < 0.80)[:, None], np.where((s_ < 0.5)[:, None], rgb("#FFD45A"), rgb("#F8F0D0")), np.where((g < 0.88)[:, None], rgb("#B84A8A"), rgb("#8A4A26")))))
        col = np.where((R < 0.93)[:, None], rgb("#7A4022") * (0.7 + 0.6 * rough(A * 12, B * 12, D * 12, 2))[:, None], col)
        base[f] = col
    l = m == LIME
    if l.any():
        w = np.hypot(x[l][:, None] - np.array([-1.75, -0.95]), z[l][:, None] - np.array([2.75, 3.05])).argmin(1)
        X, Z = x[l] - np.array([-1.75, -0.95])[w], z[l] - np.array([2.75, 3.05])[w]
        q, a = np.hypot(X, Z * 1.05), np.arctan2(Z, X)
        flat = (n[l][:, 1] > 0.75) & (y[l] > 0.30)
        seg = np.abs(np.modf(np.abs(a * 8 / 6.28319 + 20))[0] - 0.5)
        col = np.where((q > 0.335)[:, None], rgb("#6AA82A"), np.where((q > 0.295)[:, None] | (seg > 0.44)[:, None] | (q < 0.035)[:, None], rgb("#F0F8D0"), mix(rgb("#B8E060"), rgb("#D8F090"), rough(X * 14, Z * 14))))
        base[l] = np.where(flat[:, None], col, rgb("#5A9A28") * (0.85 + 0.3 * rough(X * 16, Z * 16))[:, None])
    q = m == SALSA
    g = chance(np.floor(x * 11), np.floor(z * 11))
    base = np.where(q[:, None], np.where((g < 0.12)[:, None], rgb("#4A9A3A"), np.where((g < 0.24)[:, None], rgb("#F8E8D0"), base * (0.8 + 0.4 * g)[:, None])), base)
    q = m == GUAC
    base = np.where(q[:, None], np.where((g < 0.09)[:, None], rgb("#E03A2A"), np.where((g < 0.18)[:, None], rgb("#4A8A2E"), base * (0.85 + 0.3 * g)[:, None])), base)
    q = m == CHIP
    base = np.where(q[:, None], base * (0.8 + 0.35 * rough(x * 11, z * 11))[:, None], base)
    q = m == CLOTH
    st = np.modf(np.abs(x * 1.05 + 40))[0]
    col = np.stack([rgb(v) for v in ("#D83A5A", "#F8A030", "#F8E0B0", "#2A9A90", "#6A3A9A", "#F8E0B0")])
    base = np.where(q[:, None], col[(np.floor(st * 6)).astype(int) % 6] * (0.86 + 0.18 * (np.floor(z * 34) % 2))[:, None], base)
    q = m == BOWL
    base = np.where((q & (np.abs(y - 0.40) < 0.05) & (np.modf(np.abs(np.arctan2(z + 0.95, np.abs(x) - 2.35) * 3 + 20))[0] < 0.55))[:, None], rgb("#F8E0B0"), base)
    q = m == CACTUS
    rib = np.where(x < 0, np.modf(np.abs(x * 9 + 40))[0], np.modf(np.abs(np.arctan2(y - 2.1, x - 1.5) * 3 + 20))[0])
    base = np.where(q[:, None], base * (0.72 + 0.45 * rib)[:, None], base)
    return dict(base=base, gloss=np.where((m == PLATE) | (m == BOWL) | l | (m == SALSA), 0.40, 0.05), thin=(m == LIME) * 0.2)


SKY_ = fade([(0, "#F08A5A"), (0.35, "#A84A7A"), (1, "#2E2060")])
scene = Scene(parts, surface, [((-6.5, -0.02, -4.7), (6.5, 3.2, 5.6))], SKY_, sun=(-0.45, 0.60, 0.55), warm="#FFF0D4" if DAY else "#D090C0", bright=1.05 if DAY else 0.55, cool="#8A6AB0", dim=0.60, lamps=[] if DAY else [((-1.8, 3.2, 1.8), "#FFB860", 3.6), ((2.0, 3.2, 1.8), "#FFB860", 3.6)])
pic, cover, _ = shot.take(scene, lambda o, d: town(far=60, tall=(2, 8), wide=5.4, wall="#4A2A5A", lit="#FFC870", share=0.28, dome=0.30, mist="#8A4A7A")(o + V(0, 14, 0), d))
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(40, 12, 0.34)] if not DAY else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
BULB = [".cc.", ".cc.", "xxxx", "xwwx", "xwwx", ".xx."]
kit.OWN.update(["#4A3A3A", "#FFD070", "#FFF8E0"])
ln = lambda x, y0, sag: y0 + sag * (1 - ((x % 150 + 150) % 150 / 75 - 1) ** 2)
for row, (y0, sag, dx) in enumerate(((-318, 26, 0), (-268, 24, 60))):
    for g in range(-3, 3):                                       # the wire, one bow as one picture
        w, h = 90, 17
        rows = [["."] * w for _ in range(h)]
        for i in range(w):
            rows[min(h - 1, round((h - 1) * (1 - ((i + 0.5) / w * 2 - 1) ** 2)))][i] = "k"
        if abs(g * 150 + 75 + dx) < 480:
            layers.append(pixels(["".join(v) for v in rows], {"k": "#4A3A3A"}, 150 / w, 0.4, shot.at, (g * 150 + 75 + dx, y0 + sag / 2)))
    for i in range(-6, 7):
        x = i * 50 + 25 + dx
        if abs(x) > 260:
            continue
        y = ln(x - dx, y0, sag) + 5
        if not DAY and i % 2 == row:
            layers += halo(shot.at, [(x, round(y + 3, 1), 26)], "#FFC060", 0.30, every=(4, 6, 3)[i % 3], levels=2)
        layers.append(dict(pixels(BULB, {"c": "#4A3A3A", "x": "#FFD070", "w": "#FFF8E0"}, C, 0.42, shot.at, (x, round(y, 1))), _glow="fire"))
STEAM = ["..xxx...", ".xxxxxx.", "xxxxxxxx", "xxxxxxxx", ".xxxxxx.", "..xxx..."]
kit.OWN.add("#FFEAD8")
for k in range(6):
    ph = k * 0.382 % 1
    a, b = shot.spot(-1.4 + 0.56 * k, 1.3, 0.5)
    layers.append(pixels(STEAM, {"x": "#FFEAD8"}, C * 1.1, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", 8, 0, -100, phase=ph, ease="line"), move("x", 8, 0, 9, -7, 10, phase=ph), move("scale", 8, 0.7, 2.4, phase=ph), move("alpha", 8, (0, 0), (0.2, 0.14), (0.6, 0.07), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#1E1650", "#4A2A6A", "#A84A7A", "#F08A5A"], [0, 0.32, 0.50, 0.66], L, still=3)
