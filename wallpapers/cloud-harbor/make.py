"""Writes live.json: A harbor in the sky: sailing boats glide between clouds of rose and cream, an island carries a lighthouse, a whale swims past. Run it after changing anything here, then tools/build.py."""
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

from rooms import paste
AT = (0.5, 0.66)
C = 5 / 3
ISLE, GRASSM, TOWER, REDM, GLASSM, ROOFM, DOORM, TREEM, WOODM = range(9)
shot = Shot(AT, (0, 2.0, 22), 0, 27, 120, 74, wide=150)


def isle(x, y, z):
    r, a = np.hypot(x, z), np.arctan2(z, x)
    t = np.clip(-y / 3.6, 0, 1)
    rad = 2.65 * (1 - t) ** 0.75 * (1 + 0.10 * np.sin(a * 5 + 1) + 0.05 * np.sin(a * 11))
    yield (np.maximum(np.maximum(r - rad, y), -y - 3.6) + 0.22 * (rough(x * 1.8, y * 1.2, z * 1.8, 3) - 0.5)) * 0.6, ISLE
    yield np.maximum(r - 2.72 * (1 + 0.10 * np.sin(a * 5 + 1) + 0.05 * np.sin(a * 11)), np.abs(y - 0.02 + 0.10 * rough(a * 5, 0.0, 0.0, 2)) - 0.16 - 0.10 * rough(x * 2, z * 2, 0.0, 2)) * 0.7, GRASSM
    X, Z = x - 0.75, z + 0.1
    q = np.hypot(X, Z)
    yield np.maximum(q - np.interp(y, [0.1, 2.9], [0.56, 0.36]), np.abs(y - 1.5) - 1.42), TOWER
    yield np.min([np.maximum(q - 0.52, np.abs(y - 2.94) - 0.05), np.maximum(np.abs(q - 0.50) - 0.02, np.abs(y - 3.14) - 0.03), np.maximum(q - 0.42 + (y - 3.52) * 0.9, np.abs(y - 3.75) - 0.24), ball(X, y - 4.02, Z, 0.06)], 0), REDM
    yield np.maximum(q - 0.29, np.abs(y - 3.24) - 0.28), GLASSM
    X, Z = x + 0.95, z - 0.25
    yield box(X, y - 0.52, Z, 0.68, 0.42, 0.50), TOWER
    yield np.maximum(np.maximum(np.abs(Z) * 0.7 + (y - 1.42) * 0.72, 0.90 - y), np.abs(X) - 0.78), ROOFM
    yield np.min([box(X - 0.25, y - 0.42, Z - 0.5, 0.14, 0.28, 0.03), box(X + 0.28, y - 0.56, Z - 0.5, 0.13, 0.13, 0.03), box(x - 0.75, y - 0.40, z - 0.42, 0.13, 0.26, 0.05), box(x - 0.75, y - 1.75, z - 0.36, 0.08, 0.13, 0.04)], 0), DOORM
    yield np.min([ball(x + 2.0, y - 0.75, z - 0.2, 0.36, 0.42, 0.36), ball(x + 1.85, y - 1.08, z - 0.1, 0.27, 0.30, 0.27), ball(x - 1.75, y - 0.45, z - 0.5, 0.33, 0.30, 0.3)], 0) + 0.05 * np.sin(x * 15) * np.sin(y * 15) * np.sin(z * 15), TREEM
    # a landing stage in the air
    yield np.minimum(box(x + 2.9, y - 0.14, z - 0.9, 0.95, 0.04, 0.24), np.maximum(np.maximum(np.abs(np.abs(x + 2.9) - 0.75) - 0.04, np.abs(np.abs(z - 0.9) - 0.20) - 0.04), np.abs(y + 0.05) - 0.36)), WOODM


