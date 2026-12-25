"""Writes live.json: A glass house full of plants; a little robot waters one pot, again and again, until it blooms. Run it after changing anything here, then tools/build.py."""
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

BENCH, POTM, LEAF, FLOWER, SOIL, ROBOT, FACE, JOINT, CAN, STEEL, HOSE, GLASSM, STONEM, CRATE, STALK, BUD, TAGM, FERN, CACT = range(10, 29)
POT = (2.72, 2.62)                                               # the pot that gets all the water
PLANTS = [(0.36, 3.45, 0.22, 0), (0.34, 2.80, 0.20, 1), (0.36, 2.15, 0.24, 2), (0.34, 1.50, 0.19, 3), (0.42, 0.42, 0.30, 4), (1.18, 0.34, 0.20, 1), (1.78, 0.34, 0.20, 5), (2.38, 0.36, 0.22, 0), (2.98, 0.34, 0.20, 3), (3.58, 0.36, 0.22, 2)]
HB = 0.52                                                        # height of the bench


def robot(a, y, b, s):
    """Stands behind the pot on two wheels, can in its hand."""
    k = s.get("pour", 0)
    A, B = spin(a - 1.95, b - 2.30, 22)                         # A towards the pot
    e = 0.02 * s.get("up", 0)
    yield block(A, y - e, B, -0.19, 0.19, 0.24, 0.66, -0.17, 0.17, 0.07), ROBOT
    yield block(A, y - e, B, -0.21, 0.21, 0.74, 1.06, -0.19, 0.19, 0.09), ROBOT
    yield np.minimum(np.maximum(np.abs(A) - 0.15, np.maximum(np.abs(y - e - 0.90) - 0.095, np.abs(B - 0.185) - 0.012)), np.maximum(np.abs(B) - 0.13, np.maximum(np.abs(y - e - 0.90) - 0.095, np.abs(A - 0.205) - 0.012))), FACE
    yield np.min([np.maximum(np.hypot(A, B) - 0.06, np.abs(y - e - 0.70) - 0.06), np.maximum(np.hypot(A, B) - 0.014, np.abs(y - e - 1.14) - 0.09), np.maximum(np.hypot(A, y - 0.13) - 0.13, np.abs(np.abs(B) - 0.16) - 0.045), stick(A, y - e, B, (0.02, 0.56, 0.20), (0.16, 0.44 + 0.10 * k, 0.24), 0.036), stick(A, y - e, B, (0.16, 0.44 + 0.10 * k, 0.24), (0.34, 0.60 + 0.12 * k, 0.12), 0.034), stick(A, y - e, B, (0.0, 0.56, -0.20), (-0.02, 0.36, -0.24), 0.036)], 0), JOINT
    yield ball(A, y - e - 1.25, B, 0.045), BUD
    # the can: it tips over when it pours
    U, V_ = spin(A - 0.40, y - e - 0.62 - 0.12 * k, -34 * k)
    c = np.maximum(np.hypot(U, B - 0.10) - 0.105 - 0.03 * V_, np.abs(V_) - 0.10)
    c = np.min([c, stick(U, V_, B, (0.08, -0.05, 0.10), (0.27, 0.13, 0.10), 0.028, 0.022), np.maximum(stick(U, V_, B, (0.26, 0.12, 0.10), (0.30, 0.155, 0.10), 0.045, 0.055), -9), np.maximum(np.abs(np.hypot(U + 0.04, V_ - 0.08) - 0.10) - 0.015, np.maximum(np.abs(B - 0.10) - 0.018, -V_ + 0.05))], 0)
    yield c, CAN


