"""Writes live.json: A noodle stand on a rainy evening: the cook lifts noodles from the pot, bowls steam under the lanterns and the wet ground shines. Run it after changing anything here, then tools/build.py."""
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
from rooms import *
from rooms import changed, showing
from world import Tree, together_trees, leaf_colors, smoke
L = 24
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

from people import Person, ROBE, SASH, HAIR, SKIN, HAT
from people import dress as clothe
SKY_ = fade([(0, "#B8B0D0"), (0.4, "#8A94B8"), (1, "#5A6A90")]) if DAY else fade([(0, "#4A2E68"), (0.4, "#241E50"), (1, "#0C0E2A")])
AT = (0.5, 0.735)
shot = Shot(AT, (0, 1.9, 13), 0, 41, 150, 118, wide=440)
C = shot.cell
GRND, FRAME, ROOFM, CLOTH, COUNTER, PLANK, SHELF, BOWL, SOUP, LANT, CAP, POT, BOTTLE, STOOL, CUSH, TOP_, WHEEL, UMB, BOXM = range(20, 39)
COOK = Person((0.15, 0.28, -0.45), 0, 1.02, robe="#F4F0F4", sash="#3A5AA0", hair="#2A1E24", skin="#E8B48C", hat="band", hands=((-0.52, 1.02, 0.42), (0.24, 0.84, 0.44)))
COOK.c[HAT] = "#D83A48"
GUEST = Person((-1.05, 0.10, 1.55), 180, 0.98, robe="#E8A038", sash="#7A4A28", hair="#3A2620", skin="#C88A62", hands=((-0.20, 0.98, 0.40), (0.22, 0.98, 0.42)), sit=True)
FOLK = [COOK, GUEST]
BOWLS = [(-1.05, 1.02), (0.62, 1.00), (1.45, 1.05)]


def noren(x, i):
    return 0.05 * np.sin(x * 7 + i)


