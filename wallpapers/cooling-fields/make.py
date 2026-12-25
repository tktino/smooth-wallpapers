"""Writes live.json: hills made of cooling fins, with fans on poles like windmills, and bunnies made of dust that hop between them. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.78), (0, 3.0, 14), 0, 40, 190, 100)
FIN, POLE, FRAME, DARK, PATH, HOUSE, ROOF, GLASS, PIPE = range(9)
bot = Robot(-0.35, 0.36, 2.3, 24, hands=((-0.42, 0.42, 0.14), (0.40, 0.98, 0.12)), size=0.80)
W = 0.24                                                         # one fin and one gap
land = lambda x, z: 0.55 * np.sin(x * 0.75 + 0.6) * np.clip((0.9 - z) / 3, 0, 1.3) + 0.45 * np.sin(x * 0.42 - z * 0.5 + 2.0) * np.clip((1.6 - z) / 4, 0, 1.4) + 0.26 * np.clip(-z, 0, 6)
FANS = [(-2.05, -1.0, 2.55, 0.86, 10), (1.95, 0.1, 2.15, 0.74, -14), (0.35, -3.6, 2.35, 0.72, 4), (-4.4, -3.2, 2.3, 0.70, 12), (4.3, -3.4, 2.3, 0.70, -8)]
road = lambda x, z: np.abs(x - 0.55 * np.sin(z * 0.75) + 0.30)


def parts(x, y, z):
    yield from bot.parts(x, y, z)
    g = land(x, z)
    u = np.abs(np.modf(np.abs(x / W + 60.0))[0] - 0.5) * W
    way = road(x, z) < 0.42
    fin = np.maximum(y - g - 0.20 * (~way), u - 0.055)
    yield np.minimum(fin * 0.6, (y - g + 0.22 * (~way) - 0.02 * way) * 0.6), np.where(True, FIN, FIN).item()
    p = f = d = None
    for a, c, h, s, t in FANS:
        g0 = float(land(np.float32(a), np.float32(c)))
        q = tube(np.hypot(x - a, z - c), y - g0 - h / 2 + 0.2, 0.055, h / 2 + 0.2)
        q = np.minimum(q, stick(x, y, z, (a, g0 + h, c), (a, g0 + h, c + 0.18), 0.09))
        X, Z = spin(x - a, z - c - 0.16, t)
        Y = y - g0 - h
        k = np.maximum(box(X, Y, Z, s, s, 0.13, 0.10), s * 0.90 - np.hypot(X, Y))
        k = np.maximum(k, -(np.hypot(np.abs(X) - s * 0.86, np.abs(Y) - s * 0.86) - 0.045))
        e = np.maximum(np.hypot(X, Y) - s * 0.92, np.abs(Z + 0.08) - 0.02)
        p, f, d = (q, k, e) if p is None else (np.minimum(p, q), np.minimum(f, k), np.minimum(d, e))
    yield p, POLE
    yield f, FRAME
    yield d, DARK
    # a little house made of a chip and its cap
    g0 = float(land(np.float32(1.15), np.float32(-1.7))) + 0.05
    a, c = spin(x - 1.15, z + 1.7, -20)
    yield box(a, y - g0 - 0.45, c, 0.55, 0.52, 0.42, 0.03), HOUSE
    roof = np.maximum(np.abs(a) * 0.72 + (y - g0 - 1.38) * 0.72, np.maximum(np.abs(c) - 0.52, g0 + 0.92 - y))
    yield roof * 0.8, ROOF
    yield np.minimum(box(a - 0.22, y - g0 - 0.55, c - 0.42, 0.13, 0.13, 0.02), box(a + 0.22, y - g0 - 0.38, c - 0.42, 0.12, 0.28, 0.02, 0.02)), GLASS


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#4A56C0", "#8A90C8", "#2E3270", "#1A1C4E", "#E8C890", "#2E3868", "#E8B04A", "#FFD07A", "#E88A5A"] if NIGHT else ["#B4C4DC", "#8A94AC", "#4A5478", "#5A6A94", "#F0D8A8", "#5A6694", "#F0C060", "#FFF4D0", "#E88A5A"]
    base = np.stack([rgb(tab[k]) if k < 9 else V(1, 1, 1) for k in range(95)])[m].copy()
    emit, gloss = np.zeros_like(base), np.where(m == FIN, 0.3, 0.1).astype(F)
    robot_paint(p, m, base, emit, gloss)
    f = m == FIN
    g = land(x, z)
    i = np.floor(np.abs(x / W + 60.0))
    way = f & (road(x, z) < 0.42)
    top = f & (y > g + 0.12) & ~way
    c1, c2 = (("#3A48B8", "#5AC0D8") if NIGHT else ("#6ACC9A", "#B8EC8A"))
    c = mix(rgb(c1), rgb(c2), np.clip(rough(x * 0.6, z * 0.6, 0.0, 3) * 1.3 - 0.1 + 0.25 * (chance(i, 1.0) - 0.5), 0, 1))
    deep = rgb("#20226E" if NIGHT else "#3E8A78")
    c = np.where(top[:, None], np.minimum(c * 1.25 + 0.03, 1), mix(deep, rgb(c1) * 0.8, np.clip((y - g + 0.2) / 0.32, 0, 1)))
    cell_ = chance(i, np.floor(z * 3.0), 5.0)
    if NIGHT:
        emit = np.where((top & (cell_ < 0.035))[:, None], np.stack([rgb(q) for q in ("#8CF4FF", "#FF9CD0", "#FFE08A")])[(chance(i, np.floor(z * 3.0)) * 3).astype(int) % 3] * 0.8, emit)
    else:
        c = np.where((top & (cell_ < 0.05))[:, None], np.stack([rgb(q) for q in ("#FFFFFF", "#FF9CC0", "#FFE060")])[(chance(i, np.floor(z * 3.0)) * 3).astype(int) % 3], c)
    ti, tj = np.floor(x * 4.2), np.floor(z * 4.2)
    stone = rgb("#6A5AB8" if NIGHT else "#F0D8A8") * (0.78 + 0.36 * chance(ti, tj))[:, None]
    c = np.where(way[:, None], stone, c)
    base = np.where(f[:, None], c, base)
    s = m == HOUSE
    emit = np.where((m == GLASS)[:, None], rgb("#FFD07A") * (1.0 if NIGHT else 0.35), emit) if NIGHT else emit
    return dict(base=base, emit=emit, gloss=gloss, metal=np.where(m == ROOF, 0.35, 0.0))


scene = Scene(parts, surface, [((-7.0, -1.2, -6.5), (7.0, 5.2, 3.0)), ((-7.0, -1.2, 2.9), (7.0, 0.6, 9.5))], fade([(0, "#FFB0C8"), (0.30, "#7A6AD8"), (1, "#1C2068")]), sun=(-0.55, 0.52, 0.52), warm="#C8D0FF" if NIGHT else "#FFF2DA", bright=0.85 if NIGHT else 1.2, cool="#5A60D8", dim=0.66, steps=140)


def back(o, d):                                                  # hills with fins, one behind the other
    x, y, ok = far_away(d)
    out = []
    for k, (t, a, b) in enumerate(((2.5, "#6A5CC0", "#5A4CB0"), (-2.0, "#4E4AA8", "#3E3C98")) if NIGHT else ((2.5, "#A8CCE8", "#98BEDF"), (-2.0, "#8CC8C0", "#78B8AC"))):
        line = t + (6, 5)[k] * np.sin(x * (0.075, 0.11)[k] + (1.0, 3.6)[k]) + 1.5 * np.sin(x * 0.21 + k)
        w = (1.1, 1.5)[k]
        rib = np.abs(np.modf(np.abs(x / w + 200))[0] - 0.5) < 0.26
        out.append((np.where(rib[:, None], rgb(a), rgb(b)), ok & (y < line - 0.8 * ~rib)))
    a, b = layer(out)
    return (a if NIGHT else np.maximum(a - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)), b


pic, cover, _ = shot.take(scene, back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88, keep=("#8CF4FF",))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.32)] if NIGHT else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
layers += blink(bot, shot, C, 0.32, 6, 0.2)
# the blades: seven, all alike, so a seventh of a turn is a whole round
def blades(w, n=7):
    y, x = (np.mgrid[0:w, 0:w] + 0.5 - w / 2) / (w / 2)
    rr, a = np.hypot(x, y), np.arctan2(y, x)
    t = ((a - rr * 1.0) / 6.28319 * n) % 1
    on = (rr < 0.97) & (rr > 0.2) & (t < 0.66)
    k = np.where(rr <= 0.24, 2, np.where(on, np.where(t < 0.16, 1, 0), -1))
    k = np.where(rr < 0.10, 1, k)
    return ["".join(".abc"[v + 1] for v in r) for r in k]
BL = {"a": "#7A8CF0", "b": "#C8D8FF", "c": "#4A54B8"} if NIGHT else {"a": "#F4F8FF", "b": "#FFFFFF", "c": "#F0885A"}
kit.OWN.update(BL.values())
for i, (a, c, h, s, t) in enumerate(FANS):
    g0 = float(land(np.float32(a), np.float32(c)))
    x, y = shot.spot(a + 0.2 * math.sin(math.radians(t)), g0 + h, c + 0.26)
    k = 14.0 / (14.0 - c - 0.26)
    w = int(round(2 * s * 0.88 * shot.scale * k)) | 1
    layers.append(pixels(blades(w), BL, C, 0.33, shot.at, (round(x, 1), round(y, 1)), moves=[move("turn", (8, 6, 6, 8, 6)[i], 0, 360, ease="line")]))
# wind: thin lines that wave over the hills, seeds that go with it
kit.OWN.update(["#FFFFFF", "#D8E4FF"])
for i, (y, t) in enumerate(((-196, 8), (-150, 6), (-92, 8), (-40, 6))):
    rows = ["......xxxxxxxxxxx.......", "xxxxxx...........xxxxxxx"]
    layers.append(pixels(rows, {"x": "#FFFFFF"}, C, 0.5, shot.at, (0, y), moves=[move("x", t, -190, 190, phase=i * 0.38 % 1, ease="line"), move("y", t, 0, -8, 5, 0, phase=i * 0.38 % 1), move("alpha", t, (0, 0), (0.2, 0.55), (0.8, 0.45), (1, 0), phase=i * 0.38 % 1)]))
for i in range(12):
    x, y, ph = 0, -170 + 190 * ((i * 0.618) % 1), i * 0.382 % 1
    layers.append(pixels(["x"] if i % 3 else ["x.x", ".x.", "x.x"], {"x": "#D8E4FF" if NIGHT else "#FFFFFF"}, C, 0.52, shot.at, (x, round(y, 1)), moves=[move("x", (8, 12)[i % 2], -190, 190, phase=ph, ease="line"), move("y", (8, 12)[i % 2], 0, 12, -10, 6, 0, phase=ph), move("alpha", (8, 12)[i % 2], (0, 0), (0.1, 0.9), (0.9, 0.9), (1, 0), phase=ph)]))
# dust bunnies: round and gray, two pictures, they hop along the path and look at us
def bunny(up, w=19, h=19, ear=0.0):
    s = 4
    y, x = (np.mgrid[0:h * s, 0:w * s] + 0.5) / s
    c, on = np.zeros((h * s, w * s, 3), F), np.zeros((h * s, w * s), bool)
    sq = 0.9 if up else 1.12
    fuzz = 0.9 * np.sin(np.arctan2(y - 12.4, x - 9.5) * 11)
    def put(d, col):
        c[d < 0], on[d < 0] = (rgb(col) if isinstance(col, str) else col[d < 0]), True
    for k in (-1, 1):
        e = np.hypot((x - 9.5 - k * 2.9 - k * ear * (9 - y) * 0.16) / 1.0, (y - 5.2) / 2.7) - 1.55
        put(e, "#B4AED8" if NIGHT else "#C0C4D4")
        put(e + 0.85, "#FF9CC0")
    d = np.hypot((x - 9.5) / sq, (y - 12.4) * sq) - 5.6 - 0.35 * fuzz
    body = mix(rgb("#8A84C0" if NIGHT else "#A0A6BC"), rgb("#E4DEFF" if NIGHT else "#F4F6FC"), np.clip(0.75 - (x + y - 20) / 13, 0, 1).ravel()).reshape(*x.shape, 3)
    put(d, body)
    for k in (-1, 1):
        put(np.hypot(x - 9.5 - k * 2.3, (y - 11.6) / 1.25) - 0.85, "#1A1840")
        put(np.hypot(x - 9.5 - k * 2.3 + 0.35, y - 11.1) - 0.38, "#FFFFFF")
        put(np.hypot(x - 9.5 - k * 3.9, y - 13.6) - 0.7, "#FF9CC0")
        put(np.hypot((x - 9.5 - k * 2.6) / 1.5, y - 17.4) - 0.9, "#D8D2F4" if NIGHT else "#E8EAF4")
    put(np.maximum(np.abs(x - 9.5) - 0.7, np.abs(y - 13.0) - 0.4), "#FF6A8A")
    m = on.reshape(h, s, w, s).mean((1, 3))
    q = (c * on[..., None]).reshape(h, s, w, s, 3).mean((1, 3)) / np.maximum(m, 1e-3)[..., None]
    return np.clip(q, 0, 1) ** (1 / 2.2), m > 0.5
BUN = [bunny(False), bunny(True, ear=1.0)]
bs = Sheet(BUN, 20, keep=("#1A1840", "#FFFFFF"))
kit.OWN.update(bs.ink.values())
BR = [bs.rows(*b) for b in BUN]
for i, (x, z, s, t, ph) in enumerate(((0.75, 3.1, 1.0, 4, 0.0), (-1.75, 3.3, 1.15, 6, 0.4), (1.75, 2.2, 0.8, 4, 0.55), (-1.7, 0.4, 0.62, 6, 0.2))):
    a, b = shot.spot(x, float(land(np.float32(x), np.float32(z))) + (0.02 if abs(x) < 0.2 else 0.16), z)
    hop = [move("y", t, (0, 0), (0.60, 0), (0.67, -15 * s), (0.74, 0), (0.80, -9 * s), (0.86, 0), (1, 0), phase=ph)]
    for k in (0, 1):
        keys = [(0, 1), (0.61, 0), (0.74, 1), (0.755, 0), (0.86, 1), (1, 1)] if k == 0 else [(0, 0), (0.61, 1), (0.74, 0), (0.755, 1), (0.86, 0), (1, 0)]
        layers.append(pixels(BR[k], bs.ink, C * s * 1.05, 0.45, shot.at, (round(a, 1), round(b, 1)), (0.5, 1), moves=hop + [move("alpha", t, *keys, phase=ph, ease="step")]))
ground = ["#141650", "#33349A", "#7A5AC0", "#FF9CC0"] if NIGHT else ["#4A98E4", "#84C0F2", "#B4DAF8", "#DCEEFA"]
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-5:][mask[-5:]], 0))
kit.OWN.add(low)
kit.OWN.update(ground)
write(__file__, [*layers, shot.under(low)], ground, [0, 0.35, 0.58, 0.74], L, still=1.0)
