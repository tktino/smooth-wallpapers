"""Writes live.json: Three camels cross the dunes in front of a huge sun, with rugs, bags and one rider; the sand moves past them without an end. Run it after changing anything here, then tools/build.py."""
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

SKY_ = fade([(0, "#FFC890"), (0.4, "#E88A78"), (1, "#7A5AA8")]) if DAY else fade([(0, "#4A5AA0"), (1, "#141C50")])
AT = (0.5, 0.70)
C = 5 / 3
LIGHT = dict(sun=(0.42, 0.45, 0.72), warm="#FFDCA8" if DAY else "#B0C0FF", bright=1.10 if DAY else 0.62, cool="#C08AA8" if DAY else "#5060B8", dim=0.72)
FUR, HOOF, EYEM, RUG, BAGS, SADDLE, ROBEM, SKINM, SCARFM, STRAP, TASSEL = range(11)
VIEW = ((1.0, 1.9, 24), 25)


def shoot(parts, surf, box_, up, down, wide, sharp=4):
    s = Shot(AT, VIEW[0], 0, VIEW[1], up, down, wide=wide)
    a, b, _ = s.take(Scene(parts, surf, [box_], SKY_, **LIGHT), None, sharp)
    return a, b > 0.5, s.hold


def fur(p, n):
    x, y, z = p.T
    k = rough(x * 5, y * 5, z * 5, 3)
    c = mix(rgb("#B87A48"), rgb("#EAB87E"), np.clip(k * 1.4 - 0.15 + 0.25 * n[:, 1], 0, 1))
    da = ((x > 1.45) & (y > 2.65)) | ((np.abs(x) < 0.5) & (y > 2.3)) | ((x > 0.8) & (x < 1.6) & (y < 1.55))
    return np.where((da & (rough(x * 9, y * 4, z * 9, 2) > 0.42))[:, None], c * 0.72, c)


