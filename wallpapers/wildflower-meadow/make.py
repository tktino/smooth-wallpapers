"""Writes live.json: A meadow in the wind: poppies, daisies, lupines and cornflowers in front of soft hills, and a very busy bee. Run it after changing anything here, then tools/build.py."""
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
from world import Tree, together_trees, leaf_colors, smoke
L = 24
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


AT = (0.5, 0.56)
SKY_ = fade([(0, "#FFE0CC"), (0.35, "#F4CCE0"), (1, "#B0BCEC")]) if DAY else fade([(0, "#6A5098"), (0.4, "#34347C"), (1, "#141A4C")])
LIGHT = dict(sun=(-0.55, 0.60, 0.62), warm="#FFECD0" if DAY else "#A0A8F0", bright=1.12 if DAY else 0.50, cool="#B8C4EC" if DAY else "#5058B0", dim=0.78)
shot = Shot(AT, (0, 2.3, 15), 0, 26, 108, 205, wide=432)
C = shot.cell
GRND, TREEM, FENCE, WALLH, ROOFH, DOORM = range(6)


def lie(x, z):
    """How high the meadow is."""
    return 0.55 * np.sin(x * 0.22 + 0.6) * np.clip(-z / 10, 0, 1) + 0.028 * np.clip(-z, 0, 40) ** 1.2 * 0.6 - 0.05 * np.clip(-z - 20, 0, 40)


