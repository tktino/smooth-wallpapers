"""Writes live.json: A fire crackles in a ring of stones beside a tent, with a pot on its hook; sparks rise and the fire flies blink between the firs. Run it after changing anything here, then tools/build.py."""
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

SKY_ = fade([(0, "#8AB8DC"), (1, "#4A88C4")]) if DAY else fade([(0, "#3A4488"), (1, "#0C1238")])
AT = (0.5, 0.76)
shot = Shot(AT, (0, 2.3, 13), 0, 38, 190, 116, wide=480)
C = shot.cell
GRND, CANVAS, INSIDE, ROPE, PEG, STONEM, LOGM, ENDM, NEEDLE, TRUNK, IRON, LANT, GLASSM, BAG, MARSH, MUG, ASH = range(17)
TREES = [Tree(x, z, s, i, "fir") for i, (x, z, s) in enumerate(((-6.2, -4.5, 1.25), (-3.9, -6.2, 1.35), (-1.5, -7.6, 1.15), (1.0, -7.0, 1.30), (3.3, -5.4, 1.20), (5.6, -4.2, 1.35), (-8.4, -6.0, 1.3), (8.0, -6.0, 1.4), (-10.6, -4.2, 1.2), (10.2, -4.0, 1.25)))]
FIRE = (0.35, 1.1)


def tent(x, y, z):
    X, Z = spin(x + 1.95, z + 0.9, -32)                             # Z looks out of the door
    y2 = y + 0.05
    half, high, deep = 1.10, 1.62, 1.35
    sag = 0.07 * np.sin(np.pi * np.clip(y2 / high, 0, 1)) + 0.05 * np.cos(np.pi * Z / deep * 0.5) * 0
    slope = (np.abs(X) + sag) * high / half + y2 - high
    d = slope * half / math.hypot(high, half)
    shell = np.maximum(np.maximum(np.abs(d) - 0.022, np.abs(Z) - deep), -y2)
    back = np.maximum(np.maximum(d, np.abs(Z + deep - 0.03) - 0.025), -y2)
    # the door: two flaps, one is tied back
    open_ = np.maximum(np.abs(X - 0.05) * high / 0.62 + y2 - 1.28, -y2)
    door = np.maximum(np.maximum(np.maximum(d, np.abs(Z - deep + 0.02) - 0.02), -open_ * 0.5), -y2)
    return X, y2, Z, np.min([shell, back, door], 0) * 0.85


