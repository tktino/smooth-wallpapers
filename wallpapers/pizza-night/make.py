"""Writes live.json: A pizza from the stone oven: the fire burns behind it, and somebody pulls at the first slice. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.76), (0, 6.6, 10), 0, 44, 226, 106)
TABLE, WALL, BOARD, DOUGH, CHEESE, PEP, BASIL, OLIVE, FIRE, IRON, GLASS, HERB, STRING, SHAKER = range(14)
C0, R0 = (0.0, 0.55), 2.35
r_ = np.random.RandomState(3)
PP, BL, OL = [], [], []
for i in range(8):                                               # what lies on each slice, away from the cuts
    a = math.radians(45 * i)
    for q, s in ((1.55, 0.16 if i % 2 else -0.16), (0.88, 0.0)):
        PP.append((C0[0] + q * math.cos(a + s), C0[1] + q * math.sin(a + s)))
    s = -0.20 if i % 2 else 0.20
    BL.append((C0[0] + 1.62 * math.cos(a + s * 1.15), C0[1] + 1.62 * math.sin(a + s * 1.15), 360 * r_.rand()))
    for s2 in (0.10, -0.14):
        OL.append((C0[0] + 1.20 * math.cos(a + s2 + 0.05 * (i % 3)), C0[1] + 1.20 * math.sin(a + s2 + 0.05 * (i % 3))))
PP, OL = np.array(PP, F), np.array(OL, F)


def make(only):
    """only: just the slice in front; otherwise everything but that slice."""
    def pie(x, z):
        """Below 0 inside the piece that is drawn."""
        X, Z = x - C0[0], z - C0[1]
        cut = np.abs(X) * math.cos(math.radians(22.5)) - Z * math.sin(math.radians(22.5))     # < 0 in the slice in front
        return np.maximum(cut + 0.012, -Z) if only else -np.minimum(cut - 0.012, 9) if False else -(cut - 0.012)

    def parts(x, y, z):
        X, Z = x - C0[0], z - C0[1]
        r, k = np.hypot(X, Z), pie(x, z)
        a = np.arctan2(Z, X)
        lump = 0.05 * (rough(x * 3, z * 3, 1.0, 3) - 0.5)
        edge = np.hypot(r - R0 + 0.16 + 0.04 * np.sin(a * 9), (y - 0.30) * 1.1) - 0.20 - 0.05 * rough(np.cos(a) * 5, np.sin(a) * 5)
        d = np.minimum(edge, np.maximum(r - R0 + 0.1, np.abs(y - 0.20) - 0.06))
        yield np.maximum(d, k) * 0.85, DOUGH
        yield np.maximum(np.maximum(r - R0 + 0.30 + lump * 2, np.abs(y - 0.27 - lump) - 0.05), k) * 0.8, CHEESE
        yield np.maximum(np.min([np.maximum(np.hypot(x - u, z - w) - 0.255, np.abs(y - 0.345 - 0.05 * ((x - u) ** 2 + (z - w) ** 2) * 9) - 0.022) for u, w in PP], 0), k) * 0.8, PEP
        b = None
        for u, w, t in BL:
            p, q = spin(x - u, z - w, t)
            e = np.maximum(np.maximum(np.abs(q) - 0.125 * np.sqrt(np.clip(1 - (p / 0.24) ** 2, 0, 1)), np.abs(p) - 0.24), np.abs(y - 0.40 - 0.35 * np.abs(q) - 0.3 * p * p) - 0.016)
            b = e if b is None else np.minimum(b, e)
        yield np.maximum(b, k) * 0.7, BASIL
        yield np.maximum(np.min([np.hypot(np.hypot(x - u, z - w) - 0.072, y - 0.355) - 0.036 for u, w in OL], 0), k), OLIVE
        if only:
            return
        yield y + 0.12, TABLE
        rb = np.hypot(X, Z)
        yield np.minimum(np.maximum(rb - 2.72, np.abs(y + 0.0) - 0.12) - 0.02, box(x - 3.2, y, z - 1.6, 0.8, 0.10, 0.25, 0.08)), BOARD
        # strings of cheese over the gap that the slice leaves
        st = []
        for i, (q, s) in enumerate(((0.55, 1), (0.95, -1), (1.30, 1), (1.62, -1), (1.85, 1), (0.80, 1), (1.50, 1))):
            t = math.radians(90 + 22.5 * s)
            p0 = (C0[0] + q * math.cos(t), 0.25, C0[1] + q * math.sin(t))
            p1 = (C0[0] + (q + 0.1) * math.cos(t) * 0.35, 0.21, C0[1] + (q + 0.1) * math.sin(t) + 0.55)
            pm = tuple((a_ + b_) / 2 - (0.10 if j == 1 else 0) for j, (a_, b_) in enumerate(zip(p0, p1)))
            st += [stick(x, y, z, p0, pm, 0.055, 0.022), stick(x, y, z, pm, p1, 0.022, 0.05)]
        yield np.min(st, 0), STRING
        # the oven: a round front of bricks, a mouth with fire
        Y, Z2 = y - 0.4, z + 4.6
        front = np.maximum(np.hypot(x, np.maximum(y - 0.6, 0)) - 3.1, np.abs(Z2) - 0.9)
        mouth = np.maximum(np.where(y > 1.0, np.hypot(x, (y - 1.0) * 1.15) - 1.45, np.abs(x) - 1.45), 0.35 - y)
        yield np.maximum(front, -np.maximum(mouth, -Z2 - 0.70)), WALL
        yield z + 5.6, WALL
        yield np.maximum(np.abs(z + 5.25) - 0.02, mouth), FIRE
        yield np.minimum(np.min([stick(x, y, z, (u, 0.50, -4.4), (v, h, -4.95), 0.15, 0.12) for u, v, h in ((-0.9, 0.2, 0.62), (0.8, -0.3, 0.66), (-0.3, 0.5, 0.90))], 0), 9), IRON
        g = np.hypot(x + 2.75, z + 0.6)
        yield np.maximum(g - np.interp(y, [-0.1, 0.55, 0.95, 1.35, 1.40], [0.30, 0.30, 0.12, 0.10, 0.13]), np.abs(y - 0.64) - 0.78) * 0.7, GLASS
        s_ = np.hypot(x - 2.75, z + 0.9)
        yield np.maximum(s_ - np.interp(y, [-0.1, 0.8], [0.30, 0.24]), np.abs(y - 0.34) - 0.46) * 0.8, SHAKER
        yield np.minimum(np.maximum(s_ - 0.26, np.abs(y - 0.90) - 0.10), ball(x - 2.75, y - 1.0, z + 0.9, 0.24, 0.13, 0.24)), IRON + 40

    def surface(p, n, m):
        x, y, z = p.T
        table_ = np.stack([rgb(c) for c in ("#5A3626", "#B05A3C", "#B07A48", "#E0A860", "#F8CE68", "#C83A26", "#3E8A34", "#2A2430", "#FF9A30", "#6A3E28", "#D8B030", "#4A8A3A", "#F8DC88", "#E8E4DC")])
        steel = m >= 40
        m2 = np.where(steel, 13, m)
        base = table_[m2].copy()
        base = np.where(steel[:, None], rgb("#B8BCC8"), base)
        emit = np.zeros_like(base)
        X, Z = x - C0[0], z - C0[1]
        r = np.hypot(X, Z)
        t = m == TABLE
        base = np.where(t[:, None], base * (planks(x, z, 0.9, 6.0) * (0.75 + 0.4 * rough(x * 8, z * 1.0)))[:, None], base)
        b = m == BOARD
        base = np.where(b[:, None], base * grain(p, 0.6)[:, None], base)
        w = m == WALL
        if w.any():
            ang = np.arctan2(np.maximum(y - 1.0, 0), x) * 1.6
            ring = (np.abs(np.hypot(x, np.maximum(y - 1.0, 0) * 1.1) - 1.72) < 0.27) & (z > -4.2)
            bb = blocks(p, n, 0.62, 0.27)
            arch = 0.82 + 0.30 * chance(np.floor(ang * 5.2)) - 0.45 * (np.modf(np.abs(ang * 5.2 + 20))[0] < 0.10)
            base = np.where(w[:, None], base * np.where(ring & (y > 1.0), arch, bb)[:, None] * (0.85 + 0.25 * rough(x * 7, y * 7))[:, None], base)
        f = m == FIRE
        fl = np.clip(1.25 - (y - 0.35) / 1.9 + 0.9 * (rough(x * 2.2, y * 1.1, 0.0, 3) - 0.5) - 0.25 * x * x, 0, 1.4)
        emit = np.where(f[:, None], mix(rgb("#7A1A0C"), mix(rgb("#FF7A1C"), rgb("#FFD870"), np.clip(fl * 2 - 1, 0, 1)), np.clip(fl * 1.6, 0, 1)) * 1.05, emit)
        d = m == DOUGH
        ch = rough(x * 5, y * 5, z * 5, 3)
        base = np.where(d[:, None], mix(rgb("#F0C47A"), rgb("#B0642A"), np.clip((ch - 0.36) * 2.6 + (y - 0.38) * 1.5, 0, 1)), base)
        base = np.where((d & (ch > 0.66) & (y > 0.33))[:, None], rgb("#6A3418"), base)
        c = m == CHEESE
        k = rough(x * 3.4 + 5, z * 3.4, 2.0, 4)
        cc = np.where((k > 0.60)[:, None], rgb("#FFF0C8"), np.where((k < 0.37)[:, None], rgb("#D8542A"), rgb("#F8C45A")))
        cc = np.where(((rough(x * 7, z * 7, 7.0, 3) > 0.68))[:, None], rgb("#C8822E"), cc)
        cut_ = np.min([np.abs(X * math.sin(math.radians(22.5 + 45 * i)) - Z * math.cos(math.radians(22.5 + 45 * i))) for i in range(4)], 0) < 0.022
        cc = np.where((cut_ | (r > R0 - 0.36) & (k < 0.5))[:, None], rgb("#C8452A"), cc)
        base = np.where(c[:, None], cc, base)
        q = m == PEP
        if q.any():
            e = np.hypot(x[q][:, None] - PP[:, 0], z[q][:, None] - PP[:, 1]).min(1)
            sp = rough(x[q] * 13, z[q] * 13, 0.0, 2)
            base[q] = np.where((e > 0.215)[:, None], rgb("#8A2018"), np.where((sp > 0.62)[:, None], rgb("#F08A60"), rgb("#CC3E28")))
        l = m == BASIL
        base = np.where(l[:, None], base * (0.75 + 0.5 * rough(x * 9, z * 9))[:, None], base)
        o = m == GLASS
        base = np.where((o & (y > 1.22))[:, None], rgb("#6A4A30"), base)
        return dict(base=base, emit=emit, gloss=np.where(c | (m == STRING) | q | o | (m == OLIVE), 0.45, np.where(steel, 0.6, 0.05)))

    SK = fade([(0, "#4A2A22"), (1, "#2A1A1C")])
    return Scene(parts, surface, [((-1.2, -0.05, 0.5), (1.2, 0.65, 3.1))] if only else [((-6, -0.14, -5.7), (6, 6.9, 5.4))], SK, sun=(-0.42, 0.66, 0.50), warm="#FFE4C0" if DAY else "#A890D0", bright=0.95 if DAY else 0.45, cool="#9A8AB0", dim=0.55, lamps=[((0, 1.3, -3.4), "#FF8A34", 1.6 if DAY else 3.4)] + ([] if DAY else [((-1.8, 4.0, 2.6), "#FFC078", 4.6)]))


pic, cover, _ = shot.take(make(False))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 4, 66)
sl, sc, _ = shot.take(make(True))
on = sc > 0.5
sheet = Sheet([(pic, mask), (sl, on), (sl, on)], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if not DAY:
    layers += halo(shot.at, [(*[round(v, 1) for v in shot.spot(0, 1.2, -4.6)], 170)], "#FF8A34", 0.30, every=3, levels=4)
for i, (u, s) in enumerate(((-0.95, 1.1), (0.95, 1.15), (-0.60, 1.5), (0.60, 1.55), (-0.22, 1.85), (0.25, 1.75))):
    a, b = shot.spot(u, 0.62, -4.9)
    layers += burning(shot.at, (round(a, 1), round(b + 6, 1)), C, s, phase=i * 0.382 % 1, depth=0.31, every=(1, 1.5)[i % 2])
layers += shot.cut(sheet, sheet.rows(sl, on), 0.4, moves=[move("y", L, (0, 0), (0.10, 0), (0.14, 5), (0.17, 2), (0.23, 34), (0.30, 27), (0.38, 33), (0.46, 28), (0.54, 32), (0.62, 0), (0.635, 2), (0.65, 0), (1, 0))])
STEAM = ["..xxx...", ".xxxxxx.", "xxxxxxxx", "xxxxxxxx", ".xxxxxx.", "..xxx..."]
kit.OWN.add("#FFEAD0")
for k in range(7):
    ph = k * 0.382 % 1
    a, b = shot.spot(-1.5 + 0.5 * k, 0.5, 0.2 + 0.5 * (k % 3))
    layers.append(pixels(STEAM, {"x": "#FFEAD0"}, C * 1.2, 0.5, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", 8, 0, -110, phase=ph, ease="line"), move("x", 8, 0, 9, -7, 10, phase=ph), move("scale", 8, 0.7, 2.6, phase=ph), move("alpha", 8, (0, 0), (0.2, 0.13), (0.6, 0.07), (1, 0), phase=ph)]))
a, b = shot.spot(0, 0.9, -4.4)
layers += rise(shot.at, (round(a, 1), round(b, 1)), C, 10, 90, 70, ("#FFC060", "#FF8A34"), every=4, seed=6)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], [wall_, wall_], [0, 1], L, still=6)
