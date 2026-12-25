"""Writes live.json: Fish of many colors go about their day around a sunken castle; a treasure chest opens, lets go of its bubbles and shuts again. Run it after changing anything here, then tools/build.py."""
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

SKY_ = fade([(0, "#2A80C0"), (1, "#5AC8E8")]) if DAY else fade([(0, "#14306E"), (1, "#2A5AA0")])
AT = (0.5, 0.815)
shot = Shot(AT, (0, 2.2, 14), 0, 36, 158, 92, wide=470)
C = shot.cell
SAND, STONEM, ROOFM, DARK, CORA, CORB, CORC, KELP, SHELL, CHEST, GOLDM, ROCKM, FANM, STAR_ = range(14)
KP = [(-3.5, 0.3, 3.6, 0.0), (-3.0, -0.2, 2.9, 1.4), (-3.9, -0.6, 4.0, 2.6), (3.75, 0.6, 3.2, 0.7), (4.2, -0.2, 3.9, 2.0), (-6.0, -0.4, 3.8, 4.0), (6.4, 0.0, 3.6, 3.1), (-7.4, 0.6, 3.0, 1.0), (7.8, -0.5, 4.0, 5.0)]


def tower(x, y, z, u, w, r, h, roof):
    X, Z = x - u, z - w
    q, a = np.hypot(X, Z), np.arctan2(Z, X)
    b = np.maximum(q - r, np.abs(y - h / 2) - h / 2)
    to = np.maximum(np.maximum(np.abs(q - r - 0.02) - 0.08, np.abs(y - h - 0.05) - 0.20), -np.maximum(np.abs(np.modf(np.abs(a / (2 * math.pi) * 8) + 8)[0] - 0.5) - 0.20, h + 0.02 - y) * r)
    b = np.minimum(b, np.minimum(to, np.maximum(q - r - 0.07, np.abs(y - h + 0.12) - 0.05)))
    ro = np.maximum(q - (r + 0.16) * np.clip((h + 0.10 + roof - y) / roof, 0, 1), np.abs(y - h - 0.10 - roof / 2) - roof / 2) * 0.75 if roof else np.full(x.shape, 9.0, F)
    wi = [np.maximum(np.maximum(np.abs(X - 0.0) - 0.085, np.abs(y - v) - 0.17), np.abs(Z - r) - 0.12) for v in np.arange(0.95, h - 0.3, 0.85)]
    return b, ro, np.min(wi, 0)


