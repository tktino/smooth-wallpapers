"""Writes live.json: A small robot runs through a green land, jumps over the gaps and picks up every gem. Run it after changing anything here, then tools/build.py."""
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
from rooms import paste
L = 24
SKY_ = fade([(0, "#D8F0F8"), (0.4, "#90D0F4"), (1, "#4AA8E8")]) if DAY else fade([(0, "#4A5AA8"), (0.4, "#283888"), (1, "#121A54")])
LIGHT = dict(sun=(-0.50, 0.62, 0.60), warm="#FFF2D0" if DAY else "#A8B8FF", bright=1.10 if DAY else 0.60, cool="#A0C0F0" if DAY else "#4A5AB8", dim=0.72)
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

AT = (0.5, 0.735)
C = 5 / 3
W = 252
PER = W * C                                                      # 420: the land repeats after so many units
FAST = 6                                                         # and passes by in so many seconds
S1 = Shot(AT, (0, 1.2, 40), 0, 34, 150, 3, wide=130)
VL = V(1.0, 1.0, 1.0) if DAY else V(0.36, 0.42, 0.78)


def tree(kind):
    def q(x, y, z):
        h = (1.7, 1.25, 1.45)[kind]
        yield np.minimum(stick(x, y, z, (0, -0.1, 0), (0.06, h, 0), 0.17, 0.11), stick(x, y, z, (0.03, h * 0.62, 0), (0.45, h * 0.98, 0.1), 0.07, 0.05)), 0
        if kind < 2:
            d = None
            for j in range(15):
                t, e = j * 2.4 + kind, 1 - 2 * (j + 0.5) / 15
                r = math.sqrt(1 - e * e) * 0.72
                c = ball(x - 0.06 - r * math.cos(t), y - h - 0.62 - e * 0.55, z - r * math.sin(t), 0.44, 0.38, 0.44)
                d = c if d is None else np.minimum(d, c)
            yield d + 0.05 * np.sin(x * 14) * np.sin(y * 14) * np.sin(z * 14), 1
            yield np.min([ball(x - 0.06 - 0.95 * math.cos(j * 2.4), y - h - 0.55 + 0.8 * math.sin(j * 3.1) * 0.6, z - 0.80 - 0.1 * math.sin(j), 0.085) for j in range(7)], 0), 2
        else:
            yy = (y - 0.45) / 2.7
            r = np.hypot(x, z)
            lay = np.modf(np.abs(yy * 5))[0]
            yield np.maximum(r - (1 - yy) * 0.95 * (0.62 + 0.45 * (1 - lay)) * (1 + 0.06 * np.sin(np.arctan2(z, x) * 9)), np.maximum(-yy, yy - 1) * 2.7) * 0.55, 1
    def f(p, n, m):
        x, y, z = p.T
        g = ("#4EA848", "#7ABC48", "#2E8A62")[kind]
        base = np.stack([rgb("#8A5A38"), rgb(g), rgb(("#F0504A", "#FFD040", "#FFFFFF")[kind])])[m] * (0.66 + 0.62 * rough(x * 7, y * 7, z * 7, 3))[:, None]
        return dict(base=base, thin=np.where(m == 1, 0.25, 0), gloss=np.where(m == 2, 0.5, 0.03))
    p, c, _ = S1.take(Scene(q, f, [((-1.5, -0.1, -1.5), (1.6, 3.4, 1.5))], SKY_, **LIGHT), None, 3)
    return p, c > 0.5


