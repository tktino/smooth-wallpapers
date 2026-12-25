"""Writes live.json: a tree of twisted cables grows out of a processor; its leaves are small lit squares, a robot naps under it. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from bits import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 2.6, 13), 0, 42, 215, 95)
BOARD, CORE, GOLD, WIRE, LEAF, BULB, BOOK, PIN = range(8)
bot = Robot(1.02, 0.42, 0.72, -14, hands=((-0.24, 0.30, 0.26), (0.26, 0.30, 0.24)), sit=True, size=1.05, eyes=False, nod=11)
r = np.random.RandomState(8)
WIRES = [(k, 6.28319 * k / 9, 0.17 + 0.05 * (k % 3)) for k in range(9)]
KIND = ("#FF6A9E", "#6AD8FF", "#FFD07A", "#8A7AF0", "#5AE0A8")
ENDS = [(-1.55, 3.35, 0.1), (1.60, 3.45, 0.0), (0.0, 4.15, 0.0), (-0.85, 3.95, -0.5), (0.95, 4.0, -0.4), (-2.15, 2.75, 0.2), (2.25, 2.85, 0.1), (0.15, 3.4, 0.8), (-0.4, 3.6, -0.6)]
BLOBS = [(-1.55, 3.45, 0.0, 0.85), (1.60, 3.55, 0.0, 0.85), (0.0, 4.05, 0.0, 0.95), (-2.2, 2.85, 0.1, 0.55), (2.25, 2.95, 0.1, 0.58), (-0.8, 3.75, 0.45, 0.72), (0.85, 3.80, 0.40, 0.75)]


def cable(x, y, z, k, a, w):
    """One cable: from a root on the chip, twisted round the others in the trunk, to its branch."""
    e = ENDS[k]
    pts = []
    for i in range(10):
        t = i / 9
        h = 0.15 + 2.0 * t
        rr = 0.95 * (1 - t) ** 3.2 + w * (1 - 0.25 * t)
        b = a + 3.4 * t
        pts.append((rr * math.cos(b), h if i else 0.05, rr * math.sin(b) * 0.9))
    p = pts[-1]
    pts += [(p[0] + (e[0] - p[0]) * t, p[1] + (e[1] - p[1]) * t ** 0.8, p[2] + (e[2] - p[2]) * t) for t in (0.35, 0.7, 1.0)]
    return np.min([stick(x, y, z, p, q, 0.082 - 0.003 * i, 0.079 - 0.003 * i) for i, (p, q) in enumerate(zip(pts, pts[1:]))], 0)


U = 0.155                                                        # the size of a leaf
def cloud(x, y, z):
    return np.min([ball(x - a, y - b, z - c, s, s * 0.82, s) for a, b, c, s in BLOBS], 0)


def parts(x, y, z):
    yield from bot.parts(x, y, z)
    yield y + 0.02 + 0.0 * x, BOARD
    yield box(x, y - 0.10, z, 1.75, 0.12, 1.35, 0.03), CORE
    yield box(x, y - 0.24, z, 1.28, 0.05, 0.98, 0.04), GOLD
    pins = np.maximum(np.maximum(np.maximum(np.abs(x) - 1.98, np.abs(z) - 1.56), np.abs(y - 0.06) - 0.035), 0.04 - np.minimum(np.abs(np.modf(np.abs(x * 4 + 40))[0] - 0.5), np.abs(np.modf(np.abs(z * 4 + 40))[0] - 0.5)) / 4)
    yield pins * 0.8, PIN
    near = np.maximum(np.hypot(x, z) - 2.6, np.abs(y - 2.2) - 2.2) < 0.5
    w = np.full(x.shape, 0.6, F)
    if near.any():
        w[near] = np.min([cable(x[near], y[near], z[near], *q) for q in WIRES], 0)
    yield w * 0.85, WIRE
    # leaves: cubes that fill the crown, some are missing
    i, j, k = np.floor(x / U), np.floor(y / U), np.floor(z / U)
    c = cloud(x, y, z)
    m = cloud((i + 0.5) * U, (j + 0.5) * U, (k + 0.5) * U)
    full = (m < 0.0) & (chance(i + 0.3 * k, j, k) < 0.80)
    a = np.maximum(np.maximum(np.abs(x - (i + 0.5) * U), np.abs(y - (j + 0.5) * U)), np.abs(z - (k + 0.5) * U)) - U * 0.40
    gap = np.minimum(np.minimum(U / 2 - np.abs(x - (i + 0.5) * U), U / 2 - np.abs(y - (j + 0.5) * U)), U / 2 - np.abs(z - (k + 0.5) * U)) + U * 0.10
    yield np.where(c > 0.30, c - 0.12, np.where(full, a, np.maximum(gap, 0.012))) * 0.9, LEAF
    b = np.min([ball(x - a, y - b, z - c, 0.10, 0.13, 0.10) for a, b, c in LIGHTS], 0)
    yield np.minimum(b, np.min([stick(x, y, z, (a, b + 0.1, c), (a, b + 0.75, c), 0.010) for a, b, c in LIGHTS], 0) + 0.003), BULB
    a, c = spin(x - 1.02, z - 1.18, -14)
    s, t = spin(y - 0.80, c, -50)
    yield np.maximum(box(np.abs(a) - 0.15, s, t, 0.15, 0.020, 0.13, 0.005), -9), BOOK


LIGHTS = [(-1.35, 2.35, 0.45), (-0.62, 2.62, 0.75), (1.95, 2.15, 0.35), (-2.25, 2.0, 0.25)]


def surface(p, n, m):
    x, y, z = p.T
    tab = ["#16406A", "#26305E", "#E8B858", "#888888", "#FFFFFF", "#FFE9A8", "#F4F0FA", "#E8D49A"] if NIGHT else ["#4AA08A", "#4A5684", "#F0C060", "#888888", "#FFFFFF", "#FFF4D0", "#FFFFFF", "#E8D49A"]
    base = np.stack([rgb(tab[k]) if k < 8 else V(1, 1, 1) for k in range(95)])[m].copy()
    emit, gloss = np.zeros_like(base), np.where((m == GOLD) | (m == WIRE), 0.6, 0.1).astype(F)
    robot_paint(p, m, base, emit, gloss)
    b = m == BOARD
    t = traces(x, z, 0.46)
    # the lines near the chip have light in them, as if roots drink it
    far = np.hypot(x, z)
    c = base * (0.8 + 0.4 * rough(x * 1.3, z * 1.3))[:, None]
    base = np.where(b[:, None], np.where((t == 1)[:, None], rgb("#3AA8C8" if NIGHT else "#A0E8D0"), np.where((t == 2)[:, None], rgb("#F0C860"), c)), base)
    if NIGHT:
        emit = np.where((b & (t == 1))[:, None], mix(rgb("#8CF4FF"), rgb("#2A6AA8"), np.clip((far - 1.5) / 3.5, 0, 1)) * np.clip(1.1 - far / 9, 0.3, 1)[:, None] * 0.75, emit)
    w = m == WIRE
    if w.any():
        ds = np.stack([cable(x[w], y[w], z[w], *q) for q in WIRES], 0)
        k = ds.argmin(0)
        tint = np.stack([rgb(c) for c in KIND])[k % 5]
        rib = 0.85 + 0.15 * np.sin(y[w] * 46 + k * 2)
        base[w] = tint * (0.55 if NIGHT else 0.80) * rib[:, None]
    l = m == LEAF
    i, j, k = np.floor(x / U), np.floor(y / U), np.floor(z / U)
    h = np.clip((y - 2.4) / 2.4 + 0.30 * (chance(i, j, k + 7) - 0.5), 0, 1)
    if NIGHT:
        c = np.where((h < 0.5)[:, None], mix(rgb("#5A3AD0"), rgb("#E05AB8"), h * 2), mix(rgb("#E05AB8"), rgb("#FFC07A"), h * 2 - 1))
    else:
        c = np.where((h < 0.5)[:, None], mix(rgb("#2A9A70"), rgb("#5ACC7A"), h * 2), mix(rgb("#5ACC7A"), rgb("#C8EE7A"), h * 2 - 1))
    pick = chance(i, j, k + 3)
    c = np.where((pick < 0.07)[:, None], rgb("#8CF4FF" if NIGHT else "#FF9CC0"), c)
    base = np.where(l[:, None], c, base)
    if NIGHT:
        side = 0.42 + 0.34 * np.clip(n[:, 1], 0, 1) + 0.22 * np.clip(n[:, 2], 0, 1) - 0.12 * np.clip(n[:, 0], 0, 1)
        deep = np.clip(1.1 + cloud(x, y, z) * 2.2, 0.35, 1)
        emit = np.where((l & (pick < 0.75))[:, None], c * (side * deep * (0.75 + 0.5 * chance(k, i, j)))[:, None] * 1.25, emit)
    emit = np.where((m == BULB)[:, None], rgb("#FFE9A8") * (1.2 if NIGHT else 0.95), emit)
    pr = (m == CORE) & (n[:, 1] > 0.6) & (np.abs(x + 1.55) < 0.05) & (np.abs(z - 1.18) < 0.05)
    base = np.where(pr[:, None], rgb("#FFFFFF"), base)
    return dict(base=base, emit=emit, gloss=gloss, metal=np.where(m == GOLD, 0.45, 0.0), thin=l * 0.5)


scene = Scene(parts, surface, [((-3.1, -0.05, -1.7), (3.1, 5.1, 1.75)), ((-7, -0.05, -7), (7, 0.02, 9))], fade([(0, "#A08CFF"), (0.35, "#3A3AA8"), (1, "#141850")]), sun=(-0.50, 0.62, 0.60), warm="#C8C4FF" if NIGHT else "#FFF2DA", bright=0.72 if NIGHT else 1.2, cool="#5A5AD0", dim=0.60, steps=150, lamps=[((a, b, c + 0.4), "#FFD07A", 0.8) for a, b, c in LIGHTS[:3]] + [((0.2, 2.5, 1.7), "#FF8AC0", 1.3)] if NIGHT else [])
pic, cover, _ = shot.take(scene)
HAZE = rgb("#6A54C8" if NIGHT else "#CFE6FA") ** (1 / 2.2)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.30)] if NIGHT else []
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if NIGHT:
    layers += halo(shot.at, [(0, round(shot.spot(0, 3.5)[1], 1), 190)], "#D88AFF", 0.20, every=12, levels=3, alpha=(0.7, 1, 0.7))
    layers += halo(shot.at, [(*[round(v, 1) for v in shot.spot(a, b, c)], 36) for a, b, c in LIGHTS], "#FFD890", 0.32, every=6, levels=3)
# leaves of light come loose and sail down; some leaves flare up
INK = ("#FF9CD0", "#FFD07A", "#8CF4FF", "#C89CFF") if NIGHT else ("#C8EE7A", "#5ACC7A", "#FF9CC0", "#FFFFFF")
kit.OWN.update(INK)
for i in range(14):
    x, y = shot.spot(-2.4 + 4.8 * ((i * 0.618) % 1), 2.6 + 0.8 * ((i * 0.382) % 1), 0.8)
    t, ph = (12, 8)[i % 2], i * 0.618 % 1
    layers.append(pixels(["xx", "xx"], {"x": INK[i % 4]}, C * 1.05, 0.5, shot.at, (round(x, 1), round(y, 1)), moves=[move("y", t, 0, 150 + 30 * (i % 3), phase=ph, ease="line"), move("x", t, 0, 16, -4, 20, 8, phase=ph), move("turn", t, 0, 180, phase=ph, ease="line"), move("alpha", t, (0, 0), (0.08, 1), (0.85, 0.9), (1, 0), phase=ph)]))
for i in range(12):
    a, b, c, s = BLOBS[i % 7]
    x, y = shot.spot(a + 0.8 * s * (((i * 0.618) % 1) * 2 - 1), b + 0.6 * s * (((i * 0.382) % 1) * 2 - 1), 0.9)
    layers.append(pixels(["xxxx"] * 4, {"x": "#FFF4D8"}, C, 0.32, shot.at, (round(x, 1), round(y, 1)), moves=[move("alpha", (4, 6, 8)[i % 3], (0, 0), (0.12, 0.9), (0.4, 0), (1, 0), phase=i * 0.38 % 1)]))
kit.OWN.update(["#FFF4D8", "#D8D4FF"])
# light runs through the roots to the tree
for i, (x0, z0) in enumerate(((-4.2, 1.9), (4.2, 2.3), (-1.4, 4.6), (2.6, 4.2))):
    a, b = shot.spot(x0, 0.0, z0), shot.spot(0.42 * x0, 0.0, 1.3)
    m_ = (a[0], b[1])
    layers.append(pixels(["xx", "xx"], {"x": "#8CF4FF"}, C, 0.31, shot.at, (0, 0), moves=[move("x", 4, round(a[0], 1), round(b[0], 1), phase=i * 0.25, ease="line"), move("y", 4, round(a[1], 1), round(b[1], 1), phase=i * 0.25, ease="line"), move("alpha", 4, (0, 0), (0.15, 1), (0.9, 1), (1, 0), phase=i * 0.25)]))
kit.OWN.add("#8CF4FF")
Z = ["xxxxx", "...x.", "..x..", ".x...", "xxxxx"]
hx, hy = shot.spot(1.35, 2.0, 0.72)
for k in range(3):
    layers.append(pixels(Z, {"x": "#D8D4FF" if NIGHT else "#5A6AC8"}, C * 0.8, 0.6, shot.at, (round(hx, 1), round(hy, 1)), moves=[move("x", 6, 0, 24, phase=k / 3, ease="line"), move("y", 6, 0, -34, phase=k / 3, ease="line"), move("scale", 6, 0.6, 1.3, phase=k / 3, ease="line"), move("alpha", 6, (0, 0), (0.2, 0.9), (0.7, 0.8), (1, 0), phase=k / 3)]))
kit.OWN.add("#5A6AC8")
ground = ["#0E1146", "#22267E", "#4A40AC", "#6A54C8"] if NIGHT else ["#4A98E4", "#84C0F2", "#B4DAF8", "#DCEEFA"]
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-5:][mask[-5:]], 0))
kit.OWN.add(low)
kit.OWN.update(ground)
write(__file__, [*layers, shot.under(low)], ground, [0, 0.35, 0.58, 0.75], L, still=3)
