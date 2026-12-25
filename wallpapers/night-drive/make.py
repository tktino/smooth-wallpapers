"""Writes live.json: A road into a striped sun: two rows of palms, hills of light and a grid that never ends. Run it after changing anything here, then tools/build.py."""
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
def moonlit(sh, by=(0.52, 0.58, 0.86)):
    """The colors of a small picture by night."""
    if not DAY:
        sh.ink = {k: "#%02X%02X%02X" % tuple(int(int(v[i:i + 2], 16) * f) for i, f in zip((1, 3, 5), by)) for k, v in sh.ink.items()}
    return sh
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
L = 24
SKY_ = fade([(0, "#FF9A8A"), (0.35, "#E070B0"), (1, "#7A4AB8")]) if DAY else fade([(0, "#C83A9A"), (0.35, "#5A2A98"), (1, "#141048")])
LIGHT = dict(sun=(0.05, 0.30, -0.95), warm="#FFB090" if DAY else "#FF6AB8", bright=0.95 if DAY else 0.75, cool="#A890F0" if DAY else "#5A48C0", dim=0.80)
AT = (0.5, 0.60)
C = 5 / 3
W = 372
BLACK = "#0A0620"
# ---- far away: the sun behind the hills
H0 = 150
yy, xx = np.mgrid[0:H0, 0:W].astype(F)
cx, cy, R = W / 2, 88, 66
d = np.hypot(xx - cx, yy - cy)
f = np.clip((yy - cy + R) / (2 * R), 0, 1)
sunc = np.stack([np.interp(f, [0, 0.45, 1], [rgb(c)[i] for c in ("#FFF08A", "#FF9A5A", "#FF4A9A")]) for i in range(3)], -1)
gap = np.zeros_like(d, bool)
for i in range(7):
    a = cy + 2 + i * 10
    gap |= (yy >= a) & (yy < a + 1.5 + i * 0.9)
sunm = (d < R) & ~gap
pic = np.zeros((H0, W, 3), F)
cov = sunm.copy()
pic[sunm] = sunc[sunm]
def ridge(seed, base, amp, k):
    x = np.arange(W)
    v = rough(x / 30 + seed, seed, 0.0, 5)
    side = 0.35 + 0.65 * np.clip(np.abs(x - W / 2) / 130, 0, 1)
    return base - amp * np.clip(v * 2 - 0.55, 0.05, 2) * side
for s, base, amp, a, b, lit in (((3.0, 146, 60, "#C86AB0", "#F0A0B8", "#FFD0C0"), (9.0, 149, 34, "#8A4A98", "#C870A8", "#FFB0B8")) if DAY else ((3.0, 146, 60, "#3A1E78", "#6A2E98", "#F04AB0"), (9.0, 149, 34, "#1E1250", "#3E1E78", "#4AD8F0"))):
    e = ridge(s, base, amp, 0)
    m = yy > e[None, :]
    slope = np.gradient(e)
    rel = rough(xx / 11 + (yy - e) * 0.05, (yy - e) / 15, s, 4) + 0.35 * np.sign(slope)[None, :] * np.clip(1 - (yy - e) / 40, 0, 1) * 0.5
    c = mix(rgb(a), rgb(b), np.clip(rel * 1.6 - 0.35, 0, 1))
    c = np.where(((yy - e) < 1.3)[..., None], rgb(lit), c)
    pic = np.where(m[..., None], c, pic)
    cov |= m
