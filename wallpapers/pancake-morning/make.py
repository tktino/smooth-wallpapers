"""Writes live.json: Four warm pancakes with butter, berries and syrup, and a pot of tea on a checked cloth; steam rises in the morning light. Run it after changing anything here, then tools/build.py."""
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

AT = (0.5, 0.735)
shot = Shot(AT, (0, 6.6, 12), 0, 33, 128, 136, wide=460)
C = shot.cell
CLOTH, PLATE, CAKE, BUTTER, SYRUP, BLUEB, RASP, POTM, CUPM, TEA, SPOON, JAR, HONEY, LEAFM, FLOWER, STEMM, SAUCER, LID = range(18)
PC = (-1.05, 0.5)
TC = (2.05, -1.55)
CU = (1.65, 2.35)


def parts(x, y, z):
    yield y - 0.02 * np.sin(x * 2.1 + 0.6 * np.sin(z * 1.3)) * 0.6, CLOTH
    X, Z = x - PC[0], z - PC[1]
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    yield np.maximum(np.abs(y - 0.07 - 0.16 * np.clip((r - 1.35) / 0.62, 0, 1) ** 1.6) - 0.035, r - 1.98) * 0.8, PLATE
    d = None
    for k in range(4):
        u, v = 0.06 * math.sin(k * 2.4), 0.05 * math.cos(k * 1.9)
        q = np.hypot(X - u, Z - v) + 0.025 * np.sin(a * 5 + k * 2)
        R_ = 1.30 - 0.03 * k
        e = np.hypot(np.maximum(q - R_ + 0.13, 0), y - 0.27 - 0.29 * k) - 0.135
        d = e if d is None else np.minimum(d, e)
    yield d, CAKE
    top = 0.27 + 0.29 * 3 + 0.135
    # syrup on top; it runs down in tongues
    f = 0.86 + 0.13 * np.sin(a * 3 + 1.0) + 0.09 * np.sin(a * 7)
    s = np.maximum(r - f, np.abs(y - top + 0.005) - 0.035) - 0.015
    for b, l in ((1.15, 0.72), (1.75, 0.38), (0.45, 0.50), (2.45, 0.60), (3.3, 0.3)):
        c_, s_ = math.cos(b), math.sin(b)
        U, W = X * c_ + Z * s_, -X * s_ + Z * c_
        e = np.minimum(stick(U, y, W, (0.6, top + 0.02, 0), (1.18, top + 0.0, 0), 0.11, 0.10), np.minimum(stick(U, y, W, (1.20, top - 0.02, 0), (1.31, top - l, 0), 0.085, 0.080), ball(U - 1.32, y - top + l, W, 0.10, 0.13, 0.11)))
        s = melt(s, e, 0.06)
    yield s, SYRUP
    bx, bz = spin(X + 0.02, Z + 0.05, 24)
    yield box(bx, y - top - 0.13, bz, 0.27, 0.10, 0.25, 0.04), BUTTER
    yield np.min([ball(X - u, y - v, Z - w, 0.135) for u, v, w in ((0.48, top + 0.12, 0.28), (0.66, top + 0.10, 0.02), (0.52, top + 0.32, 0.14), (-0.55, top + 0.12, 0.38), (1.62, 0.24, 0.62), (1.50, 0.24, 0.94), (-1.55, 0.25, 0.72))], 0), BLUEB
    e = np.min([ball(X - u, y - v, Z - w, 0.155, 0.17, 0.155) for u, v, w in ((0.28, top + 0.14, 0.52), (-0.36, top + 0.14, 0.62), (1.70, 0.26, 0.30), (-1.35, 0.26, 1.02))], 0)
    yield e + 0.025 * np.cos(np.arctan2(Z, X) * 0 + X * 34) * np.cos(y * 34) * np.cos(Z * 34), RASP
    yield np.min([np.maximum(ball(X - u, y - v, Z - w, 0.18, 0.05, 0.09), -9) for u, v, w in ((0.08, top + 0.10, 0.62), (0.46, top + 0.08, 0.66))], 0), LEAFM
    # the pot: round, with a lid, a spout to the left and a handle on the right
    X, Z = x - TC[0], z - TC[1]
    r = np.hypot(X, Z)
    body = melt(ball(X, y - 0.86, Z, 1.02, 0.82, 1.02), np.maximum(r - 0.62, np.abs(y - 0.10) - 0.10), 0.12)
    sp1 = melt(stick(X, y, Z, (-0.80, 0.78, 0.10), (-1.25, 1.02, 0.16), 0.24, 0.16), stick(X, y, Z, (-1.25, 1.02, 0.16), (-1.48, 1.48, 0.19), 0.155, 0.11), 0.10)
    h = np.abs(np.hypot(X - 1.05, (y - 0.95) * 0.95) - 0.46)
    ha = np.maximum(np.hypot(h, Z) - 0.095, 0.90 - X)
    yield np.minimum(melt(body, sp1, 0.10), ha), POTM
    yield np.min([np.maximum(ball(X, y - 1.52, Z, 0.58, 0.24, 0.58), 1.50 - y), ball(X, y - 1.86, Z, 0.13, 0.14, 0.13), np.hypot(np.maximum(np.abs(r - 0.58), 0), y - 1.51) - 0.045], 0), LID
    # cup and saucer
    X, Z = x - CU[0], z - CU[1]
    r = np.hypot(X, Z)
    yield np.maximum(np.abs(y - 0.06 - 0.12 * np.clip((r - 0.5) / 0.45, 0, 1) ** 1.5) - 0.03, r - 0.98) * 0.8, SAUCER
    w = np.interp(y, [0.10, 0.20, 0.45, 0.80], [0.30, 0.44, 0.58, 0.64])
    cu = np.maximum(np.maximum(r - w, np.abs(y - 0.45) - 0.35), -np.maximum(r - w + 0.055, 0.18 - y)) * 0.85
    h = np.abs(np.hypot(X - 0.68, y - 0.48) - 0.20)
    yield np.minimum(cu, np.maximum(np.hypot(h, Z) - 0.05, 0.58 - X)), CUPM
    yield np.maximum(r - w + 0.03, np.abs(y - 0.68) - 0.02), TEA
    yield np.minimum(stick(x, y, z, (0.30, 0.06, 3.0), (0.75, 0.16, 1.75), 0.035, 0.04) , ball(x - 0.25, y - 0.09, z - 3.14, 0.13, 0.05, 0.19)), SPOON
    # honey in a glass, and a small vase with daisies
    X, Z = x + 2.75, z + 2.2
    r = np.hypot(X, Z)
    yield np.maximum(r - 0.46, np.abs(y - 0.42) - 0.40) - 0.03, HONEY
    yield np.minimum(np.maximum(r - 0.44, np.abs(y - 0.95) - 0.07) - 0.02, np.maximum(np.abs(r - 0.50) - 0.02, np.abs(y - 0.10) - 0.05)), JAR
    X, Z = x + 0.55, z + 2.9
    r = np.hypot(X, Z)
    yield np.maximum(r - np.interp(y, [0, 0.35, 0.75, 0.95], [0.26, 0.38, 0.16, 0.22]), np.abs(y - 0.48) - 0.47) * 0.8, SAUCER
    st = fl = None
    for j in range(6):
        a, l = j * 1.05 + 0.3, 1.55 + 0.35 * ((j * 0.618) % 1)
        T = (0.55 * math.cos(a), l, 0.38 * math.sin(a))
        e = stick(X, y, Z, (0, 0.9, 0), T, 0.022, 0.018)
        st = e if st is None else np.minimum(st, e)
        U, V_, W = X - T[0], y - T[1], Z - T[2]
        W2 = W * 0.85 + V_ * 0.5
        V2 = V_ * 0.85 - W * 0.5
        q = np.hypot(U, V2)
        an = np.arctan2(V2, U)
        e = np.minimum(np.maximum(q - 0.17 - 0.07 * np.abs(np.cos(an * 5)), np.abs(W2) - 0.025), ball(U, V2, W2 - 0.03, 0.075, 0.075, 0.05))
        fl = e if fl is None else np.minimum(fl, e)
    yield fl * 0.7, FLOWER
    yield np.minimum(st, np.min([ball(X - 0.24 * math.cos(j * 2.1), y - 1.12 - 0.08 * j, Z - 0.2 * math.sin(j * 2.1), 0.15, 0.05, 0.08) for j in range(5)], 0)), STEMM