def small(kind):
    def q(x, y, z):
        if kind == 0:                                            # a bush with flowers
            yield np.min([ball(x - 0.34 * (j - 1), y - 0.20 - 0.10 * (j == 1), z, 0.33, 0.30, 0.30) for j in range(3)], 0) + 0.03 * np.sin(x * 16) * np.sin(y * 16), 0
            yield np.min([ball(x + 0.45 - 0.18 * j, y - 0.28 - 0.14 * math.sin(j * 2.2), z - 0.30, 0.055) for j in range(6)], 0), 1
        elif kind == 1:                                          # mushrooms
            yield np.min([np.maximum(np.hypot(x - u, z) - 0.07 * k, np.abs(y - 0.18 * k) - 0.20 * k) for u, k in ((0, 1.3), (0.36, 0.8))], 0), 2
            yield np.min([np.maximum(ball(x - u, y - 0.36 * k, z, 0.27 * k, 0.24 * k, 0.27 * k), 0.34 * k - y) for u, k in ((0, 1.3), (0.36, 0.8))], 0), 3
        elif kind == 2:                                          # a sign with an arrow
            yield np.minimum(box(x, y - 0.35, z, 0.05, 0.36, 0.05), box(x, y - 0.70, z - 0.05, 0.36, 0.19, 0.045, 0.02)), 4
        else:                                                    # a stone with moss
            yield ball(x, y - 0.12, z, 0.42, 0.32, 0.3) + 0.04 * (rough(x * 5, y * 5, z * 5, 2) - 0.5), 5
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#5AB04A", "#FF8AB0", "#F4E8D0", "#E0483E", "#C08A54", "#98A0A8")])[m] * (0.72 + 0.5 * rough(x * 8, y * 8, z * 8, 2))[:, None]
        base = np.where(((m == 3) & (chance(np.floor(x * 9), np.floor(y * 9)) < 0.25))[:, None], rgb("#FFF4E8"), base)
        ar = ((np.abs(y - 0.70) < 0.035) & (np.abs(x) < 0.22)) | ((np.abs(np.abs(y - 0.70) - (0.24 - x)) < 0.04) & (x > 0.08) & (x < 0.25))
        base = np.where(((m == 4) & ar & (z > 0.05))[:, None], rgb("#5A3420"), base)
        base = np.where(((m == 5) & (n[:, 1] > 0.45))[:, None], rgb("#6AA848"), base)
        return dict(base=base, gloss=np.where(m == 3, 0.4, 0.04))
    p, c, _ = S1.take(Scene(q, f, [((-0.8, -0.1, -0.5), (0.8, 1.0, 0.5))], SKY_, **LIGHT), None, 4)
    return p, c > 0.5


ring_n = lambda t, f, v, s, k=4, o=9.0: rough(np.cos(t) * f + o, np.sin(t) * f + o, v / s, k)


def hills(H, seed, base_, amp, c1, c2, lit, trees, high):
    """A far belt: hills with little woods on them."""
    yy, xx = np.mgrid[0:H, 0:W].astype(F)
    t = xx / W * 6.28319
    e = base_ - amp * (0.55 * np.sin(t + seed) + 0.30 * np.sin(2 * t + seed * 2.3) + 0.22 * np.sin(3 * t + seed * 4)) 
    k = ring_n(t, 5, yy, 14.0, 4, seed + 4)
    c = mix(rgb(c1), rgb(c2), np.clip(k * 2.0 - 0.5, 0, 1))
    c = mix(c, np.broadcast_to(rgb(lit), c.shape), np.clip(1 - (yy - e) / 5, 0, 1) * 0.8)
    on = yy > e
    for i in range(trees):
        x0 = (i * 0.618 % 1) * W
        y0 = np.interp(x0, np.arange(W), e[0]) + 3 + 12 * (i * 0.382 % 1)
        h = high * (0.7 + 0.6 * (i * 0.27 % 1))
        d = (xx - x0 + W / 2) % W - W / 2
        q = np.hypot(d / (h * 0.42), (yy - y0 + h * 0.62) / (h * 0.42)) + 0.35 * (rough(xx / 2.2, yy / 2.2, i, 2) - 0.5)
        m = q < 1
        l_ = np.clip(0.55 - (d / h) * 0.9 - (yy - y0 + h * 0.62) / h * 0.9, 0, 1)
        c = np.where(m[..., None], mix(rgb(c1) * 0.62, rgb(c2) * 0.95, l_), c)
        tr = (np.abs(d) < h * 0.06 + 0.4) & (yy > y0 - h * 0.3) & (yy < y0)
        c = np.where((tr & ~m)[..., None], rgb(c1) * 0.45, c)
        on |= m | tr
    return np.clip(c, 0, 1) ** (1 / 2.2), on


