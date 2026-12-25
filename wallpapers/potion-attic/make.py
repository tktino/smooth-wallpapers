"""Writes live.json: Under the roof a cauldron bubbles, a broom floats and an owl on the shelf keeps an eye on it all. Run it after changing anything here, then tools/build.py."""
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
from cats import *
from cats import dress
from rooms import *
L = 24
SKY_ = fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")])
LIGHT = dict(sun=(-0.30, 0.72, 0.62), warm="#FFEACB" if DAY else "#8A90E8", bright=1.0 if DAY else 0.36, cool="#B0B4E0" if DAY else "#5A58B0", dim=0.68 if DAY else 0.62)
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

CASEM, BOOK, OWL, BEAK, POT_, BREW, LEGM, TABLE, BALLM, STAND, BOTTLE, CORK, CHEST, IRON, CANDLE, STICKM, PAPER, RINGM, HERB, BEAM, ROPE, BROOMS, STRAW, MUSH, HAT = range(10, 35)
SHELVES = [0.10, 0.62, 1.14, 1.66]


def things(a, y, b, x, z, s):
    # the tall shelf on the left wall
    c = block(a, y, b, 0.02, 0.48, 0.0, 2.20, 0.55, 2.15, 0.01)
    k = None
    for h in SHELVES:
        e = block(a, y, b, 0.08, 0.60, h, h + 0.46, 0.62, 2.08, 0.0)
        k = e if k is None else np.minimum(k, e)
    yield np.maximum(c, -k), CASEM
    d = None
    for i, h in enumerate(SHELVES):
        e = books(b, y, a, 0.64, 2.06 if i != 2 else 1.45, h, 0.10, 0.38, 0.40, 0.068, i + 2.0, 0.10)
        d = e if d is None else np.minimum(d, e)
    yield d, BOOK
    yield np.min([least(ball(a - 0.30, y - 1.24, b - 1.60, 0.10), post(a, y, b, 0.30, 1.60, 0.035, 1.24, 1.42)), least(ball(a - 0.30, y - 1.25, b - 1.88, 0.11), post(a, y, b, 0.30, 1.88, 0.035, 1.25, 1.46))], 0), BOTTLE
    # the owl on top of it
    t = s.get("turn", 0)
    A, B = spin(a - 0.27, b - 1.30, 0)
    O = np.minimum(ball(A, y - 2.42, B, 0.165, 0.235, 0.165), ball(A, y - 2.68, B, 0.150, 0.135, 0.150))
    O = np.minimum(O, np.minimum(stick(A, y, np.abs(B - A * 0.0) , (0.03, 2.76, 0.09), (0.05, 2.87, 0.13), 0.04, 0.012), np.maximum(ball(A - 0.02, y - 2.40, np.abs(B) - 0.14, 0.13, 0.20, 0.05), -9)))
    yield O * 0.9, OWL
    U, W = spin(A, B, 35 + 40 * t)
    yield stick(U, y, W, (0.14, 2.68, 0), (0.20, 2.63, 0), 0.028, 0.008), BEAK
    # the cauldron
    Q, w = np.hypot(a - 2.05, b - 2.05), 0.0
    body = np.sqrt(Q ** 2 + ((y - 0.52) / 0.92) ** 2) - 0.52
    yield np.min([np.maximum(np.maximum(np.abs(body) - 0.03, y - 0.80), -9), np.hypot(Q - 0.455, y - 0.80) - 0.05] + [stick(a, y, b, (2.05 + 0.32 * math.cos(q), 0.18, 2.05 + 0.32 * math.sin(q)), (2.05 + 0.40 * math.cos(q), 0.0, 2.05 + 0.40 * math.sin(q)), 0.05) for q in (0.4, 2.5, 4.6)], 0), POT_
    yield np.maximum(Q - 0.44, np.abs(y - 0.70 - 0.012 * np.sin(Q * 24)) - 0.02), BREW
    d = None
    for i in range(5):
        q = i * 1.2566
        e = stick(a, y, b, (2.05 + 0.12 * math.cos(q), 0.10, 2.05 + 0.12 * math.sin(q)), (2.05 + 0.50 * math.cos(q + 0.4), 0.04, 2.05 + 0.50 * math.sin(q + 0.4)), 0.055)
        d = e if d is None else np.minimum(d, e)
    yield d, LEGM
    # the table at the wall on the right, with a ball of glass and bottles
    yield np.minimum(block(a, y, b, 2.45, 3.80, 0.78, 0.86, 0.10, 0.85, 0.02), np.maximum(legs(a, y, b, 2.53, 3.72, 0.80, 0.17, 0.77, 0.045), -9)), TABLE
    yield ball(a - 3.42, y - 1.14, b - 0.48, 0.215), BALLM
    yield turned(np.hypot(a - 3.42, b - 0.48), y, [(0.86, 0.20), (0.90, 0.21), (0.95, 0.10), (0.99, 0.12)]), STAND
    v = None
    for i, (u, w, r, h) in enumerate(((2.66, 0.32, 0.085, 0.20), (2.90, 0.24, 0.075, 0.27), (2.84, 0.56, 0.095, 0.14))):
        e = np.minimum(np.maximum(np.hypot(a - u, b - w) - r, np.abs(y - 0.86 - h / 2) - h / 2) - 0.01, post(a, y, b, u, w, r * 0.42, 0.86, 0.94 + h))
        v = e if v is None else np.minimum(v, e)
    yield v, BOTTLE
    yield np.min([post(a, y, b, u, w, 0.035, 0.94 + h, 1.0 + h) for u, w, h in ((2.66, 0.32, 0.20), (2.90, 0.24, 0.27), (2.84, 0.56, 0.14))], 0), CORK
    # a chest in front of the wall on the left
    T = np.where(y > 0.42, np.hypot(a - 0.42, y - 0.42) - 0.30, np.maximum(np.abs(a - 0.42) - 0.30, -y))
    yield np.maximum(T, np.abs(b - 3.15) - 0.50) - 0.01, CHEST
    yield np.maximum(np.abs(T + 0.0) - 0.022, np.minimum(np.abs(np.abs(b - 3.15) - 0.36) - 0.035, np.maximum(np.abs(y - 0.42) - 0.025, np.abs(b - 3.15) - 0.52))), IRON
    yield block(a, y, b, 0.70, 0.765, 0.30, 0.46, 3.08, 3.22, 0.02), STICKM
    # candles on the floor and on the chest
    yield np.min([post(a, y, b, 3.20, 3.30, 0.085, 0.03, 0.42), post(a, y, b, 3.42, 3.12, 0.07, 0.03, 0.26), post(a, y, b, 0.42, 3.40, 0.06, 0.72, 0.92)], 0) - 0.01, CANDLE
    yield np.min([np.maximum(np.hypot(a - 3.20, b - 3.30) - 0.16, np.abs(y - 0.025) - 0.02), np.maximum(np.hypot(a - 3.42, b - 3.12) - 0.13, np.abs(y - 0.025) - 0.02)], 0), STICKM
    yield np.minimum(block(a, y, b, 2.55, 3.00, 1.40, 2.00, 0.0, 0.02), block(a, y, b, 0, 0.02, 1.35, 1.75, 2.55, 2.85)), PAPER
    # bunches of herbs on a rope below the beam
    yield np.minimum(block(a, y, b, 0.0, 4.0, 2.55, 2.72, 0.0, 0.14, 0.01), block(a, y, b, 0.0, 0.14, 2.55, 2.72, 0.0, 4.0, 0.01)), BEAM
    h = None
    for i, v in enumerate((2.45, 2.80, 3.15, 3.50)):
        e = np.maximum(np.hypot(a - 0.16, b - v) - np.interp(y, [1.95, 2.10, 2.42, 2.52], [0.02, 0.13, 0.05, 0.02]) - 0.018 * np.sin(np.arctan2(b - v, a - 0.16) * 8 + y * 22), np.abs(y - 2.24) - 0.30) * 0.6
        h = e if h is None else np.minimum(h, e)
    yield h, HERB
    # mushrooms by the wall, a hat on a hook
    yield np.min([np.minimum(np.maximum(ball(a - u, y - q, b - v, r, r * 0.75, r), q - y), post(a, y, b, u, v, r * 0.35, 0, q)) for u, v, q, r in ((3.72, 1.35, 0.26, 0.17), (3.52, 1.18, 0.15, 0.11), (3.80, 1.62, 0.13, 0.10))], 0), MUSH
    r = np.hypot(a - 2.02 - 0.12 * np.clip(y - 1.95, 0, 1) ** 2 * 4, b - 0.16)
    yield np.minimum(np.maximum(r - 0.165 + (y - 1.62) * 0.26, np.abs(y - 1.90) - 0.30), np.maximum(np.hypot(a - 2.02, b - 0.20) - 0.29, np.abs(y - 1.62) - 0.02)) * 0.8, HAT


