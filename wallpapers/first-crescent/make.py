"""Writes live.json: the first crescent after sunset, over dunes, date palms and an oasis town. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

def frond(x, y, z, at, turn, long, up, wide=0.42):
    """One palm leaf from `at`: it rises by `up` and bends down under its own weight; cut into narrow leaflets."""
    X, Z = spin(x - at[0], z - at[2], turn)
    Y = y - at[1]
    u = np.clip(X / long, 0, 1)
    line = long * (up * u - (up + 0.55) * u * u * 0.8)
    v = np.abs(Z)
    w = wide * np.sin(np.pi * np.clip(0.10 + 0.88 * u, 0, 1)) ** 0.7
    k = np.modf(np.abs(X - v * 0.9 + 9) / 0.115)[0] - 0.5
    leaf_ = np.maximum(np.maximum(np.abs(Y - line + v * 0.55) - 0.012, v - w), (np.abs(k) - 0.33 + 0.12 * v / wide) * 0.115)
    rib = np.maximum(np.hypot(Y - line, Z) - 0.022, 0)
    d = np.minimum(leaf_, rib)
    return np.maximum(d, np.maximum(-X, X - long)) * 0.6


L = 24
shot = Shot((0.5, 0.735), (0, 2.6, 18), 0, 29, 190, 160)
SAND, HOUSE, LEAF, TRUNK, CLOTH, ROPE = range(6)
PALMS = [(2.55, 1.0, 3.5, 5), (3.35, -0.4, 4.7, -4), (-5.6, -1.5, 4.4, 4), (-7.4, -2.6, 5.6, -5), (9.0, -1.0, 5.2, 5), (-10.8, -1.0, 5.0, 6), (12.2, 0.4, 5.0, -5)]
TOWN = [(-1.2, -17, 1.3, 1.5, 1.2), (0.8, -18, 1.0, 2.1, 1.0), (2.7, -17.4, 1.3, 1.3, 1.2), (-3.4, -18, 1.2, 1.1, 1.1), (4.9, -18.4, 1.1, 1.7, 1.0), (-5.6, -17.6, 1.1, 1.5, 1.0), (7.2, -18, 1.2, 1.2, 1.0)]


def sand(x, z):
    way = 0.9 + 0.9 * np.sin(z * 0.24 + 1.2) * np.clip((9 - z) / 14, 0, 1)
    big = 1.15 * np.exp(-((x + 7.5) / 4.5) ** 2 - ((z - 1) / 7) ** 2) + 1.25 * np.exp(-((x - 8.5) / 4.0) ** 2 - ((z - 3) / 6) ** 2) + 0.45 * np.exp(-((x - 3.5) / 2.6) ** 2 - ((z + 6) / 3) ** 2)
    path_ = np.exp(-((x - way) / 0.95) ** 2)
    wind = 0.042 * np.sin(z * 6.0 + x * 2.0 + 4 * rough(x * 0.3, z * 0.3, 1.0)) * (1 - path_)
    return big - 0.13 * path_ + wind


def parts(x, y, z):
    yield (y - sand(x, z)) * 0.7, SAND
    d = None
    for i, (a, b, w, h, c) in enumerate(TOWN):
        e = np.maximum(box(x - a, y - h * 0.5, z - b, w, h * 0.5 + 0.1, c, 0.05), -box(x - a, y - h, z - b, w - 0.12, 0.15, c - 0.12))
        d = e if d is None else np.minimum(d, e)
    q = np.hypot(x + 2.1, z + 19)
    d = np.minimum(d, turned(q, y, [(0, 0.55), (3.0, 0.42), (3.1, 0.62), (3.3, 0.62), (3.35, 0.36), (4.0, 0.34), (4.3, 0.25), (4.55, 0.03)]))
    d = np.minimum(d, np.maximum(ball(x - 0.8, y - 2.1, z + 18, 0.85), 2.0 - y))
    yield d, HOUSE
    t, d = None, None
    for i, (a, b, h, lean) in enumerate(PALMS):
        g = float(sand(np.array([a]), np.array([b]))[0])
        k = math.sin(math.radians(lean)) * 0.45
        X = x - a - k * np.clip(y - g, 0, 9) ** 1.4
        e = np.maximum(np.hypot(X, z - b) - 0.17 - 0.03 * np.abs(np.modf(np.abs(y) / 0.20)[0] - 0.5) * 2 + 0.010 * y, y - g - h)
        t = e if t is None else np.minimum(t, e)
        cx, cy = a + k * h ** 1.4, g + h
        near = np.maximum(np.hypot(np.hypot(x - cx, y - cy), z - b) - 2.4, 0.3)
        w = near < 0.8
        e = np.array(near)
        if w.any():
            v = np.full(int(w.sum()), 9.0)
            for j in range(14):
                v = np.minimum(v, frond(x[w], y[w], z[w], (cx, cy - 0.05, b), j * 137.5 + i * 40, 1.6 + 0.5 * float(chance(j, i)), (0.95, 0.45, 0.0)[j % 3], 0.38))
            e[w] = v
        d = e if d is None else np.minimum(d, e)
    yield t, TRUNK
    yield d, LEAF
    # a traveller's tent, with a lamp inside
    X, Z = spin(x + 2.05, z - 2.6, 24)
    g = 0.16
    Y = y - g
    roof = 1.35 - 0.62 * np.abs(X) ** 1.1 - 0.10 * np.sin(np.clip(np.abs(X) / 1.7, 0, 1) * 3.14)
    skin = np.maximum(np.maximum(np.abs(Y - roof) - 0.03, np.abs(X) - 1.75), np.abs(Z) - 0.95) * 0.7
    rear = np.maximum(np.maximum(np.abs(Z + 0.92) - 0.03, Y - roof), np.abs(X) - 1.75) * 0.8
    yield np.minimum(skin, rear), CLOTH
    yield np.minimum(np.minimum(stick(X, Y, Z, (0, -0.2, 0.92), (0, 1.45, 0.92), 0.035), stick(X, Y, Z, (0, -0.2, -0.9), (0, 1.45, -0.9), 0.035)), np.minimum(stick(np.abs(X), Y, Z, (0.05, 1.35, 0.95), (1.9, -0.25, 1.7), 0.012), box(X, Y - 0.02, Z - 0.1, 1.2, 0.05, 0.8, 0.02))), ROPE


LAMP = (-1.95, 0.72, 2.8)


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#C88C72", "#B8866C", "#3E6E5A", "#6A5048", "#5A3844", "#7A5A44")])[m].copy()
    s = m == SAND
    base = np.where(s[:, None], base * (0.86 + 0.25 * rough(x * 3, z * 3) + 0.10 * chance(np.floor(x * 30), np.floor(z * 30)))[:, None], base)
    way = 0.9 + 0.9 * np.sin(z * 0.24 + 1.2) * np.clip((9 - z) / 14, 0, 1)
    k = np.floor(z / 0.36)
    foot = s & (np.hypot((x - way - 0.16 * np.where(k % 2 == 0, 1, -1)) / 0.085, (np.modf(np.abs(z / 0.36 + 60))[0] - 0.5) * 0.36 / 0.13) < 1)
    base = np.where(foot[:, None], base * 0.58, base)
    h = m == HOUSE
    who = np.floor(x / 1.05)
    win = h & (np.abs(n[:, 2]) > 0.6) & (np.abs(np.modf(np.abs(x + 40) / 0.72)[0] - 0.5) < 0.14) & (np.abs(np.modf(y / 0.82)[0] - 0.62) < 0.15)
    on = win & (chance(np.floor((x + 40) / 0.72), np.floor(y / 0.82)) < 0.72)
    base = np.where(h[:, None], base * (0.8 + 0.3 * rough(x * 3, y * 3, z * 3))[:, None], base)
    base = np.where((win & ~on)[:, None], base * 0.4, base)
    c = m == CLOTH
    X, Z = spin(x + 2.05, z - 2.6, 24)
    stripe = c & (np.abs(np.modf(np.abs(Z + 9) / 0.42)[0] - 0.5) < 0.12)
    base = np.where(stripe[:, None], rgb("#E8C8A0"), base)
    base = np.where(((m == ROPE) & (y < 0.62) & (np.abs(X) < 1.25))[:, None], np.where((np.modf(np.abs(X + 9) / 0.3)[0] < 0.4)[:, None], rgb("#E0A850"), rgb("#A8303E")), base)
    return dict(base=base, thin=(m == LEAF) * 0.4 + c * 0.6, emit=np.where(on[:, None], rgb("#FFC468") * 1.2, 0))


sky = fade([(0, "#F09A78"), (0.08, "#D87A84"), (0.25, "#7E5698"), (0.6, "#33317A"), (1, "#15163E")])
scene = Scene(parts, surface, [((-26, -0.4, -24), (26, 1.8, 11)), ((-13, 0, -5.5), (15, 8.6, 4)), ((-8, 0, -20.5), (9.5, 4.7, -15.5)), ((-4.6, -0.2, 0.2), (0.6, 1.9, 5.2))], sky, sun=(0.42, 0.42, -0.55), warm="#F0A890", bright=0.85, cool="#7A70C0", dim=0.85, lamps=[(LAMP, "#FFB050", 1.6)], steps=130)


def back(o, d):
    x, y, ok = far_away(d)
    a = ok & (y < 4.0 + 9 * rough(x * 0.045 + 3, 1.0) - 1.0)
    b = ok & (y < 1.6 + 5 * rough(x * 0.07, 6.0) - 0.8)
    return layer([(mix(rgb("#8A5A8C"), rgb("#C87A88"), step(6, 0, y)), a), (rgb("#6A4478"), b), (rgb("#9A6470"), ok & (y < -4.5))])


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
# ---- the moon, a day old: a thin bow, lit from below where the sun went down, and the rest of it just visible
n_ = 44
x, y = np.meshgrid((np.arange(n_ * 3) + 0.5) / n_ / 1.5 - 1, 1 - (np.arange(n_ * 3) + 0.5) / n_ / 1.5)
r = np.hypot(x, y)
z = np.sqrt(np.clip(1 - r * r, 0, 1))
s = np.array([0.40, -0.52, -0.755])
lit = np.clip((x * s[0] + y * s[1] + z * s[2]) * 4.5, 0, 1)
seas = rough(x * 1.8 + 4, y * 1.8 + 2, 1.0)
c = rgb("#FFF6DC") * (lit * 1.6)[..., None] + rgb("#5A4C90") * (0.75 + 0.4 * seas)[..., None] * (1 - lit)[..., None]
part = lambda v: v.reshape(n_, 3, n_, 3, -1).mean((1, 3))
pm, cm = np.clip(part(c), 0, 1) ** (1 / 2.2), part((r < 0.985)[..., None])[..., 0] > 0.5
if MOOD == "day":                                                # by day one sees only the lit side
    cm &= part(lit[..., None])[..., 0] > 0.25
ms = Sheet([(pm, cm)], 24, keep=("#FFF8E4",))
MX, MY = -34, -272
moon = pixels(ms.rows(pm, cm, 0.03), ms.ink, shot.cell * 0.9, 0.2, shot.at, (MX, MY))
venus = pixels(["..x..", "..o..", "xo#ox", "..o..", "..x.."], {"x": "#8A78C0", "o": "#D8D0F8", "#": "#FFFFFF"}, shot.cell, 0.2, shot.at, (38, -300), moves=[move("alpha", 4, 1, 0.55, 1)])
lx, ly = shot.spot(*LAMP)
blow = []
for i in range(14):                                              # sand that the wind takes along
    a = float(chance(i, 2.0))
    blow.append(pixels(["xxx" if i % 2 else "xx"], {"x": "#F0B898"}, shot.cell, 0.6, shot.at, (0, round(-30 + 175 * a, 1)), moves=[move("x", (8, 12, 24)[i % 3], -230, 230, phase=i / 14, ease="line"), move("alpha", (8, 12, 24)[i % 3], 0, 0.55, 0.2, 0.55, 0, phase=i / 14), move("y", 6, 0, -5, 0, phase=a)]))
write(__file__, [*stars(110, 8, 0.42), *halo(shot.at, [(MX + 8, MY + 10, 100)], "#FFE0C0", 0.26, every=12, depth=0.1), moon, venus, *layers, *halo(shot.at, [(lx, ly, 62)], "#FFB050", 0.42, every=3, depth=0.55, levels=4), *blow, shot.under("#7A5058")], ["#10123A", "#2C2C72", "#76529A", "#D87A84", "#F09A78"], [0, 0.30, 0.54, 0.67, 0.735], L, still=3)
