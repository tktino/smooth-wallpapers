"""Writes live.json: A town on a circuit board: chips as houses, capacitors as towers, and signals that run along the copper streets. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")])
LIGHT = dict(sun=(-0.55, 0.60, 0.58), warm="#FFE6BC" if DAY else "#8A90E0", bright=1.05 if DAY else 0.40, cool="#A8A8D8" if DAY else "#5A58A8", dim=0.66)

if not DAY:
    LIGHT.update(warm="#9AB8FF", bright=0.50, cool="#4A6AA8", dim=0.60)
shot = Shot((0.5, 0.66), (0, 9.5, 15), 0, 34, 178, 154, wide=440)
BOARD, CHIP, PIN, CAN, TOPC, RES, LEAD, BIG, LED, COIL, FERR, SOCK = range(12)
r_ = np.random.RandomState(5)
# copper streets: every one a line of corners (x, z), only straight on or half to the side
ROADS = [[(-1.6, 0.9), (-2.6, 0.9), (-3.6, 1.9), (-3.6, 4.6)], [(-1.6, 0.4), (-4.4, 0.4), (-5.4, -0.6), (-5.4, -3.4)], [(-1.6, -0.2), (-3.0, -0.2), (-3.8, -1.0), (-3.8, -4.6)],
         [(1.6, 0.9), (2.4, 0.9), (3.6, 2.1), (3.6, 4.8)], [(1.6, 0.4), (4.2, 0.4), (5.2, 1.4), (5.2, 4.0)], [(1.6, -0.2), (2.8, -0.2), (3.9, -1.3), (3.9, -4.6)],
         [(-0.9, 1.7), (-0.9, 2.6), (-1.8, 3.5), (-1.8, 5.6)], [(-0.3, 1.7), (-0.3, 5.8)], [(0.3, 1.7), (0.3, 3.2), (1.6, 4.5), (1.6, 5.8)], [(0.9, 1.7), (0.9, 2.4), (2.3, 3.8), (2.3, 5.8)],
         [(-0.9, -1.4), (-0.9, -2.4), (-2.2, -3.7), (-2.2, -6.0)], [(-0.3, -1.4), (-0.3, -6.0)], [(0.4, -1.4), (0.4, -2.8), (1.4, -3.8), (1.4, -6.0)], [(0.9, -1.4), (0.9, -2.0), (2.4, -3.5), (2.4, -6.0)]]
CHIPS = [(-3.0, -2.2, 0.55, 0.85, 0.55), (-4.75, 1.5, 0.62, 0.55, 0.50), (3.05, -2.1, 0.50, 0.75, 0.75), (4.55, -0.9, 0.36, 0.60, 0.40), (-2.70, 3.0, 0.42, 0.62, 0.42), (4.45, 2.7, 0.45, 0.75, 0.55), (-1.4, -4.6, 0.45, 0.62, 0.40), (3.2, -5.0, 0.42, 0.70, 0.60), (-4.7, -5.2, 0.5, 0.7, 0.7), (0.85, -5.0, 0.30, 0.55, 0.35), (0.95, 5.0, 0.32, 0.42, 0.28), (5.0, -4.4, 0.6, 0.8, 0.5)]
CANS = [(-1.55, -2.25, 0.36, 1.25, 0), (1.65, -2.7, 0.32, 1.05, 1), (-4.55, -1.8, 0.34, 0.95, 2), (2.95, 3.55, 0.30, 0.85, 0), (-4.75, 3.35, 0.38, 1.10, 1), (4.85, 0.55, 0.26, 0.7, 2), (-3.0, -5.6, 0.36, 1.2, 0), (4.4, -6.0, 0.4, 1.5, 2), (-5.8, -6.2, 0.4, 1.4, 1)]
RESI = [(2.35, 2.05, 0), (-2.55, 1.85, 1), (2.6, -0.95, 1), (-2.5, -1.15, 0), (0.95, 3.75, 1), (-1.35, 4.3, 0)]


def line_far(x, z, a, b):
    d = (b[0] - a[0], b[1] - a[1])
    t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d[0] ** 2 + d[1] ** 2), 0, 1)
    return np.hypot(x - a[0] - d[0] * t, z - a[1] - d[1] * t)


def parts(x, y, z):
    yield y, BOARD
    c = pn = None
    for u, v, a, b, h in CHIPS:
        q = box(x - u, y - 0.10 - h / 2, z - v, a, h / 2, b, 0.03)
        zz = np.abs(np.abs(np.modf(np.abs((z - v) / 0.17 + 50.5))[0] - 0.5) * 0.17)
        g = np.maximum(np.maximum(np.minimum(np.maximum(np.abs(np.abs(x - u) - a - 0.05) - 0.06, np.abs(y - 0.20) - 0.03), np.maximum(np.abs(np.abs(x - u) - a - 0.12) - 0.025, np.abs(y - 0.11) - 0.12)), zz - 0.045), np.abs(z - v) - b + 0.05)
        c, pn = (q, g) if c is None else (np.minimum(c, q), np.minimum(pn, g))
    yield c, CHIP
    yield pn * 0.8, PIN
    # the big one, with a face
    yield box(x, y - 0.42, z - 0.15, 1.32, 0.30, 1.28, 0.05), BIG
    k = np.abs(np.modf(np.abs(x / 0.30 + 50.5))[0] - 0.5) * 0.30
    k2 = np.abs(np.modf(np.abs((z - 0.15) / 0.30 + 50.5))[0] - 0.5) * 0.30
    yield np.minimum(np.maximum(np.maximum(k - 0.07, np.abs(np.abs(z - 0.15) - 1.42) - 0.13), np.maximum(np.abs(y - 0.18) - 0.05, np.abs(x) - 1.2)), np.maximum(np.maximum(k2 - 0.07, np.abs(np.abs(x) - 1.46) - 0.13), np.maximum(np.abs(y - 0.18) - 0.05, np.abs(z - 0.15) - 1.15))) * 0.8, PIN
    d = t = None
    for u, v, r, h, _ in CANS:
        q = np.hypot(x - u, z - v)
        e = np.maximum(q - r + 0.03 * np.exp(-((y - 0.22) / 0.05) ** 2), np.abs(y - h / 2) - h / 2) 
        f = np.maximum(q - r + 0.05, np.abs(y - h - 0.01) - 0.015)
        d, t = (e, f) if d is None else (np.minimum(d, e), np.minimum(t, f))
    yield d * 0.8, CAN
    yield t, TOPC
    d = l = None
    for u, v, w in RESI:
        A, B = (x - u, z - v) if w == 0 else spin(x - u, z - v, 45)
        e = np.hypot(y - 0.20, B) - 0.105 - 0.03 * (np.abs(np.abs(A) - 0.22) < 0.09)
        e = np.maximum(e, np.abs(A) - 0.33) * 0.8
        g = np.minimum(np.maximum(np.hypot(y - 0.20, B) - 0.025, np.abs(A) - 0.52), np.maximum(np.hypot(np.abs(A) - 0.52, B) - 0.025, np.abs(y - 0.10) - 0.12))
        d, l = (e, g) if d is None else (np.minimum(d, e), np.minimum(l, g))
    yield d, RES
    yield l, LEAD
    # lamps along the street, a coil
    yield np.min([np.minimum(np.maximum(np.hypot(x - u, z - v) - 0.10, np.abs(y - 0.16) - 0.16), ball(x - u, y - 0.32, z - v, 0.10)) for u, v in LEDS], 0), LED
    q = np.hypot(np.hypot(x + 0.0 - 5.6, z + 2.6) - 0.42, y - 0.24)
    yield (q - 0.17 - 0.03 * np.sin(np.arctan2(z + 2.6, x - 5.6) * 26)) * 0.8, COIL


LEDS = [(-2.05, 2.35), (2.05, 1.55), (-2.05, -1.05), (2.0, -1.45), (-3.05, 4.3), (3.05, 4.55), (-0.62, -3.4), (4.6, -2.6)]
LC = ["#FF5A4A", "#4AF08A", "#FFC83A", "#4AB8FF", "#FF7AC8", "#4AF08A", "#FF5A4A", "#FFC83A"]


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#1E7A52", "#2A2E3A", "#C8CCD8", "#2E4A8A", "#D8DCE4", "#E0C090", "#C8CCD8", "#30364A", "#FFFFFF", "#C8743A", "#444444", "#444444")])[m].copy()
    emit = np.zeros_like(base)
    b = m == BOARD
    base = np.where(b[:, None], base * (0.90 + 0.16 * rough(x * 2, z * 2, 0.0, 3))[:, None], base)
    if b.any():
        X, Z = x[b], z[b]
        # fine traces in the back of everything: a quiet pattern of thin lines
        i = np.floor(X / 0.19)
        k = np.abs(X / 0.19 - i - 0.5) < 0.16
        on = chance(i, np.floor((Z + chance(i) * 2) / 1.7)) < 0.46
        c = np.where((k & on)[:, None], rgb("#2E9A66"), base[b])
        dot = np.hypot(np.modf(np.abs(X / 0.76 + 50))[0] - 0.5, np.modf(np.abs(Z / 0.85 + 50))[0] - 0.5) * 0.8
        dd = chance(np.floor(X / 0.76), np.floor(Z / 0.85)) < 0.30
        c = np.where((dd & (dot < 0.10))[:, None], np.where((dot < 0.045)[:, None], rgb("#123A2A"), rgb("#E8C060")), c)
        far_ = np.min([line_far(X, Z, r[j], r[j + 1]) for r in ROADS for j in range(len(r) - 1)], 0)
        c = np.where((far_ < 0.135)[:, None], rgb("#175A40"), c)
        c = np.where((far_ < 0.075)[:, None], rgb("#E8B850"), c)
        e = np.min([np.hypot(X - q[0], Z - q[1]) for r in ROADS for q in (r[-1],)], 0)
        c = np.where((e < 0.20)[:, None], np.where((e < 0.09)[:, None], rgb("#123A2A"), rgb("#F0D080")), c)
        for u, v, a, bb, h in CHIPS:                             # white print around the parts
            f = np.maximum(np.abs(X - u) - a - 0.26, np.abs(Z - v) - bb - 0.14)
            c = np.where((np.abs(f) < 0.018)[:, None], rgb("#E8F0E8"), c)
        for u, v, r, h, _ in CANS:
            f = np.hypot(X - u, Z - v) - r - 0.09
            c = np.where((np.abs(f) < 0.018)[:, None], rgb("#E8F0E8"), c)
        base[b] = c
    c = m == CHIP
    i = np.argmin([np.maximum(np.abs(x - u) - a, np.abs(z - v) - bb) for u, v, a, bb, h in CHIPS], 0)
    H = np.array([q[4] for q in CHIPS])[i] + 0.10
    U, W = x - np.array([q[0] for q in CHIPS])[i], z - np.array([q[1] for q in CHIPS])[i]
    side = np.abs(n[:, 1]) < 0.5
    al = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), W, U)
    wi = (np.abs(np.modf(np.abs(al / 0.17 + 40.5))[0] - 0.5) < 0.24) & (np.abs(np.modf(np.abs(y / 0.17 + 40.2))[0] - 0.5) < 0.22) & (y > 0.26) & (y < H - 0.05)
    lit = chance(np.floor(al / 0.17 + 40.5) + i * 7, np.floor(y / 0.17 + 40.2)) < (0.75 if not DAY else 0.35)
    win = c & side & wi
    base = np.where((win & ~lit)[:, None], rgb("#5A6888"), base)
    emit = np.where((win & lit)[:, None], rgb("#FFD070") * (1.0 if not DAY else 0.75), emit)
    txt = c & ~side & (np.abs(W) < 0.30) & (np.abs(np.modf(np.abs(W / 0.16 + 40))[0] - 0.5) < 0.16) & (np.abs(U) < 0.28) & (chance(np.floor(U / 0.06), np.floor(W / 0.16), i) < 0.75)
    dotk = c & ~side & (np.hypot(U + np.array([q[2] for q in CHIPS])[i] - 0.12, W - np.array([q[3] for q in CHIPS])[i] + 0.12) < 0.05)
    base = np.where((txt | dotk)[:, None], rgb("#98A0B0"), base)
    k = m == CAN
    j = np.argmin([np.hypot(x - u, z - v) - r for u, v, r, h, _ in CANS], 0)
    CC = np.stack([rgb(v) for v in ("#2E5AA8", "#2A2E3E", "#7A3A8A")])[np.array([q[4] for q in CANS])[j]]
    cx, cz = np.array([q[0] for q in CANS])[j], np.array([q[1] for q in CANS])[j]
    an = np.arctan2(x - cx, z - cz)
    base = np.where(k[:, None], np.where((np.abs(an + 0.7) < 0.36)[:, None], rgb("#D8DCE8"), CC), base)
    base = np.where((k & (np.abs(an + 0.7) < 0.12) & (np.abs(np.modf(np.abs(y * 4))[0] - 0.5) < 0.2))[:, None], CC, base)
    t = m == TOPC
    base = np.where((t & (np.minimum(np.abs(x - cx), np.abs(z - cz)) < 0.022))[:, None], base * 0.45, base)
    r = m == RES
    j = np.argmin([np.hypot(x - u, z - v) for u, v, _ in RESI], 0)
    A = np.array([(x - u) if w == 0 else spin(x - u, z - v, 45)[0] for u, v, w in RESI])[j, np.arange(len(x))]
    for q, cc in enumerate(("#B83A2A", "#3A3A3A", "#E88A2A", "#D8B040")):
        base = np.where((r & (np.abs(A + 0.20 - 0.125 * q) < 0.028))[:, None], rgb(cc), base)
    l = m == LED
    j = np.argmin([np.hypot(x - u, z - v) for u, v in LEDS], 0)
    emit = np.where(l[:, None], np.stack([rgb(v) for v in LC])[j] * (0.8 + 0.5 * n[:, 1])[:, None], emit)
    # the face of the big chip on its upper side
    g = (m == BIG) & (n[:, 1] > 0.6)
    e = np.maximum(np.abs(x), np.abs(z - 0.15))
    base = np.where((g & (e < 1.12))[:, None], rgb("#3E4660"), base)
    base = np.where((g & (np.abs(e - 1.12) < 0.02))[:, None], rgb("#8A94B0"), base)
    base = np.where((g & (e < 0.98))[:, None], rgb("#12283A"), base)
    base = np.where(((m == BIG) & (np.hypot(x + 1.2, z - 1.30) < 0.055))[:, None], rgb("#C8D0E0"), base)
    return dict(base=base, emit=emit, gloss=np.where((m == PIN) | (m == LEAD) | (m == TOPC) | (m == CAN), 0.35, np.where(b, 0.10, 0.14)), metal=np.where((m == PIN) | (m == LEAD), 0.4, 0))


LAMPS = [((u, 0.55, v), c, 0.75 if not DAY else 0.4) for (u, v), c in zip(LEDS, LC)] + [((0, 0.9, 0.2), "#4AE8FF", 1.2 if not DAY else 0.5)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-9, -0.05, -14), (9, 1.75, 7.6))], SKY_, **LIGHT, lamps=LAMPS))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 34, 92, "#124A38" if DAY else "#0C2432")
sheet = Sheet([(pic, mask)], 90, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the face: two eyes that blink and a smile of light
def lit_face(shut):
    w, h = 78, 30
    rows = []
    for j in range(h):
        r = ""
        for i in range(w):
            k = 1 - 0.10 * (1 - j / h)                           # narrower at the back
            x, z = (i - w / 2) / 34 / k, (j - h / 2) / 17
            eye = min(abs(x - 0.42), abs(x + 0.42))
            on = (eye < 0.13 and -0.62 < z < -0.02) if not shut else (eye < 0.15 and -0.30 < z < -0.18)
            m = math.hypot(x / 0.62, (z - 0.10) / 0.62)
            on = on or (0.80 < m < 1.02 and z > 0.22)
            ck = eye < 0.42 and min(abs(x - 0.76), abs(x + 0.76)) < 0.09 and 0.10 < z < 0.32
            r += "p" if ck else "c" if on else "."
        rows.append(r)
    return rows
INK = {"c": "#7AFFF0", "p": "#FF8AB0"}
kit.OWN.update(INK.values())
x, y = shot.spot(0, 0.73, 0.15)
for q, sh in enumerate((0, 1)):
    ks = [(0, 1), (0.46, 0), (0.48, 1), (0.92, 0), (0.94, 1), (1, 1)] if not sh else [(0, 0), (0.46, 1), (0.48, 0), (0.92, 1), (0.94, 0), (1, 0)]
    layers.append(dict(pixels(lit_face(sh), INK, C, 0.4, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", 6, *ks, ease="step")]), _glow="fire"))
layers += halo(shot.at, [(x, y, 75)], "#4AE8FF", 0.26 if not DAY else 0.14, every=6, depth=0.41, levels=4)
# signals on their way: out of the big chip, and home again on the next street
kit.OWN.update(["#FFFFFF", "#8AFFF0", "#FFE86A", "#FF9AD0"])
def run(road, t):
    ds = [math.dist(road[i], road[i + 1]) for i in range(len(road) - 1)]
    s = t * sum(ds)
    for i, q in enumerate(ds):
        if s <= q or i == len(ds) - 1:
            f = min(1, s / q)
            a, b = road[i], road[i + 1]
            return shot.spot(a[0] + (b[0] - a[0]) * f, 0.03, a[1] + (b[1] - a[1]) * f)
        s -= q
for i, road in enumerate(ROADS):
    way = road if i % 2 else road[::-1]
    pts = [run(way, j / 16) for j in range(17)]
    ink = {"w": "#FFFFFF", "a": ("#8AFFF0", "#FFE86A", "#FF9AD0")[i % 3]}
    e = (3, 4, 6)[i % 3]
    for k in range(2 if i < 10 else 1):
        ph = ((i * 0.618) + k * 0.5) % 1
        layers.append(dict(pixels([".aaa.", "aawaa", "awwwa", "aawaa", ".aaa."], ink, C, 0.45, shot.at, (0, 0), moves=[move("x", e, *[round(q[0], 1) for q in pts], phase=ph, ease="line"), move("y", e, *[round(q[1], 1) for q in pts], phase=ph, ease="line"), move("alpha", e, (0, 0), (0.06, 1), (0.92, 1), (1, 0), phase=ph)]), _glow="fire"))
# the lamps blink in turn
for i, ((u, v), c) in enumerate(zip(LEDS[:6], LC)):
    x, y = shot.spot(u, 0.35, v)
    kit.OWN.add(c)
    layers += halo(shot.at, [(x, y, 24)], c, 0.5 if not DAY else 0.3, every=(2, 3, 4)[i % 3], depth=0.46, levels=2, alpha=(0.1, 1, 0.1))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=2.0)