def paint(a, y, b, n, m, base, emit, s, x, z):
    f = m == FLOOR
    base[f] = boards("#7A4E5A", "#54344A", b[f], a[f], 0.34, 1.9)
    q = np.hypot(a - 2.05, b - 2.05)
    t = np.arctan2(b - 2.05, a - 2.05)
    ring = (np.abs(q - 1.22) < 0.025) | (np.abs(q - 1.05) < 0.018)
    ray = np.abs(np.modf(np.abs(t / (math.pi / 6) + 40))[0] - 0.5) * math.pi / 6 * q     # a sun: long and short rays
    ring |= (q > 0.60) & (q < 1.0) & (np.abs(ray - (1.0 - q) * 0.30) < 0.016)
    ring |= (np.abs(q - 1.135) < 0.045) & (np.abs(np.modf(np.abs(t / 0.349 + 40))[0] - 0.5) < 0.13)
    emit[f & ring & (n[:, 1] > 0.5)] = rgb("#C890FF") * (0.9 if not DAY else 0.75)
    w = (m == LEFT) | (m == RIGHT)
    u = np.where(m == LEFT, b, a)
    i = np.floor(u / 0.36)
    pl = np.modf(np.abs(u / 0.36))[0] < 0.07
    base[w] = (mix(rgb("#6A5AA0"), rgb("#4E427E"), rough(u * 8, y * 0.9, i, 4)) * np.where(pl, 0.6, 1.0)[:, None])[w]
    k = m == BOOK
    lv = np.clip(np.floor((y - 0.10) / 0.52), 0, 3)
    c = np.zeros_like(base)
    for i, h in enumerate(SHELVES):
        g = k & (lv == i)
        if g.any():
            base[g] = bookcolor(b[g], y[g], 0.64, h, 0.40, 0.068, i + 2.0)
    for mm, c1, c2 in ((CASEM, "#8A5A3A", "#5E3A28"), (TABLE, "#9A6A40", "#6A4228"), (CHEST, "#A8703E", "#7A4A2A"), (BEAM, "#7A5238", "#543624"), (LEGM, "#7A4A30", "#4A2A20")):
        k = m == mm
        base[k] = wood(c1, c2, y[k] + a[k] * 0.4, b[k] + a[k])
    k = m == LEGM
    emit[k & (rough(a * 9, y * 9, b * 9, 2) > 0.55)] = rgb("#FF8A3A")
    k = m == OWL
    if k.any():
        A, B = a[k] - 0.27, b[k] - 1.30
        c = mix(rgb("#9A6A44"), rgb("#6E4630"), np.clip(rough(A * 12, y[k] * 9, B * 12, 2) * 2 - 0.5, 0, 1))
        U, W = spin(A, B, 35 + 40 * s.get("turn", 0))
        front = (U > 0.02) & (y[k] < 2.56)
        c = np.where(front[:, None], np.where((np.modf(np.abs(y[k] * 16 + 0.5 * (np.floor(W * 16) % 2)))[0] < 0.4)[:, None], rgb("#B8865A"), rgb("#F0DCB8")), c)
        disk = (np.hypot(np.abs(W) - 0.062, y[k] - 2.69) < 0.075) & (U > 0)
        c = np.where(disk[:, None], rgb("#F4E4C4"), c)
        eye = (np.hypot(np.abs(W) - 0.062, y[k] - 2.69) < 0.052) & (U > 0)
        pup = (np.hypot(np.abs(W) - 0.058, y[k] - 2.69) < 0.026) & (U > 0)
        if s.get("blink"):
            c = np.where((eye & (np.abs(y[k] - 2.685) < 0.012))[:, None], rgb("#4A3024"), c)
        else:
            c = np.where(pup[:, None], rgb("#181018"), np.where(eye[:, None], rgb("#FFC030"), c))
        base[k] = c
    k = m == BREW
    g = s.get("boil", 0)
    v = rough(a * 6 + g * 1.7, b * 6 - g, g * 1.3, 3)
    emit[k] = np.where((v > 0.58)[:, None], rgb("#D8FFB0"), np.where((v > 0.47)[:, None], rgb("#70F090"), rgb("#30C070")))[k] * (1.0 if not DAY else 0.85)
    k = m == BALLM
    if k.any():
        c = mix(rgb("#4A60D8"), rgb("#B8E0FF"), np.clip(rough(a[k] * 7 + 3, y[k] * 7, b[k] * 7, 3) * 2.2 - 0.6, 0, 1))
        emit[k] = c * (0.6 + 0.5 * np.clip(n[k][:, 1] * 0.5 + 0.5, 0, 1))[:, None]
    k = m == BOTTLE
    c = np.where((a > 2.87)[:, None], rgb("#E05AA0"), np.where((b > 0.45)[:, None], rgb("#F0B040"), rgb("#50C8E0")))
    c = np.where((a < 1)[:, None], np.where((b < 1.75)[:, None], rgb("#60D080"), rgb("#E06060")), c)
    base[k] = c[k]
    k = m == PAPER
    li = (np.abs(np.modf(np.abs(y * 12))[0] - 0.5) < 0.18) & (chance(np.floor(np.where(a > 1, a, b) * 16), np.floor(y * 12)) < 0.75) & (y < 1.72)
    mo = np.hypot(np.where(a > 1, a - 2.775, b - 2.70), y - np.where(a > 1, 1.85, 1.62)) < 0.085
    base[k & li] = rgb("#8A6A48")
    base[k & mo] = rgb("#C84A5A")
    k = m == MUSH
    cap = k & (y > np.where(a > 3.65, np.where(b > 1.5, 0.12, 0.25), 0.14))
    base[k] = rgb("#F4E8D8")
    base[cap] = np.where((chance(np.floor(a[cap] * 13), np.floor(b[cap] * 13)) < 0.25)[:, None], rgb("#FFF8F0"), rgb("#D84A4A"))
    k = m == HERB
    base[k] = (np.where((np.floor((b - 2.27) / 0.35) % 2 == 0)[:, None], rgb("#6A9A5A"), rgb("#9A80C0")) * (0.7 + 0.6 * rough(x * 12, y * 12, z * 12, 2))[:, None])[k]
    k = m == HAT
    base[k & (np.abs(y - 1.68) < 0.045)] = rgb("#E0B048")
    k = m == CANDLE
    base[k] *= (0.85 + 0.15 * np.clip(y[k] * 3, 0, 1))[:, None]
    return dict(metal=np.where((m == IRON) | (m == STAND), 0.4, 0))


