"""Writes live.json: the Ethiopian Epiphany: embroidered umbrellas and processional crosses at a pool with an old stone pavilion. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *
from world import clouds as puffs

L = 24
shot = Shot((0.5, 0.745), (0, 3.9, 17), 0, 32, 196, 150)
STONE, QUAY, UMB, GOLD, POLE, TREE, WOOD, TRUNK, WHITE = range(9)
UMBRELLAS = [(-1.42, 4.3, 2.00, 1.12, "#6A1238", 0), (1.42, 4.3, 2.00, 1.12, "#1E4A9A", 1), (3.75, 3.9, 2.05, 1.05, "#C84A28", 2), (-3.75, 3.9, 2.05, 1.05, "#1E7A50", 3), (6.1, 4.2, 2.0, 1.1, "#7A2A8A", 4), (-6.1, 4.2, 2.0, 1.1, "#C8961E", 5), (8.4, 3.9, 2.0, 1.05, "#A81E2E", 6), (-8.4, 3.9, 2.0, 1.05, "#1E4A9A", 1)]
CROSSES = [(0.0, 4.4, 2.75), (-2.62, 4.0, 2.70), (2.62, 4.0, 2.70), (-4.95, 4.0, 2.6), (4.95, 4.0, 2.6)]
CANOPY = [(-6.8, -10.0, 2.7, 2.5), (-4.6, -11.5, 3.3, 2.6), (6.6, -10.5, 3.0, 2.6), (4.6, -12, 3.0, 2.4), (-10.5, -9.0, 3.0, 2.9), (10.6, -9.0, 3.3, 3.0), (-14, -10, 3.2, 3.2), (14.5, -10, 3.0, 3.0), (-1.8, -13.5, 3.2, 2.3), (2.2, -13.5, 3.0, 2.3)]


def cross(X, Y, Z, s):
    """A lattice cross on a staff: four arms that grow wider, a woven middle, small crosses at the ends."""
    X, Y = np.abs(X / s), Y / s
    A, B = X, np.abs(Y)
    a, b = np.maximum(A, B), np.minimum(A, B)
    arm = np.maximum(b - 0.045 - 0.16 * np.clip(a - 0.10, 0, 1), a - 0.36)
    ring_ = np.abs(np.maximum(a, (a + b) * 0.7071) - 0.215) - 0.030
    tip = np.maximum(np.minimum(np.maximum(np.abs(a - 0.42) - 0.022, b - 0.075), np.maximum(np.abs(a - 0.42) - 0.075, b - 0.022)), -9)
    cut = np.minimum(np.hypot(a - 0.29, b) - 0.032, np.hypot(a - 0.12, b - 0.12) - 0.035)
    d = np.maximum(np.minimum(np.minimum(arm, ring_), tip), -cut)
    return np.maximum(d, np.abs(Z / s) - 0.022) * s * 0.9


def parts(x, y, z):
    # the pavilion in the water: arches below, walls with small windows, a broken crown
    x0, y0 = x, y
    x, y = x / 1.18, y / 1.18
    Z = (z + 6.6) / 1.18
    b = box(x, y - 1.9, Z, 2.35, 2.05, 1.7, 0.02)
    low = np.minimum(np.maximum(np.where(y > 0.75, np.hypot(np.abs(np.abs(x) - 0.78), y - 0.75), np.abs(np.abs(x) - 0.78)) - 0.42, np.abs(Z) - 3), np.maximum(np.where(y > 0.75, np.hypot(Z, y - 0.75), np.abs(Z)) - 0.42, np.abs(x) - 3))
    up = np.abs(np.abs(x) - 1.35)
    win = np.minimum(np.where(y > 2.62, np.hypot(up, y - 2.62), np.maximum(up, 0)) - 0.17, 9)
    win = np.maximum(np.maximum(win, 2.12 - y), -(Z - 1.3))
    door = np.maximum(np.maximum(np.where(y > 2.75, np.hypot(x, y - 2.75), np.abs(x)) - 0.24, 2.02 - y), -(Z - 1.3))
    b = np.maximum(b, -np.minimum(low, np.minimum(win, door)))
    ledge = box(x, y - 1.83, Z, 2.42, 0.05, 1.77, 0.01)
    teeth = np.maximum(np.abs(np.modf(np.abs(x + 20.33) / 0.66)[0] - 0.5) * 0.66 - 0.17, np.maximum(np.abs(y - 4.05 - 0.10 * chance(np.floor((x + 20.33) / 0.66), 1.0)) - 0.22, np.maximum(np.abs(np.abs(Z) - 1.55) - 0.13, np.abs(x) - 2.3)))
    turret = np.minimum(np.maximum(box(np.abs(x) - 1.95, y - 4.3, Z - 1.35, 0.30, 0.48, 0.28, 0.05), -np.maximum(np.where(y > 4.45, np.hypot(np.abs(x) - 1.95, y - 4.45), np.abs(np.abs(x) - 1.95)) - 0.12, 4.12 - y)), np.hypot(np.abs(x) - 1.95, np.hypot(y - 4.78, Z - 1.35)) - 0.29)
    yield np.minimum(np.minimum(b, ledge), np.minimum(teeth * 0.8, turret)), STONE
    # wooden balcony before the door
    rail = np.minimum(box(x, y - 1.98, Z - 1.95, 0.55, 0.035, 0.26, 0.01), np.minimum(np.maximum(np.maximum(np.abs(np.modf(np.abs(x + 9) / 0.13)[0] - 0.5) * 0.13 - 0.026, np.abs(y - 2.18) - 0.2), np.maximum(np.abs(Z - 2.18) - 0.026, np.abs(x) - 0.55)), box(x, y - 2.38, Z - 2.18, 0.57, 0.03, 0.035)))
    yield rail * 0.9, WOOD
    # the bridge to it, and the wall around the pool
    k = np.abs(np.modf(np.abs(x + 41.2) / 1.5)[0] - 0.5) * 1.5
    br = np.maximum(box(x + 12, y - 0.85, Z - 0.2, 9.7, 0.98, 0.38, 0.02), -np.maximum(np.where(y > 0.85, np.hypot(k, y - 0.85), k) - 0.50, np.abs(x + 12) - 9.4))
    yield br, STONE
    x, y = x0, y0
    yield box(x, y - 0.35, z + 11.2, 40, 0.62, 0.4, 0.02), STONE
    yield box(x, y - 0.05, z - 4.7, 40, 0.24, 2.0, 0.03), QUAY
    d = None
    for i, (a, b_, c, r) in enumerate(CANOPY):
        e = ball(x - a, y - c, z - b_, r, r * 0.80, r) - 0.75 * (rough(x * 1.1 + i, y * 1.1, z * 1.1, 4) - 0.5)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.62, TREE
    yield np.maximum(np.abs(np.modf(np.abs(x + 30) / 3.1)[0] - 0.5) * 3.1 - 0.16, np.maximum(np.abs(z + 11.9) - 0.16, y - 3)), TRUNK
    # umbrellas
    for a, b_, h, r, _, k in UMBRELLAS:
        X, Z2 = x - a, z - b_
        q, t = np.hypot(X, Z2), np.arctan2(Z2, X)
        g = np.cos(t * 8 + k)
        R_ = r * (1 - 0.025 * (1 - np.abs(np.cos(t * 4 + k))))
        dome = np.sqrt(np.clip(1 - (q / R_) ** 2, 0, 1)) * r * 0.50
        shell = np.maximum(np.abs(y - h - dome) - 0.03, q - R_) * 0.55
        band = np.maximum(np.abs(q - R_ + 0.02) - 0.022, np.abs(y - h + 0.10 + 0.03 * np.sin(t * 16)) - 0.13) * 0.8
        yield np.minimum(shell, band), UMB
        yield turned(q, y - h - r * 0.49, [(0, 0.05), (0.05, 0.07), (0.10, 0.03), (0.16, 0.05), (0.22, 0.012)]), GOLD
        yield np.maximum(q - 0.026, np.abs(y - h * 0.5 - 0.2) - h * 0.5), POLE
        yield turned(q, y - 0.28, [(0, 0.20), (0.06, 0.20), (0.10, 0.10), (0.20, 0.06)]), WOOD
    for a, b_, h in CROSSES:
        yield np.minimum(cross(x - a, y - h, z - b_, 1.15), turned(np.hypot(x - a, z - b_), y - h + 0.78, [(0, 0.03), (0.06, 0.07), (0.12, 0.035), (0.20, 0.06), (0.28, 0.025)])), GOLD
        yield np.maximum(np.hypot(x - a, z - b_) - 0.028, np.abs(y - h * 0.5 + 0.2) - h * 0.5 + 0.3), POLE
        # white cloth tied to the staff
        w = np.abs(x - a) - 0.085 - 0.05 * np.clip(h - 0.75 - y, 0, 1)
        yield np.maximum(np.maximum(w, np.abs(z - b_ - 0.05 - 0.02 * np.sin((x - a) * 40)) - 0.02), np.abs(y - h + 1.30) - 0.52) * 0.7, WHITE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B8A48C", "#C8B498", "#FFFFFF", "#F0B848", "#C89A58", "#4E7E3E", "#5A3A28", "#6A4E38", "#F8F4EC")])[m].copy()
    s = m == STONE
    a = np.where(np.abs(n[:, 0]) > 0.6, z, x)
    i = np.floor(y / 0.15 + 0.5 * rough(a * 2, y * 2))
    j = np.floor(a / 0.27 + 0.5 * (i % 2) + chance(i, 1.0))
    edge = np.abs(np.modf(np.abs(a / 0.27 + 0.5 * (i % 2) + chance(i, 1.0) + 90))[0] - 0.5) > 0.43
    base = np.where(s[:, None], base * (0.62 + 0.55 * chance(i, j))[:, None] * np.where(edge, 0.72, 1)[:, None], base)
    base = np.where((s & (y < 0.55))[:, None], base * np.array([0.80, 0.84, 0.74]), base)
    q = m == QUAY
    f, g = np.modf(np.abs(x / 0.9 + 0.5 * (np.floor(z / 0.7) % 2) + 60))[0], np.modf(np.abs(z / 0.7 + 60))[0]
    base = np.where(q[:, None], base * (0.8 + 0.3 * chance(np.floor(x / 0.9 + 0.5 * (np.floor(z / 0.7) % 2)), np.floor(z / 0.7)))[:, None] * np.where((np.minimum(f, 1 - f) < 0.03) | (np.minimum(g, 1 - g) < 0.05), 0.65, 1)[:, None], base)
    carpet = q & (np.abs(z - 5.35) < 0.75) & (n[:, 1] > 0.5)
    e = 0.75 - np.abs(z - 5.35)
    base = np.where(carpet[:, None], np.where(((np.abs(e - 0.1) < 0.03) | (e > 0.2) & (np.abs(np.abs(np.modf(np.abs(x + 20) / 0.7)[0] - 0.5) * 0.7 + np.abs(z - 5.35) - 0.24) < 0.05))[:, None], rgb("#F0C860"), rgb("#A8202E")), base)
    base = np.where((m == TREE)[:, None], base * (0.55 + 0.95 * rough(x * 3, y * 3, z * 3))[:, None], base)
    for a, b_, h, r, c, k in UMBRELLAS:
        X, Z2 = x - a, z - b_
        q, t = np.hypot(X, Z2) / r, np.arctan2(Z2, X)
        on = (m == UMB) & (q < 1.06) & (np.abs(y - h - 0.2) < r)
        w = np.pi / 4
        v = np.modf((t + k + 40 * w) / w)[0] - 0.5
        rib = np.abs(np.abs(v) - 0.5) < 0.030 / np.maximum(q, 0.15)
        px, py = v * w * q, (q - 0.70)
        A, B = np.maximum(np.abs(px), np.abs(py)), np.minimum(np.abs(px), np.abs(py))
        mark = (B < 0.028 + 0.10 * np.clip(A - 0.05, 0, 1)) & (A < 0.155) | (np.abs(np.hypot(px, py) - 0.075) < 0.016)
        curl = np.abs(np.hypot(px, py) - 0.215 - 0.012 * np.cos(np.arctan2(py, px) * 10)) < 0.014
        hem = (np.abs(q - 0.965) < 0.028) & (y > h - 0.02) | (np.abs(q - 0.30) < 0.016)
        fringe = y < h - 0.035
        col = np.where((rib | mark | curl | hem)[:, None], rgb("#F6CC60"), rgb(c) * (0.85 + 0.35 * rough(x * 8, z * 8, 2.0))[:, None])
        col = np.where(fringe[:, None], rgb("#F8D878" if k % 2 == 0 else "#F6F0E0") * np.where(np.modf(np.abs(t + 9) * r * 11)[0] < 0.62, 1.0, 0.62)[:, None], col)
        col = np.where((n[:, 1] < -0.3)[:, None], col * 0.8, col)
        base = np.where(on[:, None], col, base)
    return dict(base=base, metal=(m == GOLD) * 0.9, thin=(m == UMB) * 0.35 + (m == WHITE) * 0.4 + (m == TREE) * 0.3)


sky = fade([(0, "#FFF0D0"), (0.12, "#CFE6EC"), (0.4, "#78B8E4"), (1, "#3A84CC")])
scene = Scene(parts, surface, [((-26, 0, -9), (3.2, 6.3, -3.8)), ((-20, -0.1, -17), (20, 6.3, -6.5)), ((-22, 0, 2.6), (22, 0.35, 6.8)), ((-9.9, 0, 2.0), (9.9, 4.1, 5.7))], sky, sun=(-0.50, 0.62, 0.55), warm="#FFE6B8", bright=1.3, cool="#88A8E0", dim=0.62, water=0.0, deep="#1E5A6A", ripple=0.9, steps=120)


def back(o, d):
    x, y, ok = far_away(d)
    return layer([(mix(rgb("#8CB0B8"), rgb("#A8C8C0"), rough(x * 0.2, y * 0.4)), ok & (y > 0) & (y < 7 + 6 * rough(x * 0.05, 1.0) + 1.0 * rough(x * 0.4, 3.0)))])


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
# ---- light on the water, doves, and drops that sparkle over the pool
glitter = []
pool = np.argwhere((wet > 0.9) & (np.abs(np.arange(shot.wide) - shot.wide / 2)[None] < 200))
for i in range(22):
    b, a = pool[int(chance(i, 7.0) * len(pool))]
    glitter.append(pixels(["xxx"] if i % 3 else ["x"], {"x": "#FFFFFF"}, shot.cell, 0.45, shot.at, (round((a - shot.wide / 2) * shot.cell, 1), round((b - shot.up) * shot.cell, 1)), moves=[move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.12, 0.9), (0.3, 0), (1, 0), phase=i * 0.381 % 1), move("x", 8, -3, 3, -3, phase=i * 0.2 % 1)]))
dove = [["..x.....x..", "...x...x...", "....xxx....", ".....x....."], ["...........", ".xx.....xx.", "...xxxxx...", ".....x....."], ["...........", "....xxx....", "..xxxxxxx..", ".x...x...x."], ["...........", ".xx.....xx.", "...xxxxx...", ".....x....."]]
birds = [l for p, y in ((0, -258), (0.04, -272), (0.55, -246)) for l in frames(dove, {"x": "#FFFFFF"}, shot.cell, 0.8, 0.3, shot.at, (0, y), moves=[move("x", 24, -240, 240, phase=p, ease="line"), move("y", 12, 0, -10, 0, phase=p)])]
shine = []
for i, (a, b_, h) in enumerate(CROSSES):
    x, y = shot.spot(a, h, b_)
    shine.append(pixels(["..x..", "..x..", "xxxxx", "..x..", "..x.."], {"x": "#FFFFFF"}, shot.cell, 0.7, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", 8, (0, 0), (0.08, 0.95), (0.2, 0), (1, 0), phase=i * 0.27)]))
# clouds that drift once round in 24 s
white, there = puffs(200, 40, 3, *(("#4A5A86", "#3E4C76", "#2E3A62") if MOOD == "night" else ("#FFFFFF", "#F2F4F6", "#C8D4E2")), many=2)
sky_ = Sheet([(white, there)], 10)
drift = sky_.cut(sky_.rows(white, there), 2.2, 0.05, shot.at, (0, -302), most=250, lap=0, tile=True, moves=[move("x", 24, 0, 440, ease="line")])
write(__file__, [*drift, *birds, *layers, *glitter, *shine, shot.under("#A89478")], ["#3078C0", "#64A8DC", "#B4DAEA", "#FFF0D0"], [0, 0.30, 0.54, 0.68], L, still=3)