BUSH = [(-8.6, -13.0, 1.7), (-10.6, -14.0, 2.0), (-6.9, -14.6, 1.3), (8.8, -14.6, 1.9), (10.9, -13.4, 2.1), (13.6, -14.0, 1.9), (-13.4, -13.4, 2.1), (2.2, -17.6, 1.2)]
def parts(x, y, z):
    g = lie(x, z)
    yield (y - g - 0.05 * rough(x * 2.2, z * 2.2, 0.0, 2)) * 0.8, GRND
    c = None
    for u, v, h in BUSH:
        g0 = lie(u, v)
        e = np.min([ball(x - u - h * 0.42 * math.cos(j * 2.4), y - g0 - h * 1.15 - h * 0.30 * math.sin(j * 1.7), z - v - h * 0.35 * math.sin(j * 2.4), h * 0.52, h * 0.44, h * 0.52) for j in range(7)] + [stick(x, y, z, (u, g0, v), (u + 0.12, g0 + h, v), 0.11 * h, 0.07 * h)], 0)
        c = e if c is None else np.minimum(c, e)
    yield (c + 0.12 * (rough(x * 4.5, y * 4.5, z * 4.5, 2) - 0.5)) * 0.8, TREEM
    # an old fence, and a small mill of white wood far behind
    q = np.round(x / 1.5)
    fx, zf = x - q * 1.5, -8.6 + 0.3 * np.sin(x * 0.4)
    w = 0.10 * (chance(q) - 0.5)
    f = np.minimum(box(fx - w, y - g - 0.42, z - zf, 0.075, 0.50, 0.06, 0.01), np.min([np.maximum(np.abs(y - g - v - 0.04 * np.sin(x * 2.1 + v * 9)) - 0.055, np.abs(z - zf - 0.08) - 0.03) for v in (0.32, 0.68)], 0))
    yield np.maximum(f, np.abs(x + 6.2) - 5.4) * 0.8, FENCE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#A8D088", "#7AAE78", "#D8C0A8", "#FFF4E4", "#D88068", "#8A6248")])[m].copy()
    t = m == GRND
    k = rough(x * 0.7, z * 0.7, 0.0, 4)
    bl = chance(np.floor(x * 15), np.floor(z * 6))
    c = mix(rgb("#78B06C"), rgb("#CCE490"), np.clip(k * 1.7 - 0.35, 0, 1)) * (0.80 + 0.30 * bl)[:, None]
    # flowers far away are only dots, in drifts of one color
    for s, hu, f0 in ((1.0, "#F0686A", 0.0), (2.0, "#A488E0", 7.0), (3.0, "#FFFFFF", 14.0), (4.0, "#FFD860", 21.0), (5.0, "#7898EC", 28.0)):
        u, w = x * 6.0, z * 3.2
        i, j = np.floor(u), np.floor(w)
        q = chance(i, j, s)
        dr = np.clip(3.2 * rough(x * 0.35 + f0, z * 0.35, s, 3) - 1.25, 0.0, 1) * 0.34 * np.clip((3.2 - z) / 3.0, 0, 1) + 0.004 * (z < 2)
        o_ = np.hypot(u - i - 0.5 + 0.3 * (chance(i, j, s + 9) - 0.5), (w - j - 0.5) * 1.1)
        c = np.where(((q < dr) & (o_ < 0.40))[:, None], rgb(hu), c)
        c = np.where(((q < dr) & (o_ < 0.12))[:, None], rgb("#FFE08A" if hu != "#FFD860" else "#F0A040"), c)
    # near us one sees blades of grass
    q = rough(x * 13 + 0.7 * np.sin(z * 2.3), z * 2.6, 3.0, 2)
    c = mix(c, mix(rgb("#5E9A54"), rgb("#C0DC88"), np.clip(q * 2.2 - 0.6 + 0.3 * (k - 0.5), 0, 1)), np.clip((z + 2.5) / 6.0 + 0.5 * (rough(x * 1.5, z * 1.5, 5.0, 2) - 0.5), 0, 1))
    base[t] = c[t]
    t = m == TREEM
    base[t] = mix(rgb("#4E8A62"), rgb("#A8D088"), np.clip(rough(x * 4, y * 4, z * 4, 2) * 1.2 + 0.25 * n[:, 1] - 0.2, 0, 1))[t]
    t = m == FENCE
    base[t] = (base * (0.72 + 0.5 * rough(x * 3, y * 16, z * 9, 2))[:, None])[t]
    return dict(base=base, gloss=np.full(len(x), 0.03, F), thin=np.where(m == TREEM, 0.2, 0))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = [(far(np.broadcast_to(rgb("#FFF4D4" if DAY else "#F4F0FF") * (2.0 if DAY else V(8.0, 5.6, 2.5)), (len(x), 3))), ok & (np.hypot(x - 12, y - 8.4) < (4.2 if DAY else 3.4)))]
    cols = [("#B0A8DC", "#D8C8EC"), ("#98BCC8", "#C0D8C8"), ("#90C098", "#C0DCA0")] if DAY else [("#363A84", "#4A4A98"), ("#2A3A6E", "#3A4C80"), ("#26405E", "#36566C")]
    for k, (h, a) in enumerate(((4.0, 13.0), (1.0, 8.0), (-2.5, 6.0))):
        e = h + a * (rough(x / 26 + 3.7 * k + 8, k * 5.0, 0.0, 4) - 0.25)
        t = rough(x * 0.4 + k, y * 0.9, 0.0, 4)
        c = mix(rgb(cols[k][0]), rgb(cols[k][1]), np.clip(t * 1.6 - 0.3, 0, 1))
        if k == 2:
            c = np.where((np.modf(np.abs(x / 6 - y * 0.5) + 20)[0] < 0.10)[:, None], c * 0.86, c)
        out.append((far(c), ok & (y < e)))
    return layer(out)


pic, cover, _ = shot.take(Scene(parts, surface, [((-22, -2, -30), (22, 1.6, 13.4)), ((-16, 0, -20), (16.4, 6.2, -11))], SKY_, **LIGHT), far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())

# ---- the flowers near us, each a small model of its own
STEM, LEAFG, PET, MID, PET2 = range(5)
def face(x, y, z, h, lean, bow=0.0):
    """The head of a flower: u, w across it, v out of it; it looks up and towards us."""
    v, w = spin(y - h, z, lean)
    return x - bow, v, w