def parts(x, y, z):
    yield (y - 0.12 * np.sin(x * 0.8 + 1) * np.sin(z * 0.9) - 0.06 * rough(x * 1.6, z * 1.6, 0.0, 3)) * 0.8, SAND
    T = [tower(x, y, z, 0.35, -1.0, 0.52, 1.95, 0.9), tower(x, y, z, 2.45, -1.0, 0.52, 2.35, 1.0), tower(x, y, z, 1.45, -1.7, 0.60, 3.0, 0)]
    wall = np.maximum(np.maximum(np.abs(x - 1.40) - 0.95, np.abs(z + 1.0) - 0.22), np.abs(y - 0.75) - 0.75)
    wall = np.minimum(wall, np.maximum(np.maximum(np.maximum(np.abs(x - 1.40) - 0.95, np.abs(z + 0.85) - 0.10), np.abs(y - 1.55) - 0.14), 0.09 - np.abs(np.modf(np.abs((x - 1.4) / 0.30) + 9.5)[0] - 0.5) * 0.45))
    gate = np.maximum(np.where(y > 0.62, np.hypot(x - 1.40, y - 0.62), np.abs(x - 1.40)) - 0.36, np.abs(z + 0.75) - 0.35)
    ar = np.maximum(np.maximum(np.where(y > 0.62, np.hypot(x - 1.40, y - 0.62), np.abs(x - 1.40)) - 0.47, np.abs(z + 0.74) - 0.07), -y)
    ro = rough(x * 6, y * 6, z * 6, 2)
    yield np.maximum(np.min([t[0] for t in T] + [wall, ar], 0) + 0.035 * (ro - 0.5), -np.min([gate] + [t[2] for t in T], 0)) * 0.8, STONEM
    yield np.min([t[1] for t in T], 0), ROOFM
    yield np.maximum(np.min([np.maximum(gate, z + 0.95)] + [t[2] + 0.02 for t in T], 0), -9) + 0.03, DARK
    # corals: branches, tubes, domes and a fan
    d = None
    for u, w, s, seed in ((-1.7, 0.6, 1.0, 1), (3.1, 1.2, 0.8, 5), (-5.0, 1.0, 1.1, 7), (5.4, 1.2, 1.0, 9)):
        r = np.random.RandomState(seed)
        fr = np.sqrt((x - u) ** 2 + (y - 0.6 * s) ** 2 + (z - w) ** 2) - 1.0 * s
        e = np.where(fr > 0.3, fr, 9.0).astype(F)
        nr = fr <= 0.3
        if nr.any():
            X, Y, Z = x[nr], y[nr], z[nr]
            g = np.full(X.shape, 9.0, F)
            for i in range(7):
                a = i * 0.9 + r.rand()
                p = np.array([u, 0.0, w]); q = p + np.array([math.cos(a) * 0.30, 0.50 + 0.2 * r.rand(), math.sin(a) * 0.22]) * s
                g = np.minimum(g, stick(X, Y, Z, p, q, 0.075 * s, 0.06 * s))
                for j in (-1, 1):
                    b = a + j * 0.8
                    t = q + np.array([math.cos(b) * 0.24, 0.36 + 0.2 * r.rand(), math.sin(b) * 0.18]) * s
                    g = np.minimum(g, stick(X, Y, Z, q, t, 0.058 * s, 0.045 * s))
            e[nr] = g
        d = e if d is None else np.minimum(d, e)
    yield d, CORA
    tu = [(-2.35, 1.1, 0.55, 0.13), (-2.10, 1.25, 0.80, 0.12), (-2.60, 1.25, 0.38, 0.11), (3.65, 0.9, 0.70, 0.13), (3.42, 1.05, 0.45, 0.12), (4.6, 1.5, 0.6, 0.13)]
    yield np.min([np.maximum(np.abs(np.hypot(x - u, z - w) - r * (0.75 + 0.35 * y / h)) - 0.03, np.abs(y - h / 2) - h / 2) for u, w, h, r in tu], 0) * 0.8, CORB
    do = np.min([ball(x - u, y - 0.05, z - w, r, r * 0.75, r) for u, w, r in ((-0.55, 1.5, 0.30), (-0.95, 1.75, 0.20), (2.55, 1.9, 0.26), (-4.3, 1.8, 0.35), (5.0, 2.2, 0.3))], 0)
    yield do + 0.018 * np.sin(x * 26 + 3 * np.sin(z * 14)) * np.sin(z * 26 + 3 * np.sin(y * 14)), CORC
    k = None
    for u, w, h, ph in KP:
        sw = 0.16 * np.sin(y * 1.7 + ph)
        X, Z = x - u - sw, z - w
        st = np.maximum(np.hypot(X, Z) - 0.028, np.abs(y - h / 2) - h / 2)
        i = np.clip(np.round(y / 0.30), 1, round(h / 0.30) - 1)
        s = np.where(i % 2 == 0, 1, -1)
        X2, Y2 = X * s - 0.26, y - i * 0.30 - 0.35 * X * s
        le = np.maximum(np.abs(Y2) - 0.075 * np.sin(np.pi * np.clip(X2 / 0.52 + 0.5, 0, 1)) ** 0.7, np.maximum(np.abs(Z - 0.05 * np.sin(X2 * 9 + i)) - 0.015, np.abs(X2) - 0.26))
        e = np.minimum(st, le * 0.6)
        k = e if k is None else np.minimum(k, e)
    yield k * 0.85, KELP
    # an open chest in the sand, and what fell out of it
    X, Z = spin(x + 0.70, z - 0.25, -16)
    b = np.maximum(box(X, y - 0.22, Z, 0.44, 0.24, 0.27, 0.02), -box(X, y - 0.34, Z, 0.38, 0.20, 0.21))
    yield b, CHEST
    go = np.min([np.maximum(np.hypot(X - u, Z - w) - 0.06, np.abs(y - v) - 0.02) for u, v, w in ((-0.2, 0.40, 0.05), (0.05, 0.42, 0.1), (0.22, 0.40, -0.04), (-0.05, 0.43, -0.08), (0.1, 0.10, 0.55), (-0.3, 0.09, 0.62), (0.42, 0.10, 0.62), (-0.10, 0.09, 0.80))], 0)
    go = np.min([go, ball(X, y - 0.33, Z, 0.36, 0.09, 0.2), np.maximum(np.maximum(np.abs(np.abs(X) - 0.28) - 0.03, np.abs(y - 0.22) - 0.25), np.abs(Z) - 0.285), box(X, y - 0.36, Z - 0.28, 0.06, 0.07, 0.02)], 0)
    yield go, GOLDM
    yield np.min([ball(x - u, y - v, z - w, a, a * 0.7, a * 0.9) for u, v, w, a in ((-3.3, 0.10, 1.5, 0.45), (-2.8, 0.05, 1.9, 0.25), (3.9, 0.05, 1.9, 0.42), (6.3, 0.1, 1.5, 0.6), (-6.3, 0.1, 1.9, 0.6))], 0) + 0.09 * (rough(x * 4, y * 4, z * 4, 3) - 0.5), ROCKM
    X, Y, Z = x + 1.55, y - 0.10, z - 2.6
    a = np.arctan2(Z, X)
    yield np.maximum(np.hypot(X, Z) - 0.15 - 0.11 * np.cos(a * 5 + 0.4), np.abs(Y) - 0.05) * 0.6 - 0.02, STAR_
    X, Y, Z = x - 1.2, y - 0.10, z - 2.5
    yield np.maximum(ball(X, Y, Z, 0.19, 0.11, 0.17) + 0.012 * np.cos(np.arctan2(Z + 0.18, X) * 18), -Y - 0.05), SHELL
    X, Y, Z = x + 4.75, y, z + 0.6
    q, a = np.hypot(X, Y), np.arctan2(Y, X)
    fa = np.minimum(np.abs(np.sin(a * 13 + 0.6 * np.sin(q * 6))) * q * 0.09 - 0.016, np.abs(np.modf(q * 5)[0] - 0.5) * 0.2 - 0.02)
    yield np.maximum(np.maximum(fa, q - 1.35 - 0.1 * np.sin(a * 7)), np.maximum(np.abs(Z) - 0.02, 0.25 - a)) * 0.8, FANM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F0D8A0", "#A8A0C0", "#5A78C8", "#141A3C", "#F06080", "#F0A040", "#A868D0", "#4EA858", "#F8D8C8", "#8A5434", "#FFC83A", "#7A7898", "#E05AA8", "#F07838")])[m].copy()
    t = m == SAND
    c = mix(rgb("#D8B878"), rgb("#FBE8BC"), rough(x * 2.2, z * 3.2, 0.0, 3))
    s = chance(np.floor(x * 24), np.floor(z * 14))
    c = np.where((s > 0.965)[:, None], rgb("#FFF8E4"), np.where((s < 0.03)[:, None], rgb("#C07A58"), c))
    c = np.where((np.sin(z * 9 + 1.6 * np.sin(x * 1.3) + 2 * rough(x, z, 0.0, 2)) > 0.72)[:, None], c * 0.88, c)
    base[t] = c[t]
    t = m == STONEM
    X = np.where(np.abs(x - 0.35) < 0.65, np.arctan2(z + 1, x - 0.35) * 0.55, np.where(np.abs(x - 2.45) < 0.65, np.arctan2(z + 1, x - 2.45) * 0.55, x))
    r = np.floor(y / 0.20)
    q = (np.modf(np.abs(y / 0.20))[0] < 0.10) | (np.modf(np.abs(X / 0.34 + 0.5 * (r % 2)) + 20)[0] < 0.07)
    c = np.where(q[:, None], rgb("#6A6490"), mix(rgb("#9890B8"), rgb("#C8C0DC"), chance(np.floor(X / 0.34 + 0.5 * (r % 2) + 20), r)))
    mo = rough(x * 2.6, y * 2.0, z * 2.6, 3) > 0.60 + 0.05 * y
    base[t] = np.where(mo[:, None], rgb("#6AA878"), c)[t]
    t = m == ROOFM
    sc = np.modf(np.abs(y * 6))[0] < 0.22
    base[t] = np.where(sc[:, None], rgb("#3A549E"), mix(rgb("#4A68B8"), rgb("#7A98E0"), rough(x * 6, y * 6, z * 6, 2)))[t]
    t = m == CORA
    base[t] = mix(rgb("#D83E66"), rgb("#FFA0A8"), np.clip(y * 0.9 + 0.3 * (chance(np.floor(x * 20), np.floor(y * 20)) - 0.5), 0, 1))[t]
    t = m == KELP
    base[t] = mix(rgb("#2E8050"), rgb("#9AD868"), np.clip(y / 3.6 + 0.3 * (rough(x * 6, y * 6, z * 6, 2) - 0.5), 0, 1))[t]
    t = m == CHEST
    base[t & (np.modf(np.abs(y * 7))[0] < 0.14)] *= 0.55
    t = m == CORB
    base[t] *= np.clip(0.7 + 0.5 * y, 0, 1.15)[t][:, None]
    # light that dances on everything near the ground
    ca = np.abs(np.sin(x * 2.3 + 1.3 * np.sin(z * 2.1 + y)) + np.sin(z * 2.9 + 1.2 * np.sin(x * 1.7 - y))) < 0.20
    base = np.where((ca & (n[:, 1] > 0.3) & (m != DARK))[:, None], np.minimum(base * 1.32, 1), base)
    return dict(base=base, gloss=np.where(m == GOLDM, 0.9, 0.06), thin=np.where((m == KELP) | (m == CORA) | (m == FANM), 0.45, 0))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    for k, (h, a, w) in enumerate(((3.0, 13.0, 15), (-2.5, 8.0, 9))):
        e = h + a * (rough(x / w + 3.1 * k + 4, k * 5.0, 0.0, 4) - 0.25)
        t = rough(x * 0.5, y * 0.8, k, 4)
        c = (("#2E88C4", "#3E9AD0"), ("#2470B0", "#3484C0"))[k] if DAY else (("#1A3E80", "#244C90"), ("#14306C", "#1C3C7C"))[k]
        out.append((far(mix(rgb(c[0]), rgb(c[1]), np.clip(t * 1.6 - 0.3, 0, 1))), ok & (y < e)))
    return layer(out)