def daisy(u, v, r):
    q, a = np.hypot(u, v), np.arctan2(v, u)
    return np.where(q < r * 0.32, 2, np.where(q < r * (0.72 + 0.28 * np.abs(np.cos(a * 3))), 1, 0))


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#BCDCCC", "#FFF8F4", "#E8A858", "#FFE88A", "#A85A1E", "#4A58A8", "#E03A5A", "#A8C0EC", "#F8B8C4", "#C8803E", "#D8D4E0", "#F8D8A0", "#F0A028", "#5AA050", "#FFFFFF", "#6AA858", "#F8F0FF", "#A8C0EC")])[m].copy()
    gloss = np.stack([0.02, 0.45, 0.06, 0.35, 0.9, 0.45, 0.4, 0.6, 0.6, 0.7, 0.9, 0.5, 0.8, 0.2, 0.05, 0.05, 0.5, 0.6])[m]
    t = m == CLOTH
    a, b = np.modf(np.abs(x / 0.92) + 40.25)[0] < 0.5, np.modf(np.abs(z / 0.92) + 40.1)[0] < 0.5
    c = np.where((a & b)[:, None], rgb("#88C0A8"), np.where((a | b)[:, None], rgb("#BCDECE"), rgb("#F8FCF4")))
    wv = 0.95 + 0.07 * ((np.floor(x * 24) + np.floor(z * 24)) % 2)
    base[t] = (c * wv[:, None])[t]
    X, Z = x - PC[0], z - PC[1]
    r = np.hypot(X, Z)
    t = m == PLATE
    ri = (np.abs(r - 1.80) < 0.045) | (np.abs(r - 1.66) < 0.018)
    base[t] = np.where(ri[:, None], rgb("#F08CA0"), rgb("#FFF8F4"))[t]
    t = m == CAKE
    k = np.round((y - 0.27) / 0.29)
    e = np.abs(y - 0.27 - 0.29 * k) / 0.135
    c = mix(rgb("#FFE4A8"), rgb("#D88A3C"), np.clip(e * 1.5 - 0.35, 0, 1))
    mt = rough(x * 4, z * 4, k, 3)
    up = np.abs(n[:, 1]) > 0.55
    c = np.where(up[:, None], mix(rgb("#F0B868"), rgb("#B8682A"), np.clip(mt * 2.0 - 0.45, 0, 1)), c)
    c = np.where(((chance(np.floor(x * 14), np.floor(y * 20), np.floor(z * 14)) < 0.10) & ~up)[:, None], c * 0.82, c)
    base[t] = c[t]
    t = m == RASP
    base[t] = mix(rgb("#B81E44"), rgb("#FF7A8C"), np.clip(0.5 + 0.5 * n[:, 1], 0, 1))[t]
    t = m == BLUEB
    base[t] = mix(rgb("#38408A"), rgb("#8A9AE0"), np.clip(0.6 * n[:, 1] + 0.3, 0, 1))[t]
    t = (m == POTM) | (m == LID)
    X, Y, Z = x - TC[0], y - 0.86, z - TC[1]
    col = np.zeros(len(x), int)
    for u, v, s in ((-0.36, 0.10, 0.30), (0.36, -0.20, 0.27), (0.10, 0.46, 0.20), (-0.72, -0.34, 0.18), (0.80, 0.28, 0.18)):
        q = daisy(X - u, Y - v, s)
        col = np.where((q > 0) & (Z > 0), q, col)
    c = np.stack([rgb("#A8C0EC"), rgb("#FFFFFF"), rgb("#FFD050")])[col]
    base[t] = np.where((m == POTM)[:, None], c, np.where((y > 1.72)[:, None], rgb("#FFFFFF"), rgb("#A8C0EC")))[t]
    t = m == CUPM
    ri = np.abs(y - 0.74) < 0.03
    dots = (np.hypot(np.modf(np.abs(np.arctan2(z - CU[1], x - CU[0]) * 3.2) + 10)[0] - 0.5, np.modf(y * 4.2)[0] - 0.5) < 0.17) & (y < 0.7)
    base[t] = np.where((ri | dots)[:, None], rgb("#FFF8F4"), rgb("#F8A8B8"))[t]
    t = m == HONEY
    hx = (np.abs(x + 2.75) < 0.26) & (np.abs(y - 0.42) < 0.20) & (z > -2.2)
    base[t] = np.where(hx[:, None], rgb("#FFF8E8"), mix(rgb("#E08A1E"), rgb("#FFC850"), np.clip(y * 1.2, 0, 1)))[t]
    q = daisy(x + 2.75, y - 0.42, 0.15)
    base[t & hx & (q == 1)] = rgb("#F8B030")
    base[t & hx & (q == 2)] = rgb("#8A5020")
    t = m == JAR
    base[t & (y > 0.5)] = np.where(((np.floor(x * 9) + np.floor(z * 9)) % 2 == 0)[:, None], rgb("#F08CA0"), rgb("#FFF4F0"))[t & (y > 0.5)]
    t = m == FLOWER
    # the middle of a daisy: near the axis of each
    best = np.full(len(x), 9.0)
    for j in range(6):
        a, l = j * 1.05 + 0.3, 1.55 + 0.35 * ((j * 0.618) % 1)
        best = np.minimum(best, np.sqrt((x + 0.55 - 0.55 * math.cos(a)) ** 2 + (y - l) ** 2 + (z + 2.9 - 0.38 * math.sin(a)) ** 2))
    base[t & (best < 0.095)] = rgb("#FFC840")
    return dict(base=base, gloss=gloss, thin=np.where((m == HONEY) | (m == SYRUP), 0.35, 0))


