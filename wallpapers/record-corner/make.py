"""Writes live.json: A room for listening: a record turns, two loud speakers hum and a dog with headphones nods along. Run it after changing anything here, then tools/build.py."""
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

SOFA, CUSH, SPEAK, CONE, RING_, CABM, SLEEVE, DECK, VINYL, ARMM, DOG, NOSE, PHONES, PLANT, POTM, POSTER, RUGM, STOOLM, BOWL, LAMPM, POLE, AMP, PAWS = range(10, 33)


def dog(a, y, b, s):
    """Sits on the sofa, seen from the front: white with one brown ear, big headphones."""
    k = s.get("nod", 0)
    A, B = spin(a - 0.62, b - 2.45, -50)                          # B points towards us
    Y = y - 0.56
    body = np.maximum(ball(A, Y - 0.20, B + 0.02, 0.185, 0.27, 0.19), -Y - 0.02)
    legs_ = np.min([stick(np.abs(A), Y, B, (0.085, 0.26, 0.10), (0.095, 0.02, 0.20), 0.055), ball(np.abs(A) - 0.095, Y - 0.03, B - 0.24, 0.060, 0.045, 0.08), ball(np.abs(A) - 0.17, Y - 0.08, B - 0.05, 0.10, 0.10, 0.15)], 0)
    hy, hb = 0.60 - 0.045 * k, 0.07 + 0.03 * k
    h = melt(ball(A, Y - hy, B - hb, 0.185, 0.165, 0.165), ball(A, Y - hy + 0.05, B - hb - 0.15, 0.095, 0.075, 0.10), 0.05)
    d = melt(np.minimum(body, legs_), h, 0.05)
    ears = ball(np.abs(A) - 0.185, Y - hy + 0.02, B - hb + 0.02, 0.045, 0.14, 0.085)
    yield np.minimum(d, ears), DOG
    yield ball(A, Y - hy + 0.015, B - hb - 0.245, 0.036, 0.028, 0.024), NOSE
    yield np.minimum(np.maximum(np.abs(np.hypot(A, Y - hy - 0.01) - 0.205) - 0.020, np.maximum(np.abs(B - hb + 0.01) - 0.030, hy + 0.0 - Y)), np.maximum(np.hypot(Y - hy, B - hb + 0.01) - 0.085, np.abs(np.abs(A) - 0.225) - 0.040)), PHONES


def speaker(a, y, b, u, v, s):
    q = s.get("beat", 0) * 0.025
    yield block(a, y, b, u - 0.27, u + 0.27, 0.04, 1.42, v - 0.24, v + 0.24, 0.03), SPEAK
    f = b - v - 0.24
    c = None
    for h, r in ((0.42, 0.195), (0.86, 0.145), (1.20, 0.075)):
        w = np.hypot(a - u, y - h)
        e = np.maximum(np.maximum(np.abs(w - r) - 0.018, np.abs(f) - 0.022), -9)
        g = np.maximum(w - r, np.abs(f - q * (1 - w / r) - 0.004) - 0.012)
        g = np.minimum(g, ball(a - u, y - h, f - q, r * 0.38, r * 0.38, 0.035))
        c = (e, g) if c is None else (np.minimum(c[0], e), np.minimum(c[1], g))
    yield c[0], RING_
    yield c[1], CONE


