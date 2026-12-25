"""Writes live.json: A colorful bunch of riders rolls through fields of lavender and sunflowers; wheels turn, legs go round. Run it after changing anything here, then tools/build.py."""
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
def drift(seed=4, y=-300):
    clo, cm = puffs(300, 84, seed, "#FFFFFF", "#E8F2FA", "#B8D0E8", many=3)
    cs = Sheet([(clo, cm)], 14)
    kit.OWN.update(cs.ink.values())
    return [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), 2.5, 0.08, shot.at, (0, y))]
def figure(joints, x, y, z):
    """Arms, legs and trunk as sticks: joints = [(from, to, thick, thinner, material)]; gives (distance, material) pairs."""
    d = {}
    for a, b, r0, r1, m in joints:
        q = stick(x, y, z, a, b, r0, r1)
        d[m] = q if m not in d else melt(d[m], q, 0.03)
    return d

shot = Shot((0.5, 0.76), (0, 3.0, 14), 0, 40, 210, 106, wide=400)
ROAD, FIELD_, SUNF, TREEM, WALLM, ROOFM, POSTM = range(7)


def parts(x, y, z):
    yield y - 0.02 * (np.abs(z - 1.2) < 2.1), ROAD
    k = np.modf(np.abs(z * 0.75 + 40))[0]
    lav = 0.42 * np.sqrt(np.clip(1 - ((k - 0.5) * 2.4) ** 2, 0, 1)) * (z < -1.8)
    yield np.maximum((y - lav - 0.10 * rough(x * 5, z * 5, 0.0, 2)) * 0.6, z + 1.7), FIELD_


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A6C78", "#8A6AD0", "#F8C030", "#3E7E3E", "#E8D8B8", "#C8683E", "#FFFFFF")])[m].copy()
    r = m == ROAD
    if r.any():
        X, Z = x[r], z[r]
        d = np.abs(Z - 1.2)
        g = mix(rgb("#5A9A40"), rgb("#A8C85A"), np.clip(rough(X * 3, Z * 5, 0.0, 3) * 1.6 - 0.3, 0, 1)) * (0.8 + 0.3 * chance(np.floor(X * 16), np.floor(Z * 9)))[:, None]
        fl = (chance(np.floor(X * 9), np.floor(Z * 6), 3.0) < 0.05)
        g = np.where(fl[:, None], np.stack([rgb("#FFFFFF"), rgb("#F05A5A"), rgb("#F8D040")])[(chance(np.floor(X * 9), np.floor(Z * 6), 7.0) * 2.99).astype(int)], g)
        t = rgb("#74767F") * (0.90 + 0.16 * rough(X * 8, Z * 8, 0.0, 3))[:, None]
        base[r] = np.where((d < 2.1)[:, None], np.where((np.abs(d - 1.95) < 0.05)[:, None], rgb("#F4F4F0"), t), g)
    f = m == FIELD_
    c = mix(rgb("#5A4AA0"), rgb("#B89AF0"), np.clip(rough(x * 7, y * 9, z * 7, 2) * 1.7 - 0.35, 0, 1))
    base = np.where(f[:, None], np.where((y < 0.12)[:, None], rgb("#7A9A4A"), c), base)
    return dict(base=base, gloss=np.full(len(x), 0.03))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#6A9A5A", "#A8C878") if DAY else ("#22305A", "#34487A")
    e, f = ("#8AB0B8", "#B0CCC8") if DAY else ("#343E78", "#48548E")
    t1 = 1.0 + 9 * (rough(x / 15 + 3, 2.0, 0.0, 4) - 0.36) * 2
    t2 = 6.0 + 13 * (rough(x / 24 + 9, 5.0, 0.0, 3) - 0.36) * 2
    low = y < -1.6 + 0.9 * np.sin(x * 0.16)
    st = np.modf(np.abs(x * 0.22 + y * 0.9 + 60))[0]
    fl = mix(rgb("#F0B830"), rgb("#D89A20"), (st > 0.5) * 1.0) if DAY else mix(rgb("#4A4A5E"), rgb("#3A3E58"), (st > 0.5) * 1.0)
    return layer([(far(mix(rgb(e), rgb(f), rough(x * 0.3, y * 0.3, 0.0, 3))), ok & (y < t2)), (far(mix(rgb(a), rgb(b), rough(x * 0.7, y * 0.7, 0.0, 4))), ok & (y < t1)), (far(fl), ok & low)])


