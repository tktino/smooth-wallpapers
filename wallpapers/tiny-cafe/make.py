"""Writes live.json: A small café on a rainy day: a bear behind the counter, cakes under glass, steam over the cups. Run it after changing anything here, then tools/build.py."""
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

LIGHT.update(**(dict(warm="#E8ECF8", bright=0.62, cool="#A8B0D8", dim=0.80) if DAY else {}))
COUNT, TOP_, MACH, STEEL, BEAR, NOSE, APRON, EARS, SHELFM, CUP, BOARDM, CAKE, DOME, TABLE, SEAT, LAMPM, CORD, PLANT, POTM, RUGM, BOOKM, SAUCER, COFFEE, UMB, JAR = range(10, 35)
CUPS = [(2.80 + 0.19 * i, 1.62, i) for i in range(6)] + [(2.80 + 0.19 * i, 2.07, i + 3) for i in range(6)]


def bear(a, y, b, s):
    t = s.get("tilt", 0)
    A, Y = spin(a - 2.25, y - 1.27, 7 * t)
    B = b - 0.52
    h = melt(ball(A, Y - 0.26, B, 0.235, 0.215, 0.205), ball(A, Y - 0.20, B - 0.16, 0.105, 0.080, 0.090), 0.05)
    body = np.maximum(np.hypot(A, B * 1.15) - np.interp(Y, [-0.7, -0.2, 0.08], [0.33, 0.29, 0.16]), np.maximum(Y - 0.10, -0.7 - Y))
    lift = 0.05 * s.get("wipe", 0)
    arm = np.minimum(stick(A, Y, B, (-0.25, -0.05, 0.02), (-0.30, -0.16, 0.26), 0.085, 0.075), stick(A, Y, B, (0.25, -0.05, 0.02), (0.20 - lift, -0.05, 0.30), 0.085, 0.075))
    arm = np.minimum(arm, stick(A, Y, B, (-0.30, -0.16, 0.26), (-0.06 + lift, 0.0, 0.33), 0.075, 0.070))
    yield np.min([h, body, arm], 0), BEAR
    yield np.min([ball(np.abs(A) - 0.165, Y - 0.44, B + 0.01, 0.075, 0.075, 0.045)], 0), EARS
    yield ball(A, Y - 0.235, B - 0.245, 0.036, 0.026, 0.022), NOSE
    yield np.maximum(np.hypot(A, B * 1.15) - np.interp(Y, [-0.7, -0.2, 0.08], [0.345, 0.305, 0.17]), np.maximum(np.maximum(Y + 0.12, -0.7 - Y), np.maximum(np.abs(A) - 0.19, -B))), APRON
    yield np.maximum(np.maximum(np.abs(np.hypot(A - 0.06, B - 0.36) - 0.055) - 0.014, np.abs(Y - 0.03) - 0.06), -9), CUP


