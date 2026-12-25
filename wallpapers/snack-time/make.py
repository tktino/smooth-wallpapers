"""Writes live.json: A frog on a lily pad; rows of flying snacks sway above the pond, and a long tongue gets four of them. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from rooms import *
from rooms import changed, showing
L = 24
SKY_ = fade([(0, "#F8C8A0"), (0.4, "#A8A8E0"), (1, "#6A90D8")]) if DAY else fade([(0, "#6A4A98"), (0.4, "#2E2A78"), (1, "#141248")])
LIGHT = dict(sun=(-0.42, 0.62, 0.62), warm="#FFF0CC" if DAY else "#B0B0FF", bright=1.05 if DAY else 0.62, cool="#A0B8E8" if DAY else "#5A58B8", dim=0.70)
AT = (0.5, 0.80)
shot = Shot(AT, (0, 2.5, 13), 0, 42, 150, 92, wide=400)
FROG, EYE, PAD, PETAL, HEART_, REED, CAT_, BANK, MOUTH = range(9)
GREEN = ("#3E9A48", "#7AC858", "#E4F0B0")


def frog(x, y, z, s):
    """Sits and looks at us."""
    o = s.get("open", 0)
    b = s.get("puff", 0)
    ax = np.abs(x)
    body = ball(x, y - 0.42, z + 0.05, 0.62, 0.42, 0.52)
    head = ball(x, y - 0.74, z - 0.12, 0.60, 0.30 + 0.02 * o, 0.44)
    d = melt(body, head, 0.12)
    d = melt(d, ball(x, y - 0.50, z - 0.38, 0.36 + 0.05 * b, 0.20 + 0.05 * b, 0.20 + 0.06 * b), 0.08)
    d = melt(d, ball(ax - 0.29, y - 1.02, z - 0.10, 0.20, 0.20, 0.19), 0.06)
    leg = melt(ball(ax - 0.62, y - 0.24, z - 0.02, 0.26, 0.23, 0.42), stick(ax, y, z, (0.62, 0.08, 0.20), (0.80, 0.05, 0.52), 0.09, 0.07), 0.08)
    d = melt(d, leg, 0.05)
    arm = stick(ax, y, z, (0.36, 0.40, 0.30), (0.34, 0.06, 0.52), 0.085, 0.075)
    toes = np.min([stick(ax, y, z, (0.34, 0.05, 0.52), (0.34 + 0.12 * k, 0.03, 0.68), 0.035, 0.045) for k in (-1, 0, 1)] + [stick(ax, y, z, (0.80, 0.05, 0.52), (0.80 + 0.12 * k, 0.03, 0.68), 0.035, 0.045) for k in (-1, 0, 1)], 0)
    d = np.minimum(d, np.minimum(arm, toes))
    cut_ = np.maximum(np.abs(y - 0.70 - 0.10 * x * x) - (0.012 + 0.095 * o * np.sqrt(np.clip(1 - (x / 0.42) ** 2, 0, 1))), np.maximum(0.10 - z, ax - 0.46))
    yield np.maximum(d, -cut_) * 0.9, FROG
    yield np.maximum(np.maximum(d + 0.05, cut_ - 0.02), 0.12 - z), MOUTH
    yield ball(ax - 0.29, y - 1.06, z - 0.19, 0.135, 0.135, 0.125), EYE


PADS = [(0.0, 0.0, 1.45, 2.4), (-2.55, -1.2, 0.80, 0.4), (2.35, 0.9, 0.85, 1.2), (3.3, -2.2, 0.85, 3.0), (-2.1, 2.0, 0.95, 5.0), (1.2, -3.2, 0.65, 2.0), (-4.0, 0.8, 0.8, 1.7), (4.4, 0.2, 0.8, 0.2), (-0.9, -4.6, 0.6, 1.1)]
FLOW = [(-2.45, -1.15, 0.42), (2.55, 0.85, 0.46), (-4.05, 0.85, 0.36)]
r_ = np.random.RandomState(8)
REEDS = [(s_ * (3.0 + 2.6 * r_.rand()), -2.6 - 3.6 * r_.rand(), 1.6 + 1.5 * r_.rand(), 0.35 * (r_.rand() - 0.5), r_.rand()) for s_ in (-1, 1) for _ in range(17)]


def build(s):
    def parts(x, y, z):
        yield from frog(x, y - 0.10, z, s)
        d = None
        for u, v, r, t in PADS:
            X, Z = x - u, z - v
            q, a = np.hypot(X, Z), np.arctan2(Z, X)
            w = np.abs((a - t + math.pi) % (2 * math.pi) - math.pi)
            e = np.maximum(np.maximum(q - r - 0.02 * np.sin(a * 9 + t), np.abs(y - 0.05 - 0.05 * np.clip(q / r, 0, 1) ** 8) - 0.028), 0.10 * q - w * q + 0.0)
            d = e if d is None else np.minimum(d, e)
        yield d * 0.8, PAD
        p = h = None
        for u, v, r in FLOW:
            X, Y, Z = x - u, y - 0.14, z - v
            q, a = np.hypot(X, Z), np.arctan2(Z, X)
            for k, (n, lean, ln) in enumerate(((9, 0.95, 1.0), (8, 0.62, 0.9), (6, 0.32, 0.75))):
                b = np.abs(((a + k * 0.35) / (2 * math.pi / n)) - np.round((a + k * 0.35) / (2 * math.pi / n))) * (2 * math.pi / n) * q
                along_ = q * math.sin(lean) + Y * math.cos(lean)
                off = q * math.cos(lean) - Y * math.sin(lean)
                t = np.clip(along_ / (r * ln), 0, 1)
                w = r * 0.24 * np.sin(np.pi * np.clip(t * 0.94 + 0.03, 0, 1)) ** 0.8
                e = np.maximum(np.maximum(b - w, np.abs(off + 0.25 * r * t * t - 0.10 * r) - 0.02), np.maximum(-along_, along_ - r * ln)) * 0.6
                p = e if p is None else np.minimum(p, e)
            e = ball(X, Y - r * 0.22, Z, r * 0.17)
            h = e if h is None else np.minimum(h, e)
        yield p, PETAL
        yield h, HEART_
        g = c = None
        for u, v, hh, lean, k in REEDS:
            t = np.clip(y / hh, 0, 1)
            cx = u + lean * t * t * hh * 0.6
            e = np.maximum(np.maximum(np.abs(x - cx) - 0.055 * (1.02 - t) - 0.006, np.abs(z - v) - 0.02), np.maximum(y - hh, -y - 0.2)) * 0.8
            e2 = np.maximum(np.maximum(np.abs(x - cx - 0.10 - 0.25 * t * t) - 0.045 * (1.02 - t), np.abs(z - v - 0.05) - 0.02), np.maximum(y - hh * 0.7, -y - 0.2)) * 0.7
            g = np.minimum(e, e2) if g is None else np.minimum(g, np.minimum(e, e2))
            if k > 0.45:
                f = stick(x, y, z, (u + lean * hh * 0.42, hh * 0.84, v), (u + lean * hh * 0.60, hh * 1.03, v), 0.075)
                c = f if c is None else np.minimum(c, f)
        yield g, REED
        yield c, CAT_
        yield np.maximum(y - 0.16 - 0.25 * rough(x * 0.8, z * 0.8, 0.0, 3) - 0.16 * np.clip(-6.2 - z, 0, 9), z + 6.2 + 0.7 * np.sin(x * 0.7)) * 0.7, BANK

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#3E9A48", "#F8C840", "#4EA050", "#F8B8D0", "#FFD040", "#5A9A48", "#7A4A30", "#4A7A40", "#B83A50")])[m].copy()
        gloss = np.where(m == EYE, 0.9, np.where(m == FROG, 0.35, 0.10))
        f = m == FROG
        ax, Y = np.abs(x), y - 0.10
        c = mix(rgb(GREEN[0]), rgb(GREEN[1]), np.clip(rough(x * 3, y * 3, z * 3, 3) * 1.6 - 0.35, 0, 1))
        sp_ = (rough(x * 5 + 2, y * 5, z * 5, 1) > 0.70) & (n[:, 1] > 0.0)
        c = np.where(sp_[:, None], rgb("#2E7A3E"), c)
        be = (Y < 0.68 + 0.10 * x * x) & (z > 0.10) & (ax < 0.46) & (Y > 0.10) & (np.hypot(ax - 0.36, Y - 0.26) > 0.0)
        c = np.where(be[:, None], rgb(GREEN[2]) * (0.92 + 0.1 * rough(x * 9, y * 9, z * 9, 2))[:, None], c)
        ck = (np.hypot(ax - 0.47, Y - 0.80) < 0.075) & (z > 0)
        c = np.where(ck[:, None], rgb("#F08A80"), c)
        ns = (np.hypot(ax - 0.07, Y - 0.86) < 0.018) & (z > 0)
        base = np.where(f[:, None], np.where(ns[:, None], rgb("#1E4A28"), c), base)
        e = m == EYE
        pu = (np.hypot((ax - 0.27 - 0.0) / 1.5, Y - 1.06 - 0.02 * s.get("up", 0)) < 0.050) & (z > 0.2)
        base = np.where((e & pu)[:, None], rgb("#141018"), base)
        if s.get("shut"):
            ln = np.abs(Y - 1.02) < 0.016
            base = np.where(e[:, None], np.where(ln[:, None], rgb("#1E4A28"), rgb(GREEN[1])), base)
            gloss = np.where(e, 0.2, gloss)
        q = m == PAD
        for u, v, r, t in PADS:
            w = q & (np.hypot(x - u, z - v) < r + 0.06)
            a = np.arctan2(z - v, x - u)
            d = np.hypot(x - u, z - v)
            ve = (np.abs(np.sin((a - t) * 6)) * d < 0.035)
            c = mix(rgb("#3E8E48"), rgb("#6AB850"), np.clip(rough(x * 2.5, z * 2.5, t, 3) * 1.6 - 0.3, 0, 1))
            c = np.where(ve[:, None], rgb("#8ACC68"), c)
            c = np.where((d > r - 0.06)[:, None], rgb("#A85A5A"), c)
            base = np.where(w[:, None], c, base)
        pt = m == PETAL
        base = np.where(pt[:, None], mix(rgb("#F080B0"), rgb("#FFE8F0"), np.clip((y - 0.10) * 3.4, 0, 1)), base)
        g = (m == REED) | (m == BANK)
        base = np.where(g[:, None], base * (0.65 + 0.6 * rough(x * 5, y * 2, z * 5, 3))[:, None], base)
        return dict(base=base, gloss=gloss, thin=np.where((m == PETAL) | (m == REED), 0.35, 0))
    return Scene(parts, surface, [((-11, -0.25, -15), (11, 3.4, 3.4))], SKY_, water=0.0, ripple=0.35, deep="#2A6A90" if DAY else "#121A50", **LIGHT, lamps=[] if DAY else [((0.0, 2.4, 2.6), "#FFD8A0", 1.5)])


def far_back(o, d):
    """Woods on the other side of the pond."""
    x, y, ok = far_away(d)
    out = []
    for h, a, s_, c1, c2 in ((1.2, 5.0, 2.0, "#8AA0C8", "#A8B8D8") if DAY else (1.2, 5.0, 2.0, "#342E78", "#443C8C"), (-0.6, 5.0, 7.0, "#4E8A78", "#78A888") if DAY else (-0.6, 5.0, 7.0, "#1C1C54", "#2A2A6A")):
        e = h + a * (rough(x / 5 + s_, s_, 0.0, 5) - 0.35) + 0.9 * np.abs(np.sin(x * 1.7 + s_)) * (s_ > 3)
        k = rough(x * 1.4 + s_, y * 1.4, 0.0, 4)
        out.append((far(mix(rgb(c1), rgb(c2), np.clip(k * 2 - 0.5, 0, 1))), ok & (y < e)))
    return layer(out)


pic, cover, wet = shot.take(build({}), far_back)
yy, xx = np.mgrid[0:pic.shape[0], 0:pic.shape[1]].astype(F)
wet = wet > 0.9                                                  # the water: calmer, with long flat ripples that shine
row = np.array([np.median(pic[i][wet[i]], 0) if wet[i].sum() > 9 else V(0, 0, 0) for i in range(len(pic))])
k_ = np.clip(yy / 90 - 0.6, 0.3, 2.2)
r1 = rough(xx / 17 / k_, yy / 2.4 / k_, 2.0, 1)
wat = pic * 0.12 + row[:, None] * 0.88
if DAY:
    wat = wat * 0.45 + mix(rgb("#8AB8DC"), rgb("#3A7AB0"), np.clip(yy / len(yy) * 1.6 - 0.5, 0, 1)) ** (1 / 2.2) * 0.55
wat = np.where((r1 > 0.60)[..., None], wat * 1.35 + V(0.02, 0.03, 0.05), np.where((r1 < 0.36)[..., None], wat * 0.82, wat))
pic = np.where(wet[..., None], np.clip(wat, 0, 1), pic)
WATER = (wet, pic.copy())
mask = cover > 0.5
OPEN, SHUT, PUFF = ((lambda a: (a[0], a[1] & ~wet))(changed(shot, build(q), pic, mask, far_back)) for q in (dict(open=1, up=1), dict(shut=1), dict(puff=1)))


# ---- the snacks
def donut(x, y, z):
    q = np.hypot(np.hypot(x, y) - 0.29, z) - 0.165
    yield q, 0
    yield np.maximum(q - 0.022, 0.02 - z + 0.03 * np.sin(np.arctan2(y, x) * 7)), 1
def cupcake(x, y, z):
    r, a = np.hypot(x, z), np.arctan2(z, x)
    yield np.maximum(r - np.interp(y, [-0.42, -0.02], [0.24, 0.34]) - 0.018 * np.sin(a * 14), np.abs(y + 0.22) - 0.20), 2
    yield np.min([np.hypot(np.maximum(r - w, 0), y - h) - 0.105 for h, w in ((0.03, 0.27), (0.16, 0.17), (0.28, 0.07))], 0) * 0.9, 3
    yield ball(x, y - 0.42, z, 0.085), 4
def cone(x, y, z):
    r = np.hypot(x, z)
    yield np.maximum(r - np.interp(y, [-0.52, 0.0], [0.02, 0.27]), np.abs(y + 0.26) - 0.26) * 0.9, 5
    yield np.minimum(ball(x, y - 0.16, z, 0.28), np.hypot(r - 0.25, y - 0.02) - 0.055 - 0.02 * np.sin(np.arctan2(z, x) * 8)), 6
    yield ball(x - 0.05, y - 0.46, z, 0.075), 4
def burger(x, y, z):
    r, a = np.hypot(x, z), np.arctan2(z, x)
    yield np.minimum(np.maximum(ball(x, y - 0.10, z, 0.44, 0.33, 0.44), 0.10 - y), np.maximum(r - 0.42, np.abs(y + 0.26) - 0.085) - 0.02), 7
    yield np.maximum(r - 0.45, np.abs(y + 0.10) - 0.065) - 0.015, 8
    yield np.maximum(r - 0.47 - 0.03 * np.sin(a * 11), np.abs(y - 0.045 - 0.025 * np.sin(a * 11)) - 0.02) * 0.6, 9
    yield np.maximum(np.maximum(np.abs(x * 0.75 + z * 0.66), np.abs(z * 0.75 - x * 0.66)) - 0.40, np.abs(y + 0.015) - 0.018), 10
def snackcolor(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#E0A050", "#F07AA8", "#48A8C8", "#FFF0E4", "#E03A48", "#D8984A", "#88D8B0", "#D88A3C", "#6A3A24", "#6AC048", "#FFC030")])[m].copy()
    s_ = (m == 1) & (chance(np.floor(x * 15), np.floor(y * 15)) < 0.22)
    base = np.where(s_[:, None], np.stack([rgb(c) for c in ("#FFFFFF", "#FFE060", "#60D0F0")])[(chance(np.floor(x * 15), np.floor(y * 15), 3.0) * 2.99).astype(int)], base)
    a = np.arctan2(z, x)
    base = np.where(((m == 2) & (np.sin(a * 14) > 0))[:, None], rgb("#A8E0F0"), base)
    base = np.where(((m == 5) & ((np.abs(np.modf(np.abs((a * 0.5 + y) * 7 + 40))[0] - 0.5) < 0.1) | (np.abs(np.modf(np.abs((a * 0.5 - y) * 7 + 40))[0] - 0.5) < 0.1)))[:, None], rgb("#A86A2C"), base)
    base = np.where(((m == 6) & (chance(np.floor(x * 13), np.floor(y * 13), np.floor(z * 13)) < 0.12))[:, None], rgb("#5A3424"), base)
    base = np.where(((m == 7) & (y > 0.2) & (chance(np.floor(x * 17), np.floor(z * 17)) < 0.2))[:, None], rgb("#FFF0C8"), base)
    return dict(base=base, gloss=np.where((m == 1) | (m == 4), 0.6, 0.15))
SN = []
for f in (donut, cupcake, cone, burger):
    s_ = Shot(AT, (0, 0.5, 12), 0, 24, 15, 16, wide=32)
    p_, c_, _ = s_.take(Scene(f, snackcolor, [((-0.56, -0.6, -0.56), (0.56, 0.6, 0.56))], SKY_, **{**LIGHT, "sun": (-0.45, 0.6, 0.65), "bright": 1.0 if DAY else 0.86, "warm": "#FFF4E0" if DAY else "#E0D8FF"}), None, 4)
    SN.append((p_, c_ > 0.5))
sheet = Sheet([(pic, mask), OPEN, SHUT], 84)
toys = Sheet(SN, 44)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
layers += showing(shot, sheet, PUFF, 3, (0, 0), (0.55, 1), (0.95, 0), (1, 0))
layers += showing(shot, sheet, SHUT, 6, (0, 0), (0.24, 1), (0.27, 0), (1, 0))
# ---- four rows sway; the frog shoots when the row is in the middle of its way
COLS, ROWS = (-114, -38, 38, 114), (-374, -322, -270, -218)
HIT = [(3.0, 1, 2), (9.0, 2, 1), (15.0, 3, 3), (21.0, 0, 0)]     # when, which row, which column
mx, my = shot.spot(0, 0.82, 0.42)
kit.OWN.update(["#F0607A", "#FF90A0", "#C83A5A"])
eaten = {(r, c): t for t, r, c in HIT}
open_ = [(0, 0)]
for t, r, c in HIT:
    open_ += [(round((t - 0.16) / 24, 5), 1), (round((t + 0.42) / 24, 5), 0)]
open_.append((1, 0))
layers += showing(shot, sheet, OPEN, 24, *open_, depth=0.42)
for t, r, c in HIT:
    dx, dy = (COLS[c] - mx) / C, (ROWS[r] - my) / C
    for k, f in enumerate((0.36, 0.70, 1.0)):
        x1, y1 = dx * f, dy * f
        w, h = int(abs(x1)) + 9, int(abs(y1)) + 8
        g = [["."] * w for _ in range(h)]
        ox = 4 + max(0, -x1)
        n = int(math.hypot(x1, y1) * 1.5)
        for i in range(n + 1):
            u, v = ox + x1 * i / n, h - 4 + y1 * i / n
            rr = 3.0 if i > n - 6 else 1.6
            for a in range(int(u - rr), int(u + rr) + 2):
                for b in range(int(v - rr), int(v + rr) + 2):
                    if 0 <= a < w and 0 <= b < h and math.hypot(a - u, b - v) <= rr:
                        g[b][a] = "a" if a - u < -0.6 else "c" if a - u > 1.0 else "b"
        a0 = [(t - 0.12 + 0.06 * k, 1), (t - 0.06 + 0.06 * k, 0)] if k < 2 else [(t, 1), (t + 0.10, 0)]
        b0 = [(t + 0.10 + 0.10 * (1 - k), 1), (t + 0.20 + 0.10 * (1 - k), 0)] if k < 2 else []
        ks = [(0, 0)] + [(round(q / 24, 5), v) for q, v in a0 + b0] + [(1, 0)]
        layers.append(pixels(["".join(q) for q in g], {"a": "#FF90A0", "b": "#F0607A", "c": "#C83A5A"}, C, 0.5, AT, (round(mx - ox * C, 1), round(my - (h - 4) * C, 1)), (0, 0), moves=[move("alpha", 24, *ks, ease="step")]))
sway = [move("x", 12, -30, 30, -30), move("y", 6, 0, 5, 0)]
for r in range(4):
    for c in range(4):
        mv = [move("x", 12, -30, 30, -30), move("turn", 6, -5, 5, -5, phase=((r + c) % 2) * 0.5)]
        if (r, c) in eaten:
            t = eaten[(r, c)] / 24
            q = lambda s_: round(t + s_ / 24, 5)
            X, Y = round(mx - COLS[c], 1), round(my - ROWS[r], 1)
            mv += [move("x", 24, (0, 0), (q(0.10), 0), (q(0.34), X), (q(0.9), X), (q(1.0), 0), (1, 0), ease="line"), move("y", 24, (0, 0), (q(0.10), 0), (q(0.34), Y), (q(0.9), Y), (q(1.0), 0), (1, 0), ease="line"),
                   move("scale", 24, (0, 1), (q(0.10), 1), (q(0.36), 0.45), (q(0.9), 0.2), (q(1.9), 0.2), (q(2.6), 1), (1, 1)), move("alpha", 24, (0, 1), (q(0.36), 0), (q(1.9), 1), (1, 1), ease="step")]
        layers.append(lone(toys.rows(*SN[r]), toys.ink, C, 0.55, AT, (COLS[c], ROWS[r]), (0.5, 0.5), moves=mv))
kit.OWN.update(["#FFF0A0", "#C8FF90"])
layers += rise(AT, (0, 10), C, 9, 340, 180, ("#FFF0A0", "#C8FF90"), every=12, seed=4, size=(0.9, 1.3), most=0.9 if not DAY else 0.4)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-3:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#5E86D0", "#8AA0DC", "#C8B4D0", "#F8C8A0"] if DAY else ["#141040", "#24205E", "#3E3280", "#6A4A98"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.35, 0.55, 0.72], L, still=1.4)