A1 = hills(110, 1.0, 58, 26, "#7AB0D8" if DAY else "#26337E", "#A8D0E8" if DAY else "#33429A", "#D8F0F8" if DAY else "#5A6CC0", 0, 0)
A2 = hills(96, 4.0, 46, 18, "#4E9A78" if DAY else "#182A62", "#8AC890" if DAY else "#26407C", "#C8E8A8" if DAY else "#4A68B0", 13, 17)
# ---- the land: grass, earth, stones; with a hole to jump over
TOPR, H = 122, 256
yy, xx = np.mgrid[0:H, 0:W].astype(F)
t = xx / W * 6.28319
GAP = (150, 186)                                                 # columns of the hole
STEP_ = (52, 96)                                                 # a block that lies on the ground
n1 = ring_n(t, 7, yy, 9.0, 4)
c = mix(rgb("#8A5230"), rgb("#B8743E"), np.clip(n1 * 1.8 - 0.4, 0, 1))
c *= np.clip(1.06 - (yy - TOPR) / 260, 0.4, 1.1)[..., None]
band = np.modf((yy + 5 * np.sin(t * 2) + 3 * np.sin(t * 5)) / 34)[0] < 0.10
c = np.where(band[..., None], c * 0.80, c)
for i in range(46):                                              # stones and a few old shells in the earth
    x0, y0, r = (i * 0.5698 % 1) * W, TOPR + 20 + (i * 0.7549 % 1) * 118, 2.2 + 4.5 * (i * 0.27 % 1)
    d = (xx - x0 + W / 2) % W - W / 2
    q = np.hypot(d / r, (yy - y0) / (r * 0.72))
    s = rgb(("#A8A098", "#8A8488", "#C8B898")[i % 3]) * np.clip(1.05 - 0.35 * (d / r + (yy - y0) / r), 0.5, 1.3)[..., None]
    c = np.where((q < 1)[..., None], s, np.where((q < 1.28)[..., None], c * 0.62, c))
    if i % 11 == 0:
        sw = np.abs(np.modf(np.abs(q * 2.6 + np.arctan2(yy - y0, d) / 6.283 + 8))[0] - 0.5) < 0.16
        c = np.where(((q < 1) & sw)[..., None], rgb("#F0E0C0"), c)
gr = 5.5 + 2.8 * np.sin(t * 12) * 0.5 + 3.4 * chance(np.floor(xx / 2), 3.0)
g = yy < TOPR + 4 + gr
gc = mix(rgb("#3E9A3A"), rgb("#8AD048"), np.clip(1.1 - (yy - TOPR) / 9 + 0.5 * (chance(np.floor(xx / 2), 5.0) - 0.5), 0, 1))
gc = np.where((yy < TOPR + 1.5)[..., None], rgb("#C0EC70"), gc)
c = np.where(g[..., None], gc, c)
on = yy >= TOPR
sh = (yy >= TOPR + 4 + gr) & (yy < TOPR + 7 + gr)
c = np.where(sh[..., None], c * 0.60, c)
hole = (xx >= GAP[0]) & (xx < GAP[1])
eg = np.minimum(np.abs(xx - GAP[0]), np.abs(xx - GAP[1] + 1))
c = np.where((~hole & (eg < 3) & (yy > TOPR + 8))[..., None], c * (0.72 + 0.4 * (xx > 168))[..., None], c)
# the back of the hole: a strip of grass in the shade, then earth that gets darker the deeper it goes
back_ = TOPR + 9
side = np.clip(eg / 9, 0, 1) * 0.45 + 0.55
wall = c * (0.46 * np.exp(-(yy - back_) / 34) + 0.10)[..., None] * side[..., None] * V(0.90, 0.92, 1.15)
wall = np.where((yy < back_ + gr * 0.7)[..., None], gc[TOPR:TOPR + 1].mean((0, 1)) * 0.42 * side[..., None], wall)
c = np.where(hole[..., None], wall, c)
on &= ~hole | (yy >= back_ + 1.5 * (chance(np.floor(xx / 2), 9.0) - 0.5))
c = c * VL
land = np.clip(c, 0, 1) ** (1 / 2.2)
# a block of bricks and what grows on the way
b_ = (xx >= STEP_[0]) & (xx < STEP_[1]) & (yy >= TOPR - 22) & (yy < TOPR + 1)
u, v = (xx - STEP_[0]), (yy - TOPR + 22)
br = np.floor(v / 11.5)
j = (np.modf(v / 11.5)[0] < 0.10) | (np.modf((u + 11 * (br % 2)) / 22)[0] < 0.055) | (u > STEP_[1] - STEP_[0] - 1.5)
bc = rgb("#E0A050") * (0.80 + 0.30 * rough(xx / 5, yy / 5, 1.0, 3))[..., None]
bc = np.where((np.modf(v / 11.5)[0] < 0.22)[..., None], bc * 1.25, bc)
bc = np.where(j[..., None], bc * 0.45, bc) * VL
land[b_] = (np.clip(bc, 0, 1) ** (1 / 2.2))[b_]
on[b_] = True
for th, x0 in ((tree(0), 20), (small(0), 128), (small(1), 198), (tree(1), 226), (small(3), 106), (small(2), 140)):
    paste(land, on, th, x0, TOPR + 3)