def things(a, y, b, x, z, s):
    yield block(a, y, b, 0.95, 3.90, 0.0, 0.94, 0.98, 1.42, 0.02), COUNT
    yield block(a, y, b, 0.90, 3.95, 0.93, 1.00, 0.93, 1.50, 0.02), TOP_
    yield from bear(a, y, b, s)
    # the machine
    yield np.min([block(a, y, b, 1.05, 1.75, 1.00, 1.10, 1.00, 1.40, 0.03), block(a, y, b, 1.05, 1.75, 1.30, 1.58, 1.00, 1.38, 0.04), block(a, y, b, 1.08, 1.72, 1.05, 1.40, 1.00, 1.16, 0.02)], 0), MACH
    yield np.min([np.maximum(np.hypot(a - 1.25, b - 1.30) - 0.055, np.abs(y - 1.27) - 0.04), np.maximum(np.hypot(a - 1.55, b - 1.30) - 0.055, np.abs(y - 1.27) - 0.04), stick(a, y, b, (1.25, 1.26, 1.32), (1.25, 1.24, 1.50), 0.018), stick(a, y, b, (1.55, 1.26, 1.32), (1.55, 1.24, 1.50), 0.018), block(a, y, b, 1.10, 1.70, 1.60, 1.62, 1.04, 1.34, 0.005)], 0), STEEL
    d = None
    for u, h, i in CUPS:
        q = np.hypot(a - u, b - 0.17)
        e = np.minimum(np.maximum(q - 0.070 - 0.12 * np.clip(y - h, 0, 0.1) * 1.2, np.abs(y - h - 0.055) - 0.055), np.maximum(np.abs(np.hypot(a - u - 0.085, y - h - 0.06) - 0.032) - 0.010, np.abs(b - 0.17) - 0.012))
        d = e if d is None else np.minimum(d, e)
    d = np.min([d, post(a, y, b, 1.25, 1.31, 0.05, 1.10, 1.19), np.maximum(np.hypot(a - 1.38, b - 1.14) - 0.05, np.abs(y - 1.68) - 0.05), np.maximum(np.hypot(a - 1.55, b - 1.18) - 0.05, np.abs(y - 1.68) - 0.05), post(a, y, b, 0.92, 2.72, 0.06, 0.80, 0.90)], 0)
    yield d, CUP
    yield np.minimum(block(a, y, b, 2.68, 3.88, 1.57, 1.62, 0, 0.32, 0.01), block(a, y, b, 2.68, 3.88, 2.02, 2.07, 0, 0.32, 0.01)), SHELFM
    yield block(a, y, b, 0.72, 1.55, 1.70, 2.38, 0.0, 0.04, 0.01), BOARDM
    # cakes: under a dome, on plates, in a jar
    q = np.hypot(a - 2.98, b - 1.20)
    yield np.maximum(np.maximum(q - 0.185, np.abs(y - 1.14) - 0.075), -np.maximum(np.abs(np.arctan2(b - 1.20, a - 2.98) - 1.1) - 0.45, 0.02 - q)) * 0.8, CAKE
    yield np.min([np.maximum(q - 0.25, np.abs(y - 1.04) - 0.012), np.maximum(q - 0.05, np.abs(y - 1.02) - 0.03), np.maximum(np.hypot(a - 3.50, b - 1.22) - 0.20, np.abs(y - 1.015) - 0.012), np.maximum(np.hypot(a - 0.92, b - 2.72) - 0.10, np.abs(y - 0.79) - 0.01), np.maximum(np.hypot(a - 0.62, b - 2.45) - 0.13, np.abs(y - 0.79) - 0.01)], 0), SAUCER
    yield np.min([np.hypot(np.hypot(a - 3.50 - 0.08 * math.cos(t), b - 1.22 - 0.08 * math.sin(t)) - 0.055, y - 1.06 - h) - 0.038 for t, h in ((0.3, 0), (2.4, 0), (4.5, 0), (1.2, 0.06))], 0), JAR
    yield np.maximum(np.hypot(a - 0.62, b - 2.45) - 0.09, np.abs(y - 0.83) - 0.035), JAR
    # a table, two seats, a book
    q = np.hypot(a - 0.80, b - 2.60)
    yield np.min([np.maximum(q - 0.46, np.abs(y - 0.755) - 0.028), np.maximum(q - 0.04, np.abs(y - 0.4) - 0.36), np.maximum(q - 0.24 + y * 0.8, np.abs(y - 0.04) - 0.04)], 0), TABLE
    c = None
    for u, v, du, dv in ((0.62, 1.72, 0, -1), (1.52, 3.05, 1, 0.45), (2.55, 2.55, 9, 9), (3.35, 2.30, 9, 9)):
        r = np.hypot(a - u, b - v)
        if du == 9:                                              # high stools at the counter
            e = np.min([np.maximum(r - 0.19, np.abs(y - 0.66) - 0.05), np.maximum(r - 0.035, np.abs(y - 0.35) - 0.32), np.maximum(np.abs(r - 0.15) - 0.018, np.abs(y - 0.25) - 0.018), np.maximum(r - 0.17, np.abs(y - 0.02) - 0.02)], 0)
        else:
            n = math.hypot(du, dv)
            back = np.maximum(np.maximum(np.abs(r - 0.25) - 0.045, np.abs(y - 0.72) - 0.27), 0.05 - ((a - u) * du + (b - v) * dv) / n)
            e = np.min([np.maximum(r - 0.27, np.abs(y - 0.45) - 0.07), back, legs(a, y, b, u - 0.17, u + 0.17, 0.42, v - 0.17, v + 0.17, 0.028)], 0)
        c = e if c is None else np.minimum(c, e)
    yield c, SEAT
    yield np.minimum(block(*(lambda p, q_: (p, y, q_))(*spin(a - 0.95, b - 2.42, 30)), -0.13, 0.13, 0.78, 0.81, -0.09, 0.09, 0.005), 9), BOOKM
    # two lamps that hang over the counter, one over the table
    l = c2 = None
    for u, v, h in ((1.05, 1.22, 2.16), (3.72, 1.22, 2.10), (0.85, 2.55, 1.72)):
        r = np.hypot(a - u, b - v)
        e = np.maximum(np.abs(r - np.interp(y, [h - 0.12, h + 0.12], [0.20, 0.05])) - 0.018, np.abs(y - h) - 0.13)
        g = np.maximum(r - 0.010, np.maximum(h + 0.1 - y, y - 2.75))
        l, c2 = (e, g) if l is None else (np.minimum(l, e), np.minimum(c2, g))
    yield l * 0.8, LAMPM
    yield c2, CORD
    yield np.maximum(np.hypot(a - 3.55, b - 3.45) - 0.20 - 0.10 * np.clip(y, 0, 0.4), np.abs(y - 0.20) - 0.20), POTM
    yield leaves(a, y, b, (3.55, 0.36, 3.45), 13, 0.95, 0.085, 1.15, 1.1, 0.7), PLANT
    yield np.maximum(np.hypot(a - 0.95, b - 2.65) - 1.10, np.abs(y - 0.012) - 0.015), RUGM
    # wet umbrellas in a stand
    yield np.min([np.maximum(np.abs(np.hypot(a - 0.28, b - 3.70) - 0.15) - 0.015, np.abs(y - 0.22) - 0.22)], 0), STEEL
    yield np.min([np.maximum(stick(a, y, b, (0.26, 0.05, 3.70), (0.20, 0.72, 3.62), 0.055, 0.035), -9), stick(a, y, b, (0.32, 0.05, 3.74), (0.36, 0.66, 3.82), 0.050, 0.035), np.maximum(np.abs(np.hypot(np.hypot(a - 0.20, 0), y - 0.80) - 0.05) - 0.014, np.abs(b - 3.60) - 0.02)], 0), UMB


