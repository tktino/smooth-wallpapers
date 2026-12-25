"""Writes live.json: In the front row: hands in the air, moving beams of light, a band on the stage. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#3A1A5A"), (1, "#120A2A")])
LIGHT = dict(sun=(-0.20, 0.75, 0.62), warm="#FFD8F0", bright=1.1 if not DAY else 1.7, cool="#9A5AE8" if not DAY else "#D8B8F8", dim=1.0)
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

shot = Shot((0.5, 0.80), (0, 2.3, 13), 0, 42, 190, 92, wide=440)
STAGE, WALLM, AMP, CONE, TRUSS, LAMP, SCREEN, DRUM, SKIND, CYM, RISER = range(11)


def parts(x, y, z):
    yield np.maximum(box(x, y - 0.55, z + 3.2, 9, 0.55, 2.6, 0.02), -9), STAGE
    yield box(x, y - 1.45, z + 4.7, 1.25, 0.35, 0.95, 0.03), RISER
    yield z + 6.0, WALLM
    for s in (-1, 1):
        for i, h in enumerate((0, 1)):
            X = x - s * 2.65
            Y = y - 1.10 - 0.62 - h * 1.26
            yield box(X, Y, z + 4.6, 0.60, 0.60, 0.40, 0.05), AMP
            yield np.min([np.maximum(np.hypot(np.abs(X) - 0.28, np.abs(Y) - 0.27) - 0.23, np.abs(z + 4.24 + 0.10 * np.clip(np.hypot(np.abs(X) - 0.28, np.abs(Y) - 0.27) / 0.23, 0, 1)) - 0.06)], 0) * 0.8, CONE
    # the bridge with the lamps
    a = np.abs(np.modf(np.abs(x * 1.4 + 40))[0] - 0.5) / 1.4
    t = np.minimum(np.hypot(np.abs(y - 5.05) - 0.22, z + 3.6) - 0.045, np.maximum(np.abs((np.abs(np.modf(np.abs(x * 1.1 + 40))[0] - 0.5) / 1.1 * 2 - 0.45) * 0.6 + (y - 5.05) * 0.0) * 0 + np.hypot(np.abs(np.modf(np.abs(x * 1.8 + 40))[0] - 0.5) / 1.8, z + 3.6) - 0.03, np.abs(y - 5.05) - 0.22))
    yield np.maximum(t, np.abs(x) - 5.4), TRUSS
    k = np.clip(np.round(x / 1.05), -4, 4) * 1.05
    yield np.maximum(np.hypot(x - k, z + 3.45) - 0.17 - 0.08 * np.clip(4.62 - y, -0.2, 0.3), np.abs(y - 4.56) - 0.20), LAMP
    # drums on the riser
    X, Z = x, z + 4.4
    d = np.maximum(np.hypot(X, y - 2.22) - 0.43, np.abs(Z - 0.28) - 0.28)
    d = np.minimum(d, np.maximum(np.hypot(np.abs(X) - 0.36, Z) - 0.20, np.abs(y - 2.83) - 0.14))
    d = np.minimum(d, np.maximum(np.hypot(np.abs(X) - 0.82, Z - 0.05) - 0.25, np.abs(y - 2.25) - 0.22))
    yield d, DRUM
    yield np.min([np.maximum(np.hypot(np.abs(X) - 0.95, Z + 0.1) - 0.32, np.abs(y - 3.22 - 0.12 * (np.abs(X) - 0.95)) - 0.015), stick(np.abs(X), y, Z, (0.95, 1.8, -0.1), (0.95, 3.2, -0.1), 0.018)], 0), CYM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A4A6E", "#3A2A5A", "#2E2A3A", "#4A4658", "#8A8CA8", "#4A4C60", "#FFFFFF", "#E8304A", "#E8B48C", "#F0C850", "#2A2436")])[m].copy()
    s = m == STAGE
    base = np.where((s & (n[:, 1] > 0.5) & (np.modf(np.abs(z * 3 + 40))[0] < 0.08))[:, None], base * 0.6, base)
    fr = s & (n[:, 2] > 0.5)
    base = np.where(fr[:, None], np.where((np.modf(np.abs(x * 2.2 + 40))[0] < 0.1)[:, None], rgb("#1E162E"), rgb("#33284A")), base)
    w = m == WALLM
    r = np.hypot(x, (y - 3.4))
    ray = np.modf(np.abs(np.arctan2(y - 3.4, x) / 6.28319 * 24 + 24))[0] < 0.5
    c = np.where(ray[:, None], rgb("#D83A8A"), rgb("#6A2AB0")) * np.exp(-(r / 3.4) ** 2)[:, None] + rgb("#2A1648")
    c = np.where((np.abs(r - 1.55) < 0.06)[:, None], rgb("#FFC8E8"), c)
    c = c * np.where((np.modf(np.abs(x * 5 + 40))[0] < 0.18) | (np.modf(np.abs(y * 5 + 40))[0] < 0.18), 0.72, 1.0)[:, None]   # it is made of small lamps
    base = np.where(w[:, None], c, base)
    a = m == AMP
    base = np.where((a & (n[:, 2] > 0.7))[:, None], base * (0.8 + 0.5 * ((np.floor(x * 24) + np.floor(y * 24)) % 2))[:, None], base)
    d = m == DRUM
    hd = d & (n[:, 2] > 0.7) & (np.hypot(x, y - 2.22) < 0.38)
    base = np.where(hd[:, None], np.where((np.hypot(x, y - 2.22) < 0.17)[:, None], rgb("#F8C840"), rgb("#FFF4E8")), base)
    base = np.where((d & (n[:, 1] > 0.8))[:, None], rgb("#FFF4E8"), base)
    e = np.zeros((len(x), 3), F)
    e = np.where(w[:, None], c * (0.75 if not DAY else 0.35), e)
    e = np.where(((m == LAMP) & (n[:, 1] < -0.5))[:, None], rgb("#FFF0FF") * 2, e)
    return dict(base=base, gloss=np.where((m == CYM) | d, 0.4, 0.08), emit=e)


pic, cover, _ = shot.take(Scene(parts, surface, [((-9, 0, -6.2), (9, 5.4, -0.4))], SKY_, lamps=[((0, 4.2, -2.6), "#FF7AC0", 5), ((-3, 4.0, -2.4), "#5AA8FF", 4), ((3, 4.0, -2.4), "#FFB04A", 4)], **LIGHT))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 2, 34, "#1A0E34" if not DAY else "#6A9AD8")
# ---- the band: three people made only for this stage, in three pictures each
SKN, HAIR, TOP, TRS, SHOE, INS, DARK, WOODM = range(8)


def player(kind, k):
    t = 6.28319 * k / 3
    s1, c1 = math.sin(t), math.cos(t)
    def q(x, y, z):
        b = 0.035 * abs(s1) if kind != 2 else 0
        Y = y - b
        sw = 0.05 * s1
        d = stick(x, Y, z, (0.0, 0.95, 0), (sw, 1.42, 0), 0.165, 0.185)
        yield d, TOP
        yield np.min([stick(x, y, z, (s * 0.10, 0.95 + b, 0), (s * (0.17 + 0.05 * (kind == 0)), 0.50, 0.08), 0.105, 0.085) for s in (-1, 1)] + [stick(x, y, z, (s * (0.17 + 0.05 * (kind == 0)), 0.50, 0.08), (s * 0.20, 0.10, 0), 0.085, 0.065) for s in (-1, 1)], 0), TRS
        yield np.min([ball(x - s * 0.21, y - 0.06, z - 0.06, 0.085, 0.065, 0.15) for s in (-1, 1)], 0), SHOE
        hx, hy = sw * 1.5, 1.74 + 0.02 * c1
        yield np.minimum(ball(x - hx, Y - hy, z, 0.125, 0.150, 0.13), stick(x, Y, z, (sw, 1.45, 0), (hx, 1.66, 0), 0.055)), SKN
        long = 0.20 if kind == 0 else 0.05
        h = np.maximum(ball(x - hx, Y - hy - 0.03, z + 0.02, 0.155, 0.160, 0.155), (z - 0.055) - 0.9 * np.clip(Y - hy - 0.02, 0, 1))
        h = np.minimum(h, np.maximum(ball(x - hx - 0.05 * s1, Y - hy + long, z + 0.06, 0.155, 0.17 + long * 0.5, 0.09), -9))
        yield h, HAIR
        if kind == 0:                                            # sings into the microphone, one arm up
            yield np.min([stick(x, Y, z, (-0.19 + sw, 1.38, 0), (-0.30, 1.16, 0.20), 0.055, 0.045), stick(x, Y, z, (-0.30, 1.16, 0.20), (-0.05, 1.52, 0.24), 0.045, 0.038), stick(x, Y, z, (0.19 + sw, 1.38, 0), (0.42, 1.62 + 0.05 * c1, 0), 0.055, 0.045), stick(x, Y, z, (0.42, 1.62 + 0.05 * c1, 0), (0.50 + 0.05 * s1, 1.98, 0.05), 0.045, 0.045)], 0), SKN
            yield np.minimum(stick(x, Y, z, (-0.05, 1.52, 0.24), (0.0, 1.66, 0.17), 0.026, 0.045), stick(x, y, z, (0.34, 0.02, 0.26), (0.30, 1.5, 0.26), 0.016)), DARK
        elif kind == 1:                                          # guitar
            gx, gy = 0.10, 1.06
            u, v = spin(x - gx, Y - gy, 22)
            body = np.maximum(np.minimum(np.hypot((u - 0.13) / 0.98, v) - 0.17, np.hypot(u + 0.12, v) - 0.145), np.abs(z - 0.22) - 0.045)
            yield body, INS
            yield np.minimum(np.maximum(np.maximum(np.abs(v) - 0.024, np.abs(u + 0.55) - 0.40), np.abs(z - 0.265) - 0.018), np.maximum(np.maximum(np.abs(v) - 0.05, np.abs(u + 1.0) - 0.075), np.abs(z - 0.255) - 0.018)), WOODM
            yield np.min([stick(x, Y, z, (0.19 + sw, 1.38, 0), (0.42, 1.10, 0.12), 0.055, 0.045), stick(x, Y, z, (0.42, 1.10, 0.12), (0.20, 1.10 + 0.06 * s1, 0.30), 0.045, 0.040), stick(x, Y, z, (-0.19 + sw, 1.38, 0), (-0.45, 1.12, 0.12), 0.055, 0.045), stick(x, Y, z, (-0.45, 1.12, 0.12), (-0.50 + 0.04 * c1, 1.30, 0.28), 0.045, 0.040)], 0), SKN
        else:                                                    # drums: sits behind them, sticks go up and down
            for s in (-1, 1):
                h_ = 1.34 + 0.22 * math.sin(t + (0 if s > 0 else 3.14))
                yield np.min([stick(x, Y, z, (s * 0.19, 1.38, 0), (s * 0.36, 1.14, 0.14), 0.055, 0.045), stick(x, Y, z, (s * 0.36, 1.14, 0.14), (s * 0.36, h_, 0.34), 0.045, 0.038)], 0), SKN
                yield stick(x, Y, z, (s * 0.36, h_, 0.34), (s * 0.22, h_ + 0.20, 0.50), 0.018), WOODM
    C1 = [("#E8B48C", "#F05AA0", "#F8D048", "#2A2A48"), ("#8A5A3E", "#2A1A2A", "#48C8E0", "#3A3048"), ("#F0C8A0", "#F09A3A", "#8AE07A", "#2A3A5A")][kind]
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in (C1[0], C1[1], C1[2], C1[3], "#FFFFFF", "#F0483E", "#1E1A28", "#E8C088")])[m].copy()
        base = np.where(((m == INS) & (np.hypot(x - 0.10, y - 1.06) < 0.07))[:, None], rgb("#FFF4E0"), base)
        return dict(base=base, gloss=np.where(m == INS, 0.5, 0.06))
    return Scene(q, f, [((-1.2, 0, -0.35), (0.8, 2.15, 0.65))], SKY_, sun=(0.3, 0.7, 0.6), warm="#FFE0F4", bright=1.15, cool="#B07AF0", dim=0.85)


ms = Shot(shot.at, (0, 1.6, 15), 0, 44, 98, 3, wide=112)
BAND = [[ms.take(player(i, k), None, 3)[:2] for k in range(3)] for i in range(3)]
BAND = [[(a, b > 0.45) for a, b in r] for r in BAND]


# ---- the people in front: only their dark shapes with a colored edge
def crowd_(seed, n, big):
    W, H, k = 240, 96, 3
    yy, xx = (np.mgrid[0:H * k, 0:W * k].astype(F) + 0.5) / k
    r = np.random.RandomState(seed)
    d = np.full(xx.shape, 99.0, F)
    wrap = lambda u: (u + W * 1.5) % W - W / 2                     # the row of people closes to a ring
    line = lambda a, b, r0, r1: stick(wrap(xx - a[0]) + a[0], yy, 0 * xx, (a[0], a[1], 0), (b[0], b[1], 0), r0, r1)
    for i in range(n):
        cx = (i + 0.5) * W / n + r.uniform(-4, 4)
        hy = 58 + r.uniform(-6, 6)
        b = big * r.uniform(0.9, 1.1)
        d = np.minimum(d, np.hypot(wrap(xx - cx) / 0.88, yy - hy) - 8.5 * b)
        d = np.minimum(d, np.hypot(wrap(xx - cx) / 1.0, np.maximum(0, hy + 12 * b - yy) * 1.2) - 15 * b + 99 * (yy < hy + 3))
        if r.rand() < 0.6:
            d = np.minimum(d, np.hypot(wrap(xx - cx) / 1.0, yy - hy - 5) - 9.0 * b)   # longer hair
        for s in (-1, 1):
            if r.rand() < 0.62:
                el = (cx + s * r.uniform(13, 18) * b, hy + r.uniform(-8, 2))
                ha = (el[0] + s * r.uniform(-7, 3), el[1] - r.uniform(16, 26) * b)
                d = np.minimum(d, np.minimum(line((cx + s * 11 * b, hy + 15 * b), el, 4.4 * b, 3.5 * b), line(el, ha, 3.5 * b, 2.8 * b)))
                d = np.minimum(d, np.hypot(wrap(xx - ha[0]), yy - ha[1] + 1.5) - 3.7 * b)
                for q in range(4):
                    a = -1.57 + (q - 1.5) * 0.30
                    if q in (0, 3) or r.rand() < 0.55:
                        d = np.minimum(d, line((ha[0], ha[1] - 2), (ha[0] + 9 * b * math.cos(a), ha[1] - 2 + 9 * b * math.sin(a)), 1.35 * b, 1.0 * b))
    gy, gx = np.gradient(d)
    lit = 0.75 * np.clip((d + 1.9) / 1.9, 0, 1) ** 1.5 * np.clip(0.35 - gy * 3 * 0.5 + 0.3 * np.sin(xx / W * 6.28319 * 2), 0, 1)
    on = d < 0
    c = mix(rgb("#160C28"), np.where((np.sin(xx / W * 6.28319 + seed) > 0)[..., None], rgb("#F070C0"), rgb("#5AB0F8")), np.clip(lit * 1.5, 0, 1))
    m = on.reshape(H, k, W, k).mean((1, 3))
    return np.clip((c * on[..., None]).reshape(H, k, W, k, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None], 0, 1) ** (1 / 2.2), m > 0.5


CR = [crowd_(3, 7, 1.0), crowd_(8, 6, 1.18)]
sheet = Sheet([(pic, mask)], 89, (wall_,))
toys = Sheet([q for r in BAND for q in r], 60)
folk_ = Sheet(CR, 24)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values(), *folk_.ink.values()])
C = shot.cell
kit.OWN.add("#241638" if not DAY else "#4A3868")
layers = [shot.under("#241638" if not DAY else "#4A3868", 0.19, start=-20), *shot.cut(sheet, sheet.rows(pic, mask), 0.2)]
for i, (u, v, w) in enumerate(((-0.95, 1.10, -2.4), (1.15, 1.10, -2.6), (0.0, 1.78, -5.1))):
    x, y = shot.spot(u, v, w)
    kk = 13 / (13 - w) * (15 / 13)
    cc = max(1.0, round(C * 42 / 44 * (13 / (13 - w)) * 1.12, 3))
    RW = [toys.rows(*q) for q in BAND[i]]
    same, rest = common(RW)
    sprite_ = [lone(same, toys.ink, cc, 0.30, shot.at, (round(x, 1), round(y, 1)), ms.hold)] + [lone(r, toys.ink, cc, 0.30, shot.at, (round(x, 1), round(y, 1)), ms.hold, moves=[takes_turns((1.5, 1.5, 0.75)[i], 3, q)]) for q, r in enumerate(rest)]
    layers += sprite_
# beams of light that swing over the stage, scattered so that no hard edge shows
BC = ["#FF6AC0", "#5AB8FF", "#FFC04A", "#A86AFF"]
kit.OWN.update(BC)
for i in range(7):
    h, w = 112, 44
    rows = ["".join("x" if BAYER[j % 4, k % 4] + 0.5 < 0.80 * (1 - 0.85 * j / h) * np.clip(1.6 - 1.7 * abs(k - w / 2 + .5) / (3 + (w / 2 - 3) * j / h), 0, 1) else "." for k in range(w)) for j in range(h)]
    x, y = shot.spot(-3.15 + 1.05 * i, 4.4, -3.45)
    a = (18, -14, 22, -20, 14, -22, 16)[i]
    layers.append(about(dict(pixels(rows, {"x": BC[i % 4]}, 2.1, 0.5, shot.at, (round(x, 1), round(y, 1)), (0.5, 0.0), moves=[move("turn", (6, 8, 12)[i % 3], a, -a, a, phase=i * 0.27 % 1), move("alpha", (3, 4, 6)[i % 3], *((0.62, 0.25, 0.62) if not DAY else (0.30, 0.10, 0.30)), phase=i * 0.4 % 1)]), _glow="fire")))
for j, (y, every, dx) in enumerate(((16, 1.5, 0), (74, 1.5, 40))):
    c = round(C * (1.0 + 0.12 * j), 3)
    layers += [dict(l_, moves=[move("y", every, 0, -7 - 2 * j, 0, phase=0.5 * j), move("x", 6, -4, 4, -4, phase=0.3 * j)]) for l_ in [folk_.tile(folk_.rows(*CR[j]), c, 0.6 + 0.2 * j, shot.at, (dx, y - 34), (0.5, 0))[0]]]
# small paper pieces that float down
PC = ["#FFD84A", "#FF7AB8", "#6AD8FF", "#FFFFFF"]
kit.OWN.update(PC)
for i in range(16):
    t = (i * 0.618) % 1
    layers.append(pixels(["xx", "xx"], {"x": PC[i % 4]}, C * 1.0, 0.55, shot.at, (round(-180 + 360 * ((i * 0.382 + 0.1) % 1), 1), -170), moves=[move("y", 8, 0, 90, 190, phase=t), move("x", 8, 0, 16, -8, 10, phase=t), move("turn", 8, 0, 200, 90, 360, phase=t), move("alpha", 8, (0, 0), (0.08, 1), (0.85, 1), (1, 0), phase=t)]))
kit.OWN.add("#160C28")
write(__file__, fit([*layers, shot.under("#160C28", 0.79, start=125)]), [wall_, wall_], [0, 1], L, still=1.0)
