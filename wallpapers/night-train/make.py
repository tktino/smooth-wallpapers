"""Writes live.json: The seat by the window on the last train home: tea steams, a book lies open and the sleeping land glides past in the moonlight. Run it after changing anything here, then tools/build.py."""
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

SKY_ = fade([(0, "#F0D0A0"), (1, "#D8A888")]) if DAY else fade([(0, "#3A2A58"), (1, "#1A1438")])
AT = (0.5, 0.80)
shot = Shot(AT, (0, 2.1, 9), 0, 64, 240, 112, wide=430)
C = shot.cell
WALLM, FRAMEM, CURT, TABLE, MUGM, TEAM, BOOKM, PAGE, SEAT, LAMPM, SHADE_, RAIL, TICKET, SILL, LEG, FLOORM = range(16)
WX, WY, WW, WH = 0.0, 2.02, 1.42, 1.00                            # the window


def round_box(x, y, a, b, r):
    u, v = np.maximum(np.abs(x) - a + r, 0), np.maximum(np.abs(y) - b + r, 0)
    return np.hypot(u, v) - r + np.minimum(np.maximum(np.abs(x) - a, np.abs(y) - b), 0)


def parts(x, y, z):
    hole = round_box(x - WX, y - WY, WW, WH, 0.24)
    yield np.maximum(np.abs(z + 1.2) - 0.10, -hole - 0.02), WALLM
    fr = np.maximum(np.abs(hole + 0.02) - 0.075, np.abs(z + 1.10) - 0.09)
    fr = np.minimum(fr, np.maximum(np.abs(y - WY - 0.45) - 0.03, np.maximum(np.abs(x) - WW, np.abs(z + 1.16) - 0.04)))
    yield fr - 0.01, FRAMEM
    # a brass rail with curtains, tied back
    yield np.minimum(np.maximum(np.hypot(y - 3.22, z + 0.93) - 0.028, np.abs(x) - 2.25), np.min([ball(np.abs(x) - 2.27, y - 3.22, z + 0.93, 0.06), np.maximum(np.abs(np.hypot(np.abs(x) - 1.70 , (y - 1.62) * 1.0) - 0.0) - 9, 9)], 0)), RAIL
    ax = np.abs(x)
    t = np.clip((3.20 - y) / 1.55, 0, 1)
    inn = 1.02 + 0.50 * t ** 1.6 + np.where(y < 1.65, -0.16 * np.clip((1.65 - y) / 0.6, 0, 1), 0)
    fo = 0.055 * np.sin(ax * 34 - 6 * t) * (1 - 0.5 * np.exp(-((y - 1.65) / 0.12) ** 2))
    yield np.maximum(np.maximum(np.abs(z + 0.93 - fo) - 0.05, np.maximum(inn - ax, ax - 2.05)), np.maximum(0.86 - y, y - 3.20)) * 0.45, CURT
    yield np.maximum(np.abs(y - 1.65) - 0.045, np.maximum(np.abs(z + 0.90) - 0.12, np.maximum(1.50 - ax, ax - 2.06))), RAIL
    yield box(x, y - 0.94, z + 1.02, 1.62, 0.035, 0.16, 0.01), SILL
    # the little table
    r = round_box(x, z + 0.28, 1.18, 0.82, 0.22)
    yield np.maximum(r, np.abs(y - 0.72) - 0.035) - 0.01, TABLE
    yield np.maximum(np.abs(r + 0.0) - 0.022, np.abs(y - 0.765) - 0.018), RAIL
    yield np.minimum(np.maximum(np.hypot(x, z + 0.30) - 0.07, np.abs(y - 0.35) - 0.36), np.maximum(np.hypot(x, z + 0.30) - 0.26 + 0.5 * y, np.abs(y - 0.05) - 0.06)), LEG
    # tea in a glass-green mug
    X, Z = x + 0.50, z - 0.02
    r = np.hypot(X, Z)
    yield np.minimum(np.maximum(np.maximum(r - 0.165, np.abs(y - 0.94) - 0.18), -np.maximum(r - 0.140, 0.80 - y)), np.maximum(np.hypot(np.hypot(X - 0.19, y - 0.94) - 0.09, Z) - 0.025, 0.15 - X)), MUGM
    yield np.maximum(r - 0.145, np.abs(y - 1.055) - 0.015), TEAM
    yield np.minimum(np.maximum(r - 0.25, np.abs(y - 0.765) - 0.012), 9), PAGE
    # an open book, face up
    X, Z = spin(x - 0.42, z - 0.04, 12)
    h = 0.045 * np.clip(1 - (np.abs(X) - 0.12) / 0.26, 0, 1) * np.clip(np.abs(X) / 0.05, 0, 1)
    yield np.maximum(np.maximum(y - 0.80 - h, 0.76 - y), np.maximum(np.abs(X) - 0.36, np.abs(Z) - 0.25)) * 0.7, PAGE
    yield np.maximum(np.abs(y - 0.765) - 0.012, np.maximum(np.abs(X) - 0.385, np.abs(Z) - 0.275)), BOOKM
    yield box(x - 0.88, y - 0.775, z - 0.32, 0.13, 0.008, 0.06), TICKET
    # the lamp of brass with a pleated shade
    X, Z = x - 0.86, z + 0.55
    r = np.hypot(X, Z)
    yield np.minimum(np.maximum(r - 0.11, np.abs(y - 0.775) - 0.02), np.maximum(r - 0.018, np.abs(y - 0.98) - 0.22)), LAMPM
    yield np.maximum(np.abs(r - np.interp(y, [1.12, 1.36], [0.20, 0.10]) + 0.01 * np.sin(np.arctan2(Z, X) * 18)) - 0.018, np.abs(y - 1.24) - 0.12) * 0.8, SHADE_
    yield y + 0.02, FLOORM
    # seats on both sides
    ax = np.abs(x)
    s = np.min([box(ax - 2.55, y - 0.45, z - 0.1, 0.62, 0.17, 1.35, 0.06), box(ax - 3.05, y - 1.25, z - 0.1, 0.20, 0.95, 1.30, 0.06), box(ax - 2.80, y - 0.88, z - 1.35, 0.45, 0.07, 0.10, 0.03)], 0)
    yield s - 0.03, SEAT


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A4A3A", "#C89058", "#C83A42", "#C88A50", "#F0F0E8", "#A85A28", "#3A6AA0", "#FFF6E4", "#3E6A78", "#E8B850", "#FFD890", "#F0C060", "#F8E0A8", "#B87A48", "#7A4A30", "#7A3040")])[m].copy()
    emit = np.zeros_like(base)
    t = m == WALLM
    g = rough(x * 1.6 + 7, y * 0.8 + 3 * np.sin(x * 0.4), 0.0, 3)
    c = mix(rgb("#7A3C30"), rgb("#A05C44"), np.clip(1.6 * np.abs(np.modf(np.abs(g * 7))[0] - 0.5), 0, 1))
    c = np.where((np.abs(y - 0.86) < 0.045)[:, None] | (np.abs(y - 3.62) < 0.05)[:, None], rgb("#D8A468"), c)
    pa = (y < 0.80) & ((np.modf(np.abs(x / 0.42) + 0.5)[0] < 0.05))
    c = np.where(pa[:, None], c * 0.55, c)
    base[t] = c[t]
    t = (m == TABLE) | (m == FRAMEM) | (m == SILL) | (m == LEG)
    base[t] = (base * (0.72 + 0.45 * rough(x * 2.0, y * 12, z * 11, 3))[:, None])[t]
    t = m == CURT
    base[t] = np.where((np.abs(y - 0.95) < 0.025)[:, None] | (np.abs(y - 1.02) < 0.012)[:, None], rgb("#F0C060"), base)[t]
    t = m == PAGE
    X, Z = spin(x - 0.42, z - 0.04, 12)
    li = (np.modf(np.abs(Z * 26) + 0.3)[0] < 0.42) & (np.abs(np.abs(X) - 0.185) < 0.125) & (np.abs(Z) < 0.20) & (x > 0)
    base[t & li & (chance(np.floor(X * 26), np.floor(Z * 26)) > 0.12)] = rgb("#A09AA8")
    base[t & (np.abs(X) < 0.012) & (x > 0)] = rgb("#B0A8A0")
    t = m == MUGM
    base[t] = np.where((np.abs(y - 0.96) < 0.035)[:, None], rgb("#4A9A98"), np.where((np.abs(y - 0.885) < 0.012)[:, None], rgb("#E8604A"), base))[t]
    t = m == SHADE_
    emit[t] = rgb("#FFC870") * (0.35 if DAY else 1.05)
    t = m == SEAT
    q = (np.abs(np.modf(np.abs((y + z) * 2.6))[0] - 0.5) < 0.07) | (np.abs(np.modf(np.abs((y - z) * 2.6) + 30)[0] - 0.5) < 0.07)
    base[t] = np.where(q[:, None], rgb("#2C505E"), rgb("#4A7E8C"))[t]
    t = m == FLOORM
    u, w = np.abs(np.modf(np.abs(x / 0.7) + 0.5)[0] - 0.5) * 2, np.abs(np.modf(np.abs(z / 0.7))[0] - 0.5) * 2
    base[t] = np.where((u + w < 0.42)[:, None], rgb("#B07048"), np.where((np.abs(u + w - 0.8) < 0.09)[:, None], rgb("#92484A"), rgb("#7A3040")))[t]
    t = m == TICKET
    base[t & (np.abs(np.modf(np.abs(x * 24))[0] - 0.5) < 0.2) & (np.abs(z - 0.32) < 0.025)] = rgb("#8A6A48")
    return dict(base=base, emit=emit, gloss=np.where((m == RAIL) | (m == LAMPM), 0.9, np.where((m == TABLE) | (m == MUGM) | (m == FRAMEM), 0.35, 0.05)), thin=np.where(m == CURT, 0.3, 0))