def paint(a, y, b, n, m, base, emit, s, x, z):
    f = m == FLOOR
    base[f] = boards("#B07A4C", "#8A5636", a[f], b[f], 0.28, 1.5)
    w = (m == LEFT) | (m == RIGHT)
    u = np.where(m == LEFT, b, a)
    low = y < 1.0
    pan = (np.abs(np.modf(np.abs(u / 0.5))[0] - 0.5) > 0.44) | (np.abs(y - 0.93) < 0.04)
    c = np.where(low[:, None], np.where(pan[:, None], rgb("#6A3A34"), rgb("#7E4840")), rgb("#C87A66"))
    st = np.hypot(np.modf(np.abs(u / 0.34))[0] - 0.5, np.modf(np.abs(y / 0.34 + 0.5 * (np.floor(u / 0.34) % 2)))[0] - 0.5) < 0.10
    c = np.where((st & ~low)[:, None], rgb("#E0A088"), c)
    base[w] = c[w]
    k = m == COUNT
    pl = np.modf(np.abs(np.where(np.abs(n[:, 2]) > 0.6, a, b) / 0.21))[0] < 0.09
    base[k] = (wood("#D8925C", "#B06A40", np.floor(a / 0.21) * 3 + a, y, 1.0) * np.where(pl, 0.62, 1)[:, None])[k]
    k = m == TOP_
    base[k] = (rgb("#F0E4D0") * (0.88 + 0.2 * rough(a * 5, b * 5, 0.0, 4))[:, None])[k]
    k = m == BEAR
    t = s.get("tilt", 0)
    A, Y = spin(a - 2.25, y - 1.27, 7 * t)
    B = b - 0.52
    c = rgb("#C08A54") * (0.80 + 0.34 * rough(x * 12, y * 12, z * 12, 3))[:, None]
    mu = np.hypot(np.hypot(A, (Y - 0.195) * 1.2), B - 0.17) < 0.125
    c = np.where(mu[:, None], rgb("#F4DCB8"), c)
    eye = (np.hypot(np.abs(A) - 0.085, Y - 0.30) < 0.026) & (B > 0.05)
    if s.get("blink"):
        eye = (np.abs(np.abs(A) - 0.085) < 0.035) & (np.abs(Y - 0.295) < 0.009) & (B > 0.05)
    ck = (np.hypot(np.abs(A) - 0.145, Y - 0.225) < 0.030) & (B > 0.05)
    c = np.where(eye[:, None], rgb("#1A1014"), np.where(ck[:, None], rgb("#E89080"), c))
    base[k] = c[k]
    k = m == APRON
    base[k] = np.where((np.hypot(np.modf(np.abs(A * 9 + 20))[0] - 0.5, np.modf(np.abs(Y * 9 + 20))[0] - 0.5) < 0.2)[k][:, None], rgb("#F8F0E0"), rgb("#3E8A80"))
    k = m == BOARDM
    ed = (np.abs(a - 1.135) > 0.375) | (np.abs(y - 2.04) > 0.30)
    li = (np.abs(np.modf(np.abs(y * 9 + 0.2))[0] - 0.5) < 0.16) & (chance(np.floor(a * 18), np.floor(y * 9 + 0.2)) < 0.7) & (np.abs(a - 1.08) < 0.24) & (y < 2.2)
    cu = (np.abs(np.hypot(a - 1.35, y - 2.20) - 0.055) < 0.014) | ((np.abs(a - 1.0) < 0.2) & (np.abs(y - 2.24) < 0.02))
    base[k] = np.where(ed[:, None], rgb("#B8804C"), np.where((li | cu)[:, None], rgb("#F4EED8"), rgb("#2E4A44")))[k]
    k = m == CUP
    i = np.argmin([np.abs(a - q[0]) + np.abs(y - q[1] - 0.05) for q in CUPS], 0)
    col = np.stack([rgb(c) for c in ("#F8F0E4", "#E07A6A", "#6AB0A8", "#F0C060")])[i % 4]
    base[k] = np.where(((b < 0.35) & (a > 2.6))[:, None], col, rgb("#F8F4EC"))[k]
    k = m == CAKE
    lay = np.modf(np.abs((y - 1.065) / 0.05))[0] < 0.4
    base[k] = np.where((y > 1.205)[:, None], np.where((chance(np.floor(a * 22), np.floor(b * 22)) < 0.22)[:, None], rgb("#D83A4A"), rgb("#FFF4EC")), np.where(lay[:, None], rgb("#FFF0E0"), rgb("#7A4A34")))[k]
    k = m == JAR
    base[k] = np.where((a > 2)[:, None], np.where((np.modf(np.abs((a + b) * 14))[0] < 0.4)[:, None], rgb("#F8A8C0"), rgb("#D8984C")), rgb("#F0D8A0"))[k]
    k = m == RUGM
    r = np.hypot(a - 0.95, b - 2.65)
    base[k] = (np.stack([rgb("#C8483E"), rgb("#F0DCB8"), rgb("#2E6A68"), rgb("#F0DCB8")])[np.floor(r * 5.5).astype(int) % 4] * (0.88 + 0.16 * chance(np.floor(a * 26), np.floor(b * 26)))[:, None])[k]
    k = m == LAMPM
    ins = n[:, 1] < 0.05
    emit[k & ins] = rgb("#FFD880") * 1.0
    k = m == UMB
    base[k] = np.where((a > 0.29)[:, None], rgb("#F0C040"), rgb("#3A6AB0"))[k]
    k = m == PLANT
    base[k] *= (0.7 + 0.6 * rough(x[k] * 6, y[k] * 6, z[k] * 6, 2))[:, None]
    k = m == BOOKM
    base[k & (y > 0.80)] = np.where((np.abs(spin(a - 0.95, b - 2.42, 30)[0]) < 0.10)[k & (y > 0.80)][:, None], rgb("#F8F0D8"), rgb("#C84A4A"))
    return dict(thin=np.where((m == PLANT) | (m == LAMPM), 0.3, 0), metal=np.where((m == MACH) | (m == STEEL), 0.3, 0))


