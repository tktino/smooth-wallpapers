"""Writes live.json: a whale of light, folded from triangles, swims slowly over a city of chips with its calf. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.84), (0, 7.5, 18), 0, 26, 150, 80)
BOARD, CHIP, PIN, CAP, HEAT, RAM = range(6)
r = np.random.RandomState(5)
HOUSES = []
for i in range(-4, 5):
    for j in range(-6, 4):
        q = r.rand(4)
        if q[0] < 0.80:
            HOUSES.append((i * 1.75 + 0.2 * (q[1] - 0.5), j * 1.75 + 0.2 * (q[2] - 0.5), 0.36 + 0.26 * q[1], 0.36 + 0.26 * q[2], (0.18, 0.5, 0.95, 1.5)[int(q[3] * 4)] * (0.8 + 0.5 * q[1]) * (0.75 if j > 0 else 1), int(q[3] * 97) % 5))
T = np.array(HOUSES, F)


def near(x, z):
    """The house of the square that each point is in."""
    i, j = np.clip(np.floor(x / 1.75 + 0.5), -4, 4), np.clip(np.floor(z / 1.75 + 0.5), -6, 3)
    return LOOK[(i + 4).astype(int), (j + 6).astype(int)]


LOOK = np.zeros((9, 10, 6), F)
for h in HOUSES:
    LOOK[int(round(h[0] / 1.75)) + 4, int(round(h[1] / 1.75)) + 6] = h


def parts(x, y, z):
    h = near(x, z)
    u, v = x - h[:, 0], z - h[:, 1]
    yield y + 0.0 * x, BOARD
    there = np.where(h[:, 4] > 0, 0.0, 9.0)
    wall = np.maximum(0.875 - np.abs(np.modf(np.abs(x / 1.75 + 40.5))[0] - 0.5) * 1.75, 0.02) * 0 + 0.30
    kind = h[:, 5].astype(int)
    b = box(u, y - h[:, 4] / 2, v, h[:, 2], h[:, 4] / 2, h[:, 3], 0.03)
    fins = np.maximum(b, 0.045 - np.abs(np.modf(np.abs(u * 6 + 30))[0] - 0.5) / 6 * 1.6 - 0.06 * (y < h[:, 4] * 0.45))
    yield np.minimum(np.where(kind == 1, 9.0, b) + there, wall), CHIP
    yield np.minimum(np.where((kind == 1) & (there < 1), fins, 9.0) * 0.8, wall + 0.01), HEAT
    top = box(u, y - h[:, 4] - 0.06, v, h[:, 2] * 0.62, 0.07, h[:, 3] * 0.62, 0.02)
    yield np.minimum(np.where((kind == 2) & (there < 1), top, 9.0), wall + 0.01), CAP
    can = tube(np.hypot(u - h[:, 2] * 0.4, v - h[:, 3] * 0.4), y - h[:, 4] - 0.14, 0.13, 0.15, 0.03)
    yield np.minimum(np.where((kind >= 3) & (there < 1), can, 9.0), wall + 0.01), RAM
    pin = np.maximum(np.maximum(np.abs(u) - h[:, 2] - 0.09, np.abs(v) - h[:, 3] - 0.09), np.maximum(y - 0.07, 0.03 - np.minimum(np.abs(np.modf(np.abs(u * 7 + 30))[0] - 0.5), np.abs(np.modf(np.abs(v * 7 + 30))[0] - 0.5)) / 7 * 1.6 - 0.02))
    yield np.minimum(np.where(there < 1, pin, 9.0) * 0.8, wall + 0.01), PIN


def surface(p, n, m):
    x, y, z = p.T
    h = near(x, z)
    u, v = x - h[:, 0], z - h[:, 1]
    tab = (["#143A5E", "#30386E", "#E8D49A", "#E8B85A", "#8A9ACC", "#5AC8E8"] if NIGHT else ["#5AA89A", "#7A86B0", "#E8D49A", "#F0C060", "#C8D4E8", "#6AC8E8"])
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    b = m == BOARD
    t = traces(x, z, 0.44)
    c = base * (0.8 + 0.4 * rough(x * 1.3, z * 1.3))[:, None]
    base = np.where(b[:, None], np.where((t == 1)[:, None], rgb("#3AA8C8" if NIGHT else "#8AD8C0"), np.where((t == 2)[:, None], rgb("#F0C860"), c)), base)
    # lit windows on the walls of the chips, a print on their roofs
    w = (m == CHIP)
    s = np.where(np.abs(n[:, 0]) > 0.5, v, u)
    i, j = np.floor(s * 7.5), np.floor(y * 7.5)
    win = w & (np.abs(n[:, 1]) < 0.4) & (np.abs(s * 7.5 - i - 0.5) < 0.30) & (np.abs(y * 7.5 - j - 0.5) < 0.30) & (chance(i + h[:, 0] * 3, j, h[:, 1]) < 0.50) & (y > 0.13)
    tint = np.stack([rgb(q) for q in (("#FFD07A", "#6AE4FF", "#FF8CC8") if NIGHT else ("#F4F8FF", "#D8ECFF", "#FFF4DC"))])[(chance(h[:, 0], h[:, 1], 3.0) * 3).astype(int) % 3]
    if NIGHT:
        emit = np.where(win[:, None], tint * (0.55 + 0.7 * chance(i, j, h[:, 0]))[:, None], emit)
    else:
        base = np.where(win[:, None], tint, base)
    roof = w & (n[:, 1] > 0.6)
    mark = roof & (((np.abs(np.modf(np.abs(v * 9 + 40))[0] - 0.5) < 0.18) & (np.abs(u + 0.05) < h[:, 2] * 0.55) & (np.abs(v) < h[:, 3] * 0.45) & (chance(np.floor(v * 9 + 40), h[:, 0]) < 0.75)) | (np.hypot(u + h[:, 2] * 0.72, v + h[:, 3] * 0.72) < 0.055))
    base = np.where(mark[:, None], rgb("#C8D0F0"), base)
    return dict(base=base, emit=emit, gloss=np.where(m == CAP, 0.8, 0.2), metal=np.where((m == CAP) | (m == PIN), 0.4, 0.0))


scene = Scene(parts, surface, [((-8.0, -0.05, -11.4), (8.0, 2.6, 6.2)), ((-9, -0.05, 6.1), (9, 0.05, 12))], fade([(0, "#8AD0FF"), (0.35, "#4A5AD0"), (1, "#141C5A")]), sun=(-0.55, 0.62, 0.40), warm="#9CC8FF" if NIGHT else "#FFF2DA", bright=0.55 if NIGHT else 1.2, cool="#4A62D0", dim=0.60)
pic, cover, _ = shot.take(scene)
HAZE = rgb("#5A4AB8" if NIGHT else "#CFE6FA")
yy = np.arange(pic.shape[0])[:, None, None]
t = np.clip(1 - yy / 150.0, 0, 1) ** 1.6 * 0.8
pic = pic * (1 - t) + (HAZE ** (1 / 2.2)) * t
mask = cover > 0.5

# ---- the whale: rings along a line that bends, joined to triangles, light by where they look
RINGS = [(0.00, 0.10, 0.10, -0.05), (0.05, 0.42, 0.36, -0.02), (0.14, 0.66, 0.60, 0.0), (0.28, 0.80, 0.76, 0.02), (0.44, 0.76, 0.72, 0.05), (0.58, 0.56, 0.54, 0.10), (0.72, 0.34, 0.36, 0.17), (0.86, 0.15, 0.20, 0.24), (0.96, 0.06, 0.10, 0.27)]
LONG, K = 5.2, 9


def mesh(ph):
    wave = lambda s: 0.55 * math.sin(6.28319 * ph - s * 3.2) * s ** 1.7
    P, tri = [], []
    for s, a, b, up in RINGS:
        for k in range(K):
            t = 6.28319 * k / K + 0.3490659 * 0.5
            y = math.sin(t)
            P.append((s * LONG, up + b * (y if y > 0 else y * (1.0 + 0.10 * (s < 0.5))) + wave(s), a * math.cos(t)))
    for i in range(len(RINGS) - 1):
        for k in range(K):
            a, b, c, d = i * K + k, i * K + (k + 1) % K, (i + 1) * K + k, (i + 1) * K + (k + 1) % K
            tri += [(a, b, c, 0), (b, d, c, 0)] if (i + k) % 2 else [(a, b, d, 0), (a, d, c, 0)]
    n0 = len(P)
    P.append((-0.05, -0.06, 0.0))
    tri += [(n0, (k + 1) % K, k, 0) for k in range(K)]
    # the fluke, two wings of three triangles each
    e, ty = 0.97 * LONG, 0.27 + wave(0.97)
    q = 0.55 * math.sin(6.28319 * ph - 3.2 - 0.7)
    for s in (-1, 1):
        n = len(P)
        P += [(e - 0.15, ty, 0.0), (e + 0.42, ty + q * 0.35, s * 0.55), (e + 1.05, ty + q * 0.9, s * 1.35), (e + 0.62, ty + q * 0.45, s * 0.35), (e + 0.38, ty + q * 0.2, 0.0)]
        tri += [(n, n + 1, n + 4, 1), (n + 1, n + 2, n + 3, 1), (n + 1, n + 3, n + 4, 1)]
    # fins at the sides that row, and a small one on the back
    f = math.sin(6.28319 * ph + 1.0)
    for s in (-1, 1):
        n = len(P)
        P += [(1.05, -0.30, s * 0.62), (1.62, -0.34, s * 0.64), (1.95, -0.62 - 0.35 * f, s * 1.25), (2.55, -0.80 - 0.75 * f, s * 1.75)]
        tri += [(n, n + 1, n + 2, 1), (n + 2, n + 1, n + 3, 1), (n, n + 2, n + 3, 1)]
    n = len(P)
    b = 0.10 + 0.54 + wave(0.60)
    P += [(0.56 * LONG, b, 0), (0.68 * LONG, b - 0.12, 0), (0.67 * LONG, b + 0.26, 0)]
    tri.append((n, n + 1, n + 2, 1))
    return np.array(P, F), tri


def draw(ph, cells, W_, H_, turn=32, tip=-14):
    """One picture of the whale, W_ x H_ cells, seen a little from the front and from below."""
    P, tri = mesh(ph)
    P = P - V(2.7, 0.0, 0)
    X, Z = spin(P[:, 0], P[:, 2], turn)
    Y, Z = spin(P[:, 1], Z, tip)
    sx, sy = W_ / 2 + X * cells, H_ * 0.52 - Y * cells
    s = 3
    y, x = (np.mgrid[0:H_ * s, 0:W_ * s] + 0.5) / s
    col, on = np.zeros((H_ * s, W_ * s, 3), F), np.zeros((H_ * s, W_ * s), bool)
    A, B, D = rgb("#1C48B8" if NIGHT else "#2A78D0"), rgb("#5AE0FF" if NIGHT else "#8AD8F8"), rgb("#C8A0FF" if NIGHT else "#B8C8FF")
    edge = rgb("#C8FAFF" if NIGHT else "#F4FCFF")
    order = sorted(tri, key=lambda t: float(Z[list(t[:3])].mean()))
    for a, b, c, fin in order:
        pa, pb, pc = (np.array([X[k], Y[k], Z[k]]) for k in (a, b, c))
        nn = np.cross(pb - pa, pc - pa)
        nn = nn / (np.linalg.norm(nn) + 1e-9)
        if nn[2] < 0:
            if not fin:
                continue
            nn = -nn
        x0, x1, y0, y1 = min(sx[[a, b, c]]) - 1, max(sx[[a, b, c]]) + 1, min(sy[[a, b, c]]) - 1, max(sy[[a, b, c]]) + 1
        box_ = (slice(max(0, int(y0 * s)), max(0, int(y1 * s) + 1)), slice(max(0, int(x0 * s)), max(0, int(x1 * s) + 1)))
        u, v = x[box_], y[box_]
        q = [(sx[k], sy[k]) for k in (a, b, c)]
        area = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1])
        if abs(area) < 1e-4:
            continue
        inside = np.ones(u.shape, bool)
        close = np.full(u.shape, 9.0)
        for (ax, ay), (bx, by) in zip(q, q[1:] + q[:1]):
            e = ((bx - ax) * (v - ay) - (by - ay) * (u - ax)) / (math.hypot(bx - ax, by - ay) + 1e-9) * np.sign(area)
            inside &= e >= 0
            close = np.minimum(close, e)
        light = 0.5 + 0.5 * (nn[1] * 0.75 - nn[0] * 0.45 + nn[2] * 0.25)
        belly = np.clip(-nn[1], 0, 1)
        c_ = A * (1 - light) + B * light
        c_ = c_ * (1 - 0.55 * belly) + D * 0.55 * belly
        cc = np.where((close < 0.34)[..., None], edge * 0.9, c_ * (0.9 + 0.2 * float(chance(a, b, c))))
        i = np.where(inside)
        col[box_][i], on[box_][i] = cc[i], True
    dots = [k for k in range(len(P)) if Z[k] > np.median(Z) - 0.05]
    for k in dots:
        o = (np.hypot(x - sx[k], y - sy[k]) < 0.72) & on
        col[o] = edge
    # the eye
    ez = None
    E = np.array([0.80 - 2.7, -0.14, 0.62])
    ex, ezz = spin(np.float32(E[0]), np.float32(E[2]), turn)
    ey, ezz = spin(np.float32(E[1]), ezz, tip)
    ex, ey = W_ / 2 + float(ex) * cells, H_ * 0.52 - float(ey) * cells
    col[np.hypot(x - ex, y - ey) < max(1.0, cells * 0.085)] = rgb("#0A1240")
    col[np.hypot(x - ex + 0.5, y - ey + 0.5) < max(0.5, cells * 0.032)] = 1
    m = on.reshape(H_, s, W_, s).mean((1, 3))
    c = (col * on[..., None]).reshape(H_, s, W_, s, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]
    return np.clip(c, 0, 1) ** (1 / 2.2), m > 0.5


N = 10
WH = [draw(k / N, 21.0, 140, 82) for k in range(N)]
SM = [draw(k / 8, 9.0, 62, 38) for k in range(8)]
city, ws = Sheet([(pic, mask)], 80), Sheet(WH[::3] + SM[::4], 26, keep=("#C8FAFF",) if NIGHT else ())
kit.OWN.update([*city.ink.values(), *ws.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.32)] if NIGHT else []
layers += shot.cut(city, city.rows(pic, mask), 0.2)


def swim(pics, every, cell, depth, off, moves):
    """All pictures of a swim, one after the other, on any number of layers."""
    out, k_ = [], len(pics)
    for k, p in enumerate(pics):
        a, b = k / k_, (k + 1) / k_
        keys = [(0, 1), (b, 0), (1, 0)] if k == 0 else [(0, 0), (a, 1), (1, 1)] if k == k_ - 1 else [(0, 0), (a, 1), (b, 0), (1, 0)]
        out.append(pixels(ws.rows(*p), ws.ink, cell, depth, (0.5, 0.56), off, moves=moves + [move("alpha", every, *keys, ease="step")]))
    return out


# a road of small lights that the whale leaves behind
kit.OWN.update(["#8AF0FF", "#FFFFFF", "#C8A0FF"])
layers += swim(SM, 3, C * 1.0, 0.5, (104, 92), [move("x", 12, 6, -8, 6), move("y", 8, 5, -5, 5)])
layers += swim(WH, 6, C * 1.35, 0.6, (-6, 0), [move("x", 24, 7, -7, 7), move("y", 12, 6, -6, 6), move("turn", 12, -2, 2, -2)])
for i in range(12):
    x, y = -130 + 270 * ((i * 0.618) % 1), -56 + 116 * ((i * 0.382 + 0.2) % 1)
    layers.append(pixels(["x"] if i % 3 else ["xx", "xx"], {"x": ("#8AF0FF", "#FFFFFF", "#C8A0FF")[i % 3]}, C, 0.65, (0.5, 0.56), (round(x, 1), round(y, 1)), moves=[move("x", 8, 0, 60, phase=i * 0.618 % 1, ease="line"), move("y", 8, 0, -8, 6, phase=i * 0.618 % 1), move("alpha", 8, (0, 0), (0.2, 0.9), (0.7, 0.6), (1, 0), phase=i * 0.618 % 1)]))
# cars of light on the roads between the chips
for i, (row, t, way) in enumerate(((-0.9, 6, 1), (0.85, 8, -1), (2.6, 6, 1), (-2.6, 12, -1))):
    a, b = shot.spot(-7.6 * way, 0.05, row), shot.spot(7.6 * way, 0.05, row)
    for k in range(2):
        layers.append(pixels(["xxx"], {"x": ("#FFD07A", "#FF8CC8")[i % 2]}, C, 0.21, shot.at, (0, round(a[1], 1)), moves=[move("x", t, round(a[0], 1), round(b[0], 1), phase=k * 0.5 + i * 0.13, ease="line")]))
kit.OWN.update(["#FFD07A", "#FF8CC8"])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-6:][mask[-6:]], 0))
kit.OWN.add(low)
ground = ["#0E1244", "#24288A", "#4A44B0", "#6A5AC8"] if NIGHT else ["#4A98E4", "#84C0F2", "#B4DAF8", "#D4E8FA"]
kit.OWN.update(ground)
write(__file__, [*layers, shot.under(low)], ground, [0, 0.35, 0.55, 0.70], L, still=2)