LIGHT = dict(sun=(0.10, 0.50, 0.85), warm="#FFE8C8" if DAY else "#9088D8", bright=0.78 if DAY else 0.22, cool="#D8B8B0" if DAY else "#6A5088", dim=0.70 if DAY else 0.52)
pic, cover, _ = shot.take(Scene(parts, surface, [((-4.2, -0.1, -1.36), (4.2, 4.6, 3.6))], SKY_, lamps=[((0.86, 1.22, -0.15), "#FFC070", 0.8 if DAY else 2.6), ((0.0, 4.3, 1.6), "#FFB878", 0.6 if DAY else 2.2)], **LIGHT), None)
mask = cover > 0.5
# above, towards the clock, the wall runs into one calm color
wall_ = "#8A4E40" if DAY else "#2E1A30"
kit.OWN.add(wall_)
yy = np.mgrid[0:pic.shape[0], 0:pic.shape[1]][0]
bay = np.tile(BAYER, (pic.shape[0] // 4 + 1, pic.shape[1] // 4 + 1))[:pic.shape[0], :pic.shape[1]] + 0.5
plain = bay > yy / 34
w_ = np.array([int(wall_[i:i + 2], 16) / 255 for i in (1, 3, 5)], F)
pic = np.where((plain & mask)[..., None], w_, pic)
sheet = Sheet([(pic, mask)], 90)
kit.OWN.update(sheet.ink.values())
# ---- the land outside: belts whose ends meet, faster the nearer they are
x0, y0 = shot.spot(-WW - 0.1, WY + WH + 0.1, -1.2)
x1, y1 = shot.spot(WW + 0.1, WY - WH - 0.1, -1.2)
mx, my = (x0 + x1) / 2, (y0 + y1) / 2
GRS = ["#7AB0E0", "#A8D0EC", "#F0E0C8"] if DAY else ["#101848", "#243074", "#4A4C98"]
kit.OWN.update(GRS)
layers = [path(rect(-2000, -2000, 4000, 4000), wall_, 0.0, AT)] if False else []
hi = (y1 - y0) / 14
def blend(a, b, t):
    return "#%02X%02X%02X" % tuple(round(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (1, 3, 5))
for i in range(14):
    t = i / 13 * 2
    c = blend(GRS[min(int(t), 1)], GRS[min(int(t), 1) + 1], t - min(int(t), 1))
    kit.OWN.add(c)
    layers.append(path(rect(-2000 if False else round(x0 - 200, 1), round(y0 + i * hi - 0.5, 1), round(x1 - x0 + 400, 1), round(hi + 1, 1)), c, 0.02, AT))
W = 252
kit.OWN.update(["#F8F4FF", "#D8D4F0", "#FFF4C8", "#FFFFFF"])
r = np.random.RandomState(6)
if not DAY:
    for i in range(16):
        layers.append(pixels(["x"], {"x": "#FFFFFF"}, C * (0.6 + 0.4 * r.rand()), 0.03, AT, (round(r.uniform(x0, x1), 1), round(y0 + 90 * r.rand(), 1)), moves=[move("alpha", (4, 6, 8)[i % 3], 0.3, 1, 0.3, phase=round(r.rand(), 2))])) if i < 9 else None
    yq, xq = np.mgrid[-19:20, -19:20].astype(F)
    q = np.hypot(xq, yq)
    cr = np.min([np.hypot(xq - a, yq - b) - c for a, b, c in ((-7, -5, 4.5), (6, 4, 6), (8, -9, 3), (-4, 10, 3.5))], 0)
    layers.append(pixels(["".join("." if q[j, i] >= 19 else "b" if cr[j, i] < 0 else "a" for i in range(39)) for j in range(39)], {"a": "#F8F4FF", "b": "#D8D4F0"}, C, 0.04, AT, (round(mx + 42, 1), round(y0 + 62, 1))))
    layers += halo(AT, [(round(mx + 42, 1), round(y0 + 62, 1), 84)], "#C0C0FF", 0.30, every=12, depth=0.035, levels=4)
def belt(high, seed, kind, cols, foot, every, depth):
    yy, xx = np.mgrid[0:high, 0:W].astype(F)
    th = 2 * math.pi * xx / W
    r = np.random.RandomState(seed)
    ph = r.uniform(0, 6.28, 8)
    pc = np.zeros((high, W, 3), F)
    a, b, c_ = (np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], F) for h in cols[:3])
    ns = lambda s: 0.5 + sum(np.sin(th * k + ph[k % 8] + s * k + yy * (0.13 + 0.05 * k)) for k in (3, 5, 8, 13)) / 8
    if kind == "hill":
        line = high * 0.55 + high * 0.40 * sum(np.sin(th * k + ph[k]) / k for k in (1, 2, 3, 5)) / 2.0
        line = np.clip(line, 1, None)
        m = yy > line
        k = ns(1.0)
        pc = np.where((k > 0.56)[..., None], b, a)
        pc = np.where((yy - line < 1.5)[..., None], c_, pc)
    elif kind == "town":
        line = np.full((high, W), high - 9.0, F)
        m = yy > line
        pc[:] = a
        x = 4
        while x < W - 16:
            w, h = r.randint(10, 20), r.randint(9, 22)
            if r.rand() < 0.30:
                x += w; continue
            on = (xx >= x) & (xx < x + w) & (yy >= high - 9 - h)
            ro = (np.abs(xx - x - w / 2 + 0.5) < (yy - (high - 9 - h - w * 0.45)) * 1.15) & (yy < high - 9 - h) & (np.abs(xx - x - w / 2 + 0.5) < w / 2 + 1)
            pc[on], pc[ro] = b, c_
            m |= on | ro
            for wy in range(high - 9 - h + 3, high - 8, 6):
                for wx in range(x + 2, x + w - 2, 5):
                    if r.rand() < (0.35 if DAY else 0.55):
                        pc[wy:wy + 3, wx:wx + 2] = np.array([1.0, 0.82, 0.45] if not DAY else [0.55, 0.68, 0.80])
            x += w + r.randint(0, 6)
    else:                                                        # firs and round trees, one behind the other
        m = yy > high - 7
        pc[:] = a
        n = 26 if kind == "wood" else 9
        for i in sorted(range(n), key=lambda q: r.rand()):
            px, h = (i + r.uniform(0.1, 0.9)) * W / n, high * r.uniform(0.55, 0.96)
            dx = (xx - px + W / 2) % W - W / 2
            t = (yy - (high - h)) / h
            if kind == "wood" or i % 2:
                w = h * 0.27 * np.clip(t, 0, 1) * (0.62 + 0.38 * np.modf(np.clip(t, 0, 1) * 6.2)[0])
                on = (np.abs(dx) < w) & (t > 0) & (t < 1)
            else:
                on = ((dx / (h * 0.34)) ** 2 + ((t - 0.36) / 0.36) ** 2 + 0.25 * (ns(i) - 0.5) < 1) | ((np.abs(dx) < 1.6) & (t > 0.5) & (t < 1))
            lit = (dx < -0.10 * h * (0.3 + t)) ^ (chance(np.floor(xx), np.floor(yy), i) > 0.80)
            pc[on] = np.where(lit[..., None], c_, b)[on]
            m |= on
    s = Sheet([(pc, m)], 10)
    kit.OWN.update(s.ink.values())
    return dict(s.tile(s.rows(pc, m), C, depth, AT, (0, round(foot - high * C, 1)), (0.5, 0))[0], moves=[move("x", every, 0, -round(W * C, 3), ease="line")])
PAL = [("#8AB0D0", "#9CC0DC", "#B0D0E4"), ("#7AA088", "#A8806A", "#C86A50"), ("#5A9068", "#4A8058", "#7AB070"), ("#4A7A48", "#3A6A40", "#6AA050")] if DAY else [("#2E3A80", "#36448C", "#4A58A0"), ("#222C68", "#1C245A", "#2C3878"), ("#182050", "#131A44", "#28346C"), ("#0E1438", "#0A0F2C", "#1C2658")]
layers.append(belt(64, 3, "hill", PAL[0], y1 - 52, 24, 0.05))
layers.append(belt(48, 8, "town", PAL[1], y1 - 34, 12, 0.07))
layers.append(belt(40, 12, "wood", PAL[2], y1 - 10, 6, 0.09))
layers.append(belt(60, 17, "near", PAL[3], y1 + 12, 3, 0.12))
# wires that swing past from pole to pole
wc = "#3A4460" if DAY else "#070A20"
kit.OWN.add(wc)
span = 420
for k, dy in enumerate((0, 11)):
    d = "".join(f"M{i * span} 0Q{i * span + span / 2} 26 {(i + 1) * span} 0L{(i + 1) * span} 1.6Q{i * span + span / 2} 27.6 {i * span} 1.6Z" for i in range(-2, 3))
    layers.append(path(d, wc, 0.13, AT, (0, round(y0 + 92 + dy, 1)), moves=[move("x", 2, 0, -span, ease="line")]))
layers.append(path("".join(rect(i * span - 3, 0, 6, 400) + rect(i * span - 15, 6, 30, 3.4) for i in range(-2, 4)), wc, 0.13, AT, (0, round(y0 + 84, 1)), moves=[move("x", 2, 0, -span, ease="line")]))
layers = [l for l in layers if l]
# the wall around, beyond the picture, so that nothing looks out of it
layers += [path(rect(-2000, -3000, 4000, round(3000 - 240 * C + 3, 1)), wall_, 0.29, AT), *[path(rect(a, round(-240 * C, 1), 2000, 1400), wall_, 0.29, AT) for a in (round(-2000 - 214 * C, 1), round(214 * C, 1))]]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# shine on the glass, and light from outside that slides over the table
gc = "#FFFFFF" if DAY else "#C0C8FF"
kit.OWN.update([gc, "#FFE8B0"])
a0, b0 = shot.spot(-WW + 0.25, WY + WH - 0.06, -1.2)
a1, b1 = shot.spot(-WW + 0.10, WY - WH + 0.15, -1.2)
layers.append(path(f"M{a0 + 30:.1f} {b0:.1f}L{a0 + 62:.1f} {b0:.1f}L{a1 + 32:.1f} {b1 - 30:.1f}L{a1 + 8:.1f} {b1 - 30:.1f}Z", gc, 0.31, AT, alpha=0.09))
if not DAY:
    a, b = shot.spot(0.86, 1.2, -0.5)
    layers += halo(AT, [(round(a, 1), round(b, 1), 92)], "#FFC070", 0.42, (0.9, 1, 0.92, 1, 0.9), 6, 0.45, levels=4)
def wisp(place, n, high, every, size, seed):
    out = []
    a, b = shot.spot(*place)
    for i in range(n):
        rows = []
        for j in range(24):
            u = 5 + 3.0 * math.sin(j * 0.36 + seed + i * 1.7)
            w = 1.9 * math.sin(math.pi * (j + 0.7) / 24.5)
            rows.append("".join("x" if abs(k - u) < w * (0.75 + 0.5 * (BAYER[j % 4][k % 4] + 0.5)) else "." for k in range(12)))
        ph = round((i * 0.618 + seed) % 1, 3)
        out.append(pixels(rows, {"x": "#FFF4E4"}, C * size, 0.6, AT, (round(a + (i - n / 2 + 0.5) * 11, 1), round(b, 1)), (0.5, 1), moves=[move("y", every, 0, -high, phase=ph, ease="line"), move("x", every / 2, -4, 4, -4, phase=i * 0.4 % 1), move("scale", every, 0.7, 1.4, phase=ph, ease="line"), move("alpha", every, (0, 0), (0.25, 0.5), (0.6, 0.25), (1, 0), phase=ph)]))
    return out
kit.OWN.add("#FFF4E4")
layers += wisp((-0.5, 1.08, 0.02), 3, 56, 6, 1.0, 0.2)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=3.0)