def parts(x, y, z):
    yield y + 0.05 * rough(x * 0.9, z * 1.3, 0.0, 2) - 0.0235, GRND
    # posts, beams, floor and the front of the stand
    ax = np.abs(x)
    f = np.min([box(ax - 2.05, y - 1.45, z - 0.95, 0.065, 1.45, 0.065), box(ax - 2.05, y - 1.45, z + 1.25, 0.065, 1.45, 0.065), box(x, y - 2.62, z - 0.95, 2.35, 0.07, 0.07), box(x, y - 2.62, z + 1.25, 2.35, 0.07, 0.07), box(ax - 2.05, y - 2.62, z + 0.15, 0.06, 0.07, 1.3)], 0)
    yield f, FRAME
    yield np.min([box(x, y - 0.58, z - 0.78, 2.0, 0.48, 0.05), box(x, y - 0.55, z + 1.20, 2.0, 0.55, 0.04), box(x, y - 1.75, z + 1.28, 2.0, 0.90, 0.03), box(ax - 2.02, y - 0.55, z + 0.2, 0.035, 0.55, 1.0), box(x, y - 0.20, z + 0.2, 2.0, 0.08, 1.0)], 0), PLANK
    yield np.minimum(box(x, y - 1.10, z - 0.98, 2.22, 0.045, 0.30, 0.02), 9), COUNTER
    # the roof, with a row of ribs
    ro = np.abs(y - 3.02 + 0.20 * np.abs(z + 0.15) + 0.05 * np.clip(np.abs(z + 0.15) - 1.2, 0, 1)) - 0.045 - 0.03 * (np.abs(np.modf(np.abs(x * 3.4) + 0.5)[0] - 0.5) < 0.13)
    yield np.maximum(np.maximum(ro, np.abs(z + 0.15) - 1.75), ax - 2.55) * 0.8, ROOFM
    # short curtains with a bowl on each
    k = np.clip(np.round(x / 0.66), -2, 2)
    X = x - k * 0.66
    yield np.maximum(np.maximum(np.abs(z - 1.03 - 0.03 * np.sin(X * 9 + k) * np.clip((2.56 - y) * 2, 0, 1)) - 0.018, np.abs(X) - 0.315), np.abs(y - 2.34) - 0.24) * 0.8, CLOTH
    # shelves with bowls and bottles behind the cook
    yield np.minimum(box(x, y - 1.62, z + 1.12, 1.85, 0.025, 0.13), box(x, y - 2.06, z + 1.12, 1.85, 0.025, 0.13)), SHELF
    k = np.clip(np.round(x / 0.22), -8, 8)
    r = np.hypot(x - k * 0.22, z + 1.10)
    h = 0.13 + 0.05 * chance(k, 3.0)
    bo = np.minimum(np.maximum(r - 0.065, np.abs(y - 1.645 - h) - h), np.maximum(r - 0.028, np.abs(y - 1.70 - 2 * h) - 0.055))
    yield np.where(np.abs(k) > 0, bo, 9.0) * 0.9, BOTTLE
    k = np.clip(np.round(x / 0.36), -4, 4)
    r = np.hypot(x - k * 0.36, z + 1.10)
    st = np.maximum(r - 0.075 - 0.07 * np.clip(np.modf(np.abs((y - 2.085) / 0.075))[0], 0, 1), np.abs(y - 2.20) - 0.112)
    b = [np.maximum(np.maximum(np.hypot(x - u, z - w) - np.interp(y, [1.14, 1.19, 1.33], [0.075, 0.12, 0.185]), np.abs(y - 1.235) - 0.095), -np.maximum(np.hypot(x - u, z - w) - 0.165, 1.24 - y)) for u, w in BOWLS]
    yield np.min([st, *b], 0) * 0.85, BOWL
    yield np.min([np.maximum(np.hypot(x - u, z - w) - 0.165, np.abs(y - 1.275) - 0.012) for u, w in BOWLS], 0), SOUP
    yield np.min([v for u, w in BOWLS for v in (ball(x - u + 0.07, y - 1.295, z - w - 0.03, 0.055, 0.03, 0.045), np.maximum(np.hypot(x - u - 0.07, z - w - 0.04) - 0.05, np.abs(y - 1.295) - 0.012), box(x - u, y - 1.33, z - w + 0.12, 0.05, 0.075, 0.012), stick(x, y, z, (u + 0.02, 1.30, w - 0.05), (u + 0.30, 1.46, w + 0.10), 0.010))], 0), TOP_
    # the big pot and a small one, on the stove inside
    q = np.hypot(x + 0.62, z - 0.18)
    s = np.hypot(x - 0.98, z - 0.10)
    yield np.min([np.maximum(np.maximum(q - 0.30, np.abs(y - 1.24) - 0.20), -np.maximum(q - 0.27, 1.10 - y)), np.maximum(np.abs(np.hypot(np.abs(x + 0.62) - 0.33, y - 1.32) - 0.05) - 0.014, np.abs(z - 0.18) - 0.03), np.maximum(s - 0.21, np.abs(y - 1.20) - 0.16), ball(x - 0.98, y - 1.37, z - 0.10, 0.20, 0.05, 0.20)], 0), POT
    # paper lanterns at both ends of the roof
    X = ax - 2.28
    r = np.hypot(X, z - 1.32)
    yield (np.sqrt((r / 0.27) ** 2 + ((y - 2.16) / 0.36) ** 2) - 1) * 0.24 + 0.010 * np.cos(y * 62), LANT
    yield np.min([np.maximum(r - 0.13, np.abs(np.abs(y - 2.16) - 0.35) - 0.03), np.maximum(r - 0.012, np.abs(y - 2.64) - 0.14), np.maximum(r - 0.03, np.abs(y - 1.72) - 0.08)], 0), CAP
    # stools
    for u in (-1.05, 0.10, 1.25):
        r = np.hypot(x - u, z - 1.60)
        yield np.maximum(r - 0.235, np.abs(y - 0.50) - 0.055) - 0.012, CUSH
        a = np.hypot(np.abs(x - u) - 0.15 - 0.06 * (0.5 - y), np.abs(z - 1.60) - 0.15 - 0.06 * (0.5 - y))
        yield np.maximum(a - 0.026, np.abs(y - 0.24) - 0.24), STOOL
    # a wheel, a closed umbrella and a box of leeks
    r = np.hypot(x - 1.55, y - 0.36)
    a = np.arctan2(y - 0.36, x - 1.55)
    yield np.maximum(np.minimum(np.abs(r - 0.33) - 0.035, np.maximum(np.minimum(np.abs(np.sin(a * 4)) * r * 0.25 - 0.018, r - 0.07), r - 0.33)), np.abs(z - 0.89) - 0.035) * 0.8, WHEEL
    yield np.minimum(stick(x, y, z, (-2.42, 0.10, 1.25), (-2.22, 1.15, 1.02), 0.035, 0.085), stick(x, y, z, (-2.22, 1.15, 1.02), (-2.18, 1.36, 0.98), 0.018)), UMB
    yield np.minimum(box(x - 2.62, y - 0.17, z - 1.0, 0.27, 0.17, 0.20) + 0.012 * np.cos(y * 50), 9), BOXM
    for v, k in COOK.parts(x, y, z):
        yield v, k
    for v, k in GUEST.parts(x, y, z):
        yield v, k


