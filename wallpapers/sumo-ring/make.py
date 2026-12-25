"""Writes live.json: A clay ring with its ring of straw; above it hangs a shrine roof with four tassels: green, red, white and black. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24

shot = Shot((0.5, 0.79), (0, 3.6, 14), 0, 40, 226, 94)
CLAY, STRAW, ROOFM, GOLDM, WOODM, CROWD, FLOOR, CURT, LINE, BUCKET, SALT = range(11)
ST = Stand(-9.0, 0.35, 8.0, 5.2, board="#5A2A3A", seats="#5A3048")
RY = 3.55                                                        # the lower edge of the roof


def parts(x, y, z):
    q = np.maximum(np.abs(x), np.abs(z + 0.8))
    yield y, FLOOR
    yield np.maximum((np.maximum(np.abs(x), np.abs(z + 0.8)) - 3.55 + 0.42 * np.clip(y, 0, 1)) * 0.9, y - 0.62), CLAY
    r = np.hypot(x, z + 0.8)
    a = np.arctan2(z + 0.8, x)
    out = np.where(np.abs(np.abs(np.modf(np.abs(a / 1.5708 + 40))[0] - 0.5) - 0.5) < 0.085, 0.10, 0)     # four bales stand a little outside
    rope_ = np.hypot(r - 2.35 - out, y - 0.64) - 0.085 - 0.012 * np.sin(a * 90)
    edge = np.hypot(np.maximum(np.abs(x), np.abs(z + 0.8)) - 3.18, y - 0.63) - 0.055
    yield np.minimum(rope_, edge) * 0.8, STRAW
    yield np.maximum(np.minimum(np.abs(z + 0.45), np.abs(z + 1.15)) - 0.05, np.maximum(np.abs(x) - 0.42, np.abs(y - 0.62) - 0.012)), LINE
    # the roof: two slopes that swing out, beams that cross at the ends
    G = 0.80
    x0, y0, z0 = x, y, z
    x, y, z = x / G, RY + (y - RY) / G, (z + 0.8) / G - 0.8
    X, Y, Z = np.abs(x), y - RY, np.abs(z + 0.8)
    top = 1.62 * np.clip(1 - Z / 2.35, 0, 1) ** 1.35
    ro = np.maximum(np.maximum(np.abs(Y - 0.15 - top) - 0.10, Z - 2.45), X - 2.95) * 0.6
    ridge = np.minimum(np.maximum(np.hypot(Y - 1.88, Z) - 0.15, X - 3.0), np.min([np.maximum(np.hypot(x - u, np.maximum(np.abs(Z) - 0.30, 0)) - 0.10, np.abs(Y - 2.02) - 0.09) for u in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0)], 0))
    yield np.minimum(ro, ridge) * G, ROOFM
    cr = np.minimum(stick(X, Y, z + 0.8, (2.98, 1.55, -0.5), (2.98, 2.55, 0.42), 0.055), stick(X, Y, z + 0.8, (2.98, 1.55, 0.5), (2.98, 2.55, -0.42), 0.055))
    yield np.minimum(cr, box(X, Y - 0.02, Z - 2.38, 2.95, 0.07, 0.05)) * G, GOLDM
    yield np.maximum(box(X, Y + 0.02, Z, 2.75, 0.10, 2.2), -box(X, Y + 0.02, Z, 2.55, 0.3, 2.0)) * G, WOODM
    yield np.maximum(np.maximum(np.abs(np.maximum(X / 2.72, Z / 2.18) - 1) * 2.2 - 0.03, np.abs(Y + 0.30) - 0.24 + 0.05 * np.abs(np.sin(x * 3.4 + z * 3.4))), -9) * 0.7 * G, CURT
    x, y, z = x0, y0, z0
    yield ST.dist(x, y, z), CROWD
    b = np.hypot(np.abs(x) - 3.05, z - 2.95)
    yield np.maximum(b - np.interp(y, [0, 0.55], [0.25, 0.30]), np.abs(y - 0.28) - 0.28) * 0.9, BUCKET
    yield np.maximum(ball(np.abs(x) - 3.05, y - 0.52, z - 2.95, 0.25, 0.14, 0.25), -9), SALT


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8A868", "#E8CC88", "#7A5A48", "#E8B848", "#B8804A", "#808080", "#6A4A48", "#5A3A8A", "#FFFFFF", "#B87A48", "#FFFFFF")])[m].copy()
    c = m == CLAY
    base = np.where(c[:, None], base * (0.84 + 0.26 * rough(x * 3, y * 3, z * 3, 4))[:, None], base)
    sw = c & (np.abs(np.hypot(x, z + 0.8) - 2.62) < 0.15) & (y > 0.6)
    base = np.where(sw[:, None], rgb("#E8C088") * (0.9 + 0.12 * chance(np.floor(np.arctan2(z + 0.8, x) * 60)))[:, None], base)
    s = m == STRAW
    base = np.where(s[:, None], base * (0.74 + 0.36 * (np.modf(np.abs(np.arctan2(z + 0.8, x) * 22 + 40))[0] < 0.6))[:, None], base)
    r = m == ROOFM
    layer_ = np.modf(np.abs(z + 0.8) * 3.4)[0]
    base = np.where(r[:, None], base * (0.66 + 0.34 * layer_ + 0.24 * chance(np.floor(x * 12), np.floor(np.abs(z + 0.8) * 3.4)))[:, None], base)
    q = m == CURT
    a, b = np.modf(np.abs(x * 0.9 + 40.5))[0] - 0.5, (y - RY + 0.30) * 0.9
    fl = q & (np.hypot(a, b) < 0.10 + 0.06 * np.abs(np.cos(np.arctan2(b, a) * 2.5)))
    base = np.where(fl[:, None], rgb("#F4ECF8"), base)
    k = m == CROWD
    if k.any():
        base[k] = ST.color(x[k], y[k], z[k], seed=9.0) * 0.72
    w = m == WOODM
    base = np.where(w[:, None], base * grain(p, 0.4)[:, None], base)
    f = m == FLOOR
    base = np.where(f[:, None], np.where((np.modf(np.abs(x * 0.9 + 40))[0] < 0.05)[:, None] | (np.modf(np.abs(z * 0.9 + 40))[0] < 0.05)[:, None], rgb("#4A3038"), rgb("#8A5A50")), base)
    bu = m == BUCKET
    base = np.where((bu & ((np.abs(y - 0.12) < 0.03) | (np.abs(y - 0.44) < 0.03)))[:, None], rgb("#5A3A28"), base)
    return dict(base=base, gloss=np.where(m == GOLDM, 0.5, 0.04))


li = dict(sun=(-0.35, 0.70, 0.62), warm="#FFE8C4", bright=1.0 if DAY else 0.62, cool="#8A6AA0", dim=0.62, lamps=[((0, 4.4, 2.6), "#FFD8A0", 4.6 if not DAY else 2.6)])
pic, cover, _ = shot.take(Scene(parts, surface, [((-12, -0.02, -17.2), (12, 7.7, 5.8))], SKY_, **li))
mask = cover > 0.5
# ---- the four tassels, thick bundles of thread: green-blue, red, white, black
def tassel(a, b, c):
    w, h = 15, 46
    g = []
    for j in range(h):
        s = ""
        half = 2.0 if j < 4 else 5.0 if j < 9 else 3.6 + 2.8 * (j - 9) / (h - 9)
        for i in range(w):
            u = i - 7
            on = abs(u) <= half - (0.8 if j == h - 1 and i % 2 else 0)
            s += "." if not on else "c" if 9 <= j <= 11 else ("b" if (i + (j // 9)) % 3 == 0 or u > half * 0.45 else "a")
        g.append(s)
    return g, {"a": a, "b": b, "c": c}
TS = [("#2A9A7A", "#1A6A5A", "#E8B848"), ("#D8303A", "#982030", "#E8B848"), ("#F8F4EC", "#C8C0C8", "#E8B848"), ("#3A3444", "#1E1A28", "#E8B848")]
sheet = Sheet([(pic, mask)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
wall_ = "#3A2034" if DAY else "#22142A"
layers = []
if True:
    layers += halo(shot.at, [(0, -210, 260)], "#FFC890", 0.20, every=12, depth=0.1, levels=5, alpha=(0.85, 1, 0.85))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
for i, ((u, w), t) in enumerate(zip(((-2.10, -2.5), (2.10, -2.5), (-2.10, 0.9), (2.10, 0.9)), (TS[3], TS[0], TS[2], TS[1]))):
    rows, ink = tassel(*t)
    kit.OWN.update(ink.values())
    a, b = shot.spot(u, RY - 0.05, w)
    k = 14 / (14 - w)
    layers.append(hang(rows, ink, round(C * k, 3), 0.4 + 0.05 * (w > 0), shot.at, (round(a, 1), round(b, 1)), (6, 8)[i % 2], -3, 3, -3, phase=i * 0.23))
SA = [["x"], ["xx"]]                                             # a handful of salt is thrown from both sides
kit.OWN.add("#FFFFFF")
for i in range(18):
    s = -1 if i % 2 else 1
    x0, y0 = shot.spot(-3.3 * s, 1.6, 0.4)
    x1, y1 = shot.spot(-3.3 * s + s * (1.6 + 1.9 * ((i * 0.618) % 1)), 0.66, -0.2 - 1.2 * ((i * 0.382) % 1))
    t0 = 0.10 + (0.5 if s < 0 else 0) + 0.008 * (i % 5)
    up = -30 - 22 * ((i * 0.27) % 1)
    layers.append(pixels(SA[i % 2], {"x": "#FFFFFF"}, C, 0.5, shot.at, (round(x0, 1), round(y0, 1)), moves=[move("x", 12, (0, 0), (t0, 0), (t0 + 0.085, round(x1 - x0, 1)), (1, round(x1 - x0, 1)), ease="line"), move("y", 12, (0, 0), (t0, 0), (t0 + 0.03, up), (t0 + 0.085, round(y1 - y0, 1)), (1, round(y1 - y0, 1))), move("alpha", 12, (0, 0), (t0, 0), (t0 + 0.004, 1), (t0 + 0.085, 1), (t0 + 0.13, 0), (1, 0))]))
layers += rise(shot.at, (0, -120), C, 8, 300, 140, ("#FFE0B0", "#FFD090"), every=12, seed=3)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
kit.OWN.add(wall_)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=1.8)