def things(a, y, b, x, z, s):
    yield np.minimum(block(a, y, b, 0.0, 0.72, HB - 0.06, HB, 0.0, 3.92, 0.01), block(a, y, b, 0.0, 3.92, HB - 0.06, HB, 0.0, 0.72, 0.01)), BENCH
    yield np.minimum(block(a, y, b, 0.02, 0.62, 0.0, HB - 0.05, 0.0, 3.86, 0.01), block(a, y, b, 0.0, 3.86, 0.0, HB - 0.05, 0.02, 0.62, 0.01)), STONEM
    p = so = lf = fl = fe = ca = None
    for i, (u, v, r, kind) in enumerate(PLANTS):
        q = np.hypot(a - u, b - v)
        big = kind == 4
        h0, hp = (HB, 0.30) if not big else (HB, 0.38)
        e = np.maximum(np.minimum(q - np.interp(y, [h0, h0 + hp], [r * 0.62, r * 0.92]), np.maximum(q - r, np.abs(y - h0 - hp + 0.03) - 0.035)), np.maximum(h0 - y, y - h0 - hp))
        g = np.maximum(q - r * 0.86, np.abs(y - h0 - hp + 0.015) - 0.02)
        p, so = (e, g) if p is None else (np.minimum(p, e), np.minimum(so, g))
        top = h0 + hp
        if kind == 0:
            d = leaves(a, y, b, (u, top - 0.02, v), 11, 0.72, 0.065, 1.2, 1.0, i)
            lf = d if lf is None else np.minimum(lf, d)
        elif kind in (1, 3):
            d = bush(a, y, b, (u, top + 0.17, v), 0.25, 16, 0.42, i)
            lf = d if lf is None else np.minimum(lf, d)
            d = None
            for j in range(9):
                t, w = j * 2.4 + i, 1 - 1.5 * (j + 0.5) / 9
                rr = math.sqrt(max(0, 1 - w * w)) * 0.27
                c_ = ball(a - u - rr * math.cos(t), y - top - 0.17 - w * 0.27, b - v - rr * math.sin(t), 0.055)
                d = c_ if d is None else np.minimum(d, c_)
            fl = d if fl is None else np.minimum(fl, d)
        elif kind == 2:
            d = leaves(a, y, b, (u, top - 0.02, v), 14, 0.66, 0.045, 1.0, 1.5, i)
            fe = d if fe is None else np.minimum(fe, d)
        elif kind == 5:
            d = np.min([np.maximum(np.hypot(a - u, b - v) - 0.095 - 0.012 * np.cos(np.arctan2(b - v, a - u) * 9), np.abs(y - top - 0.20) - 0.20), ball(a - u, y - top - 0.40, b - v, 0.10), stick(a, y, b, (u, top + 0.16, v), (u + 0.17, top + 0.20, v), 0.045), stick(a, y, b, (u + 0.17, top + 0.20, v), (u + 0.17, top + 0.36, v), 0.045), stick(a, y, b, (u, top + 0.24, v), (u - 0.15, top + 0.27, v), 0.040), stick(a, y, b, (u - 0.15, top + 0.27, v), (u - 0.15, top + 0.40, v), 0.040)], 0)
            ca = d
            d = np.min([ball(a - u, y - top - 0.52, b - v, 0.05), ball(a - u - 0.17, y - top - 0.42, b - v, 0.035)], 0)
            fl = d if fl is None else np.minimum(fl, d)
        else:                                                    # the big one in the corner: wide leaves on stalks
            for j in range(9):
                t, w = -0.6 + j * 2.4, 0.35 + 0.55 * ((j * 0.618) % 1)
                tip = (u + 0.55 * w * abs(math.cos(t)) - 0.10, top + 0.95 - 0.5 * w + 0.10 * (j % 3), v + 0.55 * w * abs(math.sin(t)) - 0.10)
                c1, s1 = math.cos(t), math.sin(t)
                d = np.maximum(ball(a - tip[0], y - tip[1] + 0.25 * np.hypot(a - tip[0], b - tip[2]), b - tip[2], 0.24, 0.035, 0.24), -0.0 * a - 9)
                st = stick(a, y, b, (u, top, v), (tip[0], tip[1] - 0.02, tip[2]), 0.016)
                lf = np.min([d * 0.8, st] if lf is None else [lf, d * 0.8, st], 0)
    yield p * 0.9, POTM
    yield so, SOIL
    yield lf, LEAF
    yield fl, FLOWER
    yield fe, FERN
    yield ca * 0.8, CACT
    yield from robot(a, y, b, s)
    # the pot in the middle of the floor and what grows in it: g = 0 nothing, 1 a sprout, 2 a bud, 3 a flower
    q = np.hypot(a - POT[0], b - POT[1])
    yield np.maximum(np.minimum(q - np.interp(y, [0, 0.34], [0.17, 0.25]), np.maximum(q - 0.28, np.abs(y - 0.31) - 0.04)), np.maximum(-y, y - 0.35)), POTM
    yield np.maximum(q - 0.235, np.abs(y - 0.335) - 0.02), SOIL
    g = s.get("grow", 0)
    if g:
        h = (0, 0.20, 0.42, 0.52)[g]
        yield np.min([stick(a, y, b, (POT[0], 0.33, POT[1]), (POT[0], 0.33 + h, POT[1]), 0.022)] + [np.maximum(ball(*(lambda A, B: (A - 0.10, y - 0.33 - u * h - 0.25 * A, B))(*spin(a - POT[0], b - POT[1], t)), 0.12, 0.020, 0.055), -9) * 0.8 for u, t in ((0.45, 20), (0.6, 200), (0.3, 110))[:g + 1]], 0), STALK
        if g == 2:
            yield ball(a - POT[0], y - 0.33 - h - 0.04, b - POT[1], 0.055, 0.085, 0.055), BUD
        if g == 3:
            A, B = a - POT[0], b - POT[1]
            Y = y - 0.33 - h - 0.05
            U, V_ = (A + B) * HALF, (A - B) * HALF                # it looks at us
            T, N = spin(Y, U, 25)
            t = np.arctan2(T, V_)
            r = np.hypot(T, V_)
            yield np.maximum(r - 0.215 * (0.72 + 0.28 * np.abs(np.cos(t * 4))), np.abs(N - 0.25 * r * r * 2) - 0.022) * 0.7, FLOWER
            yield ball(T, V_, N - 0.02, 0.070, 0.070, 0.045), TAGM
    # crates, tools, a hose
    yield np.maximum(block(a, y, b, 3.12, 3.72, 0.0, 0.30, 1.05, 1.55, 0.01), -block(a, y, b, 3.17, 3.67, 0.05, 0.5, 1.10, 1.50, 0.0)), CRATE
    yield np.min([ball(a - 3.28 - 0.15 * i, y - 0.24, b - 1.22 - 0.16 * j, 0.085) for i in range(3) for j in range(2)], 0), FLOWER
    h = None
    for i in range(3):
        d = np.hypot(np.hypot(a - 1.15, b - 3.28) - 0.24 - 0.02 * i, y - 0.035 - 0.055 * i) - 0.030
        h = d if h is None else np.minimum(h, d)
    yield np.minimum(h, stick(a, y, b, (1.15, 0.03, 3.54), (0.72, 0.03, 3.80), 0.030)), HOSE


