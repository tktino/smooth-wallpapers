"""Writes live.json: A sunny corner kitchen: soup on the stove, breakfast on the table, and a mouse in the wall. Run it after changing anything here, then tools/build.py."""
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

CAB, TOP_, SINK, STEEL, FRIDGE, HANDLE, STOVE, OVEN, POT_, LIDM, SOUP, SHELFM, JAR, TABLE, STOOL, PLATE, EGG, TOAST, JUICE, PLANT, POTM, CURT, HOLE, MOUSE, HOOD, CLOTH, FRUIT, RUGM = range(10, 38)


def things(a, y, b, x, z, s):
    basin = block(a, y, b, 0.12, 0.52, 0.80, 1.2, 2.00, 2.62, 0.03)
    # cupboards on the left wall with a sink, the fridge in the corner, the stove on the right
    yield np.maximum(np.minimum(block(a, y, b, 0.0, 0.62, 0.08, 0.88, 1.10, 3.55, 0.01), block(a, y, b, 2.75, 3.90, 0.08, 0.88, 0.0, 0.62, 0.01)), -basin), CAB
    yield np.maximum(np.minimum(block(a, y, b, 0.0, 0.68, 0.88, 0.94, 1.10, 3.60, 0.01), block(a, y, b, 2.75, 3.95, 0.88, 0.94, 0.0, 0.68, 0.01)), -basin), TOP_
    yield np.maximum(np.abs(basin) - 0.012, y - 0.945), SINK
    yield np.min([stick(a, y, b, (0.08, 0.94, 2.31), (0.08, 1.20, 2.31), 0.022), stick(a, y, b, (0.08, 1.20, 2.31), (0.28, 1.17, 2.31), 0.020), ball(np.abs(b - 2.31) - 0.10, y - 0.97, a - 0.08, 0.03)], 0), STEEL
    yield block(a, y, b, 0.10, 0.95, 0.04, 1.92, 0.10, 0.88, 0.07), FRIDGE
    yield np.minimum(block(a, y, b, 0.76, 0.80, 1.30, 1.62, 0.88, 0.93, 0.015), block(a, y, b, 0.76, 0.80, 0.75, 1.12, 0.88, 0.93, 0.015)), HANDLE
    yield block(a, y, b, 1.85, 2.72, 0.04, 0.92, 0.0, 0.66, 0.02), STOVE
    yield block(a, y, b, 1.98, 2.59, 0.24, 0.62, 0.64, 0.675, 0.01), OVEN
    yield np.min([block(a, y, b, 1.98, 2.59, 0.69, 0.715, 0.68, 0.72, 0.01)] + [np.maximum(np.hypot(a - 1.96 - 0.16 * i, y - 0.81) - 0.033, np.abs(b - 0.68) - 0.03) for i in range(5)], 0), HANDLE
    q = np.hypot(a - 2.10, b - 0.33)
    yield np.min([np.maximum(np.abs(q - 0.185) - 0.018, np.abs(y - 1.06) - 0.13), np.maximum(q - 0.19, np.abs(y - 0.945) - 0.015), np.maximum(np.abs(np.abs(a - 2.10) - 0.215) - 0.03, np.maximum(np.abs(y - 1.10) - 0.018, np.abs(b - 0.33) - 0.05))], 0), POT_
    yield np.maximum(q - 0.18, np.abs(y - 1.13) - 0.015), SOUP
    j = 0.05 * s.get("lid", 0)
    A, Y = spin(a - 2.10, y - 1.215 - j, 8 * s.get("lid", 0) + 14)
    yield np.min([np.maximum(ball(A, Y, b - 0.33, 0.20, 0.075, 0.20), -Y), ball(A, Y - 0.095, b - 0.33, 0.035)], 0), LIDM
    p = np.hypot(a - 2.50, b - 0.33)
    yield np.min([np.maximum(np.abs(p - 0.145) - 0.014, np.abs(y - 0.985) - 0.045), np.maximum(p - 0.15, np.abs(y - 0.945) - 0.012), stick(a, y, b, (2.50, 1.0, 0.47), (2.50, 1.02, 0.80), 0.020)], 0), STEEL
    yield np.minimum(np.maximum(p - 0.115 - 0.02 * np.sin(np.arctan2(b - 0.33, a - 2.5) * 5), np.abs(y - 0.965) - 0.012), ball(a - 2.52, y - 0.975, b - 0.34, 0.042, 0.03, 0.042)), EGG
    # the hood above the stove
    h = np.clip((y - 1.80) / 0.5, 0, 1)
    yield np.maximum(np.maximum(np.abs(a - 2.285) - np.interp(y, [1.80, 1.88, 2.20, 2.75], [0.44, 0.44, 0.15, 0.15]), np.maximum(-b, b - np.interp(y, [1.80, 1.88, 2.20, 2.75], [0.60, 0.60, 0.30, 0.30]))), np.maximum(1.80 - y, y - 2.70)) * 0.7, HOOD
    # shelves on the left wall with plates and jars
    yield np.minimum(block(a, y, b, 0.0, 0.30, 1.45, 1.50, 1.25, 1.95, 0.01), block(a, y, b, 0.0, 0.30, 1.90, 1.95, 1.25, 3.60, 0.01)), SHELFM
    d = None
    for i in range(9):
        v, h, r = 1.42 + 0.265 * i, 0.16 + 0.10 * ((i * 0.618) % 1), 0.085 + 0.02 * ((i * 0.382) % 1)
        e = np.minimum(post(a, y, b, 0.16, v, r, 1.95, 1.95 + h), post(a, y, b, 0.16, v, r * 0.8, 1.95 + h, 2.0 + h))
        d = e if d is None else np.minimum(d, e)
    d = np.min([d] + [np.maximum(np.hypot(a - 0.16, b - 1.40 - 0.19 * i) - 0.07, np.abs(y - 1.57) - 0.07) for i in range(3)] + [post(a, y, b, 0.30, 3.30, 0.10, 0.94, 1.18), post(a, y, b, 0.24, 3.05, 0.08, 0.94, 1.12)], 0)
    yield d, JAR
    yield np.min([stick(a, y, b, (0.30, 1.1, 3.30), (0.30 + 0.09 * math.cos(t), 1.40 + 0.03 * i, 3.30 + 0.09 * math.sin(t)), 0.014) for i, t in enumerate((0.4, 2.2, 4.0, 5.4))] + [ball(a - 0.30 - 0.09 * math.cos(t), y - 1.43 - 0.03 * i, b - 3.30 - 0.09 * math.sin(t), 0.04, 0.055, 0.03) for i, t in enumerate((0.4, 2.2))], 0), SHELFM
    # the table with breakfast for two
    q = np.hypot(a - 2.35, b - 2.55)
    yield np.min([np.maximum(q - 0.66, np.abs(y - 0.74) - 0.03), np.maximum(q - 0.055, np.abs(y - 0.36) - 0.36), np.maximum(q - 0.30 + y * 0.9, np.abs(y - 0.05) - 0.05)], 0), TABLE
    yield np.maximum(q - 0.64 - 0.03 * np.sin(np.arctan2(b - 2.55, a - 2.35) * 14) * (y < 0.74), np.where(y > 0.765, y - 0.782, np.maximum(0.60 - y, 0.655 - q))) * 0.7, CLOTH
    yield np.min([np.maximum(np.hypot(a - u, b - v) - 0.20 - 0.4 * (y - 0.79), np.abs(y - 0.797) - 0.012) for u, v in ((2.05, 2.85), (2.68, 2.28))] + [np.maximum(np.hypot(a - 2.62, b - 2.80) - 0.055 - 0.1 * (y - 0.8), np.abs(y - 0.84) - 0.055), np.maximum(np.hypot(a - 2.10, b - 2.38) - 0.055 - 0.1 * (y - 0.8), np.abs(y - 0.84) - 0.055)], 0), PLATE
    yield np.min([np.minimum(np.maximum(np.hypot(a - u, b - v) - 0.095 - 0.015 * np.sin(np.arctan2(b - v, a - u) * 5), np.abs(y - 0.813) - 0.010), ball(a - u, y - 0.82, b - v, 0.040, 0.030, 0.040)) for u, v in ((2.00, 2.90), (2.64, 2.33))], 0), EGG
    yield np.min([block(*(lambda p_, q_: (p_, y, q_))(*spin(a - u, b - v, w)), -0.065, 0.065, 0.81, 0.84, -0.055, 0.055, 0.02) for u, v, w in ((2.14, 2.78, 20), (2.76, 2.20, 50), (2.13, 2.80, 60))], 0), TOAST
    yield np.min([post(a, y, b, 2.40, 2.55, 0.05, 0.78, 0.96), np.maximum(np.hypot(a - 2.40, b - 2.55) - 0.10, np.abs(y - 0.79) - 0.008)], 0), JUICE
    c = None
    for u, v in ((1.62, 3.12), (3.12, 2.05), (2.90, 3.30)):
        r = np.hypot(a - u, b - v)
        e = np.min([np.maximum(r - 0.225, np.abs(y - 0.47) - 0.045), np.maximum(np.abs(r - 0.17) - 0.016, np.abs(y - 0.18) - 0.016), legs(a, y, b, u - 0.135, u + 0.135, 0.45, v - 0.135, v + 0.135, 0.024)], 0)
        c = e if c is None else np.minimum(c, e)
    yield c, STOOL
    # fruit and bread on the right
    yield np.minimum(np.maximum(np.maximum(ball(a - 3.35, y - 1.06, b - 0.33, 0.22, 0.13, 0.20), y - 1.05), -ball(a - 3.35, y - 1.07, b - 0.33, 0.19, 0.11, 0.17)), 9), PLATE
    yield np.min([ball(a - 3.35 - u, y - 1.07 - h, b - 0.33 - v, 0.075) for u, v, h in ((-0.08, 0.02, 0), (0.08, 0.03, 0), (0.0, -0.06, 0.02), (0.0, 0.05, 0.07))], 0), FRUIT
    yield ball(a - 3.72, y - 1.0, b - 0.36, 0.10, 0.075, 0.20), TOAST
    # an awning over the window, a plant, the mouse hole in the front of the cupboards
    aw = 1.0 - (y - 1.98) / 0.42
    yield np.maximum(np.maximum(np.abs(b - 0.24 * aw) - 0.02, np.abs(y - 2.19 + 0.02 * np.sin(a * 40) * (y < 2.02)) - 0.21), np.abs(a - 1.37) - 0.44) * 0.8 + 9 * (np.abs(a - 1.37) > 0.6), CURT
    yield np.maximum(np.where(y > 0.20, np.hypot(b - 3.05, y - 0.20) - 0.14, np.maximum(np.abs(b - 3.05) - 0.14, -y)), np.abs(a - 0.62) - 0.012), HOLE
    if s.get("mouse"):
        g = 0.62 + 0.11 * s["mouse"]
        yield np.min([ball(a - g, y - 0.12, b - 3.05, 0.105, 0.085, 0.080), ball(a - g + 0.03, y - 0.205, np.abs(b - 3.05) - 0.065, 0.018, 0.050, 0.045), ball(a - g + 0.12, y - 0.08, b - 3.05, 0.10, 0.08, 0.08)], 0), MOUSE
    yield np.maximum(np.maximum(np.abs(a - 2.35) / 1.15, np.abs(b - 2.62) / 1.05) - 0.98, np.abs(y - 0.012) - 0.015), RUGM


