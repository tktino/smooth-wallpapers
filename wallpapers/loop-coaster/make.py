"""Writes live.json: A roller coaster runs through its loop: hands up! A big wheel turns behind it, flags wave. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.78), (0, 3.4, 17), 0, 33, 214, 100, wide=440)
GRASS, RAIL, SPINE, TIE, POST, TENT, BOOTH, TREE = range(8)
CX, CY, R0 = 0.0, 3.15, 2.35
# the way of the train: in from the left, once around the loop, out to the right; it is a little wider below than above
def way(u):
    """u from 0 to 1; gives x, y, z and the angle of travel."""
    if u < 0.30:
        k = u / 0.30
        return -9.0 + 9.0 * k, 0.80 + 0.55 * math.sin(k * math.pi) ** 2 * 0 + 0.0, -0.45, 0.0
    if u > 0.70:
        k = (u - 0.70) / 0.30
        return 9.0 * k, 0.80, 0.45, 0.0
    a = (u - 0.30) / 0.40 * 2 * math.pi
    r = R0 * (1.0 - 0.10 * (1 - math.cos(a)) / 2)
    return CX + r * math.sin(a) * 0.94, CY - r * math.cos(a), -0.45 + 0.90 * (u - 0.30) / 0.40, a


PTS = [way(i / 220) for i in range(221)]
NODES = np.array([[p[0], p[1], p[2], -math.sin(p[3]), math.cos(p[3])] for p in PTS], F)      # with the direction to the inside


def parts(x, y, z):
    b = 0.14 * chance(np.floor(x * 11), np.floor(z * 8)) * (0.5 + rough(x * 0.8, z * 0.8))
    yield (y - b) * 0.5, GRASS
    sh = x.shape
    X, Y, Z = x.ravel(), y.ravel(), z.ravel()
    rail, spine, tie = [np.full(X.shape, 0.7, F) for _ in range(3)]
    A, B = NODES[:-1], NODES[1:]
    near_ = np.where((np.abs(Z) < 1.6))[0]
    for s in range(0, len(near_), 20000):
        i = near_[s:s + 20000]
        px, py, pz = X[i][:, None], Y[i][:, None], Z[i][:, None]
        dx, dy, dz = (B - A)[:, 0], (B - A)[:, 1], (B - A)[:, 2]
        k = np.clip(((px - A[:, 0]) * dx + (py - A[:, 1]) * dy + (pz - A[:, 2]) * dz) / (dx * dx + dy * dy + dz * dz), 0, 1)
        qx, qy, qz = px - A[:, 0] - k * dx, py - A[:, 1] - k * dy, pz - A[:, 2] - k * dz
        nx, ny = A[:, 3], A[:, 4]
        up = qx * nx + qy * ny                                   # to the inside of the bend
        al = qx * ny - qy * nx
        e = np.sqrt(up ** 2 + al ** 2 + (np.abs(qz) - 0.26) ** 2) - 0.055
        rail[i] = np.minimum(rail[i], e.min(1))
        e = np.sqrt((up + 0.26) ** 2 + al ** 2 + qz ** 2) - 0.105
        spine[i] = np.minimum(spine[i], e.min(1))
        j = np.arange(0, len(A), 4)
        ax, ay, az = A[j, 0], A[j, 1], A[j, 2]
        qx, qy, qz = px - ax, py - ay, pz - az
        up, al = qx * A[j, 3] + qy * A[j, 4], qx * A[j, 4] - qy * A[j, 3]
        h = np.clip(-up / 0.26, 0, 1)
        e = np.maximum(np.sqrt(al ** 2 + (np.abs(qz) - 0.26 * (1 - h)) ** 2) - 0.040, np.maximum(up - 0.02, -up - 0.28))
        tie[i] = np.minimum(tie[i], e.min(1))
    yield rail.reshape(sh), RAIL
    yield spine.reshape(sh), SPINE
    yield tie.reshape(sh), TIE
    p = None
    for a, b, c, d in (((0.0, 5.40, -0.1), (0, 8.1, -1.3), 0.10, 0.1), ((-3.3, 0, -1.9), (-2.35, 3.6, -0.45), 0.10, 0.09), ((3.3, 0, -1.7), (2.35, 3.6, -0.15), 0.10, 0.09), ((-4.6, 0, -0.45), (-4.6, 0.55, -0.45), 0.09, 0.09), ((-7.2, 0, -0.45), (-7.2, 0.55, -0.45), 0.09, 0.09), ((4.6, 0, 0.45), (4.6, 0.55, 0.45), 0.09, 0.09), ((2.4, 0, 0.45), (2.4, 0.55, 0.45), 0.09, 0.09), ((-2.4, 0, -0.45), (-2.4, 0.55, -0.45), 0.09, 0.09), ((7.2, 0, 0.45), (7.2, 0.55, 0.45), 0.09, 0.09)):
        if a[1] > 5:
            continue
        e = stick(x, y, z, a, b, c, d)
        p = e if p is None else np.minimum(p, e)
    yield p, POST
    t = None
    for u, w, r, h in ((-3.7, -5.6, 1.5, 1.5), (3.9, -6.2, 1.7, 1.6), (0.3, -7.6, 1.4, 1.3)):
        q, a = np.hypot(x - u, z - w), np.arctan2(z - w, x - u)
        rr = r * (1 + 0.03 * np.cos(a * 12))
        e = np.maximum(q - rr * 0.92, np.abs(y - h / 2) - h / 2)
        e = np.minimum(e, turned(q / (1 + 0.03 * np.cos(a * 12)), y, [(h - 0.12, r * 1.08), (h + 0.05, r * 1.05), (h + 0.6, r * 0.45), (h + 1.25, 0.05), (h + 1.3, 0.0)]))
        t = e if t is None else np.minimum(t, e)
    yield t * 0.75, TENT
    q = np.min([ball(x - u, y - v, z - w, s) for u, v, w, s in ((-6.0, 0.9, -7.5, 1.3), (6.4, 1.0, -7.5, 1.4), (1.9, 0.8, -8.6, 1.1), (-1.8, 0.8, -8.8, 1.1), (-7.6, 0.9, -5.5, 1.2), (8.0, 0.9, -5.0, 1.2))], 0)
    yield (q + 0.3 * (rough(x * 2.6, y * 2.6, z * 2.6, 4) - 0.5)) * 0.65, TREE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#6AA848", "#FFF4E4", "#F0503E", "#F8C040", "#4AA8D8", "#FFFFFF", "#F8B040", "#4E9444")])[m].copy()
    g = m == GRASS
    c = mix(rgb("#4E9040"), rgb("#9AC858"), np.clip(rough(x * 1.2, z * 1.2, 0.0, 4) * 1.6 - 0.3, 0, 1)) * (0.80 + 0.3 * chance(np.floor(x * 11), np.floor(z * 8)))[:, None]
    fl = chance(np.floor(x * 7), np.floor(z * 5), 3.0) < 0.04
    c = np.where(fl[:, None], np.stack([rgb("#FFFFFF"), rgb("#F8D040"), rgb("#F08AB0")])[(chance(np.floor(x * 7), np.floor(z * 5), 7.0) * 2.99).astype(int)], c)
    pa = np.abs(z - 2.9 - 0.35 * np.sin(x * 0.8)) < 0.85
    c = np.where(pa[:, None], rgb("#E8CCA0") * (0.86 + 0.2 * rough(x * 5, z * 5, 0.0, 3))[:, None], c)
    base = np.where(g[:, None], c, base)
    t = m == TENT
    if t.any():
        k = np.argmin([np.hypot(x[t] - u, z[t] - w) for u, w in ((-3.7, -5.6), (3.9, -6.2), (0.3, -7.6))], 0)
        q = np.array(((-3.7, -5.6), (3.9, -6.2), (0.3, -7.6)))[k]
        a = np.arctan2(z[t] - q[:, 1], x[t] - q[:, 0]) / 6.28319 * 12 + 24
        base[t] = np.where((np.modf(np.abs(a + 0.25))[0] < 0.5)[:, None], np.stack([rgb("#F0503E"), rgb("#3A8AD8"), rgb("#9A5AD0")])[k], rgb("#FFF6EA"))
    r = m == TREE
    base = np.where(r[:, None], base * (0.68 + 0.6 * rough(x * 5, y * 5, z * 5, 3))[:, None], base)
    d = np.clip((-z - 4.0) / 16, 0, 0.4)
    base = mix(base, np.broadcast_to(rgb("#B8D8E8" if DAY else "#3A4480"), base.shape), d)
    return dict(base=base, gloss=np.where((m == RAIL) | (m == SPINE), 0.4, 0.04), emit=np.where((t & (n[:, 1] < 0.35) & (not DAY))[:, None], base * 0.6, 0.0))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#7AA08A", "#A8C8A8") if DAY else ("#26305E", "#3A4A7E")
    t = -3.0 + 9 * (rough(x / 17 + 3, 2.0, 0.0, 4) - 0.36) * 2
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.5, y * 0.5, 0.0, 4))), ok & (y < t))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-9.5, -0.02, -10), (9.5, 5.8, 9.0))], SKY_, **LIGHT), back)
mask = cover > 0.5
# ---- one car with two riders, seen from the side, arms up
CARC = ["#F8C040", "#3AB0D8", "#F0503E", "#8A5AD8", "#48B868"]
def car(i):
    r = np.random.RandomState(40 + i)
    sk = [("#E8B48C", "#8A5A3E", "#F0C8A0", "#C88A62", "#5E3C2A")[r.randint(5)] for _ in range(2)]
    ha = [("#4A2A1E", "#1E1A22", "#E8B050", "#B8502A")[r.randint(4)] for _ in range(2)]
    sh = [("#FFFFFF", "#F05A8A", "#5AC8F0", "#F8E060")[r.randint(4)] for _ in range(2)]
    def q(x, y, z):
        a = np.abs(z)
        top = np.interp(x, [-0.62, -0.56, -0.30, 0.20, 0.45, 0.62], [0.52, 0.56, 0.42, 0.36, 0.50, 0.30])
        d = np.maximum(np.maximum(y - top, 0.08 - y), np.maximum(a - 0.33, np.abs(x) - 0.60)) - 0.03
        d = np.maximum(d, -np.maximum(np.maximum(np.abs(x + 0.02) - 0.42, 0.20 - y), a - 0.27))
        yield d * 0.85, 0
        yield np.maximum(np.hypot(np.abs(x) - 0.36, y - 0.04) - 0.10, np.abs(a - 0.27) - 0.06), 1
        for k, u in enumerate((-0.24, 0.14)):
            Z = z - 0.12
            yield stick(x, y, Z, (u - 0.02, 0.22, 0), (u, 0.52, 0), 0.105, 0.095), 2 + k
            yield np.min([ball(x - u - 0.02, y - 0.72, Z, 0.098, 0.108, 0.095), stick(x, y, Z, (u + 0.02, 0.52, 0.08), (u + 0.09, 0.80, 0.11), 0.038, 0.032), stick(x, y, Z, (u + 0.09, 0.80, 0.11), (u + 0.05, 1.04, 0.10), 0.032, 0.036), stick(x, y, Z, (u + 0.0, 0.52, -0.10), (u + 0.12, 0.78, -0.16), 0.038, 0.032), stick(x, y, Z, (u + 0.12, 0.78, -0.16), (u + 0.12, 1.02, -0.16), 0.032, 0.036)], 0), 4 + k
            yield np.maximum(ball(x - u + 0.005, y - 0.745, Z, 0.115, 0.110, 0.108), (x - u - 0.02) * 0.8 - (y - 0.755)), 6 + k
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in (CARC[i % 5], "#3A3C4A", sh[0], sh[1], sk[0], sk[1], ha[0], ha[1])])[m].copy()
        base = np.where(((m == 0) & (np.abs(y - 0.22) < 0.045))[:, None], rgb("#FFFFFF"), base)
        return dict(base=base, gloss=np.where(m == 0, 0.4, 0.05))
    return Scene(q, f, [((-0.68, -0.08, -0.42), (0.68, 1.1, 0.42))], SKY_, sun=(-0.3, 0.7, 0.65), warm="#FFFFFF" if DAY else "#B8C0FF", bright=1.15 if DAY else 0.85, cool="#A0B8E8" if DAY else "#5A60B8", dim=0.75)


cs = Shot(shot.at, (0, 0.5, 20), 0, 34, 40, 5, wide=52)
CA = [cs.take(car(i), None, 4)[:2] for i in range(5)]
CA = [(a, b > 0.45) for a, b in CA]
# ---- the big wheel behind
def big(k=4, r=74):
    w = 2 * r + 8
    yy, xx = (np.mgrid[0:w * k, 0:w * k].astype(F) + 0.5) / k - w / 2
    q, a = np.hypot(xx, yy), np.arctan2(yy, xx) / 6.28319
    ring_ = (np.abs(q - r) < 1.1) | (np.abs(q - r + 7) < 0.8)
    u = np.abs(np.modf(np.abs(a * 12 + 24.5))[0] - 0.5) / 12 * 6.28319 * q
    sp_ = (u < 0.75) & (q < r)
    zig = (np.abs(np.abs(np.modf(np.abs(a * 36 + 72))[0] - 0.5) * 2 * 7 - (q - r + 7)) < 0.7) & (q > r - 7) & (q < r)
    hub = q < 7
    c = np.zeros((*q.shape, 3), F)
    c[:] = rgb("#F4F4FA")
    c[sp_] = rgb("#F08AB0")
    c[hub] = rgb("#F8C040")
    bulb = (np.hypot((np.modf(np.abs(a * 24 + 48))[0] - 0.5) / 24 * 6.28319 * r, q - r) < 1.7)
    c[bulb] = rgb("#FFE488")
    on = ring_ | sp_ | zig | hub | bulb
    c = c * (V(1.0, 0.98, 0.95) if DAY else V(0.62, 0.62, 0.95))
    m = on.reshape(w, k, w, k).mean((1, 3))
    return np.clip((c * on[..., None]).reshape(w, k, w, k, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None], 0, 1) ** (1 / 2.2), m > 0.42


WH = big()
sheet = Sheet([(pic, mask)], 88)
toys = Sheet([*CA, WH], 80)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(5, -292)
wx, wy, wc = 112, -176, 1.15
kit.OWN.update(["#8A9AC0" if DAY else "#3A4280"])
leg = ["".join("x" if abs(abs(i - 40) - j * 0.42) < 1.5 else "." for i in range(81)) for j in range(150)]
layers.append(pixels(leg, {"x": "#8A9AC0" if DAY else "#3A4280"}, wc, 0.12, shot.at, (wx, wy), (0.5, 0)))
layers.append(lone(toys.rows(*WH), toys.ink, wc, 0.13, shot.at, (wx, wy), (0.5, 0.5), moves=[move("turn", 24, 0, 360, ease="line")]))
GO = ["#F0503E", "#F8C040", "#3AB0D8", "#8A5AD8", "#48B868", "#F08AB0"]
kit.OWN.update(GO)
for i in range(12):                                              # the cabins stay upright
    a0 = 2 * math.pi * i / 12
    pts = along(24, lambda t, a0=a0: (wx + 74 * wc * math.cos(a0 + math.radians(360) * t), wy + 74 * wc * math.sin(a0 + math.radians(360) * t)), 36, turn=False)
    c = ("#F0503E", "#3AB0D8")[i % 2]
    layers.append(pixels(["...x...", "..x.x..", ".xxxxx.", "xxxxxxx", "x.w.w.x", "xxxxxxx", "xxxxxxx", ".xxxxx."], {"x": c if DAY else shift(c, "night") if False else c, "w": "#FFE488"}, 1.3, 0.14, shot.at, (0, 4), moves=pts))
kit.OWN.add("#FFE488")
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# the train: five cars, twice in a loop; it runs down fast and slows a little at the top
EVERY, N = 8, 72
def at_time(t):
    """Which part of the way at which time: slow at the top of the loop."""
    a = np.linspace(0, 1, 400)
    y = np.array([way(v)[1] for v in a])
    speed = 1.0 / np.sqrt(1.0 + (y.max() - y) * 1.1 + 0.6)
    s = np.cumsum(speed)
    return float(np.interp(t, (s - s[0]) / (s[-1] - s[0]), a))
tab = [at_time(i / 600) for i in range(601)]
def spot(u):
    x, y, z, a = way(min(max(u, 0), 1))
    X, Y = shot.spot(x, y, z)
    return X, Y, -math.degrees(a)
for i in range(5):
    lag = i * 0.0235
    ks = {"x": [], "y": [], "turn": []}
    for j in range(N + 1):
        t = j / N
        u = float(np.interp(t, np.linspace(0, 1, 601), tab)) * (1 + 0.10) - 0.0 - lag
        X, Y, T = spot(u)
        if u < 0:
            X -= (0 - u) * 30 * 33 * C
        if u > 1:
            X += (u - 1) * 30 * 33 * C
        ks["x"].append((round(t, 4), round(X, 1))); ks["y"].append((round(t, 4), round(Y, 1))); ks["turn"].append((round(t, 4), round(T, 1)))
    layers.append(lone(toys.rows(*CA[i]), toys.ink, C, 0.45, shot.at, (0, 0), (0.5, 40 / 45), moves=[move("x", EVERY, *ks["x"], ease="line"), move("y", EVERY, *ks["y"], ease="line"), move("turn", EVERY, *ks["turn"], ease="line")]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=3.4)
