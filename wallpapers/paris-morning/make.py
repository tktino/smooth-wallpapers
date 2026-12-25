"""Writes live.json: Zinc roofs with rows of clay chimneys in the first light; an iron tower behind them, a striped balloon passes, a cat walks the ridge. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#FFE0C0"), (0.35, "#F4C8D0"), (1, "#A8B8E8")]) if DAY else fade([(0, "#5A4A88"), (0.4, "#2A2E70"), (1, "#101644")])
LIGHT = dict(sun=(-0.62, 0.34, 0.70), warm="#FFDCB0" if DAY else "#94A0F0", bright=1.12 if DAY else 0.46, cool="#A8B0E0" if DAY else "#4A54A8", dim=0.72)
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

AT = (0.5, 0.85)
shot = Shot(AT, (0, 7.6, 30), 0, 15.5, 160, 76, wide=486)
C = shot.cell
STONE, ZINC, POT, CHIM, GLASSM, IRON, DORM, FLOWER, AERIAL = range(9)
# rows of houses, the nearest last: z of the front, height of the walls, deep, moved sideways
ROWS = [(-24, 3.4, 6.0, 0.0), (-13, 3.6, 6.0, 2.6), (-3.0, 3.2, 6.0, 1.0), (6.2, 2.2, 6.0, -1.4), (14.6, 0.4, 5.6, 0.8)]
HOUSES = []
r_ = np.random.RandomState(21)
for k, (z0, h, deep, off) in enumerate(ROWS):
    half_ = (30, 23, 17, 12, 8)[k]
    x = -half_ + off
    i = 0
    while x < half_:
        w = r_.uniform(3.6, 5.6)
        HOUSES.append((x + w / 2, w / 2 - 0.04, z0 - deep / 2, deep / 2, h + (r_.uniform(-0.5, 0.6) if k != 3 else 0.0 * r_.rand()), k, i, r_.rand()))
        x += w
        i += 1


def parts(x, y, z):
    w = r = p = c = d = g = f = i_ = None
    for (u, hw, v, hd, h, k, i, q) in HOUSES:
        X, Z = x - u, z - v
        far_ = np.maximum(np.abs(X) - hw - 1.2, np.maximum(np.abs(Z) - hd - 1.2, y - h - 5.0))
        nr = far_ < 0.4
        o = {n_: np.where(nr, 9.0, far_ + 0.5).astype(F) for n_ in "wrpcdgfi"}
        if nr.any():
            X, Z, Y = X[nr], Z[nr], y[nr]
            az = np.abs(Z)
            o["w"][nr] = box(X, Y - h / 2 + 2, Z, hw, h / 2 + 2, hd)
            # a steep lower slope, then a flat one
            t = Y - h
            s1 = np.maximum((az - hd + 0.06) * 0.95 + (t - 0.0) * 0.26, np.maximum(-t, t - 1.75))
            s2 = np.maximum((az - hd + 0.55) * 0.34 + (t - 1.75) * 0.94, 1.6 - t)
            ro = np.maximum(np.minimum(s1, s2), np.abs(X) - hw)
            gut = np.maximum(np.hypot(az - hd - 0.05, t - 0.02) - 0.10, np.abs(X) - hw)
            seam = np.maximum(np.hypot(az - hd + 0.52, t - 1.76) - 0.06, np.abs(X) - hw)
            o["r"][nr] = np.minimum(np.minimum(ro, gut), seam) * 0.9
            # a wall of chimneys between the houses, with clay pots in a row
            cw = np.maximum(np.abs(np.abs(X) - hw) - 0.20, np.maximum(az - hd * 0.62, np.abs(t - 1.7) - 1.65 - 0.35 * (i % 2)))
            o["c"][nr] = cw
            top = 3.35 + 0.35 * (i % 2)
            sp_ = 0.42
            cz = np.clip(np.round(Z / sp_), -3 - (i % 2), 3) * sp_
            ph = 0.42 + 0.14 * np.sin(cz * 9 + i)
            rr = np.hypot(np.abs(X) - hw, Z - cz)
            o["p"][nr] = np.maximum(rr - 0.115 - 0.03 * np.clip(0.2 - (t - top), 0, 1), np.abs(t - top - ph / 2 + 0.05) - ph / 2 - 0.05) * 0.9
            # windows in the slope
            n_ = 2 if hw < 2.3 else 3
            st = 2 * hw * 0.80 / n_
            cx = np.clip(np.round(X / st - 0.5 * (n_ % 2 == 0)), -(n_ // 2) - 0, n_ // 2 - (n_ % 2 == 0)) * st + 0.5 * st * (n_ % 2 == 0)
            do = np.maximum(np.maximum(np.abs(X - cx) - 0.40, np.abs(t - 0.74) - 0.62 + 0.22 * ((X - cx) / 0.40) ** 2), np.abs(Z - hd + 0.40) - 0.42)
            o["d"][nr] = do - 0.02
            o["g"][nr] = np.maximum(np.maximum(np.abs(X - cx) - 0.27, np.abs(t - 0.70) - 0.44), np.abs(Z - hd - 0.02) - 0.035)
            # balconies of iron and boxes with flowers
            ba = np.maximum(np.maximum(np.abs(Z - hd - 0.30) - 0.02, np.abs(X) - hw + 0.1), np.maximum(np.minimum(np.abs(np.modf(np.abs(X) / 0.16 + 0.5)[0] - 0.5) * 0.16 - 0.016, np.abs(np.abs(t + 0.32) - 0.24) - 0.02), np.abs(t + 0.32) - 0.26))
            slab = box(X, t + 0.62, Z - hd - 0.16, hw - 0.05, 0.05, 0.20)
            o["i"][nr] = ba * 0.8 if k > 1 else np.full(X.shape, 9.0, F)
            o["w"][nr] = np.minimum(o["w"][nr], slab)
            if k > 2:
                fb = box(X - cx, t - 0.22, Z - hd - 0.12, 0.34, 0.07, 0.10, 0.02)
                o["f"][nr] = np.minimum(fb, np.maximum(ball(X - cx, t - 0.34, Z - hd - 0.12, 0.36, 0.13, 0.14) + 0.03 * np.sin(X * 27) * np.sin(Y[...] * 27), -9)) * 0.8
        m = lambda a, b: b if a is None else np.minimum(a, b)
        w, r, p, c, d, g, f, i_ = m(w, o["w"]), m(r, o["r"]), m(p, o["p"]), m(c, o["c"]), m(d, o["d"]), m(g, o["g"]), m(f, o["f"]), m(i_, o["i"])
    yield w, STONE
    yield r, ZINC
    yield p, POT
    yield c, CHIM
    yield d, DORM
    yield g, GLASSM
    yield f, FLOWER
    yield i_, IRON


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F0DCC0", "#7C8AA8", "#D0703C", "#D8BCA0", "#8AA8C8", "#2A2E3C", "#A8B0C4", "#E85A6A", "#3A3E4C")])[m].copy()
    emit = np.zeros_like(base)
    gloss = np.where(m == GLASSM, 0.8, np.where(m == ZINC, 0.25, 0.04))
    k_ = rough(x * 2.5, y * 2.5, z * 2.5, 3)
    H = np.zeros((len(x), 5), F)
    best = np.full(len(x), 1e9, F)
    for (u, hw, v, hd, h, k, i, q) in HOUSES:
        d = np.maximum(np.abs(x - u) - hw, np.abs(z - v) - hd)
        t = d < best
        best[t] = d[t]
        H[t] = np.stack([x[t] - u, z[t] - v - hd, y[t] - h, np.full(t.sum(), i * 7 + k * 31 + 1.0), np.full(t.sum(), hw)], 1)
    X, Z, Y, id_, hw_ = H.T
    base *= (0.82 + 0.34 * k_)[:, None]
    # walls: rows of tall windows with shutters
    w = (m == STONE) & (n[:, 2] > 0.5)
    tone = np.stack([rgb(c) for c in ("#F0DCC0", "#F4D4B8", "#E8D8C8", "#F0C8A8")])[(chance(id_, 5.0) * 3.99).astype(int)]
    base[w] = (tone * (0.86 + 0.24 * k_)[:, None])[w]
    n_ = np.where(hw_ < 2.3, 3, 4)
    st = 2 * hw_ * 0.88 / n_
    a = (X + hw_ * 0.88) / st
    a = a - np.floor(a) - 0.5
    fl = np.floor((Y + 0.62) / 1.35)
    b = (Y + 0.62) / 1.35 - fl
    win = w & (np.abs(a) * st < 0.27) & (b > 0.02) & (b < 0.80) & (Y < -0.4)
    gl = win & (np.abs(a) * st > 0.02) & (np.abs(a) * st < 0.23) & (np.abs(b - 0.52) > 0.018)
    base[win] = rgb("#FFF4E4")
    k = chance(np.floor((X + hw_ * 0.88) / st), fl, id_)
    on = gl & (k < (0.10 if DAY else 0.42))
    base[gl] = rgb("#7A90B0" if DAY else "#222C58")
    emit[on] = rgb("#FFC870") * (0.45 if DAY else 0.95)
    sh = w & (np.abs(a) * st >= 0.27) & (np.abs(a) * st < 0.47) & (b > 0.02) & (b < 0.80) & (Y < -0.4) & (chance(id_, 8.0) < 0.6)
    lo = np.modf(np.abs(Y * 16))[0] < 0.35
    base[sh] = np.where(lo[:, None], rgb("#8A9AB0"), rgb("#B8C4D4"))[sh]
    co = w & (np.abs(Y + 0.13) < 0.10)
    base[co] = rgb("#FFF0DC")
    # zinc with standing seams
    t = m == ZINC
    se = np.abs(np.modf(np.abs(X / 0.46) + 40)[0] - 0.5) > 0.44
    zc = np.stack([rgb(c) for c in ("#7484A6", "#8A92AA", "#66789C")])[(chance(id_, 2.0) * 2.99).astype(int)]
    c = zc * (0.80 + 0.40 * rough(X * 1.4, Z * 1.4 + Y, id_, 3))[:, None]
    base[t] = np.where((se & (Y > 0.12))[:, None], c * 1.35, c)[t]
    # chimneys of brick and plaster
    t = m == CHIM
    row = np.floor(y / 0.15)
    br = (np.modf(np.abs(y / 0.15) + 20)[0] < 0.18) | (np.modf(np.abs(z / 0.34 + 0.5 * (row % 2)) + 30)[0] < 0.08)
    up = Y > 2.2
    base[t] = np.where((br & up)[:, None], rgb("#A87058"), np.where(up[:, None], rgb("#D08A68"), rgb("#E0C8AC")))[t] * (0.82 + 0.3 * k_[t])[:, None]
    t = m == POT
    base[t] = np.where((chance(np.floor(z / 0.42), id_) < 0.3)[:, None], rgb("#E8A070"), rgb("#C8602E"))[t]
    t = m == GLASSM
    k2 = chance(np.floor(x / 0.9), id_, 4.0) < (0.25 if DAY else 0.6)
    mu = (np.abs(np.modf(np.abs(Y * 2.3))[0] - 0.5) > 0.44)
    base[t] = rgb("#8AA0C0" if DAY else "#26305E")
    emit[t & k2 & ~mu] = rgb("#FFD080") * (0.55 if DAY else 1.0)
    base[t & mu] = rgb("#FFF4E4")
    t = m == FLOWER
    fc = np.stack([rgb(c) for c in ("#F0506A", "#FFFFFF", "#F8A0B8", "#4E9A48", "#5AA850")])[(chance(np.floor(x * 11), np.floor(y * 11), np.floor(z * 11)) * 4.99).astype(int)]
    base[t] = np.where((Y < 0.28)[:, None], rgb("#A8603A"), fc)[t]
    return dict(base=base, emit=emit, gloss=gloss)


def far_back(o, d):
    """The rest of the town as far as the hill with a white church of round domes."""
    x, y, ok = far_away(d)
    out = []
    A, B = ("#C8A8C0", "#E8C8CC") if DAY else ("#3A3878", "#4E4888")
    e = -3.6 + 4.4 * np.exp(-((x + 34) / 20) ** 2) + 0.8 * rough(x / 3, 1.0, 0.0, 3)
    out.append((far(mix(rgb(A), rgb(B), rough(x * 0.8, y * 1.2, 0.0, 3))), ok & (y < e)))
    X, Y = x + 34, y - 0.6
    dome = lambda u, r, h: (np.hypot((X - u) / r, np.maximum(Y - h, 0) / (r * 1.5)) < 1) & (Y > -2)
    ch = dome(0, 1.25, 2.6) | dome(-2.2, 0.7, 1.5) | dome(2.2, 0.7, 1.5) | ((np.abs(X) < 3.0) & (Y < 1.5) & (Y > -2)) | ((np.abs(X) < 0.16) & (Y < 5.4) & (Y > 2))
    out.append((far(mix(rgb("#FFF4E8" if DAY else "#7A78B8"), rgb("#E0C0C8" if DAY else "#4E4C90"), np.clip(X / 3 + 0.5, 0, 1))), ok & ch))
    for k, (h, s_, a, b) in enumerate(((-3.8, 1.6, "#B898B8", "#D8B4C0"), (-6.0, 2.2, "#A08CB0", "#D0A8B4")) if DAY else ((-3.8, 1.6, "#302E6A", "#3E3A7C"), (-6.0, 2.2, "#262660", "#363470"))):
        i = np.floor(x / s_)
        q = np.modf(np.abs(x / s_) + 0.0)[0]
        e = h + 1.5 * chance(i, k * 3.0) + np.where((chance(i, 7.0 + k) < 0.4) & (np.abs(q - 0.7) < 0.10), 0.8, 0)
        c = mix(rgb(a), rgb(b), 0.6 * chance(i, k) + 0.4 * rough(x * 2, y * 2, 0.0, 2))
        wi = (chance(np.floor(x * 1.9), np.floor(y * 1.6), k) < 0.16) & (y < e - 0.5)
        c = np.where(wi[:, None], rgb("#FFE0A0" if not DAY else "#F8D8B8") * (1.0 if DAY else 0.9), c)
        out.append((far(c), ok & (y < e)))
    return layer(out)


pic, cover, _ = shot.take(Scene(parts, surface, [((-31, -6, -31), (31, 9.2, 16))], SKY_, **LIGHT), far_back)
mask = cover > 0.5


# ---- the tower: iron lattice, painted finely and then made small; by night it is only a dark shape against the sky
def tower(H=150, W=76, k=5):
    yy, xx = (np.mgrid[0:H * k, 0:W * k].astype(F) + 0.5) / k
    x, y = xx - W / 2, H - yy                                    # y is up, in pixels
    t = y / H
    out = lambda t: 34.0 * np.exp(-3.35 * t) + 1.5 * (1 - t)     # half as wide as the tower
    ax = np.abs(x)
    w = out(t)
    gap = np.interp(t, [0, 0.17, 0.19, 0.38, 0.40, 1], [0.56, 0.44, 0.40, 0.25, 0.0, 0.0]) * w
    on = np.zeros_like(x, bool)
    c = np.zeros((*x.shape, 3), F)
    dark, mid, lit = (rgb("#6A4A5A"), rgb("#94687A"), rgb("#C89A98")) if DAY else (rgb("#1A1A44"), rgb("#2A2A5C"), rgb("#3E3E78"))
    leg = (ax < w) & (ax > gap) & (t < 0.965)
    lw = np.maximum(w - gap, 0.1)
    u = (ax - gap) / lw
    # bars: edges of each leg, crosses, floors
    pitch = np.where(t < 0.40, 7.5, 5.0)
    f = np.modf(y / pitch)[0]
    edge = (u < 0.9 / lw) | (u > 1 - 1.1 / lw)
    cross = (np.abs(u - f) * lw < 0.55) | (np.abs(u - 1 + f) * lw < 0.55)
    hor = np.abs(f - 0.5) * pitch > pitch / 2 - 0.40
    bar = leg & (edge | cross | hor | (t > 0.62))
    sidel = np.where((x < 0)[..., None], lit, mid)
    c[leg] = (dark * 0.92)[None]
    on |= bar
    c[bar] = sidel[bar]
    inner = leg & ~bar & (t < 0.62)
    # the arch below, platforms, the top
    q = np.hypot(x / 19.0, (y - 3) / 20.0)
    arch = (np.abs(q - 1) < 0.075) & (y > 3) & (t < 0.19)
    for a, b, g in ((0.172, 0.197, 1.10), (0.385, 0.403, 1.18), (0.925, 0.940, 1.9)):
        pl = (t > a) & (t < b) & (ax < np.maximum(out((a + b) / 2) * g, 2.4))
        on |= pl
        c[pl] = np.where(((np.modf(x / 1.6 + 50)[0] < 0.5) & (t > (a + b) / 2))[..., None], sidel, mid)[pl] * 1.05
    on |= arch
    c[arch] = mid * 1.02
    cap = ((t >= 0.94) & (t < 0.965) & (ax < 1.5)) | ((t >= 0.965) & (ax < 0.5))
    on |= cap
    c[cap] = mid
    m = on.reshape(H, k, W, k).mean((1, 3))
    s_ = inner.reshape(H, k, W, k).mean((1, 3))
    q = (c * on[..., None]).reshape(H, k, W, k, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]
    return np.clip(q, 0, 1) ** (1 / 2.2), m > 0.40


TW = tower()


# ---- the balloon with its basket, turning slowly; and the cat on the ridge
def balloon(turn):
    def q(x, y, z):
        r = np.hypot(x, z)
        yield turned_(r, y), 0
        yield box(x, y + 1.95, z, 0.24, 0.19, 0.24, 0.04), 1
        yield np.min([stick(np.abs(x), y, np.abs(z), (0.22, -1.78, 0.22), (0.42, -1.05, 0.42), 0.018)], 0), 2
        yield np.minimum(ball(x - 0.10, y + 1.62, z, 0.08, 0.10, 0.08), ball(x + 0.11, y + 1.60, z, 0.08, 0.10, 0.08)), 3
    def turned_(r, y):
        w = np.where(y > 0, np.sqrt(np.clip(1.32 ** 2 - y * y, 0, 9)), np.interp(y, [-1.35, -1.20, -0.8, -0.35, 0], [0.30, 0.42, 0.86, 1.20, 1.32]))
        return np.maximum((r - w) * 0.75, np.maximum(y - 1.32, -1.35 - y))
    def f(p, n, m):
        x, y, z = p.T
        a = np.arctan2(z, x) + math.radians(turn)
        s = np.floor(a / (math.pi / 6)) % 2 == 0
        c = np.where(s[:, None], rgb("#E8503E"), rgb("#FFF0D0"))
        c = np.where((np.abs(y + 0.05) < 0.20)[:, None], np.where((np.modf(np.abs(a * 6 / math.pi))[0] < 0.5)[:, None], rgb("#F8C040"), rgb("#2E6AA8")), c)
        base = np.where((m == 0)[:, None], c, np.stack([rgb(q_) for q_ in ("#FFFFFF", "#A87040", "#6A4A3A", "#3A2A3A")])[m])
        return dict(base=base, gloss=np.full(len(x), 0.1), emit=np.where((m == 0)[:, None], c * (0.0 if DAY else 0.30 * np.clip(0.4 - y, 0, 1))[:, None] if not DAY else c * 0, 0))
    s_ = Shot(AT, (0, -0.4, 12), 0, 19, 27, 42, 56)
    a, b, _ = s_.take(Scene(q, f, [((-1.4, -2.2, -1.4), (1.4, 1.4, 1.4))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1.0 if DAY else 1.4)}), None, 4)
    return a, b > 0.5


BA = [balloon(-t * 10) for t in range(6)]                        # a stripe and its neighbor: 60 degrees, then it looks the same


def cat(k):
    a = (0.16, 0.0, -0.16, 0.0)[k]
    def q(x, y, z):
        b = np.minimum(stick(x, y, z, (-0.42, 0.50, 0), (0.36, 0.50, 0), 0.155, 0.150), ball(x - 0.52, y - 0.68, z, 0.155, 0.145, 0.14))
        b = np.minimum(b, np.maximum(np.maximum(np.abs(np.abs(z) - 0.085) * 1.4 + (y - 0.78) * 0.7 - 0.05, 0.76 - y), np.abs(x - 0.50) - 0.04))
        for s, u in ((0.07, a), (-0.07, -a)):
            b = np.min([b, stick(x, y, z, (0.30, 0.44, s), (0.30 + u, 0.05, s), 0.062, 0.048), stick(x, y, z, (-0.38, 0.44, s), (-0.38 - u, 0.05, s), 0.068, 0.048)], 0)
        w = 0.05 * math.sin(k * math.pi / 2)
        yield np.min([b, stick(x, y, z, (-0.52, 0.56, 0), (-0.74, 0.86, 0), 0.05), stick(x, y, z, (-0.74, 0.86, 0), (-0.70 + w, 1.14, 0), 0.05, 0.04)], 0), 0
        yield np.maximum(np.hypot(x - 0.62, y - 0.71) - 0.025, np.abs(np.abs(z) - 0.07) - 0.06), 1
    s_ = Shot(AT, (0, 0.8, 12), 0, 26, 32, 2, 46)
    col = lambda p, n, m: dict(base=np.where((m == 0)[:, None], np.where(((p[:, 1] < 0.14) | ((p[:, 0] > 0.56) & (p[:, 1] < 0.66)))[:, None], rgb("#FFF4E8"), rgb("#4A4658" if DAY else "#5A5A80")), rgb("#F8D860")))
    p_, c_, _ = s_.take(Scene(q, col, [((-0.85, 0, -0.2), (0.75, 1.22, 0.2))], SKY_, **LIGHT), None, 4)
    return p_, c_ > 0.5, s_.hold


CT = [cat(k) for k in range(4)]
sheet = Sheet([(pic, mask)], 84)
toys = Sheet([TW, *BA, *[c[:2] for c in CT]], 56)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
layers = [] if DAY else [*stars(60, 8, 0.36)]
if DAY:                                                          # the sun that has just come up
    yy, xx = np.mgrid[0:58, 0:58].astype(F) - 28.5
    q = np.hypot(xx, yy)
    kit.OWN.update(["#FFF4D0", "#FFE8B0"])
    layers.append(pixels(["".join("a" if a < 20 else "b" if a < 24 else "." for a in r) for r in q], {"a": "#FFF4D0", "b": "#FFE8B0"}, C, 0.03, AT, (112, -226)))
    layers += halo(AT, [(112, -226, 120)], "#FFF0C0", 0.35, every=12, depth=0.02, levels=5)
clo, cm = puffs(300, 46, 12, *(("#FFF4E8", "#FCE0D8", "#E8C0CC") if DAY else ("#4A4A90", "#3A3A80", "#2C2C68")), many=3)
cs_ = Sheet([(clo, cm)], 12)
kit.OWN.update(cs_.ink.values())
layers += [dict(q_, moves=[move("x", 24, -10, 10, -10)]) for q_ in cs_.cut(cs_.rows(clo, cm), 2.2, 0.04, AT, (0, -268))]
hx, hy = shot.spot(-4.2, 0, -30)
layers.append(lone(toys.rows(*TW), toys.ink, C, 0.06, AT, (-46, -170), (0.5, 1)))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the balloon crosses the sky below the clock, once in 24 s, out of sight at both ends
kit_way = [move("x", 24, 480, -480, phase=0.42, ease="line"), move("y", 12, 0, -9, 0), move("turn", 12, -2, 2, -2)]
for q in range(6):
    layers.insert(-1 if False else len(layers) - 0, lone(toys.rows(*BA[q]), toys.ink, C, 0.32, AT, (0, -322), (0.5, 0.4), moves=[*kit_way, takes_turns(4, 6, q)]))
# the cat on the ridge of the nearest roof
nh = [h for h in HOUSES if h[5] == 3]
ridge_ = max(h[4] for h in nh if abs(h[0]) < 6) + 1.75
G4 = [toys.rows(*c[:2]) for c in CT]
same, rest = common(G4)
cx0, cy0 = shot.spot(0, 2.2 + 0.12, 6.35)
walk = [move("x", 24, -440, 440, phase=0.42, ease="line")]
for q in range(-1, 4):                                           # it walks along the gutter, past the windows
    layers.append(lone(same if q < 0 else rest[q], toys.ink, C, 0.4, AT, (0, round(cy0, 1)), CT[0][2], moves=walk if q < 0 else [*walk, takes_turns(1.5, 4, q)]))

# smoke from chimneys, doves that pass
from world import smoke
for i, (u, v, k) in enumerate([(h[0] + h[1], h[2], h) for h in HOUSES if h[5] in (1, 2) and abs(h[0]) < 9][:3]):
    a, b = shot.spot(u, k[4] + 3.8, v)
    layers += smoke((AT[0], AT[1]), (round(a, 1), round(b, 1)), C, "day" if DAY else "night", wind=22, high=46, n=4, every=12, depth=0.33)
WING = [["ww.........ww", ".www.....www.", "..wwwwwwwww..", "....wwwww....", ".....www....."], [".............", "......b......", "wwwwwwwwwwwww", ".www.www.www.", "....wwwww...."], [".............", ".....www.....", "..wwwwwwwww..", ".www.....www.", "ww.........ww"]]
kit.OWN.update(["#FFFFFF", "#D8D0E0"] if DAY else ["#A8B0E0", "#7A80C0"])
for i in range(3):
    mv = [move("x", 24, -440, 440, phase=round(0.10 + 0.035 * i, 3), ease="line"), move("y", 6, 0, -14, 0, phase=i * 0.3)]
    for q in range(3):
        layers.append(pixels(WING[q], {k: v for k, v in {"w": "#FFFFFF" if DAY else "#A8B0E0", "b": "#D8D0E0" if DAY else "#7A80C0"}.items() if any(k in r for r in WING[q])}, C * 0.9, 0.5, AT, (0, -128 + 15 * (i % 2)), moves=[*mv, dict(played(0.75, [0, 1, 2, 1], q), phase=round(i * 0.3, 2))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#A0B0E4", "#CCC0DC", "#F0C8D0", "#FFE0C0"] if DAY else ["#0E143E", "#20266A", "#38387E", "#5A4A88"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.44, 0.58], L, still=1.6)