def view(u, v, side):
    """A street in the rain: grey houses, lamps, the wet road."""
    c = mix(rgb("#B8C4D8") if DAY else rgb("#4A5488"), rgb("#8A9AB8") if DAY else rgb("#1E2650"), v)
    for k, (w, hh, col) in enumerate(((0.19, 0.50, "#7A88A8" if DAY else "#2E3866"), (0.27, 0.36, "#5E6C8E" if DAY else "#222A54"))):
        i = np.floor(u / w + k * 0.4)
        h = hh + 0.28 * chance(i, k + 3.0)
        on = (v < h) & (v > 0.14)
        lit = (np.abs(np.modf(u / w * 3 + k * 1.2)[0] - 0.5) < 0.22) & (np.abs(np.modf(v * 11)[0] - 0.5) < 0.25) & (chance(np.floor(u / w * 3 + k * 1.2), np.floor(v * 11), k) < 0.45)
        c = np.where(on[:, None], np.where(lit[:, None], rgb("#FFE0A0" if DAY else "#FFC860"), rgb(col)), c)
    c = np.where((v < 0.14)[:, None], (rgb("#9AA8C0") if DAY else rgb("#3A447A")) * (0.8 + 0.4 * (chance(np.floor(u * 30), np.floor(v * 60)) > 0.6))[:, None], c)
    return c


