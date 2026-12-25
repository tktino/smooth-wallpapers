"""Writes live.json: Inti Raymi: the winter sun over the giant fitted stones of Sacsayhuamán, a golden cup of chicha, bright woven cloth and llamas in the grass. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.75), (0, 3.0, 13), 0, 38, 215, 118)
ROCK, GRASS_, CLOTH, GOLD, CORN, LEAF, BREW, WOOL, FACE, TASSEL, STONE2 = range(11)
LLAMAS = [(-1.80, 1.35, 28, 1.0, "#F4ECDC"), (-3.05, 0.55, -18, 0.92, "#B8805A"), (3.35, 0.75, -150, 0.95, "#8A5A40")]


def stones(s, y):
    """The giant stones, each cut to fit its neighbours: cells with crooked edges. How far the next joint is, and a number for each stone."""
    a, b = s / 1.05 + 0.12 * np.sin(y * 3.1) , y / 0.78 + 0.10 * np.sin(s * 2.3)
    best, second, who = np.full(s.shape, 9.0, F), np.full(s.shape, 9.0, F), np.zeros(s.shape, F)
    i0, j0 = np.floor(a), np.floor(b)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            u, v = i0 + i, j0 + j
            du, dv = np.abs(a - u - 0.25 - 0.5 * chance(u, v, 1.0)), np.abs(b - v - 0.25 - 0.5 * chance(u, v, 2.0))
            d = (du ** 3 + dv ** 3) ** (1 / 3)
            new = d < best
            second = np.where(new, best, np.minimum(second, d))
            who = np.where(new, chance(u, v, 3.0), who)
            best = np.where(new, d, best)
    return second - best, who


def llama(x, y, z, at):
    u, w, t, s, _ = at
    X, Z = spin((x - u) / s, (z - w) / s, t)
    Y = (y - 0.02) / s
    d = ball(X, Y - 0.95, Z, 0.62, 0.36, 0.34)
    d = melt(d, ball(X + 0.55, Y - 0.98, Z, 0.18, 0.20, 0.17), 0.08)
    d = melt(d, stick(X, Y, Z, (0.45, 1.05, 0), (0.72, 1.78, 0), 0.20, 0.125), 0.10)
    legs = np.min([stick(X, Y, Z, (a, 0.75, b), (a + 0.02, 0.02, b), 0.115, 0.065) for a in (-0.40, 0.38) for b in (-0.17, 0.17)], 0)
    d = melt(d, legs, 0.06)
    d = d + 0.035 * (rough(X * 9, Y * 9, Z * 9, 2) - 0.5)
    f = melt(ball(X - 0.76, Y - 1.86, Z, 0.17, 0.14, 0.12), ball(X - 0.93, Y - 1.82, Z, 0.12, 0.075, 0.075), 0.05)
    f = np.minimum(f, stick(X, Y, np.abs(Z), (0.70, 1.95, 0.07), (0.66, 2.20, 0.09), 0.045, 0.015))
    blanket = np.maximum(np.maximum(ball(X, Y - 0.95, Z, 0.645, 0.385, 0.365), np.abs(X + 0.05) - 0.26), 0.88 - Y)
    tas = np.minimum(ball(X - 0.68, Y - 1.99, np.abs(Z) - 0.13, 0.045), np.maximum(np.hypot(X - 0.60 + 0.0, Z) - 0.17, np.abs(Y - 1.42 - (X - 0.6) * -0.35) - 0.035))
    return d * s * 0.85, f * s, blanket * s, tas * s


def parts(x, y, z):
    yield y - 0.10 * (rough(x * 1.1, z * 1.1) - 0.5), GRASS_
    rock = pat = None
    # three terraces in zigzag, one above the other
    for i, (z0, y0, h) in enumerate(((-1.3, 0.0, 1.55), (-3.3, 1.5, 1.35), (-5.3, 2.8, 1.15))):
        a = np.abs(np.modf(np.abs(x / 4.6 + 20.18 + 0.23 * i))[0] - 0.5) * 2
        face = z - (z0 + 1.15 * a)
        s = x * 1.12
        gap, _ = stones(s + 7 * i, y)
        bulge = 0.10 * np.clip(gap * 2.6, 0, 1) ** 0.5
        d = np.maximum((face - bulge) * 0.80, y - y0 - h - 0.05 * np.sin(s * 2.1 + i) - 0.10 * bulge)
        d = np.maximum(d, y0 - 0.6 - y)
        rock = d if rock is None else np.minimum(rock, d)
    yield rock, ROCK
    w = f = b = t = None
    for q in LLAMAS:
        v = llama(x, y, z, q)
        w, f, b, t = v if w is None else (np.minimum(w, v[0]), np.minimum(f, v[1]), np.minimum(b, v[2]), np.minimum(t, v[3]))
    yield w, WOOL
    yield f, FACE
    yield np.minimum(b, np.maximum(np.maximum(np.abs(x - 0.62) - 1.75 - 0.0 * z, np.abs(z - 4.35) - 0.92), np.abs(y - 0.13 - 0.018 * np.sin(x * 6 + z * 3)) - 0.03) * 0.8), CLOTH
    fr = np.maximum(np.maximum(np.abs(np.abs(x - 0.62) - 1.85) - 0.10, np.abs(z - 4.35) - 0.92), np.maximum(np.abs(y - 0.12) - 0.02, np.abs(np.modf(np.abs(z * 11))[0] - 0.5) / 11 - 0.025))
    yield np.minimum(t, fr), TASSEL
    # a stone table with the golden cup and the golden disc of the sun
    rr = np.hypot(x - 1.30, z - 4.15)
    Y = y - 0.15
    g = np.maximum(np.abs(rr - np.interp(Y, [0, 0.35, 0.80, 1.05], [0.26, 0.27, 0.36, 0.45])) - 0.03, np.abs(Y - 0.52) - 0.52)
    X2, Y2, Z2 = x + 0.05, y - 1.02, z - 3.75 + 0.18 * (y - 1.0)
    R_ = np.hypot(X2, Y2)
    a = np.arctan2(Y2, X2)
    tooth = np.abs(np.modf(np.abs(a / 6.28319 * 16 + 20))[0] - 0.5) * 2
    disc = np.maximum(R_ - 0.50, np.abs(Z2) - 0.05)
    rays = np.maximum(np.maximum(0.45 - R_, R_ - 0.60 - 0.26 * np.clip(1 - tooth * 1.5, 0, 1)), np.abs(Z2) - 0.03) * 0.5
    rim = np.maximum(np.abs(R_ - 0.48) - 0.035, np.abs(Z2) - 0.08)
    knob = np.min([ball(X2 - 0.30 * math.cos(k * 0.7854), Y2 - 0.30 * math.sin(k * 0.7854), Z2 - 0.05, 0.045) for k in range(8)] + [ball(X2, Y2, Z2 - 0.04, 0.14, 0.14, 0.05)], 0)
    d2 = np.minimum(np.minimum(disc, rays), np.minimum(rim, knob))
    yield np.minimum(g * 0.7, np.minimum(d2, box(x + 0.05, y - 0.24, z - 3.8, 0.30, 0.10, 0.18, 0.03))), GOLD
    yield np.maximum(rr - 0.42, np.abs(Y - 0.93) - 0.012), BREW
    # ears of corn
    c = l = None
    for u, w_, t_ in ((-0.72, 4.75, 24), (-0.35, 5.02, 6), (2.02, 4.95, -20)):
        A, B = spin(x - u, z - w_, t_)
        d = np.maximum(np.hypot(B, y - 0.26) - 0.115 * np.sqrt(np.clip(1.05 - np.clip(np.abs(A + 0.05) / 0.42, 0, 2) ** 3, 0, 1)) - 0.015, np.abs(A) - 0.42)
        e = np.min([stick(A, y - 0.24, B, (0.26, 0.0, 0.0), (-0.16 - 0.1 * (k % 2), 0.05, (k - 1) * 0.16), 0.085, 0.012) for k in range(3)] + [stick(A, y - 0.24, B, (0.30, 0, 0), (0.62, 0.02, 0.03), 0.06, 0.03)], 0)
        c, l = (d, e) if c is None else (np.minimum(c, d), np.minimum(l, e))
    yield c * 0.8, CORN
    yield l * 0.9, LEAF


BANDS = [rgb(c) for c in ("#D8283E", "#F8B830", "#2E9A8E", "#F4EAD8", "#7A3AA0", "#F06A28", "#2A5AB8")]


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A8A29A", "#C8B45A", "#D8283E", "#F4BC3A", "#F8D068", "#B8C468", "#F0D8A0", "#F4ECDC", "#F4ECDC", "#E83A5A", "#908A84")])[m].copy()
    r_ = m == ROCK
    i = np.where(z > -2.2 + 0.0 * x, 0, np.where(z > -4.2, 1, 2))
    gap, who = stones(x * 1.12 + 7 * i, y)
    c = mix(rgb("#8E8A88"), rgb("#CCC2AE"), who) * (0.78 + 0.36 * rough(x * 3.5, y * 3.5, z * 3.5))[:, None]
    c = np.where((gap < 0.055)[:, None], c * 0.42, c)
    c = np.where(((rough(x * 5 + 3, y * 5, z * 5) > 0.63))[:, None], c * 0.6 + rgb("#C8B070") * 0.4, c)
    top = r_ & (n[:, 1] > 0.6)
    c = np.where(top[:, None], mix(rgb("#8A9A48"), rgb("#D0BE6A"), rough(x * 4, z * 4)), c)
    base = np.where(r_[:, None], c, base)
    g = m == GRASS_
    c = mix(rgb("#A89A48"), rgb("#E4CC78"), rough(x * 2.0, z * 2.0, 0.0, 4)) * (0.82 + 0.30 * chance(np.floor(x * 22), np.floor(z * 11)))[:, None]
    c = np.where((rough(x * 1.2 + 9, z * 1.2, 0.0, 3) > 0.56)[:, None], c * 0.5 + rgb("#7AA048") * 0.5, c)
    base = np.where(g[:, None], c, base)
    # the woven cloth: stripes with diamonds and steps
    k = m == CLOTH
    flat = k & (z > 3.2)
    s = np.where(flat, (x - 0.62) * 3.4 + 40, (y * 1.0) * 11 + 40)
    t = np.where(flat, z, x + z)
    band, u = np.floor(s).astype(int), np.modf(np.abs(s))[0] - 0.5
    col = np.stack(BANDS)[band % 7]
    dia = (np.abs(u) + np.abs(np.modf(np.abs(t * 5.0))[0] - 0.5) < 0.36) & (band % 2 == 0)
    stepd = (np.abs(u) + 0.2 * np.round(np.abs(np.modf(np.abs(t * 3.4))[0] - 0.5) * 6) / 2 < 0.36) & (band % 2 == 1)
    col = np.where((dia | stepd)[:, None], np.stack(BANDS)[(band + 3) % 7], col)
    base = np.where(k[:, None], col, base)
    w = (m == WOOL) | (m == FACE)
    if w.any():
        d = np.argmin(np.stack([np.hypot(x - q[0], z - q[1]) for q in LLAMAS]), 0)
        base = np.where(w[:, None], np.stack([rgb(q[4]) for q in LLAMAS])[d] * np.where(m == WOOL, 0.76 + 0.42 * rough(x * 12, y * 12, z * 12, 2), 0.95)[:, None], base)
        for q in LLAMAS:                                         # eyes and nose
            X, Z = spin((x - q[0]) / q[3], (z - q[1]) / q[3], q[2])
            Y = (y - 0.02) / q[3]
            e = (m == FACE) & (d == LLAMAS.index(q)) & ((np.hypot(X - 0.82, Y - 1.90) < 0.035) & (np.abs(Z) > 0.06) | (X > 1.005))
            base = np.where(e[:, None], rgb("#201418"), base)
    q = m == CORN
    base = np.where(q[:, None], base * (0.72 + 0.42 * ((np.floor(x * 22) + np.floor(z * 22 + y * 22)) % 2))[:, None], base)
    base = np.where((q & (x > 1))[:, None], base * V(0.55, 0.25, 0.5), base)
    f = m == TASSEL
    base = np.where((f & (np.floor(z * 11) % 2 == 0) & (z > 3.2))[:, None], rgb("#F8C030"), base)
    o = m == GOLD
    orn = o & (x > 0.8) & (np.abs(y - 0.95) < 0.12) & (np.abs(np.modf(np.abs(np.arctan2(z - 4.15, x - 1.30) * 3 + 20))[0] - 0.5) + np.abs(y - 0.95) * 3.5 < 0.42)
    base = np.where(orn[:, None], rgb("#B86A1E"), base)
    return dict(base=base, gloss=np.where(o, 0.75, 0.02), metal=np.where(o, 0.45, 0.0))


scene = Scene(parts, surface, [((-7.0, -0.1, -7.5), (7.0, 4.2, 0.2)), ((-7.0, -0.1, 0.1), (7.0, 2.35, 5.6)), ((-7.0, -0.1, 5.5), (7.0, 0.1, 9.5))], fade([(0, "#FFE6B8"), (0.35, "#8CC4E8"), (1, "#2C74C4")]), sun=(-0.45, 0.48, 0.62), warm="#FFE4B0", bright=1.3, cool="#A0B8EC", dim=0.74)


def back(o, d):
    x, y, ok = far_away(d)
    pics = []
    for k, (b, a, u, v) in enumerate(((7.0, 9, "#9AB0C8", "#C0CCD4"), (2.0, 6, "#8A9A6E", "#C0B878"))):
        t = b + a * (rough(x / 14 + 6 * k + 3, k * 2.0, 0.0, 4) - 0.38) * 2
        pics.append((far(mix(rgb(u), rgb(v), rough(x * 0.5, y * 0.8 + k, 0.0, 4))), ok & (y < t)))
    return layer(pics)


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
C = shot.cell
layers = [] if DAY else [*stars(60, 12, 0.35)]
# ---- the sun behind the walls, with long rays that turn slowly
SUN = (76, -272)
w = 74
y, x = (np.mgrid[0:w * 3, 0:w * 3].astype(F) + 0.5) / 3 - w / 2
q = np.hypot(x, y)
c = mix(rgb("#FFC23A"), rgb("#FFFBE0"), np.clip(1.3 - q / 17, 0, 1).ravel()).reshape(*x.shape, 3)
on = q < 17
pi_ = [(np.clip((c * on[..., None]).reshape(w, 3, w, 3, 3).mean((1, 3)) / np.maximum(on.reshape(w, 3, w, 3).mean((1, 3)), 1e-3)[..., None], 0, 1) ** (1 / 2.2), on.reshape(w, 3, w, 3).mean((1, 3)) > 0.5)]
ss = Sheet(pi_, 12)
kit.OWN.update([*ss.ink.values(), "#FFF2C0", "#FFE49A"])
if DAY:
    layers += halo(shot.at, [(*SUN, 110)], "#FFE8A8", 0.42, every=6, depth=0.1, levels=5)
    n = 14
    for g, (r0, r1, k) in enumerate(((24, 44, 0.0), (22, 34, 0.5))):
        pts = []
        d = ""
        for i in range(n):
            a = 6.28319 * (i + k) / n
            h = 0.075
            P = [(r0 * math.cos(a - h), r0 * math.sin(a - h)), (r1 * math.cos(a), r1 * math.sin(a)), (r0 * math.cos(a + h), r0 * math.sin(a + h))]
            pts.append(P)
        W = 58
        Y, X = np.mgrid[0:W, 0:W].astype(F) + 0.5 - W / 2
        A, R_ = np.arctan2(Y, X), np.hypot(X, Y)
        off = np.abs(np.modf(np.abs(A / 6.28319 * n - k + 40.5))[0] - 0.5) * 6.28319 / n * R_
        o_ = (R_ > r0 * 0.6) & (R_ < r1 * 0.6) & (off < 1.9 * np.clip((r1 * 0.6 - R_) / (r1 * 0.6 - r0 * 0.6), 0, 1) + 0.35)
        layers.append(pixels(["".join("x" if v else "." for v in r) for r in o_], {"x": ("#FFF2C0", "#FFE49A")[g]}, C, 0.1, shot.at, SUN, moves=[move("turn", 24, 0, (24 if g else -24), 0), move("scale", 6, 1, 1.07, 1, phase=g * 0.5)]))
    layers += ss.cut(ss.rows(*pi_[0]), C, 0.1, shot.at, SUN)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# gold flashes, steam of the chicha, banners in the wind on the walls
for i, (x, y, z) in enumerate(((-0.05, 1.50, 3.85), (0.38, 1.10, 3.85), (-0.35, 0.72, 3.9), (1.62, 0.95, 4.4), (1.02, 0.60, 4.4))):
    a, b = shot.spot(x, y, z)
    layers.append(pixels(["..x..", "..x..", "xxxxx", "..x..", "..x.."], {"x": "#FFFFFF"}, C * 0.9, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("scale", (4, 6)[i % 2], (0, 0.2), (0.15, 1.2), (0.3, 0.2), (1, 0.2), phase=i * 0.38 % 1), move("alpha", (4, 6)[i % 2], (0, 0), (0.12, 1), (0.3, 0), (1, 0), phase=i * 0.38 % 1)]))
def banner(k, w=15, h=30):
    rows = []
    for j in range(h):
        s = round(1.6 * math.sin(6.28319 * (j / 16 - k / 4)) * (0.3 + j / h))
        c = "rorygtbp"[(j // 4) % 8] if j < h - 3 else "y"
        rows.append(" " * 0 + "." * (3 + s) + "".join(("w" if (i + j) % 7 == 0 and j % 4 in (1, 2) else c) if not (j >= h - 3 and i % 2) else "." for i in range(w - 6)) + "." * (3 - s))
    return rows
BN = {"r": "#D8283E", "o": "#F07028", "y": "#F8C030", "g": "#3A9A4E", "t": "#3AB0C8", "b": "#2A5AB8", "p": "#7A3AA0", "w": "#FFF4E0"}
for i, (x, y, z) in enumerate(((-2.55, 4.55, -4.0), (0.25, 4.65, -4.1), (3.0, 4.55, -4.0))):
    a, b = shot.spot(x, y, z)
    layers.append(pixels(["x"] * 38, {"x": "#8A6038"}, C, 0.29, shot.at, (round(a - 9, 1), round(b - 2, 1)), (0.5, 0)))
    layers += frames([banner(k) for k in range(4)], BN, C * 0.9, 2, 0.29, shot.at, (round(a + 2, 1), round(b, 1)), (0.5, 0), phase=i * 0.3 % 1)
CONDOR = [["dd.........dd", ".dddd...dddd.", "...ddddddd...", ".....wdd....."], [".............", "ddddd...ddddd", ".d.ddddddd.d.", ".....wdd....."]]
layers += frames(CONDOR, {"d": "#3A3440", "w": "#F4F0E8"}, C, 4, 0.2, shot.at, (-40, -330), moves=[move("x", 24, 0, 60, 0, -60, 0), move("y", 24, 0, -8, -14, -8, 0)]) if DAY else []
for i in range(10):
    ph = i * 0.618 % 1
    layers.append(pixels(["x"] if i % 2 else ["xx"], {"x": "#FFF0B8"}, C, 0.55, shot.at, (0, round(-60 + 220 * ((i * i * 0.382 + 0.1) % 1), 1)), moves=[move("x", 12, -200, 200, phase=ph, ease="line"), move("y", 12, 0, -14, 8, 0, phase=ph), move("alpha", 12, (0, 0), (0.1, 0.8), (0.9, 0.8), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#2C74C4", "#6AAADE", "#B8D8E8", "#FFE6B8"], [0, 0.32, 0.50, 0.62], L, still=2.4)