def stem_(x, y, z, h, bow, r=0.022):
    b = bow * np.clip(y / h, 0, 1) ** 2
    return np.maximum(np.hypot(x - b, z) - r, np.maximum(-y, y - h)) * 0.8
def poppy(x, y, z):
    yield stem_(x, y, z, 1.0, 0.08), STEM
    yield leaves(x, y, z, (0, 0, 0), 6, 0.52, 0.055, up=1.3, fall=0.8, seed=1.0), LEAFG
    u, v, w = face(x, y, z, 1.0, 42, 0.08)
    r, a = np.hypot(u, w), np.arctan2(w, u)
    ed = 0.285 * (1 + 0.06 * np.sin(a * 4 + 0.6) + 0.02 * np.sin(a * 17))
    s = np.maximum(np.abs(v - 0.17 * (r / 0.285) ** 1.7 - 0.02 * np.sin(a * 11) * r / 0.28) - 0.016, r - ed) * 0.6
    yield s, PET
    yield ball(u, v - 0.05, w, 0.062, 0.062, 0.062), MID
def daisy(x, y, z):
    yield stem_(x, y, z, 0.86, -0.06, 0.018), STEM
    yield leaves(x, y, z, (0, 0, 0), 7, 0.34, 0.07, up=1.0, fall=1.0, seed=2.0), LEAFG
    u, v, w = face(x, y, z, 0.86, 52, -0.06)
    r, a = np.hypot(u, w), np.arctan2(w, u)
    ed = 0.235 * (0.55 + 0.45 * np.abs(np.cos(a * 6.5)) ** 0.35)
    yield np.maximum(np.abs(v + 0.12 * r * r / 0.05 * 0.10) - 0.014, r - ed) * 0.6, PET
    yield ball(u, v - 0.012, w, 0.078, 0.050, 0.078), MID
def lupine(x, y, z):
    h = 1.32
    yield stem_(x, y, z, h, 0.05, 0.022), STEM
    yield leaves(x, y, z, (0, 0.22, 0), 11, 0.40, 0.075, up=0.7, fall=0.5, seed=3.0), LEAFG
    b = 0.05 * np.clip(y / h, 0, 1) ** 2
    X, Y = x - b, y
    lev = np.clip(np.round((Y - 0.52) / 0.072), 0, 11)
    f = lev / 11
    R = 0.135 * (1 - f) ** 0.55 + 0.018
    a = np.arctan2(z, X)
    n_ = np.round(4 + 4 * (1 - f))
    a0 = lev * 0.7
    k = np.round((a - a0) / (2 * np.pi / n_)) * (2 * np.pi / n_) + a0
    s = 0.054 * (1 - 0.52 * f)
    d = np.sqrt((X - R * np.cos(k)) ** 2 + ((Y - 0.52 - lev * 0.072) * 0.86) ** 2 + (z - R * np.sin(k)) ** 2) - s
    yield d * 0.8, PET
def corn(x, y, z):
    yield stem_(x, y, z, 0.94, -0.05, 0.018), STEM
    yield leaves(x, y, z, (0, 0, 0), 6, 0.55, 0.035, up=1.5, fall=0.6, seed=4.0), LEAFG
    yield ball(x + 0.05, y - 0.90, z, 0.062, 0.085, 0.062), LEAFG
    u, v, w = face(x, y, z, 0.96, 40, -0.05)
    r, a = np.hypot(u, w), np.arctan2(w, u)
    ed = 0.225 * (0.50 + 0.50 * np.abs(np.cos(a * 4)) ** 0.6) * (0.90 + 0.12 * np.cos(a * 24))
    yield np.maximum(np.abs(v - 0.10 * (r / 0.22) ** 1.5) - 0.016, r - ed) * 0.6, PET
    yield np.maximum(np.hypot(u, w) - 0.085 - 0.012 * np.cos(a * 9), np.abs(v - 0.05) - 0.05) * 0.8, PET2
