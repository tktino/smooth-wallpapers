"""Writes live.json: Friday evening: two candles, two braided loaves and a silver cup of wine. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
from kit import *
from paint import *

L, A, C, W, UP, DOWN = 12, (0.5, 0.64), 1.5, 540, 176, 206
CANDLES = [(-0.62, -0.9), (0.62, -0.9)]                         # decimetres
SILVER, WAX, CLOTH, BREAD, BOARD, WINE, FRINGE = range(7)
LOAVES = ((-0.72, 2.25, 10), (0.55, 1.15, 10))


def loaf(x, y, z):
    """A plait: fat strands that come from the left and the right in turn and dive under each other."""
    d = ball(x, y - 0.2, z, 1.12, 0.26, 0.40)
    for i in range(-3, 4):
        e = 1 - (abs(i) / 4.3) ** 2.2
        s = 1 if i % 2 else -1
        u, v = spin(x - i * 0.30, z - s * 0.15 * e, -s * 38)
        d = melt(d, ball(u, y - 0.33 * e, v, 0.40 * e, 0.29 * e, 0.215 * e), 0.025)
    return d * 0.8


def parts(x, y, z):
    fold = 0.02 * np.sin(x * 1.7 + np.sin(z * 1.1) * 1.4)
    yield box(x, y + 0.1 - fold, z - 0.7, 14, 0.09, 3.0, 0.03), CLOTH
    yield np.maximum(np.abs(z - 3.72 - 0.05 * np.sin(x * 5) * np.clip(-y, 0, 1)) - 0.03, np.maximum(y - 0.0, -5 - y)) * 0.9, CLOTH
    for cx, cz in CANDLES:
        r = np.hypot(x - cx, z - cz)
        yield turned(r, y, [(0.0, 0.42), (0.05, 0.44), (0.12, 0.34), (0.2, 0.16), (0.34, 0.1), (0.5, 0.17), (0.62, 0.1), (1.0, 0.075), (1.3, 0.12), (1.42, 0.2), (1.52, 0.1), (1.62, 0.13), (1.74, 0.24), (1.8, 0.25)]), SILVER
        yield turned(r, y, [(1.75, 0.115), (1.9, 0.115), (3.0, 0.11), (3.06, 0.07)]), WAX
        yield ball(x - cx - 0.11, y - 1.95, z - cz - 0.06, 0.03, 0.12), WAX
    yield box(x + 0.08, y - 0.07, z - 1.72, 2.1, 0.06, 1.2, 0.04), BOARD
    for cx, cz, turn in LOAVES:
        u, v = spin(x - cx, z - cz, turn)
        yield loaf(u, y - 0.12, v), BREAD
    r = np.hypot(x - 1.72, z + 0.35)
    yield np.maximum(turned(r, y, [(0, 0.38), (0.05, 0.4), (0.12, 0.26), (0.24, 0.08), (0.42, 0.07), (0.5, 0.14), (0.58, 0.09), (0.7, 0.24), (0.9, 0.36), (1.2, 0.4), (1.45, 0.42)]), -turned(r, y - 0.05, [(0.7, 0.18), (0.9, 0.30), (1.2, 0.35), (1.6, 0.38)])), SILVER
    yield tube(r, y - 1.22, 0.36, 0.08), WINE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D8DCE8", "#FBF3E2", "#F3F0F2", "#C9772E", "#7A4A2A", "#6A1028", "#E8D9A8")])[m].copy()
    bump = np.zeros(len(p), F)
    bread = m == BREAD
    crust = np.zeros(len(p), F)
    seed = np.zeros(len(p), bool)
    for cx, cz, turn in LOAVES:
        u, v = spin(x - cx, z - cz, turn)
        near = (np.abs(u) < 1.2) & (np.abs(v) < 0.7)
        crust = np.where(near, np.clip((y - 0.18) / 0.5, 0, 1), crust)
        i, j = np.floor(u * 15), np.floor(v * 15)
        q = np.hypot(u * 15 - i - 0.3 - 0.4 * chance(i, j), (v * 15 - j - 0.3 - 0.4 * chance(j, i)) * 1.7)
        seed |= near & (q < 0.3) & (chance(i, j, 3) < 0.55) & (n[:, 1] > 0.35)
    base = np.where(bread[:, None], mix(rgb("#E9B062"), rgb("#9A4A18"), crust * (0.55 + 0.6 * rough(x * 3, y * 3, z * 3))), base)
    base = np.where((bread & seed)[:, None], rgb("#FFEFC4"), base)
    c = m == CLOTH
    lace = c & (z > 3.6)
    a = (np.modf(np.abs(x) / 0.5 + 0.5)[0] - 0.5) * 0.5
    r, t = np.hypot(a, y + 0.75), np.arctan2(y + 0.75, a)
    flower = (np.abs(r - 0.13 - 0.04 * np.cos(t * 6)) < 0.02) | (r < 0.035)
    band = (np.abs(y + 0.45) < 0.02) | (np.abs(y + 1.05) < 0.02)
    base = np.where((lace & (flower | band))[:, None], rgb("#B99444"), base)
    base = np.where(c[:, None], base * (0.95 + 0.05 * np.sin(x * 55) * np.sin((z + y) * 55))[:, None], base)
    base = np.where((m == BOARD)[:, None], base * (0.6 + 0.8 * rough(x * 1.2, z * 9))[:, None], base)
    cup = (m == SILVER) & (y > 0.85) & (y < 1.25) & (x > 1.4)
    bump = np.where(cup, np.cos(np.arctan2(z + 0.35, x - 1.72) * 14) * np.cos((y - 1.05) * 16), bump)
    top = np.clip((y - 2.2) / 0.85, 0, 1) * (m == WAX)
    base = base + rgb("#FFB45A") * (top ** 2 * 0.9)[:, None]
    return dict(base=base, metal=(m == SILVER) * 0.92, gloss=bread * 0.45 + (m == WINE) * 1.0 + (m == BOARD) * 0.3, bump=bump, thin=(m == WAX) * 0.6)


dusk = fade([(0, "#F09A6A"), (0.10, "#C06A78"), (0.3, "#5A4684"), (1, "#1E2250")])
scene = Scene(parts, surface, [((-14, -5.1, -2.4), (14, 3.3, 3.9))], dusk, sun=(-0.35, 0.6, 0.72), warm="#FFC890", bright=0.5, cool="#7470B8", dim=0.5, lamps=[((x, 3.3, z + 0.3), "#FFA648", 2.3) for x, z in CANDLES])
K = 50
pic, cover, _ = scene.picture(W, UP + DOWN, (0, 4.6, 14), (0, 0.8, 0), K, (0.5, UP / (UP + DOWN)), back=town(60, (0.6, 2.6), 4.6, wall="#4A3664", mist="#94587C", lit="#FFCF80", share=0.2, dome=0.4, seed=8.2))
sheet = Sheet([(pic, cover > 0.5)], keep=("#FFE9A8", "#8A1838", "#FFEFC4"))
layers = sheet.cut(sheet.rows(pic, cover > 0.5), C, 0.3, A, (0, 0), (0.5, UP / (UP + DOWN)))
spot = lambda x, y, z: (x * 14 / (14 - z) * K * C, -((y - 4.6) * 14 / (14 - z) + 3.8) * K * C)
flames, shine = [], []
for i, (x, z) in enumerate(CANDLES):
    u, v = spot(x, 3.08, z)
    shine.append((u, v - 14, 150))
    flames += burning(A, (u, v + 4), C, 1.0, i * 0.41)
layers = [*stars(50, 7, 0.36), *layers, *halo(A, shine), *flames, path(rect(-2000, DOWN * C - 2, 4000, 900), "#6E5E78", 0.3, A)]
write(__file__, layers, ["#171B45", "#33306A", "#6A4A82", "#C06A78", "#F09A6A"], [0, 0.24, 0.38, 0.5, 0.58], L, still=1)
