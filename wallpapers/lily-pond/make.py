"""Writes live.json: Water lilies on a still pond in soft light; a frog hops from leaf to leaf, dragonflies hover, rings run over the water. Run it after changing anything here, then tools/build.py."""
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
from rooms import *
from rooms import changed, showing
L = 24
SKY_ = fade([(0, "#FFE0CC"), (0.35, "#F4CCE0"), (1, "#B0BCEC")]) if DAY else fade([(0, "#6A5098"), (0.4, "#34347C"), (1, "#141A4C")])
LIGHT = dict(sun=(-0.60, 0.42, 0.68), warm="#FFE8C8" if DAY else "#A0A8F0", bright=1.10 if DAY else 0.50, cool="#B8B8EC" if DAY else "#5058B0", dim=0.74)
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]

AT = (0.5, 0.62)
shot = Shot(AT, (0, 9.5, 14), 0, 27, 142, 178, wide=486)
C = shot.cell
PADM, PETAL, HEARTM, REED, BUD, STONEM, FROG, EYE = range(8)
r_ = np.random.RandomState(12)
PADS = [(-2.3, -0.6, 1.05, 0.6), (0.55, 1.4, 1.15, 2.2), (2.6, -1.6, 0.95, 4.0), (-1.2, 3.9, 1.10, 5.4), (2.5, 3.6, 1.00, 1.2), (-3.4, 2.0, 0.75, 3.1), (0.1, -3.1, 0.85, 0.2), (-3.2, -4.2, 0.80, 2.4), (3.6, 1.1, 0.62, 5.0), (3.4, -5.0, 0.80, 1.0), (-0.9, -6.4, 0.70, 3.6), (0.7, 6.0, 0.80, 0.5), (-3.6, 5.8, 0.9, 2.0), (4.2, 6.0, 0.85, 3.0)] + [(s * r_.uniform(5.0, 9.8), r_.uniform(-8, 6.5), r_.uniform(0.6, 1.1), r_.uniform(0, 6)) for s in (-1, 1) for _ in range(11)]
FLOW = [(-2.5, -0.75, 0.62, 0), (2.75, -1.75, 0.58, 1), (2.4, 3.75, 0.66, 0), (-3.3, -4.3, 0.50, 1), (-3.55, 5.7, 0.6, 1), (3.35, -5.1, 0.46, 0), (-1.7, 1.75, 0.55, 2), (6.4, 0.8, 0.6, 0), (-6.6, 1.2, 0.6, 1), (-8.4, -3, 0.6, 0), (8.6, 4.0, 0.6, 1)]
REEDS = [(s * r_.uniform(2.6, 9), -9.4 + r_.uniform(-0.6, 0.8), r_.uniform(1.3, 2.4), r_.uniform(-0.3, 0.3), r_.rand()) for s in (-1, 1) for _ in range(26)]


