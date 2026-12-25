"""Writes live.json: Kwanzaa: the kinara with its seven candles, black in the middle, red to the left, green to the right; the woven mat, the unity cup, ears of corn, the fruits of the harvest and gifts. Run it after changing anything here, then tools/build.py."""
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
shot = Shot((0.5, 0.74), (0, 3.4, 11), 0.2, 46, 178, 118)
TABLE, MAT, WOOD, WAX, CORN, HUSK, CUP, BOWL, FRUIT, GIFT, CLOTH, STEM = range(12)
XS = [-1.47 + 0.49 * i for i in range(7)]
HOLD = [1.06 - 0.055 * (3 - abs(i - 3)) * -1 for i in range(7)]
FRUITS = [(1.30, 0.42, 1.72, 0.20, "#E8842A"), (1.66, 0.43, 1.56, 0.21, "#D8303A"), (1.98, 0.42, 1.78, 0.20, "#8ABE3A"), (1.62, 0.45, 1.98, 0.20, "#F0A830"), (1.62, 0.70, 1.76, 0.19, "#C82E3E"), (1.34, 0.40, 2.05, 0.15, "#7A2E6A"), (1.94, 0.40, 2.08, 0.15, "#6A2A60")]


def parts(x, y, z):
    yield np.minimum(box(x, y + 0.12, z - 1.0, 4.2, 0.12, 2.2, 0.04), box(x, y + 1.2, z - 3.02, 4.1, 1.1, 0.05)), TABLE
    yield np.maximum(np.maximum(np.abs(x) - 2.35, np.abs(z - 1.05) - 1.55), np.abs(y - 0.018 - 0.008 * np.sin(x * 30) * np.sin(z * 30)) - 0.018), MAT
    fr = np.maximum(np.maximum(np.abs(np.abs(x) - 2.45) - 0.12, np.abs(z - 1.05) - 1.55), np.maximum(np.abs(y - 0.012) - 0.012, np.abs(np.modf(np.abs(z * 9 + 9))[0] - 0.5) / 9 - 0.028))
    yield fr, MAT
    # the kinara: a carved boat of wood on a foot, a socket for each candle
    k = np.maximum(np.maximum(np.abs(y - 0.70 - 0.075 * x * x * 0.55) - 0.17 - 0.02 * np.cos(x * 6.4), np.abs(x) - 1.78), np.abs(z - 0.15) - 0.20)
    k = np.minimum(k, np.maximum(np.maximum(np.abs(x) - np.interp(y, [0.05, 0.20, 0.40, 0.62], [0.95, 0.80, 0.42, 0.70]), np.abs(z - 0.15) - 0.24), np.abs(y - 0.32) - 0.30) * 0.8)
    k = np.minimum(k, np.min([np.maximum(np.hypot(x - u, z - 0.15) - 0.135, np.abs(y - 0.92 - 0.04 * u * u) - 0.09) for u in XS], 0))
    yield k, WOOD
    yield np.min([candle(x, y, z, (u, 0.95 + 0.04 * u * u, 0.15), 0.78, 0.082) for u in XS], 0), WAX
    c = l = None
    for i, (u, w, t) in enumerate(((-1.72, 1.62, 62), (-1.28, 1.78, 74), (-0.82, 1.90, 84), (-1.95, 2.10, 50))):
        A, B = spin(x - u, z - w, t)
        d = np.maximum(np.hypot(B, y - 0.16) - 0.125 * np.sqrt(np.clip(1.05 - np.clip(np.abs(A + 0.05) / 0.46, 0, 2) ** 3, 0, 1)) - 0.012, np.abs(A) - 0.46)
        e = np.min([stick(A, y - 0.13, B, (0.28, 0.0, 0.0), (-0.12 - 0.12 * (j % 2), 0.06 + 0.05 * (j == 1), (j - 1) * 0.19), 0.09, 0.012) for j in range(3)] + [stick(A, y - 0.13, B, (0.32, 0, 0), (0.62, 0.02, 0.03), 0.06, 0.03)], 0)
        c, l = (d, e) if c is None else (np.minimum(c, d), np.minimum(l, e))
    yield c * 0.8, CORN
    yield l * 0.9, HUSK
    r_ = np.hypot(x - 0.42, z - 1.95)
    g = np.maximum(np.abs(r_ - np.interp(y, [0.05, 0.10, 0.20, 0.34, 0.46, 0.66, 0.86], [0.24, 0.16, 0.06, 0.06, 0.18, 0.255, 0.25])) - 0.026, np.abs(y - 0.45) - 0.42)
    g = np.minimum(g, np.maximum(r_ - 0.05, np.abs(y - 0.26) - 0.2))
    yield g * 0.7, CUP
    r_ = np.hypot(x - 1.64, z - 1.78)
    b = np.maximum(np.abs(r_ - np.interp(y, [0.04, 0.10, 0.30, 0.42], [0.34, 0.42, 0.62, 0.68])) - 0.035, np.abs(y - 0.22) - 0.20) * 0.7
    yield np.minimum(b, np.maximum(r_ - 0.42, np.abs(y - 0.10) - 0.03)), BOWL
    f = np.min([ball(x - u, y - v, z - w, s) for u, v, w, s, _ in FRUITS], 0)
    f = np.minimum(f, np.min([ball(x - 1.10 - 0.075 * (i % 4) + 0.0, y - 0.46 + 0.05 * (i // 4), z - 1.88 - 0.08 * ((i * 3) % 5) / 2, 0.062) for i in range(12)], 0))
    yield f, FRUIT
    yield np.min([stick(x, y, z, (u, v + s * 0.8, w), (u + 0.03, v + s * 1.35, w), 0.016) for u, v, w, s, _ in FRUITS[:5]], 0), STEM
    a, c = spin(x + 2.35, z - 0.35, 18)
    p = np.minimum(box(a, y - 0.30, c, 0.42, 0.28, 0.36, 0.02), box(a + 0.05, y - 0.74, c, 0.28, 0.16, 0.26, 0.02))
    a, c = spin(x - 2.55, z - 0.30, -14)
    yield np.minimum(p, box(a, y - 0.36, c, 0.36, 0.34, 0.34, 0.02)), GIFT
    yield box(x, y - 1.05, z + 1.05, 2.55, 1.10, 0.04, 0.01), CLOTH


def woven(u, v, cell=0.36):
    """Bands and steps in black, red, green and gold, our own pattern."""
    i, j = np.floor(u / cell), np.floor(v / cell)
    a, b = np.modf(np.abs(u / cell + 60))[0], np.modf(np.abs(v / cell + 60))[0]
    k = ((i + j) % 2 + 2) % 2
    col = np.stack([rgb(c) for c in ("#1A1418", "#C8242E", "#2A8A44", "#F0B030")])
    st = np.floor(a * 6)
    lad = np.abs(b - 0.5) < 0.09 + 0.07 * np.abs(st - 2.5)
    c1 = np.where(lad, 3, np.where((i % 2) == 0, 1, 2))
    bars = np.floor(b * 7) % 2 == 0
    c2 = np.where((a < 0.14) | (a > 0.86), 0, np.where(bars, 3, np.where((j % 3 + 3) % 3 == 0, 2, np.where((j % 3 + 3) % 3 == 1, 1, 0))))
    out = col[np.where(k > 0.5, c2, c1).astype(int)]
    thread = 0.88 + 0.16 * ((np.floor(u * 46) + np.floor(v * 46)) % 2)
    return out * thread[:, None] * (0.42 if np.ndim(cell) == 0 and cell == 0.36 else 1)


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#7A4A30", "#D8B070", "#6A3A22", "#F4F0E8", "#F8C848", "#C8D088", "#9A5E30", "#8A4A2A", "#E8842A", "#C8242E", "#FFFFFF", "#5A4028")])[m].copy()
    t = m == TABLE
    base = np.where(t[:, None], base * planks(x, z, 0.55, 4.0)[:, None], base)
    q = m == MAT
    b = np.abs(z - 1.05)
    c = np.where((np.abs(x) < 2.36)[:, None], base * (0.80 + 0.28 * ((np.floor(x * 14) + np.floor(z * 14)) % 2))[:, None], rgb("#C89A5A"))
    band = (np.abs(x) < 2.36) & ((np.abs(b - 1.30) < 0.13))
    c = np.where(band[:, None], woven(x, z, 0.26), c)
    c = np.where(((np.abs(x) < 2.36) & (np.abs(b - 1.10) < 0.035))[:, None], rgb("#C8242E"), c)
    base = np.where(q[:, None], c, base)
    w = m == WOOD
    base = np.where(w[:, None], base * grain(p, 0.7)[:, None], base)
    s = np.modf(np.abs(x * 3.2 + 40))[0] - 0.5
    carve = w & (z > 0.30) & (np.abs(y - 0.70 - 0.041 * x * x) < 0.12) & (np.abs(s) * 0.30 + np.abs(y - 0.70 - 0.041 * x * x) < 0.095)
    base = np.where(carve[:, None], rgb("#E8B050"), base)
    a = m == WAX
    i = np.clip(np.round((x + 1.47) / 0.49), 0, 6).astype(int)
    base = np.where(a[:, None], np.stack([rgb(c) for c in ("#D8242E",) * 3 + ("#2A2428",) + ("#1E9A48",) * 3])[i], base)
    glow_ = a * np.clip((y - 1.35 - 0.04 * x * x) * 2.4, 0, 1)
    k = m == CORN
    base = np.where(k[:, None], base * (0.70 + 0.42 * ((np.floor((x + z) * 20) + np.floor(y * 24 + (x - z) * 14)) % 2))[:, None], base)
    dark = k & (chance(np.floor((x + z) * 20), np.floor(y * 24 + (x - z) * 14)) < 0.05)
    base = np.where(dark[:, None], rgb("#B8402A"), base)
    f = m == FRUIT
    if f.any():
        d = np.stack([np.sqrt((x[f] - u) ** 2 + (y[f] - v) ** 2 + (z[f] - w_) ** 2) - s_ for u, v, w_, s_, _ in FRUITS], 0)
        base[f] = np.where((d.min(0) < 0.02)[:, None], np.stack([rgb(q_[4]) for q_ in FRUITS])[d.argmin(0)], rgb("#5A2A6A")) * (0.86 + 0.26 * rough(x[f] * 9, y[f] * 9, z[f] * 9, 2))[:, None]
    c = m == CUP
    base = np.where((c & (np.abs(y - 0.68) < 0.055) & (np.modf(np.abs(np.arctan2(z - 1.95, x - 0.42) * 2.6 + 20))[0] < 0.5))[:, None], rgb("#F0C060"), base)
    b_ = m == BOWL
    base = np.where((b_ & (np.abs(y - 0.30) < 0.05))[:, None], rgb("#E8B050"), base)
    g = m == GIFT
    lid = np.modf(np.abs(x * 5 + y * 5 + 40))[0] < 0.5
    base = np.where((g & (x > 0))[:, None], np.where(lid[:, None], rgb("#2A8A44"), rgb("#38A858")), np.where((g & (y > 0.59))[:, None], np.where(lid[:, None], rgb("#E8A830"), rgb("#F4C050")), base))
    rib = g & (np.abs(np.where(x > 0, x - 2.55 - (z - 0.3) * 0.25, x + 2.35 + (z - 0.35) * 0.3)) < 0.05)
    base = np.where(rib[:, None], rgb("#1E1A1E"), base)
    h = m == CLOTH
    base = np.where(h[:, None], woven(x, y - 1.05), base)
    return dict(base=base, emit=base * (glow_ * 0.7)[:, None], gloss=np.where((m == CUP) | f | w, 0.35, 0.05))


SKY_ = fade([(0, "#A8603A"), (1, "#5A2A22")])
scene = Scene(parts, surface, [((-4.2, -2.3, -1.2), (4.2, 2.2, 3.3))], SKY_, sun=(-0.40, 0.62, 0.60), warm="#FFC890" if not DAY else "#FFF0D8", bright=0.55 if not DAY else 1.0, cool="#8A6AA0", dim=0.55, lamps=[((-1.0, 2.35, 0.5), "#FFB050", 1.9), ((1.0, 2.35, 0.5), "#FFB050", 1.9)] if not DAY else [])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = []
if not DAY:
    layers += halo(shot.at, [(0, -178, 210)], "#FFB860", 0.30, every=6, depth=0.1, levels=5)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
for i, u in enumerate(XS):
    a, b = shot.spot(u, 1.75 + 0.04 * u * u, 0.15)
    layers += burning(shot.at, (round(a, 1), round(b, 1)), C, 0.60, phase=i * 0.382 % 1, every=(1, 1.5, 1)[i % 3])
layers += rise(shot.at, (0, -160), C, 10, 230, 60, ("#FFD890", "#FFB860"), every=6, seed=4)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
wall_ = ["#3E1C1A", "#54281F", "#7A4028", "#8A4A2C"] if not DAY else ["#7E5238", "#8E6044", "#A87450", "#B8845C"]
kit.OWN.update(wall_)
write(__file__, [*layers, shot.under(low)], wall_, [0, 0.35, 0.55, 0.75], L, still=3)