def things(a, y, b, x, z, s):
    # the sofa along the wall on the left
    S1 = np.min([block(a, y, b, 0.10, 1.12, 0.12, 0.42, 1.35, 3.45, 0.06), block(a, y, b, 0.05, 0.34, 0.20, 1.05, 1.35, 3.45, 0.10), block(a, y, b, 0.10, 1.15, 0.15, 0.70, 1.18, 1.44, 0.10), block(a, y, b, 0.10, 1.15, 0.15, 0.70, 3.36, 3.62, 0.10)], 0)
    yield S1, SOFA
    yield np.minimum(block(a, y, b, 0.32, 1.14, 0.38, 0.57, 1.46, 2.38, 0.07), block(a, y, b, 0.32, 1.14, 0.38, 0.57, 2.42, 3.34, 0.07)), SOFA
    A, Y = spin(a - 0.44, y - 0.80, -20)
    yield np.minimum(block(A, Y, b, -0.08, 0.08, -0.21, 0.21, 2.92, 3.32, 0.08), block(A, Y, b, -0.08, 0.08, -0.20, 0.20, 1.50, 1.88, 0.08)), CUSH
    yield from dog(a, y, b, s)
    yield legs(a, y, b, 0.18, 1.06, 0.14, 1.28, 3.52, 0.03), POLE
    # the cabinet with the records and the turntable, a speaker on each side
    yield from speaker(a, y, b, 1.06, 0.36, s)
    yield from speaker(a, y, b, 3.40, 0.36, s)
    hollow = np.minimum(block(a, y, b, 1.54, 2.20, 0.20, 0.62, 0.10, 0.80, 0.0), block(a, y, b, 2.26, 2.92, 0.20, 0.62, 0.10, 0.80, 0.0))
    yield np.minimum(np.maximum(block(a, y, b, 1.48, 2.98, 0.14, 0.72, 0.05, 0.62, 0.02), -hollow), legs(a, y, b, 1.56, 2.90, 0.15, 0.12, 0.54, 0.03)), CABM
    i = np.floor((a - 1.54) / 0.036)
    yield np.maximum(np.maximum(np.abs(a - 1.54 - (i + 0.5) * 0.036) - 0.014, np.abs(y - 0.40 + 0.025 * chance(i, 2.0)) - 0.19), np.maximum(np.abs(b - 0.34 + 0.03 * chance(i)) - 0.20, np.maximum(np.maximum(1.55 - a, a - 2.91), np.where(np.abs(a - 2.23) < 0.05, 0.05, -1)))) * 0.8, SLEEVE
    yield block(a, y, b, 1.62, 2.38, 0.72, 0.84, 0.10, 0.60, 0.02), DECK
    yield np.maximum(np.hypot(a - 1.92, b - 0.34) - 0.205, np.abs(y - 0.855) - 0.012), VINYL
    yield np.min([stick(a, y, b, (2.26, 0.90, 0.20), (2.24, 0.90, 0.44), 0.013), stick(a, y, b, (2.24, 0.90, 0.44), (2.03, 0.875, 0.45), 0.013), post(a, y, b, 2.26, 0.20, 0.030, 0.84, 0.92)], 0), ARMM
    yield block(a, y, b, 2.48, 2.92, 0.72, 0.88, 0.12, 0.56, 0.015), AMP
    yield block(a, y, b, 2.58, 2.84, 0.88, 1.14, 0.20, 0.23, 0.0), SLEEVE
    # posters of our own, on both walls
    yield np.min([block(a, y, b, 0.0, 0.025, 1.38, 2.18, 1.75, 2.38, 0.005), block(a, y, b, 0.0, 0.025, 1.52, 2.04, 2.62, 3.04, 0.005), block(a, y, b, 1.62, 2.10, 1.42, 2.02, 0.0, 0.025, 0.005), block(a, y, b, 2.32, 2.80, 1.58, 2.18, 0.0, 0.025, 0.005), block(a, y, b, 3.12, 3.62, 1.72, 2.22, 0.0, 0.025, 0.005)], 0), POSTER
    # a round rug, a bowl for the dog, a plant, a tall lamp
    yield np.maximum(np.hypot(a - 2.30, b - 2.40) - 1.18, np.abs(y - 0.012) - 0.015), RUGM
    q = np.hypot(a - 2.90, b - 3.30)
    yield np.maximum(np.maximum(q - 0.21 + 0.25 * y, np.abs(y - 0.08) - 0.08), -np.maximum(q - 0.15, 0.08 - y)), BOWL
    yield np.maximum(np.hypot(a - 3.66, b - 1.75) - 0.17 - 0.10 * y, np.abs(y - 0.19) - 0.19), POTM
    yield leaves(a, y, b, (3.66, 0.34, 1.75), 13, 0.80, 0.085, 1.15, 1.0, 0.4), PLANT
    L_ = np.hypot(a - 0.30, b - 0.62)
    yield np.minimum(np.maximum(L_ - 0.022, np.abs(y - 0.85) - 0.85), np.maximum(L_ - 0.17, np.abs(y - 0.02) - 0.02)), POLE
    yield np.maximum(np.abs(L_ - np.interp(y, [1.62, 1.98], [0.27, 0.17])) - 0.016, np.abs(y - 1.80) - 0.18) * 0.8, LAMPM
    # sleeves on the floor
    yield np.minimum(block(*(lambda p, q_: (p, y, q_))(*spin(a - 1.55, b - 3.32, 24)), -0.17, 0.17, 0.02, 0.035, -0.17, 0.17, 0.003), block(*(lambda p, q_: (p, y, q_))(*spin(a - 1.85, b - 3.50, -14)), -0.17, 0.17, 0.035, 0.05, -0.17, 0.17, 0.003)), SLEEVE


