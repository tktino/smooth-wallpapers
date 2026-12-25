"""Writes live.json: A guitar leans on the wall of a warm room; its strings hum and notes float off. Run it after changing anything here, then tools/build.py."""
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
from cats import *
from cats import dress
L = 24
SKY_ = fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")])
LIGHT = dict(sun=(-0.55, 0.60, 0.58), warm="#FFE6BC" if DAY else "#8A90E0", bright=1.05 if DAY else 0.40, cool="#A8A8D8" if DAY else "#5A58A8", dim=0.66)
def planks(x, z, a="#B87848", b="#8A5432", wide=0.42):
    """Floor boards that run towards us."""
    i = np.floor(x / wide)
    j = np.floor(z / 2.6 + chance(i))
    c = mix(rgb(a), rgb(b), chance(i, j)) * (0.82 + 0.30 * rough(x * 9, z * 1.1, i * 0.37, 3))[:, None]
    e = (np.abs(np.modf(np.abs(x / wide) + 50)[0] - 0.0) < 0.05) | (np.modf(np.abs(z / 2.6 + chance(i)) + 50)[0] < 0.010)
    return np.where(e[:, None], c * 0.55, c)



shot = Shot((0.5, 0.80), (0, 2.6, 13), 0, 44, 196, 92, wide=400)
WALL, FLOOR, SKIRT, TOPW, SIDEW, NECK, BRIDGE, STR, PEG, RUG, AMPB, CLOTH, POT, LEAF, STAND = range(15)
TILT = -7
K = 0.80                                                         # the size of the guitar


def own(x, y, z):
    """The guitar's own space: it stands on its lower end, leaning back and a little to the side."""
    Y, Z = spin(y - 0.04, z + 0.55, -9)
    X, Y = spin(x + 0.05, Y, TILT)
    return X / K, Y / K, Z / K


def outline(X, Y):
    lo = np.hypot(X, (Y - 0.88) / 0.93) - 0.90
    up = np.hypot(X, (Y - 2.02) / 0.95) - 0.655
    return melt(lo, up, 0.30)


def guitar(X, Y, Z):
    o = outline(X, Y)
    yield np.maximum(o, np.abs(Z) - 0.22) * 0.8, SIDEW
    hole = np.hypot(X, Y - 1.78) - 0.285
    yield np.maximum(np.maximum(np.maximum(o - 0.012, np.abs(Z - 0.235) - 0.022), -hole), -9) * 0.8, TOPW
    n = np.maximum(np.maximum(np.abs(X) - 0.185 + 0.012 * (Y - 2), np.abs(Z - 0.255) - 0.065), np.maximum(1.98 - Y, Y - 4.42))
    head = np.maximum(np.maximum(np.abs(X) - 0.205 - 0.03 * np.sin((Y - 4.4) * 6), np.abs(Z - 0.25) - 0.045), np.maximum(4.40 - Y, Y - 5.08 + 0.05 * np.cos(X * 14)))
    yield np.minimum(n, head) * 0.9, NECK
    yield np.minimum(box(X, Y - 0.72, Z - 0.275, 0.32, 0.055, 0.030, 0.02), box(X, Y - 0.745, Z - 0.305, 0.24, 0.014, 0.022)), BRIDGE
    k = np.min([np.minimum(np.hypot(Y - 4.52 - 0.18 * j, Z - 0.25) - 0.022 + 99 * ((np.abs(X) > 0.30) | (np.abs(X) < 0.18)), ball(np.abs(X) - 0.315, Y - 4.52 - 0.18 * j, Z - 0.25, 0.035, 0.055, 0.045)) for j in range(3)], 0)
    yield k, PEG