def surface(p, n, m):
    x, y, z = p.T
    cols = {GRND: "#4A4A68", FRAME: "#8A4E30", ROOFM: "#C03A3E", CLOTH: "#2E4E98", COUNTER: "#D89858", PLANK: "#A8623A", SHELF: "#8A5030", BOWL: "#F4F0EC", SOUP: "#E8A048", LANT: "#F05A3A", CAP: "#2A1E24", POT: "#B8C0CC", BOTTLE: "#5A9A70", STOOL: "#6A4030", CUSH: "#D84A50", TOP_: "#FFF0D0", WHEEL: "#7A4A30", UMB: "#48A0A8", BOXM: "#C09060"}
    base = np.zeros(p.shape, F)
    emit = np.zeros_like(base)
    for k, c in cols.items():
        base[m == k] = rgb(c)
    clothe(FOLK, p, m, base)
    t = m == GRND
    u, w = x / 0.62, z / 0.40
    i = np.floor(w)
    e = (np.modf(np.abs(u + 0.5 * (i % 2)) + 50)[0] < 0.05) | (np.modf(np.abs(w) + 50)[0] < 0.09)
    base[t] = (np.where(e[:, None], rgb("#2A2A40"), mix(rgb("#4E5070"), rgb("#74749A"), chance(np.floor(u + 0.5 * (i % 2)), i))))[t]
    t = (m == PLANK) | (m == FRAME) | (m == COUNTER)
    base[t] = base[t] * (0.74 + 0.42 * rough(x * 2.2, y * 11, z * 2.2, 3)[t])[:, None]
    pl = (m == PLANK) & (np.modf(np.abs(x / 0.25) + 50)[0] < 0.07)
    base[pl] *= 0.5
    t = m == ROOFM
    base[t] = base[t] * (0.72 + 0.4 * rough(x * 5, z * 2, y, 2)[t])[:, None]
    t = m == CLOTH
    k = np.clip(np.round(x / 0.66), -2, 2)
    X, Y = x - k * 0.66, y - 2.33
    bw = (Y < 0.02) & (np.hypot(X, Y * 1.1 - 0.02) < 0.125)
    st = (np.abs(np.abs(X) - 0.045) < 0.016) & (Y > 0.045) & (Y < 0.14)
    ed = (np.abs(y - 2.13) < 0.014)
    c = np.where((bw | st | ed)[:, None], rgb("#FFF4E4"), np.where((k % 2 == 0)[:, None], rgb("#2E4E98"), rgb("#C83A44")))
    base[t] = c[t]
    if not DAY:
        emit[t] = c[t] * 0.42
    t = m == BOWL
    st = (np.abs(y - 1.29) < 0.018) | ((np.modf(np.abs(y / 0.075))[0] < 0.3) & (y > 2.0))
    base[t & st] = rgb("#D04048")
    t = m == SOUP
    nd = np.abs(np.sin(x * 60 + 3 * np.sin(z * 40))) < 0.42
    base[t] = np.where(nd[:, None], rgb("#FFE6A0"), rgb("#D88838"))[t]
    t = m == TOP_
    for u, w in BOWLS:
        base[t & (np.hypot(x - u + 0.07, z - w - 0.03) < 0.030)] = rgb("#FF9A30")
        base[t & (np.hypot(x - u - 0.07, z - w - 0.04) < 0.022)] = rgb("#F080A0")
        base[t & (np.abs(z - w + 0.12) < 0.03) & (np.abs(x - u) < 0.07)] = rgb("#1E3A34")
        base[t & (y > 1.335) & (x > u + 0.07)] = rgb("#A84838")
    t = m == LANT
    g = 0.5 + 0.5 * np.clip(1 - np.abs(y - 2.12) / 0.34, 0, 1)
    dot_ = (np.hypot(np.abs(x) - 2.28, y - 2.16) < 0.13) & (z > 1.35)
    c = np.where(dot_[:, None], rgb("#FFF2C0"), mix(rgb("#E8482E"), rgb("#FFA050"), g))
    base[t] = c[t]
    emit[t] = c[t] * (0.25 if DAY else 1.0)
    t = m == BOTTLE
    k = np.clip(np.round(x / 0.22), -8, 8)
    base[t] = np.stack([rgb(c) for c in ("#5AA070", "#C8503A", "#E8B848", "#6A7AC0", "#B87848")])[(k[t] * 7 % 5).astype(int)]
    la = t & (np.abs(y - 1.76) < 0.045)
    base[la] = rgb("#FFF0DC")
    t = m == BOXM
    base[t & (np.modf(np.abs(y * 9))[0] < 0.22)] *= 0.45
    t = m == UMB
    base[t & (np.modf(np.abs(np.arctan2(z - 1.1, x + 2.3) * 3) + 9)[0] < 0.25)] *= 0.7
    return dict(base=base, emit=emit, gloss=np.where((m == POT) | (m == BOTTLE) | (m == BOWL), 0.55, np.where(m == GRND, 0.25, 0.05)), thin=np.where((m == CLOTH) | (m == LANT), 0.5, 0))


