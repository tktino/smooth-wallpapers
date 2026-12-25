"""Writes live.json: A log cabin in deep snow: colored lights along the roof, a warm window, smoke from the chimney and a snowman who keeps watch. Run it after changing anything here, then tools/build.py."""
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

SKY_ = fade([(0, "#F0D8D8"), (0.4, "#B0C4E8"), (1, "#6A90D0")]) if DAY else fade([(0, "#5A68B8"), (0.4, "#2A3888"), (1, "#0E1848")])
AT = (0.5, 0.765)
shot = Shot(AT, (0, 2.1, 14), 0, 36, 160, 118, wide=470)
C = shot.cell
SNOWM, LOGS, ENDM, SNOWCAP, EAVE, DOORM, KNOB, GLASSM, SASHM, STONE, WREATH, BERRY, NEEDLE, TRUNK, COAL, CARROT, SCARFM, STEP_, PILE, LANT = range(20)
TREES = [Tree(x, z, s, i, "fir", "winter", ground=0.15) for i, (x, z, s) in enumerate(((-4.6, -2.0, 1.25), (-6.4, -3.6, 1.35), (4.6, -2.4, 1.30), (6.4, -3.8, 1.40), (-8.4, -2.4, 1.4), (8.6, -2.6, 1.4), (-3.4, -5.6, 1.2), (3.3, -6.0, 1.25), (-10.4, -4.4, 1.5), (10.8, -4.6, 1.5), (0.6, -6.6, 1.25)))]
HX = -0.25


def ground(x, z):
    g = 0.10 * np.sin(x * 0.6 + 1) * np.sin(z * 0.5) + 0.20 * np.exp(-((np.abs(x - HX) - 2.6) / 0.9) ** 2) * np.clip(1.5 - np.abs(z), 0, 1) + 0.05 * rough(x * 1.4, z * 1.4, 0.0, 3)
    path_ = np.exp(-((x - HX + 0.25 - 0.45 * np.sin(z * 0.55)) / 0.42) ** 2) * (z > 1.2)
    return g - 0.16 * path_