# ---- far woods that pass more slowly
wood_ = np.zeros((130, W, 3), F)
won = np.zeros((130, W), bool)
yy2, xx2 = np.mgrid[0:130, 0:W].astype(F)
t2 = xx2 / W * 6.28319
e = 92 - 5 * np.sin(t2 * 2) - 3 * np.sin(t2 * 5 + 1)
m = yy2 > e
wc = mix(rgb("#3E8A4A"), rgb("#6AB054"), np.clip(ring_n(t2, 7, yy2, 8.0) * 1.8 - 0.4, 0, 1)) * VL
wood_[m], won[m] = (np.clip(wc, 0, 1) ** (1 / 2.2))[m], True
T2 = tree(2)
half = lambda q: (q[0][::2, ::2] * 0.86 + (0.10 if DAY else 0.02), q[1][::2, ::2])
for i, x0 in enumerate((14, 40, 78, 104, 150, 171, 214, 238)):
    paste(wood_, won, half((T2, tree(1), T2)[i % 3]), x0, int(np.interp(x0, np.arange(W), e[0])) + 5 + (i % 3) * 3)


# ---- the robot, seen from the side
def robot(phase, air=False):
    a = 2 * math.pi * phase
    def q(x, y, z):
        x, z = spin(x, z, 38)
        yield box(x, y - 0.72, z, 0.24, 0.24, 0.19, 0.09), 0
        yield box(x - 0.03, y - 1.22, z, 0.31, 0.24, 0.24, 0.11), 0
        yield box(x - 0.27, y - 1.23, z, 0.09, 0.145, 0.19, 0.05), 1
        yield np.min([np.maximum(np.hypot(x, z) - 0.09, np.abs(y - 0.97) - 0.05), stick(x, y, z, (0, 1.45, 0), (-0.05, 1.62, 0), 0.022)], 0), 2
        yield ball(x + 0.05, y - 1.65, z, 0.062), 3
        yield box(x + 0.27, y - 0.76, z, 0.09, 0.17, 0.14, 0.04), 4
        d = f = None
        for s in (-1, 1):
            b = a + (0 if s < 0 else math.pi)
            if air:
                kn, ft = ((0.20, 0.36), (0.02, 0.16)) if s > 0 else ((-0.12, 0.34), (-0.34, 0.26))
            else:
                kn = (0.20 * math.sin(b) + 0.06, 0.33 + 0.04 * max(0, math.cos(b)))
                ft = (0.34 * math.sin(b) - 0.10 * max(0, math.cos(b)), 0.08 + 0.20 * max(0, math.cos(b)))
            e = np.minimum(stick(x, y, z, (0, 0.52, s * 0.11), (*kn, s * 0.12), 0.065), stick(x, y, z, (*kn, s * 0.12), (*ft, s * 0.12), 0.055))
            g = box(x - ft[0] - 0.05, y - ft[1], z - s * 0.12, 0.15, 0.075, 0.09, 0.04)
            sw = -math.sin(b)
            hx, hy = (0.30, 1.00) if air and s > 0 else (-0.32, 0.74) if air else (0.30 * sw + 0.04, 0.62 + 0.10 * abs(sw))
            e = np.min([e, stick(x, y, z, (0, 0.86, s * 0.22), (0.12 * sw - 0.08, 0.68, s * 0.26), 0.055), stick(x, y, z, (0.12 * sw - 0.08, 0.68, s * 0.26), (hx, hy, s * 0.24), 0.05)], 0)
            g = np.minimum(g, ball(x - hx, y - hy, z - s * 0.24, 0.078))
            d, f = (e, g) if d is None else (np.minimum(d, e), np.minimum(f, g))
        yield d, 2
        yield f, 5
    def col(p, n, m):
        x, y, z = p.T
        x, z = spin(x, z, 38)
        base = np.stack([rgb(c) for c in ("#F4F4F8", "#1E3040", "#6A7488", "#FF5A5A", "#8A94A8", "#F08A30")])[m].copy()
        base = np.where(((m == 0) & (y < 0.98) & (np.abs(y - 0.72) < 0.07))[:, None], rgb("#F08A30"), base)
        base = np.where(((m == 0) & (np.hypot(x + 0.05, y - 1.22) < 0.09) & (np.abs(z) > 0.2))[:, None], rgb("#6A7488"), base)
        emit = np.zeros_like(base)
        ey = (m == 1) & (np.abs(y - 1.25) < 0.075) & (np.abs(np.abs(z - 0.02) - 0.085) < 0.045)
        emit = np.where(ey[:, None], rgb("#6AFFE0"), emit)
        fl = (m == 4) & (y < 0.62)
        return dict(base=base, emit=emit, gloss=np.where(m < 2, 0.5, 0.2))
    s_ = Shot(AT, (0.6, 1.5, 9), 0, 32, 58, 3, wide=48)
    p, c, _ = s_.take(Scene(q, col, [((-0.7, 0, -0.7), (0.7, 1.75, 0.7))], SKY_, **{**LIGHT, "sun": (-0.2, 0.6, 0.75), "bright": LIGHT["bright"] * (0.9 if DAY else 1.5)}), None, 4)
    return p, c > 0.5