def cup(x, y, z):
    yield np.minimum(stem_(x, y, z, 0.62, 0.05, 0.016), stick(x, y, z, (0.01, 0.25, 0), (-0.17, 0.50, 0.02), 0.014, 0.012)), STEM
    yield leaves(x, y, z, (0, 0, 0), 9, 0.30, 0.08, up=0.9, fall=0.9, seed=5.0), LEAFG
    d = None
    for b, h in ((0.05, 0.62), (-0.17, 0.50)):
        u, v, w = face(x, y, z, h, 45, b)
        r, a = np.hypot(u, w), np.arctan2(w, u)
        ed = 0.125 * (0.72 + 0.28 * np.abs(np.cos(a * 2.5)) ** 0.5)
        e = np.maximum(np.abs(v - 0.06 * (r / 0.12) ** 2) - 0.014, r - ed) * 0.6
        d = e if d is None else np.minimum(d, e)
    yield d, PET
def grass(x, y, z):
    yield leaves(x, y, z, (0, 0, 0), 15, 0.95, 0.045, up=2.4, fall=0.75, seed=7.0), LEAFG
KIND = dict(poppy=(poppy, "#FF6A5E", "#FFA088", "#2A2030", "#FFFFFF", 1.32), daisy=(daisy, "#FFFFFF", "#FFF0F4", "#FFC840", "#FFFFFF", 1.15), lupine=(lupine, "#8A6AE0", "#E8B8F4", "#FFFFFF", "#FFFFFF", 1.50),
            corn=(corn, "#5A80F0", "#90B0FF", "#FFFFFF", "#8A58D0", 1.25), cup=(cup, "#FFD040", "#FFEC90", "#FFFFFF", "#FFFFFF", 0.85), grass=(grass, "#FFFFFF", "#FFFFFF", "#FFFFFF", "#FFFFFF", 1.15))
def flowerpaint(k):
    _, c1, c2, c3, c4, _ = KIND[k]
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#5A9A50", "#6AAE58", c1, c3, c4)])[m].copy()
        g = np.clip(y / 0.6, 0, 1)
        t = m <= LEAFG
        base[t] = (mix(rgb("#4A8A50"), rgb("#A8D878"), g * 0.8 + 0.3 * (rough(x * 20, y * 5, z * 20, 2) - 0.5)))[t]
        t = m == PET
        if k == "lupine":
            f_ = np.clip((y - 0.52) / 0.80, 0, 1)
            c = mix(rgb(c1), rgb(c2), f_ * 0.9 + 0.25 * (chance(np.round(y / 0.072), np.round(np.arctan2(z, x) * 2)) - 0.5))
        else:
            h, bow = dict(poppy=(1.0, 0.08), daisy=(0.86, -0.06), corn=(0.96, -0.05), cup=(0.62, 0.05), grass=(1, 0))[k]
            r = np.sqrt((x - bow) ** 2 + (y - h) ** 2 + z * z)
            c = mix(rgb(c1), rgb(c2), np.clip(r / 0.25, 0, 1) ** 1.5 * (0.55 + 0.6 * rough(x * 14, y * 14, z * 14, 2)))
            if k == "poppy":
                c = np.where((r < 0.115)[:, None], rgb("#4A2038"), c)
        base[t] = c[t]
        return dict(base=base, gloss=np.where(m == PET, 0.10, 0.04), thin=np.where(m == MID, 0, 0.45))
    return f
def grown_(k, scale):
    h = KIND[k][5]
    s = Shot(AT, (0, 1.6, 9), 0, scale, int(h * scale * 1.06) + 3, 4, wide=int(scale * (1.15 if k != "grass" else 1.4)) // 2 * 2)
    a, b, _ = s.take(Scene(KIND[k][0], flowerpaint(k), [((-0.75, -0.02, -0.7), (0.75, h + 0.25, 0.7))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1.0 if DAY else 1.25)}), None, 4)
    return a, b > 0.5, s.hold
