"""Writes live.json: a red dragon flies round a snowy peak, its tail follows in waves; far below on a rock somebody with a cloak and a goat looks up. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away

L = 24
shot = Shot((0.5, 0.74), (0, 2.0, 15), 0, 34, 215, 115)
ROCK, SNOW, CLOAK, HOOD, STAFF, PACK, LEAF, BARK, GOAT, HORN = range(10)
HX, HZ = -0.95, 1.3


def ground(x, z):
    return 0.55 * step(1.2, -2.2, x + 0.4 * np.sin(z * 2)) - 1.9 * step(0.35, 2.6, x) - 0.35 * np.clip(z - 1.8, 0, 9)


def parts(x, y, z):
    g = ground(x, z)
    n = rough(x * 1.1, y * 1.1, z * 1.1, 5) - 0.5
    yield (y - g + 0.7 * n - 0.25) * 0.5, ROCK
    gy = 0.60                                                    # where the wanderer stands
    u, v, w = x - HX, y - gy, z - HZ
    sway = 0.10 * np.clip(0.8 - v, 0, 1) ** 1.5
    r = np.hypot((u + sway) * 1.0, w * 1.25)
    c = np.maximum(r - np.interp(v, [0, 0.25, 0.75, 1.02], [0.40, 0.33, 0.24, 0.12]) - 0.025 * np.sin(np.arctan2(w, u) * 7) * np.clip(1 - v, 0, 1), np.abs(v - 0.50) - 0.52)
    yield c * 0.8, CLOAK
    yield np.minimum(ball(u, v - 1.13, w, 0.165, 0.185, 0.165), ball(u - 0.02, v - 1.02, w, 0.20, 0.10, 0.18)), HOOD
    yield np.minimum(stick(x, y, z, (HX + 0.40, gy - 0.1, HZ + 0.1), (HX + 0.34, gy + 1.42, HZ + 0.1), 0.028), ball(u - 0.34, v - 1.44, w - 0.1, 0.05)), STAFF
    yield np.minimum(ball(u + 0.27, v - 0.62, w - 0.10, 0.17, 0.25, 0.17), np.maximum(np.hypot(v - 0.95, w - 0.10) - 0.075, np.abs(u + 0.24) - 0.20)), PACK
    # a goat next to it, with small horns
    a, b, c_ = x - HX - 0.98, y - gy + 0.08, z - HZ - 0.15
    d = ball(a, b - 0.42, c_, 0.31, 0.185, 0.16)
    d = melt(d, stick(a, b, c_, (0.22, 0.48, 0), (0.36, 0.72, 0), 0.10, 0.08), 0.06)
    d = np.minimum(d, ball(a - 0.42, b - 0.76, c_, 0.145, 0.085, 0.08))
    d = np.minimum(d, np.min([stick(a, b, c_, (q, 0.36, s), (q, -0.05, s), 0.042, 0.035) for q in (-0.2, 0.2) for s in (-0.09, 0.09)], 0))
    d = np.minimum(d, stick(a, b, c_, (-0.29, 0.50, 0), (-0.38, 0.58, 0), 0.045, 0.02))
    d = np.minimum(d, stick(a, b, c_, (0.50, 0.70, 0), (0.47, 0.58, 0), 0.03, 0.012))
    yield d, GOAT
    yield np.min([stick(a, b, c_, (0.36, 0.82, s), (0.24, 0.98, s * 1.6), 0.03, 0.014) for s in (-0.04, 0.04)], 0), HORN
    # firs with snow on them
    f = t = None
    for q, s, h, base_ in ((-2.75, 0.3, 2.3, 0.62), (-3.6, -0.6, 2.9, 0.75), (-4.7, 0.4, 2.5, 0.7), (2.6, -0.8, 1.9, -1.4), (3.5, 0.0, 2.3, -1.6), (4.7, -0.6, 2.5, -1.5)):
        v_ = (y - base_) / h
        k = np.modf(np.clip(v_, 0, 0.999) * 6)[0]
        e = np.maximum(np.hypot(x - q, z - s) - h * 0.30 * (1.04 - v_) * (1.0 - 0.42 * k) + 0.05 * np.sin(np.arctan2(z - s, x - q) * 9), np.maximum(0.10 - v_, v_ - 1.0) * h) * 0.6
        f = e if f is None else np.minimum(f, e)
        b_ = np.maximum(np.hypot(x - q, z - s) - 0.07, np.abs(y - base_) - 0.4)
        t = b_ if t is None else np.minimum(t, b_)
    yield f, LEAF
    yield t, BARK


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#8A8898", "#F4F6FF", "#B83A44", "#B83A44", "#7A5638", "#8A6240", "#3E6E58", "#5E4636", "#F0E8DC", "#8A7A68"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    r = m == ROCK
    q = rough(x * 3, y * 3, z * 3, 4)
    c = base * (0.55 + 0.85 * q)[:, None]
    snow = r & (n[:, 1] + (rough(x * 2.5, y * 2.5, z * 2.5) - 0.5) * 0.9 > 0.66)
    c = np.where(snow[:, None], mix(rgb("#D8E0F8"), rgb("#FFFFFF"), q), c)
    base = np.where(r[:, None], c, base)
    f = m == LEAF
    c = mix(rgb("#2A5A4A"), rgb("#5A9A6A"), rough(x * 7, y * 7, z * 7, 2))
    c = np.where((n[:, 1] + (rough(x * 5, y * 5, z * 5) - 0.5) * 1.2 > 0.42)[:, None], rgb("#F0F4FF"), c)
    base = np.where(f[:, None], c, base)
    k = m == CLOAK
    hem = k & (np.abs(y - 0.72) < 0.03)
    base = np.where(k[:, None], base * (0.8 + 0.35 * rough(x * 6, y * 3, z * 6))[:, None], base)
    base = np.where(hem[:, None], rgb("#F0C050"), base)
    g = m == GOAT
    base = np.where((g & (rough(x * 3 + 2, y * 3, z * 3) > 0.56))[:, None], rgb("#B88A5E"), base)
    eye = g & (np.hypot(x - HX - 0.98 - 0.44, y - 0.60 + 0.08 - 0.78) < 0.022)
    base = np.where(eye[:, None], rgb("#201820"), base)
    return dict(base=base, emit=np.zeros_like(base), thin=f * 0.2)


scene = Scene(parts, surface, [((-8.0, -4.0, -2.6), (8.0, 4.3, 3.4))], fade([(0, "#F8C8B8"), (0.3, "#A8A0D8"), (1, "#3A4EA0")]), sun=(0.58, 0.50, 0.64), warm="#FFDCC0" if NIGHT else "#FFF0D0", bright=1.0, cool="#7A88D0", dim=0.66)


def back(o, d):                                                  # the quiet peak, others beside it, mist between them
    x, y, ok = far_away(d)
    pics = []
    a, on = mountains(x, y + 6, 26, 22, 34, 2.0, *(("#F0D0D8", "#8488C8", "#6E70A8", "#A89CD0") if NIGHT else ("#FFFFFF", "#A8BCE0", "#8494B8", "#C4D4EC")), snow=0.55)
    pics.append((a, ok & on))
    # the peak itself: one great pyramid with ridges
    X = x - 3.5
    top = 29 - 1.45 * np.abs(X + 0.6 * np.sin(y * 0.35)) ** 0.93 - 2.6 * np.abs(rough(X / 7, 3.0, times=4) - 0.5) * 2
    rid = rough(X / 5.0 + 0.12 * y, y / 13.0, 4.0, 5)
    side = X + 5.5 * (rid - 0.5) * np.clip((29 - y) / 18, 0.2, 1.4) - 0.06 * (29 - y)
    lit = np.clip(0.5 + side * 0.55, 0, 1)
    c = mix(rgb("#6A70B8" if NIGHT else "#8CA4D4"), rgb("#FFE4DC" if NIGHT else "#FFFFFF"), lit)
    rock = np.clip(((rough(X / 2.6 + y * 0.10, y / 7.0, 9.0, 5) - 0.5) * 5 + (17 - y) * 0.055), 0, 1)
    c = mix(c, rgb("#5A5688" if NIGHT else "#6E7898") * (0.65 + 0.8 * lit)[:, None], rock * 0.8)
    c = mix(c, rgb("#B8A4D0" if NIGHT else "#C8D8EE"), np.clip(1.0 - (y + 8) / 17, 0, 0.92))
    pics.append((c, ok & (y < top)))
    b, on = mountains(x + 40, y + 16, 21, 17, 24, 5.0, *(("#D8BCD4", "#6A6CB4", "#5A5894", "#A090C8") if NIGHT else ("#F4F8FF", "#94ACD4", "#74869E", "#B8CCE4")), snow=0.40)
    pics.append((b, ok & on))
    return layer([(far_(c), on) for c, on in pics])


far_ = lambda c: c if NIGHT else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)
pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90, keep=("#6A4A34", "#8A5E42", "#4E3428"))
C = shot.cell
layers = [*stars(60, 12, 0.32)] if NIGHT else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.36)


# ---- the dragon, painted in points: body, neck, tail with a wave in it, two wings that beat
def dragon(k, big=2):
    """Picture k of 8. Drawn twice as large and averaged."""
    H_, W_ = 46, 78
    y, x = np.mgrid[0:H_ * big, 0:W_ * big] / big
    ph = 6.28319 * k / 8
    col, on = np.zeros((*x.shape, 3), F), np.zeros(x.shape, bool)

    def put(d, c, shade=None):
        a = d < 0
        cc = np.broadcast_to(rgb(c), (*x.shape, 3)) * (1 if shade is None else shade[..., None])
        col[a], on[a] = cc[a], True
    flap = math.sin(ph)
    lift = -1.6 * math.sin(ph + 0.6)
    spine = lambda t: (12 + 52 * t, 27 + lift + 3.2 * math.sin(ph * 1 - t * 7.5) * max(0, t - 0.35) * 1.8 - 7.0 * max(0, 0.32 - t) * 1.6)
    def wing(sx, front):
        root = (31 + sx, 24.5 + lift)
        tip = (root[0] + 9 - 5 * abs(flap), root[1] - 21 * flap - 2)
        el = (root[0] - 8, root[1] - 13 * flap - 3.5)
        end = (root[0] + 17, root[1] - 5.5 * flap + 1)
        c = "#E8683E" if front else "#A83A3E"
        pts = [root, el, tip, ((tip[0] + end[0]) / 2 - 2.5, (tip[1] + end[1]) / 2), end, (root[0] + 9, root[1] + 1.0)]
        inside = np.zeros(x.shape, bool)
        for (a, b), (e, f) in zip(pts, pts[1:] + pts[:1]):
            inside ^= ((b > y) != (f > y)) & (x < (e - a) * (y - b) / ((f - b) or 1e-6) + a)
        sh = 0.80 + 0.35 * np.clip((x - el[0]) / 26, 0, 1)
        put(np.where(inside, -1.0, 1.0), c, sh)
        def bone(p, q, w):
            t = np.clip(((x - p[0]) * (q[0] - p[0]) + (y - p[1]) * (q[1] - p[1])) / max(1e-6, (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2), 0, 1)
            put(np.hypot(x - p[0] - (q[0] - p[0]) * t, y - p[1] - (q[1] - p[1]) * t) - w, "#8A2A34" if front else "#6E2432")
        bone(root, el, 0.9)
        bone(el, tip, 0.7)
        bone(el, pts[3], 0.45)
        bone(el, end, 0.45)
    wing(3.5, False)
    for i in range(130):                                         # tail, body and neck: a row of balls
        t = 1 - i / 129
        a, b = spine(t)
        r = float(np.interp(t, [0, 0.10, 0.26, 0.42, 0.62, 1], [1.7, 1.7, 3.0, 3.9, 1.9, 0.35]))
        d = np.hypot(x - a, y - b) - r
        put(d, "#D8443E", 0.72 + 0.42 * np.clip((b - y) / r * 0.5 + 0.55, 0, 1))
        if t < 0.72:
            put(np.maximum(d, b + r * 0.30 - y), "#F8C878", 0.9 + 0.15 * (np.modf(t * 26)[0] > 0.5) * np.ones(x.shape))
        if i % 5 == 0 and 0.06 < t < 0.9:
            put(np.abs(x - a) * 0.9 + np.abs(y - b + r + 0.4) - 1.25 * (1.1 - t), "#FFD06A")
    a, b = spine(1.0)
    put(np.abs(x - a - 1.0) * 0.55 + np.abs(y - b) * 0.8 - 1.7, "#FFD06A")
    a, b = spine(0.0)
    put(np.hypot((x - a + 1.5) / 1.45, y - b) - 2.3, "#D8443E", 0.8 + 0.3 * np.clip((b - y) / 3 + 0.5, 0, 1))
    put(np.hypot((x - a + 5.2) / 1.7, y - b - 0.7) - 1.35, "#E0524A")
    put(np.maximum(np.hypot((x - a + 4.6) / 2.2, y - b - 1.9) - 0.95, b + 1.35 - y), "#F8C878")
    for s in (0, 1.6):
        put(np.abs((x - a - 1.6 - s) - (b - y - 2.2) * 0.9) * 0.8 + np.maximum(0, np.abs(b - y - 3.0) - 1.7) - 0.6, "#FFE8B0")
    put(np.hypot(x - a + 2.0, y - b + 0.6) - 0.75, "#FFE86A")
    put(np.hypot(x - a + 2.2, y - b + 0.6) - 0.35, "#201018")
    put(np.hypot(x - a + 7.0, y - b + 0.1) - 0.3, "#5A1A24")
    for q in (0.36, 0.44):
        u, v = spine(q)
        put(np.maximum(np.abs(x - u - (y - v) * 0.7) - 0.75, np.abs(y - v - 4.2) - 1.7), "#A83438")
    wing(0, True)
    avg = lambda v: v.reshape(H_, big, W_, big, -1).mean((1, 3))
    cov = avg(on[..., None] * 1.0)[..., 0]
    c = avg(col * on[..., None]) / np.maximum(cov, 1e-3)[..., None]
    return np.clip(c, 0, 1) ** (1 / 2.2), cov > 0.5


PICS = [dragon(k) for k in range(8)]
ds = Sheet(PICS, 40, keep=("#FFE86A", "#201018"))
kit.OWN.update(ds.ink.values())
# it flies round the peak: to the left in front, to the right behind it and smaller
CXD, CYD = 8, -232
def fly(front):
    def f(t):                                                    # 0..1, only the half that it is for
        a = 6.28319 * t
        return 128 * math.cos(a), 26 * math.sin(a) * (1 if front else 1)
    return f
for front in (True, False):
    keys = [k / 24 for k in range(25)]
    pos = [(128 * math.cos(6.28319 * t), 24 * math.sin(6.28319 * t)) for t in keys]
    size = [0.80 + 0.20 * math.sin(6.28319 * t) for t in keys]
    pos[-1], size[-1] = pos[0], size[0]
    show = (0, 1) if front else (0, 0)
    seen = [(0, 1), (0.5, 0), (1, 0)] if front else [(0, 0), (0.5, 1), (1, 1)]
    for k in range(8):
        rows = ds.rows(*PICS[k])
        if not front:
            rows = [r[::-1] for r in rows]
        a, b = k / 8, (k + 1) / 8
        layers.append(pixels(rows, ds.ink, C * 1.0, 0.38, shot.at, (CXD, CYD), moves=[move("x", 24, *[(t, round(q[0], 2)) for t, q in zip(keys, pos)], ease="line"), move("y", 24, *[(t, round(q[1], 2)) for t, q in zip(keys, pos)], ease="line"), move("scale", 24, *[(t, round(q, 3)) for t, q in zip(keys, size)], ease="line"),
            move("alpha", 24, *seen, ease="step"), move("alpha", 1.6 if False else 2, *([(0, 1), (b, 0), (1, 0)] if k == 0 else [(0, 0), (a, 1), (1, 1)] if k == 7 else [(0, 0), (a, 1), (b, 0), (1, 0)]), ease="step")]))
for i in range(12):                                              # a little snow blows by
    x, y = -170 + 340 * float(chance(i, 1.0)), -150 + 190 * float(chance(i, 2.0))
    layers.append(pixels(["x"] if i % 3 else [".x.", "xxx", ".x."], {"x": "#FFFFFF"}, C, 0.6, shot.at, (round(x, 1), round(y, 1)), moves=[move("x", 12, 26, -30, phase=i * 0.618 % 1, ease="line"), move("y", 12, -10, 26, phase=i * 0.618 % 1, ease="line"), move("alpha", 12, (0, 0), (0.15, 0.9), (0.8, 0.8), (1, 0), phase=i * 0.618 % 1)]))
write(__file__, layers + [shot.under("#5A5684" if NIGHT else "#7E88A0")], ["#1E2664", "#4A4C9E", "#9A8CC8", "#F0C0C0"], [0, 0.35, 0.58, 0.80], L, still=4.6)