def paint(a, y, b, n, m, base, emit, s, x, z):
    f = m == FLOOR
    base[f] = tiles("#F4E8D0", "#A8D0C0", a[f], b[f], 0.40)
    w = (m == LEFT) | (m == RIGHT)
    u = np.where(m == LEFT, b, a)
    r = np.floor(y / 0.15)
    j = (np.modf(np.abs(y / 0.15))[0] < 0.09) | (np.modf(np.abs(u / 0.30 + 0.5 * (r % 2)))[0] < 0.05)
    c = np.where((y < 1.42)[:, None], np.where(j[:, None], rgb("#C8DCD4"), rgb("#F4F8F0") * (0.93 + 0.08 * chance(np.floor(u / 0.30 + 0.5 * (r % 2)), r))[:, None]), rgb("#8AC8B4"))
    base[w] = c[w]
    k = m == CAB
    v = np.where(a < 1, b, a)
    t = np.modf(np.abs((v - 1.10) / 0.49 + 10))[0]
    yy = (y - 0.08) / 0.80
    gap = (np.abs(t - 0.5) > 0.47) | (np.abs(yy - 0.72) < 0.012)
    pan = (np.abs(t - 0.5) < 0.36) & (yy > 0.10) & (yy < 0.62)
    fr = (np.abs(t - 0.5) < 0.36) & (yy > 0.10) & (yy < 0.62) & ~((np.abs(t - 0.5) < 0.32) & (yy > 0.13) & (yy < 0.59))
    kn = (np.hypot((t - 0.5) * 0.49, (yy - 0.86) * 0.80) < 0.028)
    c = np.where(gap[:, None], rgb("#A8584A"), np.where(fr[:, None], rgb("#C87060"), rgb("#E89080")))
    base[k] = np.where(kn[:, None], rgb("#F8E8B0"), c)[k]
    k = m == TOP_
    base[k] = wood("#D8A468", "#B07A44", a[k] * 0.6, b[k] + a[k], 0.0, 12)
    k = m == FRIDGE
    base[k & (np.abs(y - 1.22) < 0.012)] = rgb("#3A8A98")
    mag = k & (np.abs(n[:, 2]) > 0.6) & (np.abs(a - 0.42) < 0.13) & (np.abs(y - 1.48) < 0.12)
    base[mag] = np.where((np.hypot(a - 0.42, y - 1.48) < 0.06)[mag][:, None], rgb("#F0B030"), rgb("#FFF8E8"))
    base[k & (np.abs(n[:, 2]) > 0.6) & (np.hypot(a - 0.62, y - 1.02) < 0.035)] = rgb("#E05050")
    k = m == OVEN
    emit[k] = (mix(rgb("#4A2018"), rgb("#FF9A40"), np.clip(1 - (y - 0.24) / 0.38, 0, 1)) * 0.8)[k]
    k = m == SOUP
    base[k] = np.where((rough(a * 14, b * 14, 0.0, 2) > 0.58)[:, None], rgb("#F8D060"), rgb("#D8602A"))[k]
    k = m == EGG
    yo = np.min([np.hypot(a - u, b - v_) for u, v_ in ((2.52, 0.34), (2.00, 2.90), (2.64, 2.33))], 0) < 0.042
    base[k] = np.where(yo[:, None], rgb("#FFB820"), rgb("#FFFCF4"))[k]
    k = m == JAR
    i = np.floor((b - 1.29) / 0.265)
    col = np.stack([rgb(c) for c in ("#F0B850", "#E06A5A", "#6AAAC8", "#F4ECD8", "#8AB860")])[(i.astype(int) * 2) % 5]
    col = np.where((y < 1.80)[:, None], np.where((y > 1.3)[:, None], np.stack([rgb("#F8F4EC"), rgb("#6AAAC8"), rgb("#F8D070")])[np.clip(np.floor((b - 1.30) / 0.19), 0, 2).astype(int)], rgb("#F8F4EC")), col)
    li = (y > 1.95) & (np.modf(np.abs(y * 7))[0] < 0.2)
    base[k] = np.where(li[:, None], col * 0.7, col)[k]
    k = m == CURT
    st = np.modf(np.abs(a / 0.18))[0] < 0.5
    base[k] = np.where(st[:, None], rgb("#E8584E"), rgb("#FFF8EC"))[k]
    k = m == CLOTH
    A = (np.modf(np.abs(a * 6))[0] < 0.5).astype(int) + (np.modf(np.abs(b * 6))[0] < 0.5)
    base[k] = np.stack([rgb("#FFF8EC"), rgb("#F0A8A0"), rgb("#E0685E")])[A][k]
    k = m == FRUIT
    base[k] = np.where((a > 3.40)[:, None], rgb("#F0A030"), np.where((y > 1.13)[:, None], rgb("#A8D040"), rgb("#E04A40")))[k]
    k = m == TOAST
    base[k] = np.where(((y > 0.835) & (a < 3))[:, None], rgb("#F0C878"), rgb("#B87838") * (0.85 + 0.3 * (np.modf(np.abs(b * 14))[0] < 0.5))[:, None])[k]
    k = m == MOUSE
    if k.any():
        g = 0.62 + 0.11 * s["mouse"]
        c = np.broadcast_to(rgb("#A89890"), (len(x), 3)).copy()
        c[(y > 0.17) & (a > g - 0.03)] = rgb("#F0B0A8")
        c[(np.hypot(np.abs(b - 3.05) - 0.036, y - 0.145) < 0.016) & (a > g + 0.05)] = rgb("#181014")
        c[(np.hypot(b - 3.05, y - 0.11) < 0.016) & (a > g + 0.08)] = rgb("#F08088")
        base[k] = c[k]
    k = m == RUGM
    e = np.maximum(np.abs(a - 2.35) / 1.15, np.abs(b - 2.62) / 1.05)
    base[k] = (np.where((np.abs(e - 0.86) < 0.045)[:, None], rgb("#F8F0DC"), rgb("#4A9AA8")) * (0.88 + 0.16 * chance(np.floor(a * 26), np.floor(b * 26)))[:, None])[k]
    k = m == JUICE
    base[k] = np.where((y > 0.79)[:, None], rgb("#FFB030"), rgb("#FFF8EC"))[k]
    return dict(metal=np.where((m == STEEL) | (m == HOOD), 0.3, 0))