pic, cover, _ = shot.take(Scene(parts, surface, [((-13, -0.05, -14), (13, 0.7, 6.8))], SKY_, **LIGHT), back)
mask = cover > 0.5
# ---- a rider in three thirds of a turn of the pedals (the legs are alike, so half a turn is enough); wheels apart
JERSEY, SHORTS, SKIN_, HELM, FRAME, SHOE, BLACK_ = range(7)
RIDERS = [("#F0484A", "#FFFFFF", "#F8D040", "#E8B48C"), ("#2A7AD8", "#F8D040", "#FFFFFF", "#8A5A3E"), ("#F8C020", "#2A3A6A", "#2A3A6A", "#F0C8A0"), ("#28A070", "#FFFFFF", "#F0705A", "#C88A62"), ("#F078A8", "#4A2A7A", "#FFFFFF", "#D8A070"), ("#F08030", "#2A6A9A", "#F8F0E0", "#6A4230")]
WH, WX_ = 0.40, 0.62                                             # the wheels: how large, how far from the middle


def rider(c, k):
    t = math.pi * k / 3
    hip, sh, hand = (-0.26, 1.12), (0.30, 1.42), (0.62, 1.03)
    def leg(ph, s):
        f = (0.02 + 0.19 * math.cos(-ph), 0.42 + 0.19 * math.sin(-ph))
        v = np.subtract(f, hip)
        l = np.linalg.norm(v)
        h = math.sqrt(max(0.005, 0.40 ** 2 - (l / 2) ** 2))
        m = np.add(hip, v / 2) + np.array((-v[1], v[0])) / l * h
        return [((*hip, s), (*m, s), 0.105, 0.075, SKIN_), ((*hip, s), tuple(np.array((*hip, s)) * 0.45 + np.array((*m, s)) * 0.55), 0.118, 0.100, SHORTS), ((*m, s), (*f, s), 0.072, 0.045, SKIN_), ((f[0] - 0.05, f[1] - 0.03, s), (f[0] + 0.13, f[1] - 0.04, s), 0.055, 0.040, SHOE)]
    J = [*leg(t, 0.09), *leg(t + math.pi, -0.09),
         ((*hip, 0), (*sh, 0), 0.155, 0.160, JERSEY), ((*hip, 0), (hip[0] + 0.05, hip[1] - 0.02, 0), 0.15, 0.13, SHORTS)]
    for s in (-0.17, 0.17):
        e = (0.44, 1.14)
        J += [((sh[0], sh[1] - 0.02, s), (*e, s * 1.15), 0.075, 0.062, JERSEY), ((*e, s * 1.15), (*hand, s * 0.9), 0.050, 0.042, SKIN_), ((*hand, s * 0.9), (hand[0] + 0.05, hand[1] + 0.02, s * 0.9), 0.05, 0.05, BLACK_)]
    W_ = WH
    F_ = [((-WX_, W_, 0), (0.02, 0.42, 0)), ((-WX_, W_, 0), (-0.20, 0.92, 0)), ((0.02, 0.42, 0), (-0.22, 1.00, 0)), ((-0.20, 0.90, 0), (0.44, 0.92, 0)), ((0.02, 0.42, 0), (0.46, 0.84, 0)), ((0.44, 0.96, 0), (WX_, W_, 0)), ((0.44, 0.96, 0), (0.60, 1.00, 0))]
    J += [(a, b, 0.030, 0.026, FRAME) for a, b in F_]
    J += [((-0.34, 1.02, 0), (-0.08, 1.02, 0), 0.045, 0.03, BLACK_), ((0.60, 1.0, -0.17), (0.60, 1.0, 0.17), 0.028, 0.028, BLACK_), ((0.62, 1.0, 0.17), (0.66, 0.86, 0.17), 0.028, 0.028, BLACK_)]
    def q(x, y, z):
        for m, d in figure(J, x, y, z).items():
            if m == SKIN_:
                d = np.minimum(d, ball(x - 0.47, y - 1.55, z, 0.115, 0.135, 0.105))
            yield d, m
        X, Y = spin(x - 0.45, y - 1.62, 14)
        yield np.maximum(ball(X, Y, z, 0.195, 0.135, 0.135), -Y - 0.02), HELM
        yield np.maximum(np.abs(np.hypot(x - 0.02, y - 0.42) - 0.10) - 0.018, np.abs(z - 0.03) - 0.012), BLACK_
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(v) for v in (c[0], "#22222E", c[3], c[2], c[1], "#F4F4F4", "#1A1A22")])[m].copy()
        j = m == JERSEY
        u = (x - hip[0]) * 0.88 + (y - hip[1]) * 0.47
        base = np.where((j & (np.abs(u - 0.34) < 0.075))[:, None], rgb(c[1]), base)
        h = (m == HELM) & (np.abs(np.modf(np.abs(z * 11 + 20.5))[0] - 0.5) < 0.18) & (y > 1.62)
        base = np.where(h[:, None], rgb("#2A2A34"), base)
        g = (m == SKIN_) & (np.hypot(x - 0.565, y - 1.565) < 0.05)
        base = np.where(g[:, None], rgb("#1A1A2A"), base)
        return dict(base=base, gloss=np.where((m == HELM) | (m == FRAME), 0.4, 0.05))
    return Scene(q, f, [((-0.85, 0.2, -0.32), (0.92, 1.82, 0.32))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.15})


