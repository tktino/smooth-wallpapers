"""Writes live.json: Losar at the great stupa of Boudhanath: strings of prayer flags, the snow of the Himalaya behind. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.71), (0, 6, 62), 0, 5.5, 206, 138)
WHITE, GOLD, RED, FLAG, FLOOR, HARMIKA, HOUSE = range(7)       # metres
BLUE, SNOW, FIRE, GREEN, EARTH = "#2F62C8", "#F6F4F0", "#D8303A", "#2F9A56", "#F2C230"      # the order never changes
STRINGS = [(math.radians(a), R, h) for a, R, h in ((12, 25, 2.2), (40, 24, 2.2), (66, 23, 2.2), (114, 23, 2.2), (140, 24, 2.2), (168, 25, 2.2), (-18, 25, 3.0), (198, 25, 3.0))]


def parts(x, y, z):
    yield y, FLOOR
    a, b = np.abs(x), np.abs(z)
    for half, notch, lo, hi in ((18.0, 11.0, 0, 2.0), (15.4, 9.2, 2.0, 3.7), (13.0, 7.6, 3.7, 5.3)):
        f = np.minimum(np.maximum(a - half, b - notch), np.maximum(a - notch, b - half))
        f = np.minimum(f, np.maximum(a, b) - (half + notch) / 2)
        yield np.maximum(f, np.abs(y - (lo + hi) / 2) - (hi - lo) / 2), WHITE
        yield np.maximum(f - 0.22, np.abs(y - hi) - 0.16), WHITE
    r = np.hypot(x, z)
    yield turned(r, y, [(5.2, 11.4), (6.6, 11.4), (6.7, 11.0), (7.0, 10.8)]), WHITE
    yield turned(r, y, [(6.8, 10.6), (8.5, 10.55), (10.5, 9.8), (12.5, 8.2), (14.2, 5.6), (15.1, 3.2), (15.5, 1.0)]), WHITE
    yield box(x, y - 16.9, z, 2.35, 1.9, 2.35, 0.05), HARMIKA
    yield box(x, y - 19.0, z, 2.95, 0.42, 2.95, 0.05), RED
    # thirteen steps to the top
    k = np.clip(np.floor((y - 19.4) / 0.62), 0, 12)
    yield np.maximum(np.maximum(a, b) - (2.75 - k * 0.165), np.abs(y - 19.4 - 4.03) - 4.03) * 0.8, GOLD
    yield turned(r, y, [(27.3, 0.8), (27.7, 1.5), (28.3, 1.6), (28.8, 1.5), (29.0, 0.9)]), RED
    yield turned(r, y, [(28.9, 1.2), (29.3, 1.35), (29.8, 0.7), (30.4, 0.55), (31.0, 0.75), (31.8, 0.4), (33.2, 0.06)]), GOLD
    for t, R, h in STRINGS:
        u, w = x * math.cos(t) + z * math.sin(t), z * math.cos(t) - x * math.sin(t)
        q = np.clip((u - 1.2) / (R - 1.2), 0, 1)
        line = 28.2 + (h - 28.2) * q - 5.0 * q * (1 - q)
        yield np.maximum(np.maximum(np.abs(w) - 0.07, np.abs(y - line + 0.55) - 0.55), np.maximum(1.2 - u, u - R)) * 0.55, FLAG
    # small white shrines at the corners, houses of the square behind
    u, w = a - 15.6, z - 12.5
    s = np.hypot(u, w)
    yield turned(s, y - 1.8, [(0, 1.3), (0.7, 1.3), (0.8, 1.05), (1.7, 0.95), (2.3, 0.4), (2.4, 0.42), (2.8, 0.40)]), WHITE
    yield turned(s, y - 1.8, [(2.75, 0.42), (3.9, 0.16), (4.6, 0.04)]), GOLD
    k = np.clip(np.round(x / 5.2), -14, 14)
    h = 3.6 + 2.6 * chance(k, 3)
    yield box(x - k * 5.2, y - h / 2, z + 27 + 2 * chance(k, 8), 2.45, h / 2, 2.0), HOUSE
    yield box(x - k * 5.2, y - h - 0.1, z + 26.8 + 2 * chance(k, 8), 2.6, 0.18, 2.4), RED


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F2EEE4", "#F0B432", "#A82A24", "#FFFFFF", "#B9A690", "#F0C050", "#D8B48A")])[m].copy()
    g = rough(x * 0.7, y * 0.7, z * 0.7)
    r, t = np.hypot(x, z), np.arctan2(z, x)
    w = m == WHITE
    base = np.where(w[:, None], base * (0.86 + 0.22 * g)[:, None], base)
    # saffron water thrown over the dome in arcs
    dome = w & (y > 7.0) & (r < 11)
    k = t / 6.28319 * 16
    arc = np.abs(np.modf(np.abs(k))[0] - 0.5) * 2
    swag = dome & (np.abs((y - 9.4) - 2.6 * np.sqrt(np.clip(1 - arc ** 2, 0, 1))) < 0.42) & (y < 13)
    base = np.where(swag[:, None], mix(base, rgb("#E8A83A"), np.full(len(p), 0.62)), base)
    ring = w & (np.abs(y - 6.1) < 0.36) & (r < 11.6) & (np.abs(np.modf(np.abs(t / 6.28319 * 72))[0] - 0.5) < 0.26)
    base = np.where(ring[:, None], rgb("#7A3A2A"), base)
    # the eyes that look to all four sides
    e = (m == HARMIKA) & (np.abs(n[:, 1]) < 0.5)
    q = np.where(np.abs(n[:, 2]) > np.abs(n[:, 0]), x, z)
    a, h = np.abs(q), y - 17.15
    lid = 0.30 * np.sin(np.clip((a - 0.28) / 1.55, 0, 1) * 3.14159)
    white = e & (a > 0.28) & (a < 1.83) & (h < lid) & (h > -0.16 - 0.10 * np.sin(np.clip((a - 0.28) / 1.55, 0, 1) * 6.28))
    ball_ = white & (np.abs(a - 1.0) < 0.30)
    brow = e & (a > 0.25) & (a < 1.95) & (np.abs(h - lid - 0.36) < 0.12)
    nose = e & (np.abs(np.hypot(q, h + 0.95) - 0.26) < 0.085) & (h < -0.62) | e & (np.abs(q - 0.1) < 0.08) & (np.abs(h + 0.55) < 0.2)
    base = np.where(white[:, None], rgb("#FFFFFF"), base)
    base = np.where((ball_ | brow | nose)[:, None], rgb("#24407A"), base)
    base = np.where((e & (np.abs(h - 0.98) < 0.12))[:, None], rgb("#B8322A"), base)
    skirt = (m == RED) & (np.abs(y - 19.0) < 0.5)
    base = np.where((skirt & (np.abs(np.modf(np.abs(np.where(np.abs(n[:, 2]) > 0.5, x, z)) * 1.1)[0] - 0.5) < 0.22))[:, None], rgb("#F0B432"), base)
    five = np.stack([rgb(c) for c in (BLUE, SNOW, FIRE, GREEN, EARTH)])
    k = np.floor((28.2 - y) * 0.45 + np.hypot(x, z) * 0.75).astype(int)
    base = np.where((m == FLAG)[:, None], five[k % 5], base)
    house = m == HOUSE
    c = np.round(x / 5.2)
    tint = np.stack([rgb(v) for v in ("#D8B48A", "#C98A6A", "#E8D8B8", "#B8A8A0")])[(chance(c, 5) * 3.99).astype(int)]
    base = np.where(house[:, None], tint, base)
    f = x - c * 5.2
    win = house & (np.abs(np.modf(np.abs(f) / 1.4)[0] - 0.5) < 0.24) & (np.abs(np.modf(y / 1.7)[0] - 0.5) < 0.27)
    base = np.where(win[:, None], rgb("#4A3A4A"), base)
    fl = m == FLOOR
    u, v = np.modf(np.abs(x / 1.8 + 40))[0], np.modf(np.abs(z / 1.8 + 40))[0]
    joint = (np.minimum(u, 1 - u) < 0.035) | (np.minimum(v, 1 - v) < 0.05)
    base = np.where(fl[:, None], base * np.where(joint, 0.68, 0.86 + 0.24 * chance(np.floor(x / 1.8 + 40), np.floor(z / 1.8 + 40)))[:, None], base)
    return dict(base=base, metal=(m == GOLD) * 0.85, thin=(m == FLAG) * 0.8, size=3.0)


sky = fade([(0, "#D8E6F4"), (0.12, "#8CBCE8"), (0.35, "#3E7CC8"), (1, "#1C4690")])


def view(o, d):
    x, y, ok = far_away(d)
    a, on_a = mountains(x, y, 39, 26, 30, 4.3, light="#FFF6EC", shade="#8FA6DC", rock="#6E78A4", mist="#BCD2EE", snow=0.42)
    b, on_b = mountains(x, y, 19, 13, 17, 9.1, light="#C9D2E8", shade="#6E82B4", rock="#5C6C98", mist="#B4CAE4", snow=0.02)
    green = y < 6.5 * (0.5 + rough(x * 0.09, 4.0))
    return layer([(a, ok & on_a), (b, ok & on_b), (mix(rgb("#4E7A5A"), rgb("#8AA878"), rough(x * 0.7, y * 1.4)), ok & green)])


scene = Scene(parts, surface, [((-90, -0.05, -31), (90, 0.05, 57)), ((-19, 0, -19), (19, 6, 19)), ((-12, 5, -12), (12, 34, 12)), ((-27, 0, -13), (27, 29, 27)), ((-76, 0, -31), (76, 7, -24))], sky, sun=(-0.55, 0.55, 0.62), warm="#FFE6BE", bright=1.35, cool="#94AEE4", dim=0.62, steps=130, airy=(FLAG,))
pic, cover, _ = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=(BLUE, FIRE, GREEN, EARTH, "#FFFFFF", "#24407A"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)


# ---- a string of flags near the eye, in the wind: a tile of ten flags in six pictures
def garland(t, wide=200, high=54):
    img = np.zeros((high, wide, 3)); on = np.zeros((high, wide), bool)
    x, y = np.meshgrid(np.arange(wide) + 0.5, np.arange(high) + 0.5)
    line = 4 + 7 * np.sin(np.pi * np.modf(x / 100)[0])
    k = np.floor(x / 20).astype(int)
    f = (x - k * 20 - 10) / 8.2
    q = (y - line) / 29
    wave = np.sin(6.28319 * (t + k * 0.3) - q * 3.6 + f * 1.1)
    side = wave * 2.6 * q
    f = (x - k * 20 - 10 - side) / 8.4
    q = (y - line - 0.9 * np.sin(6.28319 * (t + k * 0.3) + f * 2.4) * q) / 29
    col = np.stack([rgb(c) for c in (BLUE, SNOW, FIRE, GREEN, EARTH)])[k % 5] ** (1 / 2.2)
    flag = (np.abs(f) < 1) & (q > 0) & (q < 1)
    light = 0.86 + 0.20 * np.cos(6.28319 * (t + k * 0.3) - q * 3.6 + f * 1.1 + 0.8)
    ink = (np.abs(f) < 0.74) & (q > 0.12) & (q < 0.90) & ((np.modf(q * 9.4)[0] < 0.45) & (chance(np.floor(x / 2), np.floor(q * 9.4), 3.0) < 0.78)) & ~((np.abs(f) < 0.42) & (np.abs(q - 0.5) < 0.2))
    horse = (np.abs(f) < 0.36) & (np.abs(q - 0.5) < 0.16) & (rough(f * 5 + k * 3, q * 14, 2.0, 2) > 0.47)
    frame = ((np.abs(np.abs(f) - 0.86) < 0.07) | (np.abs(q - 0.05) < 0.025) | (np.abs(q - 0.95) < 0.025))
    img[flag] = (col * light[..., None])[flag]
    img[flag & (ink | horse)] *= 0.62
    img[flag & frame] *= 0.8
    cord = np.abs(y - line) < 1.1
    img[cord] = (0.93, 0.88, 0.78)
    on |= flag | cord
    return img, on


pics = [garland(i / 6) for i in range(6)]
flags = Sheet(pics, 40)
rows = [flags.rows(p, m, 0.03) for p, m in pics]
layers += frames(rows, {k: v for k, v in flags.ink.items() if k in set("".join("".join(r) for r in rows))}, shot.cell, 1.5, 0.6, (0.5, 0.80), (0, 0), (0.5, 0), tile=True)
write(__file__, [*layers, shot.under("#8E8074", 0.3)], ["#173C82", "#2E68B4", "#7CB0E2", "#D8E6F4"], [0, 0.28, 0.48, 0.64], L, still=2)
