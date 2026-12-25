"""Writes live.json: A white slope between fir trees: red gate, blue gate, fresh tracks, and a gondola that climbs slowly. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24
def drift(seed=4, y=-300):
    clo, cm = puffs(300, 84, seed, "#FFFFFF", "#E8F2FA", "#B8D0E8", many=3)
    cs = Sheet([(clo, cm)], 14)
    kit.OWN.update(cs.ink.values())
    return [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), 2.5, 0.08, shot.at, (0, y))]
def ridge(x, seed, low, high, wide=16):
    return low + high * (rough(x / wide + seed, seed * 2.0, 0.0, 5) - 0.30) * 2.2

shot = Shot((0.5, 0.75), (0, 3.7, 13), 0, 42, 206, 106)
SNOW, TREEM, TRUNK, REDM, BLUEM, FLAGR, FLAGB, HUT, HROOF, PYL, NETM = range(11)
GATES = [(-0.9, 3.0, 0), (1.0, 0.2, 1), (-0.9, -3.0, 0), (1.1, -6.8, 1), (-0.8, -11.0, 0)]


def track(z):
    """Where the skis went: around every gate."""
    zs = [7.0, 3.0, 0.2, -3.0, -6.8, -11.0, -17.0]
    xs = [0.9, -1.35, 1.45, -1.35, 1.55, -1.2, 0.3]
    u = np.interp(z, zs[::-1], np.arange(7)[::-1])
    k = np.floor(np.clip(u, 0, 5.999)).astype(int)
    f = u - k
    f = f * f * (3 - 2 * f)
    xs = np.array(xs)
    return xs[k] * (1 - f) + xs[k + 1] * f


def hill(x, z):
    return 0.055 * np.clip(-z, -9, 40) + 0.55 * (rough(x * 0.16, z * 0.16, 0.0, 3) - 0.5) + 0.05 * np.clip(np.abs(x) - 3, 0, 9)


r_ = np.random.RandomState(8)
TR = []
for i in range(400):
    x, z = r_.uniform(-11, 11), r_.uniform(-22, 4.5)
    if abs(x) < 2.6 + 0.10 * (z + 8 if z > -8 else 0) or any(np.hypot(x - a, z - b) < 1.25 for a, b, _ in TR) or (x > 1.8 and -13.5 < z < -4 and x < 6.0):
        continue
    TR.append((x, z, 0.62 + 0.42 * r_.rand()))
TR = np.array(TR, F)


def parts(x, y, z):
    h = hill(x, z)
    d = np.abs(x - track(z))
    groove = 0.05 * np.exp(-((d - 0.13) / 0.05) ** 2) + 0.03 * np.exp(-((d - 0.32) / 0.12) ** 2) * -1
    yield (y - h + groove - 0.02 * rough(x * 5, z * 5, 0.0, 2)) * 0.75, SNOW
    t = np.full(x.shape, 9.0, F)
    k = t.copy()
    for u, v, s in TR:
        r = np.hypot(x - u, z - v)
        if r.min() > 1.6:
            continue
        g = float(hill(np.array([u], F), np.array([v], F))[0])
        Y = (y - g) / s
        lay = np.modf(np.clip((Y - 0.35) / 0.52, 0, 9))[0]
        full = np.clip((3.1 - Y) / 2.75, 0, 1)
        rad = (0.82 * full ** 0.85 * (1 - 0.42 * lay) + 0.05 * np.sin(np.arctan2(z - v, x - u) * 9 + np.floor(Y / 0.52) * 2) * full) * s
        t = np.minimum(t, np.maximum(r - rad, np.maximum(0.35 - Y, Y - 3.1) * s) * 0.55)
        k = np.minimum(k, np.maximum(r - 0.10 * s, np.maximum(Y - 0.6, -Y - 0.2)))
    yield t, TREEM
    yield k, TRUNK
    for want, a, b in ((0, REDM, FLAGR), (1, BLUEM, FLAGB)):
        p = f = None
        for u, v, c in GATES:
            if c != want:
                continue
            g = float(hill(np.array([u], F), np.array([v], F))[0])
            for w in (-0.36, 0.36):
                q = stick(x, y, z, (u + w, g - 0.1, v), (u + w, g + 1.55, v), 0.035)
                p = q if p is None else np.minimum(p, q)
            q = box(x - u, y - g - 1.06, z - v - 0.03 * np.sin((x - u) * 7), 0.35, 0.29, 0.015)
            f = q if f is None else np.minimum(f, q)
        yield p, a
        yield f, b
    g = float(hill(np.array([3.4], F), np.array([-10.0], F))[0])
    a, c = spin(x - 3.5, z + 10.0, -24)
    yield box(a, y - g - 0.62, c, 1.25, 0.72, 0.95), HUT
    yield np.maximum(np.abs(np.abs(a) * 0.55 + (y - g - 2.05) * 0.835) - 0.10, np.maximum(np.abs(c) - 1.35, np.abs(a) - 1.75)), HROOF


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F4F8FF", "#2E6A4E", "#6A4A3A", "#E83A44", "#2A6AE0", "#F0484E", "#3A7AF0", "#A8683E", "#F4F8FF", "#8A90A0", "#F07A3A")])[m].copy()
    emit = np.zeros_like(base)
    s = m == SNOW
    if s.any():
        X, Z = x[s], z[s]
        c = rgb("#F2F7FF") * (0.95 + 0.07 * rough(X * 2, Z * 2, 0.0, 3))[:, None]
        d = X - track(Z)
        c = np.where((np.abs(np.abs(d) - 0.13) < 0.045)[:, None], rgb("#B8CCEC"), c)
        for k in range(5):                                       # older tracks beside it
            q = X - (-6 + 3.1 * k + 0.9 * np.sin(Z * (0.5 + 0.07 * k) + k * 2.1) + 0.12 * Z)
            c = np.where(((np.abs(np.abs(q) - 0.10) < 0.028) & (np.abs(X) > 2.2))[:, None], c * 0.90, c)
        gl = chance(np.floor(X * 30), np.floor(Z * 20)) > 0.992
        c = np.where(gl[:, None], rgb("#FFFFFF") * 1.15, c)
        base[s] = c
    t = m == TREEM
    snow = t & (n[:, 1] > 0.34 + 0.6 * (rough(x * 5, y * 5, z * 5, 2) - 0.3))
    base = np.where(t[:, None], base * (0.66 + 0.6 * rough(x * 7, y * 7, z * 7, 2))[:, None], base)
    base = np.where(snow[:, None], rgb("#F0F6FF"), base)
    f = (m == FLAGR) | (m == FLAGB)
    gz = np.array([v for _, v, _ in GATES])
    k = np.abs(z[:, None] - gz).argmin(1)
    u = x - np.array([a for a, _, _ in GATES])[k]
    h_ = np.array([float(hill(np.array([a], F), np.array([b], F))[0]) for a, b, _ in GATES])[k]
    dia = f & (np.abs(np.abs(u) / 0.22 + np.abs(y - h_ - 1.06) / 0.18 - 0.85) < 0.18)
    base = np.where(dia[:, None], rgb("#FFFFFF"), base)
    h = m == HUT
    a, c = spin(x - 3.5, z + 10.0, -24)
    g = float(hill(np.array([3.4], F), np.array([-10.0], F))[0])
    base = np.where(h[:, None], base * planks(a + c, y, 0.24, 4.0)[:, None], base)
    wi = h & (np.abs(np.abs(a) - 0.62) < 0.24) & (np.abs(y - g - 0.75) < 0.22) & (c > 0.9) | h & (np.abs(c) < 0.3) & (np.abs(y - g - 0.75) < 0.22) & (np.abs(a) > 1.2)
    base = np.where(wi[:, None], rgb("#8AB8D8"), base)
    emit = np.where(wi[:, None], rgb("#FFC060") * (0.25 if DAY else 1.1), emit)
    return dict(base=base, emit=emit, gloss=np.full(len(x), 0.05), thin=np.where(s, 0.15, 0.0))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#FFFFFF", "#8AA4D0") if DAY else ("#8A9AD8", "#36428A")
    c, e = ("#D8E6F8", "#A0B8DC") if DAY else ("#5A6AB0", "#2E3A7A")
    t1, t2 = ridge(x, 2.0, 1.0, 4.4, 13), ridge(x, 7.0, 3.0, 4.6, 17)
    def face(t, u, v, s, w):
        k = rough((x + (t - y) * 0.8) / w + s, (t - y) / w * 0.6, 0.0, 4)
        side = rough(x / w * 1.4 + s, y / w * 0.5, 2.0, 3)
        return mix(rgb(u), rgb(v), np.clip((k - 0.42) * 6, 0, 1) * 0.7 + 0.3 * (side > 0.5))
    f = -3 + 3.4 * rough(x * 0.9, 3.0, 0.0, 2) + 3 * rough(x / 9, 1.0, 0.0, 2)
    return layer([(far(face(t2, c, e, 3.0, 7.0)), ok & (y < t2)), (far(face(t1, a, b, 1.0, 5.0)), ok & (y < t1)), (far(rgb("#4A7A78" if DAY else "#22305E") * (0.8 + 0.4 * rough(x * 2, y * 1.0, 0.0, 2))[:, None]), ok & (y < f))])


li = dict(LIGHT)
if DAY:
    li["cool"] = "#88A8E8"
pic, cover, _ = shot.take(Scene(parts, surface, [((-12, -1.4, -23.5), (12, 7.0, 6.8))], SKY_, **li), back)
mask = cover > 0.5
# the gondola, in the way we look at it
def cab():
    def q(x, y, z):
        b = box(x, y, z, 0.62, 0.52, 0.40, 0.16)
        yield b, 0
        yield np.maximum(box(x, y + 0.10, z, 0.66, 0.24, 0.44, 0.1), -9), 1
        yield np.minimum(stick(x, y, z, (0, 0.5, 0), (0, 1.25, 0), 0.045), box(x, y - 1.28, z, 0.26, 0.07, 0.07, 0.02)), 2
        yield box(x, y - 0.55, z, 0.52, 0.07, 0.34, 0.03), 3
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#E8404A", "#A8DCF4", "#4A5468", "#F8FBFF")])[m].copy()
        fr = (m == 1) & ((np.abs(np.abs(x) - 0.22) < 0.03) | (np.abs(np.abs(y + 0.10) - 0.235) < 0.02))
        base = np.where(fr[:, None], rgb("#FFFFFF"), base)
        st = (m == 0) & (np.abs(y + 0.40) < 0.035)
        base = np.where(st[:, None], rgb("#FFFFFF"), base)
        em = np.where((m == 1) & ~fr, 0.0 if DAY else 0.8, 0)[:, None] * rgb("#FFC870")
        return dict(base=base, emit=em, gloss=np.where(m == 1, 0.5, 0.25))
    return Scene(q, f, [((-0.7, -0.6, -0.5), (0.7, 1.4, 0.5))], SKY_, **{**LIGHT, "bright": 1.1})
gs = Shot(shot.at, (-3.0, 0.3, 14), 0.4, 27, 30, 32, wide=44)
G, gc, _ = gs.take(cab(), None, 4)
sheet = Sheet([(pic, mask), (G, gc > 0.5)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(7, -300)
rows = sheet.rows(pic, mask)
layers += shot.cut(sheet, rows, 0.3)
# rope and gondolas: they go up to the right, far enough outside at both ends
line_ = "#3A4664" if DAY else "#8A94C8"
kit.OWN.add(line_)
SL = -0.24
Y0 = -262
n_ = 250
for s in (-1, 1):
    h = int(n_ * abs(SL)) + 2
    g = [["."] * n_ for _ in range(h)]
    for i in range(n_):
        g[min(h - 1, int((n_ - 1 - i) * abs(SL)))][i] = "x"
    layers.append(pixels(["".join(r) for r in g], {"x": line_}, 1.0, 0.31, shot.at, (s * n_ / 2, round(Y0 + s * n_ / 2 * SL + (h / 2 - n_ * abs(SL) / 2), 1))))
hold = (0.5, 0.0)
gr = sheet.rows(G, gc > 0.5)
top = next(i for i, r in enumerate(gr) if set(r) - {"."})
for i in range(2):
    layers.append(lone(gr, sheet.ink, C, 0.32, shot.at, (0, round(Y0 + (len(gr) / 2 - top - 1.5) * C, 1)), (0.5, 0.5), moves=[move("x", 24, -440, 440, phase=i / 2 + 0.29, ease="line"), move("y", 24, round(-440 * SL, 2), round(440 * SL, 2), phase=i / 2 + 0.29, ease="line")]))
layers += fall(shot.at, (0, 0), 22, ("#FFFFFF", "#E8F2FF") if DAY else ("#D8E4FF", "#A8B8F0"), every=12, sway=8) if False else []
FLK = [["x"], ["xx", "xx"], [".x.", "xxx", ".x."]]
kit.OWN.update(["#FFFFFF", "#D8E4FF"])
for i in range(16):                                              # a few flakes, light and slow
    x0 = -230 + 460 * ((i * i * 0.382 + 0.1) % 1)
    layers.append(pixels(FLK[i % 3], {"x": "#FFFFFF" if DAY else "#D8E4FF"}, C * (0.6 + 0.2 * (i % 2)), 0.5 + 0.1 * (i % 3), shot.at, (round(x0, 1), 0), moves=[move("y", (12, 24)[i % 2], -330, 215, phase=(i * 0.618) % 1, ease="line"), move("x", 12, 0, 10, 0, phase=i * 0.3 % 1), move("alpha", (12, 24)[i % 2], (0, 0), (0.08, 0), (0.2, 0.9), (0.9, 0.9), (1, 0), phase=(i * 0.618) % 1)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=5.0)
