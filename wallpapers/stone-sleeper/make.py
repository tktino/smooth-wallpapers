"""Writes live.json: a giant of stone and moss sleeps so long that it became a hill: it breathes, blinks once, birds sit on its nose, sheep graze on it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

L = 24
shot = Shot((0.5, 0.78), (0, 2.2, 14), 0, 37, 200, 105)
GROUND, SKIN, MOSS, LEAF, BARK, EYE, FLOWER = range(7)
CX, CY = 0.0, 0.55                                               # the middle of the face


def face(x, y, z):
    """The head lies on its folded arms and looks at us."""
    u, v = x - CX, y - CY
    d = ball(u, v - 0.75, z + 0.35, 1.72, 1.42, 1.30)
    d = melt(d, ball(u, v + 0.02, z - 0.35, 1.45, 0.72, 0.85), 0.35)            # jaw
    brow = np.maximum(np.hypot(v - 1.12 - 0.16 * np.cos(np.abs(u) * 2.6), z - 0.66) - 0.23, np.abs(u) - 1.22)
    d = melt(d, brow, 0.18)
    nose = np.minimum(ball(u, v - 0.52, z - 1.10, 0.30, 0.42, 0.36), ball(np.abs(u) - 0.20, v - 0.36, z - 1.12, 0.19, 0.17, 0.24))
    d = melt(d, nose, 0.14)
    d = melt(d, ball(np.abs(u) - 0.86, v - 0.38, z - 0.70, 0.40, 0.30, 0.34), 0.22)
    hollow = ball(np.abs(u) - 0.60, v - 0.80, z - 1.00, 0.30, 0.17, 0.22)
    d = np.maximum(d, -hollow)
    mouth = np.maximum(np.hypot(v + 0.06 - 0.10 * u * u, z - 1.18) - 0.055, np.abs(u) - 0.66)
    d = np.maximum(d, -mouth)
    d = np.minimum(d, ball(np.abs(u) - 1.78, v - 0.72, z + 0.25, 0.20, 0.42, 0.30))        # ears
    return d


def parts(x, y, z):
    yield (y - 0.14 * (rough(x * 0.7, z * 0.7) - 0.5) - 0.04 * (rough(x * 5, z * 5) - 0.5)) * 0.8, GROUND
    n = rough(x * 1.7, y * 1.7, z * 1.7, 4) - 0.5
    d = face(x, y, z)
    # arms, folded under the chin, fingers of stone; a back like a hill
    arm = np.minimum(stick(x, y, z, (-2.9, 0.35, -0.4), (-0.2, 0.22, 1.05), 0.52, 0.36), stick(x, y, z, (2.9, 0.35, -0.4), (0.7, 0.20, 1.00), 0.52, 0.38))
    fing = np.min([stick(x, y, z, (0.0 + 0.24 * i, 0.36, 1.10), (0.16 + 0.24 * i, 0.10, 1.48), 0.125, 0.10) for i in range(4)] + [stick(x, y, z, (-0.35 - 0.24 * i, 0.36, 1.12), (-0.50 - 0.24 * i, 0.10, 1.46), 0.125, 0.10) for i in range(4)], 0)
    d = np.minimum(d, melt(arm, fing, 0.10))
    back_ = melt(ball(x - 1.9, y - 0.4, z + 2.6, 3.9, 2.75, 1.9), ball(x + 3.2, y - 0.2, z + 2.4, 2.6, 1.9, 1.7), 0.5)
    stone = d + 0.16 * n
    yield stone * 0.62, SKIN
    yield (back_ + 0.35 * n) * 0.62, MOSS
    # hair of grass on the head, brows of moss
    top = np.maximum(ball(x - CX, y - CY - 0.98, z + 0.42, 1.80, 1.34, 1.36), CY + 1.42 + 0.16 * np.sin(x * 5) + 0.22 * np.abs(x) - 0.9 * np.clip(z - 0.2, -9, 0.6) * 0 - y)
    yield (top + 0.20 * n + 0.05 * np.sin(x * 21) * np.sin(z * 19)) * 0.6, MOSS
    e = None
    for a, b in ((-0.62, 0.0), (0.62, 0.0)):
        q = ball(x - CX - a, y - CY - 0.80, z - 0.84, 0.23, 0.135, 0.12)
        e = q if e is None else np.minimum(e, q)
    yield e, EYE
    t = f = None
    for a, b, c, h, r in ((0.55, 2.62, -0.45, 0.75, 0.46), (2.7, 2.95, -2.4, 0.85, 0.62), (-3.3, 1.9, -2.2, 0.8, 0.60), (4.5, 1.9, -2.2, 0.9, 0.70)):
        s = np.maximum(np.hypot(x - a - 0.05 * np.sin(y * 5), z - c) - 0.07, np.abs(y - b - h / 2) - h / 2 - 0.1)
        t = s if t is None else np.minimum(t, s)
        l = np.minimum(ball(x - a, y - b - h - r * 0.45, z - c, r, r * 0.8, r), ball(x - a - r * 0.55, y - b - h - r * 0.2, z - c, r * 0.6, r * 0.5, r * 0.6))
        f = l if f is None else np.minimum(f, l)
    yield t, BARK
    f = np.minimum(f, np.min([ball(x - a, y - 0.12, z - c, r, r * 0.75, r) for a, c, r in ((-2.6, 1.6, 0.34), (2.9, 1.5, 0.40), (3.7, 0.9, 0.5), (-3.8, 1.1, 0.5))], 0))
    yield (f + 0.26 * (rough(x * 5, y * 5, z * 5, 3) - 0.5)) * 0.62, LEAF


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#6AA048", "#A09A94", "#5E9440", "#4E9A48", "#6E5240", "#6E6864", "#FFFFFF"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    q = rough(x * 3, y * 3, z * 3, 4)
    g = (m == GROUND) | (m == MOSS)
    c = mix(rgb("#3E7E38"), rgb("#A0CC54"), rough(x * 3, y * 2, z * 3)) * (0.78 + 0.44 * chance(np.floor(x * 17), np.floor(y * 17), np.floor(z * 11)))[:, None]
    fl = (chance(np.floor(x * 13), np.floor(z * 10), np.floor(y * 9)) < 0.045) & (n[:, 1] > 0.3)
    c = np.where(fl[:, None], np.stack([rgb(k) for k in ("#FFE07A", "#FFFFFF", "#F0A8D0")])[(chance(np.floor(x * 13), 3.0) * 3).astype(int) % 3], c)
    base = np.where(g[:, None], c, base)
    out = (m == MOSS) & (rough(x * 0.9, y * 0.9, z * 0.9 + 3, 4) > 0.60) & (n[:, 1] < 0.8)
    base = np.where(out[:, None], rgb("#928C88") * (0.6 + 0.7 * q)[:, None], base)
    s = m == SKIN
    c = base * (0.58 + 0.80 * q)[:, None]
    lichen = s & (n[:, 1] * 0.75 + (rough(x * 2.2, y * 2.2, z * 2.2) - 0.5) * 2.0 > 0.52)
    c = np.where(lichen[:, None], mix(rgb("#4E7A36"), rgb("#9CC052"), rough(x * 11, y * 11, z * 11)), c)
    base = np.where(s[:, None], c, base)
    e = m == EYE
    lid = e & (np.abs(y - CY - 0.735 - 0.35 * (np.abs(x - CX) - 0.62) ** 2) < 0.022)
    base = np.where(e[:, None], base * (0.8 + 0.4 * q)[:, None], base)
    base = np.where(lid[:, None], rgb("#2A2428"), base)
    l = m == LEAF
    base = np.where(l[:, None], mix(rgb("#2E7A40"), rgb("#9AD65A"), np.clip(0.5 * rough(x * 5, y * 5, z * 5, 2) + 0.5 * chance(np.floor(x * 12), np.floor(y * 12), np.floor(z * 12)), 0, 1)), base)
    b = m == BARK
    base = np.where(b[:, None], base * grain(p, 0.8)[:, None], base)
    return dict(base=base, emit=emit, thin=l * 0.4)


scene = Scene(parts, surface, [((-8.4, -0.3, -4.8), (8.4, 5.0, 2.3)), ((-8.4, -0.3, 2.2), (8.4, 0.35, 8.0))], fade([(0, "#F4C8A8"), (0.3, "#8AB0E0"), (1, "#3A6AB8")]), sun=(-0.50, 0.62, 0.60), warm="#FFE8C4", bright=1.15, cool="#7A96D0", dim=0.70)


def back(o, d):                                                  # hills far away
    x, y, ok = far_away(d)
    out = []
    for k, (t, c) in enumerate(((13, "#5A78B8"), (7.5, "#4E82A0"), (2.0, "#4A8A78"))):
        w = (30, 21, 13)[k]
        line = t + (8, 5, 3)[k] * (rough(x / w + k * 7 + 1, k * 3.0, 0.0, 4) - 0.5) * 2
        out.append((rgb(c) * (0.88 + 0.24 * rough(x * 0.35, y * 0.7 + k))[:, None], ok & (y < line)))
    return layer(out)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
# one eye opens a little, looks, and closes: only once in each round
ex, ey = shot.spot(CX + 0.62, CY + 0.80, 0.95)
OPEN = ["..kkkkkkkk..", ".kyyyyyyyyk.", "kyyyykkyyyyk", "kyyyykkyyyyk", ".kyyykkyyyk.", "..kkkkkkkk.."]
layers.append(pixels(OPEN, {"k": "#2A2428", "y": "#FFD060"}, C * 1.05, 0.42, shot.at, (round(ex, 1), round(ey + 2, 1)), moves=[move("alpha", 24, (0, 0), (0.40, 1), (0.50, 0), (0.505, 0), (1, 0), ease="step")], _glow="fire"))
layers.append(pixels(["..kkkkkkkk..", ".kyyyyyyyyk.", "kyyyyyykkyyk", "kyyyyyykkyyk", ".kyyyyykkyk.", "..kkkkkkkk.."], {"k": "#2A2428", "y": "#FFD060"}, C * 1.05, 0.42, shot.at, (round(ex, 1), round(ey + 2, 1)), moves=[move("alpha", 24, (0, 0), (0.50, 1), (0.57, 0), (1, 0), ease="step")], _glow="fire"))
# breath from the nose, in the time of its sleep
nx, ny = shot.spot(CX, CY + 0.34, 1.30)
puff = ["..xx..", ".xxxx.", "xxxxxx", "xxxxxx", ".xxxx.", "..xx.."]
for s in (-1, 1):
    for q in range(3):
        layers.append(pixels(puff, {"x": "#FFFFFF"}, C, 0.6, shot.at, (round(nx + s * 11, 1), round(ny + 2, 1)), moves=[move("x", 6, (0, 0), (0.02 + 0.06 * q, 0), (0.62 + 0.06 * q, s * (26 + 8 * q)), (1, s * (30 + 8 * q))), move("y", 6, (0, 0), (0.02 + 0.06 * q, 0), (0.62 + 0.06 * q, 14 - 7 * q), (1, 14 - 7 * q)), move("scale", 6, (0, 0.4), (0.62, 1.7), (1, 1.7)), move("alpha", 6, (0, 0), (0.05 + 0.06 * q, 0.5), (0.60 + 0.06 * q, 0), (1, 0))]))
# leaves and seeds in its hair tremble with each breath
ZZZ = ["xxxxx", "...x.", "..x..", ".x...", "xxxxx"]
# sheep on its back and on its arm, and birds on the brow
SHEEP = [["..wwww...", ".wwwwwwkk", "wwwwwwwke", ".wwwwww..", ".k.k.k..."], ["..wwww...", ".wwwwww..", "wwwwwwwkk", ".wwwwwwke", ".k.k.k..."]]
for i, (x, y, z, flip, t) in enumerate(((-2.05, 2.05, -1.2, False, 4), (1.95, 2.92, -1.3, True, 6), (2.62, 0.86, 0.1, True, 8), (-3.35, 0.0, 2.2, False, 6), (2.15, -0.05, 2.7, True, 4))):
    a, b = shot.spot(x, y, z)
    layers += frames([[r[::-1] for r in q] for q in SHEEP] if flip else SHEEP, {"w": "#FFF8EC", "k": "#4A3E44", "e": "#2A2428"}, C * (1.35 if z < 1 else 1.9), t / 2, 0.45, shot.at, (round(a, 1), round(b, 1)), (0.5, 1))
BIRD = [["..bb..", ".bbkby", "bbbbb.", ".bww..", "..k..."], ["......", "..bb..", ".bbkby", "bbww..", "..k..."]]
for i, (x, col) in enumerate(((-0.46, "#4A8AE0"), (-0.16, "#F0803A"))):
    a, b = shot.spot(CX + x * 1.0, CY + 1.46, 0.75)
    layers += frames([[r[::-1] for r in q] for q in BIRD] if i else BIRD, {"b": col, "k": "#2A2428", "y": "#FFD060", "w": "#FFF4E0"}, C * 1.4, (1.5, 2)[i], 0.47, shot.at, (round(a, 1), round(b, 1)), (0.5, 1))
FLY = [["o.o", "oko", "o.o"], [".o.", ".k.", ".o."]]
for i, col in enumerate(("#FFFFFF", "#FFD84A", "#8AC0F8")):
    layers += frames(FLY, {"o": col, "k": "#3A2A28"}, C, 0.4, 0.6, shot.at, (0, 0), moves=along(12, lambda t, i=i: (-110 + 105 * i + 30 * math.cos(6.28319 * (t + i * 0.27)), -40 - 16 * i + 18 * math.sin(6.28319 * 2 * (t + i * 0.27))), 24, turn=False))
from world import clouds
c_, on_ = clouds(216, 34, 5.0, "#FFFFFF", "#E8E4F0", "#B8BCDC", many=3, big=0.4)
cs = Sheet([(c_, on_)], 24)
w = 216 * C
sky_ = [pixels(cs.rows(c_, on_), cs.ink, C, 0.12, shot.at, (round(k * w, 1), -318), moves=[move("x", 24, 0, -w, ease="line")]) for k in (0, 1)]
write(__file__, [*sky_, *layers, shot.under("#4E7E3A")], ["#3A6AB8", "#5A8ACC", "#8AB4E4", "#F4D0B0"], [0, 0.35, 0.55, 0.80], L, still=9.9)
