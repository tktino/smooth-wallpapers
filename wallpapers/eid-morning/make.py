"""Writes live.json: the morning of Eid al-Fitr: coffee, dates and sweets, and the mosque in the first sun. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.685), (0, 4.7, 14), 0, 44, 190, 150)
CLOTH, BRASS, CHINA, DATE, COOKIE, COFFEE, WOOD, NUT, SYRUP, GLASS, WALL = range(11)          # decimetres
DATES = [(0.33 * math.cos(a) * r + 1.28, 0.42 + h, 0.33 * math.sin(a) * r + 0.35, a * 2.3) for a, r, h in [(k * 1.05, 1.35, 0.10) for k in range(6)] + [(k * 1.26 + 0.4, 0.75, 0.27) for k in range(5)] + [(0.3, 0.2, 0.43), (3.4, 0.35, 0.42)]]
COOKIES = [(-0.30 + 0.47 * math.cos(k * 1.0472), 0.24, 1.98 + 0.47 * math.sin(k * 1.0472)) for k in range(6)] + [(-0.30, 0.24, 1.98)] + [(-0.30 + 0.26 * math.cos(k * 2.0944 + 0.5), 0.50, 1.98 + 0.26 * math.sin(k * 2.0944 + 0.5)) for k in range(3)]
CUPS = [(-0.42, 0.55), (0.36, 0.95), (-2.35, 1.55)]


def parts(x, y, z):
    fold = 0.02 * np.sin(x * 1.5 + np.sin(z * 1.1) * 1.5)
    yield box(x, y + 0.1 - fold, z - 0.5, 14, 0.09, 2.9, 0.03), CLOTH
    yield np.maximum(np.abs(z - 3.42 - 0.04 * np.sin(x * 5) * np.clip(-y, 0, 1)) - 0.03, np.maximum(y, -5 - y)) * 0.9, CLOTH
    # the coffee pot: a waist, a long curved beak, a handle, a pointed lid
    X, Z = x + 1.32, z - 0.25
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    flute = 0.008 * np.cos(a * 20)
    yield turned(r, y, [(0, 0.52), (0.06, 0.55), (0.16, 0.42), (0.35, 0.62), (0.65, 0.76), (0.95, 0.68), (1.25, 0.44), (1.5, 0.36), (1.62, 0.37), (1.85, 0.47), (1.95, 0.50)]) - flute, BRASS
    yield turned(r, y, [(1.94, 0.53), (2.0, 0.54), (2.1, 0.47), (2.3, 0.36), (2.5, 0.14), (2.56, 0.08), (2.64, 0.13), (2.72, 0.07), (2.82, 0.10), (2.9, 0.05), (3.08, 0.012)]), BRASS
    d = None
    beak = [(0.36, 1.42, 0.20), (0.62, 1.74, 0.17), (0.92, 1.92, 0.12), (1.22, 1.92, 0.075), (1.42, 1.80, 0.03)]
    for p, q in zip(beak, beak[1:]):
        v = stick(X, y, Z, (p[0], p[1], 0), (q[0], q[1], 0), p[2], q[2])
        d = v if d is None else np.minimum(d, v)
    yield np.maximum(d, y - 1.94 - 0.02) * 0.9, BRASS
    d = None
    grip = [(-0.44, 1.86), (-0.78, 1.98), (-0.98, 1.72), (-0.98, 1.30), (-0.80, 0.98), (-0.62, 0.90)]
    for p, q in zip(grip, grip[1:]):
        v = stick(X, y, Z, (*p, 0), (*q, 0), 0.062)
        d = v if d is None else np.minimum(d, v)
    yield d, BRASS
    # small cups without handles
    for cx, cz in CUPS:
        r = np.hypot(x - cx, z - cz)
        yield np.maximum(turned(r, y, [(0, 0.13), (0.05, 0.14), (0.12, 0.2), (0.3, 0.27), (0.48, 0.30)]), -turned(r, y - 0.05, [(0.02, 0.1), (0.1, 0.17), (0.28, 0.24), (0.6, 0.29)])), CHINA
        yield tube(r, y - 0.34, 0.245, 0.02), COFFEE
    # a brass bowl on a foot, full of dates
    r, a = np.hypot(x - 1.28, z - 0.35), np.arctan2(z - 0.35, x - 1.28)
    yield np.maximum(turned(r, y, [(0, 0.42), (0.05, 0.44), (0.12, 0.2), (0.2, 0.18), (0.28, 0.45), (0.42, 0.72), (0.58, 0.84), (0.62, 0.86)]), -turned(r, y - 0.06, [(0.25, 0.4), (0.42, 0.66), (0.6, 0.80)])), BRASS
    d = None
    for cx, cy, cz, t in DATES:
        u, w = spin(x - cx, z - cz, math.degrees(t))
        v = ball(u, y - cy - 0.06, w, 0.235, 0.115, 0.12)
        d = v if d is None else np.minimum(d, v)
    yield d - 0.006 * np.sin(x * 40) * np.sin(z * 34 + y * 20), DATE
    # a plate of filled cookies with their pressed pattern
    r = np.hypot(x + 0.30, z - 1.98)
    yield turned(r, y, [(0, 0.55), (0.04, 0.6), (0.08, 0.85), (0.13, 1.02), (0.15, 1.02)]), CHINA
    d = None
    for cx, cy, cz in COOKIES:
        r, t = np.hypot(x - cx, z - cz), np.arctan2(z - cz, x - cx)
        v = turned(r, y - cy + 0.12, [(0, 0.20), (0.05, 0.225), (0.14, 0.215), (0.21, 0.16), (0.25, 0.06)]) - 0.010 * np.cos(t * 12) * np.clip(r * 6, 0, 1)
        d = v if d is None else np.minimum(d, v)
    yield d, COOKIE
    # baklava on a tray
    X, Z = spin(x - 1.72, z - 2.02, -14)
    yield box(X, y - 0.05, Z, 0.98, 0.05, 0.70, 0.03), BRASS
    u, w = X * 0.88 + Z * 0.52, Z * 0.88 - X * 0.30
    i, j = np.clip(np.round(u / 0.42), -2, 2), np.clip(np.round(w / 0.42), -1, 1)
    f, g = u - i * 0.42, w - j * 0.42
    inside = np.maximum(np.abs(X) - 0.90, np.abs(Z) - 0.62)
    yield np.maximum(np.maximum(np.maximum(np.abs(f), np.abs(g)) - 0.185, np.abs(y - 0.24) - 0.15) - 0.012 * np.sin(y * 70), inside) * 0.75, SYRUP
    yield np.maximum(ball(f, y - 0.40, g, 0.085, 0.05, 0.085) - 0.012 * np.sin(x * 60) * np.sin(z * 60), inside + 0.05) * 0.8, NUT


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#1E7A78", "#EDB548", "#F8F4EE", "#6A2E16", "#EFCB92", "#7A4A1E", "#7A4A2C", "#8CB84A", "#D8902E", "#FFFFFF", "#FFFFFF")])[m].copy()
    bump = np.zeros(len(p), F)
    # the cloth: eight-pointed stars in gold on green
    c = m == CLOTH
    q = np.where(z > 3.35, y + 0.75, z - 0.5)
    f, g = (np.modf(np.abs(x) / 0.84 + 0.5)[0] - 0.5) * 0.84, (np.modf(np.abs(q) / 0.84 + 0.5)[0] - 0.5) * 0.84
    star8 = np.minimum(np.maximum(np.abs(f), np.abs(g)), (np.abs(f) + np.abs(g)) * 0.7071)
    line = (np.abs(star8 - 0.20) < 0.018) | (star8 < 0.07) | (np.abs(np.abs(f) - 0.42) + np.abs(np.abs(g) - 0.42) < 0.09)
    drop = c & (z > 3.35)
    base = np.where((c & line)[:, None], rgb("#E2B860"), base)
    base = np.where((drop & ((np.abs(y + 0.20) < 0.03) | (np.abs(y + 1.30) < 0.03)))[:, None], rgb("#E2B860"), base)
    base = np.where(c[:, None], base * (0.93 + 0.07 * np.sin(x * 55) * np.sin((z + y) * 55))[:, None], base)
    # engraving on the pot and the bowl
    a = np.arctan2(z - 0.25, x + 1.32)
    pot = (m == BRASS) & (x < -0.4) & (np.hypot(x + 1.32, z - 0.25) < 0.8)
    bump = np.where(pot & (np.abs(y - 0.72) < 0.24), np.cos(a * 12) * np.cos((y - 0.72) * 13), bump)
    bump = np.where(pot & (np.abs(np.abs(y - 0.72) - 0.28) < 0.03), 0.9, bump)
    a = np.arctan2(z - 0.35, x - 1.28)
    bump = np.where((m == BRASS) & (np.abs(x - 1.28) < 0.9) & (np.abs(y - 0.47) < 0.09) & (z < 1.3), np.cos(a * 22), bump)
    # painted rims
    china = m == CHINA
    rim = china & (y > 0.40) & (y < 0.455)
    r = np.hypot(x + 0.30, z - 1.98)
    t = np.arctan2(z - 1.98, x + 0.30)
    plate = china & (y < 0.17) & (np.abs(z - 1.98) < 1.05) & (np.abs(x + 0.30) < 1.05)
    deco = plate & ((np.abs(r - 0.98) < 0.025) | (np.abs(r - 0.82 - 0.05 * np.cos(t * 16)) < 0.022))
    base = np.where((rim | deco)[:, None], rgb("#2F6FB8"), base)
    wave = china & (y > 0.18) & (y < 0.38) & (np.abs(y - 0.28 - 0.05 * np.sin(np.arctan2(z % 1, x % 1) * 9)) < 0.018)
    base = np.where(wave[:, None], rgb("#D8A03A"), base)
    d = m == DATE
    base = np.where(d[:, None], base * (0.6 + 0.9 * rough(x * 6, y * 6, z * 6))[:, None], base)
    k = m == COOKIE
    dust = np.clip(n[:, 1] * 1.4 - 0.35, 0, 1) * (rough(x * 12, z * 12, 1.0, 2) > 0.36)
    base = np.where(k[:, None], mix(rgb("#E2AE68"), rgb("#FFF9EE"), dust * 0.85), base)
    s = m == SYRUP
    base = np.where(s[:, None], np.where((n[:, 1] > 0.6)[:, None], mix(rgb("#E8A23A"), rgb("#B8601A"), rough(x * 6, z * 6)), mix(rgb("#F2C878"), rgb("#8A4A1A"), (np.sin(y * 70) > 0) * 0.8)), base)
    base = np.where((m == NUT)[:, None], base * (0.6 + 0.8 * rough(x * 22, y * 22, z * 22, 2))[:, None], base)
    return dict(base=base, metal=(m == BRASS) * 0.95, gloss=china * 0.7 + d * 0.8 + s * 0.6 + (m == COFFEE) * 1.0, bump=bump, thin=(m == COFFEE) * 0.2)


sky = fade([(0, "#FFE2A8"), (0.10, "#FFC890"), (0.28, "#B8A4C8"), (0.6, "#5C7CC0"), (1, "#2E4C98")])


def view(o, d):
    """A mosque with its dome and minarets in the haze, houses and palms around it."""
    x, y, ok = far_away(d)
    y = y + 27.5                                                 # the town lies lower than the table
    up = ok & (y > -30)
    haze = lambda c, k: mix(rgb(c), rgb("#FFD49A"), np.full(len(o), k))
    sun_ = up & (np.hypot(x - 15.5, y - 5.5) < 2.7)
    back = up & (y < -2 + 5.5 * (0.35 + rough(x * 0.05, 2.0)))
    i = np.floor(x / 3.1)
    roofs = up & (y < -1.5 + 4.0 * chance(i, 3.0))
    win = roofs & (np.abs(np.modf(np.abs(x) / 1.03)[0] - 0.5) < 0.17) & (np.abs(np.modf(np.abs(y + 40) / 1.6)[0] - 0.5) < 0.22)
    tone = haze("#8A6A78", 0.30) * (0.80 + 0.3 * chance(i, 8.0))[:, None]
    # the mosque
    X = x + 6
    a = np.abs(X)
    dome = lambda cx, base, r: (np.hypot((np.abs(X) - cx) / r, np.maximum(y - base, 0) / (r * 0.98)) < 1) & (y >= base) | (np.abs(np.abs(X) - cx) < r * 0.10 * np.clip(1 - (y - base - r) / (r * 0.55), 0, 1)) & (y > base + r * 0.9)
    body = up & ((a < 8.4) & (y < 4.6) | (a < 5.4) & (y < 6.4) | (a < 4.3) & (y < 7.6))
    domes = up & (dome(0, 7.5, 4.0) | dome(6.6, 4.6, 1.45))
    tower = np.zeros(len(o), bool)
    gold = np.zeros(len(o), bool)
    for cx, h in ((10.6, 17.5),):
        s = np.abs(a - cx)
        tower |= up & ((s < 0.78) & (y < h * 0.80) | (s < 1.15) & (np.abs(y - h * 0.50) < 0.28) | (s < 1.15) & (np.abs(y - h * 0.78) < 0.28) | (s < 0.55) & (y < h * 0.90) & (y > h * 0.8) | (s < 0.75 * np.clip(1 - (y - h * 0.89) / (h * 0.17), 0, 1) ** 0.7) & (y > h * 0.89))
    side = np.clip(0.45 + 0.45 * np.where(domes, X / np.where(a > 5, 1.45, 4.0) - np.where(a > 5, np.sign(X) * 6.6 / 1.45, 0), np.where(tower, (a - 10.6) * np.sign(X) / 0.8, 0.35)), 0, 1)
    stone = mix(haze("#8E7690", 0.15), haze("#FFF2DC", 0.10), side)
    copper = mix(haze("#2E6A7A", 0.15), haze("#8AD0C0", 0.12), side) * (0.92 + 0.10 * np.cos(X * 5))[:, None]
    f = np.modf(a / 1.9)[0] - 0.5
    arch = body & (np.abs(f) < 0.30) & (y > 0.2) & (y < 3.0 + 0.8 * np.sqrt(np.clip(1 - (f / 0.30) ** 2, 0, 1))) & (a < 7.6)
    top = body & (np.abs(np.modf(a / 0.9)[0] - 0.5) < 0.2) & (np.abs(y - 6.9) < 0.38) & (a < 4.1)
    palm = np.zeros(len(o), bool)
    for px, ph in ((9.5, 5.2), (23.5, 6.8), (27, 5.4), (-24, 6.4), (-33, 5.0), (36, 7)):
        u, v = x - px, y - ph
        frond = np.zeros(len(o), bool)
        for rise, long, drop in ((0.2, 2.6, 0.55), (0.9, 3.2, 0.42), (1.8, 2.7, 0.62), (3.2, 1.7, 1.3)):
            s = np.abs(u)                                        # each leaf climbs, bends over and hangs, with a toothed lower edge
            arc = rise * s - drop * s * s
            thick = 0.62 * np.sqrt(np.clip(s / long * (1 - s / long) * 4, 0, 1)) * (0.65 + 0.35 * np.sign(np.sin(s * 11)))
            frond |= (s < long) & (v < arc + 0.12) & (v > arc - thick - 0.05)
        palm |= up & (frond | (np.abs(u - 0.02 * v * v * 0.3) < 0.24) & (v < 0) & (v > -14))
    return layer([(rgb("#FFF6D0") * 1.7, sun_), (haze("#A88CA0", 0.45), back), (stone, body | tower), (haze("#6A5A7A", 0.2), arch | top), (copper, domes), (tone, roofs), (haze("#5A4A68", 0.15), win), (haze("#4A6A58", 0.12), palm)])


scene = Scene(parts, surface, [((-14, -5.1, -2.5), (14, 3.15, 3.6))], sky, sun=(0.62, 0.50, 0.40), warm="#FFD8A0", bright=1.3, cool="#A8A8E0", dim=0.62)
pic, cover, _ = shot.take(scene, view)

mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#FFF6D0", "#EDB548", "#2F6FB8", "#8CB84A"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# ---- steam from the cups, doves that pass far away
STEAM = ["....x...", "...xx...", "..xx....", "..xx....", "...xx...", "....xx..", "....xx..", "...xx...", "..xx....", "..x....."]
for i, (cx, cz) in enumerate(CUPS[:2]):
    u, v = shot.spot(cx, 0.55, cz)
    for k in range(2):
        layers.append(pixels(STEAM, {"x": "#FFF6E8"}, shot.cell, 0.5, shot.at, (u + 3 * k - 2, v), (0.5, 1), moves=[move("y", 4, 4, -20, phase=k * 0.5 + i * 0.25, ease="line"), move("alpha", 4, 0, 0.42, 0.24, 0, phase=k * 0.5 + i * 0.25), move("x", 4, 0, 2.5, -1.5, 0, phase=k * 0.5 + i * 0.25)]))
DOVE = [["w.....w", ".ww.ww.", "..www..", "...w..."], [".......", "wwwwwww", "..www..", "...w..."], [".......", "..www..", ".wwwww.", "w..w..w"], [".......", "wwwwwww", "..www..", "...w..."]]
for i, (y, p) in enumerate(((-262, 0.0), (-254, 0.03), (-271, 0.055))):
    layers += frames(DOVE, {"w": "#FFF8F0"}, shot.cell, 0.8, 0.28, shot.at, (0, y), phase=i * 0.3, moves=[move("x", 24, -520, 520, phase=p + 0.45, ease="line"), move("y", 6, -4, 4, -4, phase=i * 0.3)])
write(__file__, [*layers, shot.under("#175E5E", 0.3)], ["#28468E", "#5C7CC0", "#B8A4C8", "#FFC890", "#FFE2A8"], [0, 0.26, 0.42, 0.54, 0.62], L, still=2)