def far_back(o, d):
    """Houses behind, with a few windows."""
    x, y, ok = far_away(d)
    out = []
    for k, (w, h, a) in enumerate(((7.0, 9.0, 8.0), (9.5, 3.5, 6.0))):
        i = np.floor((x + 3 * k) / w)
        e = h + a * chance(i, 5.0 + k)
        u, v = np.modf(np.abs((x + 3 * k) / w * 4) + 400)[0], np.modf(np.abs(y / 2.4) + 40)[0]
        lit = (np.abs(u - 0.5) < 0.22) & (np.abs(v - 0.5) < 0.28) & (chance(np.floor((x + 3 * k) / w * 4), np.floor(y / 2.4), k) < (0.12 if DAY else 0.24)) & (y < e - 1.5)
        c = mix(rgb(("#7480A8", "#66709A")[k] if DAY else ("#241E52", "#1A1640")[k]), rgb(("#8A94B8", "#7A84AC")[k] if DAY else ("#2E2862", "#241E50")[k]), chance(i, 9.0))
        out.append((far(np.where(lit[:, None], rgb("#F0D8A0" if DAY else "#D09058"), c)), ok & (y < e)))
    return layer(out)


LIGHT = dict(sun=(-0.35, 0.75, 0.55), warm="#D8DCF0" if DAY else "#7078D0", bright=0.62 if DAY else 0.26, cool="#A8B0D8" if DAY else "#4A4898", dim=0.82 if DAY else 0.62)
LAMPS = [((0.0, 2.35, 0.25), "#FFC078", 1.6 if DAY else 3.0), ((-2.2, 2.1, 1.9), "#FF8A50", 0.5 if DAY else 1.6), ((2.2, 2.1, 1.9), "#FF8A50", 0.5 if DAY else 1.6)]
SC = Scene(parts, surface, [((-9.0, -0.05, -6), (9.0, 0.06, 10.4)), ((-2.95, 0, -1.95), (2.95, 3.16, 2.2))], SKY_, lamps=LAMPS, water=0.0, ripple=0.5, deep="#5A6488" if DAY else "#2E2A5C", **LIGHT)
pic, cover, wet = shot.take(SC, far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
kit.OWN.update(sheet.ink.values())
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if not DAY:
    for s in (-1, 1):
        a, b = shot.spot(s * 2.28, 2.16, 1.4)
        layers += halo(AT, [(round(a, 1), round(b, 1), 72)], "#FF8A50", 0.40, (0.85, 1, 0.9, 1, 0.85), 4 if s > 0 else 6, 0.32, levels=4)
# steam over the bowls and the pot
sc = "#FFF4E4" if DAY else "#F8D8B8"
kit.OWN.add(sc)
def wisp(place, n, high, every, size, seed):
    out = []
    a, b = shot.spot(*place)
    for i in range(n):
        rows = []
        for j in range(20):
            u = 5 + 2.8 * math.sin(j * 0.42 + seed + i * 1.7)
            w = 2.0 * math.sin(math.pi * (j + 0.7) / 20.5)
            rows.append("".join("x" if abs(k - u) < w * (0.75 + 0.5 * (BAYER[j % 4][k % 4] + 0.5)) else "." for k in range(12)))
        ph = round((i * 0.618 + seed) % 1, 3)
        out.append(pixels(rows, {"x": sc}, C * size, 0.5, AT, (round(a + (i - n / 2 + 0.5) * 9, 1), round(b, 1)), (0.5, 1), moves=[move("y", every, 0, -high, phase=ph, ease="line"), move("x", every / 2, -3, 3, -3, phase=i * 0.4 % 1), move("scale", every, 0.7, 1.4, phase=ph, ease="line"), move("alpha", every, (0, 0), (0.25, 0.5), (0.6, 0.25), (1, 0), phase=ph)]))
    return out
for i, (u, w) in enumerate(BOWLS):
    layers += wisp((u, 1.32, w), 2, 34, 4, 0.8, 0.2 + i * 0.27)
layers += wisp((-0.62, 1.45, 0.18), 3, 46, 6, 1.0, 0.1)
# rings on the wet ground, and the rain; none of it bright over the clock
RG = ["....xxxxxx....", ".xxx......xxx.", "x............x", ".xxx......xxx.", "....xxxxxx...."]
rc, rn = ("#E8F0FF", "#D8E0F8") if DAY else ("#A8A8E8", "#8A98D8")
kit.OWN.update([rc, rn])
r_ = np.random.RandomState(5)
for i in range(12):
    w = 2.3 + 4.4 * r_.rand()
    k = 13 / (13 - w)
    a, b = shot.spot((r_.rand() * 2 - 1) * 3.4 / k * 1.3, 0, w)
    ph = round(r_.rand(), 2)
    T_ = (1.5, 2, 3)[i % 3]
    layers.append(pixels(RG, {"x": rc}, round(C * 0.6 * k, 2), 0.48, AT, (round(a, 1), round(b, 1)), moves=[move("scale", T_, (0, 0.2), (0.5, 1.2), (1, 1.2), phase=ph, ease="line"), move("alpha", T_, (0, 0), (0.02, 0.6), (0.5, 0), (1, 0), phase=ph)]))
for i in range(3):
    f_ = (0.705, 0.99, 1.395)[i]
    w, h, c_ = 80, 120, C * f_
    items = [(rect(0, 0, round(c_, 2), round((7, 11, 15)[i] * c_, 1)), round(int(r_.randint(0, w)) * c_, 1), round(int(r_.randint(0, h)) * c_, 1)) for _ in range((7, 5, 3)[i])]
    l = stream(items, round(h * c_, 3), (1.5, 1.2, 1.0)[i], rn, (0.05, 0.6, 0.65)[i], AT, (0, -660), high=1000, tile=round(w * c_, 3), alpha=(0.22, 0.24, 0.28)[i])
    layers.insert(0, l) if i == 0 else layers.append(l)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#5E6C94", "#7A84B0", "#9A9CC0", "#B8B0D0"] if DAY else ["#0A0C26", "#16143A", "#2C2054", "#4A2E68"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low, 0.05)]), GR, [0, 0.30, 0.48, 0.62], L, still=3.0)