def parts(x, y, z):
    yield y + 0.05 * rough(x * 0.7, z * 0.7, 0.0, 3), GRND
    X, y2, Z, d = tent(x, y, z)
    yield d, CANVAS
    yield np.minimum(box(X + 0.15, y2 - 0.08, Z + 0.1, 0.40, 0.08, 0.95, 0.05), ball(X + 0.15, y2 - 0.18, Z + 0.85, 0.34, 0.11, 0.17)), BAG
    ro = np.min([np.maximum(np.hypot(X, y2 - 1.62) - 0.03, np.abs(Z) - 1.55)] + [stick(X, y2, Z, (0, 1.6, s * 1.5), (0.0, 0.0, s * 2.35), 0.013) for s in (-1, 1)] + [stick(np.abs(X), y2, Z, (1.02, 0.10, s), (1.55, 0.0, s * 1.1), 0.012) for s in (-1.2, 0, 1.2)], 0)
    yield ro, ROPE
    # the ring of stones, with ash inside
    X, Z = x - FIRE[0], z - FIRE[1]
    r, a = np.hypot(X, Z), np.arctan2(Z, X)
    k = np.round(a / (2 * math.pi / 13))
    b = a - k * 2 * math.pi / 13
    s = 0.85 + 0.35 * chance(k % 13, 4.0)
    st = ball(r * np.cos(b) - 0.80, y - 0.10, r * np.sin(b), 0.17 * s, 0.15 * s, 0.185 * s) + 0.03 * (rough(x * 8, y * 8, z * 8, 2) - 0.5)
    yield st * 0.85, STONEM
    yield np.maximum(r - 0.72, y - 0.05 - 0.03 * rough(x * 9, z * 9, 0.0, 2)), ASH
    lo = np.min([stick(X, y, Z, (0.42 * math.cos(t), 0.08, 0.42 * math.sin(t)), (-0.10 * math.cos(t), 0.52, -0.10 * math.sin(t)), 0.075, 0.06) for t in (0.5, 1.7, 2.9, 4.1, 5.3)], 0)
    # logs to sit on
    q = np.minimum(np.maximum(np.hypot(y - 0.24, (Z + 0.35 * (X - 1.9)) * 0.94) - 0.25, np.abs(X - 1.95) - 0.75), 9)
    u, w = spin(X - 1.75, Z - 0.15, 62)
    q = np.maximum(np.hypot(y - 0.24, w) - 0.25, np.abs(u) - 0.80) - 0.012 * np.sin(np.arctan2(y - 0.24, w) * 11)
    yield np.minimum(lo, q), LOGM
    # a pot on a tripod
    t = np.min([stick(X, y, Z, (0.0, 1.95, 0.0), (0.95 * math.cos(p), 0.0, 0.95 * math.sin(p)), 0.028) for p in (0.35, 2.45, 4.6)], 0)
    t = np.minimum(t, stick(X, y, Z, (0, 1.95, 0), (0, 1.42, 0), 0.012))
    po = np.maximum(ball(X, y - 1.12, Z, 0.27, 0.25, 0.27), y - 1.25)
    ha = np.maximum(np.hypot(np.hypot(X, y - 1.22) - 0.25, Z) - 0.014, 1.22 - y)
    yield np.min([t, po, ha, np.maximum(np.abs(np.hypot(X, Z) - 0.225) - 0.02, np.abs(y - 1.255) - 0.018)], 0), IRON
    # a lantern and a mug on the log's end
    X, Z = x - 2.75, z - 2.35
    r = np.hypot(X, Z)
    yield np.min([np.maximum(r - 0.15, np.abs(y - 0.06) - 0.05), np.maximum(r - 0.13 + (y - 0.42) * 0.8, np.abs(y - 0.48) - 0.05), np.maximum(np.hypot(np.hypot(X, y - 0.50) - 0.15, Z) - 0.012, 0.5 - y), np.maximum(np.abs(np.hypot(np.abs(X) - 0.11, Z) - 0.0) - 0.012, np.abs(y - 0.26) - 0.16)], 0), LANT
    yield np.maximum(r - 0.095, np.abs(y - 0.25) - 0.14), GLASSM
    X, Z = x + 0.75, z - 2.55
    r = np.hypot(X, Z)
    yield np.minimum(np.maximum(np.maximum(r - 0.13, np.abs(y - 0.14) - 0.14), -np.maximum(r - 0.105, 0.05 - y)), np.maximum(np.hypot(np.hypot(X + 0.15, y - 0.15) - 0.07, Z) - 0.02, X + 0.11)), MUG
    # a stick with marshmallows leans over the fire
    X, Z = x - FIRE[0], z - FIRE[1]
    yield stick(X, y, Z, (-1.55, 0.05, 0.75), (-0.35, 0.95, 0.22), 0.018, 0.012), PEG
    yield np.min([ball(X + 0.42 - j * 0.13, y - 0.90 - j * 0.095, Z - 0.25 + j * 0.05, 0.075, 0.075, 0.07) for j in range(2)], 0), MARSH
    yield together_trees(TREES, "leaf", x, y, z), NEEDLE
    yield together_trees(TREES, "wood", x, y, z), TRUNK


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6A7A4A", "#E8743A", "#E8743A", "#E8E0C8", "#B08050", "#9A96A8", "#7A5238", "#D8A870", "#2E5A48", "#5A4030", "#3A3A48", "#C04038", "#FFE8A0", "#3E6CA8", "#FFF4E4", "#5A9AC8", "#4A444C")])[m].copy()
    emit = np.zeros_like(base)
    t = m == GRND
    k = rough(x * 1.1, z * 1.1, 0.0, 4)
    g = mix(rgb("#5A7A42"), rgb("#8AA05A"), np.clip(k * 1.6 - 0.3, 0, 1)) * (0.80 + 0.35 * chance(np.floor(x * 18), np.floor(z * 9)))[:, None]
    e = mix(rgb("#7A5A42"), rgb("#A8845E"), rough(x * 4, z * 4, 0.0, 3))
    pa = np.clip(1.7 - np.hypot(x - 0.4, (z - 1.2) * 1.05) * 0.62 + 0.9 * (k - 0.5), 0, 1)
    base[t] = mix(g, e, np.where(pa > 0.45, 1.0, 0.0))[t]
    nd = t & (chance(np.floor(x * 22), np.floor(z * 12), 5.0) < 0.05)
    base[nd] = rgb("#B88A50")
    X, y2, Z, _ = tent(x, y, z)
    t = m == CANVAS
    st = np.abs(np.modf(np.abs(Z / 0.90) + 0.5)[0] - 0.5) < 0.17
    c = np.where((st & (np.abs(Z) < 1.32))[:, None], rgb("#FFE0A0"), rgb("#E06A38")) * (0.92 + 0.12 * rough(x * 14, y * 14, z * 14, 2))[:, None]
    c = np.where((np.abs(y2 - 0.06) < 0.05)[:, None], rgb("#8A3828"), c)
    base[t] = c[t]
    if not DAY:                                                  # a lamp inside lets the cloth glow
        emit[t] = c[t] * (0.32 * np.clip(1.3 - np.hypot(Z, y2 - 0.6), 0.15, 1))[t][:, None]
    t = m == BAG
    base[t & (np.modf(np.abs(Z * 4))[0] < 0.2)] *= 0.7
    t = m == STONEM
    base[t] = mix(rgb("#76748A"), rgb("#B8B4C4"), rough(x * 6, y * 6, z * 6, 3))[t]
    t = m == LOGM
    base[t] = mix(rgb("#5A3A28"), rgb("#946848"), np.clip(rough(x * 12, y * 12, z * 12, 2) * 1.5 - 0.2, 0, 1))[t]
    X, Z = x - FIRE[0], z - FIRE[1]
    u, w = spin(X - 1.75, Z - 0.15, 62)
    en = t & (np.abs(u) > 0.785)
    ri = np.modf(np.hypot(y - 0.24, w) * 22)[0] < 0.35
    base[en] = np.where(ri[:, None], rgb("#B07A48"), rgb("#E0B078"))[en]
    ch = t & (np.hypot(X, Z) < 0.7)
    base[ch] = mix(rgb("#2A2024"), rgb("#6A4430"), np.clip(np.hypot(X, Z) * 1.8, 0, 1))[ch]
    emit[ch & (y < 0.22)] = rgb("#FF6A20") * 0.5
    t = (m == ASH) & (rough(x * 12, z * 12, 0.0, 2) > 0.55)
    emit[t] = rgb("#FF7A28") * 0.8
    t = m == NEEDLE
    base[t] = leaf_colors(TREES, p, n)[t]
    t = m == GLASSM
    emit[t] = rgb("#FFD080") * (0.15 if DAY else 1.2)
    t = (m == MUG) & (np.abs(y - 0.25) < 0.025)
    base[t] = rgb("#F4F0E8")
    return dict(base=base, emit=emit, gloss=np.where((m == IRON) | (m == MUG) | (m == LANT), 0.45, 0.03), thin=np.where(m == CANVAS, 0.35, 0))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    for k, (h, a, w) in enumerate(((13.0, 9.0, 34), (5.0, 4.0, 5.0))):
        e = h + a * (rough(x / w + 3.1 * k + 2, k * 5.0, 0.0, 4) - 0.3)
        if k:                                                    # a wood of many firs
            e = 1.5 + np.max([(7.0 + 5.0 * chance(np.floor((x + s) / 3.4), s) - np.abs(np.modf(np.abs((x + s) / 3.4) + 90)[0] - 0.5) * 11) * 1.25 for s in (0.0, 1.7)], 0)
        t = rough(x * 0.35 + k, y * 0.6, 0.0, 4)
        c = (("#7898B8", "#B8D0E0"), ("#4A7870", "#6A9880"))[k] if DAY else (("#26306E", "#38448A"), ("#101A42", "#1C2A58"))[k]
        out.append((far(mix(rgb(c[0]), rgb(c[1]), np.clip(t * 1.6 - 0.3, 0, 1))), ok & (y < e)))
    return layer(out)


