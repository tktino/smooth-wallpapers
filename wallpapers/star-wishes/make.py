"""Writes live.json: Tanabata, the star festival: paper wishes on bamboo at the edge of a wooden veranda, and the two stars on both sides of the river of heaven. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.82), (0, 2.8, 11), 0, 52, 175, 82)
FLOOR, POST, LAMP, PAPER, CUP, INKWELL, BRUSH, BAMBOO, PLATE, MELON, BELL = range(11)
POLES = [((-1.95, 0.0, -0.2), (-1.75, 1.9, -0.1), (-1.35, 3.6, 0.1)), ((1.85, 0.0, -0.4), (1.95, 2.0, -0.2), (1.70, 3.7, 0.1))]


def parts(x, y, z):
    yield np.maximum(y - 0.0, z - 2.35) * 1.0, FLOOR
    yield np.minimum(box(x, y + 0.16, z - 2.33, 9.0, 0.16, 0.06, 0.02), box(x, y + 0.65, z - 2.0, 9.0, 0.5, 0.05)), POST
    # a paper lantern that stands on the floor
    a, c = spin(x - 1.15, z - 0.75, 24)
    yield np.minimum(box(a, y - 0.52, c, 0.30, 0.40, 0.30, 0.02), 9.0 + 0 * x), LAMP
    f = np.min([box(np.abs(a) - 0.31, y - 0.50, np.abs(c) - 0.31, 0.028, 0.50, 0.028), box(a, y - 0.95, c, 0.36, 0.028, 0.36, 0.01), box(a, y - 0.10, c, 0.36, 0.028, 0.36, 0.01), np.maximum(box(a, y - 0.52, c, 0.305, 0.40, 0.305), np.minimum(np.abs(a), np.abs(c)) - 0.013), np.maximum(box(a, y - 0.52, c, 0.305, 0.40, 0.305), np.abs(np.abs(y - 0.52) - 0.14) - 0.013)], 0)
    yield f, POST
    # paper strips to write on, ink stone and brush, a plate with melon
    p = None
    for i, (u, w, t) in enumerate(((-0.75, 1.55, 18), (-0.52, 1.72, -12), (-0.92, 1.85, 40))):
        a, c = spin(x - u, z - w, t)
        q = box(a, y - 0.012 - 0.01 * i, c, 0.11, 0.008, 0.36)
        p = q if p is None else np.minimum(p, q)
    yield p, PAPER
    a, c = spin(x + 0.10, z - 1.60, -10)
    yield np.maximum(box(a, y - 0.05, c, 0.16, 0.05, 0.24, 0.02), -box(a, y - 0.10, c - 0.02, 0.12, 0.04, 0.18, 0.01)), INKWELL
    yield np.minimum(stick(x, y, z, (0.16, 0.05, 1.35), (0.34, 0.05, 1.95), 0.026), stick(x, y, z, (0.34, 0.05, 1.95), (0.375, 0.04, 2.08), 0.032, 0.008)), BRUSH
    rr = np.hypot(x - 1.72, z - 1.75)
    yield np.maximum(np.abs(y - 0.05 - 0.10 * np.clip(rr - 0.3, 0, 1)) - 0.02, rr - 0.52), PLATE
    s = None
    for u, w, t in ((1.58, 1.62, 20), (1.82, 1.86, -8)):
        a, c = spin(x - u, z - w, t)
        q = np.maximum(np.maximum(np.hypot(a, y - 0.36) - 0.30, np.abs(c) - 0.075), y - 0.36)
        s = q if s is None else np.minimum(s, q)
    yield s, MELON
    b = None
    for P in POLES:
        for u, v in zip(P, P[1:]):
            q = stick(x, y, z, u, v, 0.062, 0.050)
            b = q if b is None else np.minimum(b, q)
    ring_ = np.abs(np.modf(np.abs(y / 0.46 + 0.2))[0] - 0.5) > 0.465
    yield b - 0.012 * ring_, BAMBOO


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#8A5A3C", "#5A3A2C", "#FFD898", "#F8F0E0", "#3A6AA0", "#2A2830", "#A87A4A", "#6AA04A", "#4A78B0", "#E8404A", "#A8D8E8"]
    base = np.stack([rgb(c) for c in tab])[m].copy()
    emit = np.zeros_like(base)
    f = m == FLOOR
    base = np.where(f[:, None], base * planks(x, z, 0.36, 3.2)[:, None], base)
    base = np.where((m == POST)[:, None], base * grain(p, 0.5)[:, None], base)
    pp = m == PAPER
    base = np.where(pp[:, None], np.stack([rgb(c) for c in ("#F8E070", "#F49AB8", "#9AD0F0")])[np.clip(((z - 1.45) * 4).astype(int), 0, 2)], base)
    s = m == MELON
    a = 0.36 - np.hypot(np.minimum(np.abs(x - 1.58), np.abs(x - 1.82)), y - 0.36)
    rind = s & (a < 0.115)
    base = np.where(rind[:, None], np.where((a < 0.085)[:, None], rgb("#2E7A3A"), rgb("#D8F0B8")), base)
    seed = s & (a > 0.15) & (chance(np.floor(x * 16), np.floor(y * 16)) < 0.10)
    base = np.where(seed[:, None], rgb("#2A1A1A"), base)
    b = m == BAMBOO
    k = np.modf(np.abs(y / 0.46 + 0.2))[0]
    base = np.where(b[:, None], base * (0.78 + 0.35 * rough(x * 20, y * 1.2, z * 20))[:, None] * np.where(np.abs(k - 0.5) > 0.465, 0.65, 1)[:, None], base)
    l = m == LAMP
    emit = np.where(l[:, None], mix(rgb("#FF9A48"), rgb("#FFE6B0"), np.clip(1.1 - np.abs(y - 0.45) * 1.9, 0, 1)) * (1.15 if not DAY else 0.8), emit)
    return dict(base=base, emit=emit, gloss=np.where(f, 0.35, np.where((m == PLATE) | s | b, 0.4, 0.05)))


scene = Scene(parts, surface, [((-5.4, -1.1, -1.3), (5.4, 0.02, 2.45)), ((-2.4, 0.0, -0.8), (2.6, 3.8, 2.4))], fade([(0, "#4A60B8"), (0.4, "#26348A"), (1, "#0E1448")]), sun=(-0.42, 0.62, 0.50), warm="#A8B8F8", bright=0.55, cool="#4A5CC0", dim=0.62, lamps=[((1.15, 0.8, 1.6), "#FFB060", 1.35), ((1.15, 1.6, 0.4), "#FFA850", 0.9)] if not DAY else [])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 86)
kit.OWN.update(sheet.ink.values())
C = shot.cell
# ---- the sky: the river of heaven as painted dots, darker where the clock stands
W_, H_ = 216, 330
yy, xx = np.mgrid[0:H_, 0:W_].astype(F)
u, v = (xx - 108) / 108, (yy - 215) / 108
ax, ay = spin(u, v, 34)
layers = []
if not DAY:
    n = rough(ax * 2.2 + 5, ay * 1.3 + 3, 0.0, 6)
    n2 = rough(ax * 5.0 + 1, ay * 2.6 + 8, 2.0, 5)
    band = np.exp(-(ax / (0.42 + 0.10 * np.sin(ay * 2.0))) ** 2)
    dust = np.clip((n2 - 0.50) * 5, 0, 1) * np.exp(-((ax + 0.04 * np.sin(ay * 5)) / 0.16) ** 2)
    glow_ = np.clip(band * (0.35 + 1.5 * (n - 0.28)) - 0.62 * dust, 0, 1)
    soft = np.clip((yy - 118) / 80, 0, 1) * np.clip((H_ - yy) / 60, 0, 1)
    glow_ = glow_ * soft
    c = np.where((glow_ < 0.45)[..., None], mix(rgb("#3A3E9E"), rgb("#7A6AD0"), (glow_ / 0.45).ravel()).reshape(H_, W_, 3), mix(rgb("#7A6AD0"), rgb("#F4DCF0"), ((glow_ - 0.45) / 0.55).ravel()).reshape(H_, W_, 3)) ** (1 / 2.2)
    d = np.tile(BAYER, (H_ // 4 + 1, W_ // 4 + 1))[:H_, :W_]
    on = glow_ + d * 0.24 > 0.17
    s = (chance(xx, yy, 1.0) < 0.004 + 0.075 * band * soft) & (yy > 6)
    s2_ = s & (yy > 125)
    c[s2_] = np.stack([rgb(q) for q in ("#FFFFFF", "#C8D8FF", "#FFE8C0")])[(chance(xx[s2_], yy[s2_], 3.0) * 3).astype(int) % 3]
    on |= s2_
    ms = Sheet([(c, on)], 40)
    layers += [*stars(60, 12, 0.45)]
    layers += ms.cut(ms.rows(c, on), C, 0.06, (0.5, 0.5), (0, (215 - 330 / 2) * 0 - 60), (0.5, 0.5))
    # the two stars, one on each side; a bridge of birds of light goes over between them now and then
    A, B = (-92, -92), (56, 60)
    SPARK = ["....w....", "....w....", "...www...", "..wwwww..", "wwwwwwwww", "..wwwww..", "...www...", "....w....", "....w...."]
    for i, (a, b, col) in enumerate(((*A, "#CFE6FF"), (*B, "#FFF0C8"))):
        layers += halo((0.5, 0.5), [(a, b, 44)], col, 0.36, every=4, depth=0.08, levels=4)
        layers.append(pixels(SPARK, {"w": "#FFFFFF"}, C, 0.09, (0.5, 0.5), (a, b), moves=[move("scale", 4, 0.8, 1.15, 0.8, phase=i * 0.5), move("turn", 24, 0, 90, ease="line")]))
    for i in range(14):
        t = (i + 0.5) / 14
        x, y = A[0] + (B[0] - A[0]) * t, A[1] + (B[1] - A[1]) * t - 30 * math.sin(math.pi * t)
        a0 = 0.30 + 0.020 * i
        layers.append(pixels(["x...x", ".x.x.", "..x.."], {"x": "#FFFFFF"}, C * 0.85, 0.1, (0.5, 0.5), (round(x, 1), round(y, 1)), moves=[move("alpha", 24, (0, 0), (a0, 0), (a0 + 0.03, 0.95), (0.72, 0.95), (0.78 , 0), (1, 0)), move("y", 24, (0, 6), (a0, 6), (a0 + 0.04, 0), (0.72, 0), (0.78, -8), (1, -8))]))
# hills and a pond far below the veranda
hx = np.arange(216)
def ridge_(h0, amp, seed, col, light_, depth, y0, trees=0):
    H = 64
    t = H - (h0 + amp * rough(hx / 40 + seed, seed * 3.0, 0.0, 4) + trees * (np.abs(np.sin(hx * 0.9 + seed)) * chance(np.floor(hx / 3.5), seed)))
    b, a = np.mgrid[0:H, 0:216]
    on = b > t[None, :]
    k = np.clip((b - t[None, :]) / 36, 0, 1)
    cc = (mix(rgb(col), rgb(light_), k.ravel()).reshape(H, 216, 3) * (0.86 + 0.28 * rough(a / 4.0, b / 4.0 + seed))[..., None]) ** (1 / 2.2)
    s_ = Sheet([(cc, on)], 14)
    kit.OWN.update(s_.ink.values())
    return s_.cut(s_.rows(cc, on), C, depth, shot.at, (0, y0), (0.5, 1))
A1, B1, D1, E1 = ("#26347E", "#4A5AAE", "#141E4E", "#1E3264") if not DAY else ("#9AC0DC", "#C4DCEC", "#4E8E5E", "#7ABA7A")
layers += ridge_(18, 34, 2.0, A1, B1, 0.14, -78) + ridge_(20, 22, 6.0, D1, E1, 0.18, -58, 5)
layers.append(path(rect(-2000, -60, 4000, 70), E1, 0.18, shot.at))
kit.OWN.add(E1)
# leaves of the bamboo and the paper wishes: they hang from thin twigs and turn in the wind
def spray(n, seed, w=46, h=40):
    """A tuft of bamboo leaves."""
    q = np.random.RandomState(seed)
    y, x = (np.mgrid[0:h * 3, 0:w * 3] + 0.5) / 3
    c, on = np.zeros((*x.shape, 3), F), np.zeros(x.shape, bool)
    for i in range(n):
        a = math.radians(20 + 140 * (i + q.rand()) / n)
        x0, y0 = w / 2 + (q.rand() - 0.5) * w * 0.30, 3 + q.rand() * h * 0.25
        l = h * (0.45 + 0.30 * q.rand())
        u, v = (x - x0) * math.cos(a) + (y - y0) * math.sin(a), -(x - x0) * math.sin(a) + (y - y0) * math.cos(a)
        t = np.clip(u / l, 0, 1)
        e = np.abs(v - 1.5 * t * t) - 2.3 * np.sin(np.pi * t ** 0.62) * (u > 0) * (u < l)
        o = (e < 0) & (u > 0) & (u < l)
        g = rgb(("#3E8A46", "#5AA84E", "#2E6E42", "#7ABE5A")[i % 4])
        c[o] = (g * (1.0 + 0.25 * (v[o, None] < 1.5 * t[o, None] ** 2)) * (0.30 if not DAY else 1.0)) * (V(0.62, 0.80, 1.5) if not DAY else 1)
        on |= o
    m = on.reshape(h, 3, w, 3).mean((1, 3))
    c = (c * on[..., None]).reshape(h, 3, w, 3, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]
    return np.clip(c, 0, 1) ** (1 / 2.2), m > 0.45
LV = [spray(9, 3), spray(8, 7), spray(10, 12)]
vs = Sheet(LV, 24)
kit.OWN.update(vs.ink.values())
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.4)
if not DAY:
    x, y = shot.spot(1.15, 0.6, 0.9)
    layers += halo(shot.at, [(round(x, 1), round(y, 1), 100)], "#FFB45A", 0.34, every=6, levels=4)
TUFT = [(-2.25, 3.25, 0), (-1.55, 3.75, 1), (-1.05, 3.40, 2), (-1.95, 2.45, 1), (-1.35, 2.75, 0), (2.10, 3.45, 2), (1.35, 3.70, 0), (1.60, 2.85, 1), (2.25, 2.55, 0), (-2.30, 1.75, 2), (2.35, 1.80, 1)]
for i, (x, y, k) in enumerate(TUFT):
    a, b = shot.spot(x, y, 0.1)
    layers.append(hang(vs.rows(*LV[k]), vs.ink, C, 0.45, shot.at, (round(a, 1), round(b - 5, 1)), (6, 8, 12)[i % 3], -3, 4, -3, phase=i * 0.38 % 1, top=0.08))
WISH = [("#F8E070", "#C8A030"), ("#F49AB8", "#C0587E"), ("#9AD0F0", "#4A8AB8"), ("#A8E0A0", "#5A9E54"), ("#FFFFFF", "#B0A8C8"), ("#D0A8F0", "#8A5EB8")]
for i, (x, y) in enumerate(((-2.35, 2.75), (-1.75, 3.15), (-1.15, 2.85), (-1.62, 2.05), (-2.1, 1.35), (2.25, 2.95), (1.62, 3.15), (1.35, 2.45), (2.0, 1.85), (-0.85, 2.35), (1.05, 3.05))):
    a, b = shot.spot(x, y, 0.3)
    col, ink = WISH[i % 6]
    kit.OWN.update([col, ink])
    word = [("i" if chance(q, i) < 0.72 else "p") for q in range(20)]
    rows = ["...t...", "...t...", "...t...", "ppptppp"] + ["pp" + (w if j % 4 else "p") + (w if (j + i) % 3 else "p") + ("i" if j % 4 == 2 and w == "i" else "p") + "pp" for j, w in enumerate(word)] + ["ppppppp"]
    layers.append(hang(rows, {"p": col, "i": ink, "t": "#F8F0E0"}, C, 0.5, shot.at, (round(a, 1), round(b, 1)), (4, 6, 8)[i % 3], -7, 8, -7, phase=i * 0.38 % 1))
kit.OWN.add("#F8F0E0")
for i in range(9):                                               # fireflies over the pond
    a, b = -150 + 300 * ((i * 0.618) % 1), -70 + 50 * ((i * i * 0.382 + 0.1) % 1)
    layers += [dict(l, _glow="fire") for l in [pixels(["x"], {"x": "#E8FF8A"}, C * 1.25, 0.42, shot.at, (round(a, 1), round(b, 1)), moves=[move("x", 12, 0, 16, -10, 0, phase=i * 0.38 % 1), move("y", 8, 0, -12, 8, 0, phase=i * 0.38 % 1), move("alpha", 4, 0, 1, 0, phase=i * 0.618 % 1)])]] if not DAY else []
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-3:][mask[-3:]], 0)) if mask[-3:].any() else "#1A1420"
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0A1040", "#18226A", "#2E3C94", "#4A5CB0"], [0, 0.35, 0.60, 0.80], L, still=13)