RO = [robot(k / 6) for k in range(6)] + [robot(0, True)]
s_ = Shot(AT, (0, 0.5, 9), 0, 24, 10, 10, wide=20)


def gem(x, y, z):
    r = np.maximum(np.abs(x) * 0.87 + np.abs(z) * 0.5, np.abs(z))
    yield np.maximum(r + np.abs(y) * 0.72 - 0.27, r - 0.22) * 0.7, 0


GEMC = [("#F0407A", "#FFA8C8"), ("#30B8E8", "#B0F0FF"), ("#50D070", "#C8FFC0")]
GE = []
for a, b in GEMC:
    p, c, _ = s_.take(Scene(gem, lambda p, n, m, a=a, b=b: dict(base=mix(rgb(a), rgb(b), np.clip(0.5 - n[:, 0] * 0.55 + n[:, 1] * 0.5, 0, 1)) * (1 if DAY else 1.25), gloss=np.full(len(p), 0.8)), [((-0.35, -0.40, -0.35), (0.35, 0.40, 0.35))], SKY_, **{**LIGHT, "bright": 1.0}), None, 4)
    GE.append((p, c > 0.5))
sheet = Sheet([(land, on), (wood_, won), A1, A2], 84)
toys = Sheet(RO + GE * 4, 48)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
layers = []
TW = round(W * C, 3)
cl = [("#FFFFFF", "#E0F0FC", "#B8D8F0")] if DAY else [("#5A6CB8", "#4256A4", "#30408C")]
kit.OWN.update(cl[0])
def belt(pic, on, y, every, depth):
    return dict(sheet.tile(sheet.rows(pic, on), C, depth, AT, (0, y), (0.5, 0))[0], moves=[move("x", every, 0, -TW, ease="line")])
clo, cm = puffs(W, 64, 5, *cl[0], many=3)
csh = Sheet([(clo, cm)], 10)
kit.OWN.update(csh.ink.values())
layers.append(dict(csh.tile(csh.rows(clo, cm), C, 0.02, AT, (0, -300), (0.5, 0))[0], moves=[move("x", 24, 0, -TW, ease="line")]))
layers.append(belt(*A1, -112 * C, 24, 0.05))
layers.append(belt(*A2, -84 * C, 12, 0.08))
layers.append(belt(wood_, won, -112 * C, 8, 0.12))
if not DAY:
    layers.insert(0, pixels(["".join("a" if math.hypot(i - 15, j - 15) < 15 and math.hypot(i - 9, j - 11) > 13 else "." for i in range(31)) for j in range(31)], {"a": "#FFF4D0"}, C, 0.01, AT, (104, -330)))
    kit.OWN.add("#FFF4D0")
layers.append(belt(land, on, -TOPR * C, FAST, 0.3))
deep_ = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(wood_[-6:].reshape(-1, 3), 0) * 0.62)
kit.OWN.add(deep_)
layers.insert(-1, path(rect(-2000, 14 * C, 4000, 2500), deep_, 0.13, AT))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(land[-4:, :140].reshape(-1, 3), 0))
kit.OWN.add(low)
layers.append(path(rect(-2000, (H - TOPR) * C - 2, 4000, 2500), low, 0.31, AT))
# ---- when it has to jump: the robot stands at x = RX; the column under it at time t is known
RX = -62
hold_t = lambda col: ((col - W / 2) * C - RX) / (PER / FAST) % FAST                 # second in which a column of the land is under it
G = 24 * C
STEPH = 22 * C
def jump(t0, t1, h0, h1, top):
    """Height over the ground on the way from t0 to t1, as (time, height)."""
    out = []
    for i in range(9):
        f = i / 8
        out.append((t0 + (t1 - t0) * f, h0 + (h1 - h0) * f + top * 4 * f * (1 - f)))
    return out