# ---- the wall behind the table is a plain soft color with a painted border; light of a window falls on it
def far_back(o, d):
    x, y, ok = far_away(d)
    return np.zeros((len(x), 3), F), np.zeros(len(x), F)


pic, cover, _ = shot.take(Scene(parts, surface, [((-9.5, -0.05, -4.4), (9.5, 2.9, 7.2))], SKY_, lamps=[] if DAY else [((-0.4, 4.6, 2.0), "#FFD090", 5.0)], **{**LIGHT, "bright": 1.05 if DAY else 0.40, "sun": (-0.55, 0.62, 0.40)}), None)
mask = cover > 0.5
# the far edge of the cloth hangs out of sight; a lace line closes it
top = np.array([np.argmax(mask[:, i]) if mask[:, i].any() else 0 for i in range(mask.shape[1])])
sheet = Sheet([(pic, mask)], 90)
kit.OWN.update(sheet.ink.values())
# the wall: soft stripes, painted; quiet where the clock is
layers = []
WL = ("#FCE4DC", "#F8D8D4", "#FFF4EC") if DAY else ("#2A2A60", "#26265A", "#34346C")
kit.OWN.update(WL)
hy = shot.spot(0, 0, -4.4)[1]
for i in range(-14, 15):
    layers.append(path(rect(i * 64 - 16, -1600, 32, 1600 + hy + 6), WL[1], 0.05, AT))