out = np.clip(pic, 0, 1) ** (1 / 2.2)
fsheet = Sheet([(out, cov)], 40)
kit.OWN.update(fsheet.ink.values())
full = fsheet.rows(out, cov)
layers = fsheet.cut([r[110:262] for r in full[:92]], C, 0.05, AT, (0, round(-(H0 - 92) * C, 2)), (0.5, 1)) + fsheet.cut(full[92:], C, 0.05, AT, (0, 0), (0.5, 1))
# ---- the ground: dark, with a road; its lines of light come towards us
DEEP = 330
HZ = 0
yy, xx = np.mgrid[0:200, 0:W].astype(F)
z = 26 / (yy + 1.2)                                              # how far away a pixel row is
X = (xx - W / 2 + 0.5) * z / 26
g = mix(rgb("#7A3A90"), rgb("#E878A8"), np.clip(1 - yy / 26, 0, 1)) if DAY else mix(rgb("#120A38"), rgb("#7A2A8A"), np.clip(1 - yy / 26, 0, 1))
k = np.abs(np.modf(np.abs(X / 0.62 + 200.5))[0] - 0.5) * 0.62
line = (k * 26 / z < 0.72) & (np.abs(X) > 1.3)
gl = rgb("#FFB0D8" if DAY else "#FF4AC0")
g = np.where((line & (yy > 1))[..., None], mix(gl, g, np.clip(yy / 2 * 0 + np.clip(6 - yy, 0, 6) / 6, 0, 1)), g)
road = np.abs(X) < 1.24
asph = mix(rgb("#4A3A68"), rgb("#6A5280"), rough(xx / 5, yy / 2, 0.0, 2)) if DAY else mix(rgb("#0E0A28"), rgb("#1E1640"), rough(xx / 5, yy / 2, 0.0, 2))
asph = asph + gl * (np.exp(-(X / 0.40) ** 2) * np.clip(1 - yy / 170, 0, 1) * 0.30 * (0.7 + 0.6 * rough(xx / 9, yy / 1.5, 3.0, 2)))[..., None]
g = np.where(road[..., None], asph, g)
g = np.where((np.abs(np.abs(X) - 1.27) < 0.045)[..., None], rgb("#FFF0C8" if DAY else "#5AF0FF"), g)
out = np.clip(g, 0, 1) ** (1 / 2.2)
gm = np.ones(out.shape[:2], bool)
gsheet = Sheet([(out, gm)], 26)
kit.OWN.update(gsheet.ink.values())
side = np.abs(X) >= 1.27
layers += gsheet.cut(gsheet.rows(out, side), C, 0.10, AT, (0, 0), (0.5, 0))
# lines across, and the dashes in the middle of the road: 1/z on their way
GLN = "#FFB0D8" if DAY else "#FF4AC0"
DSH = "#FFF0C8" if DAY else "#FFE86A"
kit.OWN.update([GLN, DSH])
zs = [6.0 * (1 - j / 12) + 0.115 * (j / 12) for j in range(13)]
yk = [round((26 / q - 1.2) * C, 2) for q in zs]
yk = [max(2, v) for v in yk]
for i in range(9):
    ph = i / 9
    for s in (-1, 1):                                            # left and right of the road, so that the road stays free
        pass
    layers.append(path(rect(-600, -0.8, 1200, 1.6), GLN, 0.11, AT, moves=[move("y", 6, *yk, phase=ph, ease="line"), move("alpha", 6, (0, 0), (0.25, 0.5), (0.5, 0.9), (0.99, 0.9), (1, 0), phase=ph)]))
# the road covers those lines again
rr = np.where((np.abs(X) < 1.315)[..., None], out, 0)
rm = np.abs(X) < 1.36
layers += gsheet.cut(gsheet.rows(out, rm), C, 0.12, AT, (0, 0), (0.5, 0))
for i in range(8):
    ph = i / 8
    top = 60
    # a dash is as long as the way between two of its ends: drawn once, big, and made smaller far away
    layers.append(pixels(["".join("d" if abs(a - 7) <= 3 + 4 * b / 34 else "." for a in range(15)) for b in range(34)], {"d": DSH}, C, 0.13, AT, (0, 0), (0.5, 0.5), moves=[move("y", 6, *yk, phase=ph, ease="line"), move("scale", 6, *[round(max(0.02, (v / C) / 150), 3) for v in yk], phase=ph, ease="line"), move("alpha", 6, (0, 0), (0.3, 0.7), (0.99, 1), (1, 0), phase=ph)]))
