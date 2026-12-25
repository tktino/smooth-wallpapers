"""Writes live.json: A brass model of the planets on a table in an old study; the planets go round, each at its own pace. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")])
LIGHT = dict(sun=(-0.55, 0.60, 0.58), warm="#FFE6BC" if DAY else "#8A90E0", bright=1.05 if DAY else 0.40, cool="#A8A8D8" if DAY else "#5A58A8", dim=0.66)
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

AT = (0.5, 0.70)
shot = Shot(AT, (0, 6.2, 14), 0, 33, 190, 142, wide=400)
WALL, TABLE, BRASS, DARKB, RINGS, BOOK, PAGE, GLOBE, CANDLE, WAX, MAP, GLASS = range(12)
RAD = [0.92, 1.36, 1.86, 2.40, 2.92, 3.42]                       # the rings of the six planets
TOP = 1.55                                                       # how high they are


def parts(x, y, z):
    yield z + 5.2, WALL
    yield np.maximum(y, z - 60), TABLE
    q = np.hypot(x, z)
    yield turned(q, y, [(0, 1.30), (0.05, 1.34), (0.13, 1.30), (0.17, 1.12), (0.22, 1.08)]), DARKB
    a = np.arctan2(z, x)
    yield np.minimum(turned(q, y, [(0.22, 0.42), (0.30, 0.40), (0.38, 0.16), (0.60, 0.11), (0.74, 0.20), (0.84, 0.11), (1.30, 0.085), (1.42, 0.16), (1.52, 0.10), (1.56, 0.05)]), np.maximum(np.abs(q - 1.20) - 0.035, np.abs(y - 0.20) - 0.035)), BRASS
    # the wheels in the foot, seen from above
    for u, v, r, h, n in ((0.62, 0.48, 0.38, 0.30, 16), (-0.66, 0.38, 0.30, 0.34, 12), (-0.1, -0.7, 0.34, 0.30, 14)):
        rr = np.hypot(x - u, z - v)
        b = np.arctan2(z - v, x - u)
        g = np.maximum(rr - r - 0.028 * np.sign(np.sin(b * n)), np.abs(y - h) - 0.025)
        g = np.maximum(g, -np.maximum(np.abs(rr - r * 0.55) - r * 0.20, np.abs(np.sin(b * 2)) * -1 * rr + 0.05))
        yield np.minimum(g * 0.6, np.maximum(rr - 0.05, np.abs(y - 0.28) - 0.12)), BRASS
    d = None
    for i, r in enumerate(RAD):
        e = np.hypot(q - r, y - TOP) - 0.030
        d = e if d is None else np.minimum(d, e)
    for i in range(6):                                           # six arms that carry the rings
        b = math.radians(i * 60 + 20)
        A, B = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
        d = np.minimum(d, np.maximum(np.maximum(np.abs(B) - 0.020, np.abs(y - TOP + 0.045) - 0.018), np.maximum(0.05 - A, A - RAD[-1])))
    yield d, RINGS
    # books, a globe, a candle
    yield np.min([box(*(lambda s, t, o: (s, y - o, t))(*spin(x - 2.9, z + 3.3, w), o), a_, 0.15, 0.62, 0.03) for o, w, a_ in ((0.15, 12, 0.95), (0.46, -8, 0.85), (0.77, 20, 0.75))], 0), BOOK
    yield np.minimum(box(*(lambda s, t: (s, y - 0.10, t))(*spin(x + 1.45, z - 4.6, -14)), 1.05, 0.05, 0.75, 0.02), 99), PAGE
    yield ball(x + 2.75, y - 1.22, z + 3.3, 0.80), GLOBE
    G = np.hypot(x + 2.75, z + 3.3)
    ar = np.maximum(np.abs(np.hypot(np.hypot(x + 2.75, y - 1.22), z + 3.3) - 0.92) - 0.035, np.abs(z + 3.3) - 0.045)
    yield np.min([np.maximum(ar, -(y - 0.1)), turned(G, y, [(0, 0.48), (0.06, 0.50), (0.12, 0.30), (0.2, 0.10), (0.36, 0.08), (0.42, 0.0)])], 0) * 0.9, BRASS
    K = np.hypot(x - 1.85, z - 4.3)
    yield np.minimum(turned(K, y, [(0, 0.40), (0.04, 0.44), (0.10, 0.42), (0.12, 0.18), (0.30, 0.15), (0.32, 0.0)]), np.maximum(np.abs(np.hypot(x - 2.37, y - 0.18) - 0.13) - 0.025, np.abs(z - 4.3) - 0.03)), BRASS
    yield np.maximum(K - 0.105 - 0.012 * np.sin(np.arctan2(z - 4.3, x - 1.85) * 5 + y * 3), np.abs(y - 0.55) - 0.40) * 0.9, WAX


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8BC8A", "#6A3E28", "#D8A048", "#4A2A1E", "#E0AC50", "#8A3A30", "#F0E0B8", "#C8A468", "#D8A048", "#F4E8CC", "#F0E0B8", "#FFFFFF")])[m].copy()
    emit = np.zeros_like(base)
    w = m == WALL                                                # an old chart of the sky, drawn with brown ink
    k = rough(x * 1.2, y * 1.2, 0.0, 5)
    c = mix(rgb("#E4CC9C"), rgb("#C4A068"), np.clip(k * 1.6 - 0.35, 0, 1))
    r = np.hypot(x, y - 1.3)
    a = np.arctan2(y - 1.3, x)
    ink = np.min([np.abs(r - q) for q in (3.1, 3.2, 4.3, 5.6, 5.68)], 0) < 0.022
    ink |= (np.abs(np.modf(np.abs(a / 0.2618 + 40))[0] - 0.5) > 0.5 - 0.020 / np.maximum(r, 0.3) / 0.2618) & (r > 3.2) & (r < 5.6)
    ink |= (np.abs(np.modf(np.abs(a / 0.0436 + 40))[0] - 0.5) > 0.36) & (r > 5.45) & (r < 5.6)
    s = np.hypot(np.modf(np.abs(a / 0.2618 + 40))[0] - 0.3 - 0.4 * chance(np.floor(a / 0.2618 + 40)), (r - 3.75 - 0.3 * chance(np.floor(a / 0.2618 + 40), 2.0)) * 2.0) < 0.10
    c = np.where((ink | (s & (r > 3.2) & (r < 4.3)))[:, None], c * 0.60, c)
    base = np.where(w[:, None], c * (V(0.80, 0.80, 0.80) if DAY else V(0.34, 0.31, 0.46)), base)
    t = m == TABLE
    i = np.floor(z / 0.9)
    base = np.where(t[:, None], mix(rgb("#5A3220"), rgb("#8A5434"), np.clip(rough(x * 0.7, z * 8, i, 4) * 1.5 - 0.25, 0, 1)) * np.where(np.modf(np.abs(z / 0.9 + 40))[0] < 0.025, 0.5, 1.0)[:, None], base)
    b = m == BOOK
    lv = np.clip(np.floor(y / 0.31), 0, 2).astype(int)
    yy = np.modf(np.abs(y / 0.31))[0]
    base = np.where(b[:, None], np.stack([rgb("#8A3A30"), rgb("#2E5A68"), rgb("#5A6A34")])[lv], base)
    pg = b & (np.abs(yy - 0.48) < 0.34) & (np.abs(n[:, 0]) > 0.6)
    base = np.where(pg[:, None], rgb("#F0E0B8") * (0.85 + 0.15 * np.sign(np.sin(y * 160)))[:, None], base)
    base = np.where((b & (np.abs(n[:, 2]) > 0.6) & (np.abs(np.modf(np.abs(x * 2.2))[0] - 0.5) < 0.05))[:, None], rgb("#E0B860"), base)
    g = m == PAGE
    A, B = spin(x + 1.45, z - 4.6, -14)
    wr = (np.abs(np.modf(np.abs(B * 8 + 20))[0] - 0.5) < 0.15) & (np.abs(np.abs(A) - 0.52) < 0.38) & (np.abs(B) < 0.58) & (chance(np.floor(A * 14), np.floor(B * 8 + 20)) < 0.8)
    dr = (np.abs(np.hypot(A - 0.52, B + 0.18) - 0.24) < 0.022) | (np.abs(np.hypot(A - 0.52, B + 0.18) - 0.11) < 0.02)
    wr = np.where(np.hypot(A - 0.52, B + 0.18) < 0.30, dr, wr)
    base = np.where(g[:, None], np.where(wr[:, None], rgb("#7A5038"), base * (1 - 0.35 * np.exp(-(A / 0.06) ** 2))[:, None]), base)
    l = m == GLOBE
    la = rough(x * 1.5 + 9, y * 1.5, z * 1.5, 4)
    c = np.where((la > 0.54)[:, None], rgb("#C89858"), rgb("#7AA0A0"))
    c = np.where((np.abs(la - 0.54) < 0.015)[:, None], rgb("#7A5038"), c)
    c = np.where((np.abs(np.modf(np.abs((y - 1.22) * 4 + 20))[0] - 0.5) < 0.05)[:, None], c * 0.75, c)
    base = np.where(l[:, None], c, base)
    me = (m == BRASS) | (m == RINGS)
    return dict(base=base, emit=emit, metal=np.where(me, 0.55, 0), gloss=np.where(me, 0.5, np.where(t | l | (m == DARKB), 0.25, 0.04)))


CL = shot.spot(1.85, 1.08, 4.3)
LAMPS = [((0, TOP + 0.35, 0), "#FFD070", 1.5), ((1.85, 1.3, 4.3), "#FFA850", 1.2 if DAY else 2.4)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-7, -0.05, -5.3), (7, 8.5, 8.6))], SKY_, **LIGHT, lamps=LAMPS))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 6, 40, "#8A6E48" if DAY else "#2E2638")
# ---- the planets, each lit by the little sun in the middle; and that sun
def globe_scene(size, c1, c2, kind, ring=False):
    def q(x, y, z):
        yield ball(x, y - size - 0.10, z, size), 0
        yield np.maximum(np.hypot(x, z) - 0.028, np.abs(y - 0.06) - 0.10), 1
        if ring:
            a, b = spin(y - size - 0.10, x, 18)
            yield np.maximum(np.abs(np.hypot(b, z) - size * 1.62) - size * 0.34, np.abs(a) - 0.014) * 0.8, 2
    def f(p, n, m):
        x, y, z = p.T
        Y = (y - size - 0.10) / size
        if kind == "band":
            k = np.modf(np.abs(Y * 2.6 + 0.25 * rough(x * 4, y * 9, z * 4, 3) + 9))[0]
            c = np.where((k < 0.5)[:, None], rgb(c1), rgb(c2))
        else:
            k = rough(x / size * 1.6 + 3, Y * 1.6, z / size * 1.6 + size * 9, 4)
            c = np.where((k > 0.52)[:, None], rgb(c2), rgb(c1))
        if kind == "earth":
            c = np.where((np.abs(Y) > 0.86)[:, None], rgb("#F8FCFF"), c)
        c = np.where((m == 1)[:, None], rgb("#D8A048"), np.where((m == 2)[:, None], rgb("#E8C890"), c))
        return dict(base=c, gloss=np.full(len(x), 0.35), metal=np.where(m == 1, 0.5, 0))
    return Scene(q, f, [((-size * 2.1 - 0.02, -0.05, -size * 2.1 - 0.02), (size * 2.1 + 0.02, size * 2 + 0.14, size * 2.1 + 0.02))], SKY_, **{**LIGHT, "sun": (-0.45, 0.45, 0.72), "bright": LIGHT["bright"] * (1.0 if DAY else 1.9)})
PLAN = [(0.105, "#A89080", "#C8B4A0", "rock", 0), (0.15, "#F0C878", "#D89A50", "band", 0), (0.165, "#3A80C8", "#5AA850", "earth", 0), (0.135, "#C8583A", "#E08A5A", "rock", 0), (0.30, "#E8C498", "#B87848", "band", 0), (0.235, "#E8CC90", "#C8A060", "band", 1)]
PP = []
for size, a, b, kind, ring in PLAN:
    s_ = Shot(AT, (0, 6.2, 14), 0, 36, 46, 8, wide=54)
    p_, c_, _ = s_.take(globe_scene(size, a, b, kind, ring), None, 4)
    PP.append((p_, c_ > 0.5))
sheet = Sheet([(pic, mask)], 88, (wall_,))
toys = Sheet(PP, 50)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
sx, sy = shot.spot(0, TOP + 0.36, 0)
yy, xx = np.mgrid[0:27, 0:27].astype(F) - 13
q = np.hypot(xx, yy)
sunr = ["".join("." if v > 13.2 else "c" if v > 11.4 else "b" if v > 8.0 or (a + b) % 3 == 0 and v > 5.5 else "a" for b, v in enumerate(r)) for a, r in enumerate(q)]
SI = {"a": "#FFF6C8", "b": "#FFD860", "c": "#F0A030"}
kit.OWN.update(SI.values())
EV = [4, 6, 8, 12, 24, 24]
back_, front = [], []
for i, (r, e) in enumerate(zip(RAD, EV)):
    ph = (i * 0.382) % 1
    def way(t, r=r):
        a = 2 * math.pi * t
        x, y = shot.spot(-r * math.cos(a), TOP + 0.02, -r * math.sin(a))
        return round(x, 1), round(y, 1)
    mv = along(e, way, 36, phase=ph, turn=False)
    size = move("scale", e, *[round(14 / (14 + r * math.sin(2 * math.pi * k / 12)), 3) for k in range(13)], phase=ph)
    rows = toys.rows(*PP[i])
    hold = (0.5, 46 / 54)
    back_.append((r, lone(rows, toys.ink, C, 0.40 - 0.01 * i, AT, (0, 0), hold, moves=[*mv, size, move("alpha", e, (0, 1), (0.5, 0), (1, 1), phase=ph, ease="step")])))
    front.append((r, lone(rows, toys.ink, C, 0.50 + 0.01 * i, AT, (0, 0), hold, moves=[*mv, size, move("alpha", e, (0, 0), (0.5, 1), (1, 0), phase=ph, ease="step")])))
layers += [q for _, q in sorted(back_, key=lambda v: -v[0])]
layers += halo(AT, [(sx, sy, 88)], "#FFD070", 0.34 if DAY else 0.44, every=6, depth=0.44, levels=5, alpha=(0.8, 1, 0.8))
layers.append(dict(pixels(sunr, SI, C, 0.45, AT, (round(sx, 1), round(sy, 1))), _glow="fire"))
layers += [q for _, q in sorted(front, key=lambda v: v[0])]
layers += burning(AT, (round(CL[0], 1), round(CL[1] + 8, 1)), C, 0.62)
layers += halo(AT, [(CL[0], CL[1] - 8, 70)], "#FFB45A", 0.24 if DAY else 0.36, every=3, depth=0.72, levels=4)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=2.0)