def parts(x, y, z):
    yield (y - ground(x, z)) * 0.8, SNOWM
    X = x - HX
    ax = np.abs(X)
    # walls of round logs, with their ends crossed at the corners
    k = np.clip(np.round((y - 0.13) / 0.23), 0, 8)
    Y = y - 0.13 - k * 0.23
    f = np.maximum(np.hypot(Y, np.abs(z) - 1.15) - 0.13, ax - 2.25)
    s = np.maximum(np.hypot(Y, ax - 1.95) - 0.13, np.abs(z) - 1.42)
    ga = 1.95 - (y - 2.05) * 1.18
    k2 = np.clip(np.round((y - 0.13) / 0.23), 9, 14)
    g = np.maximum(np.hypot(y - 0.13 - k2 * 0.23, z - 1.15) - 0.13, ax - ga)
    hole = np.minimum(box(X + 0.10, y - 0.72, z - 1.2, 0.36, 0.76, 0.4), np.minimum(box(X + 1.20, y - 1.12, z - 1.2, 0.40, 0.40, 0.4), box(X - 1.12, y - 1.12, z - 1.2, 0.40, 0.40, 0.4)))
    yield np.maximum(np.min([f, s, g], 0), -hole) * 0.9, LOGS
    # the roof under a thick cover of snow
    ro = ax * 0.647 + (y - 3.62) * 0.763
    th = 0.20 + 0.05 * np.sin(X * 5 + z * 2) + 0.05 * rough(X * 2, z * 2, 0.0, 2)
    yield np.maximum(np.maximum(np.abs(ro + 0.02) - 0.07, np.abs(z) - 1.62), 1.75 - y) * 0.95, EAVE
    hang = 0.10 * np.clip(np.sin(X * 13 + 1) + 0.6 * np.sin(X * 29), 0, 2)
    yield np.maximum(np.maximum(ro - 0.05 - th, -(ro - 0.04)), np.maximum(np.abs(z) - 1.72, 1.66 - y)) * 0.6 - 0.02, SNOWCAP
    ic = np.maximum(np.abs(z - 1.70) - 0.035, np.maximum(np.abs(ro - 0.06) - 0.06 - hang * 0.0, 1.70 - y))
    yield ic, SNOWCAP
    st = np.minimum(box(X - 1.15, y - 3.45, z + 0.35, 0.27, 0.80, 0.27), box(X - 1.15, y - 4.24, z + 0.35, 0.33, 0.07, 0.33))
    yield st + 0.02 * (rough(x * 7, y * 7, z * 7, 2) - 0.5), STONE
    yield ball(X - 1.15, y - 4.32, z + 0.35, 0.33, 0.13, 0.33), SNOWCAP
    yield np.maximum(box(X + 0.10, y - 0.72, z - 1.10, 0.33, 0.72, 0.045), -box(X + 0.10, y - 1.10, z - 1.16, 0.19, 0.19, 0.045)), DOORM
    w = np.min([box(X + 0.10, y - 1.10, z - 1.09, 0.18, 0.18, 0.02), box(X + 1.20, y - 1.12, z - 1.10, 0.36, 0.36, 0.02), box(X - 1.12, y - 1.12, z - 1.10, 0.36, 0.36, 0.02), np.maximum(np.hypot(X, y - 2.62) - 0.21, np.abs(z - 1.29) - 0.02)], 0)
    yield w, GLASSM
    fr = []
    for u in (-1.20, 1.12):
        a, b = np.abs(X - u), np.abs(y - 1.12)
        fr += [np.maximum(np.maximum(a, b) - 0.43, 0.35 - np.maximum(a, b)), np.maximum(np.minimum(a, b) - 0.022, np.maximum(a, b) - 0.36)]
    f = np.maximum(np.min(fr, 0), np.abs(z - 1.24) - 0.07)
    f = np.minimum(f, np.maximum(np.maximum(np.maximum(np.abs(X + 0.10) - 0.42, np.abs(y - 0.74) - 0.80), -np.maximum(np.abs(X + 0.10) - 0.34, np.abs(y - 0.72) - 0.74)), np.abs(z - 1.24) - 0.07))
    f = np.minimum(f, np.maximum(np.abs(np.hypot(X, y - 2.62) - 0.23) - 0.035, np.abs(z - 1.29) - 0.05))
    yield np.minimum(f, np.maximum(np.minimum(np.abs(X), np.abs(y - 2.62)) - 0.018, np.maximum(np.hypot(X, y - 2.62) - 0.22, np.abs(z - 1.30) - 0.03))), SASHM
    yield np.min([box(X - u, y - 0.66, z - 1.33, 0.48, 0.05, 0.10, 0.03) for u in (-1.20, 1.12)] + [box(X + 0.10, y - 1.60, z - 1.33, 0.48, 0.04, 0.10, 0.03)], 0), SNOWCAP
    yield ball(X - 0.14, y - 0.70, z - 1.18, 0.035), KNOB
    q = np.hypot(X + 0.10, y - 0.62)
    a = np.arctan2(y - 0.62, X + 0.10)
    yield np.hypot(q - 0.145, z - 1.17) - 0.045 - 0.015 * np.sin(a * 13), WREATH
    yield np.min([ball(X + 0.10 - 0.145 * math.cos(t), y - 0.62 - 0.145 * math.sin(t), z - 1.215, 0.022) for t in np.arange(6) * 1.047] + [ball(X + 0.10 - s * 0.045, y - 0.47, z - 1.22, 0.05, 0.035, 0.03) for s in (-1, 1)], 0), BERRY
    yield np.minimum(box(X + 0.10, y - 0.04, z - 1.55, 0.55, 0.07, 0.30), 9), STEP_
    # a pile of wood under the right window
    u = X - 1.35
    r = np.min([np.hypot(u - (i - 1.5 + 0.5 * (j % 2)) * 0.21, y - 0.15 - j * 0.175) for j in range(2) for i in range(4 - j)], 0)
    yield np.maximum(r - 0.10, np.abs(z - 1.60) - 0.24), PILE
    # a lantern by the path
    X2, Z2 = x + 1.15, z - 2.6
    r = np.hypot(X2, Z2)
    g0 = 0.05
    yield np.maximum(r - 0.075, np.abs(y - g0 - 0.22) - 0.12), LANT
    yield np.min([np.maximum(r - 0.12, np.abs(y - g0 - 0.07) - 0.04), np.maximum(r - 0.13 + (y - g0 - 0.36) * 0.9, np.abs(y - g0 - 0.41) - 0.06)], 0), COAL
    # the snowman
    X3, Z3 = x - 1.75, z - 3.5
    yield np.min([ball(X3, y - 0.36, Z3, 0.42, 0.38, 0.40), ball(X3, y - 0.92, Z3, 0.29, 0.27, 0.28), ball(X3, y - 1.31, Z3, 0.21, 0.20, 0.20)], 0) + 0.02 * (rough(x * 9, y * 9, z * 9, 2) - 0.5), SNOWCAP
    r = np.hypot(X3, Z3)
    hat = np.minimum(np.maximum(r - 0.27, np.abs(y - 1.47) - 0.02), np.maximum(r - 0.165, np.abs(y - 1.62) - 0.15))
    co = [ball(np.abs(X3) - 0.075, y - 1.36, Z3 - 0.185, 0.026)] + [ball(X3, y - v, Z3 - w, 0.028) for v, w in ((1.02, 0.265), (0.88, 0.285), (0.74, 0.25))]
    ar = np.minimum(stick(np.abs(X3), y, Z3, (0.24, 0.98, 0), (0.66, 1.22, 0.05), 0.022, 0.015), stick(np.abs(X3), y, Z3, (0.54, 1.15, 0.03), (0.62, 1.02, 0.08), 0.014))
    yield np.min([hat, *co], 0), COAL
    yield ar, STEP_
    yield stick(X3, y, Z3, (0, 1.30, 0.18), (0.02, 1.27, 0.42), 0.036, 0.010), CARROT
    yield np.minimum(np.maximum(np.abs(r - 0.20) - 0.045, np.abs(y - 1.15) - 0.05), box(X3 - 0.13, y - 0.95, Z3 - 0.27, 0.055, 0.20, 0.025)), SCARFM
    yield together_trees(TREES, "leaf", x, y, z), NEEDLE
    yield together_trees(TREES, "wood", x, y, z), TRUNK