LIGHT = dict(sun=(-0.35, 0.80, 0.55), warm="#E8FFF4" if DAY else "#90C0FF", bright=0.98 if DAY else 0.46, cool="#6ABCF0" if DAY else "#3A6AD0", dim=0.76 if DAY else 0.60)
pic, cover, _ = shot.take(Scene(parts, surface, [((-10.5, -0.2, -3), (10.5, 0.5, 9.2)), ((-9.0, 0.2, -2.8), (9.2, 4.3, 2.9))], SKY_, **LIGHT), far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
kit.OWN.update(sheet.ink.values())


# ---- the fish: each kind swims with four pictures of its tail
def fish(kind, k):
    b_ = math.sin(k / 4 * 2 * math.pi)
    L_, H_, W_ = ((1.0, 0.72, 0.20), (1.0, 0.46, 0.22), (1.0, 0.60, 0.20), (1.0, 0.34, 0.20))[kind]
    def q(x, y, z):
        Z = z - 0.10 * b_ * np.clip(0.35 - x, 0, 1.6) ** 2
        t = np.clip((x + 0.75) / 1.6, 0, 1)
        w = np.maximum(np.sin(np.pi * np.clip(t * 0.93 + 0.05, 0, 1)), 0) ** (0.75, 0.7, 0.8, 0.7)[kind]
        yield np.maximum((np.sqrt((y / (H_ * w + 0.03)) ** 2 + (Z / (W_ * w + 0.03)) ** 2) - 1) * W_ * 0.75, np.abs(x - 0.05) - 0.82), 0
        # tail and fins
        Z2 = z - 0.10 * b_ * np.clip(0.35 - x, 0, 2.4) ** 2
        ta = np.maximum(np.abs(Z2) - 0.018, np.maximum(np.maximum(-1.18 + 0.18 * np.cos(np.clip(y / 0.42, -1, 1) * np.pi) - x, x + 0.66), np.abs(y) - np.clip((-x - 0.60) * 0.95, 0.05, 0.44)))
        do = np.maximum(np.abs(Z) - 0.016, np.maximum(np.abs(y) - H_ * w - (0.30, 0.20, 0.36, 0.14)[kind] * np.maximum(np.sin(np.pi * np.clip((x + 0.70) / 1.15, 0, 1)), 0) ** (0.6 if kind != 2 else 1.6), np.abs(x + 0.12) - 0.58))
        yield np.minimum(ta, do) * 0.8, 1
        pf = np.maximum(np.abs(np.abs(Z) - W_ * 0.92 - 0.10 * (0.25 - x) * (1 + 0.6 * b_)) - 0.018, np.hypot((x - 0.12) / 0.20, (y + 0.10 * H_ + 0.05) / 0.13) * 0.15 - 0.15)
        yield pf * 0.7, 2
        yield ball(x - 0.60, y - 0.06, np.abs(Z) - 0.115, 0.068, 0.068, 0.05), 3
    def f(p, n, m):
        x, y, z = p.T
        sc = 0.90 + 0.16 * (np.sin(x * 34 + 3 * np.sin(y * 20)) * np.sin(y * 34) > 0.2)
        if kind == 0:                                            # butterfly fish: yellow, white, black bars
            c = mix(rgb("#FFF4D8"), rgb("#FFC828"), np.clip(0.9 - 0.8 * x, 0, 1))
            c = np.where((np.abs(x - 0.60) < 0.085)[:, None] | (np.abs(x + 0.20 + 0.10 * y) < 0.06)[:, None], rgb("#2A2230"), c)
            fin = np.where((np.abs(x + 1.02) < 0.05)[:, None], rgb("#2A2230"), rgb("#FFD040"))
        elif kind == 1:                                          # half purple, half gold
            c = mix(rgb("#FFC030"), rgb("#9A3CC8"), np.clip((x + 0.05 + 0.12 * np.sin(y * 9)) * 7, 0, 1))
            fin = mix(rgb("#FFD050"), rgb("#B45AE0"), np.clip((x + 0.05) * 7, 0, 1))
        elif kind == 2:                                          # angel fish with rings of blue and gold
            r = np.modf(np.abs((x + y * 0.5) * 4.2) + 10)[0] < 0.42
            c = np.where(r[:, None], rgb("#FFD858"), rgb("#2E6AD0"))
            c = np.where((x > 0.46)[:, None], rgb("#F0F4FF"), c)
            c = np.where((np.abs(x - 0.58) < 0.06)[:, None], rgb("#1E2A60"), c)
            fin = np.where((np.abs(y) > 0.62)[:, None], rgb("#FFA040"), rgb("#2E6AD0"))
        else:                                                    # small ones with a shining stripe
            c = np.where((np.abs(y - 0.06) < 0.085)[:, None], rgb("#58F0F0"), np.where((y < -0.02)[:, None], rgb("#F85068"), rgb("#8AA8D8")))
            fin = np.broadcast_to(rgb("#F8A0B0"), c.shape)
        be = (y < -0.55 * (0.72, 0.46, 0.60, 0.34)[kind]) & (kind != 2)
        c = np.where(be[:, None], np.minimum(c * 1.15 + 0.05, 1), c) * sc[:, None]
        ra = np.abs(np.sin(np.arctan2(y, x + 0.2) * 30)) < 0.3
        fin = np.where(ra[:, None], fin * 0.82, fin)
        out = np.where((m == 0)[:, None], c, fin)
        e = m == 3
        pu = np.hypot(x - 0.61, y - 0.06) < 0.045
        out = np.where(e[:, None], np.where(pu[:, None], rgb("#101018"), rgb("#FFFFFF")), out)
        return dict(base=out, gloss=np.where(e, 0.9, 0.30), thin=np.where((m == 1) | (m == 2), 0.5, 0))
    sz = (23, 20, 27, 11)[kind]
    s_ = Shot(AT, (1.0, 0.5, 14), 0, sz, int(sz * 1.15) + 1, int(sz * 1.15), wide=int(sz * 2.25) + 2)
    a, b, _ = s_.take(Scene(q, f, [((-1.35, -1.15, -0.55), (0.95, 1.15, 0.55))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1.1 if DAY else 1.5)}), None, 4)
    return a, b > 0.5, s_.hold


