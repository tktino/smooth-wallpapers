"""Writes live.json: Rows of lavender run up to a small house of stone with cypresses; bees and butterflies are out, and later somebody turns on a light. Run it after changing anything here, then tools/build.py."""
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

AT = (0.5, 0.60)
shot = Shot(AT, (0, 3.2, 20), 0, 21, 142, 190, wide=486)
C = shot.cell
GRND, LAV, STONE, TILE, WOODM, GLASSM, CYP, TREEM, SHUT = range(9)
ROW = 1.18
HOUSE = (-3.4, -16.0)


def lie(x, z):
    """How high the land is."""
    return 0.9 * np.clip(-z / 20, 0, 1.4) ** 1.5 + 0.25 * np.sin(x * 0.16 + 1.0) * np.clip(-z / 14, 0, 1) - 0.04 * np.clip(-z - 26, 0, 40)


def parts(x, y, z):
    g = lie(x, z)
    Y = y - g
    yield Y * 0.8, GRND
    # bushes in rows that run away from us
    q = x / ROW
    i = np.round(q)
    dx = (q - i) * ROW
    f = (z < 19) & (z > -13.2)
    bz = z / 0.62
    k = np.round(bz)
    dz = (bz - k) * 0.62
    s = 0.86 + 0.28 * chance(i, k)
    r = np.sqrt((dx / 0.40) ** 2 + (dz / 0.46) ** 2 + ((Y - 0.10) / 0.56) ** 2) / s
    a = np.arctan2(dz, dx)
    d = (r - 1) * 0.30 + 0.05 * np.sin(a * 13 + k) * np.clip(r, 0, 1.4) + 0.05 * (rough(x * 9, y * 9, z * 9, 2) - 0.5)
    d = np.minimum(d, 0.22)
    yield np.where(f, d * 0.75, np.maximum(np.maximum(z - 18, -z - 12), 0.25)), LAV
    X, Z = x - HOUSE[0], z - HOUSE[1]
    Y = y - 0.62
    b = np.minimum(box(X, Y - 1.05, Z, 2.0, 1.15, 1.3), box(X - 2.75, Y - 0.70, Z + 0.1, 0.95, 0.80, 1.0))
    yield b, STONE
    ro = np.maximum(np.maximum(np.abs(Z) * 0.52 + (Y - 3.02) * 0.85, 2.0 - Y), np.abs(X) - 2.18)
    ro = np.minimum(ro, np.maximum(np.maximum(np.abs(Z + 0.1) * 0.52 + (Y - 2.14) * 0.85, 1.36 - Y), np.maximum(X - 3.85, 1.9 - X)))
    yield ro, TILE
    yield np.minimum(box(X + 1.1, Y - 2.95, Z, 0.24, 0.45, 0.24), box(X + 1.1, Y - 3.42, Z, 0.30, 0.05, 0.30)), STONE
    yield np.minimum(box(X - 0.25, Y - 0.52, Z - 1.30, 0.30, 0.60, 0.04), box(X - 0.3, Y - 1.35, Z - 1.6, 0.9, 0.04, 0.35)), WOODM
    w = [(-1.25, 0.72), (1.30, 0.72), (-1.25, 1.62), (0.2, 1.66), (1.30, 1.62), (2.75, 0.75)]
    yield np.min([box(X - u, Y - v, Z - (1.30 if u < 2.5 else 0.90), 0.20, 0.27, 0.04) for u, v in w], 0), GLASSM
    yield np.min([box(np.abs(X - u) - 0.33, Y - v, Z - (1.32 if u < 2.5 else 0.92), 0.11, 0.29, 0.035) for u, v in w], 0), SHUT
    c = None
    for u, v, h in ((-7.3, -15.4, 4.6), (-6.2, -16.6, 3.7), (1.1, -17.4, 4.3), (8.2, -20.0, 4.4), (-13.5, -20.0, 4.8), (13.5, -21.0, 4.2)):
        t = np.clip((y - lie(u, v)) / h, 0, 1)
        r = 0.52 * np.sin(np.pi * np.clip(t * 0.88 + 0.10, 0, 1)) ** 0.7
        e = np.maximum(np.hypot(x - u, z - v) - r + 0.10 * (rough(x * 4, y * 3, z * 4, 2) - 0.5), y - lie(u, v) - h) * 0.7
        c = e if c is None else np.minimum(c, e)
    yield c, CYP
    c = None
    for u, v, h in ((5.6, -17.5, 1.5), (10.8, -18.0, 1.7), (-10.4, -17.8, 1.6), (-16.5, -19.0, 1.8), (17.0, -19.0, 1.8)):
        g0 = lie(u, v)
        e = np.min([ball(x - u - 0.55 * math.cos(j * 2.4), y - g0 - h - 0.35 * math.sin(j * 1.7), z - v - 0.5 * math.sin(j * 2.4), 0.72, 0.55, 0.72) for j in range(6)] + [stick(x, y, z, (u, g0, v), (u + 0.15, g0 + h, v), 0.13, 0.08)], 0)
        c = e if c is None else np.minimum(c, e)
    yield (c + 0.10 * (rough(x * 5, y * 5, z * 5, 2) - 0.5)) * 0.8, TREEM