def surface(p, n, m):
    x, y, z = p.T
    X = x - HX
    base = np.stack([rgb(c) for c in ("#EAF1FC", "#A8683C", "#D8A468", "#F4F8FF", "#6A3E2C", "#C83A40", "#F8D060", "#FFD080", "#F4E8D8", "#8A8490", "#3E8A58", "#E83A44", "#3A6A60", "#5A4438", "#24222E", "#F08030", "#D83A48", "#7A5238", "#B87A48", "#FFE0A0")])[m].copy()
    emit = np.zeros_like(base)
    k = rough(x * 5, y * 5, z * 5, 2)
    t = m == SNOWM
    base[t] *= (0.90 + 0.13 * rough(x * 2, z * 3, 0.0, 3))[t][:, None]
    base[t & (chance(np.floor(x * 22), np.floor(z * 14)) > 0.985)] = 1.0
    t = m == LOGS
    r = np.round((y - 0.13) / 0.23)
    w = rough(x * 1.6 + r * 3, y * 16, z * 1.6, 3)
    base[t] = mix(rgb("#7A4628"), rgb("#C08450"), np.clip(w * 1.5 - 0.2, 0, 1))[t]
    en = t & ((np.abs(X) > 2.22) | (np.abs(z) > 1.40))
    ri = np.modf(np.hypot(y - 0.13 - r * 0.23, np.where(np.abs(X) > 2.22, np.abs(z) - 1.15, np.abs(X) - 1.95)) * 26)[0] < 0.35
    base[en] = np.where(ri[:, None], rgb("#B88048"), rgb("#E8BC80"))[en]
    t = m == PILE
    base[t] = np.where((n[:, 2] > 0.7)[:, None], rgb("#E8BC80"), rgb("#7A4A30"))[t]
    t = m == DOORM
    base[t & (np.modf(np.abs(X * 6) + 0.1)[0] < 0.12)] *= 0.6
    t = m == GLASSM
    cu = ((np.abs(np.abs(X + 0.04) - 1.16) > 0.22) & (np.abs(X + 0.04) > 0.7) & (y > 0.9 + 0.1 * np.sin(X * 40)))
    g = np.clip(1.25 - np.hypot(np.abs(X + 0.04) - 1.16, y - 1.0) * 0.9, 0.4, 1.2)
    c = np.where(cu[:, None], rgb("#F07A58"), rgb("#FFC868"))
    base[t] = rgb("#6A5A50")
    emit[t] = (c * g[:, None])[t] * (0.55 if DAY else 1.20)
    t = m == STONE
    q = (np.modf(np.abs(y / 0.17))[0] < 0.14) | (np.modf(np.abs((x + z) / 0.24 + 0.5 * (np.floor(y / 0.17) % 2)) + 9)[0] < 0.12)
    base[t] = np.where(q[:, None], rgb("#5A5460"), mix(rgb("#7A7480"), rgb("#A89EA8"), k))[t]
    t = m == LANT
    emit[t] = rgb("#FFD080") * (0.4 if DAY else 1.4)
    t = m == NEEDLE
    base[t] = leaf_colors(TREES, p, n)[t]
    sn = ((m == NEEDLE) & (n[:, 1] > 0.10 + 0.5 * (k - 0.5)) & (rough(x * 3, y * 3, z * 3, 2) > 0.38)) | ((m == PILE) & (n[:, 1] > 0.8) & (y > 0.38)) | ((m == STEP_) & (n[:, 1] > 0.6) & (z < 1.9) & (np.abs(X + 0.1) > 0.3))
    base[sn] = rgb("#EEF4FF")
    sf = (m == SCARFM) & (np.modf(np.abs(y * 11))[0] < 0.4)
    base[sf] = rgb("#FFF0E0")
    return dict(base=base, emit=emit, gloss=np.where((m == GLASSM) | (m == KNOB) | (m == BERRY), 0.6, 0.04))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    for k, (h, a, w) in enumerate(((9.0, 17.0, 24), (3.0, 6.0, 14))):
        e = h + a * (rough(x / w + 3.1 * k + 6, k * 5.0, 0.0, 5) - 0.25)
        if k:
            e = 3.0 + np.max([(6.0 + 5.0 * chance(np.floor((x + s) / 3.0), s) - np.abs(np.modf(np.abs((x + s) / 3.0) + 90)[0] - 0.5) * 10) for s in (0.0, 1.5)], 0)
        f = lambda q: rough((q + y * 0.5) / w * 3 + k, y / a * 0.9, k, 4)
        lit = np.clip(0.5 + (f(x + 0.4) - f(x - 0.4)) * 6, 0, 1)
        c = (("#8CA0D0", "#F0F4FF"), ("#6A88A8", "#C0D4E8"))[k] if DAY else (("#28367C", "#6A7AC0"), ("#16225A", "#38488C"))[k]
        out.append((far(mix(rgb(c[0]), rgb(c[1]), lit)), ok & (y < e)))
    return layer(out)