# ---- palms that pass by on both sides
BARK, FROND = 0, 1
def palm(x, y, z):
    px = 0.55 * (y / 4.2) ** 2
    r = np.interp(y, [0, 0.3, 4.2], [0.20, 0.13, 0.085]) + 0.016 * np.abs(np.sin(y * 13))
    yield np.maximum(np.hypot(x - px, z) - r, np.maximum(y - 4.2, -y)) * 0.8, BARK
    d = None
    for i in range(13):
        a = i * 2.4 + 0.3
        up = 0.75 - 0.95 * (i / 13)
        c, s = math.cos(a), math.sin(a)
        U, W_ = (x - 0.55) * c + z * s, -(x - 0.55) * s + z * c
        t = np.clip(U / 1.75, 0, 1)
        h = 4.2 + up * U * 1.0 - 0.62 * U * U * (0.55 + 0.2 * (i % 3))
        w = 0.30 * np.sin(np.pi * np.clip(t * 0.93 + 0.05, 0, 1)) ** 0.7 * (0.72 + 0.28 * np.sign(np.sin(U * 34)))
        q = np.maximum(np.maximum(np.abs(W_) - w, np.abs(y - h + 0.45 * np.abs(W_)) - 0.035), np.maximum(-U, U - 1.75)) * 0.45
        d = q if d is None else np.minimum(d, q)
    yield d, FROND
def palmc(p, n, m):
    x, y, z = p.T
    base = np.where((m == BARK)[:, None], rgb("#8A5A58" if DAY else "#6A3A68") * (0.75 + 0.4 * np.abs(np.sin(y * 13)))[:, None], rgb("#4E9A78" if DAY else "#2E7A8A") * (0.7 + 0.5 * rough(x * 5, y * 5, z * 5, 2))[:, None])
    rim = np.clip(-n[:, 2] * 0 + (n[:, 0] * -1), 0, 1) ** 2
    return dict(base=base + rgb("#FF7AB0") * (0.55 * rim)[:, None], thin=np.where(m == FROND, 0.6, 0))
PS = Shot(AT, (0, 1.6, 14), 0, 23, 124, 5, wide=100)
PL = {**LIGHT, "sun": (-0.6, 0.35, 0.55)}
pp, pc, _ = PS.take(Scene(palm, palmc, [((-1.9, -0.02, -1.9), (2.6, 5.4, 1.9))], SKY_, **PL), None, 3)
psheet = Sheet([(pp, pc > 0.5)], 24)
kit.OWN.update(psheet.ink.values())
prow = psheet.rows(pp, pc > 0.5)
flip = [r.ljust(100, ".")[::-1] for r in prow]
SC = [round(max(0.03, (v / C) / 68), 3) for v in yk]
near = []
for i in range(3):
    for s in (-1, 1):
        ph = (i / 3 + (0.0 if s < 0 else 0.0)) % 1
        near.append(((-i) % 3, lone(prow if s < 0 else flip, psheet.ink, C, 0.2 + 0.01 * i, AT, (0, 0), (0.5, 124 / 129), moves=[move("x", 6, *[round(s * 1.95 * 26 / q * C, 1) for q in zs], phase=ph, ease="line"), move("y", 6, *yk, phase=ph, ease="line"), move("scale", 6, *SC, phase=ph, ease="line"), move("alpha", 6, (0, 0), (0.22, 0), (0.42, 1), (0.99, 1), (1, 0), phase=ph)])))