def build(s):
    lit = s.get("lit", 0)
    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#C8B898", "#A078D0", "#F0DCC0", "#D8805A", "#8A6248", "#8AA0C0", "#4E7A5A", "#8AAA68", "#7AA0B8")])[m].copy()
        emit = np.zeros_like(base)
        k = rough(x * 3, y * 3, z * 3, 3)
        t = m == GRND
        fld = z > -13.2
        e = mix(rgb("#C8A48C"), rgb("#E8CCB0"), k)
        g = mix(rgb("#98B070"), rgb("#C8CC88"), k)
        base[t] = np.where(fld[:, None], e, g)[t]
        t = m == LAV
        i, j = np.round(x / ROW), np.round(z / 0.62)
        Y = y - lie(x, z)
        f = np.clip(Y / 0.62, 0, 1)
        sp1 = chance(np.floor(x * 15), np.floor(y * 13), np.floor(z * 15))
        lo, mi, hi = rgb("#8A9A78"), rgb("#A884DC"), rgb("#E4CCFF")
        c = mix(lo, mi, np.clip(f * 2.6 - 0.35, 0, 1))
        c = mix(c, np.broadcast_to(hi, c.shape), np.clip((f - 0.35) * 1.3, 0, 1) * (0.35 + 0.65 * sp1))
        c = np.where(((sp1 > 0.93) & (f > 0.4))[:, None], rgb("#F0D0FF"), c) * (0.86 + 0.26 * chance(i, j))[:, None]
        base[t] = c[t]
        t = m == STONE
        r = np.floor(y / 0.17)
        q = (np.modf(np.abs(y / 0.17))[0] < 0.14) | (np.modf(np.abs((x + z) / 0.36 + chance(r)) + 60)[0] < 0.08)
        base[t] = np.where(q[:, None], rgb("#C8AC90"), mix(rgb("#E8CCA8"), rgb("#FFF0DC"), chance(np.floor((x + z) / 0.36 + chance(r)), r)))[t]
        t = m == TILE
        base[t] = np.where((np.abs(np.modf(np.abs(x / 0.20) + 60)[0] - 0.5) < 0.22)[:, None], rgb("#E8936A"), rgb("#B8603E"))[t] * (0.80 + 0.35 * k[t])[:, None]
        t = m == GLASSM
        X = x - HOUSE[0]
        mu = (np.abs(np.modf(np.abs(y * 3.4))[0] - 0.5) > 0.44)
        on = t & ~mu & (((X < -0.8) & (y < 1.8)) | (not DAY) & (np.abs(X - 1.3) < 0.4) & (y > 1.8)) & (lit > 0)
        on0 = t & ~mu & ((not DAY) & (np.abs(X - 1.3) < 0.4) & (y < 1.8))
        base[t] = rgb("#7A94B8" if DAY else "#222A5C")
        base[t & mu] = rgb("#FFF4E4")
        emit[on | on0] = rgb("#FFD070") * (1.0 if DAY else 1.2)
        t = (m == CYP) | (m == TREEM)
        base[t] = base[t] * (0.6 + 0.8 * rough(x * 5, y * 5, z * 5, 2))[t][:, None]
        t = m == SHUT
        base[t & (np.modf(np.abs(y * 12))[0] < 0.4)] *= 0.72
        return dict(base=base, emit=emit, gloss=np.where(m == GLASSM, 0.6, 0.03), thin=np.where(m == LAV, 0.35, 0))
    return Scene(parts, surface, [((-24, -0.6, -40), (24, 1.8, 18.5)), ((-18, 0, -22), (18.5, 6.6, -14))], SKY_, **LIGHT)


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    if DAY:
        out.append((far(np.broadcast_to(rgb("#FFF4D4") * 1.4, (len(x), 3))), ok & (np.hypot(x - 17, y - 10.5) < 5.0)))
    else:
        q = np.maximum(np.hypot(x - 17, y - 12) - 4.2, 3.6 - np.hypot(x - 15, y - 13)) < 0
        out.append((far(np.broadcast_to(rgb("#FFF6E0") * V(8.0, 5.6, 2.5), (len(x), 3))), ok & q))
    cols = [("#B0A8DC", "#D8C8EC"), ("#A0A0D0", "#C8B8DC"), ("#90A8A8", "#B8C8A8")] if DAY else [("#363680", "#4A4694"), ("#2C2E70", "#3E3E84"), ("#26305E", "#364470")]
    for k, (h, a) in enumerate(((1.0, 13.0), (-0.5, 8.0), (-2.6, 5.0))):
        e = h + a * (rough(x / 30 + 2.1 * k + 4, k * 5.0, 0.0, 4) - 0.25)
        t = rough(x * 0.35 + k, y * 0.8, 0.0, 4)
        c = mix(rgb(cols[k][0]), rgb(cols[k][1]), np.clip(t * 1.5 - 0.25, 0, 1))
        if k == 2:
            c = np.where((np.modf(np.abs(x / 5 + y * 0.6) + 20)[0] < 0.10)[:, None], c * 0.86, c)
        out.append((far(c), ok & (y < e)))
    return layer(out)