LIGHT = dict(sun=(-0.45, 0.62, 0.60), warm="#FFF0D0" if DAY else "#90A0F0", bright=1.05 if DAY else 0.34, cool="#90B0E0" if DAY else "#4850A8", dim=0.66 if DAY else 0.58)
LAMPS = [((FIRE[0], 0.75, FIRE[1]), "#FF9A48", 1.4 if DAY else 4.6), ((2.75, 0.5, 2.6), "#FFC870", 0.4 if DAY else 1.3)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-11.5, -0.1, -9.4), (11.5, 1.75, 8.6)), ((-11.8, 1.6, -9.2), (11.6, 5.6, -2.6)), ((-1.1, 1.0, -0.2), (1.8, 2.1, 2.4))], SKY_, lamps=LAMPS, **LIGHT), far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
kit.OWN.update(sheet.ink.values())
layers = [] if DAY else [*stars(130, 8, 0.50)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
fx, fy = shot.spot(FIRE[0], 0.12, FIRE[1])
fx, fy = round(fx, 1), round(fy, 1)
if not DAY:
    layers += halo(AT, [(fx, fy - 34, 180)], "#FF9A48", 0.36, every=2, depth=0.31)
    a, b = shot.spot(2.75, 0.28, 2.4)
    layers += halo(AT, [(round(a, 1), round(b, 1), 44)], "#FFD080", 0.35, (0.85, 1, 0.9, 1, 0.85), 4, 0.31, levels=4)
for (dx, s, ph, ev) in ((-13, 0.72, 0.3, 0.75), (14, 0.66, 0.7, 0.75), (0, 1.0, 0.0, 1.0)):
    layers += burning(AT, (fx + dx * 1.5, fy + (0 if dx else 7)), C * 1.6, s * (0.8 if DAY else 1.0), ph, 0.42, ev)
kit.OWN.update(["#FFD060", "#FF8A30", "#FFF0A0"])
r = np.random.RandomState(4)
for i in range(6 if DAY else 14):
    T_ = (3, 4, 6)[i % 3]
    ph = round(r.rand(), 3)
    layers.append(pixels(["x"], {"x": ("#FFD060", "#FF8A30")[i % 2]}, C * (0.8 + 0.5 * r.rand()), 0.6, AT, (round(fx + r.uniform(-14, 14), 1), fy - 38), moves=[move("y", T_, 0, -round(r.uniform(80, 170)), phase=ph, ease="line"), move("x", T_, (0, 0), (0.3, 6 * r.uniform(-1, 1)), (0.6, 16 * r.uniform(-1, 1)), (1, 34 * r.uniform(-1, 1)), phase=ph), move("alpha", T_, (0, 0), (0.05, 1), (0.6, 0.8), (1, 0), phase=ph)]))
px_, py_ = shot.spot(FIRE[0], 1.3, FIRE[1])
layers += smoke(AT, (round(px_, 1), round(py_, 1)), C, "day" if DAY else "night", wind=18, high=54, n=4, every=8, depth=0.5)
if not DAY:                                                      # glowworms between the firs
    for i in range(7):
        x, y = r.uniform(-165, 165), r.uniform(-120, -30)
        layers.append(pixels([".x.", "xox", ".x."], {"x": "#8AB040", "o": "#FFF0A0"}, C * 0.8, 0.33, AT, (round(x, 1), round(y, 1)), moves=[move("x", 12, -12, 14, -12, phase=i * 0.31 % 1), move("y", 8, 6, -8, 6, phase=i * 0.53 % 1), move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.25, 1), (0.5, 0.2), (0.7, 0), (1, 0), phase=i * 0.41 % 1)]))
    kit.OWN.update(["#8AB040", "#FFFFFF"])
    layers.append(pixels(["x..........", ".xx........", "...xxx.....", "......xxxxx"], {"x": "#FFFFFF"}, C, 0.02, AT, (0, 0), moves=[move("x", 24, (0, -70), (0.40, -70), (0.43, 40), (1, 40), phase=0), move("y", 24, (0, -330), (0.40, -330), (0.43, -285), (1, -285)), move("alpha", 24, (0, 0), (0.40, 0), (0.41, 0.8), (0.43, 0), (1, 0))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#3A78B8", "#7AB0DC", "#C0DCEC"] if DAY else ["#080C26", "#141C48", "#303874"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.35, 0.62], L, still=2.0)