layers.append(path(rect(-2000, hy - 16, 4000, 5), WL[2], 0.06, AT))
layers.append(path(rect(-2000, hy - 9, 4000, 30), WL[2], 0.06, AT))
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# steam from the pancakes, from the spout and from the cup
sc = "#FFFFFF" if DAY else "#D8D0F0"
kit.OWN.add(sc)
def wisp(place, n, high, every, size, seed):
    out = []
    a, b = shot.spot(*place)
    for i in range(n):
        rows = []
        for j in range(26):
            u = 5 + 3.2 * math.sin(j * 0.36 + seed + i * 1.7)
            w = 1.9 * math.sin(math.pi * (j + 0.7) / 26.5)
            rows.append("".join("x" if abs(k - u) < w * (0.75 + 0.5 * (BAYER[j % 4][k % 4] + 0.5)) else "." for k in range(12)))
        out.append(pixels(rows, {"x": sc}, C * size, 0.6, AT, (round(a + (i - n / 2 + 0.5) * 17, 1), round(b, 1)), (0.5, 1), moves=[move("y", every, 0, -high, phase=round((i * 0.618 + seed) % 1, 3), ease="line"), move("x", every / 2, -4, 4, -4, phase=i * 0.4 % 1), move("scale", every, 0.7, 1.35, phase=round((i * 0.618 + seed) % 1, 3), ease="line"), move("alpha", every, (0, 0), (0.25, 0.42), (0.6, 0.22), (1, 0), phase=round((i * 0.618 + seed) % 1, 3))]))
    return out