KINDS = [[fish(k, i) for i in range(4)] for k in range(4)]
toys = Sheet([q[:2] for k in KINDS for q in k], 60)
kit.OWN.update(toys.ink.values())
layers = []
# rays of light: wide, soft, slow
rc = "#D8FFFF" if DAY else "#7AB8F8"
kit.OWN.add(rc)
for i, (x, w, s) in enumerate(((-150, 44, 0.30), (-60, 26, 0.24), (30, 54, 0.18), (128, 30, 0.12), (210, 50, 0.08), (-250, 50, 0.36))):
    layers.append(path(f"M{x} -720L{x + w} -720L{x + w * 1.9 + s * 300} 40L{x - w * 0.3 + s * 300} 40Z", rc, 0.03, AT, alpha=0.075 if DAY else 0.05, moves=[move("x", 24, -14, 14, -14, phase=i * 0.21 % 1), move("alpha", 12, 0.35, 1, 0.35, phase=i * 0.37 % 1)]))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
RO = [[toys.rows(*q[:2]) for q in k] for k in KINDS]
back_ = lambda r: [q[::-1] for q in r]
def swim(kind, spot, every, wag, phase=0.0, depth=0.5, size=1.0, steps=40, way=1):
    """Along a closed path; where it swims to the left the picture is turned around."""
    out = []
    m_ = along(every, spot, steps, phase=phase, turn=False)
    d = [spot((i + 0.5) / 48)[0] - spot((i - 0.5) / 48)[0] for i in range(48)]
    right = [1 if v > 0 else 0 for v in d]
    ks, last = [], None
    for i, r in enumerate(right):
        if r != last:
            ks.append((round(i / 48, 4), r)); last = r
    ks += [(1, right[0])]
    if ks[0][0] != 0: ks.insert(0, (0, right[0]))
    for q in range(4):
        rows = [r.ljust(max(map(len, RO[kind][q])), ".") for r in RO[kind][q]]
        for f, r in ((1, rows), (0, back_(rows))):
            if len(set(right)) == 1 and right[0] != f:
                continue
            mv = [*m_, dict(takes_turns(wag, 4, q))]
            if len(set(right)) > 1:
                mv.append(move("alpha", every, *[(t, v if f else 1 - v) for t, v in ks], phase=phase, ease="step"))
            out.append(lone(r, toys.ink, C * size, depth, AT, (0, 0), KINDS[kind][q][2] if f else (1 - KINDS[kind][q][2][0], KINDS[kind][q][2][1]), moves=mv))
    return out