def body(load):
    def q(x, y, z):
        az = np.abs(z)
        b = melt(ball(x, y - 1.72, z, 1.02, 0.44, 0.40), ball(x + 0.02, y - 2.12, z, 0.46, 0.42, 0.27), 0.18)
        b = melt(b, ball(x - 0.80, y - 1.70, z, 0.40, 0.46, 0.33), 0.15)
        b = melt(b, ball(x + 0.82, y - 1.68, z, 0.40, 0.42, 0.36), 0.15)
        # the neck goes down and up again like an S
        ne = np.minimum(stick(x, y, z, (1.05, 1.72, 0), (1.52, 1.62, 0), 0.25, 0.19), np.minimum(stick(x, y, z, (1.52, 1.62, 0), (1.82, 2.10, 0), 0.19, 0.145), stick(x, y, z, (1.82, 2.10, 0), (1.90, 2.72, 0), 0.145, 0.125)))
        b = melt(b, ne, 0.10)
        he = np.minimum(ball(x - 1.98, y - 2.82, z, 0.23, 0.17, 0.145), stick(x, y, z, (2.05, 2.80, 0), (2.42, 2.68, 0), 0.125, 0.095))
        he = melt(he, ball(x - 2.46, y - 2.65, z, 0.10, 0.095, 0.085), 0.05)
        ea = ball(x - 1.83, y - 2.99, az - 0.11, 0.045, 0.085, 0.04)
        ta = np.minimum(stick(x, y, z, (-1.16, 1.85, 0), (-1.34, 1.30, 0), 0.04, 0.025), ball(x + 1.36, y - 1.20, z, 0.05, 0.13, 0.05))
        # the upper part of the legs belongs to the body
        th = np.minimum(stick(x, y, az, (0.78, 1.62, 0.20), (0.76, 1.22, 0.20), 0.20, 0.13), stick(x, y, az, (-0.82, 1.66, 0.22), (-0.80, 1.22, 0.21), 0.25, 0.15))
        yield np.min([melt(b, he, 0.08), ea, ta, th], 0) + 0.02 * (rough(x * 12, y * 12, z * 12, 2) - 0.5), FUR
        yield ball(x - 2.10, y - 2.87, az - 0.115, 0.038, 0.035, 0.03), EYEM
        yield np.min([np.maximum(np.abs(np.hypot(y - 2.72, z) - 0.115) - 0.018, np.abs(x - 2.33) - 0.022), stick(x, y, az, (2.33, 2.74, 0.115), (1.90, 2.86, 0.13), 0.016), stick(x, y, az, (2.30, 2.62, 0.09), (1.25, 2.02, 0.12), 0.012)], 0), STRAP
        # the rug over the hump
        w = np.hypot((y - 1.95) / 0.62, z / 0.45)
        yield np.maximum(np.maximum(np.abs(w - 1.0) - 0.07, np.abs(x) - 0.66), 1.42 - y + 0.03 * np.sin(x * 20)) * 0.42, RUG
        yield np.min([np.maximum(np.abs(x - u) - 0.035, np.maximum(np.abs(az - 0.46) - 0.03, np.abs(y - 1.34) - 0.09)) for u in (-0.60, -0.36, -0.12, 0.12, 0.36, 0.60)], 0), TASSEL
        if load == 0:
            yield np.min([ball(x - u, y - 1.85, az - 0.58, 0.27, 0.32, 0.19) for u in (-0.32, 0.32)], 0) + 0.015 * np.sin(y * 30), BAGS
            yield np.minimum(np.maximum(np.hypot(y - 2.62, z) - 0.17, np.abs(x) - 0.62), np.maximum(np.hypot(y - 2.86, z - 0.08) - 0.13, np.abs(x) - 0.5)), SADDLE
        elif load == 1:
            r = np.hypot(x, az - 0.62)
            yield np.min([np.maximum(np.hypot(x - u, az - 0.60) - np.interp(y, [1.42, 1.62, 2.05, 2.18, 2.30], [0.12, 0.22, 0.20, 0.08, 0.10]), np.abs(y - 1.86) - 0.44) for u in (-0.36, 0.36)], 0) * 0.8, BAGS
            yield np.minimum(box(x, y - 2.60, z, 0.40, 0.13, 0.24, 0.04), box(x - 0.05, y - 2.82, z, 0.28, 0.10, 0.20, 0.04)), SADDLE
        else:
            yield np.min([np.maximum(np.hypot(x, z) - 0.42, np.abs(y - 2.50) - 0.06), stick(x, y, z, (0.42, 2.45, 0), (0.52, 2.80, 0), 0.05), stick(x, y, z, (-0.40, 2.45, 0), (-0.50, 2.78, 0), 0.06)], 0), SADDLE
            # the rider: a long robe, a scarf around the head
            bo = np.maximum(np.hypot(x + 0.02, z * 1.1) - np.interp(y, [2.45, 2.75, 3.20, 3.36], [0.34, 0.24, 0.20, 0.08]), np.abs(y - 2.90) - 0.46)
            le = np.minimum(stick(x, y, az, (0.05, 2.58, 0.18), (0.48, 2.36, 0.36), 0.14, 0.12), stick(x, y, az, (0.48, 2.36, 0.36), (0.50, 1.92, 0.42), 0.12, 0.10))
            ar = np.minimum(stick(x, y, az, (0.0, 3.20, 0.20), (0.18, 2.90, 0.30), 0.09, 0.085), stick(x, y, az, (0.18, 2.90, 0.30), (0.50, 2.88, 0.12), 0.085, 0.075))
            yield np.min([melt(bo, le, 0.06), ar], 0), ROBEM
            yield np.min([ball(x - 0.06, y - 3.50, z, 0.13, 0.155, 0.13), ball(x - 0.56, y - 2.89, az - 0.10, 0.05), ball(x - 0.54, y - 1.84, az - 0.42, 0.10, 0.05, 0.05)], 0), SKINM
            sc = np.maximum(ball(x - 0.0, y - 3.55, z, 0.19, 0.18, 0.18), (x - 0.10) * 0.8 + (3.55 - y) * 0.4)
            sc = np.min([sc, ball(x + 0.16, y - 3.30, z, 0.10, 0.24, 0.17), np.maximum(np.abs(np.hypot(x, z) - 0.15) - 0.05, np.abs(y - 3.34) - 0.06)], 0)
            yield sc, SCARFM
    def f(p, n, m):
        x, y, z = p.T
        hue1, hue2 = (("#C83A48", "#F8C860"), ("#2A7AA0", "#F8E0B0"), ("#7A3A98", "#F8B850"))[load]
        base = np.stack([rgb(c) for c in ("#D09A60", "#3A2A24", "#120C10", hue1, ("#8A5A8A", "#D87A48", "#D87A48")[load], ("#4A8A7A", "#E8C890", "#8A4A30")[load], "#F4EADC", "#8A5638", "#3A6AB8", "#7A2838", hue2)])[m].copy()
        t = m == FUR
        base[t] = fur(p, n)[t]
        t = m == RUG
        a = np.arctan2(z, y - 1.95)
        u = np.abs(np.modf(np.abs(x * 3.2) + 0.5)[0] - 0.5) * 2
        v = np.abs(np.modf(np.abs(y * 3.2))[0] - 0.5) * 2
        c = np.where((u + v < 0.55)[:, None], rgb(hue2), np.where((np.abs(u + v - 0.95) < 0.13)[:, None], rgb("#FFF4E0"), rgb(hue1)))
        c = np.where((np.abs(np.abs(x) - 0.58) < 0.035)[:, None] | (y < 1.50)[:, None], rgb(hue2), c)
        base[t] = c[t]
        t = m == BAGS
        base[t & (np.modf(np.abs(y * 5))[0] < 0.18)] = rgb("#F8D898")
        t = (m == SADDLE) & (np.modf(np.abs(x * 5) + 0.2)[0] < 0.25)
        base[t] *= 0.7
        t = m == ROBEM
        base[t] *= (0.88 + 0.16 * np.sin(np.arctan2(z, x) * 9 + y * 3))[t][:, None]
        return dict(base=base, gloss=np.where(m == EYEM, 0.9, 0.05))
    return shoot(q, f, ((-1.55, 1.05, -0.95), (2.65, 3.82, 0.95)), 104, -25, 116)