layers += wisp((PC[0], 1.5, PC[1] - 0.2), 4, 66, 6, 1.0, 0.1)
layers += wisp((TC[0] - 1.48, 1.5, TC[1] + 0.2), 2, 48, 4, 0.8, 0.5)
layers += wisp((CU[0], 0.75, CU[1]), 2, 48, 6, 0.8, 0.3)
# a drop of syrup runs down the side, now and then; light plays on the butter
k_ = [shot.spot(PC[0] + 1.33 * math.cos(1.15), h, PC[1] + 1.33 * math.sin(1.15)) for h in (0.85, 0.16)]
kit.OWN.update(["#8A4414", "#D8903C"])
layers.append(pixels([".ab.", "aabb", "aabb", ".bb."], {"a": "#D8903C", "b": "#8A4414"}, C, 0.5, AT, (round(k_[0][0], 1), round(k_[0][1], 1)), moves=[move("y", 12, (0, 0), (0.55, round(k_[1][1] - k_[0][1], 1)), (1, round(k_[1][1] - k_[0][1], 1)), ease="line"), move("alpha", 12, (0, 0), (0.04, 1), (0.55, 1), (0.62, 0), (1, 0))]))
layers += twinkles(AT, C, [(*[round(v, 1) for v in shot.spot(*q)], 4) for q in ((PC[0] - 0.25, 1.52, PC[1] + 0.2), (TC[0] - 0.45, 1.45, TC[1] + 0.8), (-2.95, 0.9, -1.8))])
# a bee looks for the honey
kit.OWN.update(["#F8C030", "#3A2A34", "#E8F4FF", "#FFF2C0"])
a, b = shot.spot(-2.6, 1.7, -1.9)
way = along(24, lambda t: (round(a + 62 * math.sin(2 * math.pi * t) ** 3 + 26, 1), round(b - 16 + 15 * math.sin(6 * math.pi * t) + 8 * math.cos(2 * math.pi * t), 1)), 40, turn=False)
for q, r in enumerate((["..w.w...", "..www...", ".ybybyy.", "ybybybyk", ".ybybyy."], ["........", ".wwww...", ".ybybyy.", "ybybybyk", ".ybybyy."])):
    layers.append(pixels(r, {"w": "#E8F4FF", "y": "#F8C030", "b": "#3A2A34", "k": "#3A2A34"}, C * 0.9, 0.7, AT, (0, 0), moves=[*way, takes_turns(0.25, 2, q)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [WL[0], WL[0]], [0, 1], L, still=2.0)