def view(u, v, side):
    c = mix(rgb("#D8F0F8") if DAY else rgb("#3A4488"), rgb("#78C0F0") if DAY else rgb("#101848"), v)
    if DAY:
        c = np.where((rough(u * 4 + 2, v * 5, 0.0, 3) > 0.60)[:, None], rgb("#FFFFFF"), c)
    else:
        c = np.where((chance(np.floor(u * 14), np.floor(v * 14)) < 0.06)[:, None], rgb("#FFFFFF"), c)
    for h, k, col in ((0.44, 4.0, "#8AC070" if DAY else "#24386A"), (0.28, 7.0, "#58A050" if DAY else "#1A2C50")):
        c = np.where((v < h + 0.09 * np.sin(u * k + k))[:, None], rgb(col) * (0.85 + 0.3 * rough(u * 9, v * 9, k, 2))[:, None], c)
    ho = (np.abs(u - 0.70) < 0.10) & (np.abs(v - 0.40) < 0.09)
    rf = (v > 0.49) & (v < 0.60) & (np.abs(u - 0.70) < 0.60 - v + 0.02)
    c = np.where(ho[:, None], rgb("#FFF0D8") if DAY else rgb("#FFC860"), np.where(rf[:, None], rgb("#D86048") if DAY else rgb("#4A2A50"), c))
    return c