def parts(x, y, z):
    yield z + 1.75, WALL
    yield y, FLOOR
    yield np.maximum(z + 1.66, y - 0.36), SKIRT
    for d, m in guitar(*own(x, y, z)):
        yield d * K, m
    yield np.maximum(np.hypot(x / 1.15, z - 1.1) - 2.0, np.abs(y - 0.02) - 0.03), RUG
    yield box(x + 1.75, y - 0.72, z + 0.75, 0.72, 0.70, 0.42, 0.06), AMPB
    yield box(x + 1.75, y - 0.62, z + 0.36, 0.60, 0.46, 0.05, 0.03), CLOTH
    yield turned(np.hypot(x - 1.95, z + 0.6), y, [(0, 0.30), (0.1, 0.36), (0.55, 0.46), (0.68, 0.50), (0.74, 0.46)]), POT
    lv = None
    for j in range(11):
        a, e = j * 2.4, 0.35 + 0.85 * ((j * 0.618) % 1)
        t = np.array([math.cos(a), 0, math.sin(a)])
        A, B = (x - 1.95) * t[0] + (z + 0.6) * t[2], -(x - 1.95) * t[2] + (z + 0.6) * t[0]
        h = 0.72 + 1.5 * (1 - 0.35 * e)
        u = np.clip((y - 0.7) / (h - 0.7), 0, 1)
        w = 0.15 * np.sin(np.pi * np.clip(u * 0.94 + 0.05, 0, 1)) ** 0.6
        q = np.maximum(np.maximum(np.abs(B) - w, np.abs(A - e * 0.75 * u ** 1.7) - 0.018), np.maximum(0.6 - y, y - h)) * 0.6
        lv = q if lv is None else np.minimum(lv, q)
    yield lv, LEAF


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#B86A4A", "#B87848", "#F4E8D8", "#E8A050", "#8A4A28", "#5A3220", "#2E1C18", "#F8F0D8", "#F0E0B0", "#B8483A", "#3E4A5A", "#C8B088", "#F0ECE0", "#4E9A4E", "#5A4030")])[m].copy()
    w = m == WALL
    base = np.where(w[:, None], base * (0.92 + 0.10 * rough(x * 3, y * 3, 0.0, 4))[:, None] * (V(1, 1, 1) if DAY else V(0.40, 0.36, 0.50)), base)
    f = m == FLOOR
    base = np.where(f[:, None], planks(x, z), base)
    X, Y, Z = own(x, y, z)
    t = m == TOPW
    o = outline(X, Y)
    c = mix(rgb("#F0A858"), rgb("#D07A34"), np.clip(rough(X * 11, Y * 0.8, 0.0, 4) * 1.6 - 0.3, 0, 1))
    c = mix(c, np.broadcast_to(rgb("#8A3A1E"), c.shape), np.clip((o + 0.20) / 0.22, 0, 1) ** 2 * 0.85)
    c = np.where((np.abs(o + 0.022) < 0.012)[:, None], rgb("#FFF0D0"), c)
    r = np.hypot(X, Y - 1.78)
    c = np.where(((r > 0.31) & (r < 0.40))[:, None], np.where((np.modf(np.arctan2(X, Y - 1.78) * 6 + 40)[0] < 0.5)[:, None], rgb("#2E1C18"), rgb("#F4E4C0")), c)
    g = np.hypot((X - 0.30) / 0.8, (Y - 1.42) / 1.15) < 0.27
    c = np.where((g & (r > 0.40))[:, None], rgb("#4A2018"), c)
    base = np.where(t[:, None], c, base)
    k = m == NECK
    fr = np.zeros(len(x), bool)
    dots = np.zeros(len(x), bool)
    for j in range(1, 17):
        fy = 0.74 + 3.68 * 2 ** (-j / 12)
        fr |= np.abs(Y - fy) < 0.011
        if j in (3, 5, 7, 9, 12, 15):
            dots |= np.hypot(X, Y - fy - 0.05) < 0.026
    kk = k & (Y < 4.40) & (Z > 0.30)
    base = np.where((kk & fr)[:, None], rgb("#E8DCC0"), np.where((kk & dots)[:, None], rgb("#FFF8E8"), base))
    base = np.where((k & (Y > 4.42))[:, None], rgb("#7A4426"), base)
    d = np.hypot(x / 1.15, z - 1.1)
    ru = m == RUG
    zz = np.modf(d * 2.2 + 0.10 * np.sin(np.arctan2(z - 1.1, x) * 24))[0]
    base = np.where(ru[:, None], np.stack([rgb("#B8483A"), rgb("#F0D8A8"), rgb("#2E6A78"), rgb("#E8A048")])[(np.floor(d * 2.2 + 0.10 * np.sin(np.arctan2(z - 1.1, x) * 24)).astype(int)) % 4] * (0.88 + 0.16 * chance(np.floor(x * 24), np.floor(z * 24)))[:, None], base)
    cl = m == CLOTH
    base = np.where(cl[:, None], base * (0.80 + 0.3 * ((np.floor(x * 26) + np.floor(y * 26)) % 2))[:, None], base)
    kn = (m == AMPB) & (y > 1.17) & (z > -0.4) & (np.hypot(np.modf(np.abs(x * 4 + 40))[0] - 0.5, (y - 1.28) * 4) < 0.24)
    base = np.where(kn[:, None], rgb("#F0E0B0"), base)
    l = m == LEAF
    base = np.where(l[:, None], base * (0.72 + 0.5 * rough(x * 6, y * 6, z * 6, 2))[:, None], base)
    return dict(base=base, gloss=np.where(t | (m == SIDEW), 0.40, np.where((m == PEG) | (m == POT), 0.3, 0.05)), thin=np.where(l, 0.35, 0))