def paint(a, y, b, n, m, base, emit, s, x, z):
    f = m == FLOOR
    base[f] = tiles("#E8D4AC", "#D4B888", a[f], b[f], 0.44)
    wet = f & (np.hypot(a - POT[0], b - POT[1]) < 0.42 + 0.10 * rough(a * 6, b * 6, 0.0, 2))
    base[wet] *= 0.72
    w = (m == LEFT) | (m == RIGHT)
    base[w] = rgb("#F4F8F0")
    k = m == BENCH
    base[k] = wood("#C89058", "#9A6638", np.where(a < 0.75, a, b)[k] * 1.0, np.where(a < 0.75, b, a)[k], 1.0, 12)
    k = m == STONEM
    u = np.where(a < 0.63, b, a)
    u = np.where(np.abs(n[:, 0]) > 0.6, b, a)
    r = np.floor(y / 0.13)
    j = (np.modf(np.abs(y / 0.13))[0] < 0.12) | (np.modf(np.abs(u / 0.30 + 0.5 * (r % 2)))[0] < 0.06)
    base[k] = (rgb("#C87A58") * (0.84 + 0.26 * chance(np.floor(u / 0.30 + 0.5 * (r % 2)), r))[:, None] * np.where(j, 0.72, 1)[:, None])[k]
    k = m == POTM
    i = np.argmin([np.hypot(a - u, b - v) for u, v, _, _ in PLANTS] + [np.hypot(a - POT[0], b - POT[1])], 0)
    c = np.stack([rgb(q) for q in ("#E07A4E", "#6AB0D0", "#F4ECDC", "#F0C050", "#D86A48", "#F4ECDC", "#E07A4E", "#6AB0D0", "#D890B0", "#F0C050", "#E0683E")])[i]
    z1 = (i % 3 == 1) & (np.abs(np.modf(np.abs(y * 9))[0] - 0.5) < 0.16)
    z2 = (i == 10) & (np.abs(y - 0.17 - 0.03 * np.sign(np.sin(np.arctan2(b - POT[1], a - POT[0]) * 9))) < 0.018)
    base[k] = np.where((z1 | z2)[:, None], rgb("#FFF8EC"), c)[k]
    for mm in (LEAF, FERN):
        k = m == mm
        base[k] *= (0.68 + 0.62 * rough(x[k] * 6, y[k] * 6, z[k] * 6, 2))[:, None]
    k = m == CACT
    base[k & (chance(np.floor(x * 26), np.floor(y * 26), np.floor(z * 26)) < 0.10)] = rgb("#F0F8D8")
    k = m == FLOWER
    i = np.argmin([np.hypot(a - u, b - v) for u, v, _, _ in PLANTS], 0)
    c = np.stack([rgb(q) for q in ("#F08AB0", "#F0608A", "#FFFFFF", "#F8D050", "#FFFFFF", "#B080E0", "#F080B0", "#FFFFFF", "#F8A040", "#FFFFFF")])[i]
    c = np.where((np.hypot(a - POT[0], b - POT[1]) < 0.4)[:, None], rgb("#FF7AA8"), c)
    c = np.where(((y < 0.34) & (a > 3.0))[:, None], rgb("#F08030"), c)
    base[k] = c[k]
    k = m == FACE
    A, B = spin(a - 1.95, b - 2.30, 22)
    e = 0.02 * s.get("up", 0)
    U = np.where(B > 0.17, A, -B)
    eye = np.hypot(np.abs(U - 0.0) - 0.065, y - e - 0.915) < 0.030
    if s.get("happy"):
        eye = (np.abs(np.hypot(np.abs(U) - 0.065, y - e - 0.90) - 0.032) < 0.012) & (y - e > 0.905)
    mo = (np.abs(np.hypot(U, y - e - 0.885) - 0.045) < 0.010) & (y - e < 0.865)
    emit[k] = np.where((eye | mo)[:, None], rgb("#7AFFE0"), rgb("#1E3040"))[k]
    k = m == ROBOT
    base[k & (y < 0.7) & (np.abs(y - 0.42) < 0.035)] = rgb("#F0A030")
    k = m == CRATE
    base[k] = (wood("#D8A468", "#A87444", y, a + b, 0.0, 9) * np.where(np.modf(np.abs(y / 0.10))[0] < 0.12, 0.6, 1)[:, None])[k]
    return dict(thin=np.where((m == LEAF) | (m == FERN) | (m == FLOWER), 0.35, 0))