rs = Shot(shot.at, (0, 1.0, 14), 0, 46, 88, 2, wide=92)
PICS = {}
for i, c in enumerate(RIDERS):
    for k in range(3):
        a, b, _ = rs.take(rider(c, k), None, 4)
        PICS[i, k] = (a, b > 0.5)
def wheel():
    r = WH * 46
    w = 2 * round(r) + 4
    yy, xx = (np.mgrid[0:w * 4, 0:w * 4].astype(F) + 0.5) / 4 - w / 2
    q, a = np.hypot(xx, yy), np.arctan2(yy, xx)
    tire, rim = np.abs(q - r + 1.2) < 1.3, np.abs(q - r + 3.0) < 0.7
    sp_ = (np.abs(np.modf(np.abs(a / 6.28319 * 12 + 24))[0] - 0.5) * 6.28319 / 12 * q < 0.42) & (q < r - 2) | (q < 2.2)
    c = np.zeros((*q.shape, 3), F)
    c[sp_], c[rim], c[tire] = rgb("#C8CCD8"), rgb("#D8DCE8"), rgb("#22222A")
    on = sp_ | tire | rim
    m = on.reshape(w, 4, w, 4).mean((1, 3))
    return np.clip((c * on[..., None]).reshape(w, 4, w, 4, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None], 0, 1) ** (1 / 2.2), m > 0.42
WL = wheel()
sheet = Sheet([(pic, mask)], 88)
people_ = Sheet([*PICS.values(), WL], 90)
if not DAY:
    people_.ink = {k: "#%02X%02X%02X" % tuple(int(int(v[i:i + 2], 16) * f) for i, f in ((1, 0.80), (3, 0.82), (5, 1.0))) for k, v in people_.ink.items()}
kit.OWN.update([*sheet.ink.values(), *people_.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(4, -292)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# they keep together and change places a little; the road runs under them
kit.OWN.update(["#5E606C", "#8A8C96", "#F4F4F0", "#3A3C48"])
D_ = 1000
for z, n, col, w in ((1.2, 5, "#F4F4F0", 16),):
    a, b = shot.spot(0, 0.02, z)
    for i in range(n):                                           # the broken line in the middle, one length in 2 seconds
        layers.append(pixels(["x" * w, "x" * w], {"x": col}, C, 0.31, shot.at, (0, round(b, 1)), moves=[move("x", 4, 500, -500, phase=i / n, ease="line")]))
E = 1.0
SPOTS = [(-1.75, 0.15, 0), (0.05, 0.0, 1), (1.65, 0.3, 2), (-0.85, 1.55, 3), (0.95, 1.7, 4)]
SPOTS = sorted(SPOTS, key=lambda s: s[1])
for j, (x, z, i) in enumerate(SPOTS):
    a, b = shot.spot(x, 0.02, z)
    k = 14 / (14 - z)
    sway = [move("x", 24, 0, 16 * (-1) ** i, -12 * (-1) ** i, 0, phase=i * 0.21 % 1), move("y", 2, 0, -1.2, 0, phase=i * 0.3 % 1)]
    cc = round(C * 0.90 * k, 3)
    kit.OWN.add("#3A3C48")
    layers.append(pixels(["..xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx..", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "..xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx.."], {"x": "#3A3C48"}, round(cc * 1.7, 3), 0.4, shot.at, (round(a + 6, 1), round(b, 1)), alpha=0.5, moves=[sway[0]]))
    for s in (-1, 1):
        layers.append(lone(people_.rows(*WL), people_.ink, cc, 0.45, shot.at, (round(a + s * WX_ * 46 * cc, 1), round(b - WH * 46 * cc, 1)), (0.5, 0.5), moves=[*sway, move("turn", 1, 0, 360, ease="line")]))
    G4 = [people_.rows(*PICS[i, q]) for q in range(3)]
    same = ["".join(a_ if a_ == b_ == c_ else "." for a_, b_, c_ in zip(*r)) for r in zip(*G4)]
    layers.append(lone(same, people_.ink, cc, 0.45, shot.at, (round(a, 1), round(b, 1)), rs.hold, moves=sway))
    for q in range(3):
        rest = ["".join("." if o != "." else v for v, o in zip(r, t)) for r, t in zip(G4[q], same)]
        s = [(0, 1), (0.3333, 0), (1, 0)] if q == 0 else [(0, 0), (0.6667, 1), (1, 1)] if q == 2 else [(0, 0), (0.3333, 1), (0.6667, 0), (1, 0)]
        layers.append(lone(rest, people_.ink, cc, 0.45, shot.at, (round(a, 1), round(b, 1)), rs.hold, moves=[*sway, move("alpha", 0.5, *s, phase=i * 0.29 % 1, ease="step")]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=1.0)