N = 8
def legs(k):
    """Camels move both legs of one side together."""
    P = []
    for side in (-1, 1):
        ph = (k / N + (0.5 if side > 0 else 0)) % 1
        for hx, off in ((0.76, 0.06), (-0.80, 0.0)):
            t = (ph + off) % 1
            if t < 0.6:
                fx, fy = 0.42 - 0.84 * t / 0.6, 0.05
            else:
                s = (t - 0.6) / 0.4
                fx, fy = -0.42 + 0.84 * (s * s * (3 - 2 * s)), 0.05 + 0.26 * math.sin(math.pi * s)
            hip, foot = np.array([hx, 1.30]), np.array([hx + fx, fy + 0.06])
            d = foot - hip
            l = min(np.linalg.norm(d), 1.329)
            b = 0.665
            h = math.sqrt(max(b * b - l * l / 4, 0))
            nn = np.array([-d[1], d[0]]) / np.linalg.norm(d)
            way = 1 if hx > 0 else -1
            kn = hip + d / 2 + nn * h * (1 if (nn[0] > 0) == (way > 0) else -1)
            P.append((hip, kn, foot, side * 0.20))
    def q(x, y, z):
        d = h = None
        for hip, kn, foot, w in P:
            e = np.min([stick(x, y, z, (*hip, w), (*kn, w), 0.125, 0.080), ball(x - kn[0], y - kn[1], z - w, 0.10, 0.10, 0.095), stick(x, y, z, (*kn, w), (*foot, w), 0.075, 0.058)], 0)
            d = e if d is None else np.minimum(d, e)
            e = np.maximum(ball(x - foot[0] - 0.05, y - foot[1], z - w, 0.155, 0.085, 0.12), foot[1] - 0.06 - y)
            h = e if h is None else np.minimum(h, e)
        yield d, FUR
        yield h, HOOF
    def f(p, n, m):
        c = fur(p, n) * np.where(p[:, 2] < 0, 0.70, 1.0)[:, None]
        return dict(base=np.where((m == HOOF)[:, None], c * 0.62, c))
    return shoot(q, f, ((-1.5, -0.02, -0.4), (1.5, 1.45, 0.4)), 40, 3, 88)


BODY, LEGS = [body(k) for k in range(3)], [legs(k) for k in range(N)]
toys = Sheet([q[:2] for q in BODY + LEGS], 72)
kit.OWN.update(toys.ink.values())
layers = [] if DAY else [*stars(110, 8, 0.45)]
# the sun: huge, a little flat where the air is thick, with bands
R_ = 74 if DAY else 40
yy, xx = np.mgrid[-R_:R_ + 1, -R_:R_ + 1].astype(F)
q = np.hypot(xx, yy)
if DAY:
    t = (yy + R_) / (2 * R_)
    bay = np.tile(BAYER, (R_, R_))[:2 * R_ + 1, :2 * R_ + 1]
    k = np.clip((t * 4.2 + bay * 0.9), 0, 4).astype(int)
    rows = ["".join("abcde"[k[j, i]] if q[j, i] < R_ else "." for i in range(2 * R_ + 1)) for j in range(2 * R_ + 1)]
    ink = dict(zip("abcde", ("#FFF6D0", "#FFEDB0", "#FFE092", "#FFCE7C", "#FFB86C")))