def parts(x, y, z):
    d = None
    for u, v, r, t in PADS:
        X, Z = x - u, z - v
        q, a = np.hypot(X, Z), np.arctan2(Z, X)
        w = np.abs((a - t + math.pi) % (2 * math.pi) - math.pi)
        e = np.maximum(np.maximum(q - r - 0.02 * np.sin(a * 9 + t), np.abs(y - 0.035 - 0.07 * np.clip(q / r, 0, 1) ** 10) - 0.026), 0.10 * q - w * q)
        d = e if d is None else np.minimum(d, e)
    yield d * 0.8, PADM
    p = h = None
    for u, v, r, k_ in FLOW:
        X, Y, Z = x - u, y - 0.10, z - v
        fr = np.sqrt(X * X + Y * Y + Z * Z) - r * 1.15
        e = np.where(fr > 0.3, fr, 9.0).astype(F)
        nr = fr <= 0.3
        if nr.any():
            x1, y1, z1 = X[nr], Y[nr], Z[nr]
            q, a = np.hypot(x1, z1), np.arctan2(z1, x1)
            for k, (n, lean, ln) in enumerate(((10, 1.10, 1.0), (9, 0.78, 0.95), (7, 0.45, 0.82), (5, 0.22, 0.62))):
                b = np.abs(((a + k * 0.35) / (2 * math.pi / n)) - np.round((a + k * 0.35) / (2 * math.pi / n))) * (2 * math.pi / n) * q
                al = q * math.sin(lean) + y1 * math.cos(lean)
                off = q * math.cos(lean) - y1 * math.sin(lean)
                t = np.clip(al / (r * ln), 0, 1)
                w = r * 0.30 * np.sin(np.pi * np.clip(t * 0.92 + 0.05, 0, 1)) ** 0.8
                f = np.maximum(np.maximum(b - w, np.abs(off + 0.30 * r * t * t - 0.12 * r) - 0.022), np.maximum(-al, al - r * ln)) * 0.55
                e[nr] = np.minimum(e[nr], f)
        p = e if p is None else np.minimum(p, e)
        e = ball(X, Y - r * 0.18, Z, r * 0.17, r * 0.14, r * 0.17)
        h = e if h is None else np.minimum(h, e)
    yield p, PETAL
    yield h, HEARTM
    b = None
    for u, v, h_ in ((1.55, 0.35, 0.55), (-0.5, 5.1, 0.6), (-4.4, 0.5, 0.5), (4.5, -3.0, 0.5)):
        e = np.minimum(stick(x, y, z, (u, -0.1, v), (u + 0.06, h_, v), 0.035, 0.03), ball(x - u - 0.06, y - h_ - 0.12, z - v, 0.10, 0.19, 0.10))
        b = e if b is None else np.minimum(b, e)
    yield b, BUD
    g = None
    for u, v, hh, lean, k in REEDS:
        t = np.clip(y / hh, 0, 1)
        e = np.maximum(np.maximum(np.abs(x - u - lean * t * t * hh * 0.6) - 0.06 * (1.05 - t), np.abs(z - v) - 0.02), np.maximum(y - hh, -y - 0.2)) * 0.8
        g = e if g is None else np.minimum(g, e)
    yield g, REED


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#88B878", "#FFD8E8", "#FFD050", "#88B080", "#F8A0C0", "#B0A8B8", "#58B858", "#F8D048")])[m].copy()
    q = m == PADM
    for i, (u, v, r, t) in enumerate(PADS):
        d = np.hypot(x - u, z - v)
        w = q & (d < r + 0.06)
        if not w.any():
            continue
        a = np.arctan2(z - v, x - u)
        ve = np.abs(np.sin((a - t) * 6.5)) * d < 0.030
        a_, b_ = (("#5AA878", "#A8D890"), ("#6AB088", "#B8DC98"), ("#4E9A80", "#94CC98"))[i % 3]
        c = mix(rgb(a_), rgb(b_), np.clip(rough(x * 2.2, z * 2.2, t, 3) * 1.7 - 0.3, 0, 1))
        c = np.where(ve[:, None], rgb("#C8E8A8"), c)
        c = np.where((d > r - 0.055)[:, None], rgb("#C88A98"), c)
        base[w] = c[w]
    t = m == PETAL
    if t.any():
        best, who = np.full(len(x), 9.0), np.zeros(len(x), int)
        for u, v, r, k in FLOW:
            d = np.hypot(x - u, z - v) / r
            w = d < best
            best[w], who[w] = d[w], k
        a_ = np.stack([rgb(c) for c in ("#F088B0", "#F8E8A8", "#B898E8")])[who]
        b_ = np.stack([rgb(c) for c in ("#FFE8F0", "#FFFFFF", "#F0E4FF")])[who]
        f = np.clip(0.25 + best * 0.55 + (y - 0.1) * 0.7, 0, 1)[:, None]
        base[t] = (a_ * (1 - f) + b_ * f)[t]
    t = m == REED
    base[t] = base[t] * (0.7 + 0.5 * rough(x * 5, y * 3, z * 5, 2))[t][:, None]
    return dict(base=base, gloss=np.where(m == PADM, 0.18, 0.08), thin=np.where((m == PETAL) | (m == REED), 0.85, 0))