def paint(a, y, b, n, m, base, emit, s, x, z):
    f = m == FLOOR
    base[f] = boards("#A86840", "#80482C", b[f], a[f], 0.26, 1.7)
    w = (m == LEFT) | (m == RIGHT)
    c = np.broadcast_to(rgb("#F0A850"), base.shape) * (0.95 + 0.08 * rough(np.where(m == LEFT, b, a) * 3, y * 3, 0.0, 3))[:, None]
    for h0, h1, col in ((1.02, 1.12, "#E86A3A"), (1.12, 1.22, "#F8E0B0"), (1.22, 1.32, "#2E8A88")):      # three stripes around the room
        c = np.where(((y > h0) & (y < h1))[:, None], rgb(col), c)
    c = np.where((y < 1.02)[:, None], rgb("#D88A3E"), c)
    base[w] = c[w]
    k = m == SPEAK
    base[k] = wood("#8A5234", "#5E3422", (a + b)[k] * 0.8, y[k], 0.0, 10)
    base[k & (np.abs(n[:, 2]) > 0.7) & (np.abs(np.maximum(np.abs(a - np.where(a < 2, 1.06, 3.40)) - 0.235, np.abs(y - 0.73) - 0.655)) < 0.012)] = rgb("#E0A868")
    k = m == CABM
    base[k] = wood("#C8844C", "#965A34", y[k] + b[k], a[k], 2.0, 10)
    k = m == SLEEVE
    i = np.floor((a - 1.54) / 0.036)
    c = np.stack([rgb(q) for q in ("#E0503E", "#2E7A9A", "#F0C050", "#F4EAD0", "#4A9A68", "#8A5AA8", "#E88A3A", "#3A3A5A")])[(chance(i, 1.0) * 7.99).astype(int)]
    up = y > 0.80
    r = np.hypot(a - 2.71, y - 1.01)
    c = np.where(up[:, None], np.where((r < 0.09)[:, None], rgb("#F8D050"), np.where((np.abs(a - 2.71) + np.abs(y - 1.01) < 0.15)[:, None], rgb("#E0503E"), rgb("#2E5A7A"))), c)
    lo = y < 0.10
    A1, B1 = spin(a - 1.55, b - 3.32, 24)
    A2, B2 = spin(a - 1.85, b - 3.50, -14)
    top = y > 0.0355
    c = np.where((lo & top)[:, None], np.where((np.abs(np.hypot(A2, B2) - 0.09) < 0.035)[:, None], rgb("#F8E8C0"), rgb("#2E8A88")), np.where(lo[:, None], np.where((np.modf(np.abs(A1 * 9 + 9))[0] < 0.5)[:, None], rgb("#F0C050"), rgb("#D8483E")), c))
    base[k] = c[k]
    k = m == VINYL
    r, t = np.hypot(a - 1.92, b - 0.34), np.arctan2(b - 0.34, a - 1.92) + s.get("spin", 0) * math.pi / 4
    gl = np.exp(-(np.sin(t - 0.9 - s.get("spin", 0) * math.pi / 4) / 0.22) ** 2)
    c = rgb("#141018") + rgb("#8A8098") * (0.35 * gl * (0.6 + 0.4 * np.sign(np.sin(r * 260))))[:, None]
    c = np.where((r < 0.078)[:, None], np.where((np.sin(t) > 0)[:, None], rgb("#E0503E"), rgb("#F8D050")), c)
    c = np.where((r < 0.012)[:, None], rgb("#F8F8F8"), c)
    base[k] = c[k]
    k = m == AMP
    fr = np.abs(n[:, 2]) > 0.7
    me = fr & (np.abs(a - 2.60) < 0.075) & (np.abs(y - 0.81) < 0.038)
    kn = fr & (np.min([np.hypot(a - u, y - 0.80) for u in (2.74, 2.84)], 0) < 0.030)
    base[k & kn] = rgb("#F0F0F0")
    emit[k & me] = rgb("#FFE0A0")
    nd = me & (np.abs((a - 2.60) - (0.02 + 0.03 * s.get("beat", 0)) * (y - 0.77) / 0.05) < 0.006)
    emit[k & nd] = rgb("#C83A2A")
    k = m == DOG
    if k.any():
        A, B = spin(a - 0.62, b - 2.45, -50)
        Y = y - 0.56
        q = s.get("nod", 0)
        hy, hb = 0.60 - 0.045 * q, 0.07 + 0.03 * q
        c = rgb("#F8F0E0") * (0.90 + 0.14 * rough(x * 12, y * 12, z * 12, 2))[:, None]
        br = ((A > 0.03) & (np.hypot(A - 0.10, Y - hy - 0.06) < 0.13) & (B > hb - 0.05)) | (np.abs(np.abs(A) - 0.20) < 0.05) & (np.abs(Y - hy) < 0.16) | (np.hypot(A + 0.10, Y - 0.20) < 0.10) & (B < 0.12)
        c = np.where(br[:, None], rgb("#B87840"), c)
        if s.get("shut", 1):                                     # eyes closed: it listens
            e = (np.abs(np.hypot(np.abs(A) - 0.075, Y - hy - 0.045) - 0.030) < 0.010) & (Y < hy + 0.045)
        else:
            e = np.hypot(np.abs(A) - 0.075, Y - hy - 0.03) < 0.026
        mo = (np.abs(np.hypot(np.abs(A) - 0.030, Y - hy + 0.055) - 0.028) < 0.009) & (Y < hy - 0.055)
        c = np.where(((e | mo) & (B > hb + 0.03))[:, None], rgb("#241418"), c)
        co = (np.abs(Y - 0.42) < 0.030) & (np.hypot(A, B) < 0.24)
        c = np.where(co[:, None], rgb("#2E8A88"), c)
        base[k] = c[k]
    k = m == POSTER
    if k.any():
        l = a < 0.05
        U = np.where(l, b, a)
        c = np.broadcast_to(rgb("#F8E8C8"), base.shape).copy()
        def pic_(mid, up, hw, hh, bg, f_):
            q = (np.abs(U - mid) < hw - 0.03) & (np.abs(y - up) < hh - 0.03) & (l == (mid in (2.065, 2.83)))
            u, v = (U - mid) / hw * (-1 if mid in (2.065, 2.83) else 1), (y - up) / hh
            c[q] = f_(u, v, bg)[q]
        def suns(u, v, bg):
            r = np.hypot(u, (v - 0.15) * 1.2)
            o = np.where((r < 0.42)[:, None], rgb("#FFE090"), np.where((np.modf(np.abs(np.arctan2(v - 0.15, u) * 16 / 6.283 + 40))[0] < 0.5)[:, None], rgb("#F08A4A"), rgb("#E0583E")))
            return np.where((v < -0.35 + 0.18 * np.sin(u * 4))[:, None], rgb("#6A3A78"), o)
        def rings(u, v, bg):
            return np.stack([rgb(q) for q in bg])[np.floor(np.hypot(u, v) * 4.2).astype(int) % len(bg)]
        def wave(u, v, bg):
            return np.stack([rgb(q) for q in bg])[np.floor((v + 0.22 * np.sin(u * 4.5)) * 3.5 + 20).astype(int) % len(bg)]
        def note(u, v, bg):
            o = np.broadcast_to(rgb(bg[0]), base.shape)
            q = (np.hypot((u + 0.25) * 1.0, (v + 0.40) * 1.2) < 0.24) | ((np.abs(u + 0.05) < 0.07) & (v > -0.4) & (v < 0.55)) | ((np.abs(v - 0.5 + 0.5 * (u - 0.1)) < 0.13) & (u > -0.1) & (u < 0.45))
            return np.where(q[:, None], rgb(bg[1]), o)
        pic_(2.065, 1.78, 0.315, 0.40, (), suns)
        pic_(2.83, 1.78, 0.21, 0.26, ("#2E8A88", "#F8E8C8", "#E8683A"), rings)
        pic_(1.86, 1.72, 0.24, 0.30, ("#2E5A7A", "#F0C050", "#E0503E", "#F8E8C8"), wave)
        pic_(2.56, 1.88, 0.24, 0.30, ("#E0503E", "#FFF0D0"), note)
        pic_(3.37, 1.97, 0.25, 0.25, ("#F0C050", "#2E5A7A", "#F8E8C8"), rings)
        base[k] = c[k]
    k = m == RUGM
    r = np.hypot(a - 2.30, b - 2.40)
    base[k] = (np.stack([rgb("#F8E8C8"), rgb("#E8683A"), rgb("#2E8A88"), rgb("#F0B848")])[np.floor(r * 4.6).astype(int) % 4] * (0.86 + 0.18 * chance(np.floor(a * 26), np.floor(b * 26)))[:, None])[k]
    k = m == CUSH
    st = np.modf(np.abs(y * 7 + b * 3))[0] < 0.5
    base[k] = np.where((b > 2.4)[:, None], np.where(st[:, None], rgb("#F0B848"), rgb("#F8E8C8")), rgb("#E8683A"))[k]
    k = m == BOWL
    base[k & (y < 0.10) & (np.hypot(a - 2.90, b - 3.30) < 0.16)] = rgb("#9A6238")
    k = m == PLANT
    base[k] *= (0.7 + 0.6 * rough(x[k] * 6, y[k] * 6, z[k] * 6, 2))[:, None]
    k = m == LAMPM
    emit[k] = (rgb("#FFE0A0") * (1.05 - 1.2 * np.abs(y - 1.78))[:, None] * (1.0 if not DAY else 0.85))[k]
    return dict(thin=np.where(m == PLANT, 0.3, 0))


