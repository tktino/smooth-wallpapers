"""Writes live.json: the first night of Passover: the seder plate with its six foods, matzah, wine, the cup for Elijah and candles. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L = 12
shot = Shot((0.5, 0.705), (0, 9.0, 13), 0.1, 50, 184, 150)
CLOTH, CHINA, MATZAH, EGG, BONE, GREEN, ROOT, PASTE, SILVER, WAX, WINE, LETTUCE, GLASS, LINEN = range(14)     # decimetres
PX, PZ, PR = 0.0, 0.35, 1.72
# as they are laid out: egg and shank bone above, bitter herb in the middle, karpas and charoset below them, lettuce at the foot
DISH = [(PX + 1.05 * math.cos(a), PZ + 1.05 * math.sin(a)) for a in (math.radians(v) for v in (-140, -40, 40, 140, 90))] + [(PX, PZ - 0.10)]
EGG_, SHANK, CHAROSET, KARPAS, CHAZERET, MAROR = range(6)
CANDLES = [(-0.62, -2.9, 1.9), (0.62, -2.9, 1.9)]


def parts(x, y, z):
    fold = 0.02 * np.sin(x * 1.3 + np.sin(z * 0.9) * 1.6)
    yield box(x, y + 0.1 - fold, z, 14, 0.09, 4.6, 0.03), CLOTH
    r = np.hypot(x - PX, z - PZ)
    yield turned(r, y, [(0, 1.2), (0.05, 1.25), (0.09, 1.5), (0.17, PR), (0.20, PR)]) , CHINA
    d = None
    for cx, cz in DISH:                                          # six small bowls on the plate
        q = np.hypot(x - cx, z - cz)
        v = np.maximum(turned(q, y - 0.08, [(0, 0.22), (0.05, 0.30), (0.14, 0.40), (0.17, 0.41)]), -turned(q, y - 0.12, [(0.0, 0.18), (0.05, 0.28), (0.14, 0.375)]))
        d = v if d is None else np.minimum(d, v)
    yield d, CHINA
    cx, cz = DISH[EGG_]
    u, w = spin(x - cx, z - cz, 25)
    k = 1 - 0.16 * np.clip(u / 0.31, -1, 1)
    yield ball(u, (y - 0.33) / k, w / k, 0.31, 0.22, 0.22) * 0.8, EGG
    cx, cz = DISH[SHANK]
    u, w = spin(x - cx, z - cz, -32)
    d = melt(stick(u, y, w, (-0.42, 0.34, 0), (0.42, 0.38, 0), 0.085, 0.055), ball(np.abs(u + 0.47) , y - 0.35, np.abs(w) - 0.075, 0.115), 0.05)
    d = melt(d, ball(u - 0.46, y - 0.39, np.abs(w) - 0.05, 0.08), 0.04)
    yield melt(d, ball(u + 0.17, y - 0.36, w, 0.27, 0.155, 0.16), 0.07) - 0.010 * (rough(x * 12, y * 12, z * 12, 2) - 0.5), BONE
    cx, cz = DISH[CHAROSET]
    q = np.hypot(x - cx, z - cz)
    yield (ball(q, y - 0.20, 0, 0.36, 0.20, 1) - 0.09 * (rough(x * 11, y * 11, z * 11, 3) - 0.45)) * 0.7, PASTE
    cx, cz = DISH[MAROR]
    q = np.hypot(x - cx, z - cz)
    yield (ball(q, y - 0.20, 0, 0.36, 0.23, 1) - 0.16 * (rough(x * 15 + z * 6, y * 15, z * 9 - x * 5, 2) - 0.4)) * 0.6, ROOT
    cx, cz = DISH[KARPAS]                                        # parsley: many small curled leaves on stalks
    u, w = x - cx, z - cz
    d = np.minimum(stick(u, y, w, (0.0, 0.22, 0.05), (-0.5, 0.30, 0.42), 0.035), stick(u, y, w, (0.05, 0.22, 0.1), (-0.36, 0.28, 0.55), 0.03))
    d = np.minimum(d, ball(u - 0.06, y - 0.34, w + 0.06, 0.40, 0.21, 0.36) - 0.15 * (rough(x * 9, y * 9, z * 9, 3) - 0.42))
    yield d * 0.55, GREEN
    cx, cz = DISH[CHAZERET]                                      # leaves of romaine
    u, w = x - cx, z - cz
    d = None
    for t, s, h in ((8, 0.0, 0.26), (-16, -0.12, 0.33), (30, 0.14, 0.31)):
        a, b = spin(u - s, w, t)
        half = 0.24 * np.sqrt(np.clip(1 - ((a + 0.05) / 0.62) ** 2, 0, 1)) + 0.02
        ruffle = 0.05 * np.sin(a * 26 + t) * np.clip(np.abs(b) / 0.22, 0, 1) ** 2
        v = np.maximum(np.maximum(np.abs(y - h - 0.35 * b * b - 0.16 * a * a - ruffle) - 0.018, np.abs(b) - half), np.abs(a) - 0.60)
        v = np.minimum(v, stick(a, y, b, (-0.55, h + 0.02, 0), (0.4, h + 0.02, 0), 0.05, 0.015))
        d = v if d is None else np.minimum(d, v)
    yield d * 0.5, LETTUCE
    # three sheets of matzah on a cloth, before the plate
    for k, (tx, tz, t, h) in enumerate(((-1.25, 2.85, 9, 0.05), (-1.12, 2.80, 4, 0.13), (-1.2, 2.74, 13, 0.21))):
        u, w = spin(x - tx, z - tz, t)
        yield (box(u, y - h - 0.012 * np.sin(u * 9) * np.sin(w * 8), w, 0.86, 0.030, 0.72, 0.02)) * 0.8, MATZAH
    u, w = spin(x + 1.2, z - 2.8, 6)
    yield box(u, y - 0.012, w, 1.12, 0.012, 0.96, 0.01), LINEN
    # a cup of wine, and the large one for Elijah
    for cx, cz, s in ((1.62, 2.55, 0.92), (1.95, -1.75, 1.35), (-1.95, -1.55, 0.92)):
        q = np.hypot(x - cx, z - cz) / s
        h = y / s
        yield np.maximum(turned(q, h, [(0, 0.36), (0.05, 0.38), (0.12, 0.22), (0.24, 0.07), (0.38, 0.07), (0.46, 0.13), (0.54, 0.09), (0.64, 0.22), (0.84, 0.33), (1.1, 0.37), (1.3, 0.40)]), -turned(q, h - 0.05, [(0.62, 0.16), (0.82, 0.28), (1.08, 0.325), (1.5, 0.36)])) * s, SILVER
        yield tube(q, h - 1.12, 0.34, 0.03) * s, WINE
    for cx, cz, h in CANDLES:
        q = np.hypot(x - cx, z - cz)
        yield turned(q, y, [(0.0, 0.36), (0.05, 0.38), (0.12, 0.28), (0.2, 0.12), (0.34, 0.09), (0.44, 0.15), (0.54, 0.08), (0.7, 0.10), (0.8, 0.18), (0.86, 0.19)]), SILVER
        yield turned(q, y, [(0.8, 0.095), (0.95, 0.095), (h + 0.35, 0.09), (h + 0.4, 0.06)]), WAX


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#F2EEE8", "#FBFAF6", "#E8C486", "#F6E6CE", "#8A4E2A", "#2F8A3A", "#F0E8CC", "#8A4A2A", "#F0F2FA", "#FBF3E2", "#6A1028", "#7ABF4A", "#FFFFFF", "#3E62B0")])[m].copy()
    r, t = np.hypot(x - PX, z - PZ), np.arctan2(z - PZ, x - PX)
    # blue flowers and lines on the plate
    c = (m == CHINA) & (r > 1.44)
    k = np.abs(np.modf(np.abs(t) / 6.28319 * 28)[0] - 0.5)
    vine = c & ((np.abs(r - 1.69) < 0.03) | (np.abs(r - 1.48) < 0.018) | (np.hypot((k * 6.28319 / 28) * r, r - 1.585) < 0.052) | (np.abs(r - 1.585 - 0.055 * np.sin(t * 28)) < 0.013))
    ring = np.zeros(len(p), bool)
    for cx, cz in DISH:
        q = np.hypot(x - cx, z - cz)
        ring |= (m == CHINA) & (((np.abs(q - 0.405) < 0.022) & (y > 0.2)) | (np.abs(q - 0.49) < 0.012) & (y < 0.18))
    base = np.where((vine | ring)[:, None], rgb("#2B58B0"), base)
    # matzah: rows of holes, brown blisters
    s = m == MATZAH
    u, w = spin(x + 1.2, z - 2.74, 13)
    hole = s & (np.abs(np.modf(np.abs(w) / 0.105)[0] - 0.5) < 0.17) & (np.abs(np.modf(np.abs(u) / 0.075)[0] - 0.5) < 0.24)
    burn = np.clip((rough(x * 3.2, z * 3.2, y * 9, 4) - 0.50) * 5, 0, 1)
    base = np.where(s[:, None], mix(base, rgb("#9A5420"), burn * 0.8), base)
    base = np.where(hole[:, None], base * 0.62, base)
    g = rough(x * 7, y * 7, z * 7)
    e = m == EGG
    base = np.where(e[:, None], mix(base, rgb("#A8703A"), np.clip((g - 0.5) * 3, 0, 0.7)), base)
    base = np.where((m == BONE)[:, None], np.where((np.abs(n[:, 1]) < 9)[:, None], mix(rgb("#5E2A14"), rgb("#C98A56"), g), base), base)
    cx, cz = DISH[SHANK]
    u, w = spin(x - cx, z - cz, -32)
    end = (m == BONE) & ((u > 0.17) | (u < -0.40))
    base = np.where(end[:, None], mix(rgb("#D8BC90"), rgb("#F6EAD2"), g), base)
    base = np.where((m == GREEN)[:, None], mix(rgb("#145A24"), rgb("#7ACB4A"), np.clip(g * 1.7 - 0.4 + (y - 0.3), 0, 1)), base)
    base = np.where((m == PASTE)[:, None], mix(rgb("#5A2A16"), rgb("#D09A5A"), np.clip(rough(x * 14, y * 14, z * 14, 3) * 1.6 - 0.35, 0, 1)), base)
    a = np.minimum(np.abs(z - DISH[CHAZERET][1]) / 0.25, 1)
    base = np.where((m == LETTUCE)[:, None], mix(rgb("#E4F0B4"), rgb("#3E9A3A"), a * 0.9 + 0.2 * g), base)
    # the cloth: a woven border of blue lines and small pomegranates
    c = m == CLOTH
    q = np.abs(z - 4.1)
    line = c & ((np.abs(q - 0.34) < 0.025) | (np.abs(q - 0.41) < 0.012))
    f = (np.modf(np.abs(x) / 0.72 + 0.5)[0] - 0.5) * 0.72
    v = z - 4.1
    fruit = c & ((np.hypot(f, v) < 0.14) & (np.hypot(f, v) > 0.095) | (np.abs(f) < 0.05) & (np.abs(v + 0.18) < 0.045) | (np.hypot(np.abs(f) - 0.035, np.abs(v) - 0.03) < 0.02) | (np.abs(np.hypot(np.abs(f) - 0.36, v) - 0.10) < 0.018) & (np.abs(f) > 0.2))
    base = np.where((line | fruit)[:, None], rgb("#3E68B8"), base)
    base = np.where(c[:, None], base * (0.96 + 0.04 * np.sin(x * 50) * np.sin(z * 50))[:, None], base)
    l = m == LINEN
    u, w = spin(x + 1.2, z - 2.8, 6)
    edge = l & (np.maximum(np.abs(u) / 1.12, np.abs(w) / 0.96) > 0.93)
    base = np.where(edge[:, None], rgb("#E8C45A"), base)
    top = np.zeros(len(p), F)
    for cx, cz, h in CANDLES:
        top = np.maximum(top, np.where(np.hypot(x - cx, z - cz) < 0.2, np.clip((y - h + 0.5) / 0.9, 0, 1), 0))
    base = base + rgb("#FFB45A") * (top ** 2 * 0.9 * (m == WAX))[:, None]
    return dict(base=base, metal=(m == SILVER) * 0.9, gloss=(m == CHINA) * 0.8 + (m == WINE) * 1.0 + e * 0.3, thin=np.isin(m, (GREEN, LETTUCE, WAX)) * 0.6, size=0.8)


night = fade([(0, "#4A4A80"), (0.3, "#2A3268"), (1, "#141A40")])
scene = Scene(parts, surface, [((-14, -0.25, -4.7), (14, 0.03, 4.7)), ((-2.7, -0.05, -3.4), (2.7, 2.4, 4.1))], night, sun=(-0.42, 0.72, 0.40), warm="#FFD2A0", bright=0.72, cool="#7C86CC", dim=0.52, lamps=[((x, h + 0.6, z + 0.3), "#FFA850", 2.6) for x, z, h in CANDLES])


def room(o, d):
    """The wall of the room in the light of the candles."""
    b = (-10 - o[:, 2]) / d[:, 2]
    x, y = o[:, 0] + d[:, 0] * b, o[:, 1] + d[:, 1] * b
    y = y + 5.75                                                 # the floor of the room is lower than the table
    glow = np.exp(-((x / 4.5) ** 2 + ((y - 1.5) / 4.5) ** 2))
    panel = np.abs(np.modf(np.abs(x) / 1.5)[0] - 0.5) > 0.47
    c = mix(rgb("#2E3266"), rgb("#8A5E6A"), glow * 0.9) * np.where(panel & (y < 1.3), 0.7, 1)[:, None] * (0.94 + 0.12 * rough(x * 2, y * 2))[:, None]
    rail = np.abs(y - 1.4) < 0.10
    c = np.where(rail[:, None], c * 1.5, c)
    return c, y < 5.27


pic, cover, _ = shot.take(scene, room)
mask = cover > 0.5
Yrow = (np.arange(len(pic)) + 0.5 - shot.up) * shot.cell
fadeout = np.clip((Yrow + shot.up * shot.cell) / 90, 0, 1)
pic = pic * fadeout[:, None, None] + (np.array([0x2A, 0x2E, 0x62]) / 255) * (1 - fadeout[:, None, None])
sheet = Sheet([(pic, mask)], keep=("#2B58B0", "#7ACB4A", "#8A1838", "#FFF4D0", "#E8C45A"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
flames, shine = [], []
for i, (x, z, h) in enumerate(CANDLES):
    u, v = shot.spot(x, h + 0.42, z)
    shine.append((u, v - 12, 105))
    flames += burning(shot.at, (u, v + 4), shot.cell, 0.8, i * 0.41)
write(__file__, [*layers, *halo(shot.at, shine), *flames, shot.under("#8C86A8", 0.3)], ["#12163A", "#1E2450", "#2A2E62"], [0, 0.18, 0.27], L, still=1)
