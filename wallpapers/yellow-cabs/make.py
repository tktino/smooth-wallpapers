"""Writes live.json: The sun stands exactly at the end of a long avenue; yellow cabs come and go between old brick houses with water tanks on their roofs. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#FFD890"), (0.25, "#FFA878"), (0.6, "#E08AA0"), (1, "#8A78C0")]) if DAY else fade([(0, "#7A4A88"), (0.4, "#342C70"), (1, "#121440")])
LIGHT = dict(sun=(0.03, 0.16, -0.99), warm="#FFC078" if DAY else "#7A80E0", bright=1.15 if DAY else 0.30, cool="#B090C8" if DAY else "#4A4898", dim=0.86 if DAY else 0.70)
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

AT = (0.5, 0.665)
shot = Shot(AT, (0, 1.9, 16), 0, 36, 168, 164, wide=420)
C = shot.cell
F_ = 36 * 16                                                     # pixels for a metre, one metre away
HOR = 1.9 * 36
CAP = 82                                                         # so many pixels over the horizon the houses may reach
WALLM, ROAD, WALK, TANK, LAMPM, IRON, AWN, SHOP, TREEM, POLE, SIGNAL, LENS, HYD = range(13)
HX = 4.6
r_ = np.random.RandomState(14)
BLD = []
for s in (-1, 1):
    z = 6.0
    i = 0
    while z > -120:
        w = r_.uniform(3.6, 5.6) * (1 + max(0, -z) / 40)
        dist = 16 - z
        h = 1.9 + CAP * dist / F_ * r_.uniform(0.62, 0.97)
        BLD.append((s, z - w, z, h, i, r_.rand()))
        z -= w + (3.2 if i % 4 == 3 else 0.03)                   # a side street after four houses
        i += 1
WALLC = ["#A85A42", "#8A4438", "#C08A68", "#9A6A58", "#7A4A50", "#B87858", "#D0A888", "#6A4448"]
TREES = [(-3.72, 1.2), (3.72, -2.6), (-3.72, -9.5), (3.72, -14.0), (-3.72, -21.0), (3.72, -27.0)]


def parts(x, y, z):
    ax = np.abs(x)
    w = t_ = i_ = a_ = s_ = None
    m = lambda a, b: b if a is None else np.minimum(a, b)
    for (s, z0, z1, h, i, k) in BLD:
        X = x * s - HX
        Z = z - (z0 + z1) / 2
        hd = (z1 - z0) / 2
        e = np.maximum(np.maximum(-X, np.abs(Z) - hd), np.maximum(y - h, X - 9))
        co = np.maximum(np.maximum(np.abs(X + 0.02) - 0.20, np.abs(Z) - hd - 0.02), np.abs(y - h + 0.08) - 0.12)
        w = m(w, np.minimum(e, co))
        if i % 3 == 1 and z1 > -60:                              # a tank for water on legs
            q = np.hypot(X - 1.1, Z)
            tk = np.minimum(np.maximum(q - 0.55, np.abs(y - h - 0.95) - 0.45), np.maximum(q - 0.62 + (y - h - 1.4) * 1.5, np.abs(y - h - 1.62) - 0.22) * 0.6)
            lg = np.maximum(np.maximum(np.abs(np.abs(X - 1.1) - 0.36), np.abs(np.abs(Z) - 0.36)) - 0.04, np.abs(y - h - 0.25) - 0.30)
            t_ = m(t_, np.minimum(tk, lg))
        if z1 > -32:
            # iron stairs on the front, every second house
            if i % 2 == 0:
                for f in range(1, int((h - 1.9) / 1.25) + 1):
                    yy = 1.15 + f * 1.25 - 0.45
                    pl = box(X + 0.28, y - yy, Z, 0.26, 0.022, 0.80)
                    rl = np.maximum(np.maximum(np.minimum(np.abs(X + 0.53) - 0.018, 9), np.abs(Z) - 0.80), np.minimum(np.abs(np.abs(y - yy - 0.21) - 0.18) - 0.016, np.maximum(np.abs(np.modf(np.abs(Z) / 0.16 + 0.5)[0] - 0.5) * 0.16 - 0.012, np.abs(y - yy - 0.2) - 0.2)))
                    st = np.maximum(np.abs((Z / 1.15) * 1.0 + (y - yy - 0.62) * (1 if f % 2 else -1)) - 0.035, np.maximum(np.abs(X + 0.36) - 0.12, np.maximum(np.abs(Z) - 0.68, np.abs(y - yy - 0.62) - 0.62)))
                    i_ = m(i_, np.minimum(np.minimum(pl, rl), st * 0.7))
            # a shop below with its awning
            a_ = m(a_, np.maximum(np.maximum(np.abs(X + 0.42) - 0.45, np.abs(Z) - hd * 0.80), np.abs(y - 1.42 + 0.0 - 0.36 * (X + 0.42)) - 0.03))
            s_ = m(s_, box(X + 0.01, y - 0.68, Z, 0.05, 0.52, hd * 0.78))
    end = box(x, y - 0.5, z + 124, 40, 0.55, 1)
    yield np.minimum(w, end), WALLM
    yield t_, TANK
    yield i_, IRON
    yield a_, AWN
    yield s_, SHOP
    yield y, ROAD
    yield np.maximum(np.maximum(3.05 - ax, y - 0.12), ax - 20) - 0.01, WALK
    p = g = None
    for i, z0 in enumerate((4.2, -6.0, -17.0, -30.0)):
        for s in (-1, 1):
            X, Z = x * s - 3.35, z - z0 - 1.7 * (s > 0)
            q = np.hypot(X, Z)
            e = np.min([np.maximum(q - 0.045 - 0.05 * np.exp(-np.clip(y, 0, 9) * 3), np.abs(y - 1.25) - 1.25), stick(X, y, Z, (0, 2.45, 0), (-0.55, 2.62, 0), 0.03), box(X + 0.68, y - 2.62, Z, 0.17, 0.05, 0.08, 0.02)], 0)
            p = m(p, e)
            g = m(g, box(X + 0.68, y - 2.56, Z, 0.13, 0.03, 0.06))
    # the signal: a pole with an arm over the street
    X, Z = x - 3.3, z - 1.4
    p = np.min([p, np.maximum(np.hypot(X, Z) - 0.055, np.abs(y - 1.45) - 1.45), stick(x, y, z, (3.3, 2.72, 1.4), (1.45, 2.92, 1.4), 0.035, 0.025)], 0)
    yield p, POLE
    yield g, LAMPM
    yield np.minimum(box(x - 1.55, y - 2.55, z - 1.4, 0.115, 0.30, 0.09, 0.02), box(x - 3.18, y - 1.95, z - 1.4, 0.10, 0.28, 0.09, 0.02)), SIGNAL
    yield np.min([np.maximum(np.hypot(x - u, y - v - 0.185 * k) - 0.068, np.abs(z - 1.50) - 0.02) for u, v in ((1.55, 2.55), (3.18, 1.95)) for k in (-1, 0, 1)], 0), LENS
    f = tr = None
    for j, (u, c) in enumerate(TREES):
        X, Z = x - u, z - c
        tr = m(tr, stick(X, y, Z, (0, 0, 0), (0.04, 1.35, 0), 0.07, 0.045))
        b = np.min([ball(X - 0.30 * math.cos(q * 2.4 + j), y - 1.72 - 0.34 * math.sin(q * 1.9), Z - 0.30 * math.sin(q * 2.4), 0.36, 0.30, 0.36) for q in range(6)], 0)
        f = m(f, b)
    yield (f + 0.05 * np.sin(x * 17) * np.sin(y * 17) * np.sin(z * 17)) * 0.8, TREEM
    yield tr, HYD
    X, Z = x + 3.30, z - 7.4
    q = np.hypot(X, Z)
    yield np.min([np.maximum(q - 0.10, np.abs(y - 0.34) - 0.24), ball(X, y - 0.60, Z, 0.11, 0.10, 0.11), np.maximum(np.hypot(y - 0.42, Z) - 0.05, np.abs(X) - 0.17), np.maximum(q - 0.14, np.abs(y - 0.16) - 0.03)], 0), HYD


def build(s):
    sig = s.get("sig", 0)                                        # 0 green, 1 yellow, 2 red
    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#A85A42", "#5A5668", "#A8A0A8", "#7A5240", "#FFF0C8", "#2A2830", "#C83A40", "#FFD890", "#6A9A48", "#3A3E4C", "#2E3440", "#202028", "#D8483A")])[m].copy()
        emit = np.zeros_like(base)
        gloss = np.full(len(p), 0.06, F)
        k_ = rough(x * 1.6, y * 1.6, z * 1.6, 3)
        w = m == WALLM
        for (s, z0, z1, h, i, k) in BLD:
            t = w & (x * s > 0) & (z > z0 - 0.03) & (z < z1 + 0.03)
            if not t.any():
                continue
            c = rgb(WALLC[(i * 3 + (s > 0) * 2) % 8])
            u = np.where(np.abs(n[:, 0]) > 0.5, z - (z0 + z1) / 2, np.abs(x) - HX - 1)
            row = np.floor(y / 0.09)
            br = (np.modf(np.abs(y / 0.09))[0] < 0.18) | (np.modf(np.abs(u / 0.24 + 0.5 * (row % 2)) + 40)[0] < 0.07)
            q = c * (0.74 + 0.34 * k_ + 0.14 * chance(np.floor(u / 0.24 + 0.5 * (row % 2)), row))[:, None]
            q = np.where((br & (z > -14))[:, None], q * 0.80, q)
            hw = (z1 - z0) / 2
            n_ = max(2, round(hw * 2 / 1.15))
            st = 2 * hw * 0.92 / n_
            a = (u + hw * 0.92) / st
            ia = np.floor(a)
            a = (a - ia - 0.5) * st
            fl = np.floor((y - 1.65) / 1.25)
            b = (y - 1.65) / 1.25 - fl
            win = (np.abs(a) < 0.27) & (b > 0.12) & (b < 0.78) & (fl >= 0) & (y < h - 0.42)
            gl = win & (np.abs(a) < 0.225) & (b > 0.16) & (b < 0.74) & (np.abs(b - 0.46) > 0.02)
            lin = (np.abs(a) < 0.33) & (((b > 0.78) & (b < 0.86)) | ((b > 0.06) & (b < 0.12))) & (fl >= 0) & (y < h - 0.42)
            q = np.where((lin | (y > h - 0.24))[:, None], np.clip(c * 1.1 + 0.18, 0, 1), q)
            q = np.where(win[:, None], rgb("#F0E0D0") * 0.7, q)
            on = gl & (chance(ia, fl, i * 7.0 + s) < (0.34 if DAY else 0.56))
            q = np.where(gl[:, None], rgb("#6A5A80" if DAY else "#1E2248"), q)
            base[t] = q[t]
            emit[t & on] = rgb("#FFC060") * (0.60 if DAY else 0.90)
            gloss[t & gl] = 0.6
        t = m == ROAD
        r = rough(x * 2.2, z * 0.8, 0.0, 4)
        c = mix(rgb("#5A5264"), rgb("#7A7080"), r) * (0.94 + 0.12 * chance(np.floor(x * 18), np.floor(z * 18)))[:, None]
        cr = np.abs(rough(x * 0.7, z * 0.35, 5.0, 3) - 0.5) < 0.006
        c = np.where(cr[:, None], c * 0.7, c)
        zeb = (z > 2.2) & (z < 4.0) & (np.modf(np.abs(x / 0.62) + 0.25)[0] < 0.5) & (np.abs(x) < 2.95)
        stop = (np.abs(z - 1.86) < 0.10) & (np.abs(x) < 2.95)
        c = np.where((zeb | stop)[:, None], rgb("#F4ECE0") * (0.8 + 0.25 * r)[:, None], c)
        mh = np.hypot(x + 1.35, z - 6.0)
        c = np.where((mh < 0.36)[:, None], np.where(((np.modf(np.abs(x * 9) + 0.5)[0] < 0.4) | (mh > 0.31))[:, None], rgb("#3A3644"), rgb("#5A5460")), c)
        sun_ = np.exp(-(x / 1.5) ** 2) * np.clip(1.0 - (z + 10) / 26, 0, 1)
        base[t] = c[t]
        if DAY:
            emit[t] = (rgb("#FFB060") * (0.55 * sun_ * (0.6 + 0.6 * r))[:, None] + c * 0.20)[t]
        t = m == WALK
        j = (np.modf(np.abs(x / 0.8) + 0.2)[0] < 0.03) | (np.modf(np.abs(z / 0.9) + 60)[0] < 0.03)
        base[t] = np.where(j[:, None], rgb("#7A7480"), rgb("#B0A6AC") * (0.85 + 0.25 * k_)[:, None])[t]
        t = m == AWN
        st = np.modf(np.abs(z / 0.36) + 60)[0] < 0.5
        hue = np.stack([rgb(q) for q in ("#C83A40", "#2E7A5A", "#2E5A98", "#D88A30")])[(np.floor(np.abs(z + 200) / 5.1) % 4).astype(int)]
        base[t] = np.where(st[:, None], rgb("#F8EEDC"), hue)[t]
        t = m == SHOP
        mu = np.abs(np.modf(np.abs(z / 0.75) + 60)[0] - 0.5) > 0.45
        it = chance(np.floor(z / 0.2), np.floor(y / 0.25))
        g = np.where((it < 0.4)[:, None], np.stack([rgb(q) for q in ("#E87A4A", "#A8C870", "#D85A6A", "#F0D8A8")])[(chance(np.floor(z / 0.2), 2.0) * 3.99).astype(int)] * 0.8, rgb("#FFD890"))
        base[t] = np.where(mu[:, None], rgb("#4A3A38"), g)[t]
        emit[t & ~mu] = g[t & ~mu] * (0.50 if DAY else 0.90)
        t = m == TANK
        base[t] = np.where((np.modf(np.abs(np.arctan2(z, x) * 60))[0] < 0.2)[:, None], base * 0.7, base * (0.8 + 0.4 * k_)[:, None])[t]
        t = m == LAMPM
        emit[t] = rgb("#FFE8B0") * (0.5 if DAY else 1.2)
        t = m == SIGNAL
        base[t] = rgb("#E8A828")
        t = m == LENS
        v = np.where(x < 2.4, (y - 2.55) / 0.185, (y - 1.95) / 0.185)
        k = np.round(v).astype(int)                              # 1 the red one on top, 0 yellow, -1 green
        for q, c, s0 in ((1, "#FF4A3A", 2), (0, "#FFC83A", 1), (-1, "#4AE88A", 0)):
            f = t & (k == q)
            base[f] = rgb(c) * 0.25
            if sig == s0:
                emit[f] = rgb(c) * 1.15
        t = (m == TREEM) | (m == HYD)
        base[t] *= (0.65 + 0.7 * rough(x * 6, y * 6, z * 6, 2))[t][:, None]
        base[(m == HYD) & (z < 6)] = rgb("#5A4038")
        return dict(base=base, emit=emit, gloss=gloss, thin=np.where(m == TREEM, 0.8, 0))
    lamps = [] if DAY else [((s * 2.7, 2.4, z0 + 1.7 * (s > 0)), "#FFC878", 1.0) for z0 in (4.2, -6.0, -17.0) for s in (-1, 1)]
    return Scene(parts, surface, [((-15, -0.02, -126), (15, 22, -30)), ((-15, -0.02, -30), (15, 11.0, 13.0))], SKY_, lamps=lamps, **LIGHT)


def far_back(o, d):
    """The sun on the street, or the moon there; and houses far away in the haze."""
    x, y, ok = far_away(d)
    q = np.hypot(x, y - 3.9)
    out = []
    if DAY:
        out.append((far(np.broadcast_to(rgb("#FFDCA0") * 1.15, (len(x), 3))), ok & (q < 5.6)))
        out.append((far(np.broadcast_to(rgb("#FFF4C8") * 1.6, (len(x), 3))), ok & (q < 4.4)))
    else:
        out.append((far(mix(rgb("#F8F0FF"), rgb("#D0C8F0"), np.clip(rough(x * 0.8, y * 0.8, 0.0, 3) * 2 - 0.6, 0, 1)) * V(8.0, 5.6, 2.5)), ok & (q < 3.4)))
    return layer(out)


pic, cover, _ = shot.take(build({}), far_back)
mask = cover > 0.5
SIG = [changed(shot, build(dict(sig=k)), pic, mask, far_back) for k in (1, 2)]


# ---- the cabs: a plain sedan of no make, in yellow, with a lit sign on its roof
BODY, GLAS, TIRE, HEAD, TAIL, CHROME, SGN, DARK = range(8)
def cab(x, y, z):
    ax = np.abs(x)
    low = box(x, y - 0.50, z, 0.88 - 0.06 * np.clip(y - 0.55, 0, 1), 0.27, 2.10, 0.12)
    arch = np.hypot(y - 0.31, np.abs(z) - 1.30) - 0.38
    yield np.maximum(low, -np.maximum(arch, 0.66 - ax)), BODY
    t = np.clip((y - 0.74) / 0.52, 0, 1)
    cab_ = np.maximum(np.maximum(ax - 0.78 + 0.16 * t, np.abs(z + 0.15) - 1.22 + 0.55 * t), np.abs(y - 1.0) - 0.27) * 0.85 - 0.02
    yield cab_, GLAS
    fr = np.maximum(np.maximum(ax - 0.65, np.abs(z + 0.15) - 0.70), np.abs(y - 1.28) - 0.025) - 0.025
    pil = np.maximum(np.maximum(np.abs(ax - 0.78 + 0.16 * t) - 0.05, np.abs(np.abs(z + 0.15) - 1.22 + 0.55 * t) - 0.06), np.abs(y - 1.0) - 0.27)
    yield np.minimum(fr, pil * 0.85), BODY
    yield np.maximum(np.hypot(y - 0.31, np.abs(z) - 1.30) - 0.31, np.abs(ax - 0.76) - 0.12), TIRE
    yield ball(ax - 0.60, y - 0.56, z - 2.06, 0.16, 0.10, 0.07), HEAD
    yield box(ax - 0.62, y - 0.60, z + 2.08, 0.18, 0.075, 0.04, 0.02), TAIL
    yield np.minimum(box(x, y - 0.33, np.abs(z) - 2.12, 0.86, 0.055, 0.06, 0.03), box(ax - 0.90, y - 0.84, z - 0.75, 0.08, 0.06, 0.05, 0.02)), CHROME
    yield box(x, y - 1.41, z + 0.10, 0.27, 0.085, 0.09, 0.03), SGN
    yield np.minimum(box(x, y - 0.50, z - 2.09, 0.36, 0.075, 0.04, 0.01), box(x, y - 0.52, z + 2.10, 0.20, 0.06, 0.03, 0.01)), DARK
def cabc(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#FFC020", "#3A3450", "#1C1A24", "#FFF8E0", "#D8283A", "#D0CCD8", "#FFF8E8", "#2A2630")])[m].copy()
    ck = (m == BODY) & (np.abs(y - 0.62) < 0.045) & (np.abs(n[:, 0]) > 0.6) & (np.modf(np.abs(z / 0.18))[0] < 0.5)
    base[ck] = rgb("#2A2630")
    emit = np.zeros_like(base)
    emit[m == HEAD] = rgb("#FFF4D0") * 1.2
    emit[m == TAIL] = rgb("#FF4A4A") * (0.7 if DAY else 1.0)
    emit[m == SGN] = rgb("#FFF4D0") * (0.7 if DAY else 1.1)
    sl = (m == GLAS) & (np.abs(np.modf(np.abs((x + y * 0.8) * 1.4) + 0.2)[0] - 0.5) < 0.10)
    base[sl] = rgb("#8A7AA0")
    wh = (m == TIRE) & (np.hypot(y - 0.31, np.abs(z) - 1.30) < 0.17)
    base[wh] = rgb("#C8C4D0")
    return dict(base=base, emit=emit, gloss=np.where((m == BODY) | (m == GLAS), 0.7, 0.2))
def shoot(front, side):
    """The cab as one sees it from the middle of the street, on our left or right; drawn large, so it can get small."""
    s_ = Shot(AT, (-side * 1.75, 1.75, 7.2 + 2.1), 0, 46, 66, 14, wide=112)
    def q(x, y, z):
        yield from (cab(x, y, z) if front else cab(-x, y, -z))
    def f(p, n, m):
        return cabc(p, n, m) if front else cabc(p * V(-1, 1, -1), n * V(-1, 1, -1), m)
    a, b, _ = s_.take(Scene(q, f, [((-1.02, 0, -2.25), (1.02, 1.55, 2.25))], SKY_, **{**LIGHT, "sun": (0.35 * side, 0.55, 0.76), "bright": 0.95 if DAY else 0.72, "warm": "#FFE4C0" if DAY else "#D0C8F0"}), None, 4)
    return a, b > 0.5, s_.hold
FR, RE = shoot(True, -1), shoot(False, 1)
sheet = Sheet([(pic, mask), *SIG], 88)
toys = Sheet([FR[:2], RE[:2]], 48)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
layers = [] if DAY else [*stars(50, 6, 0.30)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the signal: green, yellow, red, and again; cabs of our side stop while it is red
layers += showing(shot, sheet, SIG[0], 24, (0, 0), (0.46, 1), (0.50, 0), (1, 0), depth=0.62)
layers += showing(shot, sheet, SIG[1], 24, (0, 0), (0.50, 1), (0.92, 0), (1, 0), depth=0.62)
# ---- they drive: a place on the street for each moment, then its place on the screen
def ride(sheet_, pic_, x, ways, phase, every=24):
    """ways: (time 0..1, z)."""
    n_ = 26
    ts, zz = [w[0] for w in ways], [w[1] for w in ways]
    tt = sorted({round(ts[0] + (ts[-1] - ts[0]) * i / n_, 4) for i in range(n_ + 1)} | set(ts))
    kx, ky, ks = [], [], []
    for t in tt:
        z = float(np.interp(t, ts, zz))
        d = 16 - z
        kx.append((t, round(x * F_ / d * C, 1))); ky.append((t, round((1.9 * F_ / d - HOR) * C, 1))); ks.append((t, round(F_ / d / 46 * 0.98, 3)))
    if tt[-1] < 1:
        for k in (kx, ky, ks):
            k.append((1, k[-1][1]))
    al = [(0, 0), (0.02, 1), (round(ts[-1] - 0.004, 4), 1), (ts[-1], 0)] + ([(1, 0)] if ts[-1] < 1 else [])
    mv = [move("x", every, *kx, phase=phase, ease="line"), move("y", every, *ky, phase=phase, ease="line"), move("scale", every, *ks, phase=phase, ease="line"), move("alpha", every, *al, phase=phase)]
    return mv
kit.OWN.add("#241C30")
SHD = ["".join("x" if ((i - 49.5) / 50) ** 2 + ((j - 6) / 6.4) ** 2 < 1 else "." for i in range(100)) for j in range(13)]
def car(which, x, ways, phase, depth):
    mv = ride(None, None, x, ways, phase)
    a = pixels(SHD, {"x": "#241C30"}, C, depth, AT, (0, 0), alpha=0.5, moves=mv)
    b = lone(toys.rows(*which[:2]), toys.ink, C, depth + 0.01, AT, (0, 0), which[2], moves=mv)
    return [a, b]
# towards us, on the left: one after the other, far away first
cars = []
for i, ph in enumerate((0.0, 0.19, 0.43, 0.71)):
    cars.append((ph, car(FR, -1.45, [(0, -95), (0.36, 12.2)], ph, 0.5)))
layers += [q for _, c in sorted(cars, key=lambda v: v[0]) for q in c]
# away from us, on the right; one waits at the line until the light is green
go = [(0, 11.8), (0.10, 5.6), (0.16, 4.05), (0.40, 4.05), (0.46, 1.0), (0.60, -28), (0.80, -95)]
far1 = [(0, 11.8), (0.12, -8), (0.40, -95)]
layers += car(RE, 1.45, far1, 0.62, 0.46)
layers += car(RE, 1.45, go, (1 - 0.56) % 1, 0.52)
# steam from the lid in the street
sx, sy = shot.spot(-1.35, 0, 6.0)
stc = "#FFE4C8" if DAY else "#8A80B8"
kit.OWN.add(stc)
PF = ["..xx..x...", ".xxxxxxx..", "xxxxxxxxx.", "xxxxxxxxxx", ".xxxxxxxx.", "..xxx.xx.."]
for i in range(5):
    layers.append(pixels(PF, {"x": stc}, C * 1.2, 0.58, AT, (round(sx, 1), round(sy, 1)), moves=[move("y", 6, 0, -92, phase=i / 5, ease="line"), move("x", 6, (0, 0), (0.4, 5), (1, 22), phase=i / 5), move("scale", 6, 0.4, 2.3, phase=i / 5, ease="line"), move("alpha", 6, (0, 0), (0.15, 0.42), (0.6, 0.20), (1, 0), phase=i / 5)]))
if DAY:
    layers += halo(AT, [(0, round(-HOR * C - 14, 1), 130)], "#FFD890", 0.34, every=12, depth=0.31, levels=5)
# birds that turn over the roofs
BD = [["b...b", ".b.b.", "..b.."], [".....", "bb.bb", "..b.."]]
bc = "#5A3A58" if DAY else "#0E0E30"
kit.OWN.add(bc)
for i in range(4):
    way = along(24, lambda t, i=i: (round(52 * math.cos(2 * math.pi * t) + 10 * i, 1), round(-226 + 11 * math.sin(4 * math.pi * t + i) + 6 * (i % 2), 1)), 18, phase=i * 0.05, turn=False)
    for q in range(2):
        layers.append(pixels(BD[q], {"b": bc}, C, 0.34, AT, (0, 0), moves=[*way, dict(takes_turns(0.75, 2, q), phase=i * 0.25)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#8678BE", "#B484B0", "#E89090", "#FFB880"] if DAY else ["#10123A", "#26246A", "#4A3A80", "#7A4A88"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.44, 0.58], L, still=2.4)