LIGHT = dict(sun=(-0.50, 0.62, 0.60), warm="#FFE8D0" if DAY else "#A8B8FF", bright=1.0 if DAY else 0.40, cool="#98B4EC" if DAY else "#4A5CC0", dim=0.74 if DAY else 0.58)
LAMPS = [((HX - 1.2, 0.9, 1.9), "#FFB860", 0.4 if DAY else 1.9), ((HX + 1.12, 0.9, 1.9), "#FFB860", 0.4 if DAY else 1.9), ((-1.15, 0.35, 2.9), "#FFC070", 0.2 if DAY else 0.8)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-12, -0.5, -8.2), (12, 1.0, 8.4)), ((-2.9, 0.8, -1.8), (2.6, 4.5, 1.9)), ((1.0, -0.1, 3.0), (2.5, 1.9, 4.0)), ((-12, 0.8, -8.2), (12.4, 6.0, -0.4))], SKY_, lamps=LAMPS, **LIGHT), far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
kit.OWN.update(sheet.ink.values())
layers = [] if DAY else [*stars(100, 8, 0.45)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if not DAY:
    for u in (-1.2, 1.12):
        a, b = shot.spot(HX + u, 1.1, 1.4)
        layers += halo(AT, [(round(a, 1), round(b, 1), 66)], "#FFC070", 0.34, (0.85, 1, 0.9, 1, 0.85), 6, 0.31, levels=3)
a, b = shot.spot(HX + 1.15, 4.42, -0.35)
layers += smoke(AT, (round(a, 1), round(b, 1)), C, "day" if DAY else "night", wind=22, high=44, n=4, every=12, depth=0.31)
# lights along the roof: four colors take turns
BULB = ["#FF5A5A", "#FFD050", "#58D88A", "#58B8FF"]
kit.OWN.update([*BULB, "#FFFFFF"])
pts = []
for s in (-1, 1):
    for i in range(9 if s < 0 else 8):
        u = s * (0.12 + i * 0.262)
        y_ = 3.62 - (abs(u) * 0.647) / 0.763 - 0.14 - 0.05 * (i % 2)
        pts.append(shot.spot(HX + u, y_, 1.74))
for k, c in enumerate(BULB):
    mine = [q for i, q in enumerate(pts) if i % 4 == k]
    d = "".join(rect(round(a / C) * C - 1.7, round(b / C) * C - 1.7, 3.4, 4.6) for a, b in mine)
    layers.append(path(d, c, 0.33, AT, moves=[move("alpha", 4, 1, 0.45, 1, phase=k / 4)], _glow="lamp"))
    if not DAY:
        layers.append(path("".join(dot(a, b, 6.5) for a, b in mine), c, 0.32, AT, alpha=0.30, moves=[move("alpha", 4, 1, 0.3, 1, phase=k / 4)], _glow="lamp"))
# snow: small and calm, thinner behind the clock
f1, f2 = ("#FFFFFF", "#E0EAFC") if DAY else ("#E8EEFF", "#98A6E0")
kit.OWN.update([f1, f2])
fall = lambda seed, count, cell, speed, sprites_, depth: {"kind": "fall", "depth": depth, "seed": seed, "count": count, "cell": round(cell, 3), "speed": speed, "sway": [3, 9], "swing": [6, 12], "snap": True, "sprites": sprites_}
layers.append(fall(3, 60, C, [18, 26], [{"rows": ["x"], "colors": {"x": f2}}, {"rows": ["xx", "xx"], "colors": {"x": f2}}], 0.2))
layers.append(fall(11, 26, C, [30, 40], [{"rows": [".x.", "xxx", ".x."], "colors": {"x": f1}}, {"rows": ["xx", "xx"], "colors": {"x": f1}}], 0.6))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#6A90D0", "#9CB8E4", "#D0D4E8", "#F0D8D8"] if DAY else ["#0C1440", "#1C2868", "#38469A", "#5A68B8"]
kit.OWN.update(GR)
write(__file__, [*layers, shot.under(low)], GR, [0, 0.35, 0.52, 0.65], L, still=2.0, calm=(GR[0], 0.28, 0.12, 0.70))