tau = 2 * math.pi
layers += swim(0, lambda t: (round(-52 + 78 * math.cos(tau * t), 1), round(-196 + 18 * math.sin(2 * tau * t), 1)), 24, 1.0, 0.1)
layers += swim(2, lambda t: (round(30 + 100 * math.cos(tau * t), 1), round(-296 + 22 * math.sin(tau * t), 1)), 24, 1.5, 0.55, 0.45)
layers += swim(1, lambda t: (round(-86 + 52 * math.cos(tau * t), 1), round(-104 + 12 * math.sin(2 * tau * t + 1), 1)), 12, 1.0, 0.3, 0.55)
# a small school crosses the tank and comes back round
sc_ = []
for j, (dx, dy) in enumerate(((0, 0), (-30, 14), (-34, -16))):
    f = lambda t: (round(-480 + 960 * t + 0, 1), 0)
    for q in range(4):
        sc_.append(lone(RO[3][q], toys.ink, C, 0.42, AT, (dx, -238 + dy), KINDS[3][q][2], moves=[move("x", 24, -480, 480, phase=0.25, ease="line"), move("y", 6, -8, 8, -8, phase=j * 0.1), dict(takes_turns(0.75, 4, q), phase=j * 0.3)]))
layers += sc_
# the lid of the chest: shut, and open while the bubbles get out
kit.OWN.update(["#8A5434", "#5E3622", "#FFC83A", "#B87848"])
lx, ly = shot.spot(-0.70, 0.48, 0.05)
LID1 = ["..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk..", ".kbbbgbbbbbbbbbbbbbbbbbbbbbgbbbbk.", "kbbbbgbbbbbbbbbbbbbbbbbbbbbgbbbbbk", "kwwwwgwwwwwwwwwwwwwwwwwwwwwgwwwwwk", "kbbbbgbbbbbbbbbbbbbbbbbbbbbgbbbbbk", "kbbbbgbbbbbbbbbbbbbbbbbbbbbgbbbbbk", "kwwwwgwwwwwwwggggggwwwwwwwwgwwwwwk", "kbbbbgbbbbbbbgkkgbbbbbbbbbbgbbbbbk", "kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk"]
LID1 = [r.replace("ggggggww", "ggggwwww") for r in LID1]
LID2 = ["..kkkkkkkkkkkkkkkkkkkkkkkkkkkkkk..", ".kwwwgwwwwwwwwwwwwwwwwwwwwwgwwwwk.", "kwwwwgwwwwwwwwwwwwwwwwwwwwwgwwwwwk"] + ["kbbbbgbbbbbbbbbbbbbbbbbbbbbgbbbbbk", "kbbbbgbbbbbbbbbbbbbbbbbbbbbgbbbbbk", "kbbbbgbbbbbbbbbbbbbbbbbbbbbgbbbbbk", "kwwwwgwwwwwwwwwwwwwwwwwwwwwgwwwwwk"] * 2 + ["kkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkkk"]
ink = {"k": "#5E3622", "b": "#8A5434", "w": "#B87848", "g": "#FFC83A"}
if not DAY:
    ink = {"k": "#2A2450", "b": "#4A3E70", "w": "#6A5A88", "g": "#E8C060"}
    kit.OWN.update(ink.values())