def view(u, v, side):
    c = mix(rgb("#F8D0B0") if DAY else rgb("#3A3A90"), rgb("#80B0E8") if DAY else rgb("#0E1240"), v)
    q = np.hypot(u - 0.55, v - 0.58)
    c = np.where((q < 0.21)[:, None], rgb("#FFF4D0") * (0.86 + 0.2 * rough(u * 9, v * 9))[:, None], c)
    if not DAY:
        c = np.where(((chance(np.floor(u * 14), np.floor(v * 14)) < 0.06) & (q > 0.25))[:, None], rgb("#FFFFFF"), c)
    e = 0.20 + 0.10 * np.sin(u * 9) + 0.05 * np.sin(u * 31)
    return np.where((v < e)[:, None], rgb("#6A78A8") if DAY else rgb("#1A1C48"), c)


COL = {FLOOR: "#6A4458", LEFT: "#5E5092", RIGHT: "#5E5092", EDGE: "#8A6A78", FRAME: ("#A8784A", 0.1), TRIM: "#7A5238", VIEW: "#000000", BEAK: "#F0A030", POT_: ("#3A3A4E", 0.45), STAND: ("#E0B050", 0.4), CORK: "#C89A60", IRON: ("#D8A848", 0.4), CANDLE: ("#F8EED0", 0.1),
       STICKM: ("#D8A848", 0.4), PAPER: "#F0E0B8", HAT: "#5A3A98", BALLM: ("#8090F0", 0.9), BOTTLE: ("#FFFFFF", 0.7), BREW: "#40D080"}
