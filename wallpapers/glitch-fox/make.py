"""Writes live.json: a fox sits in square grass on a hill; its tail comes apart into small cubes, and now and then it flickers. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.42, 0.78), (0, 1.9, 12), 0, 62, 215, 110)
FUR, CREAM, DARK, NOSE, EYE_, GRASS, CUBE, STONE = range(8)
TX = [(0.42 + 0.20 * k + 0.012 * k * k, 0.24 + 0.062 * k + 0.014 * k * k, 0.02 - 0.03 * k) for k in range(9)]
r = np.random.RandomState(6)
cubes = Cubes(0.08)
q = []
WARM = ("#FF8A3E", "#FF6A5A", "#FF5A9E", "#C85AE8", "#7A6AFF", "#5AC8FF", "#8CF4FF")
for k in range(95):                                              # the end of the tail: cubes that get smaller and farther apart
    t = (k / 95) ** 0.85
    cx, cy, cz = 1.02 + 0.80 * t + 0.05 * t * t, 0.72 + 1.45 * t ** 1.2, -0.12 - 0.2 * t
    s = 0.085 * (1 - 0.62 * t) * (0.8 + 0.4 * r.rand())
    w = 0.30 * (1 - 0.15 * t) + 0.12 * t
    a, b = r.rand() * 6.28319, r.rand() ** 0.6 * w
    c = WARM[min(6, int(t * 6.4 + r.rand() * 1.0))]
    q.append((cx + b * math.cos(a), cy + b * math.sin(a), cz + 0.25 * (r.rand() - 0.5), s, c, 0.35 + 0.65 * t))
for k in range(0, 95, 24):
    cubes.add(q[k:k + 24])
top = lambda x, z: 0.05 - 0.075 * x * x * 0.8 - 0.10 * np.clip(-z, 0, 9) ** 1.4 - 0.03 * np.clip(z - 1, 0, 9) ** 1.5
G = 0.105


def fox(x, y, z):
    """Sits, seen from the front and a little from the side; the head looks at us."""
    u, w = spin(x, z, 26)
    body = ball(u, y - 0.60, w + 0.10, 0.36, 0.56, 0.40)
    body = melt(body, ball(u, y - 0.92, w - 0.06, 0.27, 0.36, 0.27), 0.12)
    haunch = ball(np.abs(u) - 0.27, y - 0.33, w - 0.02, 0.23, 0.34, 0.38)
    body = melt(body, haunch, 0.05)
    legs = np.minimum(stick(u, y, w, (-0.13, 0.80, 0.20), (-0.135, 0.08, 0.38), 0.105, 0.072), stick(u, y, w, (0.13, 0.80, 0.20), (0.135, 0.08, 0.38), 0.105, 0.072))
    paws = np.minimum(ball(np.abs(u) - 0.137, y - 0.07, w - 0.44, 0.088, 0.070, 0.125), ball(np.abs(u) - 0.30, y - 0.06, w - 0.34, 0.095, 0.065, 0.16))
    a, c = spin(x + 0.02, z - 0.16, 8)
    b = y - 1.42
    skull = ball(a, b, c, 0.335, 0.275, 0.29)
    cheek = ball(np.abs(a) - 0.20, b + 0.085, c - 0.03, 0.175, 0.135, 0.17)
    snout = melt(ball(a, b + 0.095, c - 0.26, 0.105, 0.085, 0.20), ball(a, b + 0.085, c - 0.12, 0.16, 0.12, 0.16), 0.05)
    head = melt(melt(skull, cheek, 0.08), snout, 0.06)
    e, f = spin(np.abs(a) - 0.225, b - 0.31, -16)
    ear = np.maximum(np.maximum(np.abs(e) * 0.88 + f * 0.42 - 0.125, -0.22 - f), np.abs(c + 0.02 + 0.06 * f) - 0.055) * 0.85
    inner = np.maximum(np.maximum(np.abs(e) * 0.88 + f * 0.42 - 0.070, -0.13 - f), np.abs(c - 0.035) - 0.03) * 0.85
    tail = np.min([stick(x, y, z, p, q_, 0.13 + 0.030 * i, 0.16 + 0.030 * i) for i, (p, q_) in enumerate(zip([(0.18, 0.16, -0.30), (0.52, 0.17, -0.30), (0.82, 0.34, -0.24)], [(0.52, 0.17, -0.30), (0.82, 0.34, -0.24), (0.98, 0.60, -0.16)]))], 0)
    return body, np.minimum(legs, paws), head, ear, inner, tail, (u, w), (a, b, c)


def parts(x, y, z):
    near = np.sqrt(x * x + (y - 0.9) ** 2 + z * z) - 1.5
    on = near < 0.3
    fur = np.where(on, 9.0, near + 0.1).astype(F)
    inn, eye, nose = fur.copy(), fur.copy(), fur.copy()
    if on.any():
        X, Y, Z = x[on], y[on], z[on]
        body, legs, head, ear, inner, tail, _, (a, b, c) = fox(X, Y, Z)
        d = np.minimum(np.minimum(melt(body, legs, 0.05), melt(head, ear, 0.03)), tail)
        d = d + 0.012 * np.sin(Y * 34 + 3 * np.sin(X * 11)) * np.sin(X * 29 + Z * 21)
        fur[on] = d * 0.75
        inn[on] = inner
        eye[on] = ball(np.abs(a) - 0.135, b - 0.015, c - 0.262, 0.044, 0.062, 0.030)
        nose[on] = ball(a, b + 0.062, c - 0.452, 0.042, 0.032, 0.030)
    yield fur, FUR
    yield inn, CREAM
    yield eye, EYE_
    yield nose, NOSE
    yield cubes.dist(x, y, z), CUBE
    # square grass: every stalk a post of its own height
    i, j = np.floor(x / G), np.floor(z / G)
    X, Z = (i + 0.5) * G, (j + 0.5) * G
    h = top(X, Z)
    tall = chance(i, j, 1.0)
    clear = np.hypot(X, (Z - 0.1) * 0.75) < 1.02
    h = h + np.where(clear, 0.022, 0.05) * np.floor(tall * 3) + np.where((tall > 0.88) & ~clear, 0.13 + 0.16 * chance(i, j, 2.0), 0)
    side = np.maximum(np.abs(x - X), np.abs(z - Z)) - np.where((tall > 0.88) & ~clear & (y > top(X, Z) + 0.16), G * 0.24, G * 0.49)
    d = np.maximum(y - h, side)
    step_ = np.minimum(G / 2 - np.abs(x - X), G / 2 - np.abs(z - Z)) + 0.012
    yield np.minimum(np.maximum(d, -9), np.maximum(step_, y - top(X, Z) - 0.62)) * 0.8 if False else np.where(y > top(x, z) + 0.62, (y - top(x, z) - 0.55) * 0.8, np.minimum(d, step_)) * 0.9, GRASS


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#F0803A", "#FFE8D0", "#4A2A3E", "#2A1A2E", "#2A1A2E", "#3A8A6A", "#FFFFFF", "#8A8AB0"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    f = m == FUR
    if f.any():
        body, legs, head, ear, inner, tail, (u, w), (a, b, c) = fox(x[f], y[f], z[f])
        Y = y[f]
        col = mix(rgb("#D85A28"), rgb("#FF9A4A"), rough(x[f] * 7, Y * 3.5, z[f] * 7))
        is_head = np.minimum(head, ear) < np.minimum(np.minimum(body, legs), tail)
        cream = rgb("#FFEFDC") * (0.92 + 0.12 * rough(x[f] * 9, Y * 6, z[f] * 9))[:, None]
        face = is_head & (ear > 0.012) & ((b < -0.045 - 0.10 * np.clip(0.16 - np.abs(a), 0, 1) + 0.35 * np.clip(np.abs(a) - 0.20, 0, 1)) & (c > -0.06)) & ~((np.abs(a) < 0.055 - 0.02) & (b > -0.075))
        col = np.where(face[:, None], cream, col)
        brow = is_head & (np.hypot(np.abs(a) - 0.115, (b - 0.125) * 1.6) < 0.045) & (c > 0.1)
        col = np.where(brow[:, None], cream, col)
        tip = is_head & (ear < 0.03) & (b > 0.42)
        col = np.where(tip[:, None], rgb("#4A2A3E"), col)
        bib = ~is_head & (body < legs + 0.03) & (tail > 0.05) & (w > 0.10) & (np.abs(u) < 0.19 - 0.10 * np.clip(0.9 - Y, 0, 1)) & (Y > 0.52)
        col = np.where(bib[:, None], cream, col)
        sock = ~is_head & (legs < body + 0.02) & (Y < 0.36 + 0.05 * np.sin(x[f] * 40)) & (tail > 0.03)
        col = np.where(sock[:, None], rgb("#4A2A3E"), col)
        # it turns into squares toward the tail
        t = np.clip((x[f] - 0.55) / 0.5, 0, 1) * (tail < 0.03)
        k = chance(np.floor(x[f] * 11), np.floor(Y * 11), np.floor(z[f] * 11))
        sq = np.stack([rgb(q_) for q_ in WARM[:4]])[(k * 4).astype(int) % 4]
        col = np.where((k * 0.98 < t * 0.75)[:, None], sq, col)
        base[f] = col
    g = m == GRASS
    i, j = np.floor(x / G), np.floor(z / G)
    X, Z = (i + 0.5) * G, (j + 0.5) * G
    h = np.clip((y - top(X, Z)) / 0.45, 0, 1)
    k = chance(i, j, 3.0)
    lo, hi = (("#3A6AC8", "#7AF0D8") if NIGHT else ("#5AC060", "#C8F08A"))
    c = mix(rgb(lo), rgb(hi), np.clip(0.25 + 0.45 * k + 0.5 * h, 0, 1))
    c = np.where((n[:, 1] < 0.5)[:, None], c * 0.80, c)
    flower = g & (chance(i, j, 1.0) > 0.88) & (y > top(X, Z) + 0.17) & (k < 0.55)
    fc = np.stack([rgb(q_) for q_ in ("#FF9CD0", "#FFE08A", "#8CF4FF", "#FFFFFF")])[(chance(i, j, 5.0) * 4).astype(int) % 4]
    c = np.where((flower & (y > top(X, Z) + 0.24))[:, None], fc, c)
    base = np.where(g[:, None], c, base)
    if NIGHT:
        emit = np.where((flower & (y > top(X, Z) + 0.24))[:, None], fc * 0.75, emit)
    k = m == CUBE
    if k.any():
        col, lit = cubes.paint(p[k])
        base[k] = col
        if NIGHT:
            emit[k] = col * (0.55 + 0.25 * np.clip(n[k, 1], 0, 1) + 0.20 * np.clip(n[k, 2], 0, 1))[:, None] * (lit > 0.45)[:, None] * 1.1
    e = m == EYE_
    a, c_ = spin(x + 0.02, z - 0.16, 8)
    shine = e & (np.hypot(np.abs(a) - 0.135 + 0.015 * np.sign(a), y - 1.42 - 0.040) < 0.017)
    base = np.where(shine[:, None], rgb("#FFFFFF"), base)
    emit = np.where(shine[:, None], V(1, 1, 1) * 1.0, emit)
    return dict(base=base, emit=emit, gloss=np.where(e | (m == NOSE), 0.9, 0.05), thin=f * 0.25)


scene = Scene(parts, surface, [((-4.4, -1.6, -3.0), (4.4, 2.45, 1.3)), ((-4.4, -1.6, 1.2), (4.4, 0.5, 8.5))], fade([(0, "#FF9CC0"), (0.3, "#7A6AD8"), (1, "#1C2068")]), sun=(-0.50, 0.56, 0.66), warm="#FFDCC8" if NIGHT else "#FFF2DA", bright=1.0 if NIGHT else 1.2, cool="#6A62D8", dim=0.66, steps=170, lamps=[((1.7, 1.5, 0.7), "#C87AFF", 0.8)] if NIGHT else [])


def back(o, d):                                                  # square hills, one behind the other
    x, y, ok = far_away(d)
    out = []
    for k, (t, a, b, g) in enumerate(((1.0, "#6A5CC0", "#8A6AD0", 1.5), (-5.0, "#4A48A8", "#5E54B8", 1.9), (-10.0, "#2E4C98", "#3E6CAC", 2.4)) if NIGHT else ((1.0, "#A8CCE8", "#C0DEF0", 1.5), (-5.0, "#8CC8C0", "#A4D8C8", 1.9), (-10.0, "#6AB886", "#8ACC92", 2.4))):
        i = np.floor(x / g)
        X = (i + 0.5) * g
        line = np.floor((t + (5, 5, 4)[k] * np.sin(X * (0.08, 0.10, 0.13)[k] + (1.4, 3.9, 0.7)[k]) + 1.4 * chance(i, k, 1.0)) / g * 2) * g / 2
        j = np.floor((line - y) / g)
        c = mix(rgb(a), rgb(b), chance(i, j, k + 3)) * np.where((line - y) < g * 0.3, 1.25, 1.0)[:, None]
        out.append((c, ok & (y < line)))
    a, b = layer(out)
    return (a if NIGHT else np.maximum(a - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)), b


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
rows = sheet.rows(pic, mask)
layers = [*stars(60, 12, 0.32)] if NIGHT else []
layers += shot.cut(sheet, rows, 0.3)
# the glitch: for an instant slices of the fox stand a little beside it, in blue and pink
fx, fy = shot.spot(-0.05, 1.1, 0.2)
c0, r0 = shot.wide // 2 - 34, shot.up - 116
kit.OWN.update(["#5AF0FF", "#FF5AB8"])
for k, (y0, h, dx, a) in enumerate(((22, 8, 9, 0.300), (44, 6, -11, 0.306), (62, 10, 7, 0.312), (84, 5, -8, 0.302), (30, 5, -7, 0.800), (70, 7, 10, 0.806), (52, 4, 12, 0.803))):
    part = [r_[c0:c0 + 68] for r_ in rows[r0 + y0:r0 + y0 + h]]
    X, Y = (c0 + 34 - shot.wide / 2) * C, (r0 + y0 + h / 2 - shot.up) * C
    keys = [move("alpha", 12, (0, 0), (a, 1), (a + 0.012, 0), (a + 0.022, 1), (a + 0.030, 0), (1, 0), ease="step")]
    layers.append(pixels(["x" * 60], {"x": ("#5AF0FF", "#FF5AB8")[k % 2]}, C, 0.33, shot.at, (round(X + dx * 1.6, 1), round(Y - h * C / 2, 1)), moves=keys))
    layers.append(pixels(part, {q_: v for q_, v in sheet.ink.items() if any(q_ in r_ for r_ in part)}, C, 0.32, shot.at, (round(X + dx, 1), round(Y, 1)), moves=keys))
# cubes break off the tail, sail away over the hills, and new ones follow
INK = ("#FF5A9E", "#C85AE8", "#7A6AFF", "#5AC8FF", "#8CF4FF", "#FFB04A")
kit.OWN.update(INK)
tx, ty = shot.spot(1.72, 1.95, -0.2)
for i in range(16):
    t, ph = (8, 6, 12)[i % 3], i * 0.618 % 1
    n_ = (3, 2, 4)[i % 3]
    layers.append(pixels(["x" * n_] * n_, {"x": INK[i % 6]}, C, 0.4, shot.at, (round(tx - 16 + 26 * ((i * 0.382) % 1), 1), round(ty + 10 - 40 * ((i * 0.7) % 1), 1)), moves=[move("x", t, 0, 14 + 5 * (i % 4), -6, 22, phase=ph), move("y", t, 0, -62 - 12 * (i % 4), phase=ph, ease="line"), move("turn", t, 0, (90, -90)[i % 2], phase=ph, ease="line"), move("scale", t, 1.2, 0.5, phase=ph, ease="line"), move("alpha", t, (0, 0), (0.12, 1), (0.75, 0.85), (1, 0), phase=ph)]))
# it blinks, and its ear twitches a little
for s in (-1, 1):
    a, b = -0.02 + s * 0.135 * math.cos(math.radians(8)) + 0.30 * math.sin(math.radians(8)), 1.435
    x, y = shot.spot(a, b, 0.46)
    layers.append(pixels(["oooooo", "oooooo", "oooooo", "kkkkkk", "oooooo"], {"o": "#F08A44", "k": "#4A2A3E"}, C, 0.31, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", 6, (0, 0), (0.62, 1), (0.655, 0), (1, 0), ease="step")]))
kit.OWN.update(["#F08A44", "#4A2A3E"])
for i in range(8):                                               # square glow-worms
    x, y = shot.spot(-1.6 + 0.46 * i, 0.35 + 0.5 * ((i * 0.618) % 1), 1.0)
    layers.append(pixels(["x"], {"x": "#FFE08A"}, C * 1.2, 0.5, shot.at, (round(x, 1), round(y, 1)), moves=[move("x", 8, 0, 10, -8, 0, phase=i * 0.38 % 1), move("y", 8, 0, -14, 4, 0, phase=i * 0.618 % 1), move("alpha", 4, 0, 1, 0, phase=i * 0.38 % 1)]))
kit.OWN.add("#FFE08A")
ground = ["#141650", "#33349A", "#7A5AC0", "#FF9CC0"] if NIGHT else ["#4A98E4", "#84C0F2", "#B4DAF8", "#DCEEFA"]
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-5:][mask[-5:]], 0))
kit.OWN.add(low)
kit.OWN.update(ground)
write(__file__, [*layers, shot.under(low)], ground, [0, 0.35, 0.58, 0.74], L, still=2)