COL = {FLOOR: "#8A5636", LEFT: "#F0A850", RIGHT: "#F0A850", EDGE: "#F8E4BC", FRAME: "#FFFFFF", TRIM: "#8A4A2C", VIEW: "#000000", SOFA: "#2E8A88", CONE: ("#2A2430", 0.15), RING_: ("#D8D0C8", 0.4), DECK: ("#D89458", 0.25), ARMM: ("#F0F0F4", 0.5), NOSE: ("#241418", 0.5),
       PHONES: ("#E0503E", 0.35), PLANT: "#4EA85E", POTM: ("#F4E8D0", 0.15), LAMPM: "#FFE0A0", POLE: ("#4A2E24", 0.2), AMP: ("#C8C0B8", 0.35), BOWL: ("#E0503E", 0.35)}
NL = [((0.55, 1.75, 0.95), "#FFD080", 1.7 if not DAY else 0.7)] + ([] if DAY else [((2.5, 1.3, 1.2), "#FF9A60", 1.0), ((2.6, 0.95, 0.9), "#FFD890", 0.5), ((2.3, 1.6, 3.0), "#FFB070", 1.0)])
room = Room(things, paint, COL, LIGHT, SKY_, [], None, NL)
CH = room.also(dict(spin=1), dict(spin=2), dict(spin=3), dict(beat=1), dict(nod=1), dict(shut=0))
sheet = Sheet([(room.pic, room.mask)] + CH, 90)
C, AT = room.shot.cell, room.shot.at
layers = room.shade("#C88A50" if DAY else "#0C081E") + room.layers(sheet)
layers += room.show(sheet, CH[3], 1, (0, 0), (0.02, 1), (0.22, 0), (0.5, 1), (0.66, 0), (1, 0))
for i in range(3):
    layers += room.show(sheet, CH[i], 1, *([(0, 0), ((i + 1) / 4, 1), ((i + 2) / 4, 0), (1, 0)] if i < 2 else [(0, 0), (0.75, 1), (1, 1)]))