a0, a1 = hold_t(STEP_[0]), hold_t(STEP_[1])
b0, b1 = hold_t(GAP[0]), hold_t(GAP[1])
KEY = jump(a0 - 0.42, a0 + 0.16, 0, STEPH, 34) + jump(a1 - 0.02, a1 + 0.34, STEPH, 0, 8) + jump(b0 - 0.16, b1 + 0.18, 0, 0, 58)
air = [(a0 - 0.42, a0 + 0.16), (a1 - 0.02, a1 + 0.34), (b0 - 0.16, b1 + 0.18)]
KEY = sorted((t % FAST, h) for t, h in KEY)
air = sorted((t % FAST, u % FAST) for t, u in air)
ky = [(0, 0)] + [(round(t / FAST, 4), round(-h, 1)) for t, h in KEY] + [(1, 0)]
ks = [ky[0]]
for q in ky[1:]:
    if q[0] > ks[-1][0]:
        ks.append(q)
assert all(t < u for t, u in air), air
kit.OWN.add("#2A4A2A" if DAY else "#101838")
jumping = [(0, 0)] + [q for t, u in air for q in ((round(t / FAST, 4), 1), (round(u / FAST, 4), 0))] + [(1, 0)]
running = [(t, 1 - v) for t, v in jumping]
layers.append(pixels(["..xxxxxxxxxxxxxx..", "xxxxxxxxxxxxxxxxxx", "..xxxxxxxxxxxxxx.."], {"x": "#2A4A2A" if DAY else "#101838"}, C, 0.4, AT, (RX, 3), alpha=0.45, moves=[move("alpha", FAST, *running, ease="step")]))
hold = (0.5, 58 / 61)
RR = [toys.rows(*q) for q in RO]
for q in range(6):
    layers.append(lone(RR[q], toys.ink, C, 0.5, AT, (RX, 3), hold, moves=[move("y", FAST, *ks, ease="line"), takes_turns(0.6, 6, q), move("alpha", FAST, *running, ease="step")]))
layers.append(lone(RR[6], toys.ink, C, 0.5, AT, (RX, 3), hold, moves=[move("y", FAST, *ks, ease="line"), move("alpha", FAST, *jumping, ease="step")]))
# ---- gems: they come with the land, and are gone when it touches them
def height(t):
    t = t % FAST
    return float(np.interp(t, [q[0] * FAST for q in ks], [-q[1] for q in ks]))
bm = (b0 + b1) / 2
GT = [bm - 0.52, bm, bm + 0.52, a0 + 0.35, a1 + 0.62]
kit.OWN.update(["#FFFFFF", "#FFF0A0"])
for i, t in enumerate(GT):
    y = round(-height(t) - 44, 1)
    for k in (0, 1):
        ph = (0.8 - (t / 12 + 0.5 * k)) % 1                      # it is at the robot at 0.8 of its way
        x1 = 0.8 * 12 * PER / FAST
        layers.append(lone(toys.rows(*GE[i % 3]), toys.ink, C, 0.55, AT, (RX, y), (0.5, 0.5), moves=[move("x", 12, (0, round(x1, 1)), (0.8, 0), (1, 0), phase=ph, ease="line"), move("y", 12, (0, 0), (0.8, 0), (0.83, -20), (1, -20), phase=ph), move("alpha", 12, (0, 0), (0.06, 1), (0.80, 1), (0.83, 0), (1, 0), phase=ph), move("scale", 12, (0, 1), (0.795, 1), (0.83, 1.5), (0.9, 1), (1, 1), phase=ph)]))
    layers.append(pixels(["...x...", ".x...x.", ".......", "x.....x", ".......", ".x...x.", "...x..."], {"x": "#FFF0A0"}, C, 0.56, AT, (RX, y), moves=[move("scale", FAST, (0, 0.3), (0.06, 1.9), (0.5, 0.3), (1, 0.3), phase=(-t / FAST) % 1), move("alpha", FAST, (0, 1), (0.06, 0), (0.98, 0), (1, 1), phase=(-t / FAST) % 1)]))
GR = ["#4AA4E4", "#80C8F2", "#B8E4F6", "#D8F0F8"] if DAY else ["#10184E", "#1E2C74", "#344490", "#4A5AA8"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.30, 0.52, 0.66], L, still=3.4)