def view(u, v, side):
    c = mix(rgb("#D0F0F0") if DAY else rgb("#4A5498"), rgb("#7AC8F0") if DAY else rgb("#141C50"), v)
    s_ = 3.0 if side == "l" else 8.0
    if DAY:
        c = np.where((rough(u * 5 + s_, v * 5, 0.0, 3) > 0.60)[:, None], rgb("#FFFFFF"), c)
    else:
        c = np.where((chance(np.floor(u * 40), np.floor(v * 26), s_) < 0.05)[:, None], rgb("#FFFFFF"), c)
    for h, k, col in ((0.36, 9.0, "#8AC878" if DAY else "#26406A"), (0.20, 15.0, "#5AA858" if DAY else "#1C3254")):
        c = np.where((v < h + 0.07 * np.sin(u * k + s_) + 0.05 * rough(u * 24, 1.0, s_, 2))[:, None], rgb(col) * (0.85 + 0.3 * rough(u * 16, v * 9, k, 2))[:, None], c)
    return c * (0.95 if DAY else 1)


COL = {FLOOR: "#D8C498", LEFT: "#F4F8F0", RIGHT: "#F4F8F0", EDGE: "#FFFFFF", FRAME: ("#F8FCF8", 0.2), TRIM: "#E8E0D0", VIEW: "#000000", SOIL: "#5A3A28", LEAF: "#48A85A", FERN: "#6AB84A", CACT: "#3E9A68", FLOWER: "#F080A0", ROBOT: ("#F4F6FA", 0.35), JOINT: ("#8A94A8", 0.35), CAN: ("#3AA0D0", 0.4), BUD: ("#F06090", 0.2),
       STALK: "#58B850", TAGM: "#FFD040", HOSE: ("#3EB070", 0.3)}
W4 = [(s, 0.52 + 0.98 * i, 1.66, 0.42, 0.90) for s in "lr" for i in range(4)]
NL = [] if DAY else [((1.4, 2.2, 1.4), "#FFE0A0", 1.7), ((2.5, 1.5, 2.8), "#FFE0B0", 1.0)]
room = Room(things, paint, COL, LIGHT, SKY_, W4, view, NL)
CH = room.also(dict(pour=1), dict(grow=1), dict(grow=2), dict(grow=3), dict(happy=1, up=1, grow=3), dict(pour=1, grow=1), dict(pour=1, grow=2))
sheet = Sheet([(room.pic, room.mask)] + CH, 90)
C, AT = room.shot.cell, room.shot.at
layers = room.shade("#8AB8B0" if DAY else "#08101E") + room.layers(sheet)
def only(i, box_):
    """The part of a picture inside a box of the room, so that robot and flower can act on their own."""
    p, on = CH[i]
    x0, y0 = room.spot(*box_)
    w = room.shot.wide
    cut_ = int(x0 / C + w / 2)
    m = on.copy()
    return p, m, cut_