# the light of the sky lies on the water in long soft strokes of rose, lilac and green-blue
def far_back(o, d):
    x, y, ok = far_away(d)
    e = 1.5 + 5.5 * (rough(x / 9, 4.0, 0.0, 5) - 0.2)
    k = rough(x * 0.8, y * 1.0, 0.0, 4)
    c = mix(rgb("#8CB0A8" if DAY else "#22305E"), rgb("#C0D4B0" if DAY else "#34467A"), np.clip(k * 1.7 - 0.35, 0, 1))
    return layer([(far(c), ok & (y < e) & (y > 0))])


pic, cover, wet = shot.take(Scene(parts, surface, [((-11, -0.05, -10.6), (11, 2.6, 7.6))], SKY_, water=0.0, ripple=0.5, deep="#5A98A8" if DAY else "#141E58", **LIGHT), far_back)
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]].astype(F)
w = wet > 0.6
row = np.clip((yy - 40) / 260, 0, 1)
top_, mid_, bot_ = ((rgb("#D8C6E6"), rgb("#B4CCEA"), rgb("#88C4C8")) if DAY else (rgb("#4A3E88"), rgb("#28347A"), rgb("#182658")))
c = np.where((row < 0.5)[..., None], mix(top_, mid_, np.clip(row * 2, 0, 1)), mix(mid_, bot_, np.clip(row * 2 - 1, 0, 1)))
sc_ = 0.45 + 1.3 * row
s1 = rough(xx / 30 / sc_, yy / 3.6 / sc_, 1.0, 2)
s2 = rough(xx / 22 / sc_ + 9, yy / 3.0 / sc_, 5.0, 2)
A_, B_, D_ = (rgb("#E8C8EC"), rgb("#D8F4EC"), rgb("#78A8C8")) if DAY else (rgb("#6A5AA8"), rgb("#4A6AA8"), rgb("#101A4C"))
c = np.where((s1 > 0.60)[..., None], c * 0.45 + A_ * 0.55, c)
c = np.where((s2 > 0.62)[..., None], c * 0.45 + B_ * 0.55, c)
c = np.where(((s1 < 0.34) & (s2 < 0.55))[..., None], c * 0.62 + D_ * 0.38, c)
c = np.clip(c, 0, 1) ** (1 / 2.2)
pic = np.where(w[..., None], pic * 0.42 + c * 0.58, pic)
bay = np.tile(BAYER, (pic.shape[0] // 4 + 1, pic.shape[1] // 4 + 1))[:pic.shape[0], :pic.shape[1]] + 0.5
mask = (cover > 0.5) & ~(w & (bay > yy / 46))        # towards the clock the water becomes the sky


# ---- the frog: sits, or flies; seen from behind and the side as it hops from leaf to leaf
def frog(up, face):
    def q(x, y, z):
        x, z = spin(x, z, face)                                  # x is ahead
        az = np.abs(z)
        b = melt(ball(x + 0.05, y - 0.24 - 0.02 * up, z, 0.36, 0.20, 0.25), ball(x - 0.24, y - 0.31, z, 0.21, 0.15, 0.22), 0.08)
        b = melt(b, ball(x - 0.24, y - 0.44, az - 0.13, 0.085, 0.085, 0.080), 0.03)
        if up:
            leg = np.minimum(stick(x, y, az, (-0.20, 0.22, 0.20), (-0.55, 0.16, 0.26), 0.10, 0.06), stick(x, y, az, (-0.55, 0.16, 0.26), (-0.90, 0.10, 0.20), 0.055, 0.07))
            arm = stick(x, y, az, (0.18, 0.18, 0.20), (0.44, 0.08, 0.26), 0.055, 0.05)
        else:
            leg = np.minimum(ball(x + 0.16, y - 0.16, az - 0.27, 0.24, 0.14, 0.11), stick(x, y, az, (0.02, 0.04, 0.32), (0.24, 0.03, 0.40), 0.045, 0.055))
            arm = stick(x, y, az, (0.22, 0.22, 0.20), (0.34, 0.03, 0.26), 0.055, 0.05)
        yield np.min([b, leg, arm], 0), FROG
        yield ball(x - 0.27, y - 0.455, az - 0.165, 0.058), EYE
    def f(p, n, m):
        x, z = spin(p[:, 0], p[:, 2], face)
        c = np.stack([rgb("#58B050"), rgb("#1A1420")])[(m == EYE).astype(int)]
        st = (m == FROG) & (np.abs(z) < 0.035) & (n[:, 1] > 0.3)
        be = (m == FROG) & (p[:, 1] < 0.22) & (x > 0.05)
        sp_ = (m == FROG) & (rough(p[:, 0] * 8, p[:, 1] * 8, p[:, 2] * 8, 1) > 0.68)
        c = np.where(sp_[:, None], rgb("#2E8040"), np.where(be[:, None], rgb("#E8F0B0"), c))
        return dict(base=np.where(st[:, None], rgb("#B8E078"), c), gloss=np.full(len(p), 0.4))
    s_ = Shot(AT, (0, 9.5, 14), 0, 27, 28, 20, wide=60)
    a, b, _ = s_.take(Scene(q, f, [((-1.0, -0.02, -1.0), (1.0, 0.62, 1.0))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1 if DAY else 1.4)}), None, 4)
    return a, b > 0.5, s_.hold
ROUTE = [PADS[1], PADS[4], PADS[3], PADS[0]]                     # the leaves it visits, one after the other
off = [(0.0, 0.1), (-0.35, -0.35), (0.1, 0.0), (0.45, 0.30)]
PL = [(p[0] + o[0], p[1] + o[1]) for p, o in zip(ROUTE, off)]
FG = []
for i in range(4):
    a, b = PL[i], PL[(i + 1) % 4]
    face = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    FG.append((frog(0, face), frog(1, face)))
sheet = Sheet([(pic, mask)], 90)
toys = Sheet([q[:2] for g in FG for q in g], 26)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
layers = [] if DAY else [*stars(50, 8, 0.36)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# rings where it lands and where a fish comes up
RG = ["......xxxxxxxx......", "...xxx........xxx...", ".xx..............xx.", "x..................x", ".xx..............xx.", "...xxx........xxx...", "......xxxxxxxx......"]
RG = ["".join("x" if abs(math.hypot((i - 9.5) / 9.6, (j - 6.5) / 6.6) - 0.94) < 0.055 else "." for i in range(20)) for j in range(14)]
rc = "#FFFFFF" if DAY else "#8A98E0"
kit.OWN.add(rc)
for i, (u, v) in enumerate(((1.6, -4.4), (-1.0, 1.0), (3.6, 5.2), (-4.6, 3.6))):
    a, b = shot.spot(u, 0, v)
    layers.append(pixels(RG, {"x": rc}, C, 0.31, AT, (round(a, 1), round(b, 1)), moves=[move("scale", 6, 0.2, 2.2, phase=i * 0.27, ease="line"), move("alpha", 6, (0, 0), (0.05, 0.6), (0.7, 0), (1, 0), phase=i * 0.27)]))
# the leaves again over the rings
pm = np.zeros_like(mask)
sheet2 = sheet
# the hops: six seconds for each leaf, half a second in the air
HOP = 0.55 / 24
SH = ["..xxxxxxxxxx..", "xxxxxxxxxxxxxx", "xxxxxxxxxxxxxx", "..xxxxxxxxxx.."]
shc = "#4E8878" if DAY else "#0E1640"
kit.OWN.add(shc)
P2 = [shot.spot(u, 0.06, v) for u, v in PL]
kx, ky, jy = [], [], []
for i in range(4):
    a, b = P2[i], P2[(i + 1) % 4]
    t0, t1 = i / 4, (i + 1) / 4 - HOP
    kx += [(round(t0, 5), round(a[0], 1)), (round(t1, 5), round(a[0], 1))]
    ky += [(round(t0, 5), round(a[1], 1)), (round(t1, 5), round(a[1], 1))]
kx.append((1, round(P2[0][0], 1))); ky.append((1, round(P2[0][1], 1)))
arc = [(0, 0)] + [q for i in range(4) for q in ((round((i + 1) / 4 - HOP, 5), 0), (round((i + 1) / 4 - HOP * 0.75, 5), -34), (round((i + 1) / 4 - HOP * 0.5, 5), -46), (round((i + 1) / 4 - HOP * 0.25, 5), -34), *(((round((i + 1) / 4, 5), 0),) if i < 3 else ()))] + [(1, 0)]
go = [move("x", 24, *kx, ease="line"), move("y", 24, *ky, ease="line")]
layers.append(pixels(SH, {"x": shc}, C * 1.35, 0.4, AT, (0, 4), alpha=0.5, moves=go))
for i in range(4):
    a, b = i / 4, (i + 1) / 4
    sit = [(0, 1), (round(b - HOP, 5), 0), (1, 0)] if i == 0 else [(0, 0), (round(a, 5), 1), (round(b - HOP, 5), 0), (1, 0)]
    fly_ = [(0, 0), (round(b - HOP, 5), 1), (round(b, 5), 0), (1, 0)] if i < 3 else [(0, 0), (round(b - HOP, 5), 1), (1, 1)]
    layers.append(lone(toys.rows(*FG[i][0][:2]), toys.ink, C, 0.45, AT, (0, 0), FG[i][0][2], moves=[*go, move("alpha", 24, *sit, ease="step")]))
    layers.append(lone(toys.rows(*FG[i][1][:2]), toys.ink, C, 0.46, AT, (0, 0), FG[i][1][2], moves=[*go, move("y", 24, *arc, ease="line"), move("alpha", 24, *fly_, ease="step")]))
# dragonflies
kit.OWN.update(["#E8F8FF", "#4A90C8", "#2E5A98", "#C86A9A"])
DF = [["ww....ww..", ".www.www..", "bbbbbbbbbk", ".www.www..", "ww....ww.."], ["..........", ".ww..ww...", "bbbbbbbbbk", ".ww..ww...", ".........."]]
for i in range(2):
    cx, cy = ((60, 0), (-70, 120))[i]
    way = along(24, lambda t, i=i, cx=cx, cy=cy: (round(cx + 70 * math.sin(2 * math.pi * t) + 14 * math.sin(8 * math.pi * t), 1), round(cy + 34 * math.sin(4 * math.pi * t + i), 1)), 34, phase=i * 0.4, turn=False)
    for q in range(2):
        layers.append(pixels(DF[q], {"w": "#E8F8FF", "b": "#C86A9A" if i else "#4A90C8", "k": "#2E5A98"}, C * 1.05, 0.6, AT, (0, 0), moves=[*way, dict(takes_turns(0.25, 2, q), phase=i * 0.1)]))
r2 = np.random.RandomState(5)
kit.OWN.add("#FFFFF0")
for i in range(10):
    layers.append(pixels(["x" * int(r2.randint(3, 9))], {"x": "#FFFFF0" if DAY else rc}, C, 0.32, AT, (round(r2.uniform(-170, 170), 1), round(-60 + 330 * r2.rand(), 1)), moves=[move("alpha", 6, 0, 0.8, 0, phase=round(r2.rand(), 2))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#A8B4E8", "#D0C0E4", "#F4CCE0", "#FFE0CC"] if DAY else ["#121848", "#26286C", "#423E88", "#6A5098"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.46, 0.60], L, still=1.0)