COL = {FLOOR: "#9A6640", LEFT: "#C87A66", RIGHT: "#C87A66", EDGE: "#F0DCC0", FRAME: ("#F4E8D4", 0.1), TRIM: "#5A302C", VIEW: "#000000", MACH: ("#D85048", 0.45), STEEL: ("#D0D8E4", 0.5), NOSE: ("#2A1A1A", 0.5), EARS: "#A87040", SHELFM: "#D8A068", TABLE: ("#8A5434", 0.2), SEAT: ("#3E8A80", 0.1),
       LAMPM: ("#3A8A80", 0.3), CORD: "#3A2A2A", PLANT: "#3E9A58", POTM: ("#F0E4D0", 0.15), BOOKM: "#C84A4A", SAUCER: ("#F8F4EC", 0.3), CUP: ("#F8F4EC", 0.4)}
NL = [((1.35, 1.95, 1.45), "#FFC880", 1.0 if not DAY else 0.55), ((3.45, 1.85, 1.40), "#FFC880", 1.0 if not DAY else 0.55), ((0.85, 1.45, 2.65), "#FFC880", 1.0 if not DAY else 0.55)]
room = Room(things, paint, COL, LIGHT, SKY_, [("l", 2.55, 1.62, 0.95, 0.52)], view, NL)
CH = room.also(dict(wipe=1), dict(tilt=1), dict(blink=1))
sheet = Sheet([(room.pic, room.mask)] + CH, 90)
C, AT = room.shot.cell, room.shot.at
layers = []
# rain all around the room, thin; it stays out of the way of the clock
RAIN = "#C8D4EC" if DAY else "#6A7AB8"
kit.OWN.add(RAIN)
for i in range(16):
    xx = -300 + 40 * i
    layers.append(pixels(["x"] * (7 + i % 4), {"x": RAIN}, C, 0.05, (0.5, 0), (xx + 13 * (i % 3), -60), alpha=0.42, moves=[move("y", (2, 3)[i % 2], 0, 1100, phase=(i * 0.618) % 1, ease="line")]))
layers += room.shade("#5A6484" if DAY else "#080A24") + room.layers(sheet)
layers += room.show(sheet, CH[0], 1.5, (0, 0), (0.5, 1), (1, 1))
layers += room.show(sheet, CH[1], 12, (0, 0), (0.42, 1), (0.60, 0), (1, 0))
layers += room.show(sheet, CH[2], 6, (0, 0), (0.70, 1), (0.735, 0), (1, 0))
# drops on the window
kit.OWN.add("#F0F6FF")
for i in range(7):
    b = 1.72 + 0.26 * i
    x_, y_ = room.spot(0.0, 2.08, b)
    layers.append(pixels(["x", "x"], {"x": "#F0F6FF"}, C, 0.5, AT, (x_, y_), alpha=0.8, moves=[move("y", (3, 4)[i % 2], (0, 0), (0.3, 4), (0.5, 7), (1, 54), phase=(i * 0.618) % 1), move("alpha", (3, 4)[i % 2], (0, 0), (0.1, 1), (0.9, 1), (1, 0), phase=(i * 0.618) % 1)]))
kit.OWN.add("#FFF8F0")
for (a, y, b), n_ in (((1.25, 1.22, 1.31), 3), ((0.92, 0.92, 2.72), 3)):
    x_, y_ = room.spot(a, y, b)
    for i in range(n_):
        t = i / n_
        layers.append(pixels([".x.", "xxx", ".x."], {"x": "#FFF8F0"}, C, 0.6, AT, (x_, y_), moves=[move("y", 4, 0, -30, phase=t), move("x", 4, 0, 4, -4, 3, phase=t), move("scale", 4, 0.5, 1.5, phase=t), move("alpha", 4, (0, 0), (0.2, 0.55), (1, 0), phase=t)]))
for a, y, b in ((1.05, 2.08, 1.22), (3.72, 2.02, 1.22), (0.85, 1.64, 2.55)):
    x_, y_ = room.spot(a, y, b)
    layers += halo(AT, [(x_, y_ + 4, 46)], "#FFD080", 0.16 if DAY else 0.34, every=12, depth=0.62, levels=3, alpha=(0.9, 1, 0.9))
GR = ["#5E6E8E", "#8494B0", "#A8B4C8"] if DAY else ["#10142E", "#1E2650", "#34406E"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.45, 1], L, still=2.6)
