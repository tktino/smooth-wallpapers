"""Writes live.json: A five-storied tower among red maples; leaves come down on the stone path, lanterns glow, mist lies on the hills. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#FCE0C8"), (0.4, "#F0C8C0"), (1, "#C8A8C8")]) if DAY else fade([(0, "#6A4A8A"), (0.4, "#342E70"), (1, "#141444")])
LIGHT = dict(sun=(-0.55, 0.46, 0.68), warm="#FFE4BC" if DAY else "#A0A0F0", bright=1.12 if DAY else 0.52, cool="#C0A8D8" if DAY else "#5A50A8", dim=0.70)
AT = (0.5, 0.735)
shot = Shot(AT, (0, 2.6, 30), 0, 16.0, 202, 128, wide=486)
C = shot.cell
VERM, WHITEM, ROOFM, GOLDM, STONEM, PATH, MOSSM, RED, BARK, LIGHTM, WOODD, GRND = range(12)
# five floors: height of the floor, half as wide, half as wide the roof
FLOORS = []
y0 = 1.0
for i in range(5):
    hw = 1.62 - 0.20 * i
    FLOORS.append((y0, hw, hw + 1.18 - 0.08 * i, 1.12 if i == 0 else 0.80 - 0.03 * i))
    y0 += (1.12 if i == 0 else 0.80 - 0.03 * i) + 0.72
TOP_ = y0 - 0.05
TREES = [(-5.4, 1.5, 3.3, 1.55, 0), (5.7, 0.6, 3.6, 1.7, 1), (-9.6, -2.5, 4.3, 2.1, 2), (10.0, -3.0, 4.4, 2.1, 0), (-3.9, -4.0, 3.6, 1.5, 1), (4.2, -4.6, 3.8, 1.5, 2), (-7.9, 6.2, 2.3, 1.25, 1), (8.3, 6.8, 2.1, 1.2, 0), (14.6, 0.5, 4.0, 2.0, 1), (-14.4, 0.8, 4.0, 2.0, 0)]
LAN = [(-2.55, 6.6), (2.55, 6.6), (-3.1, 11.2), (3.1, 11.2)]


def parts(x, y, z):
    ax, az = np.abs(x), np.abs(z)
    m_ = np.maximum(ax, az)
    v = w = r = g = d = None
    for i, (h0, hw, rw, hh) in enumerate(FLOORS):
        Y = y - h0
        e = np.maximum(m_ - hw + 0.10, np.abs(Y - hh / 2) - hh / 2)
        w = e if w is None else np.minimum(w, e)
        # posts and beams
        n_ = 4 if i < 3 else 3
        st = 2 * hw / (n_ - 1)
        near = lambda q: np.abs(q - np.clip(np.round((q + hw) / st), 0, n_ - 1) * st + hw)
        po = np.minimum(np.maximum(near(x), np.abs(az - hw)), np.maximum(near(z), np.abs(ax - hw))) - 0.075
        po = np.maximum(po, np.abs(Y - hh / 2) - hh / 2)
        be = np.maximum(np.abs(m_ - hw + 0.02) - 0.07, np.minimum(np.abs(Y - hh + 0.09) - 0.09, np.abs(Y - 0.04) - 0.05))
        rail = np.maximum(np.abs(m_ - hw - 0.34) - 0.03, np.minimum(np.abs(Y - 0.34) - 0.03, np.maximum(np.abs(np.modf(np.abs(np.where(ax > az, z, x)) / 0.32 + 0.5)[0] - 0.5) * 0.32 - 0.022, np.abs(Y - 0.17) - 0.17))) if i else np.full(x.shape, 9.0, F)
        e = np.minimum(np.minimum(po, be), rail)
        v = e if v is None else np.minimum(v, e)
        # brackets below the eaves: three steps
        e = np.maximum(m_ - hw - 0.10 - np.floor(np.clip((Y - hh) / 0.10, 0, 2)) * 0.18, np.abs(Y - hh - 0.14) - 0.15)
        g = e if g is None else np.minimum(g, e)
        # the roof: hollow slope, corners that rise
        t = np.clip((rw - m_) / (rw - hw * 0.72), 0, 1.2)
        corner = np.clip(np.minimum(ax, az) / np.maximum(m_, 0.01), 0, 1) ** 5 * np.clip(m_ / rw, 0, 1) ** 3
        s_ = hh + 0.22 + 0.62 * t ** 1.55 + 0.34 * corner
        e = np.maximum(np.maximum(np.abs(Y - s_) - 0.075, m_ - rw), hw * 0.55 - m_) * 0.62
        r = e if r is None else np.minimum(r, e)
        hip = np.maximum(np.hypot((ax - az) * 0.707, Y - s_ - 0.09) - 0.065, np.maximum(m_ - rw - 0.03, hw * 0.6 - m_)) * 0.7
        r = np.minimum(r, hip)
        b = np.hypot(np.hypot(ax - rw + 0.06, az - rw + 0.06), Y - hh - 0.36) - 0.075
        d = b if d is None else np.minimum(d, b)
    q = np.hypot(x, z)
    fin = np.minimum(np.maximum(q - 0.045, np.abs(y - TOP_ - 1.35) - 1.4), np.maximum(m_ - 0.30, np.abs(y - TOP_ - 0.10) - 0.18))
    fin = np.min([fin, *[np.maximum(np.abs(q - 0.21 + 0.012 * k) - 0.03, np.abs(y - TOP_ - 0.62 - 0.19 * k) - 0.035) for k in range(8)], np.hypot(q, y - TOP_ - 2.75) - 0.10, np.hypot(q, y - TOP_ - 2.45) - 0.075], 0)
    yield w, WHITEM
    yield v, VERM
    yield g * 0.9, WOODD
    yield r, ROOFM
    yield np.minimum(d, fin), GOLDM
    # stone base with steps, the path, lanterns of stone
    s = np.minimum(box(x, y - 0.42, z, 2.55, 0.42, 2.55, 0.02), box(x, y - 0.88, z, 2.25, 0.12, 2.25, 0.02))
    for k in range(5):
        s = np.minimum(s, box(x, y - 0.09 - 0.18 * k, z - 3.55 + 0.24 * k, 0.95, 0.10, 0.18, 0.01))
    lg = None
    for u, c in LAN:
        X, Z = x - u, z - c
        e = np.min([box(X, y - 0.10, Z, 0.34, 0.10, 0.34, 0.02), np.maximum(np.hypot(X, Z) - 0.11, np.abs(y - 0.62) - 0.50), box(X, y - 1.14, Z, 0.27, 0.06, 0.27, 0.02), np.maximum(np.maximum(np.abs(np.abs(X) - 0.19), np.abs(np.abs(Z) - 0.19)) * 0 + np.maximum(np.minimum(np.abs(np.abs(X) - 0.19), 9), np.abs(np.abs(Z) - 0.19)) - 0.04, np.abs(y - 1.36) - 0.18), np.maximum(np.maximum(np.abs(X), np.abs(Z)) - 0.42 + (y - 1.54) * 1.2, np.abs(y - 1.66) - 0.12), ball(X, y - 1.84, Z, 0.08, 0.10, 0.08)], 0)
        s = np.minimum(s, e * 0.9)
        e = box(X, y - 1.36, Z, 0.17, 0.17, 0.17)
        lg = e if lg is None else np.minimum(lg, e)
    yield s, STONEM
    yield lg, LIGHTM
    ps = np.maximum(np.maximum(ax - 0.98 - 0.02 * z, 3.7 - z), y - 0.05 - 0.02 * rough(x * 3, z * 3, 0.0, 2))
    yield ps, PATH
    yield np.maximum(y - 0.12 * rough(x * 0.7, z * 0.7, 0.0, 3) + 0.03 - 0.05 * np.clip(-z - 6, 0, 9), z - 27), GRND
    # maples
    f = t_ = None
    for j, (u, c, h, k, hue) in enumerate(TREES):
        e = np.min([stick(x, y, z, (u, -0.1, c), (u + 0.25, h * 0.62, c), 0.16 * k, 0.10 * k), stick(x, y, z, (u + 0.25, h * 0.60, c), (u - 0.75 * k, h * 1.05, c + 0.2), 0.09 * k, 0.05), stick(x, y, z, (u + 0.25, h * 0.55, c), (u + 0.95 * k, h, c), 0.09 * k, 0.05)], 0)
        t_ = e if t_ is None else np.minimum(t_, e)
        far_ = np.sqrt((x - u) ** 2 + (y - h) ** 2 + (z - c) ** 2) - 1.75 * k
        e = np.where(far_ < 0.6, 9.0, far_)
        nr = far_ < 0.6
        if nr.any():
            X, Y, Z = x[nr] - u, y[nr] - h, z[nr] - c
            b = np.full(X.shape, 9.0, F)
            for q_ in range(15):
                a_, o = q_ * 2.4 + j, 1 - 2 * (q_ + 0.5) / 15
                rr = math.sqrt(1 - o * o) * 1.05 * k
                b = np.minimum(b, ball(X - rr * math.cos(a_), Y - o * 0.72 * k - 0.1, Z - rr * math.sin(a_) * 0.8, 0.62 * k, 0.36 * k, 0.58 * k))
            e[nr] = b + 0.10 * k * (rough(X * 3.2, Y * 3.2, Z * 3.2 + j, 2) - 0.45)
        f = e if f is None else np.minimum(f, e)
    yield f * 0.75, RED
    yield t_, BARK


LEAF = [("#B8242E", "#F05A3A"), ("#D8481E", "#FFA03A"), ("#A01E3A", "#E8483E")]


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8432E", "#F8EEDC", "#4A4658", "#D8A040", "#9A94A0", "#C0B4AC", "#5A8A3E", "#D83A2E", "#5A3A30", "#FFE8B0", "#A83A2A", "#8A7A48")])[m].copy()
    emit = np.zeros_like(base)
    k = rough(x * 4, y * 4, z * 4, 3)
    # roofs with rows of tiles
    t = m == ROOFM
    u = np.where(np.abs(n[:, 0]) > np.abs(n[:, 2]), z, x)
    til = np.abs(np.modf(np.abs(u / 0.17) + 40)[0] - 0.5)
    base = np.where(t[:, None], base * (0.72 + 0.75 * til + 0.2 * k)[:, None], base)
    under = t & (n[:, 1] < -0.2)
    base = np.where(under[:, None], np.where((til < 0.2)[:, None], rgb("#F0D8B0"), rgb("#A8342A")), base)
    # paper doors that glow
    t = (m == WHITEM) & (np.abs(n[:, 1]) < 0.4)
    for (h0, hw, rw, hh) in FLOORS:
        i = t & (y > h0) & (y < h0 + hh)
        st = 2 * hw / 3
        c = np.modf(np.abs((u + hw) / st) + 0.0)[0]
        o = i & (np.abs(c - 0.5) < 0.30) & (y > h0 + 0.14) & (y < h0 + hh - 0.24)
        lat = (np.abs(np.modf(c * 6)[0] - 0.5) > 0.40) | (np.abs(np.modf((y - h0) * 6)[0] - 0.5) > 0.42)
        emit[o & ~lat] = rgb("#FFC060") * (0.30 if DAY else 0.95)
        base[o & lat] = rgb("#7A3A28")
    t = (m == STONEM) | (m == PATH)
    r = np.floor(z / 0.62)
    e = (np.modf(np.abs(z / 0.62) + 40)[0] < 0.07) | (np.modf(np.abs(x / 0.70 + 0.5 * (r % 2)) + 40)[0] < 0.05)
    base = np.where(t[:, None], base * (0.72 + 0.45 * k + 0.12 * chance(np.floor(x / 0.70 + 0.5 * (r % 2)), r))[:, None], base)
    base = np.where(((m == PATH) & e)[:, None], base * 0.62, base)
    mo = (m == STONEM) & (rough(x * 2.2, y * 2.2, z * 2.2, 3) > 0.62)
    base = np.where(mo[:, None], rgb("#6A8A4A") * (0.7 + 0.5 * k)[:, None], base)
    # the ground: moss with fallen leaves
    t = (m == GRND) | (m == PATH)
    g = mix(rgb("#5A6A34"), rgb("#8A9A48"), np.clip(k * 1.6 - 0.3, 0, 1))
    base = np.where((m == GRND)[:, None], g, base)
    s_ = 0.17
    i, j = np.floor(x / s_), np.floor(z / (s_ * 1.6))
    c = chance(i, j)
    dens = np.where(m == PATH, 0.10, 0.30 + 0.55 * np.clip(rough(x * 0.5, z * 0.5, 3.0, 2) * 2 - 0.6, 0, 1))
    lf = t & (c < dens) & (np.hypot(x / s_ - i - 0.5, z / (s_ * 1.6) - j - 0.5) < 0.42)
    lc = np.stack([rgb(q) for q in ("#D83A2E", "#F0702E", "#F8B040", "#A8243A")])[(chance(i, j, 2.0) * 3.99).astype(int)]
    base = np.where(lf[:, None], lc, base)
    # leaves of the trees
    t = m == RED
    who = np.argmin([np.hypot(x - q[0], z - q[1]) + 0.3 * np.abs(y - q[2]) for q in TREES], 0)
    hue = np.array([q[4] for q in TREES])[who]
    a = np.stack([rgb(q[0]) for q in LEAF])[hue]
    b = np.stack([rgb(q[1]) for q in LEAF])[hue]
    f = np.clip(0.55 * n[:, 1] + 0.75 * (rough(x * 8, y * 8, z * 8, 2) - 0.2), 0, 1)[:, None]
    base = np.where(t[:, None], a * (1 - f) + b * f, base)
    t = m == BARK
    base = np.where(t[:, None], base * (0.6 + 0.7 * k)[:, None], base)
    t = m == LIGHTM
    emit = np.where(t[:, None], rgb("#FFD080") * (0.55 if DAY else 1.2), emit)
    return dict(base=base, emit=emit, gloss=np.where(m == GOLDM, 0.6, 0.04), thin=np.where(m == RED, 0.45, 0))


def far_back(o, d):
    """Hills behind hills, with mist between them; and the round sun or the moon."""
    x, y, ok = far_away(d)
    out = [(far(np.broadcast_to(rgb("#FFF4DC" if DAY else "#F0ECFF") * (1.25 if DAY else V(8.0, 5.6, 2.5)), (len(x), 3))), ok & (np.hypot(x - 13.5, y - 21) < (7.2 if DAY else 5.0)))]
    cols = [("#D8A8B8", "#F4D0C4"), ("#B07A98", "#E8B8B0"), ("#8A5A78", "#C88A8A")] if DAY else [("#3E3478", "#5A4688"), ("#2C2660", "#4A3A7A"), ("#1E1A48", "#3A2E60")]
    for k, (h, a) in enumerate(((3.0, 22.0), (0.5, 15.0), (-1.5, 9.0))):
        e = h + a * (rough(x / 24 + 3.1 * k, k * 7.0, 0.0, 5) - 0.25)
        t = np.clip((e - y) / (a * 0.65), 0, 1)
        tr = rough(x * 0.9 + k, y * 0.9, 0.0, 3)
        out.append((far(mix(rgb(cols[k][0]) , rgb(cols[k][1]), np.clip(t ** 1.4 + 0.25 * (tr - 0.5) * (1 - t), 0, 1))), ok & (y < e)))
    return layer(out)


LAMPS = [((0, 1.7, 2.4), "#FFB860", 1.6)] + [((u, 1.4, c + 0.3), "#FFC070", 0.8) for u, c in LAN]
scene = Scene(parts, surface, [((-17, -0.5, -9), (17, 6.8, 26)), ((-3.1, 0, -3.1), (3.1, TOP_ + 3.0, 4.0))], SKY_, lamps=[] if DAY else LAMPS, **LIGHT)
pic, cover, _ = shot.take(scene, far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 90)
kit.OWN.update(sheet.ink.values())
layers = [] if DAY else [*stars(60, 9, 0.36)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# leaves of the maple: five points, seen in three positions while they fall
LEAFP = [["..x....", "..xx.x.", "xxxxxx.", ".xxxxxx", "..xxxx.", ".xx.s..", "....s.."], [".......", ".xx..x.", "..xxxx.", ".xxxxx.", "..ss...", ".s.....", "......."], ["...x...", ".x.x.x.", ".xxxxx.", "xxxxxxx", "..xxx..", "...s...", "...s..."]]
HUE = [("#E8402E", "#8A2A20"), ("#F88030", "#A84A1E"), ("#FFC048", "#B87A20"), ("#C02A40", "#6A1A28")]
if not DAY:
    HUE = [("#B83A48", "#5A1E30"), ("#C8603A", "#6A3420"), ("#D89A50", "#7A5A30"), ("#8A2A4A", "#4A1830")]
kit.OWN.update([c for h in HUE for c in h])
r_ = np.random.RandomState(4)
for i in range(22):
    a, b = HUE[i % 4]
    x0 = round(-230 + 460 * ((i * 0.618) % 1), 1)
    T_ = (12, 8, 12, 24)[i % 4]
    y0, y1 = (-250, 210)
    sw = float(r_.uniform(14, 34))
    n_ = 3 if T_ < 24 else 6
    layers.append(pixels(LEAFP[i % 3], {"x": a, "s": b}, C * (0.85 + 0.45 * r_.rand()), 0.55 + 0.01 * (i % 9), AT, (x0, 0), moves=[move("y", T_, y0, y1, phase=round((i * 0.382) % 1, 3), ease="line"), move("x", T_ / n_, -sw, sw, -sw, phase=round(r_.rand(), 2)), move("turn", T_ / n_, -50, 40, -50, phase=round(r_.rand(), 2)), move("alpha", T_, (0, 0), (0.08, 1), (0.90, 1), (1, 0), phase=round((i * 0.382) % 1, 3))]))
# light in the lanterns, mist that drifts
for i, (u, c) in enumerate(LAN):
    a, b = shot.spot(u, 1.36, c)
    layers += halo(AT, [(a, b, 26)], "#FFC870", 0.16 if DAY else 0.40, every=6, depth=0.45, levels=3)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#C0A4C8", "#E0B8C4", "#F4D0C4", "#FCE0C8"] if DAY else ["#121240", "#26245E", "#443A7C", "#6A4A8A"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.50, 0.66], L, still=2.2)