NL = [((2.05, 1.15, 2.05), "#70F0A0", 1.0 if not DAY else 0.5), ((3.42, 1.35, 0.75), "#90A8FF", 0.9 if not DAY else 0.3), ((3.25, 0.62, 3.25), "#FFB860", 0.9 if not DAY else 0.3), ((0.55, 1.10, 3.40), "#FFB860", 0.8 if not DAY else 0.3), ((2.05, 0.15, 2.75), "#FF9040", 0.55)]
room = Room(things, paint, COL, LIGHT, SKY_, [("r", 1.02, 1.75, 0.42, 0)], view, NL)


def broom(a, y, b, x, z):
    U, V_ = spin(a - 1.05, y - 1.42, 0)
    yield stick(a, y, b, (0.75, 1.55, 3.30), (1.55, 1.22, 2.35 + 0.95), 0.028), 60
    yield np.maximum(stick(a, y, b, (1.55, 1.22, 3.30), (2.02, 1.03, 3.30), 0.055, 0.135) + 0.018 * np.sin(np.arctan2(b - 3.30, y - 1.1) * 14), a - 2.06) * 0.7, 61
    yield np.maximum(stick(a, y, b, (1.55, 1.22, 3.30), (1.66, 1.175, 3.30), 0.070), -9), 62


