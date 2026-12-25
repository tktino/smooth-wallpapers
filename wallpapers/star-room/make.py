"""Writes live.json: a round room on top of a tower with a brass telescope and a model of the planets that turns. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 3.2, 14), 0, 36, 205, 95)
FLOOR, RAIL, BRASS, DARK, WOOD, GLASS, RUG, PAPER, GLOBE, CHEST = range(10)


def aim(x, y, z):
    """The telescope lies along its own axis: up and to the right."""
    x, y, z = x + 0.75, y - 1.78, z + 0.15
    x, z = x * math.cos(0.5) + z * math.sin(0.5), z * math.cos(0.5) - x * math.sin(0.5)
    a, b = spin(x, y, 38)
    return a, np.hypot(b, z)


def parts(x, y, z):
    yield tube(np.hypot(x, z), y + 0.25, 5.4, 0.25), FLOOR
    a = np.arctan2(z, x)
    r = np.hypot(x, z)
    k = np.modf(np.abs(a * 26 / 6.28319 + 40))[0] - 0.5
    post = turned(np.hypot(k * 5.05 * 6.28319 / 26, r - 5.05), y, [(0, 0.13), (0.10, 0.10), (0.30, 0.17), (0.62, 0.07), (0.86, 0.12), (0.95, 0.12)], False)
    yield np.minimum(post, np.maximum(np.abs(r - 5.05) - 0.20, np.abs(y - 1.02) - 0.08)) * 0.9, RAIL
    t, q = aim(x, y, z)
    tel = turned(q, t, [(-1.75, 0.13), (-1.60, 0.13), (-1.58, 0.17), (-1.30, 0.17), (-1.28, 0.21), (-0.40, 0.21), (-0.38, 0.27), (-0.30, 0.27), (-0.28, 0.25), (1.30, 0.31), (1.32, 0.38), (1.62, 0.40), (1.66, 0.36)], False)
    yield tel, BRASS
    yield turned(q, t, [(1.60, 0.33), (1.67, 0.33)], False), GLASS
    legs = np.min([stick(x, y, z, (-0.75, 1.62, -0.15), (-0.75 + 0.95 * math.cos(g), 0.0, -0.15 + 0.95 * math.sin(g)), 0.065, 0.05) for g in (0.5, 2.6, 4.7)], 0)
    yield np.minimum(legs, ball(x + 0.75, y - 1.60, z + 0.15, 0.17)), WOOD
    # the stand of the planets, with a drum of wheels
    R = np.hypot(x - 1.70, z - 1.0)
    yield turned(R, y, [(0, 0.44), (0.07, 0.46), (0.13, 0.30), (0.20, 0.10), (0.55, 0.07), (0.62, 0.14), (0.70, 0.07), (1.05, 0.05), (1.10, 0.10), (1.34, 0.04)], False), BRASS
    g = np.arctan2(z - 1.0, x - 1.70)
    yield np.maximum(R - 0.24 - 0.02 * (np.sin(g * 18) > 0), np.abs(y - 0.88) - 0.03) * 0.8, DARK
    yield ball(x - 1.70, y - 1.55, z - 1.0, 0.24), 10
    # a globe, a chest of charts, a round rug, books
    yield ball(x + 2.55, y - 0.92, z - 0.75, 0.42), GLOBE
    s, h = spin(x + 2.55, y - 0.92, 23)
    ringy = np.hypot(np.hypot(s, h) - 0.50, z - 0.75) - 0.032
    yield np.minimum(np.maximum(ringy, -s - 0.1), turned(np.hypot(x + 2.55, z - 0.75), y, [(0, 0.32), (0.06, 0.32), (0.12, 0.12), (0.42, 0.06)], False)), BRASS
    yield np.maximum(r - 2.9, np.abs(y - 0.012) - 0.02), RUG
    yield box(x - 3.05, y - 0.36, z + 0.6, 0.55, 0.36, 0.42, 0.03), CHEST
    d = np.min([np.maximum(np.hypot(y - 0.78 - 0.05 * (i % 2), z + 0.55 - 0.2 * i) - 0.075, np.abs(x - 3.0 + 0.1 * i) - 0.62) for i in range(3)], 0)
    yield d, PAPER


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6E6A8E", "#9A96B8", "#E0A84A", "#7A5230", "#7A4A30", "#BFE8FF", "#8A3450", "#F4E6C4", "#3A7AB8", "#8A5232", "#FFD75A")])[m].copy()
    emit = np.zeros_like(base)
    r, a = np.hypot(x, z), np.arctan2(z, x)
    f = m == FLOOR
    ring_, seg = np.floor(r / 0.62), np.floor(a * (4 + 2 * np.floor(r / 0.62)) / 3.14159 * 1.5 + 0.5 * (np.floor(r / 0.62) % 2) + 60)
    fr = np.abs(r / 0.62 - ring_ - 0.5) > 0.46
    fa = np.abs(np.modf(a * (4 + 2 * ring_) / 3.14159 * 1.5 + 0.5 * (ring_ % 2) + 60)[0] - 0.5) > 0.47
    top = n[:, 1] > 0.5
    c = base * (0.70 + 0.35 * chance(ring_, seg) + 0.3 * (rough(x * 4, z * 4) - 0.5))[:, None] * np.where(fr | fa, 0.6, 1)[:, None]
    base = np.where((f & top)[:, None], c, np.where((f & ~top)[:, None], base * blocks(p, n, 0.7, 0.3)[:, None], base))
    base = np.where((m == RAIL)[:, None], base * (0.8 + 0.35 * rough(x * 5, y * 5, z * 5))[:, None], base)
    g = m == RUG                                                 # the rug shows the signs of day and night
    k = np.floor(a / 6.28319 * 16 + 0.5)
    ray_ = np.abs(a / 6.28319 * 16 + 0.5 - k - 0.5)
    c = np.where((r > 2.68)[:, None], rgb("#E8B84E"), np.where((r > 2.52)[:, None], rgb("#3A2A6A"), np.where(((r > 1.0) & (r < 2.35) & (ray_ < 0.36 * (2.35 - r) / 1.35))[:, None], rgb("#E8B84E"), np.where((r < 0.92)[:, None], rgb("#E8B84E"), rgb("#4A3A8E")))))
    c = np.where((r < 0.78)[:, None], rgb("#8A3450"), c)
    base = np.where(g[:, None], c * (0.78 + 0.35 * chance(np.floor(x * 22), np.floor(z * 14)))[:, None], base)
    b = m == BRASS
    t, _ = aim(x, y, z)
    base = np.where(b[:, None], base * (0.85 + 0.25 * rough(x * 7, y * 7, z * 7))[:, None], base)
    tube_ = b & (t > -0.24) & (t < 1.24) & (y > 1.4) & (x < 1.0) & (x > -2.6)
    base = np.where(tube_[:, None], rgb("#2E4A86") * (0.85 + 0.25 * rough(x * 7, y * 7, z * 7))[:, None], base)
    st = tube_ & (chance(np.floor(t * 11), np.floor(np.arctan2(z, y) * 9)) < 0.10)
    base = np.where(st[:, None], rgb("#FFE08A"), base)
    w = (m == WOOD) | (m == CHEST)
    base = np.where(w[:, None], base * grain(p, 0.7)[:, None], base)
    band = (m == CHEST) & ((np.abs(np.abs(x - 3.05) - 0.36) < 0.05) | (np.abs(y - 0.5) < 0.02))
    base = np.where(band[:, None], rgb("#D8A040"), base)
    o = m == GLOBE
    land = rough(x * 3.2 + 3, y * 3.2, z * 3.2, 3) > 0.52
    base = np.where(o[:, None], np.where(land[:, None], rgb("#7AAE5A"), base), base)
    s = m == 10
    emit = np.where(s[:, None], mix(rgb("#FFB030"), rgb("#FFF6C8"), np.clip(n[:, 2] * 1.2 - 0.2, 0, 1)) * 1.2, emit)
    emit = np.where((m == GLASS)[:, None], rgb("#8AD0FF") * 0.8, emit)
    base = np.where((m == PAPER)[:, None], base * (0.8 + 0.25 * rough(x * 9, y * 9))[:, None], base)
    return dict(base=base, emit=emit, gloss=b * 1.0 + f * 0.25)


scene = Scene(parts, surface, [((-5.5, -0.5, -5.5), (5.5, 3.5, 5.5))], fade([(0, "#4A4AA0"), (0.3, "#24266E"), (1, "#0C1038")]), sun=(0.40, 0.62, 0.68), warm="#BFD0FF", bright=0.85, cool="#5058B0", dim=0.55, lamps=[((1.70, 1.75, 1.6), "#FFC04A", 2.2), ((-2.8, 1.6, 2.2), "#FFB45A", 0.9)], airy=(10,))
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
layers = [*stars(90, 5, 0.75), *shot.cut(sheet, sheet.rows(pic, mask), 0.4)]
cx, cy = shot.spot(1.70, 1.55, 1.0)
layers += halo(shot.at, [(round(cx, 1), round(cy, 1), 105)], "#FFC04A", 0.36, (0.8, 1, 0.8), 6)
for i, (far, size, c, d, ringed) in enumerate(((34, 5, "#C8A080", 6, 0), (50, 7, "#7AD0E8", 8, 0), (68, 7, "#F07A5A", 12, 0), (92, 11, "#F2C88A", 24, 1))):
    wire = [path(oval(0, 0, far, far * 0.27) + oval(0, 0, far - 1.4, far * 0.27 - 1.4), None, 0.42, shot.at, (round(cx, 1), round(cy, 1)), stroke="#E0A84A", width=0.9, alpha=0.55)]
    w = size + (6 if ringed else 0)
    rows, ink = [], {}
    n_ = 2 * w + 1
    for b in range(n_):
        row = ""
        for a in range(n_):
            u, v = (a - w) / (size / 2 + 0.4), (b - w) / (size / 2 + 0.4)
            q = math.hypot(u, v)
            e = abs(math.hypot(u / 1.9, (v + u * 0.25) / 0.55) - 1) < 0.16
            if ringed and e and (v + u * 0.25 > 0 or q > 1):
                row += "r"
            elif q <= 1:
                l = -0.6 * u - 0.6 * v + 0.5 * math.sqrt(max(0, 1 - q * q))
                row += "a" if l > 0.62 else "b" if l > 0.1 else "c"
            else:
                row += "."
        rows.append(row)
    v = [int(c[j:j + 2], 16) for j in (1, 3, 5)]
    ink = {"a": "#%02X%02X%02X" % tuple(round(x + (255 - x) * 0.45) for x in v), "b": c, "c": "#%02X%02X%02X" % tuple(round(x * 0.55) for x in v), "r": "#F8E4B8"}
    go = lambda t, far=far, i=i: (cx + far * math.cos(6.28319 * (t + i * 0.31)), cy + far * 0.27 * math.sin(6.28319 * (t + i * 0.31)))
    layers += wire + [pixels(rows, {k: q for k, q in ink.items() if any(k in r for r in rows)}, shot.cell * 0.9, 0.5, shot.at, (0, 0), moves=along(d, go, 32, turn=False))]
fall_ = pixels(["xxxxxxxxyyyyww", ".....xxxxyyyww"], {"x": "#8AA0E8", "y": "#C8D8FF", "w": "#FFFFFF"}, 1.6, 0.05, (0.5, 0.0), (0, 0), moves=[move("x", 12, (0, 120), (0.08, -150), (1, -150), phase=0.3), move("y", 12, (0, 250), (0.08, 320), (1, 320), phase=0.3), move("turn", 12, 165.5, 165.5), move("alpha", 12, (0, 0), (0.02, 1), (0.06, 0.8), (0.08, 0), (1, 0), phase=0.3)], _glow="star")
write(__file__, [fall_, *layers, shot.under("#2A2A58" if NIGHT else "#6A7AB0")], ["#080C2C", "#1A1E5E", "#4A3E96", "#8A5AAE"], [0, 0.35, 0.7, 1], L, still=1)
