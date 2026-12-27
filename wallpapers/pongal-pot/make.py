"""Writes live.json: Pongal: the new rice boils over in a painted pot at sunrise, between sugar cane, on a kolam of rice flour. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.79), (0, 3.5, 13), 0, 40, 232, 118)
EARTH, POT, BRICK, FOAM, CANE, BLADE, ROOT, LEAF, NUT, FRUIT, WOOD, COAL, BRASS, BUSH, RICE = range(15)       # decimetres, about
CANES = [(-2.55, -0.6, 0.75, 4.7), (-2.15, -0.9, 0.95, 4.6), (-2.85, -0.2, 0.55, 4.45), (2.55, -0.6, -0.75, 4.7), (2.15, -0.9, -0.95, 4.6), (2.85, -0.2, -0.55, 4.45)]
PY = 0.62


def parts(x, y, z):
    yield y + 0.02 * (rough(x * 2, z * 2) - 0.5), EARTH
    # three bricks, wood and embers between them
    for bx, bz, t in ((-0.95, 0.15, 20), (0.95, 0.15, -20), (0.0, -0.95, 0)):
        u, w = spin(x - bx, z - bz, t)
        yield box(u, y - 0.17, w, 0.30, 0.165, 0.52, 0.03), BRICK
        yield box(u, y - 0.49, w, 0.29, 0.155, 0.50, 0.03), BRICK
    d = None
    for (a, b, c), (e, f, g) in (((-0.7, 0.10, 1.5), (0.2, 0.16, -0.3)), ((0.6, 0.10, 1.6), (-0.15, 0.18, -0.2)), ((0.0, 0.22, 1.7), (0.05, 0.22, -0.2)), ((-0.25, 0.10, 1.75), (-0.3, 0.12, 0.0))):
        v = stick(x, y, z, (a, b, c), (e, f, g), 0.10, 0.08)
        d = v if d is None else np.minimum(d, v)
    yield d - 0.02 * (rough(x * 8, y * 8, z * 8, 2) - 0.5), WOOD
    yield ball(x, y - 0.05, z - 0.4, 0.62, 0.17, 0.62) - 0.10 * (rough(x * 6, y * 6, z * 6, 2) - 0.5), COAL
    # the pot
    r, a = np.hypot(x, z), np.arctan2(z, x)
    yield turned(r, y - PY, [(0, 0.35), (0.08, 0.72), (0.30, 1.12), (0.65, 1.36), (1.0, 1.36), (1.32, 1.12), (1.52, 0.86), (1.64, 0.80), (1.74, 0.90), (1.84, 1.04), (1.90, 1.02)]), POT
    # white foam: it rises and runs down in front
    q = ball(x, y - PY - 1.86, z, 0.98, 0.46, 0.98)
    for t, long, w in ((1.42, 1.05, 0.13), (1.95, 0.55, 0.12), (1.02, 0.75, 0.12), (2.6, 0.75, 0.12), (0.35, 0.50, 0.12), (1.66, 0.75, 0.09), (1.22, 0.55, 0.09)):
        c, s = math.cos(t), math.sin(t)
        pts = [(0.92, 1.98), (1.07, 1.84), (0.93, 1.62), (1.18, 1.30), (1.40, 0.95), (1.40, 0.65)]
        run = max(2, min(len(pts), 2 + round(long * 4)))
        for (r0, y0), (r1, y1) in zip(pts[:run], pts[1:run]):
            q = melt(q, stick(x, y - PY, z, (c * r0, y0, s * r0), (c * r1, y1, s * r1), w, w * 0.92), 0.16)
    yield (q - 0.13 * (rough(x * 5.5, y * 5.5, z * 5.5, 3) - 0.5)) * 0.8, FOAM
    # young turmeric tied round its neck: roots and long leaves
    yield np.hypot(r - 0.86, y - PY - 1.62) - 0.050, BLADE
    for sx, t in ((-1, 0.45), (1, 0.45), (-1, 1.0), (1, 1.0)):
        c, s = math.cos(t) * sx, math.sin(t)
        X, Z = x * c + z * s, z * c - x * s
        d = None
        for k, (lean, long) in enumerate(((0.25, 1.35), (0.75, 1.25), (1.3, 1.05))):
            u, v = X - 0.95, y - PY - 1.62
            t_ = np.clip(u / (long * math.sin(lean) + 0.25), 0, 1)
            arc = long * math.cos(lean) * t_ * 1.5 - 1.05 * t_ * t_
            wide = 0.15 * np.sin(np.clip(t_ * 0.9 + 0.1, 0, 1) * 3.14159)
            e = np.maximum(np.maximum(np.abs(v - arc) * 0.55 - 0.015, np.abs(Z - 0.12 * (k - 1)) - wide), np.maximum(-u, u - long * math.sin(lean) - 0.25))
            d = e if d is None else np.minimum(d, e)
        yield d * 0.6, BLADE
        yield np.minimum(ball(X - 0.98, y - PY - 1.50, Z, 0.13, 0.17, 0.11), ball(X - 1.02, y - PY - 1.36, Z - 0.09, 0.07, 0.12, 0.07)), ROOT
    # sugar cane, leaning together above the pot
    for cx, cz, lean, tall in CANES:
        h = np.clip(y, 0, tall)
        rr = np.hypot(x - cx - lean * h / tall, z - cz)
        ring = np.abs(np.modf(np.abs(h) / 0.48)[0] - 0.5)
        yield np.maximum(rr - 0.105 - 0.022 * np.clip(ring * 12 - 5, 0, 1), y - tall) * 0.9, CANE
        top = (cx + lean, tall, cz)
        d = None
        for k in range(6):
            a = k * 1.05 + cx
            c, s = math.cos(a), math.sin(a) * 0.5
            up = 0.62 - 0.10 * (k % 3)
            m_ = (top[0] + c * 0.45, tall + up, top[2] + s * 0.45)
            e = np.minimum(stick(x, y, z, (top[0], tall - 0.25 - 0.12 * k, top[2]), m_, 0.055, 0.050), stick(x, y, z, m_, (top[0] + c * 1.15, tall + up - 0.42 - 0.1 * (k % 2), top[2] + s * 1.1), 0.050, 0.008))
            d = e if d is None else np.minimum(d, e)
        yield d, BLADE
    # a banana leaf with fruit, coconut, sweet rice
    u, w = x - 0.0, z - 3.0
    yield np.maximum(np.maximum(np.abs(y - 0.05 - 0.05 * np.abs(w) - 0.012 * np.sin(u * 16)) - 0.014, np.abs(w) - 0.62 * np.clip(1.15 - np.abs(u / 2.05) ** 3, 0, 1)), np.abs(u) - 2.05) * 0.7, LEAF
    r = np.hypot(x + 1.15, z - 2.95)
    yield np.minimum(np.maximum(ball(x + 1.45, y - 0.32, z - 2.88, 0.31), -ball(x + 1.45, y - 0.42, z - 3.02, 0.25)), np.maximum(ball(x + 0.86, y - 0.32, z - 3.0, 0.31), -ball(x + 0.86, y - 0.42, z - 3.14, 0.25))), NUT
    d = None
    for k in range(3):                                           # three small bananas, side by side
        l = [(0.88, 0.34, 0.045), (1.02, 0.23, 0.085), (1.22, 0.17, 0.105), (1.46, 0.17, 0.105), (1.66, 0.24, 0.08), (1.80, 0.36, 0.04)]
        for (ax, ay, a), (bx, by, b) in zip(l, l[1:]):
            v = stick(x, y, z, (ax, ay, 2.66 + 0.24 * k + ax * 0.05), (bx, by, 2.66 + 0.24 * k + bx * 0.05), a, b)
            d = v if d is None else np.minimum(d, v)
    yield d, FRUIT
    r = np.hypot(x, z - 3.0)
    yield np.maximum(turned(r, y, [(0.05, 0.20), (0.10, 0.22), (0.20, 0.36), (0.34, 0.44), (0.38, 0.46)]), -turned(r, y - 0.06, [(0.05, 0.16), (0.14, 0.31), (0.28, 0.40), (0.4, 0.42)])), BRASS
    yield (ball(x, y - 0.33, z - 3.0, 0.40, 0.17, 0.40) - 0.05 * (rough(x * 12, y * 12, z * 12, 2) - 0.5)) * 0.8, RICE
    # bushes at the edge of the yard
    s = np.abs(x)
    k = np.clip(np.round((s - 5.4) / 1.9), 0, 4)
    h = 1.0 + 0.7 * chance(k, 4, np.sign(x))
    yield (ball(s - 5.4 - k * 1.9, y - h * 0.7, z + 3.4, 1.35, h, 1.0) + 0.5 * (rough(x * 2.2, y * 2.2, z * 2.2, 3) - 0.5)) * 0.55, BUSH


def kolam(x, z):
    """Lines of rice flour round the hearth: loops that run round dots, in eight folds."""
    r, a = np.hypot(x, z * 1.0), np.arctan2(z, x)
    k = np.cos(a * 8)
    line = (np.abs(r - 2.62 - 0.26 * k) < 0.045) | (np.abs(r - 2.62 + 0.26 * k) < 0.045) | (np.abs(r - 3.55 - 0.34 * np.abs(np.cos(a * 8))) < 0.045) | (np.abs(r - 2.08) < 0.040) | (np.abs(r - 3.30) < 0.032)
    w = 6.28319 / 16
    f = (a - np.round(a / w) * w) * r
    dots = (np.hypot(f, r - 2.62) < 0.07) | (np.hypot(f, r - 4.14) < 0.07)
    lobe = np.hypot(f, r - 3.55) < 0.10
    return line | dots, lobe, r, a


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B87850", "#C8622E", "#A8482E", "#FFFDF4", "#7A2E4E", "#5AA83A", "#F0962A", "#3E9A3E", "#6A4428", "#F8D03A", "#7A5236", "#2A1A18", "#EDB548", "#3E7A38", "#F0B060")])[m].copy()
    emit = np.zeros((len(p), 3), F)
    e = m == EARTH
    base = np.where(e[:, None], base * (0.72 + 0.45 * rough(x * 2.4, z * 2.4) + 0.12 * (chance(np.floor(x * 14), np.floor(z * 14)) - 0.5))[:, None], base)
    white, lobe, r, a = kolam(x, z)
    dust = chance(np.floor(x * 30), np.floor(z * 30)) > 0.10
    base = np.where((e & white & dust)[:, None], rgb("#FFFAF0"), base)
    base = np.where((e & lobe)[:, None], np.where((np.round(a / 6.28319 * 16) % 2 == 0)[:, None], rgb("#E8483A"), rgb("#F8C83A")), base)
    # the painted pot: white lines, dots, a red mark
    q = m == POT
    h = y - PY
    t = np.arctan2(z, x)
    f = np.modf(np.abs(t + 0.098) / 6.28319 * 16)[0] - 0.5
    paint_ = (np.abs(h - 0.42) < 0.028) | (np.abs(h - 1.22) < 0.028) | (np.abs(h - 0.82 - 0.26 * np.cos(f * 6.28319)) < 0.038) | (np.abs(h - 0.82 + 0.26 * np.cos(f * 6.28319)) < 0.038) | (np.hypot(f * 0.53, h - 0.82) < 0.055) | (np.hypot((np.modf(np.abs(t) / 6.28319 * 32)[0] - 0.5) * 0.26, h - 1.33) < 0.035)
    base = np.where(q[:, None], base * (0.85 + 0.25 * rough(x * 3, y * 3, z * 3))[:, None], base)
    base = np.where((q & paint_)[:, None], rgb("#FFF6E4"), base)
    soot = q & (h < 0.45)
    base = np.where(soot[:, None], base * np.clip(0.35 + h * 1.4, 0.3, 1)[:, None], base)
    b = m == BRICK
    base = np.where(b[:, None], base * (0.65 + 0.6 * rough(x * 5, y * 5, z * 5))[:, None], base)
    c = m == CANE
    k = np.modf(np.abs(y) / 0.48)[0]
    base = np.where(c[:, None], np.where(((k < 0.10) | (k > 0.93))[:, None], rgb("#E8D8A8"), base * (0.75 + 0.5 * rough(x * 9, y * 2, z * 9))[:, None]), base)
    g = m == BLADE
    base = np.where(g[:, None], mix(rgb("#3A7A2A"), rgb("#A8D05A"), rough(x * 3, y * 3, z * 3)), base)
    l = m == LEAF
    base = np.where(l[:, None], base * np.where(np.abs(z - 3.0) < 0.035, 1.7, 0.80 + 0.3 * (np.sin(x * 26 + np.abs(z - 3) * 10) > 0))[:, None], base)
    u = m == NUT
    inner = u & (np.minimum(np.hypot(np.hypot(x + 1.45, y - 0.42), z - 3.02), np.hypot(np.hypot(x + 0.86, y - 0.42), z - 3.14)) < 0.262)
    base = np.where(u[:, None], np.where(inner[:, None], rgb("#FFFCF2"), base * (0.6 + 0.8 * chance(np.floor(x * 30), np.floor(y * 9)))[:, None]), base)
    s = m == BUSH
    base = np.where(s[:, None], base * (0.45 + 1.1 * rough(x * 3, y * 3, z * 3))[:, None], base)
    k = m == FRUIT
    base = np.where((k & ((x < 0.93) | (x > 1.74)))[:, None], rgb("#5A3E1E"), np.where((k & ((x < 1.0) | (x > 1.66)))[:, None], rgb("#A8B83A"), base))
    w = m == RICE
    base = np.where(w[:, None], np.where((chance(np.floor(x * 16), np.floor(z * 16)) > 0.86)[:, None], rgb("#8A4A20"), base * (0.8 + 0.4 * rough(x * 14, y * 14, z * 14, 2))[:, None]), base)
    o = m == COAL
    hot = np.clip((rough(x * 7, y * 7, z * 7, 3) - 0.42) * 6, 0, 1)
    emit = np.where(o[:, None], mix(rgb("#5A1408"), rgb("#FFB03A"), hot) * 1.2, emit)
    return dict(base=base, metal=(m == BRASS) * 0.9, gloss=c * 0.4 + np.isin(m, (FRUIT, ROOT)) * 0.4 + (m == FOAM) * 0.3, thin=np.isin(m, (BLADE, LEAF)) * 0.7 + (m == FOAM) * 0.4, emit=emit)


sky = fade([(0, "#FFE29A"), (0.10, "#FFC27A"), (0.28, "#F2A08A"), (0.6, "#9A8AC0"), (1, "#5A72B8")])


def view(o, d):
    x, y, ok = far_away(d)
    sun_ = ok & (np.hypot(x, y - 11.5) < 4.6)
    out_ = [(rgb("#FFFBE0") * 1.9, sun_)]
    hill = 5.2 * (0.6 + 0.6 * rough(x * 0.05, 3.0, times=3))
    out_.append((mix(rgb("#D89A80"), rgb("#C88A88"), rough(x * 0.4, y)), ok & (y < hill) & (y > -40)))
    for px, ph in ((-15.5, 9.5), (-19.5, 7.6), (17.5, 9.0), (22, 7.4), (-33, 8.8), (36, 9.2), (-42, 7.4), (45, 7.8)):
        u, v = x - px, y - ph
        s = np.abs(u)
        frond = np.zeros(len(o), bool)
        for rise, long, drop in ((0.2, 2.4, 0.55), (0.9, 2.9, 0.42), (1.8, 2.4, 0.62), (3.2, 1.5, 1.3)):
            arc = rise * s - drop * s * s
            thick = 0.55 * np.sqrt(np.clip(s / long * (1 - s / long) * 4, 0, 1)) * (0.65 + 0.35 * np.sign(np.sin(s * 11)))
            frond |= (s < long) & (v < arc + 0.12) & (v > arc - thick - 0.05)
        out_.append((rgb("#7A7A5A"), ok & (frond | (np.abs(u - 0.05 * np.sin(v)) < 0.17) & (v < 0) & (v > -14))))
    # rice fields, ripe, in bands to the horizon
    near = np.clip(-y / 14, 0, 1)
    band = np.sin((y - 0.3) * 6 / (0.25 + near * 2.4)) * 0.5 + 0.5
    field = mix(mix(rgb("#E8C060"), rgb("#A8B04A"), band), rgb("#FFD890"), np.exp(-np.abs(y) * 0.5)) * (0.75 + 0.45 * chance(np.floor(x * 3 / (0.3 + near)), np.floor(y * 4)))[:, None]
    out_.append((field, ok & (y < 0.4 + 0.3 * np.sin(x * 0.2))))
    return layer(out_)


scene = Scene(parts, surface, [((-16, -0.05, -5), (16, 0.12, 11)), ((-3.2, 0, -1.6), (3.2, 2.95, 3.8)), ((-4.0, 0, -1.6), (4.0, 6.1, 0.6)), ((-15, 0, -5), (-3.8, 2.6, -2)), ((3.8, 0, -5), (15, 2.6, -2))], sky, sun=(-0.45, 0.55, 0.40), warm="#FFDDA8", bright=1.15, cool="#A8A0E0", dim=0.62, lamps=[((0, 0.55, 1.25), "#FF8A2A", 0.9)])
pic, cover, _ = shot.take(scene, view)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], keep=("#FFFBE0", "#7A2E4E", "#F8D03A", "#E8483A"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
C = shot.cell
u, v = shot.spot(0, 0.12, 1.15)
flames = []
for i, (dx, s) in enumerate(((-26, 0.8), (24, 0.85), (-2, 1.05))):
    flames += burning(shot.at, (u + dx, v + 2), C, s, i * 0.37, 0.5)
# ---- steam that rises, bubbles that swell and burst in the foam
STEAM = ["....xx...", "...xxx...", "..xxx....", "..xx.....", "..xxx....", "...xxx...", "....xxx..", "....xx...", "...xxx...", "..xxx...."]
steam = []
for k in range(5):
    x0, y0 = shot.spot((-0.55, 0.1, 0.6, -0.2, 0.35)[k], PY + 2.35, 0)
    steam.append(pixels(STEAM, {"x": "#FFFDF6"}, C * 1.5 if False else C, 0.45, shot.at, (x0, y0), (0.5, 1), moves=[move("y", 6, 0, -62, phase=k * 0.2, ease="line"), move("alpha", 6, 0, 0.5, 0.3, 0, phase=k * 0.2), move("scale", 6, 0.8, 2, phase=k * 0.2, ease="line"), move("x", 6, 0, 5, -4, 0, phase=k * 0.2)]))
BUB = [".xx.", "xwxx", "xxxo", ".oo."]
for k, (bx, by, bz) in enumerate(((-0.5, 2.18, 0.62), (0.45, 2.16, 0.70), (0.0, 2.06, 0.92), (-0.75, 1.98, 0.5), (0.72, 2.0, 0.5), (0.1, 2.28, 0.4))):
    steam.append(pixels(BUB, {"x": "#FFFDF4", "w": "#FFFFFF", "o": "#D8C8D0"}, C, 0.4, shot.at, shot.spot(bx, PY + by, bz), moves=[move("scale", 3, (0, 0.2), (0.6, 1.3), (0.65, 0.2), (1, 0.2), phase=k * 0.31 % 1), move("alpha", 3, (0, 0), (0.1, 1), (0.6, 1), (0.65, 0), (1, 0), phase=k * 0.31 % 1)]))
eye_ = 3.5 + 0.115 * 13
light = halo(shot.at, [(0, -eye_ * 40 * C, 165)], "#FFF0B8", 0.32, every=12, depth=0.29, levels=4)
write(__file__, [*light, *layers, *flames, *steam, shot.under("#8A5A40", 0.3)], ["#5A72B8", "#9A8AC0", "#F2A08A", "#FFC27A", "#FFE29A"], [0, 0.22, 0.38, 0.50, 0.58], L, still=2)