COL = {FLOOR: "#E0D8C0", LEFT: "#8AC8B4", RIGHT: "#8AC8B4", EDGE: "#F8F4E8", FRAME: ("#FFFFFF", 0.1), TRIM: "#F8F4E8", VIEW: "#000000", SINK: ("#D8E0E8", 0.4), STEEL: ("#C8D0DC", 0.5), FRIDGE: ("#5AB0C0", 0.35), HANDLE: ("#F0F0F0", 0.4), STOVE: ("#F8F4EC", 0.3), OVEN: ("#2A2024", 0.5),
       POT_: ("#D83E38", 0.45), LIDM: ("#D83E38", 0.45), SHELFM: "#C8925A", TABLE: ("#F8F0E0", 0.2), STOOL: ("#5AA0C8", 0.2), PLATE: ("#FFFFFF", 0.4), HOLE: "#2A1818", HOOD: ("#E8ECF0", 0.35), JUICE: ("#FFB030", 0.6), FRUIT: ("#E04A40", 0.4), JAR: ("#F0E0C0", 0.35)}
NL = [((2.3, 0.45, 1.05), "#FF9A50", 0.45)] + ([] if DAY else [((2.35, 2.2, 2.4), "#FFD090", 1.9), ((2.3, 1.7, 0.55), "#FFD8A0", 0.8), ((0.6, 1.8, 2.4), "#FFD090", 0.9)])
room = Room(things, paint, COL, LIGHT, SKY_, [("r", 1.37, 1.62, 0.36, 0.42)], view, NL)
CH = room.also(dict(lid=1), dict(mouse=0.45), dict(mouse=1.0))
sheet = Sheet([(room.pic, room.mask)] + CH, 90)
C, AT = room.shot.cell, room.shot.at
layers = room.shade("#D8B890" if DAY else "#0A0A26") + room.layers(sheet)
layers += room.show(sheet, CH[0], 1.5, (0, 0), (0.35, 1), (0.5, 0), (0.65, 1), (0.75, 0), (1, 0))
layers += room.show(sheet, CH[1], 12, (0, 0), (0.30, 1), (0.36, 0), (0.60, 1), (0.64, 0), (1, 0))
layers += room.show(sheet, CH[2], 12, (0, 0), (0.36, 1), (0.60, 0), (1, 0))
kit.OWN.add("#FFFFFF")
x_, y_ = room.spot(2.10, 1.28, 0.33)
for i in range(6):
    t = i / 6
    layers.append(pixels([".xx.", "xxxx", "xxxx", ".xx."], {"x": "#FFFFFF"}, C, 0.6, AT, (x_ + 4, y_), moves=[move("y", 6, 0, -46, phase=t), move("x", 6, 0, 6, -5, 4, phase=t), move("scale", 6, 0.4, 1.7, phase=t), move("alpha", 6, (0, 0), (0.2, 0.6), (1, 0), phase=t)]))
if not DAY:
    x_, y_ = room.spot(2.35, 2.0, 2.4)
    layers += halo(AT, [(x_, y_ + 40, 110)], "#FFD090", 0.16, every=12, depth=0.62, levels=4, alpha=(0.9, 1, 0.9))
layers += rise(AT, (0, 90), C, 10, 330, 330, ("#FFFFFF", "#FFE0B0") if DAY else ("#FFD890", "#A8B0F0"), every=12, seed=5, size=(0.8, 1.2), most=0.6)
GR = ["#F0B898", "#F4CCA8", "#F8DCC0"] if DAY else ["#12143A", "#242858", "#403A70"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.45, 1], L, still=6.6)