def bpaint(a, y, b, n, m, base, emit, s, x, z):
    for k, c1, c2 in ((60, "#B07A48", "#7A4E30"), (61, "#F0C060", "#C08838"), (62, "#C8483E", "#C8483E")):
        base[m == k] = wood(c1, c2, y[m == k] * 2 + b[m == k], a[m == k], 1.0, 14)
CH = room.also(dict(boil=1), dict(boil=2), dict(blink=1), dict(turn=1))
BR = room.piece(broom, bpaint, light=dict(bright=LIGHT["bright"] * (1 if DAY else 1.6)))
sheet = Sheet([(room.pic, room.mask), BR] + CH, 90)
layers = room.shade("#5A4A78" if DAY else "#08061C") + room.layers(sheet)
C, AT = room.shot.cell, room.shot.at
for i in range(2):
    layers += room.show(sheet, CH[i], 1.5, *([(0, 0), (1 / 3, 1), (2 / 3, 0), (1, 0)] if i == 0 else [(0, 0), (2 / 3, 1), (1, 1)]))
layers += room.show(sheet, CH[3], 12, (0, 0), (0.30, 1), (0.62, 0), (1, 0))
layers += room.show(sheet, CH[2], 12, (0, 0), (0.10, 1), (0.125, 0), (0.80, 1), (0.825, 0), (1, 0))
layers.append(room.sprite(sheet, BR, 0.55, moves=[move("y", 4, 5, -7, 5), move("x", 8, -4, 5, -4), move("turn", 8, -2.5, 2.5, -2.5)]))
for (a, y, b), s in (((3.20, 0.44, 3.30), 0.55), ((3.42, 0.28, 3.12), 0.5), ((0.42, 0.94, 3.40), 0.45)):
    x_, y_ = room.spot(a, y, b)
    layers += burning(AT, (x_, y_ + 4), C, s, phase=a * 0.3, depth=0.6)
kit.OWN.update(["#A0FFB0", "#E0FFC8", "#C890FF"])
x_, y_ = room.spot(2.05, 0.78, 2.05)
for i in range(9):
    t = (i * 0.618) % 1
    layers.append(pixels([".aaa.", "a.w.a", "a...a", "a...a", ".aaa."] if i % 3 else [".a.", "awa", ".a."], {"a": "#A0FFB0", "w": "#E0FFC8"}, C, 0.62, AT, (round(x_ - 22 + 44 * ((i * 0.382) % 1), 1), y_), moves=[move("y", 4, 4, -46 - 7 * (i % 4), phase=t), move("x", 4, 0, 4, -4, 2, phase=t), move("scale", 4, 0.3, 1, 1.1, phase=t), move("alpha", 4, (0, 0), (0.12, 1), (0.8, 0.9), (0.86, 0), (1, 0), phase=t)]))
layers += halo(AT, [(x_, y_ - 6, 74)], "#70F0A0", 0.30 if not DAY else 0.16, every=3, depth=0.64, levels=4)
x_, y_ = room.spot(3.42, 1.14, 0.48)
layers += halo(AT, [(x_, y_, 44)], "#90A8FF", 0.42 if not DAY else 0.2, every=6, depth=0.64, levels=4, alpha=(0.6, 1, 0.6))
if not DAY:
    x_, y_ = room.spot(3.25, 0.5, 3.25)
    layers += halo(AT, [(x_, y_ - 8, 50)], "#FFB860", 0.34, every=3, depth=0.64, levels=4)
layers += rise(AT, (0, 90), C, 10, 320, 330, ("#C890FF", "#A0FFB0"), every=12, seed=5, size=(0.8, 1.2), most=0.6)
GR = ["#7A70B0", "#A890C0", "#E0B8C0"] if DAY else ["#0E0C2A", "#1C1644", "#34245E"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.45, 1], L, still=2.6)