else:
    cr = np.min([np.hypot(xx - a, yy - b) - c for a, b, c in ((-12, -8, 9), (10, 6, 12), (14, -16, 6), (-8, 18, 7), (-22, 8, 4))], 0)
    rows = ["".join("." if q[j, i] >= R_ else "b" if cr[j, i] < 0 else "a" for i in range(2 * R_ + 1)) for j in range(2 * R_ + 1)]
    ink = {"a": "#F4F0FF", "b": "#D4D0F0"}
kit.OWN.update(ink.values())
layers.append(pixels(rows, ink, C, 0.03, AT, (0, -128)))
layers += halo(AT, [(0, -128, 210 if DAY else 130)], "#FFD89A" if DAY else "#A0B0F0", 0.30, every=12, depth=0.02, levels=5)
# ---- dunes: sharp crests, one side in the light, the other in the shade; belts whose ends meet
W = 252
def dunes(high, seed, count, tall, cols, ripple):
    r = np.random.RandomState(seed)
    yy, xx = np.mgrid[0:high, 0:W].astype(F)
    top = np.full((high, W), 0.0, F)
    pic = np.zeros((high, W, 3), F)
    mask = np.zeros((high, W), bool)
    li, sh, dk = map(rgb, cols)
    wob = lambda a, b, s: sum(np.sin(2 * math.pi * (k * a / W) + s * k + b * (0.03 + 0.02 * k)) / k for k in (1, 2, 3)) / 1.8
    for i in range(count):
        px, h = (i + 0.5 + r.uniform(-0.25, 0.25)) * W / count, tall * r.uniform(0.65, 1.0)
        foot = high * (0.30 + 0.45 * i / max(count - 1, 1)) if count > 1 else high * 0.5
        w = W / count * r.uniform(1.0, 1.35)
        dx = (xx - px + W / 2) % W - W / 2
        up = np.where(dx < 0, np.exp(-(dx / (w * 0.62)) ** 2), np.clip(1 - dx / (w * 0.62), 0, 1) ** 1.25)
        line = foot - h * up + 1.2 * wob(xx, 0, seed + i)
        on = yy > line
        # the crest runs down towards us in a curve
        cx = 0.10 * w * np.sin((yy - (foot - h)) / h * 1.9) + (yy - foot + h) * 0.42
        shade = dx > cx + 1.4 * np.sin(yy * 0.35 + i)
        e = np.clip((yy - line) / (h * 1.3), 0, 1)
        gr = rough(xx * 0.10 + 7 * i, yy * 0.25, seed, 3) if False else 0.5 + 0.25 * wob(xx * 3 // 1, yy * 5, seed)
        rip = 0.5 + 0.5 * np.sin(yy * (1.55 - 0.7 * e) + 2.2 * wob(xx * 2, yy * 2, seed + 1) + dx * 0.10)
        a = li * (1 - 0.28 * e[..., None]) * (1 - ripple * 0.16 * (rip > 0.72)[..., None])
        b = sh * (1 - e[..., None]) + dk * e[..., None]
        b = b * (1 - ripple * 0.10 * (rip > 0.78)[..., None])
        c = np.where(shade[..., None], b, a)
        c = np.where((~shade & (np.abs(yy - line) < 1.6))[..., None], np.minimum(li * 1.12, 1), c)
        pic[on], mask[on] = c[on], True
    return np.clip(pic, 0, 1) ** (1 / 2.2), mask


COLS = [("#F0A088", "#C87888", "#D88C88"), ("#F09468", "#A85870", "#C06C68"), ("#F08E50", "#963E58", "#A84C50")] if DAY else [("#4C5CA0", "#364488", "#40509A"), ("#4450A0", "#283474", "#303C80"), ("#4A58A8", "#1E2860", "#283474")]
def belt(high, seed, count, tall, cols, y, every, depth, ripple=1.0):
    p, m = dunes(high, seed, count, tall, cols, ripple)
    s = Sheet([(p, m)], 12)
    kit.OWN.update(s.ink.values())
    return dict(s.tile(s.rows(p, m), C, depth, AT, (0, y), (0.5, 0))[0], moves=[move("x", every, 0, -round(W * C, 3), ease="line")])
layers.append(belt(66, 5, 4, 34, COLS[0], -92, 24, 0.08, 0.5))
layers.append(belt(76, 9, 3, 40, COLS[1], -62, 12, 0.16, 0.8))
# ---- the track they walk on: a long low dune
GY = 26
yy, xx = np.mgrid[0:150, 0:W].astype(F)
line = 16 + 2.2 * np.sin(2 * math.pi * xx / W) + 1.2 * np.sin(2 * math.pi * 3 * xx / W + 1)
m = yy > line
wv = lambda k, s: np.sin(2 * math.pi * k * xx / W + s)
rip = np.sin((yy - line) * np.interp(yy, [16, 60, 150], [1.5, 0.75, 0.42]) + 2.0 * wv(2, 0.4) + 1.2 * wv(5, yy[..., None][..., 0] * 0.03))
big = 0.5 + 0.5 * np.sin(2 * math.pi * 2 * xx / W + yy * 0.035 + 0.8 * wv(3, 1))
li, sh, dk = map(rgb, COLS[2])
t = np.clip((yy - line) / 110, 0, 1)[..., None]
c = li * (1 - 0.45 * t) + sh * 0.45 * t
c = np.where((big > 0.62)[..., None], c * 0.86 + sh * 0.14, c)
c = np.where((rip > 0.45)[..., None], c * 0.80 + sh * 0.20, np.where((rip < -0.72)[..., None], np.minimum(c * 1.08, 1), c))
c = np.where((yy - line < 2)[..., None], np.minimum(li * 1.15, 1), c)
c = np.clip(c, 0, 1) ** (1 / 2.2)
s = Sheet([(c, m)], 16)
kit.OWN.update(s.ink.values())
speed = 6                                                        # seconds for the whole belt: as fast as they walk
STEP = 0.84 * 25 * C / 0.6                                       # what a camel covers in one round of its legs
walk = 1.0 * STEP / (W * C) * speed
walk = speed / round(speed / walk) if walk < speed else speed
layers.append(dict(s.tile(s.rows(c, m), C, 0.30, AT, (0, GY - 16 * C - 6), (0.5, 0))[0], moves=[move("x", speed * 2, 0, -round(W * C, 3), ease="line")]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(c[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
layers.append(path(rect(-2000, GY - 6 + 134 * C - 4, 4000, 2000), low, 0.30, AT))
# ---- the camels
PACE = 24 / round(24 / (2 * walk))
sc_ = "#8A3850" if DAY else "#161E54"
kit.OWN.update([sc_, "#7A2838"])
SH = ["....xxxxxxxxxxxxxxxxxxxxxx....", ".xxxxxxxxxxxxxxxxxxxxxxxxxxxx.", "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxx", "..xxxxxxxxxxxxxxxxxxxxxxxxxx.."]
rl = [toys.rows(*q[:2]) for q in LEGS]
rb = [toys.rows(*q[:2]) for q in BODY]
for i, (x, y, load, ph) in enumerate(((-128, -2, 0, 0.35), (-8, 1, 1, 0.0), (112, 5, 2, 0.62))):
    size = C
    layers.append(pixels(SH, {"x": sc_}, C * 2.3, 0.35, AT, (x - 6, GY + y + 2), alpha=0.45))
    for k in range(N):
        layers.append(lone(rl[k], toys.ink, size, 0.40, AT, (x, GY + y), LEGS[k][2], moves=[takes_turns(PACE, N, k, ph)]))
    layers.append(lone(rb[load], toys.ink, size, 0.41, AT, (x, GY + y), BODY[load][2], moves=[move("y", PACE / 2, 0, -2.2, 0, phase=ph), move("turn", PACE, -0.7, 0.7, -0.7, phase=ph)]))
# sand that the wind carries
r = np.random.RandomState(8)
gc = "#FFE0A8" if DAY else "#8A98E0"
kit.OWN.add(gc)
for i in range(9):
    ph = round(r.rand(), 3)
    layers.append(pixels(["x" * int(r.randint(3, 8))], {"x": gc}, C, 0.5, AT, (0, round(GY + r.uniform(-16, 170), 1)), moves=[move("x", (4, 6, 8)[i % 3], 230, -230, phase=ph, ease="line"), move("y", 4, 0, -5, 0, phase=ph), move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.2, 0.6), (0.8, 0.6), (1, 0), phase=ph)]))
GR = ["#6A4A98", "#C06A88", "#F09A78", "#FFCC90"] if DAY else ["#0A1034", "#1C2660", "#384890", "#5468B0"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.30, 0.50, 0.62], L, still=1.0)
