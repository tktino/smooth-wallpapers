"""Writes live.json: Janmashtami: butter pots hang from a beam, a flute with a peacock feather lies below, and a half moon rises over the river. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.735), (0, 1.55, 8), 0, 72, 196, 160)
WOOD, POT, BUTTER, ROPE, FLUTE, FEATHER, GARLAND, CLOTH, TRAY, SILL = range(10)
POTS = [(0.0, 1.42, 0.0, 0.40, "#C85A30"), (-0.98, 1.78, -0.15, 0.27, "#2E8A8A"), (0.98, 1.72, -0.15, 0.28, "#8A4AA0"), (-2.0, 1.5, -0.1, 0.32, "#C89030"), (2.05, 1.52, -0.1, 0.32, "#C85A30")]
BEAM = 2.66


def parts(x, y, z):
    # a beam on two posts, and the sill of the window
    grain = 0.012 * (rough(x * 3, y * 12, z * 12, 2) - 0.5)
    yield np.minimum(np.minimum(box(x, y - BEAM, z + 0.05, 4.2, 0.085, 0.11, 0.03), box(np.abs(x) - 1.52, y - 1.2, z + 0.32, 0.085, 1.55, 0.085, 0.02)), box(np.abs(x) - 1.52, y - 1.2 , z + 0.32, 0.105, 0.03, 0.105)) + grain, WOOD
    yield np.minimum(box(x, y + 0.10, z - 0.55, 4.2, 0.10, 1.05, 0.03), box(x, y + 2.2, z - 0.20, 4.2, 2.1, 1.05, 0.02)) + grain, SILL
    b, u, r = None, None, None
    for i, (a, h, c, s, _) in enumerate(POTS):
        X, Y, Z = (x - a) / s, (y - h) / s, (z - c) / s
        q, t = np.hypot(X, Z), np.arctan2(Z, X)
        e = np.maximum(turned(q, Y, [(-0.80, 0.20), (-0.74, 0.48), (-0.45, 0.86), (0.0, 1.0), (0.40, 0.84), (0.62, 0.56), (0.72, 0.55), (0.80, 0.66), (0.88, 0.68)]), -np.maximum(q - 0.54, 0.66 - Y)) * s
        b = e if b is None else np.minimum(b, e)
        lump = 0.09 * (rough(X * 2.6 + i, Y * 2.6, Z * 2.6, 2) - 0.5)
        e = melt(ball(X, Y - 0.86, Z, 0.55, 0.32, 0.55), ball(X - 0.10, Y - 1.10, Z + 0.05, 0.32, 0.22, 0.32), 0.12) - lump
        # butter that ran over the rim lies on the shoulder of the pot, with a soft uneven edge
        skin = turned(q, Y, [(-0.80, 0.20), (-0.74, 0.48), (-0.45, 0.86), (0.0, 1.0), (0.40, 0.84), (0.62, 0.62), (0.72, 0.62), (0.80, 0.68), (0.88, 0.68)])
        low = 0.60 - 0.34 * np.clip(np.cos(t * 2 + 0.6 + i), 0, 1) ** 2 - 0.20 * np.clip(np.cos(t * 5 + i * 2), 0, 1) ** 3
        run = np.maximum(skin - 0.075 - 0.02 * np.sin(t * 9 + i), np.maximum(low - Y, Y - 0.98))
        e = melt(e, run, 0.10)
        u = e * s * 0.8 if u is None else np.minimum(u, e * s * 0.8)
        w = 6.28319 / 4
        f = np.round((t - 0.6) / w) * w + 0.6
        top_ = (BEAM - h) / s
        e = stick(X, Y, Z, (0, 2.3, 0), (0, top_, 0), 0.045)
        ex = np.hypot(X - np.cos(f) * np.clip(0.98 * (2.3 - Y) / 2.3, 0, 1.03), Z - np.sin(f) * np.clip(0.98 * (2.3 - Y) / 2.3, 0, 1.03)) - 0.032
        e = np.minimum(e, np.maximum(np.maximum(ex, Y - 2.3), -0.02 - Y) * 0.8)
        e = np.minimum(e, np.hypot(q - 1.01, Y + 0.02) - 0.040)
        r = e * s if r is None else np.minimum(r, e * s)
    yield b * 0.9, POT
    yield u, BUTTER
    yield r, ROPE
    # the flute on a folded yellow silk, with its feather
    fold = 0.018 * np.sin(x * 21 + z * 9) + 0.012 * np.sin(x * 9 - z * 14)
    yield np.maximum(box(x + 0.05, y - 0.035 - fold, z - 0.85, 0.92, 0.030, 0.36, 0.02), -9) * 0.6, CLOTH
    X, Z = spin(x, z - 0.95, 9)
    Y = y - 0.155
    q = np.hypot(Y, Z)
    e = np.maximum(q - 0.058, np.abs(X) - 1.02)
    for a in (-0.62, 0.05, 0.22, 0.39, 0.56, 0.73):
        e = np.maximum(e, -np.maximum(np.hypot(X - a, Z) - 0.024, -Y))
    e = np.minimum(e, np.maximum(q - 0.066, np.minimum(np.minimum(np.abs(np.abs(X) - 0.98) - 0.04, np.abs(X + 0.40) - 0.03), np.abs(X + 0.12) - 0.02)))
    yield e, FLUTE
    # one feather, standing up behind the flute
    U, V_ = spin(x + 0.34, y - 0.12, 17)
    U = U + 0.10 * np.sin(np.clip(V_, 0, 2) * 1.5) - 0.06
    long = 1.10
    e = np.maximum(np.hypot(U, z - 0.72) - 0.010, np.maximum(-V_, V_ - long))
    eye = np.hypot(U / 0.145, (V_ - long) / 0.20) - 1
    barb = np.maximum(np.abs(U) - 0.10 - 0.02 * np.sin(V_ * 60), np.maximum(0.30 - V_, V_ - long))
    e = np.minimum(e, np.maximum(np.minimum(eye * 0.13, np.maximum(barb, np.abs(np.modf(np.abs(V_ + np.abs(U) * -0.9 + 5) / 0.052)[0] - 0.5) * 0.052 - 0.017)), np.abs(z - 0.72 + 0.4 * U * U) - 0.010) * 0.7)
    yield e, FEATHER
    # marigolds wound on the beam
    d = None
    for i in range(6):
        a = -2.6 + 1.04 * i
        t = np.clip((x - a) / 0.52, -1, 1)
        yy = BEAM - 0.02 - 0.20 * (1 - t * t)
        e = np.maximum(np.hypot((y - yy) / np.sqrt(1 + (0.77 * t) ** 2), z - 0.10) - 0.042 - 0.012 * np.sin(x * 62), np.abs(x - a) - 0.53)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.7, GARLAND
    # a small bowl of sugar crystals and basil
    q = np.hypot(x - 1.02, z - 0.75)
    yield np.maximum(turned(q, y, [(0, 0.10), (0.03, 0.12), (0.10, 0.20), (0.16, 0.23), (0.18, 0.23)]), -np.maximum(q - 0.20, 0.10 - y)), TRAY
    yield ball(x - 1.02, y - 0.10, z - 0.75, 0.19, 0.12, 0.19) - 0.035 * (chance(np.floor(x * 24), np.floor(y * 24), np.floor(z * 24)) - 0.3), BUTTER


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A4630", "#C85A30", "#FFF8E0", "#D8B078", "#E0A048", "#2E9A6A", "#FF9A20", "#F4B828", "#E8B048", "#7A5238")])[m].copy()
    w = (m == WOOD) | (m == SILL)
    s = np.where(np.abs(x) < 1.7, x, x)
    base = np.where(w[:, None], base * (0.62 + 0.75 * rough(np.where((m == WOOD) & (y < 2.5), x * 16, x * 1.6), np.where((m == WOOD) & (y < 2.5), y * 1.6, y * 16), z * 14, 3))[:, None], base)
    for a, h, c, size, col in POTS:
        on = (m == POT) & (np.abs(x - a) < size * 1.05) & (np.abs(y - h) < size)
        Y, t = (y - h) / size, np.arctan2(z - c, x - a)
        k = np.abs(np.modf(np.abs(t / 6.28319 * 14 + 28))[0] - 0.5) * 2
        dots = np.hypot((k - 0.0) * 0.22, Y - 0.10) < 0.055
        white = (np.abs(Y - 0.24) < 0.022) | (np.abs(Y + 0.06) < 0.022) | dots | (np.abs(Y + 0.22 + 0.13 * k) < 0.024) | (np.abs(Y + 0.34 + 0.13 * k) < 0.020)
        leaf = np.hypot((np.modf(np.abs(t / 6.28319 * 7 + 28))[0] - 0.5) * 0.8, (Y + 0.10 - 0.52) * 1.6) < 0.10
        base = np.where(on[:, None], np.where(leaf[:, None], rgb("#F8C840"), np.where(white[:, None], rgb("#FFF0D8"), rgb(col) * (0.86 + 0.25 * rough(t * 3, Y * 4))[:, None])), base)
    r = m == ROPE
    base = np.where(r[:, None], base * (0.70 + 0.45 * (np.modf(np.abs(y * 22 + x * 12 + 90))[0] < 0.55))[:, None], base)
    f = m == FLUTE
    X, Z = spin(x, z - 0.95, 9)
    band = (np.abs(np.abs(X) - 0.98) < 0.045) | (np.abs(X + 0.40) < 0.032) | (np.abs(X + 0.12) < 0.022)
    hole = np.zeros(len(x), bool)
    for a in (-0.62, 0.05, 0.22, 0.39, 0.56, 0.73):
        hole |= np.hypot(X - a, Z) < 0.026
    base = np.where(f[:, None], np.where((hole & (y > 0.155))[:, None], rgb("#2A1810"), np.where(band[:, None], np.where((np.modf(np.abs(X * 40 + 90))[0] < 0.5)[:, None], rgb("#D8283A"), rgb("#F8D060")), base * (0.8 + 0.4 * rough(X * 2, Z * 30, 2.0))[:, None])), base)
    U, V_ = spin(x + 0.34, y - 0.12, 17)
    U = U + 0.10 * np.sin(np.clip(V_, 0, 2) * 1.5) - 0.06
    q = np.hypot(U / 0.145, (V_ - 1.10) / 0.20)
    q2 = np.hypot(U / 0.145, (V_ - 1.05) / 0.17)
    e = m == FEATHER
    heart = np.hypot(U / 0.05, (V_ - 1.03 - 0.03 * np.abs(U) / 0.05) / 0.07) < 1
    col = np.where((q2 < 0.40)[:, None], rgb("#1E2A9A"), np.where((q2 < 0.62)[:, None], rgb("#1EB8C8"), np.where((q2 < 0.82)[:, None], rgb("#C8862E"), np.where((q < 0.93)[:, None], rgb("#D8D050"), rgb("#2E9A5A")))))
    col = np.where(heart[:, None], rgb("#14143A"), col)
    base = np.where(e[:, None], np.where((np.abs(U) < 0.013)[:, None] & (q > 0.95)[:, None], rgb("#F0E0B0"), col * (0.85 + 0.35 * rough(U * 30, V_ * 30, 1.0, 2))[:, None]), base)
    g = m == GARLAND
    base = np.where(g[:, None], np.where((np.modf(np.abs(x * 4.8 + 40))[0] < 0.5)[:, None], rgb("#FF9420"), rgb("#FFCC30")) * (0.75 + 0.45 * rough(x * 30, y * 30, z * 30, 2))[:, None], base)
    c = m == CLOTH
    base = np.where((c & ((np.abs(np.abs(x + 0.05) - 0.83) < 0.035) | (np.abs(np.abs(x + 0.05) - 0.74) < 0.012) | (np.abs(np.abs(z - 0.85) - 0.31) < 0.02)))[:, None], rgb("#D8303A"), base)
    basil = (m == BUTTER) & (y < 0.4) & (rough(x * 12, y * 12, z * 12, 2) > 0.60)
    base = np.where(basil[:, None], rgb("#3E8A3A"), base)
    return dict(base=base, metal=(m == TRAY) * 0.9 + f * band * 0.5, gloss=(m == POT) * 0.35 + (m == BUTTER) * 0.35 + c * 0.35 + e * 0.4 + f * 0.4, thin=(m == BUTTER) * 0.3 + e * 0.35)


night = fade([(0, "#5A6AB0"), (0.3, "#303E8C"), (1, "#121A4E")])
scene = Scene(parts, surface, [((-4.4, -3.5, -0.8), (4.4, 0.38, 1.7)), ((-4.4, -0.2, -0.5), (4.4, 2.85, 0.5)), ((-0.8, 0, 0.55), (0.3, 1.55, 0.9))], night, sun=(0.50, 0.60, 0.55), warm="#B8C4FF", bright=0.62, cool="#5A68C0", dim=0.62, lamps=[((-1.5, 1.2, 2.2), "#FFB060", 1.6), ((0.9, 0.7, 2.0), "#FFA850", 0.9)], steps=130)


def back(o, d):
    """The river in the moonlight, with trees on its far bank."""
    x, y, ok = far_away(d)
    far = y < 1.4 + 1.6 * rough(x * 0.12, 3.0) + 1.5 * rough(x * 0.5, 5.0)
    bank = y < 0.9 + 0.7 * rough(x * 0.25, 7.0)
    river = y < 0.6
    wave = np.abs(np.modf(np.abs(y * (1.6 + 0.02 * y) + 0.7 * rough(x * 0.4, y * 0.9) + 90))[0] - 0.5)
    gl = np.exp(-((x - 5.4) / (0.9 + 0.13 * np.abs(y))) ** 2)
    c = mix(rgb("#25347C"), rgb("#4A5EB0"), step(-9, 0.6, y)) * (0.88 + 0.25 * (wave < 0.16))[:, None]
    c = mix(c, rgb("#F4ECD0"), gl * (wave < 0.20) * 0.8 * (chance(np.floor(x * 1.4), np.floor(y * 2.2)) < 0.75))
    leafy = 0.75 + 0.5 * rough(x * 1.3, y * 1.6, 2.0)
    hut = (np.abs(x + 4.4) < 1.0) & (y < 2.5 - 0.9 * np.abs(x + 4.4)) & (y > 1.4) | (np.abs(x + 4.4) < 0.7) & (y < 1.8) & (y > 0.5)
    lamp = (np.abs(x + 4.4) < 0.2) & (np.abs(y - 1.15) < 0.3)
    return layer([(rgb("#26327A") * leafy[:, None], far), (rgb("#1C2660") * leafy[:, None], bank), (c, river), (rgb("#2E2A5A"), hut), (rgb("#FFC060") * 1.1, lamp)])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)

# ---- the half moon of the eighth night, small lights over the river, fireflies
n_ = 34
x, y = np.meshgrid((np.arange(n_ * 3) + 0.5) / n_ / 1.5 - 1, 1 - (np.arange(n_ * 3) + 0.5) / n_ / 1.5)
r = np.hypot(x, y)
z = np.sqrt(np.clip(1 - r * r, 0, 1))
s = np.array([-0.70, -0.70, 0.10])
lit = np.clip((x * s[0] + y * s[1] + z * s[2]) * 4 + 0.2, 0, 1)
seas = step(0.50, 0.62, rough(x * 1.8 + 4, y * 1.8 + 2, 1.0))
c = mix(rgb("#FFF6DC"), rgb("#D8C8B0"), seas) * (lit * 1.3)[..., None] + rgb("#3A4690") * (1 - lit)[..., None]
part = lambda v: v.reshape(n_, 3, n_, 3, -1).mean((1, 3))
pm, cm = np.clip(part(c), 0, 1) ** (1 / 2.2), part((r < 0.985)[..., None])[..., 0] > 0.5
if MOOD == "day":                                                # by day one sees only the lit side
    cm &= part(lit[..., None])[..., 0] > 0.25
ms = Sheet([(pm, cm)], 20)
mx, my = 60, -272
moon = pixels(ms.rows(pm, cm, 0.03), ms.ink, 1.3, 0.2, shot.at, (mx, my))
glit = [pixels(["xxx"] if i % 3 else ["xx"], {"x": "#FFF4D0"}, shot.cell, 0.42, shot.at, (round(30 + 52 * float(chance(i, 2.0)), 1), round(shot.spot(0, 1.42 - 0.5 * float(chance(i, 5.0)), 0)[1], 1)), moves=[move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.15, 0.8), (0.35, 0), (1, 0), phase=i * 0.381 % 1), move("x", 8, -4, 4, -4, phase=i * 0.2 % 1)]) for i in range(0)]
fly = [pixels([".x.", "xwx", ".x."], {"x": "#A8D860", "w": "#F8FFC0"}, shot.cell, 0.7, shot.at, (round(-100 + 200 * float(chance(i, 3.0)), 1), round(-150 + 170 * float(chance(i, 8.0)), 1)), moves=[move("alpha", (6, 8, 4)[i % 3], 0, 0.9, 0.2, 0.8, 0, phase=i * 0.3 % 1), move("x", 24, 0, 22, -8, -20, 0, phase=i * 0.17 % 1), move("y", 12, 0, -14, 0, 9, 0, phase=i * 0.41 % 1)]) for i in range(12)]
drops = []
for i, (a, h, c_, s_, _) in enumerate(POTS[:3]):                     # now and then a drop of butter
    x0, y0 = shot.spot(a + (0.10, -0.12, 0.12)[i], h - s_ * 0.75, c_ + s_)
    drops.append(pixels(["x", "#"], {"x": "#FFF8E0", "#": "#FFFFFF"}, shot.cell, 0.65, shot.at, (round(x0, 1), round(y0, 1)), moves=[move("y", 8, (0, 0), (0.12, 60 + 34 * h), (1, 60 + 34 * h), phase=i * 0.31, ease="line"), move("alpha", 8, (0, 1), (0.11, 1), (0.13, 0), (0.98, 0), (1, 1), phase=i * 0.31)]))
write(__file__, [*stars(110, 8, 0.5), *halo(shot.at, [(mx, my, 90)], "#FFF0C8", 0.30, every=12, depth=0.1), moon, *layers, *drops, *fly, shot.under("#4E3828")], ["#10174A", "#26337E", "#4A5AA8", "#5A6AB0"], [0, 0.36, 0.60, 0.72], L, still=3)
