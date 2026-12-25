"""Writes live.json: Three hover racers on a road of light, high above a city at night; gates of light come towards us. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#F8B8C0"), (0.4, "#B0A0E8"), (1, "#7088D8")]) if DAY else fade([(0, "#B0409A"), (0.35, "#4A2A90"), (1, "#141048")])
LIGHT = dict(sun=(-0.55, 0.45, 0.70), warm="#FFF0DC" if DAY else "#C0A8FF", bright=1.0 if DAY else 0.60, cool="#A8A8F0" if DAY else "#5A48C0", dim=0.76)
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

AT = (0.5, 0.60)
C = 5 / 3
W = 372
# ---- far away: towers in three rows with a thousand windows
r_ = np.random.RandomState(12)
TOWERS = []
for row, (z0, n, lo, hi) in enumerate(((-46, 24, 9, 17), (-34, 20, 5, 11), (-25, 20, 2.0, 5.5))):
    for i in range(n):
        x0 = (i + 0.5) / n * 2 - 1
        x0 = x0 * (35, 30, 27)[row] + r_.uniform(-0.5, 0.5)
        h = r_.uniform(lo, hi) * (0.62 + 0.38 * min(1, abs(x0) / 7)) * (1.12 if abs(x0) < 2 and row == 0 else 1)
        TOWERS.append((x0, z0 + r_.uniform(-1.5, 1.5), r_.uniform(0.7, 1.35) * (1.15, 1.0, 0.85)[row], r_.uniform(0.6, 1.1), h, i % 4, r_.rand()))
shot = Shot(AT, (0, 0.25, 16), 0, 27, 134, 14, wide=460)


def city(x, y, z):
    d = g = None
    for (u, v, hw, hd, h, kind, k) in TOWERS:
        X, Z = x - u, z - v
        if kind == 0:
            e = np.minimum(box(X, y - h / 2, Z, hw, h / 2, hd), box(X, y - h - 0.5, Z, hw * 0.6, 0.6, hd * 0.6))
        elif kind == 1:
            e = np.maximum(np.hypot(X, Z) - hw * 0.9, np.abs(y - h / 2) - h / 2)
        elif kind == 2:
            e = np.maximum(box(X, y - h / 2, Z, hw, h / 2, hd), (y - h + 0.9 + X * 0.9) * 0.74)
        else:
            e = np.minimum(box(X, y - h / 2, Z, hw * 0.75, h / 2, hd), box(X, y - h * 0.36, Z, hw * 1.15, h * 0.36, hd * 1.1))
        s = stick(x, y, z, (u, h, v), (u, h + 1.6 + 1.2 * k, v), 0.06, 0.03)
        d = e if d is None else np.minimum(d, e)
        g = s if g is None else np.minimum(g, s)
    yield np.minimum(d, y), 0
    yield g, 1


def citycolor(p, n, m):
    x, y, z = p.T
    far_ = np.clip((-z - 24) / 24, 0, 1)
    base = mix(rgb("#8078A8" if DAY else "#2A2068"), rgb("#B8A8D0" if DAY else "#5A3488"), far_) * (0.75 + 0.35 * rough(x * 0.6, y * 0.4, z * 0.4, 3))[:, None]
    u = np.where(np.abs(n[:, 0]) > 0.7, z, x)
    i, j = np.floor(u / 0.27), np.floor(y / 0.36)
    a, b = np.abs(u / 0.27 - i - 0.5), np.abs(y / 0.36 - j - 0.5)
    w = (m == 0) & (np.abs(n[:, 1]) < 0.4) & (a < 0.33) & (b < 0.30)
    c = chance(i, j, np.floor(z / 5))
    on = w & (c < (0.10 if DAY else 0.40))
    hue = np.stack([rgb(q) for q in ("#FFD88A", "#FFE8B8", "#6AE8FF", "#FF8AD0")])[np.clip(chance(np.floor(u / 1.4), np.floor(y / 2.2), 7.0) * 3.99, 0, 3).astype(int)]
    emit = np.where(on[:, None], hue * (0.85 - 0.35 * far_)[:, None], 0)
    base = np.where((w & ~on)[:, None], rgb("#90B8E8" if DAY else "#1A1650"), base)
    edge = (m == 0) & (np.modf(y / 3.6 + 0.2)[0] < 0.05) & (np.abs(n[:, 1]) < 0.4)
    emit = np.where(edge[:, None], np.stack([rgb("#FF5AC8"), rgb("#4AE8F8")])[(chance(np.floor(x / 2.6), np.floor(z / 6)) > 0.5).astype(int)] * (0.35 if DAY else 0.8), emit)
    fog = np.clip(1 - y / 4, 0, 1)[:, None] * 0.55
    return dict(base=base * (1 - fog) + rgb("#F0C0D0" if DAY else "#A83A98") * fog * 0.5, emit=emit + (0 if DAY else 1) * rgb("#8A2A88") * fog * 0.35, gloss=np.where(w, 0.6, 0.1))


pic, cover, _ = shot.take(Scene(city, citycolor, [((-37, -4, -50), (37, 21, -22))], SKY_, **LIGHT), None, 3)
sheet = Sheet([(pic, cover > 0.5)], 72)
kit.OWN.update(sheet.ink.values())
layers = []
# a planet with a ring, below the clock on the left
yy, xx = np.mgrid[0:70, 0:128].astype(F)
X, Z = xx - 64, yy - 35
q = np.hypot(X, Z)
rx, rz = X * math.cos(0.36) - Z * math.sin(0.36), Z * math.cos(0.36) + X * math.sin(0.36)
rg = np.hypot(rx, rz * 4.2)
R = 25
li = np.clip(0.85 - (X + Z * 1.2) / R * 0.42, 0.22, 1.2)
c = mix(rgb("#D85A98"), rgb("#FFC890"), np.clip(0.5 + 0.5 * np.sin(rz * 0.5 + 2.0 * rough(xx / 14, yy / 5, 0.0, 3)), 0, 1)) * li[..., None]
c = mix(c, np.broadcast_to(rgb("#B0A0E8" if DAY else "#4A2A90"), c.shape), 0.30 if DAY else 0.22)
ring_ = (rg > 34) & (rg < 56) & (np.abs(rg - 45) > 1.2) & ((q > R) | (rz > 0))
rc = mix(rgb("#FFE8B8"), rgb("#C87AB0"), 0.5 + 0.5 * np.sin(rg * 0.9)) * np.where((q < R + 8) & (rz < 0), 0.6, 1.0)[..., None]
on = ring_ | (q < R)
pl = np.clip(np.where(ring_[..., None], rc, c), 0, 1) ** (1 / 2.2)
ps = Sheet([(pl, on)], 34)
kit.OWN.update(ps.ink.values())
layers.append(lone(ps.rows(pl, on), ps.ink, C, 0.03, AT, (84, -178), (0.5, 0.5)))
layers += shot.cut(sheet, sheet.rows(pic, cover > 0.5), 0.05)
# ---- below: the road of light over the deep city
H = 200
yy, xx = np.mgrid[0:H, 0:W].astype(F)
z = 26 / (yy + 1.2)
X = (xx - W / 2 + 0.5) * z / 26
hor = np.clip(1 - yy / 30, 0, 1)
g = mix(rgb("#8A70B8" if DAY else "#0E0A30"), rgb("#F0B0C8" if DAY else "#A0389A"), hor)
bl = (np.floor(X / 0.8) + np.floor(np.log(z) * 4)) % 2
g = g * (0.88 + 0.16 * rough(xx / 9, yy / 3, 0.0, 3) + 0.05 * bl)[..., None]
hw = 1.16
road = np.abs(X) < hw
glass = mix(rgb("#6A60B0" if DAY else "#1A1250"), rgb("#C8A0E0" if DAY else "#6A2A98"), hor)
glass = glass * (0.92 + 0.14 * rough(xx / 7, yy / 2, 3.0, 3))[..., None]
sh = np.exp(-((np.abs(X) - hw) / 0.16) ** 2)[..., None]
glass = glass + sh * np.where((X < 0)[..., None], rgb("#38D8F8"), rgb("#FF50B8")) * (0.45 if not DAY else 0.25)
refl = np.exp(-(X / 0.35) ** 2) * np.clip(1 - yy / 120, 0, 1) * (0.5 + 0.7 * rough(xx / 6, yy / 1.4, 6.0, 2))
glass = glass + rgb("#FFB0D8") * (0.22 * refl)[..., None]
g = np.where(road[..., None], glass, g)
for s, col in ((-1, "#8AF4FF"), (1, "#FF9ADC")):
    e = np.abs(X - s * hw) * 26 / z
    g = np.where((e < 0.7 + 1.9 * yy / H)[..., None], rgb(col), g)
    g = np.where((np.abs(X - s * (hw + 0.055)) * 26 / z < 0.5 + 3.0 * yy / H)[..., None] & (X * s > hw + 0.02)[..., None], rgb(col) * 0.45, g)
for s in (-1, 1):
    g = np.where((np.abs(X - s * 0.39) * 26 / z < 0.45 + 0.5 * yy / H)[..., None], g * 0.5 + rgb("#C8B0FF") * 0.4, g)
out = np.clip(g, 0, 1) ** (1 / 2.2)
gsheet = Sheet([(out, np.ones((H, W), bool))], 48)
kit.OWN.update(gsheet.ink.values())
layers += gsheet.cut(gsheet.rows(out, np.ones((H, W), bool)), C, 0.10, AT, (0, 0), (0.5, 0))
# ---- what comes towards us: bars of light in the road, arrows, gates
n_ = 13
zs = [6.0 * (1 - j / (n_ - 1)) + 0.118 * (j / (n_ - 1)) for j in range(n_)]
yk = [round(max(1.0, 26 / q - 1.2) * C, 2) for q in zs]
FAST = 4
S0 = 64                                                          # pictures are drawn as if this far down: pixels for each metre
SC = [round(max(0.02, 26 / q / S0), 3) for q in zs]
yk += []
BAR = "#C8B0FF" if not DAY else "#F0E4FF"
kit.OWN.update([BAR, "#FFE86A", "#FFB040"])
wpx = int(hw * 2 * S0)
for i in range(6):
    layers.append(pixels(["b" * wpx] * 2, {"b": BAR}, C, 0.12, AT, (0, 0), (0.5, 0.5), moves=[move("y", FAST, *yk, phase=i / 6, ease="line"), move("scale", FAST, *SC, phase=i / 6, ease="line"), move("alpha", FAST, (0, 0), (0.3, 0.25), (0.6, 0.55), (0.985, 0.6), (1, 0), phase=i / 6)]))
arrow = []
for j in range(26):
    r = ""
    for i in range(35):
        d = abs(i - 17)
        r += "y" if j - 9 <= d * 0.95 - 1 + 0 < j - 1 and d < 17 else "."
    arrow.append(r)
for k in range(2):
    for i in range(3):
        ph = (i / 3 + 0.08 * k + 0.05) % 1
        layers.append(lone(arrow, {"y": "#FFE86A" if k else "#FFB040"}, C, 0.13, AT, (0, 0), (0.5, 0.5), moves=[move("y", FAST, *yk, phase=ph, ease="line"), move("scale", FAST, *SC, phase=ph, ease="line"), move("alpha", FAST, (0, 0), (0.25, 0.8), (0.985, 0.9), (1, 0), phase=ph)]))
def gate(a, b, lit):
    """An arch over the road, as (picture, mask); its foot is the last row."""
    h, w = int(2.15 * S0), int(3.3 * S0)
    y, x = np.mgrid[0:h, 0:w].astype(F)
    x = np.abs(x - w / 2 + 0.5) / S0
    y = (h - y - 0.5) / S0
    cx, cy = 0.95, 1.40                                          # corners are cut
    o = np.maximum(np.maximum(x - 1.55, y - 2.05), (x - 1.55 + y - 2.05 + 0.45) * 0.72)
    i_ = np.maximum(np.maximum(x - 1.30, y - 1.80), (x - 1.30 + y - 1.80 + 0.40) * 0.72)
    f = (o < 0) & (i_ > 0)
    t = np.clip(-o / 0.25, 0, 1)
    c = mix(rgb("#F0F0FF" if DAY else "#6A5AB8"), rgb("#8A88B8" if DAY else "#221850"), t) * (0.86 + 0.25 * rough(x * 6, y * 6, 0.0, 3))[..., None]
    c = np.where((np.abs(t - 0.55) < 0.17)[..., None], rgb(lit), c)
    seam = (np.abs(np.modf(y * 2.2)[0] - 0.5) > 0.44) & (x > 1.2) | (np.abs(np.modf(x * 2.2)[0] - 0.5) > 0.44) & (y > 1.75)
    c = np.where((seam & (np.abs(t - 0.55) >= 0.17))[..., None], c * 0.5, c)
    ch = f & (y > 1.8) & (x < 0.42) & (np.abs(np.floor(x / 0.105) + np.floor((y - 1.8) / 0.09)) % 2 == 0)
    c = np.where(ch[..., None], rgb("#FFFFFF"), np.where((f & (y > 1.8) & (x < 0.42))[..., None], rgb("#1A1430"), c))
    return np.clip(c, 0, 1) ** (1 / 2.2), f
GT = [gate(0, 0, h) for h in ("#5AF0FF", "#FF6AC8")]
ts = Sheet(GT, 26)
kit.OWN.update(ts.ink.values())
gz = [v for v in zs]
for i in range(2):
    ph = i / 2
    layers.append(lone(ts.rows(*GT[i]), ts.ink, C, 0.2, AT, (0, 0), (0.5, 1), moves=[move("y", 8, *yk, phase=ph, ease="line"), move("scale", 8, *SC, phase=ph, ease="line"), move("alpha", 8, (0, 0), (0.12, 1), (0.945, 1), (0.968, 0), (1, 0), phase=ph)]))
# lamps along both rails
kit.OWN.update(["#FFF8E0"])
for i in range(4):
    for s in (-1, 1):
        ph = i / 4
        layers.append(pixels(["..aa..", ".abba.", ".abba.", ".abba.", ".abba.", ".abba.", ".abba.", "..cc..", "..cc..", ".cccc."], {"a": "#5AF0FF" if s < 0 else "#FF6AC8", "b": "#FFF8E0", "c": "#3A2A70"}, C * 1.6, 0.18, AT, (0, 0), (0.5, 1), moves=[move("x", FAST, *[round(s * (hw + 0.10) * 26 / q * C, 1) for q in zs], phase=ph, ease="line"), move("y", FAST, *yk, phase=ph, ease="line"), move("scale", FAST, *SC, phase=ph, ease="line"), move("alpha", FAST, (0, 0), (0.2, 1), (0.985, 1), (1, 0), phase=ph)]))
kit.OWN.add("#3A2A70")


# ---- the racers, seen from behind: a slim body between two engines
HULL, STRIPE, GLASSM, ENG, FIRE, FIN, DARK = range(7)
def racer(hue, hue2):
    def parts(x, y, z):
        ax = np.abs(x)
        t = np.clip((z + 1.9) / 3.4, 0, 1)
        yield np.maximum(ball(x, y - 0.50, z + 0.1, 0.46, 0.27, 1.95), 0.30 - y) * 0.9, HULL
        yield ball(x, y - 0.70, z + 0.05, 0.27, 0.24, 0.62), GLASSM
        wing = np.maximum(np.maximum(np.abs(y - 0.44 - 0.10 * ax) - 0.045, ax - 1.02), np.maximum(z - 1.05, -z - 0.55 + 0.9 * ax * 0.6)) * 0.8
        yield wing, HULL
        pod = np.maximum(np.hypot(ax - 0.98, y - 0.46) - 0.25 * (0.80 + 0.25 * np.sin(np.pi * np.clip((z + 1.3) / 2.6, 0.1, 0.9))), np.abs(z - 0.15) - 1.25)
        yield np.maximum(pod, -np.maximum(np.hypot(ax - 0.98, y - 0.46) - 0.155, 1.05 - z)), ENG
        yield np.maximum(np.hypot(ax - 0.98, y - 0.46) - 0.15, np.abs(z - 1.20) - 0.04), FIRE
        yield np.minimum(np.maximum(np.maximum(np.abs(ax - 1.02 - 0.25 * (y - 0.7)) - 0.03, np.abs(y - 0.90) - 0.28), np.maximum(z - 1.30, 0.35 - z + (y - 0.65) * 1.0)), box(x, y - 1.10, z - 1.12, 1.05, 0.03, 0.18, 0.01)) * 0.8, FIN
        yield np.maximum(np.hypot(x, y - 0.50) - 0.17, np.abs(z - 1.75) - 0.10), FIRE
    def col(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in (hue, hue2, "#2A3A78", "#D8DCF0", "#A0F0FF", hue, "#181430")])[m].copy()
        st = ((m == HULL) & (np.abs(np.abs(x) - 0.13) < 0.045) & (y > 0.5)) | ((m == FIN) & (np.abs(np.modf(np.abs(x * 2.2) + 0.25)[0] - 0.5) < 0.12) & (np.abs(x) < 0.95)) | ((m == ENG) & (np.abs(z - 0.5) < 0.12))
        base = np.where(st[:, None], rgb(hue2), base)
        base = np.where(((m == ENG) & (np.modf(np.abs(z * 5))[0] < 0.12))[:, None], base * 0.6, base)
        emit = np.where((m == FIRE)[:, None], rgb("#B8F4FF") * 1.2, 0)
        return dict(base=base, emit=emit, gloss=np.where(m == GLASSM, 0.9, 0.6))
    return Scene(parts, col, [((-1.45, 0.1, -2.1), (1.45, 1.35, 2.0))], SKY_, **{**LIGHT, "sun": (-0.45, 0.65, 0.60), "bright": 0.95 if DAY else 0.85, "warm": "#FFF4E4" if DAY else "#E8DCFF"})
KN = [("#FF4A5A", "#FFF0E0", 46), ("#28C8A8", "#F8F0A0", 24), ("#FFB030", "#5A3AC8", 15)]
RC = []
for a, b, s in KN:
    s_ = Shot(AT, (0, 3.2, 9), 0, s, int(s * 1.6), 4, wide=int(s * 3.4) // 2 * 2)
    p, c, _ = s_.take(racer(a, b), None, 4)
    RC.append((p, c > 0.5, s, s_.hold))
cs = Sheet([(p, c) for p, c, _, _ in RC], 60)
kit.OWN.update([*cs.ink.values(), "#0A0628", "#5AE8FF", "#D8FCFF", "#4A9AFF"])
DARKC = "#0A0628"
# where each one drives: down the screen in pixels, and its way from side to side; the small ones pass each other
def drive(i):
    if i == 0:
        return [move("x", 12, 0, -34, -10, 30, 0), move("y", 2, 0, -4, 0), move("turn", 12, (0, 0), (0.12, -5), (0.30, 0), (0.45, 5), (0.62, 3), (0.80, -4), (1, 0))], (6, 128)
    if i == 1:
        return [move("x", 24, -34, 26, 30, -30, -34), move("y", 24, 0, -16, 6, 10, 0), move("turn", 12, 0, 4, 0, -4, 0), move("scale", 24, 1, 0.82, 1.06, 1.1, 1)], (0, 58)
    return [move("x", 24, 18, -16, -20, 14, 18), move("y", 24, 0, 8, -4, -3, 0), move("turn", 8, 0, -4, 3, 0), move("scale", 24, 1, 1.25, 0.9, 0.92, 1)], (0, 25)
for i in (2, 1, 0):
    p, c, s, hold = RC[i]
    mv, (ox, oy) = drive(i)
    oy = oy * C
    w = int(s * 2.5)
    shd = ["".join("x" if ((a - w / 2 + 0.5) / (w / 2)) ** 2 + ((b - w * 0.07) / (w * 0.075)) ** 2 < 1 else "." for a in range(w)) for b in range(int(w * 0.15) + 1)]
    layers.append(pixels(shd, {"x": DARKC}, C, 0.3, AT, (ox, round(oy + s * 0.18, 1)), alpha=0.5, moves=[m for m in mv if "turn" not in str(m)]))
    # fire from both engines
    e = max(1.0, s / 46) if i == 0 else s / 46
    for q, rows in enumerate(([".aa.", "abba", "abba", "abba", ".bb.", ".bb.", "..b."], [".aa.", "abba", "abba", ".bb.", ".b..", "....", "...."])):
        wide_ = round(0.98 * s * 1.13)
        full = [r + "." * (2 * wide_ - 4) + r for r in rows]
        layers.append(lone(full, {"a": "#5AE8FF", "b": "#D8FCFF"}, C * (1.0 if i else 1.0), 0.5, AT, (ox, round(oy - s * 0.30 * C, 1)), (0.5, 0), moves=[*mv, takes_turns(0.25, 2, q)]))
    layers.append(lone(cs.rows(p, c), cs.ink, C, 0.55 - 0.02 * i, AT, (ox, round(oy, 1)), hold, moves=mv))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(out[-5:, W // 2 - 60:W // 2 + 60].reshape(-1, 3), 0))
kit.OWN.add(low)
layers.insert(0, path(rect(-2000, (H - 2) * C, 4000, 2500), low, 0.09, AT))
GR = ["#6A80D0", "#9A94DC", "#D8A8D0", "#F8B8C0"] if DAY else ["#0C0A34", "#1E1458", "#52247E", "#B0409A"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.30, 0.48, 0.60], L, still=3.4)