def islecolor(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#C0A0C0", "#98D0A0", "#FFF4EC", "#F08078", "#FFE8A0", "#B888C8", "#7898C8", "#78B890", "#C89870")])[m] * (0.80 + 0.40 * rough(x * 4, y * 4, z * 4, 3))[:, None]
    st = (m == TOWER) & (x > 0.1) & (np.modf(np.abs(y / 1.15) + 0.35)[0] < 0.5)
    base[st] = rgb("#F08078")
    la = (m == ISLE) & (np.modf(np.abs(y * 1.5 + 0.3 * np.sin(x * 2)))[0] < 0.25)
    base[la] *= 0.82
    fl = (m == GRASSM) & (chance(np.floor(x * 9), np.floor(z * 9)) < 0.10)
    base[fl] = rgb("#FFF0B0")
    t = (m == ROOFM) & (np.modf(np.abs(x * 6))[0] < 0.2)
    base[t] *= 0.75
    emit = np.zeros_like(base)
    emit[m == GLASSM] = rgb("#FFE8A0") * (0.6 if DAY else 1.3)
    if not DAY:
        emit[(m == DOORM) & (y > 0.40) & (x < 0) & (x > -1.5) & (np.abs(x + 1.23) < 0.2)] = rgb("#FFD070")
    return dict(base=base, emit=emit, gloss=np.where(m == GLASSM, 0.7, 0.05))


IP, IC, _ = shot.take(Scene(isle, islecolor, [((-3.95, -3.75, -2.9), (3.0, 4.12, 2.9))], SKY_, **LIGHT), None, 3)
HULL, DECK, SAILA, SAILB, MAST, FLAG, TRIM = range(7)


def boat(hue, sail):
    def q(x, y, z):
        k = np.clip(x / 1.55, -1, 1)
        w = 0.44 * np.sqrt(np.clip(1 - np.abs(k) ** 2.6, 0.0, 1))
        sh = 0.14 * k * k + 0.10 * np.clip(k, 0, 1) ** 2
        h = np.maximum(np.maximum(np.abs(z) - w * np.clip((y + 0.62) / 0.55, 0.05, 1) ** 0.5, y - sh), np.maximum(-0.60 + 0.35 * k * k - y, np.abs(x) - 1.55)) * 0.6
        yield np.maximum(h, -np.maximum(np.abs(z) - w + 0.06, -0.10 - y)), HULL
        yield np.maximum(h + 0.03, y + 0.10), DECK
        yield np.maximum(np.abs(y - sh + 0.03) - 0.04, np.abs(np.abs(z) - w) - 0.035) * 0.6 + np.maximum(np.abs(x) - 1.5, 0), TRIM
        yield np.min([np.maximum(np.hypot(x - 0.10, z) - 0.038, np.abs(y - 1.52) - 1.62), stick(x, y, z, (0.10, 0.34, 0), (-1.25, 0.36, 0.0), 0.03), stick(x, y, z, (1.45, 0.20, 0), (0.10, 2.95, 0), 0.012)], 0), MAST
        # sails full of wind
        b = 0.22 * np.sin(np.pi * np.clip((0.06 - x) / 1.3, 0, 1)) * np.sin(np.pi * np.clip((y - 0.3) / 2.6, 0.1, 1))
        yield np.maximum(np.maximum(np.abs(z - b) - 0.022, x - 0.04), np.maximum(0.42 - y, (y - 0.42) / 2.45 * 1.30 + (0.04 - x) - 1.30) * 0.7) * 0.8, SAILA
        b2 = 0.18 * np.sin(np.pi * np.clip((x - 0.15) / 1.2, 0, 1)) * np.sin(np.pi * np.clip((y - 0.3) / 2.2, 0.1, 1))
        yield np.maximum(np.maximum(np.abs(z - b2) - 0.022, 0.18 - x), np.maximum(0.36 + 0.02 * x - y, (y - 0.36) / 2.15 * 1.20 + (x - 0.18) - 1.20) * 0.7) * 0.8, SAILB
        yield np.maximum(np.maximum(np.abs(z - 0.05 * np.sin(x * 9)) - 0.015, np.abs(x + 0.18) - 0.26), np.abs(y - 3.0) - 0.10 + 0.12 * np.clip(-x, 0, 1)) * 0.8, FLAG
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#FFFFFF", "#D8A878", "#FFFFFF", "#FFFFFF", "#8A6048", hue, "#FFF4E0")])[m].copy()
        base[m == HULL] = rgb(hue)
        base[(m == HULL) & (np.modf(np.abs(y * 6))[0] < 0.12)] *= 0.8
        st = np.modf(np.abs(y * 1.6))[0] < 0.5
        base[m == SAILA] = np.where(st[:, None], rgb(sail), rgb("#FFF8F0"))[m == SAILA]
        base[m == SAILB] = rgb("#FFF8F0")
        se = ((m == SAILA) | (m == SAILB)) & (np.abs(np.modf(np.abs(y * 1.6))[0] - 0.5) < 0.04)
        base[se] *= 0.85
        return dict(base=base, thin=np.where((m == SAILA) | (m == SAILB), 0.6, 0), gloss=np.where(m == HULL, 0.3, 0.03))
    s_ = Shot(AT, (-3, 1.6, 16), 0, 25, 84, 17, wide=88)
    a, b, _ = s_.take(Scene(lambda x, y, z: q(x, y, z), f, [((-1.65, -0.66, -0.6), (1.65, 3.2, 0.6))], SKY_, **LIGHT), None, 4)
    return a, b > 0.5, s_.hold


BT = [boat("#7888D0", "#F8A0A0"), boat("#E88880", "#A8D0F0"), boat("#58A8A0", "#F8D088")]


def whale(tail):
    def q(x, y, z):
        t = np.clip((1.6 - x) / 3.6, 0, 1)                       # 0 at the head, 1 at the tail
        cy = 0.35 * tail * t * t
        rr = np.interp(t, [0, 0.10, 0.30, 0.55, 0.85, 1.0], [0.42, 0.68, 0.80, 0.62, 0.22, 0.10])
        b = np.maximum(np.hypot((y - cy) / 0.92, z) - rr, np.abs(x + 0.2) - 1.95) * 0.7
        b = melt(b, ball(x - 1.30, y + 0.02, z, 0.62, 0.62, 0.66), 0.2)
        X, Y = x + 2.15, y - cy - 0.30 * tail
        fl = np.maximum(np.abs(Y - 0.12 * np.abs(z)) - 0.05, np.maximum(np.abs(z) - 0.95, np.abs(X + 0.45 * np.abs(z) - 0.05 * 0) - 0.34 * np.sqrt(np.clip(1 - (np.abs(z) / 0.98) ** 2, 0.01, 1))))
        si = np.maximum(np.abs(y + 0.42 + 0.35 * (np.abs(z) - 0.6)) - 0.045, np.hypot((x - 0.55 + 0.6 * (np.abs(z) - 0.6)) / 0.30, (np.abs(z) - 0.95) / 0.50) * 0.3 - 0.3)
        yield np.min([b, fl * 0.7, si * 0.7], 0), 0
        yield ball(x - 1.42, y + 0.05, np.abs(z) - 0.55, 0.055), 1
    def f(p, n, m):
        x, y, z = p.T
        be = (y < -0.10 - 0.10 * np.clip(1.2 - x, 0, 9)) & (x > -0.9)
        gr = be & (np.modf(np.abs(z * 9 + y * 3))[0] < 0.25)
        c = np.where(gr[:, None], rgb("#C8B8DC"), np.where(be[:, None], rgb("#FFF0F0"), mix(rgb("#7A88C8"), rgb("#A8B8EC"), rough(x * 2, y * 2, z * 2, 3))))
        st = ~be & (chance(np.floor(x * 9), np.floor(y * 9), np.floor(z * 9)) > 0.95)
        c = np.where(st[:, None], rgb("#E0E4FF"), c)
        mo = (np.abs(y + 0.22 - 0.10 * (x - 1.2)) < 0.02) & (x > 0.95)
        c = np.where(mo[:, None], rgb("#5A68A8"), c)
        return dict(base=np.where((m == 1)[:, None], rgb("#1E1A34"), c), gloss=np.full(len(x), 0.15))
    s_ = Shot(AT, (2, 0.8, 18), 0, 25, 34, 24, wide=128)
    a, b, _ = s_.take(Scene(q, f, [((-2.75, -0.95, -1.4), (2.0, 1.15, 1.4))], SKY_, **LIGHT), None, 3)
    return a, b > 0.5, s_.hold


WH_ = [whale(k) for k in (0.9, 0.3, -0.5)]
toys = Sheet([(IP, IC > 0.5), *[q[:2] for q in BT], *[q[:2] for q in WH_]], 72)
kit.OWN.update(toys.ink.values())
layers = [] if DAY else [*stars(60, 8, 0.36)]
yy, xx = np.mgrid[0:57, 0:57].astype(F) - 28
q = np.hypot(xx, yy)
sn = ("#FFF8E0", "#FFECC0") if DAY else ("#F8F4FF", "#DCD4F4")
kit.OWN.update(sn)
layers.append(pixels(["".join("a" if a < 21 else "b" if a < 25 and DAY else "b" if a < 21.8 else "." for a in r) for r in q], {"a": sn[0], "b": sn[1]}, C, 0.03, AT, (-86, -196)))
if DAY:
    layers += halo(AT, [(-86, -196, 110)], "#FFF0C8", 0.30, every=12, depth=0.02, levels=5)
# ---- the sea of clouds: belts whose ends meet, each nearer one warmer and faster
W = 252
TW = round(W * C, 3)
def belt(high, seed, cols, y, every, many, depth, big=0.5):
    p, m = puffs(W, high, seed, *cols, many=many, big=big, thick=1.0, full=True)
    s_ = Sheet([(p, m)], 16)
    kit.OWN.update(s_.ink.values())
    end = int(np.where(m.mean(1) > 0.6)[0].max())
    return [dict(s_.tile(s_.rows(p, m), C, depth, AT, (0, y), (0.5, 0))[0], moves=[move("x", every, 0, -TW, ease="line")]), path(rect(-2000, y + end * C - 3, 4000, 1500), "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(p[end - 3:end + 1][m[end - 3:end + 1]], 0)), depth, AT)]
COLS = [("#F4E0F4", "#DCC8EC", "#BCB0E4"), ("#FCE0EC", "#F4C8DC", "#D8B0DC"), ("#FFECE4", "#FCD4D0", "#ECB8C8"), ("#FFF8EC", "#FFE8D8", "#F8CCC4")] if DAY else [("#5A5AA8", "#46468E", "#343678"), ("#6A5AA8", "#524890", "#3C387C"), ("#7A62A8", "#5E5094", "#443C80"), ("#8A70B0", "#6A5A9C", "#4E4488")]
def add(b):
    global layers
    kit.OWN.add(b[1]["fill"] if "fill" in b[1] else "#000000")
    layers += [b[1], b[0]]
add(belt(58, 3, COLS[0], -66, 24, 4, 0.08))
def sail(i, y, size, every, phase, depth, way=1, bob=4):
    p, m, hold = BT[i]
    r = toys.rows(p, m)
    if way < 0:
        r = [q.ljust(p.shape[1], ".")[::-1] for q in r]
    span = 270
    return lone(r, toys.ink, C * size, depth, AT, (0, y), hold, moves=[move("x", every, -way * 470, way * 470, phase=phase, ease="line"), move("y", 6, 0, -bob, 0, phase=phase), move("turn", 6, -2.5, 2.5, -2.5, phase=phase)])
# the island floats
fl_ = [move("y", 12, 0, -7, 0)]
layers.append(lone(toys.rows(IP, IC > 0.5), toys.ink, C, 0.10, AT, (66, -22), shot.hold, moves=fl_))
layers += [dict(l_, moves=[*l_.get("moves", []), *fl_]) for l_ in halo(AT, [(66 + 0.75 * 27 * C, -22 - 3.24 * 27 * C, 44)], "#FFE8A0", 0.30 if DAY else 0.55, every=6, depth=0.11, levels=4)]
layers.append(sail(1, 18, 0.62, 24, 0.30, 0.14, -1, 3))
add(belt(64, 7, COLS[1], 20, 24, 4, 0.16))
# the whale comes up between the clouds once in 24 s
wk = [move("x", 24, 540, -540, phase=0.62, ease="line"), move("y", 24, (0, 30), (0.28, 22), (0.42, -34), (0.52, -44), (0.64, -30), (0.78, 24), (1, 30), phase=0.62), move("turn", 24, (0, 0), (0.30, 12), (0.42, 9), (0.52, 0), (0.64, -10), (0.76, -12), (1, 0), phase=0.62)]
for q in range(3):
    p, m, hold = WH_[q]
    r = [v.ljust(p.shape[1], ".")[::-1] for v in toys.rows(p, m)]
    layers.append(lone(r, toys.ink, C * 1.05, 0.22, AT, (0, 60), hold, moves=[*wk, played(4, [0, 1, 2, 1], q)]))
layers.append(sail(2, 88, 0.85, 24, 0.86, 0.24, 1, 4))
add(belt(70, 11, COLS[2], 98, 12, 3, 0.26, 0.6))
layers.append(sail(0, 176, 1.25, 24, 0.44, 0.34, 1, 6))
add(belt(76, 15, COLS[3], 186, 8, 3, 0.40, 0.7))
# gulls
WING = [["ww.......ww", ".wwww.wwww.", "...wwwww..."], ["...........", "wwwwwwwwwww", "....www...."], ["....www....", ".wwwwwwwww.", "ww.......ww"]]
gc = "#FFFFFF" if DAY else "#B0B4E8"
kit.OWN.add(gc)
for i in range(4):
    way = along(24, lambda t, i=i: (round(20 + 96 * math.cos(2 * math.pi * t) + 14 * i, 1), round(-150 + 22 * math.sin(2 * math.pi * t) + 12 * (i % 2), 1)), 18, phase=i * 0.06, turn=False)
    for q in range(3):
        layers.append(pixels(WING[q], {"w": gc}, C * 0.8, 0.12, AT, (0, 0), moves=[*way, dict(played(1, [0, 1, 2, 1], q), phase=i * 0.27)]))
low = "#F8CCC4" if DAY else "#4E4488"
kit.OWN.add(low)
shot = Shot(AT, (0, 2.0, 22), 0, 27, 120, 220, wide=150)
GR = ["#A8B4E8", "#D0C0E4", "#F4CCE0", "#FFE0CC"] if DAY else ["#121848", "#26286C", "#423E88", "#6A5098"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.46, 0.60], L, still=1.5)
