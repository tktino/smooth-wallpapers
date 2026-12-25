"""Writes live.json: Songkran, the Thai new year: an elephant splashes in the shallow water before temple towers; a silver bowl with jasmine and roses, small towers of sand with paper flags. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.74), (0, 2.6, 13), 0, 42, 215, 120)
SAND, SKIN_, TUSK, CLOTH, GOLD, WHITE, ROOF, BOWL, WATER, PETAL, FLAG, EYE_, LEAF, TRUNK = range(14)
EX, EZ = 0.25, -0.55


def elephant(x, y, z):
    """Seen from the side, it looks to the left; the trunk goes up."""
    u, w = spin(x - EX, z - EZ, 18)
    d = ball(u - 0.42, y - 1.28, w, 1.02, 0.72, 0.62)
    d = melt(d, ball(u + 0.35, y - 1.38, w, 0.62, 0.64, 0.54), 0.2)
    for a, c in ((-0.28, 0.30), (-0.22, -0.30), (0.98, 0.30), (1.04, -0.30)):
        d = melt(d, stick(u, y, w, (a, 0.95, c), (a - 0.02, -0.1, c), 0.25, 0.20), 0.10)
    h = melt(ball(u + 1.02, y - 1.85, w, 0.46, 0.50, 0.42), ball(u + 0.96, y - 2.12, np.abs(w) - 0.17, 0.26, 0.24, 0.22), 0.10)
    d = melt(d, h, 0.14)
    pts = [(-1.34, 1.70, 0), (-1.62, 1.42, 0.02), (-1.88, 1.50, 0.05), (-2.02, 1.82, 0.08), (-1.96, 2.20, 0.10), (-1.80, 2.46, 0.10)]
    t = np.min([stick(u, y, w, p, q, 0.215 - 0.030 * i, 0.185 - 0.030 * i) for i, (p, q) in enumerate(zip(pts, pts[1:]))], 0)
    t = t + 0.008 * np.sin((y + u) * 52)
    d = melt(d, t, 0.10)
    a, b = spin(u + 0.70, np.abs(w) - 0.42, 0)
    ear = np.maximum(np.hypot(a / 0.42, (y - 1.62 - 0.10 * np.sin(a * 6)) / 0.56) - 1, 0 * a - 9) * 0.36
    ear = np.maximum(ear, np.abs(b - 0.10 - 0.32 * np.clip(a + 0.35, 0, 1)) - 0.035)
    d = np.minimum(d, ear)
    d = np.minimum(d, stick(u, y, w, (1.42, 1.45, 0), (1.62, 0.75, 0), 0.05, 0.03))
    tusk = stick(u, y, np.abs(w), (-1.30, 1.46, 0.20), (-1.66, 1.30, 0.26), 0.055, 0.025)
    eye = ball(u + 1.32, y - 1.88, np.abs(w) - 0.335, 0.045, 0.050, 0.045)
    back_ = np.maximum(np.minimum(ball(u - 0.42, y - 1.28, w, 1.055, 0.755, 0.655), ball(u - 0.42, y - 1.28, w, 1.055, 0.755, 0.655)), np.maximum(np.abs(u - 0.42) - 0.48, 1.05 - y))
    wreath = np.min([ball(u + 1.02 + 0.44 * math.cos(q), y - 2.24 + 0.10 * math.cos(q) - 0.04, w - 0.40 * math.sin(q), 0.085) for q in [6.28319 * k / 13 for k in range(13)]], 0)
    return d, tusk, eye, back_, wreath, (u, w)


def chedi(x, y, z, a, c, s, base=0.4):
    """A temple tower like a bell: square steps, rings, the bell, a ringed spire."""
    X, Y, Z = (x - a) / s, (y - base) / s, (z - c) / s
    r = np.hypot(X, Z)
    d = np.min([np.maximum(np.maximum(np.abs(X), np.abs(Z)) - w, np.abs(Y - h) - 0.11) for w, h in ((1.15, 0.10), (1.0, 0.32), (0.86, 0.54))], 0)
    bell = np.maximum(r - np.interp(Y, [0.62, 0.80, 0.95, 1.40, 1.80, 1.98, 2.02, 2.20, 2.21], [0.80, 0.78, 0.60, 0.50, 0.40, 0.18, 0.24, 0.24, 0.16]), np.abs(Y - 1.4) - 0.82)
    spire = np.maximum(r - 0.17 * (3.75 - Y) / 1.55 * (0.80 + 0.20 * np.abs(np.sin(Y * 15))), np.maximum(2.15 - Y, Y - 3.75))
    return np.minimum(np.minimum(d, bell), spire) * s * 0.7


def parts(x, y, z):
    d, tusk, eye, cloth, wreath, _ = elephant(x, y, z)
    yield d * 0.85, SKIN_
    yield tusk, TUSK
    yield eye, EYE_
    yield cloth * 0.8, CLOTH
    yield wreath, PETAL
    shore = 0.10 * np.sin(x * 0.9) + 0.30 * (z - 1.75) + 0.05 * (rough(x * 1.4, z * 1.4) - 0.5)
    far_ = 0.40 * step(-2.6, -3.6, z) - 0.6
    yield np.minimum(y - np.where(z > 0, np.minimum(shore, 0.42), far_), y + 0.62) * 0.8, SAND
    yield np.minimum(chedi(x, y, z, -2.45, -5.2, 1.15, -0.2), chedi(x, y, z, 4.7, -6.0, 0.95, -0.2)), WHITE
    # a hall with a roof in three steps, gold at its edges
    X, Z = x - 2.35, z + 5.0
    hall = np.maximum(box(X, y - 0.65, Z, 1.15, 0.90, 0.8, 0.02), -np.maximum(np.abs(np.modf(np.abs(X * 1.8 + 20.0))[0] - 0.5) / 1.8 - 0.17, np.abs(y - 0.75) - 0.45) * (Z > 0) - 9 * (Z <= 0))
    yield hall, WHITE
    rf = tr = None
    for w, h, t in ((1.62, 1.42, 0.0), (1.25, 1.78, 0.0), (0.88, 2.16, 0.0)):
        k = np.abs(X) - w * np.clip((h + 1.05 - y) / 1.05, 0, 1) ** 1.45
        q = np.maximum(np.maximum(k * 0.62, np.abs(Z) - 1.0 + 0.12 * (1.62 - w)), h - y)
        e = np.maximum(np.abs(k) * 0.62 - 0.035, np.maximum(np.abs(Z - 1.0 + 0.12 * (1.62 - w)) - 0.05, h - 0.05 - y))
        e = np.minimum(e, stick(X, y, Z, (0, h + 0.95, 0.95), (0.10, h + 1.28, 1.05), 0.035, 0.01))
        rf, tr = (q, e) if rf is None else (np.minimum(rf, q), np.minimum(tr, e))
    yield rf * 0.8, ROOF
    yield tr * 0.8, GOLD
    # the silver bowl on a foot, with water, jasmine and rose petals
    rr = np.hypot(x - 0.85, z - 4.75)
    Y = y - 0.40
    b = np.maximum(np.abs(rr - np.interp(Y, [0.0, 0.10, 0.16, 0.24, 0.45, 0.68, 0.76], [0.34, 0.26, 0.16, 0.34, 0.58, 0.66, 0.72])) - 0.03, np.abs(Y - 0.38) - 0.38)
    yield b * 0.6, BOWL
    yield np.maximum(rr - 0.65, np.abs(Y - 0.64) - 0.01), WATER
    yield np.min([ball(x - a, y - b_, z - c, s, s * 0.45, s) for a, b_, c, s in FLOATS], 0) * 0.8, PETAL
    # towers of sand with flags
    q = f = None
    for a, c, s in ((-1.55, 3.0, 0.62), (-2.35, 3.5, 0.45), (-0.75, 3.75, 0.38)):
        g = 0.40
        R_, h = np.hypot(x - a, z - c) / s, (y - g) / s
        v = np.maximum(R_ - np.interp(h, [0, 0.5, 0.52, 0.9, 0.92, 1.5], [1.0, 0.72, 0.60, 0.42, 0.30, 0.02]) - 0.02 * np.sin(np.arctan2(z - c, x - a) * 14), h - 1.5) * s * 0.7
        p = np.min([stick(x, y, z, (a + s * k * 0.36, g + s * (1.30 - 0.55 * abs(k)), c + 0.1), (a + s * k * 0.52, g + s * (2.15 - 0.45 * abs(k)), c + 0.1), 0.012) for k in (-1, 0, 1)], 0)
        q, f = (v, p) if q is None else (np.minimum(q, v), np.minimum(f, p))
    yield q, SAND
    yield f, TRUNK


r = np.random.RandomState(5)
FLOATS = [(0.85 + 0.52 * a * math.cos(b), 1.06, 4.75 + 0.52 * a * math.sin(b), 0.075) for a, b in [(r.rand() ** 0.5, 6.28 * r.rand()) for _ in range(15)]]


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#E8CE98", "#8C8A98", "#FFF6E0", "#C8283E", "#F0B838", "#F6F0E4", "#D8642A", "#D8DEE8", "#6AC8DC", "#FFFFFF", "#F0B838", "#201820", "#3E8A3A", "#A07A50"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    s = m == SKIN_
    fold = rough(x * 5, y * 9, z * 5, 3)
    c = base * (0.74 + 0.5 * fold)[:, None]
    _, _, _, _, _, (u, w) = elephant(x, y, z)
    pink = s & (rough(u * 5 + 3, y * 5, w * 5) > 0.50) & (((u < -0.55) & (np.abs(w) > 0.40)) | (u < -1.4))
    c = np.where(pink[:, None], c * 0.6 + rgb("#D89A98") * 0.4, c)
    wet = s & (y < 0.55 + 0.10 * np.sin(x * 9))
    c = np.where(wet[:, None], c * 0.72, c)
    base = np.where(s[:, None], c, base)
    q = m == CLOTH
    a, b = u - 0.42, y
    edge = q & ((np.abs(np.abs(a) - 0.42) < 0.035) | (np.abs(y - 1.12) < 0.035))
    fr = q & (y < 1.09) & (np.modf(np.abs(a * 14 + 40))[0] < 0.5)
    di = q & (np.abs(np.modf(np.abs(a * 3.6 + 40.5))[0] - 0.5) + np.abs(np.modf(np.abs(y * 3.6 + 0.3))[0] - 0.5) < 0.22) & ~edge
    base = np.where((edge | fr | di)[:, None], rgb("#F8C840"), base)
    r_ = m == ROOF
    tile = np.modf(np.abs(y * 7))[0]
    base = np.where(r_[:, None], base * (0.75 + 0.40 * tile)[:, None], base)
    green = r_ & (np.abs(np.abs(x - 2.35) - 0.9 + 0.7 * (y - 1.5)) < 0.10)
    base = np.where(green[:, None], rgb("#2E8A5A"), base)
    w_ = m == WHITE
    top = w_ & (y > 1.95) & (x < 0)
    base = np.where((top | (w_ & (x > 3.8) & (y > 1.6)))[:, None], rgb("#F0B838"), base)
    sd = m == SAND
    base = np.where(sd[:, None], base * (0.82 + 0.30 * rough(x * 6, y * 6, z * 6))[:, None], base)
    grass = sd & (z < -2.4)
    base = np.where(grass[:, None], mix(rgb("#5AA048"), rgb("#9ACC5A"), rough(x * 4, y, z * 4)), base)
    pt = m == PETAL
    k = chance(np.floor(x * 5.0), np.floor(z * 5.0))
    base = np.where((pt & (z > 2) & (k < 0.45))[:, None], rgb("#F0507A"), np.where((pt & (z < 2) & (chance(np.floor(x * 7), np.floor(z * 5)) < 0.4))[:, None], rgb("#F8B428"), base))
    bo = m == BOWL
    ang = np.arctan2(z - 4.75, x - 0.85)
    orn = bo & (np.abs(y - 0.92) < 0.12) & (np.abs(np.modf(np.abs(ang * 3.2 + 20))[0] - 0.5) + np.abs(y - 0.92) * 3.4 < 0.40)
    base = np.where(orn[:, None], base * 0.70, base)
    return dict(base=base, gloss=np.where((m == BOWL) | (m == GOLD) | (m == WATER), 0.7, np.where(s & (y < 1.0), 0.25, 0.03)), metal=np.where((m == BOWL), 0.55, np.where((m == GOLD) | top, 0.4, 0.0)))


scene = Scene(parts, surface, [((-2.3, -0.65, -1.75), (2.2, 3.0, 0.75)), ((-6.6, -0.65, -7.2), (6.6, 4.5, -3.0)), ((-6.6, -0.65, 0.9), (6.6, 1.5, 9.0)), ((-6.6, -0.65, -3.0), (6.6, 0.0, 0.9))], fade([(0, "#D8ECF8"), (0.35, "#74B8EE"), (1, "#2468C8")]), sun=(-0.46, 0.62, 0.62), warm="#FFF0D0", bright=1.28, cool="#A0C0EC", dim=0.80, water=0.10, deep="#3AA0C8", ripple=1.6)


BANK = -math.degrees(math.atan(2.5 / 20.5))


def back(o, d):
    x, y, ok = far_away(d)
    pics = []
    for k, (t, a, c, w) in enumerate(((6.5, 5, "#8CB4D0", 16.0), (2.0, 4, "#6AA48C", 7.0), (-3.5, 3, "#4A8E50", 3.2))):
        line = t + a * (rough(x / w + 7 * k + 2, k * 2.0, 0.0, 4) - 0.35) * 2
        col = rgb(c) * (0.80 + 0.42 * rough(x * 0.9, y * 0.9 + k))[:, None]
        pics.append((far(col), ok & (y < line) & (y > BANK)))
    return layer(pics)


pic, cover, wet = shot.take(scene, back)
mask = cover > 0.5
pic = tint(pic, wet, "#2A86B8", "#9ADCEC", 0.72)
sheet = Sheet([(pic, mask)], 89)
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the water from the trunk: a fan of drops that rises, falls, and rings where it lands
tx, ty = shot.spot(-1.36, 2.55, -0.05)
for i in range(34):
    ph, t = i * 0.618 % 1, 2
    vx = -52 + 118 * ((i * i * 0.382 + 0.1) % 1)
    up = 44 + 22 * ((i * 0.7) % 1)
    fall = -ty - 8 + 10 * (i % 3)
    keys = [(k / 8, k / 8) for k in range(9)]
    g = (up + fall) + 2 * math.sqrt(up * (up + fall)) + up           # thrown up by `up`, down to the water
    v0 = 2 * math.sqrt(up * g)
    ys = [(a, round(-v0 * a + g * a * a, 1)) for a, _ in keys]
    layers.append(pixels(["xx", "xx"] if i % 3 else ["x", "x"], {"x": ("#FFFFFF", "#D8F4FF", "#9ADCF4")[i % 3]}, C, 0.6, shot.at, (round(tx, 1), round(ty, 1)), moves=[move("y", t, *ys, phase=ph, ease="line"), move("x", t, 0, round(vx, 1), phase=ph, ease="line"), move("alpha", t, (0, 0), (0.03, 1), (0.92, 0.95), (1, 0), phase=ph)]))
RING = ["..xxxxxxxx..", "xx........xx", "..xxxxxxxx.."]
for i, (x, z) in enumerate(((-2.2, 0.2), (-1.5, 0.6), (-0.8, 0.3), (0.2, 0.75), (1.5, 0.3))):
    a, b = shot.spot(x, 0.10, z)
    layers.append(pixels(RING, {"x": "#F4FCFF"}, C, 0.35, shot.at, (round(a, 1), round(b, 1)), moves=[move("scale", 2, 0.5, 2.0, phase=i * 0.38 % 1, ease="line"), move("alpha", 2, (0, 0), (0.15, 0.8), (1, 0), phase=i * 0.38 % 1)]))
for i in range(12):                                              # light on the water
    a, b = shot.spot(-3.0 + 6.0 * ((i * 0.618) % 1), 0.10, -1.8 + 2.6 * ((i * i * 0.382 + 0.1) % 1))
    layers.append(pixels(["xxxx"], {"x": "#FFFFFF"}, C, 0.32, shot.at, (round(a, 1), round(b, 1)), moves=[move("alpha", (3, 4)[i % 2], 0, 0.85, 0, phase=i * 0.38 % 1), move("x", (3, 4)[i % 2], -4, 4, -4, phase=i * 0.38 % 1)]))
# paper flags on the sand towers
for i, (a, c, s) in enumerate(((-1.55, 3.0, 0.62), (-2.35, 3.5, 0.45), (-0.75, 3.75, 0.38))):
    for k in (-1, 0, 1):
        X, Y = shot.spot(a + s * k * 0.52, 0.40 + s * (2.15 - 0.45 * abs(k)), c + 0.1)
        col = ("#E8405A", "#F8C030", "#3A9AE0", "#4AB45A")[(i * 3 + k + 1) % 4]
        layers += frames([["xxxxxxx", "xxxxxx.", "xxxxx..", "xxxxxx.", "xxxxxxx"], ["xxxxxx.", "xxxxxxx", "xxxxxx.", "xxxxx..", "xxxxxxx"]], {"x": col}, C, 0.5, 0.5, shot.at, (round(X, 1), round(Y, 1)), (0, 0), phase=(i + k) * 0.2 % 1)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#2468C8", "#5A9EE0", "#A4D0F2", "#D4EAF8"], [0, 0.32, 0.50, 0.62], L, still=1.3)