layers += room.show(sheet, CH[4], 1, (0, 0), (0.5, 1), (1, 1))
kit.OWN.update(["#FFF4D8", "#E8683A", "#2E8A88"])
NOTES = [["..aa.", "..a.a", "..a..", "..a..", "aaa..", "aaa.."], ["..aaaaa", "..a...a", "..a...a", "..a...a", "aaa.aaa", "aaa.aaa"]]
for i in range(8):
    u = (1.06, 3.40)[i % 2]
    x_, y_ = room.spot(u, 1.0, 0.65)
    t = (i * 0.618) % 1
    k = -1 if i % 2 == 0 else 1
    layers.append(pixels(NOTES[i % 2], {"a": ("#FFF4D8", "#E8683A", "#2E8A88" if DAY else "#6AD0C8")[i % 3]}, C, 0.6, AT, (x_, y_), moves=[move("x", 6, 0, k * 12, k * 4, k * 20, phase=t), move("y", 6, 0, -30, -62, -96, phase=t), move("turn", 6, -10, 12, -8, 10, phase=t), move("scale", 6, 0.4, 1, 1, 1, phase=t), move("alpha", 6, (0, 0), (0.12, 1), (0.7, 1), (1, 0), phase=t)]))
x_, y_ = room.spot(0.30, 1.78, 0.62)
layers += halo(AT, [(x_, y_, 62)], "#FFD080", 0.18 if DAY else 0.36, every=12, depth=0.62, levels=4, alpha=(0.9, 1, 0.9))
layers += rise(AT, (0, 90), C, 10, 330, 330, ("#FFF4D8", "#FFE0A0") if DAY else ("#FFB070", "#FFE0A0"), every=12, seed=5, size=(0.8, 1.2), most=0.6)
GR = ["#E8B060", "#F0C880", "#F8E0B0"] if DAY else ["#1C1230", "#3A1E40", "#6A3448"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.45, 1], L, still=0.6)