layers += [q for _, q in near]
# ---- the car, seen from behind; a shape of our own
BODY, GLASS, TIRE, LAMP, DARK, CHROME, PLATE = range(7)
def car(x, y, z):
    ax = np.abs(x)
    low = box(x, y - 0.52, z, 0.96 - 0.05 * np.clip(y - 0.5, 0, 1), 0.27, 2.0, 0.10)
    arch = np.hypot(y - 0.33, np.abs(z) - 1.25) - 0.40
    yield np.maximum(low, -np.maximum(arch, 0.70 - ax)), BODY
    t = np.clip((y - 0.76) / 0.42, 0, 1)
    cab = np.maximum(np.maximum(ax - 0.80 + 0.22 * t, np.abs(z + 0.20) - 1.10 + 0.62 * t), np.abs(y - 0.97) - 0.22)
    yield cab * 0.8 - 0.02, GLASS
    yield np.minimum(np.maximum(np.maximum(ax - 0.60, np.abs(z + 0.20) - 0.50), np.abs(y - 1.19) - 0.025) - 0.02, np.maximum(np.abs(np.abs(ax - 0.80 + 0.22 * t) - 0.0) - 0.035, np.maximum(np.abs(z + 0.20) - 1.12 + 0.62 * t, np.abs(y - 0.97) - 0.22))) * 0.8, BODY
    yield np.maximum(np.hypot(y - 0.33, np.abs(z) - 1.25) - 0.33, np.abs(ax - 0.84) - 0.13), TIRE
    yield np.minimum(box(x, y - 0.93, z - 1.88, 0.90, 0.030, 0.15, 0.02), box(ax - 0.62, y - 0.85, z - 1.88, 0.03, 0.09, 0.08)), BODY
    yield box(ax - 0.60, y - 0.60, z - 1.98, 0.27, 0.075, 0.04, 0.02), LAMP
    yield np.minimum(box(x, y - 0.60, z - 1.97, 0.92, 0.11, 0.04, 0.02), box(x, y - 0.30, z - 1.90, 0.80, 0.07, 0.10, 0.03)), DARK
    yield np.maximum(np.hypot(ax - 0.50, y - 0.27) - 0.055, np.abs(z - 2.02) - 0.05), CHROME
    yield box(x, y - 0.58, z - 2.0, 0.21, 0.065, 0.03, 0.01), PLATE
def carc(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#3AB8D8" if DAY else "#5A48D8", "#2A2048", "#1A1428", "#FF3A6A", "#140E28", "#D8D0F0", "#F8E8C0")])[m].copy()
    emit = np.zeros_like(base)
    sl = np.modf(np.abs(y * 26))[0] < 0.35
    g = m == GLASS
    base = np.where((g & sl & (z > 0.2))[:, None], rgb("#5A3A78"), base)
    l = m == LAMP
    emit = np.where((l & ~(np.modf(np.abs(y * 28))[0] < 0.25))[:, None], rgb("#FF5A7A") * 1.1, emit)
    up = np.clip(n[:, 1], 0, 1)
    base = base + rgb("#FF7AB0") * (0.35 * up * (m == BODY))[:, None]
    return dict(base=base, emit=emit, gloss=np.where((m == BODY) | g, 0.7, 0.2))
CS = Shot(AT, (0, 2.3, 9), 0, 50, 72, 14, wide=124)
cc, cm, _ = CS.take(Scene(car, carc, [((-1.05, 0, -2.1), (1.05, 1.30, 2.15))], SKY_, **{**LIGHT, "sun": (-0.45, 0.55, 0.65), "bright": 0.7}), None, 4)
csheet = Sheet([(cc, cm > 0.5)], 40)
kit.OWN.update(csheet.ink.values())
cy_ = 128 * C
bob = [move("y", 1.5, 0, -1.6, 0), move("x", 24, -7, 9, -7)]
kit.OWN.add(BLACK)
layers.append(pixels(["".join("x" if ((i - 59.5) / 60) ** 2 + ((j - 5) / 5.4) ** 2 < 1 else "." for i in range(120)) for j in range(11)], {"x": BLACK}, C, 0.4, AT, (0, round(cy_, 1)), alpha=0.6, moves=[bob[1]]))
layers.append(lone(csheet.rows(cc, cm > 0.5), csheet.ink, C, 0.5, AT, (0, round(cy_, 1)), CS.hold, moves=bob))
for s in (-1, 1):
    layers += [dict(l_, moves=[*l_.get("moves", []), bob[1]]) for l_ in halo(AT, [(s * 52, round(cy_ - 42, 1), 40)], "#FF4A7A", 0.40, every=3, depth=0.52, levels=3)]
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median((np.clip(g, 0, 1) ** (1 / 2.2))[-6:, :60].reshape(-1, 3), 0))
kit.OWN.add(low)
layers.insert(0, path(rect(-2000, 198 * C, 4000, 2500), low, 0.09, AT))
GR = ["#6A48B0", "#A860B8", "#F088A8", "#FFC090"] if DAY else ["#0C0A34", "#24125A", "#6A2288", "#E8509A"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.30, 0.48, 0.60], L, still=3.2)
