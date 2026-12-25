"""Writes live.json: A pair of new sneakers of no brand at all; one turns slowly on its box, tissue paper around it. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.80), (0, 3.2, 13), 0, 44, 176, 92, wide=400)
WALL, FLOOR, BOX, LID, TISSUE, CAN, SHELF = range(7)
UPPER, SOLE, TOE, LACE, EYEL, HEEL, LINER, TONGUE_, STRIPE = range(9)


def shoe(x, y, z):
    """A high sneaker of our own: rubber sole, cloth upper, big round dots on its side. Toe to the right."""
    # x -1.0 (heel) .. 1.05 (toe); wide in front, narrow behind
    w = np.interp(x, [-1.02, -0.8, -0.3, 0.3, 0.7, 0.95, 1.08], [0.20, 0.285, 0.265, 0.33, 0.35, 0.25, 0.02])
    sole = np.maximum(np.maximum(np.abs(z) - w - 0.025, np.abs(y - 0.12) - 0.12 - 0.05 * np.clip(x - 0.75, 0, 1)), np.maximum(-1.04 - x, x - 1.10))
    yield sole * 0.75 - 0.01, SOLE
    h = np.interp(x, [-1.0, -0.88, -0.55, -0.22, 0.02, 0.35, 0.70, 0.95, 1.08], [0.95, 1.18, 1.16, 1.16, 0.98, 0.66, 0.47, 0.36, 0.20])
    t = np.clip((y - 0.2) / np.maximum(h - 0.2, 0.05), 0, 1)
    ww = w * np.sqrt(np.clip(1.02 - 0.62 * t ** (1.6 + 1.6 * np.clip(0.2 - x, 0, 1)), 0.05, 1))
    ww = np.maximum(ww, 0.185 * (x < 0.0) * np.clip((0.1 - x) * 4, 0, 1))
    d = np.maximum(np.maximum(np.abs(z) - ww, y - h), np.maximum(0.16 - y, -1.0 - x - 0.05 * t))
    d = np.maximum(d, x - 1.06)
    hole = np.maximum(np.hypot((x + 0.52) / 1.35, z) - 0.200, 0.62 - y)
    open_ = np.maximum(np.maximum(np.abs(z) - 0.060 - 0.02 * t, -0.18 - x), np.maximum(x - 0.52, 0.45 - y))
    yield np.maximum(np.maximum(d, -hole), -open_) * 0.6 - 0.012, UPPER
    yield np.maximum(np.maximum(d + 0.03, -(np.hypot((x + 0.52) / 1.35, z) - 0.185)), -np.maximum(open_ - 0.0, -9)) * 0.6, LINER
    a, b = spin(x + 0.10, y - 1.02, -49)
    yield np.maximum(np.maximum(np.abs(z) - 0.115, np.abs(b + 0.02) - 0.028), np.maximum(-0.36 - a, a - 0.66)) * 0.8, TONGUE_
    yield np.maximum(ball(x - 0.80, y - 0.19, z, 0.32, 0.245, 0.375), 0.10 - y) * 0.8, TOE
    # laces: bars over the tongue and two crossing rows, and a bow
    l = None
    for k in range(6):
        u = -0.16 + 0.125 * k
        v = float(np.interp(u, [-0.22, 0.02, 0.35, 0.70], [1.16, 0.98, 0.66, 0.47])) + 0.015
        for s in (-1, 1):
            u2, v2 = u + 0.11, float(np.interp(u + 0.11, [-0.22, 0.02, 0.35, 0.70], [1.16, 0.98, 0.66, 0.47])) + 0.015
            e = stick(x, y, z, (u, v, s * 0.115), (u2, v2, -s * 0.115), 0.024)
            l = e if l is None else np.minimum(l, e)
    for s in (-1, 1):
        q = np.hypot(np.hypot((x + 0.13 - 0.02) / 0.8, y - 1.12 + 0.05) - 0.0, 0)
        A, B = spin(z - s * 0.17, y - 1.13, -s * 24)
        l = np.minimum(l, np.maximum(np.abs(np.hypot(A / 1.7, B) - 0.075) - 0.020, np.abs(x + 0.17) - 0.024))
        l = np.minimum(l, stick(x, y, z, (-0.15, 1.12, 0), (-0.02, 0.86, s * 0.27), 0.022))
    l = np.minimum(l, ball(x + 0.17, y - 1.13, z, 0.045))
    yield l, LACE
    e = None
    for k in range(6):
        u = -0.18 + 0.125 * k
        v = float(np.interp(u, [-0.22, 0.02, 0.35, 0.70], [1.16, 0.98, 0.66, 0.47])) - 0.055
        c = np.hypot(np.hypot(x - u, y - v), np.maximum(np.abs(np.abs(z) - 0.17) - 0.03, 0)) - 0.026
        e = c if e is None else np.minimum(e, c)
    yield e, EYEL
    yield np.maximum(np.maximum(np.abs(x + 1.0 + 0.02 * t) - 0.045, np.abs(z) - 0.085), np.abs(y - 0.70) - 0.42), HEEL
    # three dots, our own sign
    yield np.min([np.maximum(np.hypot(x - u, y - v) - r, np.abs(np.abs(z) - ww) - 0.024) for u, v, r in ((-0.62, 0.52, 0.135), (-0.30, 0.50, 0.10), (-0.06, 0.47, 0.072))], 0) * 0.7, STRIPE


def shoecolor(x, y, z, n, m):
    base = np.stack([rgb(c) for c in ("#F06A4E", "#FFF8EC", "#FFF8EC", "#FFFFFF", "#D8DCE8", "#2A4A8A", "#F8E0B8", "#F4785A", "#F8C848")])[m].copy()
    s = m == SOLE
    base = np.where((s & (np.abs(y - 0.165) < 0.020))[:, None], rgb("#2A4A8A"), base)
    base = np.where((s & (y < 0.045))[:, None], rgb("#E8A860"), base)
    u = m == UPPER
    c = np.where(((np.floor(x * 38) + np.floor(y * 38)) % 2 == 0)[:, None], base, base * 0.93)
    seam = (np.abs(y - 0.40 - 0.42 * np.clip(-x - 0.62, 0, 1)) < 0.012) & (x < 0.4) | (np.abs(np.hypot(x + 0.95, y - 0.2) - 0.46) < 0.012)
    c = np.where(seam[:, None], rgb("#FFD8B8"), c)
    base = np.where(u[:, None], c, base)
    t = m == TOE
    base = np.where((t & (np.abs(x - 0.60) < 0.02))[:, None], base * 0.82, base)
    return base


def parts(x, y, z):
    yield z + 1.9, WALL
    yield y, FLOOR
    X, Z = spin(x - 0.0, z - 0.6, 6)
    q = box(X, y - 0.48, Z, 1.50, 0.48, 0.88, 0.02)
    yield q, BOX
    yield np.minimum(box(X, y - 0.98, Z, 1.56, 0.12, 0.94, 0.02), 9), LID
    # crumpled paper
    pap = np.maximum(np.abs(y - 1.13 - 0.16 * np.abs(rough(x * 2.2, z * 2.2, 0.0, 2) * 2 - 1) - 0.05) - 0.022, np.hypot(X / 1.65, Z) - 0.80 - 0.10 * np.sin(np.arctan2(Z, X) * 7))
    yield pap * 0.45, TISSUE
    A, B = spin(x + 1.75, z - 2.0, -28)
    for d, m in shoe(A / 1.0, y - 0.0, B):
        yield d, 20 + m
    yield np.maximum(np.maximum(np.abs(y - 3.02) - 0.05, z + 1.35), np.abs(x) - 6), SHELF
    for u, k in ((-2.1, 0), (-1.45, 1), (1.7, 2), (2.35, 3)):
        yield np.minimum(np.maximum(np.hypot(x - u, z + 1.62) - 0.19, np.abs(y - 3.40) - 0.33), turned(np.hypot(x - u, z + 1.62), y, [(3.70, 0.19), (3.78, 0.12), (3.82, 0.08), (3.92, 0.08), (3.93, 0.0)])), CAN


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A9AB0", "#C8A078", "#F0A848", "#2E6A8A", "#FFF8F0", "#D8DCE8", "#A87048") + ("#808080",) * 30])[m].copy()
    w = m == WALL
    br = (np.modf(np.abs(y * 2.6 + 20))[0] < 0.09) | (np.modf(np.abs(x * 1.3 + 40 + 0.5 * (np.floor(y * 2.6 + 20) % 2)))[0] < 0.045)
    c = base * (0.88 + 0.18 * chance(np.floor(x * 1.3 + 40 + 0.5 * (np.floor(y * 2.6 + 20) % 2)), np.floor(y * 2.6 + 20)))[:, None] * np.where(br, 0.80, 1.0)[:, None]
    base = np.where(w[:, None], c * (V(1, 1, 1) if DAY else V(0.38, 0.36, 0.56)), base)
    f = m == FLOOR
    base = np.where(f[:, None], base * (0.90 + 0.14 * rough(x * 3, z * 3, 0.0, 4))[:, None], base)
    X, Z = spin(x - 0.0, z - 0.6, 6)
    b = m == BOX
    dots = np.min([np.hypot(X - u, y - 0.42) - r for u, r in ((-0.38, 0.22), (0.10, 0.16), (0.46, 0.115))], 0) < 0
    base = np.where((b & dots & (n[:, 2] > 0.6))[:, None], rgb("#FFF4E0"), base)
    k = m == CAN
    i = np.argmin([np.abs(x - u) for u in (-2.1, -1.45, 1.7, 2.35)], 0)
    base = np.where((k & (y < 3.68))[:, None], np.stack([rgb("#F0503E"), rgb("#F8C840"), rgb("#48B8A0"), rgb("#8A5AD8")])[i] * np.where(np.abs(y - 3.4) < 0.10, 1.25, 1.0)[:, None], base)
    s = m >= 20
    if s.any():
        A, B = spin(x + 1.75, z - 2.0, -28)
        base[s] = shoecolor(A[s], y[s], B[s], n[s], m[s] - 20)
    return dict(base=base, gloss=np.where((m == LID) | (m == 20 + SOLE) | (m == 20 + TOE) | k, 0.20, 0.04), thin=np.where(m == TISSUE, 0.4, 0))


pic, cover, _ = shot.take(Scene(parts, surface, [((-6, -0.05, -1.95), (6, 5.5, 8.0))], SKY_, **LIGHT, lamps=[] if DAY else [((-2.4, 3.8, 2.6), "#FFC078", 5.0)]))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 2, 28, "#4E7C92" if DAY else "#1E2444")
N = 12
def turn_one(k):
    a = 360 * k / N
    def q(x, y, z):
        A, B = spin(x, z, a)
        yield from shoe(A, y, B)
    def f(p, n, m):
        A, B = spin(p[:, 0], p[:, 2], a)
        return dict(base=shoecolor(A, p[:, 1], B, n, m), gloss=np.where((m == SOLE) | (m == TOE), 0.20, 0.05))
    return Scene(q, f, [((-1.15, -0.01, -1.15), (1.15, 1.30, 1.15))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * (1.05 if DAY else 1.8), "dim": 0.75})
ks = Shot(shot.at, (0, 3.0, 13), 0, 46, 66, 14, wide=112)
SH = [ks.take(turn_one(k), None, 3)[:2] for k in range(N)]
SH = [(a, b > 0.45) for a, b in SH]
sheet = Sheet([(pic, mask)], 88, (wall_,))
toys = Sheet(SH, 60)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
x, y = shot.spot(0, 1.24, 0.62)
kit.OWN.add("#7A6A78" if DAY else "#2A2440")
layers.append(pixels(["......xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx......", "..xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx..", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "..xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx..", "......xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx......"], {"x": "#7A6A78" if DAY else "#2A2440"}, C, 0.4, shot.at, (round(x, 1), round(y + 2, 1)), alpha=0.35))
for q, s in enumerate(SH):
    layers.append(lone(toys.rows(*s), toys.ink, C, 0.5, shot.at, (round(x, 1), round(y, 1)), ks.hold, moves=[move("y", 6, 0, -7, 0), takes_turns(4, N, q)]))
GL = ["..x..", "..x..", "xxxxx", "..x..", "..x.."]
kit.OWN.add("#FFFFFF")
for i in range(6):
    a = i * 1.05
    layers.append(dict(pixels(GL, {"x": "#FFFFFF"}, C, 0.6, shot.at, (round(x + 105 * math.cos(a), 1), round(y - 50 + 62 * math.sin(a), 1)), moves=[move("scale", 6, 0.2, 1.1, 0.2, phase=i / 6), move("alpha", 6, (0, 0), (0.35, 0), (0.5, 1), (0.65, 0), (1, 0), phase=i / 6)]), _glow="fire"))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=0.3)