BIG = {k: grown_(k, 53) for k in KIND}
MIDS = {k: grown_(k, 35) for k in KIND}
toys = Sheet([q[:2] for q in [*BIG.values(), *MIDS.values()]], 60)
kit.OWN.update(toys.ink.values())
clo, cm = puffs(300, 46, 12, *(("#FFF8F4", "#FCE4EC", "#DCCCEC") if DAY else ("#5A5AA4", "#46468E", "#343474")), many=3)
cs_ = Sheet([(clo, cm)], 12)
kit.OWN.update(cs_.ink.values())
layers = ([] if DAY else [*stars(60, 8, 0.36)]) + [dict(q_, moves=[move("x", 24, -10, 10, -10)]) for q_ in cs_.cut(cs_.rows(clo, cm), 2.2, 0.04, AT, (0, -188))]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.2)
# where they stand: name, x, foot, size; the wind runs through them from the left
STAND = [("lupine", -128, 118, 0), ("poppy", -92, 128, 0), ("daisy", -30, 130, 0), ("corn", 4, 122, 0), ("cup", 34, 132, 0), ("poppy", 64, 124, 0), ("lupine", 98, 120, 0), ("daisy", 132, 130, 0), ("corn", 164, 124, 0),
         ("grass", -150, 200, 1), ("daisy", -118, 206, 1), ("corn", -80, 196, 1), ("lupine", -40, 200, 1), ("poppy", 8, 212, 1), ("grass", 46, 204, 1), ("daisy", 78, 214, 1), ("lupine", 118, 204, 1), ("cup", 152, 216, 1),
         ("poppy", -142, 292, 1), ("cup", -100, 296, 1), ("poppy", -62, 304, 1), ("daisy", -18, 298, 1), ("grass", 20, 306, 1), ("corn", 56, 300, 1), ("poppy", 104, 298, 1), ("cup", 140, 308, 1),
         ("lupine", -196, 210, 1), ("daisy", 200, 214, 1), ("poppy", -212, 300, 1),]
TIP = {}
for i, (k, x, y, big) in enumerate(STAND):
    a, b, hold = (BIG if big else MIDS)[k]
    bend = (5.0 if k != "grass" else 7.5) * (0.85 if big else 1.0)
    ph = round((-x / 620) % 1, 3)
    v = toys.rows(a, b)
    if i % 3 == 1:
        v = [r[::-1] for r in v]
    layers.append(about(lone(v, toys.ink, C, 0.30 + 0.30 * big + (0.1 if y > 250 else 0), AT, (x, y), hold, moves=[move("turn", 6, -bend * 0.35, bend, bend * 0.1, bend * 0.6, -bend * 0.35, phase=ph)]), 2))
    TIP[i] = (x, y - KIND[k][5] * (53 if big else 35) * C * 0.80)
# ---- the bee: it visits six flowers and rests a moment on each
FURB, DARKB, WINGB, EYEB = range(4)
def bee(up):
    def q(x, y, z):
        b = ball(x, y, z, 0.36, 0.25, 0.25)
        yield b, FURB
        yield np.minimum(ball(x - 0.36, y + 0.02, z, 0.15, 0.15, 0.15), ball(x + 0.40, y, z, 0.07, 0.04, 0.04)), DARKB
        yield np.min([ball(x + 0.05 - s, y - 0.33 - 0.10 * up, z - 0.05, 0.13, 0.19, 0.03) for s in (-0.10, 0.12)], 0), WINGB
        yield np.min([ball(x - 0.44, y - 0.03, z - 0.10, 0.045, 0.055, 0.04), stick(x, y, z, (0.42, 0.10, 0.03), (0.55, 0.27, 0.06), 0.018, 0.022)], 0), EYEB
    def f(p, n, m):
        x = p[:, 0]
        c = np.stack([rgb(c) for c in ("#FFC838", "#4A3438", "#E8F4FF", "#201820")])[m].copy()
        c[(m == FURB) & (np.abs(np.modf(np.abs(x * 3.6 + 10.2))[0] - 0.5) < 0.24)] = rgb("#4A3438")
        return dict(base=c, gloss=np.where(m == EYEB, 0.8, 0.1), thin=np.where(m == WINGB, 0.5, 0))
    s = Shot(AT, (0, 0, 14), 0, 23, 15, 9, wide=30)
    a, b, _ = s.take(Scene(q, f, [((-0.55, -0.3, -0.3), (0.65, 0.6, 0.3))], SKY_, **{**LIGHT, "bright": 1.2 if DAY else 0.7}), None, 4)
    return a, b > 0.5
