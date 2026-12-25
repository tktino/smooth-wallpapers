"""Writes live.json: A narrow street in the rain at night: signs of light flicker, the wet ground mirrors them, somebody walks home under an umbrella. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#B8A8D0"), (0.4, "#8A90B8"), (1, "#5A6890")]) if DAY else fade([(0, "#5A2A78"), (0.35, "#2A1E58"), (1, "#0C0C2C")])
LIGHT = dict(sun=(-0.30, 0.80, 0.52), warm="#D8D8F0" if DAY else "#6A70C8", bright=0.55 if DAY else 0.26, cool="#A8B0D8" if DAY else "#4A4898", dim=0.85 if DAY else 0.75)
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

AT = (0.5, 0.66)
shot = Shot(AT, (0, 1.75, 15), 0, 47, 168, 160, wide=372)
C = shot.cell
WALLM, FLOORM, SIGN, FRAMEM, AWN, GLASSM, VEND, PIPE, WIRE, BAGM, PLANT, DOORM, LANTERN = range(13)
HX = 2.35                                                        # half as wide as the street
# houses on both sides: from z, to z, height, color; near ones low so that the sky stays free
BLD = [(-1, 1.0, 9.0, 2.7, "#5A4A78"), (-1, -4.2, 0.98, 3.42, "#3E4A78"), (-1, -10, -4.22, 4.0, "#6A3E68"), (-1, -18, -10.1, 4.7, "#34406A"), (-1, -30, -18.1, 5.5, "#4A3A70"),
       (1, 2.6, 9.0, 2.7, "#34506A"), (1, -2.6, 2.58, 3.22, "#6A3A5A"), (1, -8.4, -2.62, 3.85, "#3E4078"), (1, -16, -8.5, 4.5, "#5A3E70"), (1, -30, -16.1, 5.3, "#34406A")]


def icon(k, u, v):
    """What a sign shows, in light: below 0 where a tube runs. u, v from -1 to 1."""
    q, a = np.hypot(u, v), np.arctan2(v, u)
    ln = lambda x0, y0, x1, y1: seg_(u, v, x0, y0, x1, y1)
    if k == 0:                                                   # a bowl that steams
        d = np.min([np.where(v < 0, np.abs(q - 0.72), 9), np.abs(v) + np.maximum(np.abs(u) - 0.86, 0), ln(-0.30, -0.80, 0.30, -0.80)], 0)
        for i in (-0.36, 0.0, 0.36):
            d = np.minimum(d, np.abs(u - i - 0.09 * np.sin(v * 9)) + np.maximum(np.abs(v - 0.46) - 0.28, 0))
        return d - 0.055
    if k == 1:                                                   # a moon with a star
        m = np.maximum(q - 0.80, 0.62 - np.hypot(u - 0.36, v - 0.10))
        s = np.hypot(u - 0.42, v - 0.16) - 0.20 - 0.10 * np.cos(np.arctan2(v - 0.16, u - 0.42) * 5 - 1.57)
        return np.minimum(np.abs(m) - 0.05, np.abs(s) - 0.045)
    if k == 2:                                                   # a cat
        ears = np.maximum(np.abs(np.abs(u) - 0.42) * 1.6 + (v - 0.30) * 0.9, 0.25 - v) - 0.42
        h = np.minimum(np.hypot(u, (v + 0.05) * 1.12) - 0.62, ears)
        d = np.abs(h) - 0.05
        d = np.minimum(d, np.hypot(np.abs(u) - 0.24, v - 0.02) - 0.085)
        d = np.minimum(d, np.abs(np.hypot(np.abs(u) - 0.10, v + 0.26) - 0.10) + np.maximum(v + 0.26, 0) * 2 - 0.035)
        return np.minimum(d, np.minimum(seg_(np.abs(u), v, 0.40, -0.18, 0.92, -0.10), seg_(np.abs(u), v, 0.40, -0.28, 0.88, -0.36)) - 0.035)
    if k == 3:                                                   # a cup with a straw
        d = np.min([ln(-0.44, 0.34, -0.30, -0.80), ln(0.44, 0.34, 0.30, -0.80), ln(-0.30, -0.80, 0.30, -0.80), ln(-0.56, 0.36, 0.56, 0.36), ln(0.05, 0.36, 0.28, 0.92)], 0) - 0.055
        for i, j in ((-0.16, -0.58), (0.10, -0.62), (-0.02, -0.40), (0.20, -0.38), (-0.22, -0.30)):
            d = np.minimum(d, np.hypot(u - i, v - j) - 0.085)
        return d
    if k == 4:                                                   # a note
        return np.min([np.hypot((u + 0.38) / 1.2, v + 0.52) - 0.20, np.hypot((u - 0.36) / 1.2, v + 0.38) - 0.20, ln(-0.17, -0.5, -0.17, 0.62) - 0.05, ln(0.57, -0.36, 0.57, 0.76) - 0.05, ln(-0.17, 0.62, 0.57, 0.76) - 0.11], 0)
    if k == 5:                                                   # a fish
        b = np.hypot(u + 0.12, v * 1.9) - 0.62
        t = np.maximum(np.abs(v) - (u - 0.42) * 0.9, np.maximum(0.42 - u, u - 0.88))
        return np.min([np.abs(b) - 0.05, np.abs(t) - 0.05, np.hypot(u + 0.44, v - 0.08) - 0.06, np.abs(np.hypot(u + 0.62, v) - 0.42) + np.maximum(np.abs(v) - 0.22, 0) + np.maximum(-u - 0.4, 0) * 9 - 0.04], 0)
    y_ = np.abs(np.modf(np.abs(v * 1.25) + 0.5)[0] - 0.5) / 1.25                  # arrows that point down
    return np.minimum(np.abs((v + 0.35) - np.abs(u) * 0.8), np.abs((v - 0.25) - np.abs(u) * 0.8)) + np.maximum(np.abs(u) - 0.55, 0) - 0.09


def seg_(u, v, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    t = np.clip(((u - x0) * dx + (v - y0) * dy) / (dx * dx + dy * dy), 0, 1)
    return np.hypot(u - x0 - t * dx, v - y0 - t * dy)


# signs that stand out from the walls and look at us: side, z, height of the middle, half wide, half high, picture, color
SIGNS = [(-1, 2.0, 2.32, 0.42, 0.42, 0, "#FF5A9A"), (1, 3.3, 2.28, 0.40, 0.40, 2, "#5AF0FF"), (-1, -1.4, 2.98, 0.50, 0.50, 1, "#FFD060"), (1, -0.6, 2.95, 0.50, 0.50, 3, "#FF8AD8"),
         (-1, -5.0, 3.35, 0.55, 0.55, 5, "#5AC8FF"), (1, -4.8, 3.20, 0.58, 0.58, 4, "#8AFF9A"), (-1, -11.0, 3.8, 0.75, 0.75, 6, "#FF6A5A"), (1, -10.4, 3.7, 0.75, 0.75, 1, "#C88AFF")]


def parts(x, y, z):
    w = None
    for (s, z0, z1, h, c) in BLD:
        e = np.maximum(np.maximum(HX - x * s, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2), np.maximum(y - h, x * s - 15))
        e = np.minimum(e, np.maximum(np.maximum(HX - 0.08 - x * s, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2 - 0.03), np.abs(y - h) - 0.08))
        w = e if w is None else np.minimum(w, e)
    end = np.min([box(x + 1.6, y - 1.5, z + 31, 1.5, 5.3, 1), box(x - 0.6, y - 1.5, z + 31.4, 1.0, 4.2, 1), box(x - 2.4, y - 1.5, z + 31, 1.2, 4.9, 1), box(x + 4, y - 1, z + 33, 1.4, 4.6, 1)], 0)
    yield np.minimum(w, end), WALLM
    ax = np.abs(x)
    yield np.maximum(np.maximum(1.62 - ax, y - 0.13), ax - 12) - 0.01, FLOORM
    a = f = None
    for (s, c, h, hw, hh, k, col) in SIGNS:
        X, Y, Z = x - s * (HX - hw - 0.12), y - h, z - c
        e = box(X, Y, Z, hw, hh, 0.05, 0.03)
        a = e if a is None else np.minimum(a, e)
        e = np.minimum(np.maximum(np.abs(np.maximum(np.abs(X) - hw, np.abs(Y) - hh)) - 0.028, np.abs(Z) - 0.075), stick(x, y, z, (s * (HX + 0.1), h + hh * 0.6, c), (s * (HX - 0.25), h + hh * 0.6, c), 0.025))
        f = e if f is None else np.minimum(f, e)
    yield a, SIGN
    # awnings and what is below them: a counter on the left, a glowing machine on the right
    aw = np.minimum(np.maximum(np.maximum(np.abs(-x - HX + 0.42) - 0.46, np.abs(z - 4.4) - 1.7), np.abs(y - 1.72 - 0.42 * (-x - HX + 0.42)) - 0.035), np.maximum(np.maximum(np.abs(x - HX + 0.40) - 0.44, np.abs(z + 0.4) - 1.5), np.abs(y - 2.02 - 0.42 * (x - HX + 0.40)) - 0.035))
    aw = np.minimum(aw, np.maximum(np.maximum(np.abs(-x - HX + 0.88) - 0.02, np.abs(z - 4.4) - 1.7), np.abs(y - 1.46) - 0.09 - 0.03 * np.sin(z * 14)))
    yield aw, AWN
    yield np.min([box(-x - HX - 0.02, y - 1.02, z - 4.4, 0.06, 0.42, 1.45), box(x - HX - 0.02, y - 1.15, z + 0.4, 0.06, 0.70, 1.2), box(-x - HX - 0.02, y - 1.2, z + 1.9, 0.06, 0.75, 1.3)], 0), GLASSM
    yield np.minimum(box(x - HX + 0.30, y - 1.05, z - 4.7, 0.30, 0.92, 0.42, 0.03), box(-x - HX + 0.18, y - 0.56, z - 4.4, 0.22, 0.06, 1.5, 0.01)), VEND
    f = np.min([f, np.maximum(np.hypot(x + HX - 0.10, z - 0.6) - 0.05, y - 2.9), np.maximum(np.hypot(x - HX + 0.10, z - 2.3) - 0.05, y - 3.1), box(-x - HX + 0.16, y - 2.45, z - 6.2, 0.18, 0.24, 0.34, 0.02), box(x - HX + 0.16, y - 2.75, z + 1.9, 0.18, 0.24, 0.34, 0.02)], 0)
    yield f, PIPE
    # wires over the street, and small lanterns on one of them
    wi = None
    for (z0, y0, y1, sag) in ((1.0, 2.75, 3.1, 0.30), (-3.0, 3.35, 3.65, 0.40), (-7.0, 3.95, 3.8, 0.5)):
        t = (x + HX) / (2 * HX)
        e = np.hypot(y - (y0 + (y1 - y0) * t - sag * 4 * t * (1 - t)), z - z0) * 0.8 - 0.012
        wi = e if wi is None else np.minimum(wi, e)
    yield np.maximum(wi, ax - HX), WIRE
    l = None
    for i in range(6):
        t = (i + 0.7) / 6.4
        u, v = -HX + 2 * HX * t, 3.35 + 0.3 * t - 0.40 * 4 * t * (1 - t)
        e = ball(x - u, y - v + 0.20, z + 3.0, 0.15, 0.17, 0.15)
        l = e if l is None else np.minimum(l, e)
    yield l, LANTERN
    yield np.min([ball(x + 1.98, y - 0.28, z - 6.9, 0.22, 0.20, 0.22), ball(x + 2.05, y - 0.24, z - 7.35, 0.20, 0.17, 0.20), box(x - 1.95, y - 0.33, z - 6.4, 0.24, 0.20, 0.30, 0.02), box(x - 1.98, y - 0.68, z - 6.4, 0.20, 0.15, 0.25, 0.02)], 0), BAGM
    yield np.min([ball(x - 2.0, y - 0.62, z - 2.2, 0.24, 0.30, 0.24) + 0.06 * np.sin(x * 21) * np.sin(y * 21) * np.sin(z * 21), ball(x + 2.0, y - 0.58, z - 1.6, 0.22, 0.28, 0.22) + 0.06 * np.sin(x * 21) * np.sin(y * 21) * np.sin(z * 21)], 0) * 0.8, PLANT


def build(s):
    off = s.get("off", ())
    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#4A4070", "#5A5878", "#141028", "#3A3850", "#C8384E", "#FFE0A0", "#E8F0FF", "#5A5874", "#1A1828", "#A8804E", "#3E8A58", "#5A3A38", "#FF7A4A")])[m].copy()
        emit = np.zeros_like(base)
        gloss = np.full(len(p), 0.30, F)
        side = np.sign(x)
        w = m == WALLM
        for i, (s_, z0, z1, h, c) in enumerate(BLD):
            t = w & (side == s_) & (z > z0 - 0.05) & (z < z1 + 0.05)
            base[t] = rgb(c)
            u = np.where(np.abs(n[:, 0]) > 0.5, z, x * 1.0)
            tl = (np.modf(np.abs(y / 0.16))[0] < 0.12) | (np.modf(np.abs(u / 0.30 + 0.5 * (np.floor(y / 0.16) % 2)) + 30)[0] < 0.05)
            base[t & tl] *= 0.72
            a = np.modf(np.abs(u / 1.15) + 0.3 * i)[0] - 0.5
            fl = np.floor((y - 0.72) / 1.15)
            b = (y - 0.72) / 1.15 - fl - 0.55
            win = t & (fl >= 0) & (y < h - 0.35) & (np.abs(a) < 0.32) & (np.abs(b) < 0.30)
            gl = win & (np.abs(a) < 0.285) & (np.abs(b) < 0.265) & (np.abs(a) > 0.02)
            k = chance(np.floor(np.abs(u / 1.15) + 0.3 * i), fl, i + 2.0)
            base[win] = rgb("#2A2440")
            on = gl & (k < (0.30 if DAY else 0.52))
            hue = np.stack([rgb(q) for q in ("#FFC868", "#FFE0A0", "#FF9A78", "#8AD8F0")])[np.clip((k * 9.7 % 1 * 4).astype(int), 0, 3)]
            bl = np.modf(np.abs(y * 9))[0] < 0.4
            emit[on] = (hue * np.where(bl & (k * 7 % 1 < 0.5), 0.55, 0.95)[:, None])[on] * (0.45 if DAY else 0.85)
            base[gl & ~on] = rgb("#5A6A98" if DAY else "#1E2248")
        base *= (0.80 + 0.35 * rough(x * 2.0, y * 1.2, z * 2.0, 3))[:, None]
        drip = w & (rough(z * 3.0 + x, y * 0.35, 0.0, 3) > 0.62)
        base[drip] *= 0.75
        t = m == FLOORM
        jo = (np.modf(np.abs(x / 0.42) + 20)[0] < 0.06) | (np.modf(np.abs(z / 0.62) + 40)[0] < 0.05)
        base[t & jo] *= 0.6
        t = m == SIGN
        for i, (s_, c, h, hw, hh, k, col) in enumerate(SIGNS):
            q = t & (np.abs(z - c) < 0.2) & (side == s_)
            if not q.any():
                continue
            d = icon(k, (x[q] - s_ * (HX - hw - 0.12)) / hw, (y[q] - h) / hh) * hw
            on = i not in off
            g = np.exp(-np.clip(d, 0, 9) * 13)
            col_ = rgb(col)
            e = np.where((d < 0)[:, None], col_ * 0.55 + 0.6, col_ * 0.55 * g[:, None]) if on else np.where((d < 0)[:, None], col_ * 0.16, 0)
            emit[q] = e * (0.75 if DAY else 1.0)
            base[q] = np.where((d < 0)[:, None], col_ * 0.5, rgb("#181230"))
        t = m == AWN
        st = np.modf(np.abs(z / 0.42) + 30)[0] < 0.5
        base[t] = np.where(st[:, None], rgb("#F4E8DC"), np.where((x < 0)[:, None], rgb("#D83A50"), rgb("#2E8A8A")))[t]
        t = m == GLASSM
        mu = (np.abs(np.modf(np.abs(z / 0.62) + 30)[0] - 0.5) > 0.45) | (np.abs(np.modf(np.abs(y / 0.5))[0] - 0.5) > 0.46)
        it = chance(np.floor(z / 0.17), np.floor(y / 0.24))
        g = np.where((it < 0.45)[:, None], np.stack([rgb(q) for q in ("#E8704A", "#F8D070", "#6AB8A0", "#C85A78")])[(chance(np.floor(z / 0.17), 2.0) * 3.99).astype(int)] * 0.7, rgb("#FFD890"))
        base[t] = np.where(mu[:, None], rgb("#3A2A38"), g)[t]
        emit[t & ~mu] = g[t & ~mu] * (0.55 if DAY else 0.95)
        t = m == VEND
        v = t & (x > 0)
        rows_ = np.floor((y - 0.62) / 0.26)
        can = v & (y > 0.62) & (y < 1.86) & (np.abs(np.modf(np.abs(np.where(np.abs(n[:, 0]) > 0.5, z, x) / 0.115))[0] - 0.5) < 0.30) & (np.modf(np.abs((y - 0.62) / 0.26))[0] < 0.68)
        base[v] = rgb("#3A7AC8")
        lit_ = v & (y > 0.58) & (y < 1.88)
        emit[lit_] = rgb("#D8F0FF") * (0.5 if DAY else 0.85)
        emit[can] = np.stack([rgb(q) for q in ("#E84A4A", "#4AB868", "#F0B030", "#5A6AE0")])[((rows_[can] + 40 + np.floor(np.where(np.abs(n[can, 0]) > 0.5, z[can], x[can]) / 0.115)) % 4).astype(int)] * 0.8
        base[t & (x < 0)] = rgb("#8A5A3A")
        t = m == LANTERN
        emit[t] = np.where((np.abs(np.modf(np.abs(y * 14))[0] - 0.5) < 0.12)[:, None], rgb("#C83A20"), rgb("#FF8A4A"))[t] * (0.6 if DAY else 1.1)
        t = m == BAGM
        base[t] = np.where((x < 0)[:, None], rgb("#2A2A3A"), rgb("#A87A4A"))[t]
        return dict(base=base, emit=emit, gloss=gloss)
    lamps = [((s_ * (HX - hw - 0.12), h, c + 0.6), col, (0.42 if DAY else 1.0) * (0.6 + 0.6 * hw)) for i, (s_, c, h, hw, hh, k, col) in enumerate(SIGNS) if i not in off] + [((-HX + 0.5, 1.1, 4.4), "#FFC070", 0.6 if DAY else 1.1), ((HX - 0.8, 1.1, 4.9), "#A8D8FF", 0.4 if DAY else 0.8), ((HX - 0.6, 1.2, -0.4), "#FFC070", 0.5 if DAY else 0.9), ((0, 3.1, -2.6), "#FF8A50", 0.4 if DAY else 0.9)]
    return Scene(parts, surface, [((-15, -0.1, -34), (15, 7.2, 9))], SKY_, water=0.0, ripple=1.3, deep="#38344A" if DAY else "#0A0A22", lamps=lamps, **LIGHT)


pic, cover, wet = shot.take(build({}), None)
mask = cover > 0.5
OFF = [changed(shot, build(dict(off=(k,))), pic, mask, least=0.22) for k in (0, 1, 3)]


# ---- somebody walks home: seen from behind, umbrella in the hand
COATM, BOOT, LEGM, HANDM, HAIRM, UMB, STICKM, BAG2 = range(8)
def walker(k):
    a = (0.20, 0.0, -0.20, 0.0)[k]
    up = (0, 0.09, 0, 0)[k], (0, 0, 0, 0.09)[k]
    def q(x, y, z):
        r = np.hypot(x, z * 1.2)
        yield np.min([np.maximum(r - np.interp(y, [0.62, 1.0, 1.36, 1.48], [0.27, 0.20, 0.19, 0.08]), np.abs(y - 1.05) - 0.43), stick(x, y, z, (-0.19, 1.38, 0), (-0.27, 1.02, -0.05 - a * 0.6), 0.075, 0.065), stick(x, y, z, (0.19, 1.38, 0), (0.27, 1.12, -0.12), 0.075, 0.065), stick(x, y, z, (0.27, 1.12, -0.12), (0.20, 1.32, -0.30), 0.062, 0.05)], 0), COATM
        d = b = None
        for s, f, u in ((-1, a, up[0]), (1, -a, up[1])):
            e = stick(x, y, z, (s * 0.09, 0.70, 0), (s * 0.10, 0.14 + u, f), 0.080, 0.065)
            g = np.maximum(np.minimum(stick(x, y, z, (s * 0.10, 0.36 + u, f * 0.7), (s * 0.10, 0.08 + u, f), 0.085, 0.075), stick(x, y, z, (s * 0.10, 0.06 + u, f + 0.03), (s * 0.10, 0.06 + u, f - 0.14), 0.065, 0.06)), -y)
            d, b = (e, g) if d is None else (np.minimum(d, e), np.minimum(b, g))
        yield d, LEGM
        yield b, BOOT
        yield ball(x, y - 1.63, z, 0.135, 0.16, 0.14), HAIRM
        yield np.minimum(ball(x - 0.20, y - 1.33, z + 0.31, 0.055), ball(x + 0.27, y - 0.98, z + 0.06 + a * 0.6, 0.05)), HANDM
        yield np.maximum(np.hypot(x - 0.17, z + 0.26) - 0.018, np.abs(y - 1.72) - 0.45), STICKM
        X, Z = x - 0.08, z + 0.12
        an = np.arctan2(Z, X)
        rr = np.hypot(X, Z)
        dome = np.abs(np.sqrt(rr * rr + (y - 1.42) ** 2) - 0.78) - 0.018
        yield np.maximum(dome, 1.86 - y + 0.05 * np.abs(np.sin(an * 4)) * (rr / 0.65) ** 4) * 0.8, UMB
        yield box(x + 0.02, y - 1.12, z - 0.24, 0.16, 0.20, 0.09, 0.04), BAG2
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(v) for v in ("#F0B030", "#D84A3A", "#3A4070", "#E0A078", "#3A2430", "#E84A78", "#D8D8E0", "#3A6A9A")])[m].copy()
        an = np.arctan2(z + 0.12, x - 0.08)
        rib = np.abs(np.modf(np.abs(an * 8 / 6.28319) + 0.5)[0] - 0.5) < 0.035
        se = np.floor(an * 8 / 6.28319) % 2 == 0
        base = np.where((m == UMB)[:, None], np.where(rib[:, None], rgb("#8A2048"), np.where(se[:, None], rgb("#F05A88"), rgb("#D83A68"))), base)
        return dict(base=base, gloss=np.where((m == UMB) | (m == BOOT), 0.5, 0.1), emit=np.where((m == UMB)[:, None], base * (0.0 if DAY else 0.16), 0))
    s_ = Shot(AT, (0, 1.75, 15), 0, 47, 112, 2, wide=84)
    a_, b_, _ = s_.take(Scene(q, f, [((-0.75, 0, -0.95), (0.9, 2.25, 0.7))], SKY_, lamps=[((-1.4, 2.0, 1.0), "#FF80B0", 0.6 if DAY else 1.4), ((1.5, 1.8, 1.0), "#70E8FF", 0.6 if DAY else 1.2)], **{**LIGHT, "bright": LIGHT["bright"] * 1.5}), None, 4)
    return a_, b_ > 0.5, s_.hold


WK = [walker(k) for k in range(4)]
toys = Sheet([q[:2] for q in WK], 40)
sheet = Sheet([(pic, mask), *OFF], 88)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
rows = sheet.rows(pic, mask)
layers = shot.cut(sheet, rows, 0.3)
fl = {0: (12, [(0, 0), (0.30, 1), (0.31, 0), (0.325, 1), (0.335, 0), (0.36, 1), (0.40, 0), (1, 0)]), 1: (24, [(0, 0), (0.55, 1), (0.556, 0), (0.565, 1), (0.60, 0), (1, 0)]), 2: (8, [(0, 0), (0.72, 1), (0.73, 0), (0.75, 1), (0.76, 0), (1, 0)])}
for k in range(3):
    layers += showing(shot, sheet, OFF[k], fl[k][0], *fl[k][1], depth=0.32)
# walks away from us and is gone behind the light, twice in 24 s: 1/z on the way
n_ = 13
zs = [15 - (7.2 + 26 * (j / (n_ - 1))) for j in range(n_)]
KX, KY, KS = [], [], []
for zz in zs:
    a, b = shot.spot(0.25, 0.0, zz)
    KX.append(round(a, 1)); KY.append(round(b, 1)); KS.append(round(15 / (15 - zz), 3))
go = [move("x", 24, *KX, ease="line"), move("y", 24, *KY, ease="line"), move("scale", 24, *KS, ease="line"), move("alpha", 24, (0, 0), (0.03, 1), (0.93, 1), (1, 0))]
G4 = [toys.rows(*q[:2]) for q in WK]
same, rest = common(G4)
dim_ = lambda ink: {k: "#%02X%02X%02X" % tuple(int(int(v[i:i + 2], 16) * f) for i, f in ((1, 0.42), (3, 0.42), (5, 0.60))) for k, v in ink.items()}
mirror = dim_(toys.ink)
kit.OWN.update(mirror.values())
for flip in (True, False):
    for q in range(-1, 4):
        g = same if q < 0 else rest[q]
        mv = go if q < 0 else [*go, takes_turns(1.5, 4, q)]
        if flip:
            layers.append(lone([r for r in g[::-1]], mirror, C, 0.40, AT, (0, 0), (0.5, 2 / 114), alpha=0.6, moves=mv))
        else:
            layers.append(lone(g, toys.ink, C, 0.45, AT, (0, 0), WK[0][2], moves=mv))
# rings where drops fall into the wet street
RINGC = "#B8C8F0" if not DAY else "#E8F0FF"
kit.OWN.add(RINGC)
r_ = np.random.RandomState(7)
RG = ["....xxxxxx....", "..xx......xx..", "x............x", "..xx......xx..", "....xxxxxx...."]
for i in range(12):
    zz = float(r_.uniform(-1, 8.5))
    xx_ = float(r_.uniform(-1.4, 1.4))
    a, b = shot.spot(xx_, 0, zz)
    k = 15 / (15 - zz)
    ph = round(r_.rand(), 2)
    T_ = (1.5, 2, 3)[i % 3]
    layers.append(pixels(RG, {"x": RINGC}, round(C * max(0.62, 0.55 * k), 2), 0.48, AT, (round(a, 1), round(b, 1)), moves=[move("scale", T_, (0, 0.2), (0.5, 1.2), (1, 1.2), phase=ph, ease="line"), move("alpha", T_, (0, 0), (0.02, 0.7), (0.5, 0), (1, 0), phase=ph)]))
# the rain itself: thin, and thinner over the clock
RAINC = "#8A98D8" if not DAY else "#D8E0F8"
kit.OWN.add(RAINC)
for i in range(3):
    far_ = (0.705, 0.99, 1.395)[i]
    w, h, c_ = 80, 120, C * far_
    items = [(rect(0, 0, round(c_, 2), round((7, 11, 15)[i] * c_, 1)), round(int(r_.randint(0, w)) * c_, 1), round(int(r_.randint(0, h)) * c_, 1)) for _ in range((7, 5, 3)[i])]
    layers.append(stream(items, round(h * c_, 3), (1.5, 1.2, 1.0)[i], RAINC, 0.6 + 0.05 * i, AT, (0, -620), high=1000, tile=round(w * c_, 3), alpha=(0.20, 0.26, 0.30)[i]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#5E6C94", "#7A84B0", "#9A98C4", "#B8A8D0"] if DAY else ["#0A0A26", "#1A163E", "#34205E", "#5A2A78"]
kit.OWN.update(GR)
write(__file__, fit([layers[0], *layers[1:], shot.under(low, 0.05)]), GR, [0, 0.30, 0.48, 0.62], L, still=4.4)
