"""Writes live.json: Purim: a feathered mask, a noisemaker, a scroll in its silver case, wine and three-cornered cookies on a table. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 24
shot = Shot((0.5, 0.70), (0, 1.35, 6.2), 0, 86, 180, 170)
CLOTH, MASK, PLUME, GEM, PLATE, DOUGH, JAM, WOOD, SILVER, GLASS, WINE, STAND = range(12)
COOKIES = [(-0.40, 1.24, 0.13, 30), (0.00, 1.40, 0.13, 30), (0.40, 1.24, 0.13, 30), (-0.21, 1.02, 0.25, 90), (0.21, 1.02, 0.25, 90), (0.00, 0.84, 0.36, 30), (-0.44, 0.88, 0.16, 90), (0.44, 0.88, 0.16, 90)]
PLUMES = [(0, 1.02), (-15, 0.98), (15, 0.98), (-31, 0.88), (31, 0.88), (-48, 0.74), (48, 0.74), (-66, 0.56), (66, 0.56)]
MY = 0.92


def mask_shape(X, Y):
    """The outline of a half mask, 1.3 wide."""
    s = np.abs(X)
    top_ = 0.20 + 0.14 * np.sin(np.clip(s / 0.66, 0, 1) * 2.7) + 0.16 * np.clip(s - 0.40, 0, 1) * 2
    low = -0.20 - 0.10 * np.sin(np.clip((s - 0.05) / 0.52, 0, 1) * 3.14) + 0.55 * np.clip(s - 0.42, 0, 1) + 0.16 * np.clip(1 - s / 0.10, 0, 1)
    d = np.maximum(np.maximum(Y - top_, low - Y), s + 0.60 * np.abs(Y - 0.20) - 0.74)
    eye = np.hypot((s - 0.29) / 0.165, (Y - 0.02 - 0.18 * (s - 0.29)) / 0.080) - 1
    return d, eye * 0.09


def cookie(x, y, z, turn):
    """A three-cornered cookie: a round of dough with its sides folded up, open in the middle."""
    y, z = spin(y, z, 38)                                       # it leans on the others, open side to the front
    X, Z = spin(x, z, turn)
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    w = 6.28319 / 3
    f = a - np.round(a / w) * w
    q = r * np.cos(np.abs(f) - w / 2 if False else w / 2 - np.abs(f))
    q = (np.maximum(q, 0) ** 3 * 0.75 + (r * 0.62) ** 3 * 0.25) ** (1 / 3)          # soft corners
    edge = q - 0.108
    side = 0.052 + 0.038 * np.exp(-((q - 0.075) / 0.028) ** 2)                      # the folded rim stands up
    body = np.maximum(edge, np.maximum(y - side, -y - 0.030))
    body = np.maximum(body, (edge + np.maximum(np.abs(y - 0.02) - 0.02, 0) * 0.9) * 0.75)
    return body * 0.6, np.maximum(q - 0.052, np.abs(y - 0.050) - 0.022 + 0.10 * q) * 0.7


def parts(x, y, z):
    yield y + 0.004 * np.sin(x * 9 + z * 4), CLOTH
    X, Y = x, y - MY
    Z = z + 0.35 + 0.42 * X * X
    d, eye = mask_shape(X, Y)
    nose = 0.10 * np.exp(-(X / 0.09) ** 2) * np.clip(0.18 - Y, 0, 0.3) * 2
    yield np.maximum(np.maximum(d, -eye), np.abs(Z - nose) - 0.025) * 0.6, MASK
    rim = np.minimum(np.abs(d) - 0.016, np.abs(eye) - 0.010)
    g = np.maximum(rim, np.abs(Z - nose) - 0.038) * 0.6
    g = np.minimum(g, ball(X, (Y - 0.27) * 0.8, Z - 0.05, 0.062))
    yield g, GEM
    e = None
    for i, (a, long) in enumerate(PLUMES):
        U, V_ = spin(X, y - MY - 0.14, -a)
        u = np.clip(V_ / long, 0, 1)
        U = U - math.sin(math.radians(a)) * 0.16 * u * u
        wide = 0.125 * np.sin(np.pi * np.clip(0.10 + 0.84 * u ** 0.8, 0, 1)) ** 0.7
        q = np.maximum(np.maximum(np.abs(U) - wide - 0.010 * np.sin(V_ * 70), np.abs(z + 0.43 + 0.03 * (i % 3) + 0.10 * u * u + 0.3 * U * U) - 0.012), np.maximum(-V_, V_ - long)) * 0.65
        e = q if e is None else np.minimum(e, q)
    yield e, PLUME
    yield np.minimum(stick(x, y, z, (0, 0, -0.55), (0, 0.80, -0.42), 0.028), tube(np.hypot(x, z + 0.55), y - 0.02, 0.20, 0.02, 0.01)), STAND
    # the plate with cookies
    r = np.hypot(x, z - 1.12)
    yield turned(r, y, [(0.0, 0.36), (0.02, 0.44), (0.035, 0.60), (0.05, 0.64), (0.055, 0.62)]), PLATE
    b, j = None, None
    for a, c, h, turn in COOKIES:
        q, w = cookie(x - a, y - h, z - c, turn)
        b, j = (q, w) if b is None else (np.minimum(b, q), np.minimum(j, w))
    yield b, DOUGH
    yield j, JAM
    # the noisemaker on its side: handle, cog and frame
    X, Z = spin(x + 0.88, z - 0.55, 24)
    Yg = y - 0.17
    f = np.minimum(np.minimum(box(X - 0.02, Yg - 0.10, Z, 0.24, 0.018, 0.09, 0.006), box(X - 0.02, Yg + 0.10, Z, 0.24, 0.018, 0.09, 0.006)), box(X - 0.24, Yg, Z, 0.022, 0.12, 0.09, 0.006))
    f = np.minimum(f, box(X - 0.06, Yg + 0.02, Z, 0.16, 0.008, 0.06))
    t = np.arctan2(Z, X + 0.13)
    cog = np.maximum(np.hypot(X + 0.13, Z) - 0.062 - 0.014 * np.sign(np.sin(t * 8)), np.abs(Yg) - 0.05)
    f = np.minimum(f, np.minimum(cog * 0.7, turned(np.hypot(X + 0.13, Z), y + 0.0, [(0.0, 0.02), (0.05, 0.03)])))
    f = np.minimum(f, turned(np.hypot(X + 0.13, Z), Yg, [(0.10, 0.032), (0.16, 0.030), (0.24, 0.052), (0.34, 0.056), (0.44, 0.040), (0.50, 0.050), (0.54, 0.020)]))
    yield f, WOOD
    # the scroll of Esther in a closed silver case
    X, Z = x - 0.86, z - 0.42
    q = np.hypot(X, Z)
    yield turned(q, y, [(0, 0.13), (0.03, 0.14), (0.06, 0.085), (0.10, 0.115), (0.16, 0.125), (0.62, 0.125), (0.68, 0.13), (0.72, 0.09), (0.80, 0.10), (0.86, 0.045), (0.92, 0.055), (0.98, 0.012)]) - 0.006 * np.cos(np.arctan2(Z, X) * 10) * (np.abs(y - 0.39) < 0.2), SILVER
    X, Z = x - 0.62, z - 1.55
    q = np.hypot(X, Z)
    yield np.maximum(turned(q, y, [(0, 0.12), (0.02, 0.12), (0.05, 0.03), (0.14, 0.024), (0.18, 0.05), (0.24, 0.10), (0.32, 0.115), (0.40, 0.105)]), -np.maximum(q - 0.092, 0.34 - y)), SILVER
    yield np.maximum(q - 0.10, np.abs(y - 0.34) - 0.012), WINE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A2A86", "#E83A7A", "#2AB8B0", "#F4C04A", "#F4EEE4", "#E0A050", "#5A1E48", "#C88A48", "#DCE2F0", "#FFFFFF", "#7A1030", "#C89A4A")])[m].copy()
    c = m == CLOTH
    u, v = np.modf(np.abs(x + 9) / 0.36)[0] - 0.5, np.modf(np.abs(z + 9) / 0.36)[0] - 0.5
    star = np.minimum(np.abs(u) + np.abs(v), np.maximum(np.abs(u), np.abs(v)) * 1.42)
    base = np.where((c & (np.abs(star - 0.26) < 0.025))[:, None], rgb("#C890E0"), np.where((c & (star < 0.08))[:, None], rgb("#F4C04A"), base))
    paper = c & (chance(np.floor(x * 22), np.floor(z * 14), 4.0) < 0.022)
    hue = (chance(np.floor(x * 22), np.floor(z * 14), 9.0) * 5).astype(int) % 5
    pal = np.stack([rgb(v) for v in ("#FF5A7A", "#FFD24A", "#4AD0C0", "#6AA8FF", "#FFFFFF")])
    base = np.where(paper[:, None], pal[hue], base)
    q = m == MASK
    X, Y = np.abs(x), y - MY
    d, eye = mask_shape(x, Y)
    diamond = (np.floor((x + Y) / 0.15) + np.floor((x - Y) / 0.15)) % 2 == 0
    col = np.where(diamond[:, None], rgb("#7A2AB8"), rgb("#E83A7A"))
    swirl = (np.abs(np.hypot(X - 0.50, Y - 0.16) - 0.075) < 0.012) | (np.abs(eye - 0.045) < 0.009) | (np.hypot(np.modf(X / 0.15)[0] - 0.5, np.modf(np.abs(Y + 3) / 0.15)[0] - 0.5) < 0.10)
    base = np.where(q[:, None], np.where(swirl[:, None], rgb("#FFD860"), col), base)
    f = m == PLUME
    a = np.degrees(np.arctan2(x, y - MY - 0.14 + 0.12))
    which = np.clip(np.round((a + 72) / 16.5), 0, 8).astype(int)
    tint = np.stack([rgb(v) for v in ("#2AB8B0", "#F4B03A", "#E83A7A", "#2AA8D8", "#FFF4E8", "#F4B03A", "#E83A7A", "#2AB8B0", "#F4B03A")])[which]
    r = np.hypot(x, y - MY - 0.14)
    base = np.where(f[:, None], tint * (0.70 + 0.55 * rough(a * 0.55, r * 26, 3.0, 3))[:, None], base)
    b = m == DOUGH
    base = np.where(b[:, None], mix(rgb("#F0C078"), rgb("#B8702E"), step(0.40, 0.72, rough(x * 7, y * 9, z * 7))) , base)
    kind = np.round((x + 0.44) / 0.21).astype(int) % 3
    base = np.where((m == JAM)[:, None], np.stack([rgb("#3A1E2E"), rgb("#C8283A"), rgb("#E88A2A")])[kind], base)
    r = np.hypot(x, z - 1.12)
    ring = (m == PLATE) & ((np.abs(r - 0.59) < 0.018) | (np.abs(r - 0.49) < 0.007))
    base = np.where(ring[:, None], rgb("#3A6AC8"), base)
    w = m == WOOD
    base = np.where(w[:, None], base * (0.65 + 0.7 * rough(x * 6, y * 20, z * 20, 3))[:, None], base)
    stripe = w & ((np.abs(y - 0.41) < 0.014) | (np.abs(y - 0.53) < 0.014))
    base = np.where(stripe[:, None], rgb("#D83A4A"), base)
    vine = (m == SILVER) & (np.abs(np.sin(np.arctan2(z - 0.42, x - 0.86) * 5 + y * 26)) < 0.25) & (np.abs(y - 0.39) < 0.21) & (z < 1.0)
    base = np.where(vine[:, None], rgb("#E8B848"), base)
    return dict(base=base, metal=(m == GEM) * 0.9 + (m == SILVER) * 0.9 + (m == STAND) * 0.8, gloss=(m == PLATE) * 0.6 + (m == JAM) * 0.9 + q * 0.5 + (m == WINE) * 0.9, thin=f * 0.4)


sky = fade([(0, "#D88A9A"), (0.5, "#8A4A9A"), (1, "#3A2260")])
scene = Scene(parts, surface, [((-5, -0.05, -1.4), (5, 0.03, 4)), ((-1.0, 0, -0.95), (1.0, 2.15, 0.1)), ((-1.35, 0, 0.1), (1.2, 1.05, 1.9))], sky, sun=(-0.45, 0.66, 0.62), warm="#FFE6C8", bright=1.15, cool="#A088E0", dim=0.68, lamps=[((1.6, 1.9, 1.5), "#FF9AC0", 0.9), ((-1.6, 1.8, 1.0), "#7AC8FF", 0.7)])
WALL = "#2E1650"


def back(o, d):
    b = (-1.4 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    glow = np.exp(-(x / 1.5) ** 2 - ((y - 1.1) / 1.1) ** 2)
    fold = 0.5 + 0.5 * np.sin(x * 11 + 0.8 * np.sin(y * 1.3 + x))
    c = mix(rgb("#46207A"), rgb("#C04A9A"), glow * 0.75) * (0.62 + 0.48 * fold)[:, None]
    c = mix(c, np.broadcast_to(rgb(WALL), c.shape), step(1.95, 2.5, y))
    return c, np.ones(len(x), bool)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
H, W = mask.shape
flat = np.array([int(WALL[i:i + 2], 16) / 255 for i in (1, 3, 5)])
k = np.clip((np.arange(H) + 0.5) / 34, 0, 1)[:, None, None]
pic = pic * k + flat * (1 - k)
sheet = Sheet([(pic, mask)], 88, keep=(WALL,))
rows = sheet.rows(pic, mask)
rows[0] = SIGNS[len(sheet.pal) - 1] * W
layers = shot.cut(sheet, rows, 0.4)

# ---- confetti that falls, and lights on gold and silver
bits = []
for i in range(26):
    a, t = float(chance(i, 3.0)), (12, 24, 8)[i % 3]
    bits.append(pixels((["xx", "xx"], ["xxx"], ["x", "x", "x"], [".x", "x."])[i % 4], {"x": ("#FF5A7A", "#FFD24A", "#4AD0C0", "#6AA8FF", "#FFFFFF", "#C88AF0")[i % 6]}, shot.cell, 0.75, shot.at, (round(-125 + 250 * float(chance(i, 6.0)), 1), -270), moves=[move("y", t, 0, 420, phase=i / 26, ease="line"), move("x", 6, -9, 9, -9, phase=a), move("turn", 4, 0, 360, ease="line"), move("alpha", t, (0, 0), (0.12, 1), (0.8, 1), (1, 0), phase=i / 26)]))
shine = []
for i, (a, b, c) in enumerate(((0, MY + 0.29, -0.2), (-0.50, MY + 0.28, -0.3), (0.50, MY + 0.28, -0.3), (0.80, 0.62, 0.55), (0.56, 0.32, 1.64), (0.86, 0.90, 0.45), (-0.29, MY + 0.12, -0.3))):
    x, y = shot.spot(a, b, c)
    shine.append(pixels(["..x..", "..x..", "xxwxx", "..x..", "..x.."], {"x": "#FFE8B0", "w": "#FFFFFF"}, shot.cell, 0.7, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", 6, (0, 0), (0.10, 1), (0.22, 0), (1, 0), phase=i * 0.29 % 1)]))
write(__file__, [path(rect(-2000, -shot.up * shot.cell - 3000, 4000, 3001), WALL, 0.4, shot.at), *layers, *bits, *shine, shot.under("#4A2272")], [WALL, WALL], [0, 1], L, still=3)