def half(i, left):
    p, on, k = only(i, (2.42, 0.4, 2.62))
    m = on.copy()
    if left:
        m[:, k:] = False
    else:
        m[:, :k] = False
    return p, m
# 12 s: three times it pours, each time something grows; then the flower stands, and in the end it is picked and all begins again
pic_pour = (CH[0][0], CH[0][1])
layers += room.show(sheet, half(1, False), 24, (0, 0), (0.22, 1), (0.44, 0), (1, 0), depth=0.42)
layers += room.show(sheet, half(2, False), 24, (0, 0), (0.44, 1), (0.66, 0), (1, 0), depth=0.42)
layers += room.show(sheet, half(3, False), 24, (0, 0), (0.66, 1), (0.98, 0), (1, 0), depth=0.42)
pour = [(0, 0), (0.06, 1), (0.20, 0), (0.28, 1), (0.42, 0), (0.50, 1), (0.64, 0), (1, 0)]
layers += room.show(sheet, half(0, True), 24, *pour, depth=0.44)
hop = [(0, 0)] + [q for i in range(6) for q in ((round(0.70 + 0.04 * i, 3), 1), (round(0.72 + 0.04 * i, 3), 0))] + [(1, 0)]
layers += room.show(sheet, half(4, True), 24, *hop, depth=0.44)
kit.OWN.update(["#A8E8FF", "#5AB8F0", "#FFFFFF", "#FFE070"])
x_, y_ = room.spot(2.60, 0.80, 2.56)
gx, gy = room.spot(POT[0], 0.36, POT[1])
for i in range(8):
    t = i / 8
    dx = round(gx - x_ + 9 * math.sin(i * 2.4), 1)
    layers.append(pixels(["a", "b"], {"a": "#A8E8FF", "b": "#5AB8F0"}, C * 1.1, 0.5, AT, (x_, y_), moves=[move("x", 0.75, 0, round(dx * 0.5, 1), dx, phase=t, ease="line"), move("y", 0.75, 0, round((gy - y_) * 0.35, 1), round(gy - y_, 1), phase=t, ease="line"), move("alpha", 0.75, (0, 0), (0.08, 1), (0.92, 1), (1, 0), phase=t), move("alpha", 24, *pour, ease="step")]))
for i in range(5):
    t = i * 1.257
    layers.append(pixels(["..x..", "..x..", "xxxxx", "..x..", "..x.."], {"x": "#FFE070" if i % 2 else "#FFFFFF"}, C, 0.62, AT, (round(gx + 34 * math.cos(t), 1), round(gy - 54 + 30 * math.sin(t), 1)), moves=[move("scale", 3, 0.2, 1.1, 0.2, phase=i / 5), move("alpha", 24, (0, 0), (0.67, 0), (0.69, 1), (0.94, 1), (0.97, 0), (1, 0))]))
# two butterflies over the plants
kit.OWN.update(["#F8A040", "#FFF0C0", "#6A4A3A"])
for i in range(2):
    bx, by = room.spot(1.2 + 0.9 * i, 1.6, 0.9)
    way = along(12, lambda t, bx=bx, by=by, i=i: (round(bx + 46 * math.sin(2 * math.pi * t), 1), round(by + 20 * math.sin(4 * math.pi * t + i), 1)), 24, phase=i * 0.4, turn=False)
    for q, r in enumerate((["aa.aa", "aabaa", ".aba."], [".a.a.", ".aba.", ".aba."])):
        layers.append(pixels(r, {"a": "#F8A040" if i else "#FFF0C0", "b": "#6A4A3A"}, C, 0.63, AT, (0, 0), moves=[*way, move("alpha", 0.5, *(((0, 1), (0.5, 0), (1, 1)) if q == 0 else ((0, 0), (0.5, 1), (1, 0))), ease="step")]))
GR = ["#98D0E0", "#B8E4DC", "#DCF0D0"] if DAY else ["#0E1A3A", "#1A3058", "#2E5064"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.45, 1], L, still=17.4)