pic, cover, _ = shot.take(build({}), far_back)
mask = cover > 0.5
LIT = changed(shot, build(dict(lit=1)), pic, mask, far_back)
sheet = Sheet([(pic, mask), LIT], 88)
kit.OWN.update(sheet.ink.values())
clo, cm = puffs(300, 44, 5, *(("#FFF8F4", "#FCE4EC", "#DCCCEC") if DAY else ("#5A5AA4", "#46468E", "#343474")), many=3)
cs_ = Sheet([(clo, cm)], 12)
kit.OWN.update(cs_.ink.values())
sky_ = [dict(q_, moves=[move("x", 24, -10, 10, -10)]) for q_ in cs_.cut(cs_.rows(clo, cm), 2.2, 0.04, AT, (0, -226))]

layers = ([] if DAY else [*stars(60, 8, 0.36)]) + sky_
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
layers += showing(shot, sheet, LIT, 24, (0, 0), (0.45, 1), (0.95, 0), (1, 0), depth=0.32)
hx, hy = shot.spot(HOUSE[0] - 1.1, 4.1, HOUSE[1])
from world import smoke
layers += smoke(AT, (round(hx, 1), round(hy, 1)), C, "day" if DAY else "night", wind=26, high=44, n=4, every=12, depth=0.33)
# butterflies and bees by day, glowworms by night
if DAY:
    kit.OWN.update(["#FFFFFF", "#FFD86A", "#6A4A6A", "#F8C030", "#3A2A34", "#E8F4FF"])
    for i in range(4):
        cx, cy = ((-70, 60), (60, 110), (10, 190), (110, 30))[i]
        way = along(24, lambda t, i=i, cx=cx, cy=cy: (round(cx + 58 * math.sin(2 * math.pi * t) + 12 * math.sin(6 * math.pi * t), 1), round(cy + 24 * math.sin(4 * math.pi * t + i) - 6 * math.cos(10 * math.pi * t), 1)), 30, phase=i * 0.22, turn=False)
        c = "#FFFFFF" if i % 2 else "#FFD86A"
        for q, r in enumerate((["cc...cc", "cccbccc", ".ccbcc.", ".cc.cc."], ["..c.c..", "..cbc..", "..cbc..", "...c..."])):
            layers.append(pixels(r, {"c": c, "b": "#6A4A6A"}, C * (1.0 + 0.2 * i), 0.6, AT, (0, 0), moves=[*way, dict(takes_turns(0.5, 2, q), phase=i * 0.2)]))
    for i in range(3):
        cx, cy = ((-30, 130), (80, 170), (-100, 210))[i]
        way = along(12, lambda t, i=i, cx=cx, cy=cy: (round(cx + 34 * math.sin(2 * math.pi * t), 1), round(cy + 15 * math.sin(6 * math.pi * t + i), 1)), 24, phase=i * 0.3, turn=False)
        layers.append(pixels(["..ww..", ".wwww.", "ybybyb", "ybybyy", ".byby."], {"w": "#E8F4FF", "y": "#F8C030", "b": "#3A2A34"}, C, 0.62, AT, (0, 0), moves=way))
else:
    kit.OWN.update(["#FFF0A0", "#D8FF9A"])
    layers += rise(AT, (0, 190), C, 12, 340, 190, ("#FFF0A0", "#D8FF9A"), every=12, seed=4, size=(1.0, 1.5), most=0.95)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#A8B4E8", "#D0C0E4", "#F4CCE0", "#FFE0CC"] if DAY else ["#121848", "#26286C", "#423E88", "#6A5098"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.46, 0.60], L, still=15.0)
