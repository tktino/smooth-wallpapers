"""Writes live.json: Ganesh Chaturthi: Ganesha in painted clay under marigolds, with modak, hibiscus, durva grass and lamps. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.73), (0, 4.7, 14), 0, 44, 206, 132)
CLOTH, SKIN, GOLD, DHOTI, SHAWL, MODAK, RED, GRASS, FLOWER, SEAT, WHITE, MOUSE, DARK, LEAF = range(14)       # decimetres
G, GY, GZ = 0.90, 0.42, -0.95
LAMPS = [(-2.02, -0.35), (2.02, -0.35)]
MODAKS = [(0.33 * a + 0.165 * (b % 2) + 0.0, 0.11, 1.42 + b * 0.30) for b in range(3) for a in (-1.5, -0.5, 0.5, 1.5)] + [(0.33 * a, 0.38, 1.60 + b * 0.28) for b in range(2) for a in (-1, 0, 1)] + [(-0.16, 0.64, 1.72), (0.17, 0.64, 1.74)]


def chain(x, y, z, l, k=0.06):
    d = None
    for (ax, ay, az, a), (bx, by, bz, b) in zip(l, l[1:]):
        v = stick(x, y, z, (ax, ay, az), (bx, by, bz), a, b)
        d = v if d is None else melt(d, v, k)
    return d


TRUNK = [(0, 2.05, 0.50, 0.215), (-0.03, 1.72, 0.72, 0.185), (-0.06, 1.42, 0.80, 0.155), (0.02, 1.18, 0.86, 0.13), (0.22, 1.05, 0.92, 0.105), (0.44, 1.12, 0.95, 0.09), (0.50, 1.28, 0.92, 0.075)]


def ganesha(x, y, z):
    s = np.abs(x)
    # legs crossed, the belly, the chest
    yield melt(chain(s, y, z, [(0.28, 0.30, 0.05, 0.32), (0.98, 0.24, 0.42, 0.25)]), chain(s, y, z, [(0.98, 0.22, 0.42, 0.23), (0.16, 0.14, 0.78, 0.15)]), 0.06), DHOTI
    yield np.minimum(ball(x - 0.20, y - 0.13, z - 0.93, 0.22, 0.10, 0.13), ball(x + 0.24, y - 0.10, z - 0.90, 0.22, 0.10, 0.13)), SKIN
    body = melt(ball(x, y - 0.90, z - 0.14, 0.70, 0.66, 0.58), ball(x, y - 1.50, z, 0.60, 0.40, 0.40), 0.18)
    # four arms: two raised behind, one blesses, one holds a sweet
    arms = chain(s, y, z, [(0.48, 1.62, -0.05, 0.20), (1.02, 1.42, 0.02, 0.155), (1.16, 1.98, 0.16, 0.115)])
    left = chain(x, y, z, [(-0.50, 1.50, 0.10, 0.20), (-0.98, 1.00, 0.36, 0.15), (-0.90, 1.24, 0.72, 0.11)])
    right = chain(x, y, z, [(0.50, 1.50, 0.10, 0.20), (0.98, 0.98, 0.36, 0.15), (0.74, 0.98, 0.84, 0.11)])
    yield melt(melt(body, arms, 0.10), np.minimum(left, right), 0.10), SKIN
    palm = box(x + 0.90, y - 1.42, z - 0.78, 0.115, 0.12, 0.045, 0.04)
    f = np.clip(np.round((x + 0.90) / 0.062), -1.5, 1.5)
    f = np.clip(np.floor((x + 0.90) / 0.062) + 0.5, -1.5, 1.5)
    fingers = stick(x + 0.90 - f * 0.062, y + 0.02 * f * f, z, (0, 1.50, 0.78), (0, 1.70, 0.79), 0.029, 0.024)
    thumb = stick(x, y, z, (-0.80, 1.38, 0.78), (-0.70, 1.48, 0.80), 0.030)
    yield np.minimum(np.minimum(palm, fingers), thumb), SKIN
    yield np.minimum(ball(s - 1.17, y - 2.08, z - 0.18, 0.12, 0.12, 0.10), ball(x - 0.72, y - 0.99, z - 0.92, 0.14, 0.07, 0.12)), SKIN
    # the head: two bumps on the forehead, wide ears, a trunk that turns to the sweet
    head = melt(ball(x, y - 2.14, z - 0.16, 0.45, 0.43, 0.42), ball(s - 0.17, y - 2.36, z - 0.26, 0.24, 0.22, 0.24), 0.08)
    head = melt(head, ball(s - 0.25, y - 1.98, z - 0.36, 0.17, 0.17, 0.17), 0.08)
    yield melt(head, chain(x, y, z, TRUNK), 0.10), SKIN
    u, w = spin(s - 0.42, z - 0.10, 22)
    ear = np.maximum(ball(u - 0.32, y - 2.10, w + 0.0, 0.42, 0.50, 0.10), -ball(u - 0.36, y - 2.08, w - 0.17, 0.30, 0.38, 0.13))
    yield ear * 0.8, SKIN
    yield np.minimum(stick(x, y, z, (0.21, 1.90, 0.52), (0.42, 1.74, 0.86), 0.065, 0.022), stick(x, y, z, (-0.21, 1.90, 0.52), (-0.33, 1.81, 0.70), 0.065, 0.055)), WHITE
    # the crown, and a wheel of light behind it
    r, a = np.hypot(x, z - 0.12), np.arctan2(z - 0.12, x)
    yield turned(r, y, [(2.42, 0.43), (2.48, 0.46), (2.56, 0.44), (2.62, 0.38), (2.80, 0.36), (2.92, 0.27), (2.98, 0.28), (3.10, 0.17), (3.16, 0.18), (3.26, 0.08), (3.33, 0.10), (3.44, 0.02)]) - 0.012 * np.cos(a * 18), GOLD
    yield np.maximum(np.maximum(ball(s - 0.0, y - 2.62, z - 0.50, 0.14, 0.18, 0.07), -9), -9), GOLD
    # ornaments: necklaces, bracelets, belt
    q = np.hypot(x, (y - 1.72) * 1.0)
    for w_, t in ((0.40, 0.040), (0.56, 0.034)):
        front = np.hypot(q - w_, np.maximum(np.abs(body) - 0.01, 0)) - t
        yield np.maximum(front, np.maximum(y - 1.66, -z)) * 0.7, GOLD
    for px, py, pz, r_ in ((1.10, 1.80, 0.12, 0.135), (0.99, 1.22, 0.0, 0.0)):
        if r_:
            yield np.maximum(np.hypot(np.hypot(s - px, z - pz) - r_, y - py) - 0.035, -9), GOLD
    yield np.hypot(np.hypot(x + 0.915, z - 0.62) - 0.12, y - 1.20) - 0.032, GOLD
    yield np.hypot(np.hypot(x - 0.80, y - 0.98) - 0.12, z - 0.68) - 0.032, GOLD
    # the goad and the noose, the sweet in his palm
    yield np.minimum(stick(x, y, z, (-1.17, 1.86, 0.24), (-1.17, 2.52, 0.24), 0.026), np.minimum(stick(x, y, z, (-1.17, 2.50, 0.24), (-1.17, 2.72, 0.24), 0.05, 0.005), np.maximum(np.abs(np.hypot(x + 1.02, y - 2.50) - 0.14) - 0.024, np.maximum(np.abs(z - 0.24) - 0.025, 2.42 - y)))), GOLD
    yield np.minimum(np.hypot(np.hypot((x - 1.19) * 1.25, y - 2.46) - 0.19, z - 0.24) - 0.032, stick(x, y, z, (1.18, 2.02, 0.24), (1.18, 2.28, 0.24), 0.034)), GOLD
    r = np.hypot(x - 0.72, z - 0.93)
    yield turned(r, y - 1.03, [(0, 0.10), (0.05, 0.13), (0.12, 0.11), (0.19, 0.04), (0.25, 0.005)]) - 0.008 * np.cos(np.arctan2(z - 0.93, x - 0.72) * 9), MODAK
    # a red shawl over the shoulders
    front = np.abs(np.abs(s - 0.52 - 0.10 * np.sin(y * 2)) - 0.0) - 0.10
    yield np.maximum(np.maximum(np.abs(body - 0.015) - 0.022, front), np.maximum(y - 1.86, 0.55 - y)) * 0.7, SHAWL


def hibiscus(x, y, z, size, yaw):
    """Five wide petals and the long middle; it faces the viewer and up."""
    u, w = spin(x, z, yaw)
    v, w = spin(y, w, -48)
    r, a = np.hypot(u, v) / size, np.arctan2(v, u)
    k = 6.28319 / 5
    f = np.abs(a - np.round(a / k) * k)
    half = 0.40 * np.sin(np.clip(r, 0, 1) * 2.75) ** 0.6 + 0.02 * np.sin(a * 40)
    petal = np.maximum(np.maximum(np.abs(w / size - 0.30 * r + 0.25 * r * r - 0.04 * np.sin(a * 25) * r) - 0.025, f * r - half), r - 1.0)
    mid = np.minimum(stick(u, v, w, (0, 0, 0), (0.05 * size, 0.18 * size, 0.85 * size), 0.035 * size), ball(u - 0.05 * size, v - 0.18 * size, w - 0.85 * size, 0.09 * size))
    return petal * size * 0.55, mid


def parts(x, y, z):
    fold = 0.02 * np.sin(x * 1.5 + np.sin(z * 1.1) * 1.5)
    yield box(x, y + 0.1 - fold, z - 0.5, 14, 0.09, 2.9, 0.03), CLOTH
    yield np.maximum(np.abs(z - 3.42 - 0.04 * np.sin(x * 5) * np.clip(-y, 0, 1)) - 0.03, np.maximum(y, -5 - y)) * 0.9, CLOTH
    # his seat
    yield box(x, y - 0.20, z - GZ - 0.32, 1.42, 0.20, 0.98, 0.05), SEAT
    yield np.minimum(box(x, y - 0.38, z - GZ - 0.32, 1.47, 0.035, 1.03, 0.02), box(x, y - 0.04, z - GZ - 0.32, 1.47, 0.04, 1.03, 0.02)), GOLD
    near = np.maximum(np.maximum(np.abs(x) - 1.6, np.abs(z - GZ - 0.4) - 1.2), y - 3.8)
    i = np.where(near < 0.15)[0]
    blank = np.maximum(near, 0.10)
    if len(i):
        for v, m in ganesha(x[i] / G, (y[i] - GY) / G, (z[i] - GZ) / G):
            w = blank.copy()
            w[i] = np.where(near[i] < 0.0, 9, np.maximum(near[i], 0.1))
            w[i] = np.minimum(w[i], v * G * 0.92)
            yield w, m
    else:
        yield blank, SKIN
    # a brass plate with a hill of modak on a banana leaf
    r = np.hypot(x / 1.12, z - 1.75)
    yield turned(r, y, [(0, 0.6), (0.03, 0.7), (0.05, 0.88), (0.12, 0.98), (0.14, 0.98)]), GOLD
    yield np.maximum(np.maximum(np.abs(y - 0.075 - 0.02 * np.sin(x * 22)) - 0.012, np.abs(z - 1.75) - 0.70 * np.sqrt(np.clip(1 - (x / 1.35) ** 2, 0, 1))), np.abs(x) - 1.34) * 0.7, LEAF
    d = None
    for cx, cy, cz in MODAKS:
        r, a = np.hypot(x - cx, z - cz), np.arctan2(z - cz, x - cx)
        v = (turned(r, y - cy + 0.02, [(0, 0.10), (0.05, 0.158), (0.12, 0.160), (0.20, 0.105), (0.27, 0.045), (0.34, 0.022), (0.38, 0.004)]) - 0.016 * np.cos(a * 9 + cx * 20) * np.clip(r * 8, 0, 1)) * 0.85
        d = v if d is None else np.minimum(d, v)
    yield d, MODAK
    # red hibiscus, and durva grass in threes
    for hx, hy, hz, size, yaw in ((-1.55, 0.26, 1.75, 0.46, 18), (1.55, 0.26, 1.80, 0.46, -18), (-1.30, 0.22, 2.55, 0.40, 10), (1.28, 0.22, 2.60, 0.40, -12)):
        a, b = hibiscus(x - hx, y - hy, z - hz, size, yaw)
        yield a, RED
        yield b, FLOWER
    d = None
    for k in range(11):
        a = -0.5 + k * 0.1
        v = stick(x, y, z, (0.02 * (k - 5), 0.07, 2.98), (a * 1.0, 0.13 + 0.05 * (k % 3), 2.52 - 0.12 * (k % 2)), 0.022, 0.006)
        d = v if d is None else np.minimum(d, v)
    yield d, GRASS
    yield stick(x, y, z, (-0.10, 0.08, 2.86), (0.10, 0.08, 2.86), 0.05), SHAWL
    # tall lamps
    for lx, lz in LAMPS:
        r, a = np.hypot(x - lx, z - lz), np.arctan2(z - lz, x - lx)
        yield turned(r, y, [(0, 0.42), (0.06, 0.44), (0.12, 0.36), (0.22, 0.14), (0.32, 0.09), (0.42, 0.15), (0.52, 0.08), (0.9, 0.07), (1.0, 0.13), (1.1, 0.07), (1.55, 0.065), (1.62, 0.12), (1.70, 0.16), (1.76, 0.30), (1.84, 0.36), (1.88, 0.36)]), GOLD
        yield turned(r, y, [(1.86, 0.10), (1.95, 0.07), (2.05, 0.12), (2.15, 0.06), (2.28, 0.09), (2.42, 0.01)]), GOLD
    # the mouse, his companion, with a sweet of its own
    X, Y, Z = x + 0.88, y, z - 0.72
    d = melt(ball(X, Y - 0.17, Z, 0.17, 0.16, 0.22), ball(X - 0.04, Y - 0.30, Z - 0.19, 0.10, 0.10, 0.13), 0.06)
    d = np.minimum(d, ball(np.abs(X - 0.03) - 0.10, Y - 0.40, Z - 0.13, 0.065, 0.07, 0.03))
    yield np.minimum(d, chain(X, Y, Z, [(0.0, 0.08, -0.18, 0.03), (-0.25, 0.05, -0.22, 0.025), (-0.42, 0.06, -0.05, 0.015)])), MOUSE
    yield ball(np.abs(X - 0.04) - 0.055, Y - 0.335, Z - 0.29, 0.020), DARK


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8E1A3A", "#F2A878", "#F2BC46", "#F4C22E", "#D8243A", "#FBF6EC", "#D81E34", "#4EA83A", "#F8D84A", "#A8323E", "#FFFDF4", "#9A8A84", "#1A1014", "#3E8A3A")])[m].copy()
    X, Y, Z = x / G, (y - GY) / G, (z - GZ) / G
    s = np.abs(X)
    k = m == SKIN
    # rosy inner ears, lines on the trunk, eyes, the mark on the forehead
    ear = k & (np.hypot((s - 0.72) / 0.27, (Y - 2.08) / 0.36) < 1) & (Z < 0.35) & (s > 0.44)
    base = np.where(ear[:, None], rgb("#F08A7A"), base)
    trunk = k & (Z > 0.62) & (Y < 1.86) & (Y > 0.98) & (s < 0.62) & (np.modf(np.abs(Y + X * 0.35) * 9)[0] < 0.22) & (Y > 1.15)
    base = np.where(trunk[:, None], base * 0.74, base)
    face = k & (Z > 0.30) & (Y > 1.8)
    eu, ev = (s - 0.235) / 0.105, (Y - 2.13 - 0.12 * (s - 0.235)) / 0.056
    white = face & (eu * eu + ev * ev < 1)
    lid = face & (eu * eu + ev * ev < 1.7) & (ev > 0.0) & ~white
    pupil = white & (np.hypot((s - 0.235) / 0.045, (Y - 2.13) / 0.050) < 1)
    base = np.where(white[:, None], rgb("#FFFFFF"), base)
    base = np.where((pupil | lid)[:, None], rgb("#241014"), base)
    tilak = face & (((np.abs(X) < 0.030) & (np.abs(Y - 2.34) < 0.085)) | (np.abs(np.hypot(X, (Y - 2.40)) - 0.115) < 0.022) & (Y < 2.42))
    base = np.where(tilak[:, None], rgb("#C81E2E"), base)
    # the thread across his body, the folds and border of the dhoti
    thread = k & (np.abs(Y - 1.02 - X * 0.62 + 0.10 * np.sin(X * 3)) < 0.024) & (Z > 0.25) & (Y < 1.6) & (s < 0.72) & (Y > 0.40)
    base = np.where(thread[:, None], rgb("#FFFDF4"), base)
    navel = k & (np.hypot(X, Y - 0.72) < 0.035) & (Z > 0.5)
    base = np.where(navel[:, None], rgb("#C87A50"), base)
    d = m == DHOTI
    folds = d & (np.sin((X * 1.0 + np.sign(X) * Z * 1.6) * 24) > 0.55)
    base = np.where(folds[:, None], rgb("#D8921E"), base)
    base = np.where((d & (np.abs(Y - 0.10) < 0.045))[:, None], rgb("#C8203A"), base)
    w = m == SHAWL
    base = np.where((w & (np.abs(np.abs(s - 0.52 - 0.10 * np.sin(Y * 2)) - 0.075) < 0.020))[:, None], rgb("#F8CE5A"), base)
    # the cloth: gold paisley dots and a border
    c = m == CLOTH
    v = np.where(z > 3.35, 3.4 - y, z)
    f, g = np.modf(np.abs(x) / 0.66 + 0.5)[0] - 0.5, np.modf(np.abs(v + 20) / 0.66)[0] - 0.5
    r = np.hypot(f, g)
    a = np.arctan2(g, f)
    dot_ = (r < 0.07) | (np.abs(r - 0.21 - 0.05 * np.cos(a * 8)) < 0.030)
    border = (np.abs(v - 3.72) < 0.035) | (np.abs(v - 4.55) < 0.035) | (np.abs(v - 4.13 - 0.22 * np.sin(x * 5.2)) < 0.040) | (np.hypot(np.modf(np.abs(x) / 0.604 + 0.25)[0] - 0.5, (v - 4.13) / 0.604) < 0.12)
    base = np.where((c & np.where((v > 3.6) & (v < 4.7), border, dot_))[:, None], rgb("#EDB848"), base)
    base = np.where(c[:, None], base * (0.94 + 0.06 * np.sin(x * 55) * np.sin((z + y) * 55))[:, None], base)
    e = m == SEAT
    base = np.where((e & (np.abs(np.modf(np.abs(x) / 0.22)[0] - 0.5) + np.abs(y - 0.21) / 0.22 < 0.42))[:, None], rgb("#F2C04A"), base)
    h = m == RED
    base = np.where(h[:, None], base * (0.75 + 0.35 * rough(x * 9, y * 9, z * 9))[:, None], base)
    l = m == LEAF
    base = np.where(l[:, None], base * np.where(np.abs(z - 1.75) < 0.03, 1.5, 0.85 + 0.25 * (np.sin(x * 40) > 0))[:, None], base)
    bump = np.where((m == GOLD) & (Y > 2.5) & (s < 0.5), np.cos(np.arctan2(Z - 0.12, X) * 14) * np.cos(Y * 30), 0)
    return dict(base=base, metal=(m == GOLD) * 0.9, gloss=k * 0.45 + d * 0.3 + (m == MODAK) * 0.35 + np.isin(m, (WHITE, DARK)) * 0.8, bump=bump, thin=np.isin(m, (RED, GRASS)) * 0.7 + (m == MODAK) * 0.25)


warm_ = fade([(0, "#FFB870"), (0.3, "#D86A4A"), (1, "#6A1E3E")])
scene = Scene(parts, surface, [((-14, -5.1, -2.5), (14, 0.05, 3.6)), ((-2.5, 0, -1.9), (2.5, 3.9, 3.2))], warm_, sun=(-0.42, 0.62, 0.66), warm="#FFE6C8", bright=1.05, cool="#B08AC0", dim=0.62, lamps=[((x, 2.2, z + 0.5), "#FFB050", 1.5) for x, z in LAMPS])
WALL = "#5A1236"


def room(o, d):
    """A cloth wall, a golden arch behind him, marigolds in strings."""
    b = (-3.2 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    glow = np.exp(-(x / 2.6) ** 2 - ((y - 2.4) / 2.2) ** 2)
    fold = 0.5 + 0.5 * np.sin(x * 9 + np.sin(y * 0.7) * 0.6)
    c = mix(rgb(WALL), rgb("#E8662E"), glow * 0.9) * (0.72 + 0.36 * fold)[:, None]
    # the wheel of light: rays in two golds inside a ring
    q, a = np.hypot(x, y - 2.42), np.arctan2(y - 2.42, x)
    ray = np.modf(np.abs(a) / 6.28319 * 36)[0]
    disc = q < 1.62
    c = np.where(disc[:, None], np.where((ray < 0.5)[:, None], rgb("#F8C84A"), rgb("#E8902A")) * (0.70 + 0.5 * np.clip(1 - q / 1.62, 0, 1))[:, None], c)
    leaf_ = (q >= 1.62) & (q < 1.62 + 0.30 * np.abs(np.cos(a * 14)) ** 0.7)
    c = np.where(leaf_[:, None], rgb("#F2B43A") * (0.75 + 0.5 * np.abs(np.cos(a * 14)))[:, None], c)
    c = np.where((np.abs(q - 1.60) < 0.055)[:, None], rgb("#A82A2E"), c)

    def beads(px, py, r):
        """One flower head seen from the front, with its ruffles."""
        k, t = np.hypot(x - px, y - py) / r, np.arctan2(y - py, x - px)
        return k < 1, 0.55 + 0.35 * np.sin(k * 14 + np.sin(t * 7) * 1.2) * 0.5 + 0.35 * (1 - k) + 0.12 * np.sin(t - 0.8)
    # strings of marigolds: curves from post to post, and strands that hang at the sides
    span = 1.15
    i = np.round(x / span - 0.5) + 0.5
    f = (x - i * span) / span
    for drop, top, big, off in ((0.55, 4.62, 0.125, 0), (0.25, 4.70, 0.13, 1)):
        n_ = 11
        j = np.clip(np.round((f + 0.5) * n_), 0, n_)
        fx = j / n_ - 0.5
        px, py = (i + fx) * span, top - drop * (1 - (fx * 2) ** 2)
        on, shade = beads(px, py, big)
        color = np.where(((j + off) % 4 < 2)[:, None], rgb("#F8A01E"), rgb("#FFD23A"))
        c = np.where(on[:, None], color * shade[:, None] * 1.25, c)
    k = np.round(x / span)
    j = np.round(y / 0.21)
    long = np.where(np.abs(k) >= 2, 0.4, 3.75)
    on, shade = beads(k * span, j * 0.21, 0.12)
    on &= (y > long) & (y < 4.75) & (np.abs(k) >= 1)
    color = np.where((j % 5 == 0)[:, None], rgb("#4E9A3A"), np.where((np.floor(j / 5) % 2 == 0)[:, None], rgb("#F88A1E"), rgb("#FFD23A")))
    c = np.where(on[:, None], color * shade[:, None] * 1.25, c)
    return c, np.ones(len(o), bool)


pic, cover, _ = shot.take(scene, room)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 22, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = Sheet([(pic, mask)], keep=("#D81E34", "#4EA83A", "#FFD23A", "#F2A878"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
flames, shine = [], []
for i, (x, z) in enumerate(LAMPS):
    for j, dx in enumerate((-0.30, 0.0, 0.30)):
        u, v = shot.spot(x + dx, 1.92, z + (0.36 if dx == 0 else 0.1))
        flames += burning(shot.at, (u, v + 2), shot.cell, 0.42, (i * 0.45 + j * 0.31) % 1)
    u, v = shot.spot(x, 2.1, z)
    shine.append((u, v, 95))
# ---- petals that come down past him
PETAL = [["pp.", "ppo", ".oo"], [".p.", "ppo", "oo."], ["...", "ppp", ".oo"]]
fall = []
for i, (x, p) in enumerate(((-120, 0.1), (-62, 0.45), (75, 0.3), (130, 0.7), (100, 0.95))):
    fall += frames(PETAL, {"p": "#FFC83A", "o": "#F08A1E"}, shot.cell, 1.5, 0.5, shot.at, (x, -265), phase=p, moves=[move("y", 8, 0, 300, phase=p, ease="line"), move("alpha", 8, (0, 0), (0.08, 1), (0.88, 1), (1, 0), phase=p), move("x", 4, -7, 7, -7, phase=p)])
write(__file__, [*layers, *halo(shot.at, shine, "#FFC46A", 0.36, every=6, levels=4), *flames, *fall, shot.under("#5A1230", 0.3)], [WALL, WALL], [0, 1], L, still=1)