layers.append(pixels(LID1, ink, C, 0.40, AT, (round(lx, 1), round(ly + 2, 1)), (0.5, 0.8), moves=[move("alpha", 12, (0, 1), (0.20, 0), (0.70, 1), (1, 1), ease="step")]))
layers.append(pixels(LID2, ink, C, 0.40, AT, (round(lx, 1), round(ly - 4, 1)), (0.5, 1), moves=[move("alpha", 12, (0, 0), (0.20, 1), (0.70, 0), (1, 0), ease="step")]))
BUB = [[".xx.", "xw.x", "x..x", ".xx."], ["..xx..", ".xw.x.", "xw...x", "x....x", ".x..x.", "..xx.."], [".x.", "x.x", ".x."]]
bc = ("#C8F4FF", "#FFFFFF") if DAY else ("#6AA8E8", "#C8E8FF")
kit.OWN.update(bc)
r = np.random.RandomState(3)
for i in range(9):
    s = 0.22 + 0.05 * i
    u, T_ = lx + r.uniform(-14, 14), 12
    ph = round((1 - s) % 1, 3)
    layers.append(pixels(BUB[i % 3], {"x": bc[0], "w": bc[1]}, C * (0.9 + 0.4 * r.rand()), 0.6, AT, (round(u, 1), round(ly, 1)), moves=[move("y", T_, (0, 0), (0.62, -400), (1, -400), phase=ph, ease="line"), move("x", 3, -5, 5, -5, phase=round(r.rand(), 2)), move("alpha", T_, (0, 0), (0.03, 0.95), (0.35, 0.8), (0.60, 0), (1, 0), phase=ph)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#4AB8E0", "#2E98D4", "#2A7CC0"] if DAY else ["#16306C", "#163878", "#14306E"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.35, 0.66], L, still=4.0)