BE = [bee(0), bee(1)]
bs = Sheet(BE, 16)
kit.OWN.update(bs.ink.values())
STOP = [TIP[i] for i in (3, 12, 20, 13, 16, 5)]
ks, xs, ys = [], [], []
n = len(STOP)
for i in range(n):
    (x0, y0), (x1, y1) = STOP[i], STOP[(i + 1) % n]
    for q in range(12):
        u = q / 12
        g = 0 if u < 0.34 else (u - 0.34) / 0.66
        e = g * g * (3 - 2 * g)
        lo_ = math.sin(math.pi * g)
        ks.append((i + u) / n)
        xs.append(x0 + (x1 - x0) * e + 16 * math.sin(4 * math.pi * g) * lo_)
        ys.append(y0 - 8 + (y1 - y0) * e - 30 * lo_ + 9 * math.sin(6 * math.pi * g) * lo_)
ks.append(1), xs.append(xs[0]), ys.append(ys[0])
right = [STOP[(i + 1) % n][0] >= STOP[i][0] for i in range(n)]
way = [move("x", 24, *[(k, round(v, 1)) for k, v in zip(ks, xs)], ease="line"), move("y", 24, *[(k, round(v, 1)) for k, v in zip(ks, ys)], ease="line")]
for side in (True, False):
    on = [int(right[int(k * n) % n] == side) for k in [i / n for i in range(n)]]
    sk = [(round(i / n, 4), o) for i, o in enumerate(on) if i == 0 or on[i - 1] != o]
    see = move("alpha", 24, *sk, (1, on[-1]), ease="step")
    for q in range(2):
        v = bs.rows(*BE[q])
        layers.append(lone([r[::-1] for r in v] if side else v, bs.ink, C, 0.8, AT, (0, 0), moves=[*way, see, takes_turns(0.25, 2, q), move("y", 1, -1.2, 1.2, -1.2)]))
if DAY:
    cs = ("#FFFFFF", "#FFC0DC", "#A8C8FF")
    kit.OWN.update([*cs, "#6A4A6A"])
    for i in range(3):
        cx, cy = ((-80, 40), (90, 70), (10, 170))[i]
        w_ = along(24, lambda t, i=i, cx=cx, cy=cy: (round(cx + 60 * math.sin(2 * math.pi * t) + 14 * math.sin(6 * math.pi * t), 1), round(cy + 24 * math.sin(4 * math.pi * t + i) - 7 * math.cos(10 * math.pi * t), 1)), 30, phase=i * 0.3, turn=False)
        for q, r in enumerate((["cc...cc", "cccbccc", ".ccbcc.", ".cc.cc."], ["..c.c..", "..cbc..", "..cbc..", "...c..."])):
            layers.append(pixels(r, {"c": cs[i], "b": "#6A4A6A"}, C * (1.0 + 0.25 * i), 0.7, AT, (0, 0), moves=[*w_, dict(takes_turns(0.5, 2, q), phase=i * 0.2)]))
else:
    kit.OWN.update(["#FFF0A0", "#D8FF9A"])
    layers += rise(AT, (0, 230), C, 10, 340, 220, ("#FFF0A0", "#D8FF9A"), every=12, seed=4, size=(1.0, 1.6), most=0.95)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#A8B4E8", "#D0C0E4", "#F4CCE0", "#FFE0CC"] if DAY else ["#121848", "#26286C", "#423E88", "#6A5098"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.28, 0.44, 0.56], L, still=3.0)
