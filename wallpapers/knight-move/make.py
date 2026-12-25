"""Writes live.json: A chess board on an old table; the white knight hops from square to square, two up and one over. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.74), (0, 9.2, 15.5), 0, 36, 178, 112, wide=440)
TABLE, FRAME, BOARD, WHITEP, BLACKP, FELT = range(6)
Q = 0.86                                                         # one square
sq = lambda f, r: ((f - 3.5) * Q, (3.5 - r) * Q)                 # file 0..7 from the left, rank 0..7 from us
KING = [(0, 0.34), (0.07, 0.35), (0.12, 0.27), (0.20, 0.29), (0.26, 0.20), (0.55, 0.125), (0.86, 0.13), (0.90, 0.22), (0.95, 0.22), (0.99, 0.14), (1.22, 0.215), (1.27, 0.19), (1.34, 0.05), (1.36, 0.0)]
QUEEN = [(0, 0.33), (0.07, 0.34), (0.12, 0.26), (0.20, 0.28), (0.26, 0.19), (0.52, 0.12), (0.78, 0.125), (0.82, 0.21), (0.87, 0.21), (0.91, 0.13), (1.12, 0.23), (1.15, 0.21), (1.17, 0.10), (1.24, 0.06), (1.27, 0.0)]
BISHOP = [(0, 0.31), (0.07, 0.32), (0.12, 0.24), (0.19, 0.26), (0.25, 0.17), (0.48, 0.10), (0.64, 0.11), (0.68, 0.19), (0.73, 0.19), (0.77, 0.11), (0.88, 0.165), (0.98, 0.145), (1.08, 0.06), (1.13, 0.045), (1.16, 0.0)]
ROOK = [(0, 0.32), (0.07, 0.33), (0.12, 0.26), (0.19, 0.27), (0.25, 0.20), (0.50, 0.16), (0.66, 0.17), (0.70, 0.24), (0.88, 0.25), (0.90, 0.24)]
PAWN = [(0, 0.26), (0.06, 0.27), (0.10, 0.20), (0.16, 0.21), (0.20, 0.14), (0.40, 0.085), (0.48, 0.09), (0.51, 0.16), (0.55, 0.16), (0.58, 0.09), (0.66, 0.135), (0.74, 0.15), (0.82, 0.12), (0.87, 0.04), (0.88, 0.0)]
# a quiet place in the middle of a game of our own
MEN = [("K", 6, 0, 1), ("R", 5, 0, 1), ("P", 5, 1, 1), ("P", 6, 1, 1), ("P", 7, 2, 1), ("P", 0, 2, 1), ("P", 1, 1, 1), ("Q", 3, 0, 1), ("R", 0, 0, 1),
       ("K", 6, 7, 0), ("R", 5, 7, 0), ("P", 5, 6, 0), ("P", 6, 6, 0), ("P", 7, 6, 0), ("Q", 3, 7, 0), ("R", 0, 7, 0), ("P", 0, 5, 0), ("P", 1, 6, 0), ("B", 1, 5, 0), ("P", 2, 4, 0), ("B", 2, 1, 1), ("N", 5, 5, 0)]
LINE = dict(K=KING, Q=QUEEN, B=BISHOP, R=ROOK, P=PAWN)


def horse(x, y, z):
    """A knight: a turned foot, a bent neck with a mane, a long head and two ears. It looks to the left."""
    r = np.hypot(x, z)
    foot = turned(r, y, [(0, 0.31), (0.07, 0.32), (0.12, 0.24), (0.19, 0.26), (0.25, 0.20), (0.30, 0.17), (0.31, 0.0)])
    d = melt(stick(x, y, z, (0.05, 0.28, 0), (0.11, 0.62, 0), 0.185, 0.155), stick(x, y, z, (0.11, 0.62, 0), (0.0, 0.92, 0), 0.155, 0.115), 0.08)
    head = melt(stick(x, y, z, (-0.02, 0.92, 0), (-0.26, 0.74, 0), 0.120, 0.072), ball(x + 0.27, y - 0.71, z, 0.078, 0.066, 0.070), 0.04)
    d = melt(d, head, 0.05)
    ears = stick(x, y, np.abs(z), (0.02, 0.98, 0.055), (0.035, 1.13, 0.065), 0.040, 0.010)
    a = np.arctan2(y - 0.60, x + 0.10)
    mane = np.maximum(np.maximum(np.abs(np.hypot(x + 0.12, y - 0.58) - 0.40 - 0.025 * np.sin(a * 26)) - 0.035, np.abs(z) - 0.045), 0.03 - x)
    mane = np.maximum(mane, y - 1.05)
    d = np.maximum(d, -(np.hypot(x + 0.29, (y - 0.665) * 2.2) - 0.045 + 0.0 * z))
    return np.min([foot, d, ears, mane], 0)


def parts(x, y, z):
    yield y + 0.32 + 0.0 * x, TABLE
    b = 4 * Q
    yield np.maximum(np.maximum(np.maximum(np.abs(x), np.abs(z)) - b - 0.42, np.abs(y + 0.17) - 0.15) , -9) - 0.02, FRAME
    yield np.maximum(np.maximum(np.abs(x), np.abs(z)) - b, np.abs(y + 0.01) - 0.012), BOARD
    for side in (1, 0):
        d = np.full(x.shape, 0.7, F)
        for k, f, r, s in MEN:
            if s != side:
                continue
            u, w = sq(f, r)
            i = np.where((np.hypot(x - u, z - w) < 0.75) & (y < 1.6))
            if not len(i[0]):
                continue
            X, Y, Z = x[i] - u, y[i], z[i] - w
            if k == "N":
                q = horse(-X, Y, Z)
            else:
                q = turned(np.hypot(X, Z), Y, LINE[k])
                if k == "K":
                    q = np.min([q, box(X, Y - 1.45, Z, 0.030, 0.10, 0.028), box(X, Y - 1.47, Z, 0.080, 0.028, 0.028)], 0)
                if k == "Q":
                    q = np.maximum(q, -(np.hypot(np.hypot(X, Z) - 0.24, Y - 1.17) - 0.045 - 0.03 * np.cos(np.arctan2(Z, X) * 8)))
                if k == "R":
                    q = np.maximum(q, -np.maximum(np.minimum(np.abs(np.arctan2(Z, X) % 1.0472 - 0.5236) - 0.16, np.hypot(X, Z) - 0.16), 0.79 - Y))
                if k == "B":
                    q = np.maximum(q, -np.maximum(np.abs((X - 0.05) * 0.6 + (Y - 1.0) * 0.8) - 0.014, np.maximum(-X - 0.0, 0.1 - 0.0 * Z - 0.1)))
            d[i] = np.minimum(d[i], q)
        yield d * 0.9, WHITEP if side else BLACKP


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#7A4A30", "#5A2E1E", "#FFFFFF", "#F8E8C8", "#4A3A48", "#2E6A4E")])[m].copy()
    t = m == TABLE
    i = np.floor(z / 1.3)
    base = np.where(t[:, None], mix(rgb("#6A4028"), rgb("#96603C"), np.clip(rough(x * 0.7, z * 9, i, 4) * 1.5 - 0.25, 0, 1)) * np.where(np.modf(np.abs(z / 1.3 + 40))[0] < 0.02, 0.5, 1.0)[:, None], base)
    f = m == FRAME
    base = np.where(f[:, None], base * (0.85 + 0.3 * rough(x * 3, z * 3, y * 3, 3))[:, None], base)
    base = np.where((f & (np.abs(np.maximum(np.abs(x), np.abs(z)) - 4 * Q - 0.10) < 0.022))[:, None], rgb("#E8B860"), base)
    b = m == BOARD
    a, c = np.floor(x / Q + 4), np.floor(z / Q + 4)
    v = rough(x * 2.0, z * 11, a * 3 + c, 3)
    col = np.where(((a + c) % 2 == 0)[:, None], mix(rgb("#F4DCB0"), rgb("#E0BC88"), v), mix(rgb("#8A5434"), rgb("#6A3A24"), v))
    base = np.where(b[:, None], col, base)
    w = m == WHITEP
    base = np.where(w[:, None], base * (0.92 + 0.12 * rough(x * 6, y * 2, z * 6, 3))[:, None], base)
    return dict(base=base, gloss=np.where(w | (m == BLACKP), 0.40, np.where(f, 0.3, 0.10)))


R_LIGHT = {**LIGHT, "sun": (-0.62, 0.58, 0.40)}
LAMPS = [] if DAY else [((-4.5, 4.5, 1.5), "#FFC078", 6.0)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-9, -0.35, -9.5), (9, 1.65, 6.5))], SKY_, **R_LIGHT, lamps=LAMPS))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 6, 64, "#5A3624" if DAY else "#1E1424")
# ---- the knight that moves
def one(p, n, m):
    x, y, z = p.T
    e = np.hypot(x + 0.11, y - 0.885) < 0.026
    return dict(base=np.where(e[:, None], rgb("#4A3028"), rgb("#FFF0D4") * (0.92 + 0.12 * rough(x * 6, y * 2, z * 6, 3))[:, None]), gloss=np.full(len(x), 0.40))
ks = Shot(shot.at, (0, 9.2, 15.5), 0, 46, 56, 16, wide=44)
KN = ks.take(Scene(lambda x, y, z: iter([(horse(x, y, z) * 0.9, 0)]), one, [((-0.4, 0, -0.35), (0.4, 1.2, 0.35))], SKY_, **R_LIGHT, lamps=LAMPS), None, 4)[:2]
KN = (KN[0], KN[1] > 0.45)
sheet = Sheet([(pic, mask), KN], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
WAY = [(4, 1), (3, 3), (5, 4), (6, 2)]                           # four knight's moves that lead back: (-1,2) (2,1) (1,-2) (-2,-1)
WAY = [(3, 1), (4, 3), (6, 2)] if False else WAY
kx, ky, kt, ksz, gx, gy, ga = [], [], [], [], [], [], []
n = len(WAY)
for i in range(n):
    (f0, r0), (f1, r1) = WAY[i], WAY[(i + 1) % n]
    a, b = sq(f0, r0), sq(f1, r1)
    t0 = i / n
    for q, h, t in ((0, 0, 0.0), (0, 0, 0.66), (0.0, 0.14, 0.70), (0.22, 0.85, 0.76), (0.5, 1.25, 0.82), (0.78, 0.85, 0.88), (1, 0.05, 0.945), (1, 0.0, 0.96), (1, 0.05, 0.97)):
        x, z = a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q
        X, Y = shot.spot(x, h, z)
        G = shot.spot(x, 0.0, z)
        T = round(t0 + t / n, 4)
        kx.append((T, round(X, 1))); ky.append((T, round(Y, 1))); ksz.append((T, round(15.5 / (15.5 - z) , 3)))
        kt.append((T, 0 if h < 0.1 else (-9 if q < 0.4 else 6 if q > 0.6 else 0)))
        gx.append((T, round(G[0], 1))); gy.append((T, round(G[1], 1))); ga.append((T, round(1 - 0.5 * min(h, 1), 2)))
for l_ in (kx, ky, ksz, kt, gx, gy, ga):
    l_.append((1, l_[0][1]))
kit.OWN.add("#2A1810")
c0 = round(C * 36 / 46 * 1.06, 3)
layers.append(pixels(["....xxxxxxxxxxxx....", ".xxxxxxxxxxxxxxxxxx.", "xxxxxxxxxxxxxxxxxxxx", "xxxxxxxxxxxxxxxxxxxx", "xxxxxxxxxxxxxxxxxxxx", ".xxxxxxxxxxxxxxxxxx.", "....xxxxxxxxxxxx...."], {"x": "#2A1810"}, C, 0.4, shot.at, (5, 0), alpha=0.5, moves=[move("x", 24, *gx), move("y", 24, *gy), move("alpha", 24, *ga)]))
layers.append(lone(sheet.rows(*KN), sheet.ink, c0, 0.5, shot.at, (0, 0), ks.hold, moves=[move("x", 24, *kx), move("y", 24, *ky), move("scale", 24, *ksz), move("turn", 24, *kt)]))
layers += rise(shot.at, (0, -60), C, 12, 330, 200, ("#FFE8B8", "#FFF4D8") if DAY else ("#FFC078", "#8A90E0"), every=12, seed=7)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=1.0)
