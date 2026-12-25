"""Writes live.json: Loy Krathong: a float of banana leaves, orchids and marigolds with a candle and incense, on the river. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L, A, C, W, UP, DOWN = 24, (0.5, 0.70), 5 / 3, 486, 202, 146
STEM, LEAF, ORCHID, GOLD, WAX, STICK, EMBER = range(7)          # decimetres


def parts(x, y, z):
    r, a = np.hypot(x, z), np.arctan2(z, x)
    yield tube(r, y - 0.18, 1.32, 0.30, 0.05), STEM
    # banana leaf folded to points, three rows that overlap
    for k, (many, R, base, up, out_) in enumerate(((20, 1.38, 0.02, 0.46, 0.44), (20, 1.32, 0.18, 0.50, 0.30), (18, 1.20, 0.36, 0.46, 0.16))):
        w = 6.28319 / many
        for s in (0, 1):
            b = a + k * w * 0.5 + s * w * 0.5
            b = (b - np.round(b / w) * w) * r
            t = np.clip((y - base) / up, 0, 1)
            lean = r - R - out_ * t ** 1.3 - s * 0.03
            half = 0.25 * (1 - t) ** 0.8 + 0.004
            yield np.maximum(np.maximum(np.abs(b) - half, np.abs(lean + np.abs(b) * 0.35) - 0.028), np.maximum(base - 0.12 - y, y - base - up)) * 0.55, LEAF
    # a ring of marigolds, orchids inside it
    w = 6.28319 / 17
    b = (a - np.round(a / w) * w) * r
    q = np.sqrt((r - 1.0) ** 2 + ((y - 0.84) * 1.15) ** 2 + b ** 2)
    f = np.arctan2(b, r - 0.98)
    yield (q - 0.195 - 0.018 * np.cos(f * 9) * np.cos((y - 0.84) * 40)) * 0.75, GOLD
    for many, R, h, size, off in ((9, 0.70, 1.10, 0.33, 0.2), (5, 0.34, 1.42, 0.30, 0.7)):
        w = 6.28319 / many
        b = a + off
        b = (b - np.round(b / w) * w) * np.maximum(r, 0.05)
        u, v = r - R, y - h
        u, v = u * 0.6 - v * 0.8, v * 0.6 + u * 0.8               # they look outwards and up
        t, s = np.arctan2(b, u), np.hypot(b, u)
        petal = size * (0.52 + 0.48 * np.abs(np.cos(t * 2.5)))
        yield np.maximum(s - petal, np.abs(v - 0.35 * s * s / size) - 0.03) * 0.55, ORCHID
        yield ball(u, v - 0.05, b, 0.06), GOLD
    yield turned(r, y, [(0.8, 0.12), (1.0, 0.115), (2.15, 0.105), (2.2, 0.06)]), WAX
    for i, (dx, dz) in enumerate(((-0.26, -0.18), (0.30, -0.14), (0.05, -0.32))):
        yield stick(x, y, z, (dx, 0.7, dz), (dx * 1.7, 2.75 + 0.12 * i, dz * 1.5), 0.022), STICK
        yield ball(x - dx * 1.7, y - 2.77 - 0.12 * i, z - dz * 1.5, 0.035), EMBER


def surface(p, n, m):
    x, y, z = p.T
    r, a = np.hypot(x, z), np.arctan2(z, x)
    base = np.stack([rgb(c) for c in ("#C9CF9A", "#3F8A3A", "#B04AC0", "#F5A21C", "#F6E6C0", "#8A3A4A", "#FF7A3A")])[m].copy()
    g = rough(a * 12, y * 3, r * 3)
    vein = np.abs(np.modf(np.abs(a * 46 + y * 3))[0] - 0.5)
    base = np.where((m == LEAF)[:, None], mix(rgb("#1C6A34"), rgb("#8ADC52"), np.clip((y - 0.05) * 0.9 + (g - 0.5) * 0.7, 0, 1)) * (0.82 + 0.36 * vein)[:, None], base)
    ringed = np.abs(np.modf(y * 9)[0] - 0.5)
    base = np.where((m == STEM)[:, None], base * (0.8 + 0.4 * ringed)[:, None], base)
    d = np.where(r > 0.5, 0.70, 0.34)
    s = np.hypot(r - d, y - np.where(r > 0.5, 1.10, 1.42))
    base = np.where((m == ORCHID)[:, None], mix(rgb("#F6E4F8"), rgb("#A8329A"), np.clip(s * 4.2 - 0.05, 0, 1)) * (0.85 + 0.3 * g)[:, None], base)
    base = np.where((m == GOLD)[:, None], mix(rgb("#E07A10"), rgb("#FFD23A"), np.clip((y - 0.70) * 3 + g - 0.4, 0, 1)), base)
    top = np.clip((y - 1.4) / 0.8, 0, 1) * (m == WAX)
    base = base + rgb("#FFB45A") * (top ** 2 * 0.9)[:, None]
    emit = np.where((m == EMBER)[:, None], rgb("#FF8A3A") * 1.4, 0)
    return dict(base=base, emit=emit, gloss=(m == LEAF) * 0.35, thin=np.isin(m, (LEAF, ORCHID, WAX)) * 0.7)


night = fade([(0, "#8A5A80"), (0.08, "#5A4686"), (0.25, "#2A2C66"), (1, "#0E1238")])


def bank(o, d):
    """The far bank: trees, temple roofs with their thin spires, small lights at the water."""
    with np.errstate(divide="ignore", invalid="ignore"):
        x, y = d[:, 0] / -d[:, 2] * 100, d[:, 1] / -d[:, 2] * 100
    c, a = np.zeros((len(o), 3), F), np.zeros(len(o), F)
    ok = d[:, 2] < 0
    for k, (h, tone) in enumerate(((5.0, "#33305F"), (3.0, "#1E1E46"))):
        on = ok & (y > 0) & (y < h * (0.55 + 0.9 * rough(x * 0.10 + k * 9, k * 5.0, times=4)))
        c[on], a[on] = (rgb(tone) * (0.8 + 0.5 * rough(x * 0.8, y * 0.8)[:, None]))[on], 1
        if k == 0:
            for X, s in ((-34, 1.0), (-19, 1.25), (20, 1.1), (36, 0.9)):       # halls with steep roofs in tiers
                f, e = np.abs(x - X) / s, y / s
                for w, lo, hi in ((6.5, 2.2, 5.2), (5.0, 3.6, 6.8), (3.4, 5.0, 8.6)):
                    q = (e - lo) / (hi - lo)
                    roof = ok & (q >= 0) & (q < 1) & (f < w * (1 - q) ** 1.35 + 0.12)
                    edge = roof & (f > w * (1 - q) ** 1.35 - 0.38)
                    c[roof], a[roof] = (rgb("#8A3A2E") * (0.75 + 0.35 * np.sin(e * 14))[:, None])[roof], 1
                    c[edge] = rgb("#F2B850")
                body = ok & (f < 4.6) & (e > 0) & (e < 2.4)
                c[body], a[body] = rgb("#D9A05A") * 0.8, 1
                door = body & (np.abs(np.modf(f / 1.5)[0] - 0.5) < 0.24) & (e < 1.8)
                c[door] = rgb("#FFD98A") * 1.1
            for X, s in ((-4.6, 1.02), (5.2, 0.74)):                             # bell shaped chedis
                f, e = np.abs(x - X) / s, y / s
                line = np.interp(e, [0, 0.6, 0.61, 1.4, 1.41, 2.1, 2.6, 4.0, 4.6, 5.2, 5.21, 5.8, 5.81, 7.5, 10.5], [4.4, 4.4, 3.8, 3.8, 3.2, 3.2, 2.7, 2.4, 1.6, 0.9, 1.2, 1.2, 0.7, 0.35, 0.03])
                on = ok & (e > 0) & (e < 10.5) & (f < line)
                tone = mix(rgb("#FFD678"), rgb("#7A4420"), ((x - X) / s / np.maximum(line, 0.05)) * 0.5 + 0.5) * (0.85 + 0.2 * (np.sin(e * 9) > 0))[:, None]
                c[on], a[on] = tone[on], 1
    lamp = ok & (np.abs(y - 0.55) < 0.24) & (np.abs(np.modf(np.abs(x) / 2.3)[0] - 0.5) < 0.09)
    c[lamp], a[lamp] = rgb("#FFC060") * 1.2, 1
    return c, a


scene = Scene(parts, surface, [((-2.0, -0.2, -2.0), (2.0, 3.15, 2.0))], night, sun=(-0.4, 0.6, 0.7), warm="#D8C8FF", bright=0.36, cool="#7070C8", dim=0.5, lamps=[((0.0, 2.6, 0.3), "#FFA648", 1.9), ((0.3, 1.9, 3.0), "#FFC080", 1.5)], water=0.0, deep="#141C4C", ripple=0.7)
K = 54
pic, cover, wet = scene.picture(W, UP + DOWN, (0, 2.8, 13), (0, 0.55, 0), K, (0.5, UP / (UP + DOWN)), back=bank)
sheet = Sheet([(pic, cover > 0.5)], keep=("#FFE9A8", "#C050B8", "#F5A21C", "#FFD98A"))
SHARE = (0.5, UP / (UP + DOWN))
low = np.where((wet > 0.5).any(1))[0].min()
code = sheet.rows(pic, cover > 0.5)
blank = "." * W
layers = sheet.cut(code[:low + 1] + [blank] * (len(code) - low - 1), C, 0.3, A, (0, 0), SHARE)
cuts = [low, low + 8, low + 20, low + 38, low + 62, low + 96, len(code)]
layers += [path(rect(-2000, (low - UP) * C + 2, 4000, 2000), "#1A1E50", 0.2, A)]
for i, (a, b) in enumerate(zip(cuts, cuts[1:])):
    far = 0.5 + 0.35 * i
    layers += sheet.cut([blank] * (a - 1) + code[a - 1:b] + [blank] * (len(code) - b), C, 0.25, A, (0, 0), SHARE, moves=[move("x", (6, 4, 8, 6, 12, 8)[i], -far, far, -far, phase=i * 0.37 % 1)])
spot = lambda x, y, z: (x * 13 / (13 - z) * K * C, -((y - 2.8) * 13 / (13 - z) + 2.25) * K * C)
# ---- smaller floats that drift by, far away, each with its light on the water
SMALL = ["......f......", ".....fyf.....", ".....fyf.....", "......w......", "..g.o.w.o.g..", ".gGoPowoPoGg.", "gGgGgGgGgGgGg", ".dgGgGgGgGgd.", "..ddddddddd..", ".....r.r.....", "....r.y.r....", ".....r.r.....", "......r......"]
INK = {"f": "#FF9A32", "y": "#FFF0B4", "w": "#F6E6C0", "g": "#3F8A3A", "G": "#7AB84A", "o": "#F5A21C", "P": "#C050B8", "d": "#1C3A3A", "r": "#C98A5A"}
for i, (z, way, start, cell) in enumerate(((-24, 1, 0.12, 5 / 3), (-15, -1, 0.55, 5 / 3), (-9, 1, 0.8, 2.5), (-5.5, -1, 0.3, 2.5), (-30, -1, 0.75, 5 / 3))):
    v = spot(0, 0, z)[1]
    layers.append(pixels(SMALL, INK, cell, 0.32, (0.5, 0.70), (0, v), (0.5, 0.68), moves=[move("x", 24, -440 * way, 440 * way, phase=start, ease="line"), move("y", 4, -0.8, 0.8, -0.8, phase=i * 0.3 % 1)]))
# ---- the float itself covers what drifts behind it
_, near, _ = Scene(parts, surface, scene.boxes, night).picture(W, UP + DOWN, (0, 2.8, 13), (0, 0.55, 0), K, SHARE, sharp=2)
layers += sheet.cut(sheet.rows(pic, (near > 0.5) & (wet < 0.6)), C, 0.4, A, (0, 0), SHARE)
u, v = spot(0, 2.2, 0)
layers += [*halo(A, [(u, v - 12, 150)]), *burning(A, (u, v + 4), C, 1.0)]
# ---- paper lanterns rise; they stay clear of the clock
LANTERN = ["...aaaaa...", "..abbbbba..", ".abbcccbba.", ".abbcccbba.", ".abccccc ba.".replace(" ", ""), ".abccdccba.", ".abccdccba.", "..bcdddcb..", "..bcdddcb..", "...ceeec...", "....eee...."]
for i, (x, p, s) in enumerate(((-128, 0.0, 1.5), (112, 0.3, 1.5), (-60, 0.55, 1.0), (150, 0.8, 1.0), (40, 0.12, 1.0))):
    layers.append(pixels(LANTERN, {"a": "#C8682A", "b": "#EE9440", "c": "#FFC060", "d": "#FFE9A4", "e": "#A84A20"}, s, 0.2, (0.5, 0.62), (x, 0), moves=[move("y", 24, -40, -225, phase=p, ease="line"), move("x", 12, -7, 7, -7, phase=p), move("alpha", 24, (0, 0), (0.12, 1), (0.82, 1), (1, 0), phase=p, ease="line")]))
write(__file__, [*stars(110, 8, 0.5), *layers, path(rect(-2000, DOWN * C - 2, 4000, 900), "#141A44", 0.3, A)], ["#0B0F30", "#1A1D50", "#3A3474", "#7A5488"], [0, 0.26, 0.42, 0.54], L, still=3)
