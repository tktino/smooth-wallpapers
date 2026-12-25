"""Writes live.json: The Lunar New Year: a long red and gold dragon on poles waves through a street of lanterns; an original dragon, eight dancers in gold. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
L = 24
shot = Shot((0.5, 0.74), (0, 2.5, 14), 0, 40, 200, 118, wide=420)
ROAD, WALLS, ROOF_, WIN, POST, GOLDT, LAMP, SIGN_ = range(8)


def parts(x, y, z):
    yield y + 0.0 * x, ROAD
    w = r = g = l = None
    for s in (-1, 1):                                            # houses at both sides, a gate across the street
        for i, (z0, h, a) in enumerate(((-1.6, 2.1, 1.5), (-5.0, 2.6, 1.6), (-8.6, 2.2, 1.6))):
            X, Z = x - s * (4.55 - 0.15 * i), z - z0
            k = box(X, y - h / 2, Z, 1.25, h / 2, a, 0.02)
            ro = np.maximum(np.abs(y - h - 0.30 - 0.50 * np.clip(1 - np.abs(X) / 1.7, 0, 1) ** 1.5 + 0.12 * np.clip(np.abs(Z) / a - 0.6, 0, 1) * -2) - 0.075, np.maximum(np.abs(X) - 1.72, np.abs(Z) - a - 0.25)) * 0.7
            gl = np.maximum(np.abs(np.abs(X) - 1.255) - 0.02, np.maximum(np.abs(np.abs(Z) - a * 0.5) - a * 0.27, np.abs(y - h * 0.52) - h * 0.26))
            w, r, g = (k, ro, gl) if w is None else (np.minimum(w, k), np.minimum(r, ro), np.minimum(g, gl))
    Z = z + 3.4
    pil = np.min([np.maximum(np.hypot(x - u, Z) - 0.17, np.abs(y - h / 2) - h / 2) for u, h in ((-2.9, 2.75), (-1.55, 3.35), (1.55, 3.35), (2.9, 2.75))], 0)
    beam = np.minimum(box(x, y - 2.95, Z, 1.85, 0.20, 0.12, 0.02), box(np.abs(x) - 2.3, y - 2.35, Z, 0.80, 0.16, 0.12, 0.02))
    def roof(cx, half, y0, ax):
        q = np.abs(ax - cx) / half
        return np.maximum(np.abs(y - y0 - 0.42 * np.clip(1 - np.abs(Z) / 0.75, 0, 1) - 0.22 * np.clip(q - 0.55, 0, 1) ** 2 * 3) - 0.06, np.maximum(np.abs(ax - cx) - half, np.abs(Z) - 0.70)) * 0.7
    r = np.minimum(r, np.minimum(roof(0, 2.15, 3.42, x), roof(2.35, 0.95, 2.78, np.abs(x))))
    yield w, WALLS
    yield r, ROOF_
    yield g, WIN
    yield np.minimum(pil, beam), POST
    yield box(x, y - 2.95, Z - 0.15, 0.62, 0.15, 0.03, 0.01), SIGN_


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A7A78", "#B8584A", "#3A5A6A", "#FFC878", "#C8282E", "#F0B838", "#FF6A3A", "#2A3A8A")])[m].copy()
    emit = np.zeros_like(base)
    r = m == ROAD
    base = np.where(r[:, None], base * blocks(np.stack([x, z * 0 + z, y * 0], 1), np.stack([n[:, 0] * 0, n[:, 1] * 0, n[:, 1] * 0 + 1], 1), 0.55, 0.36)[:, None], base)
    w = m == WALLS
    base = np.where(w[:, None], base * planks(y, z + x, 0.30, 5.0)[:, None], base)
    t = m == ROOF_
    base = np.where(t[:, None], base * (0.62 + 0.62 * np.abs(np.modf(np.abs(np.where(np.abs(z + 3.4) < 0.75, x, z) * 6 + 60))[0] - 0.5) * 2)[:, None], base)
    g = m == WIN
    lat = (np.abs(np.modf(np.abs(z * 3.2 + 40))[0] - 0.5) > 0.42) | (np.abs(np.modf(np.abs(y * 3.2 + 40))[0] - 0.5) > 0.42)
    base = np.where((g & lat)[:, None], rgb("#6A2A28"), base)
    emit = np.where((g & ~lat)[:, None], mix(rgb("#FF9A48"), rgb("#FFD890"), chance(np.floor(z * 1.6), np.floor(y * 1.6))) * (0.9 if not DAY else 0.12), emit)
    q = m == POST
    trim = q & (((np.abs(y - 2.95) < 0.13) & (np.abs(np.modf(np.abs(x * 2.4 + 40))[0] - 0.5) < 0.28) & (np.abs(x) > 0.7)) | (y < 0.28) | (np.abs(y - 2.45) < 0.05))
    base = np.where(trim[:, None], rgb("#F0B838"), base)
    s = m == SIGN_
    sw = s & (np.abs(np.modf(np.abs(np.hypot(np.abs(x) - 0.30, (y - 2.95) * 1.4) * 9))[0] - 0.5) < 0.2) & (np.abs(np.abs(x) - 0.30) < 0.2)
    base = np.where(sw[:, None], rgb("#F8D060"), base)
    return dict(base=base, emit=emit, gloss=np.where(q, 0.4, np.where(r, 0.12, 0.03)))


SKY_ = fade([(0, "#C8506A"), (0.3, "#6A2A78"), (1, "#1A1448")])
LIGHT = dict(sun=(-0.40, 0.66, 0.60), warm="#C8B0FF" if not DAY else "#FFF2DC", bright=0.52 if not DAY else 1.15, cool="#7A50B0", dim=0.60, lamps=[((-2.2, 2.4, 1.0), "#FF8A48", 2.4), ((2.2, 2.4, 1.0), "#FF8A48", 2.4), ((0, 2.2, -2.2), "#FFA860", 1.7)] if not DAY else [])
pic, cover, _ = shot.take(Scene(parts, surface, [((-6.4, -0.05, -10.5), (6.4, 4.4, 0.2)), ((-7.5, -0.05, 0.1), (7.5, 0.03, 9.5))], SKY_, **LIGHT))
mask = cover > 0.5
# ---- the dragon: a tube along a wave that runs through it, with fins, a mane and a head of its own
RED, FIN, HEAD_, HORN, EYE_, TOOTH, POLE, BEARD, TONGUE = range(9)


def spine(k):
    """Points along the back, from the tail (left) to the neck, in picture k of 4."""
    out = []
    for i in range(27):
        t = i / 26
        x = -2.80 + 4.10 * t
        a = 0.40 * (0.35 + 0.65 * min(1, 2.2 * t)) * (1 - 0.35 * max(0, t - 0.8) / 0.2)
        out.append((x, 1.98 + a * math.sin(6.28319 * (1.75 * t - k / 3)), 0.35 * math.sin(6.28319 * 0.9 * t + 0.6) , 0.10 + 0.19 * min(1, t * 2.6 + 0.12)))
    return out


def dragon(k):
    sp = spine(k)
    A = np.array(sp, F)
    hx, hy, hz = sp[-1][0] + 0.52, sp[-1][1] + 0.12 + 0.05 * math.sin(6.28319 * k / 3), sp[-1][2] + 0.12
    crew = [Person((sp[i][0] - 0.05, 0.10 * ((j + k) % 2) * 0.5, sp[i][2] - 0.10), 70, 0.86, robe="#F4B83A" if j % 2 else "#D83038", sash="#D83038" if j % 2 else "#F8D050", hair="#1E1618", skin=("#F0C09A", "#D8A070", "#E8B48C", "#C88A62")[j % 4], hat="band", hands=((-0.10, 1.10, 0.24), (0.14, 1.42, 0.24)), lean=5) for j, i in enumerate((2, 7, 12, 17, 22))]
    crew.append(Person((hx - 0.10, 0.05 * (k % 2), hz - 0.15), 70, 0.90, robe="#D83038", sash="#F8D050", hair="#1E1618", skin="#E8B48C", hat="band", hands=((-0.10, 1.10, 0.24), (0.14, 1.40, 0.24)), lean=4))
    tops = [(sp[i][0], sp[i][1], sp[i][2]) for i in (2, 7, 12, 17, 22)] + [(hx, hy - 0.1, hz)]

    def near(x, y, z):
        best, tt = np.full(x.shape, 9.0, F), np.zeros(x.shape, F)
        for i in range(26):
            a, b = A[i], A[i + 1]
            v = b[:3] - a[:3]
            q = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1] + (z - a[2]) * v[2]) / (v @ v), 0, 1)
            d = np.sqrt((x - a[0] - q * v[0]) ** 2 + (y - a[1] - q * v[1]) ** 2 + (z - a[2] - q * v[2]) ** 2) - (a[3] + (b[3] - a[3]) * q)
            new = d < best
            best, tt = np.where(new, d, best), np.where(new, i + q, tt)
        return best, tt

    def q(x, y, z):
        yield from crowd(crew, x, y, z)
        d, t = near(x, y, z)
        yield d, RED
        cy = np.interp(t, np.arange(27), A[:, 1])
        cz = np.interp(t, np.arange(27), A[:, 2])
        rr = np.interp(t, np.arange(27), A[:, 3])
        up = (y - cy) / rr
        fin = np.maximum(np.maximum(np.abs(z - cz) - 0.035, d - 0.12 - 0.09 * np.abs(np.modf(t * 1.5)[0] - 0.5) * 2), 0.55 * rr - (y - cy)) * 0.7
        fringe = np.maximum(np.maximum(np.abs(np.abs(z - cz) - rr * 0.92) - 0.03, d - 0.16 - 0.05 * np.sin(x * 44)), (y - cy) + 0.25 * rr) * 0.7
        yield np.minimum(fin, fringe), FIN
        X, Y, Z = x - hx, y - hy, z - hz
        X, Y = spin(X, Y, 6 * math.sin(6.28319 * k / 3))
        h = melt(ball(X, Y, Z, 0.44, 0.37, 0.38), box(X - 0.46, Y - 0.02, Z, 0.30, 0.11, 0.23, 0.09), 0.12)
        h = np.minimum(h, ball(X - 0.76, Y - 0.15, np.abs(Z) - 0.12, 0.105))
        jaw = box(*(lambda s: (s[0] - 0.40, s[1] + 0.02))(spin(X, Y + 0.24, -16)), Z, 0.32, 0.06, 0.20, 0.05)
        yield np.minimum(h, jaw), HEAD_
        ho = np.min([stick(X, Y, np.abs(Z), p_, q_, a_, b_) for p_, q_, a_, b_ in (((-0.05, 0.30, 0.17), (-0.36, 0.66, 0.26), 0.055, 0.045), ((-0.36, 0.66, 0.26), (-0.42, 0.90, 0.24), 0.045, 0.015), ((-0.27, 0.56, 0.23), (-0.52, 0.60, 0.32), 0.035, 0.012))], 0)
        yield ho, HORN
        yield ball(X - 0.22, Y - 0.22, np.abs(Z) - 0.24, 0.125), EYE_
        te = np.maximum(np.abs(np.modf(np.abs(X * 8 + 20))[0] - 0.5) / 8 - 0.028, np.maximum(np.abs(Y + 0.115) - 0.05, np.maximum(np.abs(np.abs(Z) - 0.17) - 0.02, np.abs(X - 0.52) - 0.22)))
        yield te, TOOTH
        ma = np.min([np.maximum(np.hypot(X - u, Y - v) - s - 0.05 * np.sin(np.arctan2(Y - v, X - u) * 8), np.abs(Z) - w_) for u, v, s, w_ in ((-0.32, 0.12, 0.34, 0.30), (-0.46, -0.10, 0.30, 0.24), (-0.10, 0.34, 0.16, 0.10))], 0) * 0.7
        be = np.min([stick(X, Y, Z, (0.40, -0.30, u), (0.24 + 0.06 * i, -0.66, u * 1.4), 0.05, 0.012) for i, u in enumerate((-0.12, -0.04, 0.04, 0.12))], 0)
        wh = np.min([stick(X, Y, np.abs(Z), (0.72, 0.08, 0.20), (1.02, 0.26, 0.42), 0.022, 0.016), stick(X, Y, np.abs(Z), (1.02, 0.26, 0.42), (1.22, 0.08, 0.50), 0.016, 0.008)], 0)
        yield np.minimum(ma, np.minimum(be, wh)), BEARD
        yield box(X - 0.44, Y + 0.23, Z, 0.24, 0.025, 0.10, 0.02), TONGUE
        yield np.min([stick(x, y, z, (u + 0.12, 0.72, w + 0.14), (u, v, w), 0.028) for u, v, w in tops], 0), POLE

    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#D8242C", "#F8B830", "#E02A30", "#F8D878", "#FFFFFF", "#FFFFFF", "#C89048", "#FFF0C8", "#F06A8A")] + [V(1, 1, 1)] * 76)[m].copy()
        dress(crew, p, m, base)
        r = m == RED
        if r.any():
            d, t = near(x[r], y[r], z[r])
            cy, cz, rr = (np.interp(t, np.arange(27), A[:, i]) for i in (1, 2, 3))
            a = np.arctan2(z[r] - cz, y[r] - cy)
            u, i = t * 2.4, np.floor(a * 4.2)
            u = u + 0.5 * (i % 2)
            k_ = np.hypot(np.modf(u)[0] - 0.80, (a * 4.2 - i) - 0.5)
            c = np.where((k_ < 0.46)[:, None], rgb("#E8303A"), np.where((k_ < 0.62)[:, None], rgb("#F8C040"), rgb("#B81824")))
            belly = np.cos(a) < -0.45
            c = np.where(belly[:, None], rgb("#F8D070") * np.where(np.modf(t * 2.4)[0] < 0.22, 0.72, 1)[:, None], c)
            base[r] = c
        fi = m == FIN
        base = np.where((fi & (np.modf(np.abs(x * 9 + 40))[0] < 0.4))[:, None], rgb("#F07A28"), base)
        h = m == HEAD_
        X, Y, Z = x - hx, y - hy, z - hz
        X, Y = spin(X, Y, 6 * math.sin(6.28319 * k / 3))
        base = np.where((h & ((np.abs(Y + 0.06) < 0.03) & (X > 0.3) | (np.hypot(X - 0.22, Y - 0.22) < 0.20) & (np.abs(Z) > 0.18) | ((np.hypot(X - 0.02, Y + 0.10) < 0.09))))[:, None], rgb("#F8C840"), base)
        base = np.where((h & (np.hypot(X - 0.82, Y - 0.15) < 0.045))[:, None], rgb("#5A1018"), base)
        e = m == EYE_
        base = np.where((e & (np.hypot(X - 0.27, Y - 0.22) < 0.060) & (np.abs(Z) > 0.28))[:, None], rgb("#181018"), base)
        b = m == BEARD
        base = np.where((b & (np.modf(np.abs(np.arctan2(Y, X) * 6 + 20))[0] < 0.35))[:, None], rgb("#F8C050"), base)
        return dict(base=base, gloss=np.where(h | (m == HORN) | r, 0.12, 0.05))
    return Scene(q, f, [((-3.45, -0.05, -0.75), (3.3, 3.35, 1.0))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.25})


dv = Shot(shot.at, (0, 2.5, 14), 0, 40, 132, 6, wide=278)
PICS = []
for k in range(3):
    a, b, _ = dv.take(dragon(k))
    PICS.append((a, b > 0.5))
sheet = Sheet([(pic, mask), *PICS[:2]], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(40, 12, 0.36)] if not DAY else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.25)
# strings of lanterns over the street
def lampion(w_, h_, a, b):
    Y, X = (np.mgrid[0:h_ * 3, 0:w_ * 3] + 0.5) / 3
    X, Y = X - w_ / 2, Y - h_ / 2
    k = np.hypot(X / (w_ * 0.48), Y / (h_ * 0.30))
    on = k < 1
    c = mix(rgb(a), rgb(b), np.clip(1.15 - k * 1.05, 0, 1).ravel()).reshape(*X.shape, 3)
    c = c * (0.80 + 0.20 * np.cos(np.arcsin(np.clip(X / (w_ * 0.48 * np.sqrt(np.clip(1 - (Y / (h_ * 0.30)) ** 2, 0.02, 1))), -1, 1)) * 7))[..., None]
    for y0 in (-1, 1):
        cap = (np.abs(Y - y0 * h_ * 0.30) < 1.0) & (np.abs(X) < w_ * 0.20)
        c[cap], on = rgb("#F0C050"), on | cap
    t = (np.abs(X) < 0.8) & (np.abs(Y) > h_ * 0.30) & (np.abs(Y) < h_ * 0.49)
    c[t], on = rgb("#F0B040"), on | t
    m = on.reshape(h_, 3, w_, 3).mean((1, 3))
    c = (c * on[..., None]).reshape(h_, 3, w_, 3, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]
    return np.clip(c, 0, 1) ** (1 / 2.2), m > 0.5
LA = [lampion(19, 24, "#C81E22", "#FFB850"), lampion(14, 18, "#C83A18", "#FFD070")]
ls = Sheet(LA, 30)
kit.OWN.update([*ls.ink.values(), "#4A2030"])
for row, (y0, sag, n, k, z) in enumerate(((-262, 26, 7, 1, 1.0), (-214, 22, 5, 0, 1.0))):
    for i in range(n):
        t = (i + 0.5) / n
        x = -200 + 400 * t
        y = y0 + sag * math.sin(math.pi * t)
        if row and abs(x) < 90:
            continue
        if not DAY and i % 2 == row:
            layers += halo(shot.at, [(round(x, 1), round(y + 18, 1), 44)], "#FF9A48", 0.24, every=6, levels=2)
        layers.append(hang(ls.rows(*LA[k]), ls.ink, C * z, 0.35 + 0.1 * row, shot.at, (round(x, 1), round(y, 1)), (6, 8)[i % 2], -4, 4, -4, phase=(i * 0.2 + row * 0.4) % 1))
sway = [move("x", 8, -9, 9, -9), move("y", 2, 0, -3, 0)]
for k, (a, b) in enumerate(PICS):
    keys = [(0, 1), (0.3333, 0), (1, 0)] if k == 0 else [(0, 0), (0.6667, 1), (1, 1)] if k == 2 else [(0, 0), (0.3333, 1), (0.6667, 0), (1, 0)]
    layers.append(lone(sheet.rows(a, b), sheet.ink, C, 0.45, shot.at, (-12, 26), dv.hold, moves=[*sway, move("alpha", 1.5, *keys, ease="step")]))
for i in range(20):                                              # red and gold paper
    ph, t = i * 0.618 % 1, (12, 8)[i % 2]
    layers.append(pixels(["xx"] if i % 3 else ["xx", "xx"], {"x": ("#F8C840", "#F0404A", "#FF9A48")[i % 3]}, C, 0.6, shot.at, (round(-190 + 380 * ((i * i * 0.382 + 0.1) % 1), 1), -240), moves=[move("y", t, 0, 420, phase=ph, ease="line"), move("x", t, 0, 18, -12, 10, 0, phase=ph), move("turn", t, 0, 360, phase=ph, ease="line"), move("alpha", t, (0, 0), (0.12, 1), (0.88, 1), (1, 0), phase=ph)]))
kit.OWN.update(["#F8C840", "#F0404A", "#FF9A48"])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, [*layers, shot.under(low)], ["#140F40", "#3A1E66", "#7A3078", "#C8506A"], [0, 0.35, 0.56, 0.72], L, still=2.4)