pic, cover, _ = shot.take(Scene(parts, surface, [((-6, -0.05, -1.8), (6, 6.5, 8.0))], SKY_, **LIGHT, lamps=[] if DAY else [((-2.2, 3.2, 1.2), "#FFB868", 4.5)]))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 2, 26, "#A05A40" if DAY else "#2E2038")
sheet = Sheet([(pic, mask)], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the strings hum: a light line on each that comes and goes as they are touched one after another
def world(X, Y, Z):
    X, Y, Z = X * K, Y * K, Z * K
    a, b = math.radians(TILT), math.radians(-9)
    x, y1 = None, None
    for s in (1, -1):                                            # spin the other way round
        u, v = X * math.cos(a) - s * Y * math.sin(a), s * X * math.sin(a) + Y * math.cos(a)
        q = spin(np.array(u), np.array(v), TILT)
        if abs(q[0] - X) < 1e-6 and abs(q[1] - Y) < 1e-6:
            x, y1 = u, v
    for s in (1, -1):
        u, v = y1 * math.cos(b) - s * Z * math.sin(b), s * y1 * math.sin(b) + Z * math.cos(b)
        q = spin(np.array(u), np.array(v), -9)
        if abs(q[0] - y1) < 1e-6 and abs(q[1] - Z) < 1e-6:
            return x - 0.05, u + 0.04, v - 0.55
kit.OWN.update(["#FFFFFF", "#FFF0B0"])
a, b = shot.spot(*world(0, 0.76, 0.34)), shot.spot(*world(0, 4.42, 0.34))
n = int(abs(b[1] - a[1]) / C)
wide = int(abs(b[0] - a[0]) / C) + 18
left = min(a[0], b[0]) - 8 * C
def line(i, bend):
    """Where string i is in every pixel row; all six run side by side, two pixels apart."""
    return [int(round((b[0] + (a[0] - b[0]) * j / n - left) / C + bend * math.sin(math.pi * j / n))) - 5 + 2 * i for j in range(n)]
def drawn(strings, bend=0.0):
    rows = [["."] * wide for _ in range(n)]
    for i in strings:
        for j, q in enumerate(line(i, bend)):
            rows[j][max(0, min(wide - 1, q))] = "s" if i < 3 else "t"
    return ["".join(r) for r in rows]
INK = {"s": "#C89A5A", "t": "#D8CCB0"} if DAY else {"s": "#8A6A50", "t": "#A098A0"}
kit.OWN.update(INK.values())
at_ = (round(left, 1), round(b[1], 1))
layers.append(pixels(drawn(range(6)), INK, C, 0.35, shot.at, at_, (0, 0)))
for i in range(6):
    ks = [(0, 0), (0.03 + 0.10 * i, 0), (0.04 + 0.10 * i, 1), (0.16 + 0.10 * i, 0.5), (0.30 + 0.10 * i, 0), (1, 0)]
    for f in (0, 1):
        layers.append(pixels(drawn([i], 1.0 if f else -1.0), {"s": "#FFF0B0", "t": "#FFFFFF"}, C, 0.36 + 0.01 * i, shot.at, at_, (0, 0), alpha=0.9, moves=[move("alpha", 6, *ks), move("alpha", 0.25, *(((0, 1), (0.5, 0), (1, 1)) if f else ((0, 0), (0.5, 1), (1, 0))), ease="step")]))
NOTES = [["....aa.", "....aaa", "....a.a", "....a..", "....a..", ".aaaa..", "aaaaa..", "aaaab..", ".bbb..."], ["...aaaaaaaa", "...aaaaaaaa", "...a......a", "...a......a", "...a......a", ".aaa...aaaa", "aaaa..aaaaa", "aaab..aaaab", ".bb....bbb."], ["....a.", "....a.", "....a.", "....a.", "....a.", ".aaaa.", "aaaaa.", "aaaab.", ".bbb.."]]
COL = [("#FFE890", "#E8A848"), ("#FFB8A0", "#D86A5A"), ("#A8E8D8", "#4AA898"), ("#FFFFFF", "#C8C0D8")]
kit.OWN.update([c for q in COL for c in q])
sx, sy = shot.spot(*world(0, 1.78, 0.34))
for i in range(12):
    t = (i * 0.618) % 1
    k = i % 4
    s = -1 if i % 2 else 1
    layers.append(pixels(NOTES[i % 3], dict(zip("ab", COL[k])), C * (1.0 + 0.25 * (i % 2)), 0.6 + 0.01 * i, shot.at, (round(sx, 1), round(sy, 1)), moves=[move("x", 8, 0, s * 38, s * (26 + 6 * (i % 5)), s * (74 + 9 * (i % 6)), phase=t), move("y", 8, 0, -36, -92, -150 - 8 * (i % 4), phase=t), move("turn", 8, -12, 14, -10, 12, phase=t), move("scale", 8, 0.4, 1, 1, 1, phase=t), move("alpha", 8, (0, 0), (0.10, 1), (0.70, 1), (1, 0), phase=t)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=3.0)
