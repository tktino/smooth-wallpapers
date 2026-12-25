"""Writes live.json: A kitten beside a basket of yarn; one ball has rolled off, and a paw is after it. Run it after changing anything here, then tools/build.py."""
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
from cats import *
from cats import dress
L = 24
SKY_ = fade([(0, "#F8D8A8"), (1, "#D8A890")]) if DAY else fade([(0, "#3A3068"), (1, "#1A1840")])
LIGHT = dict(sun=(-0.55, 0.60, 0.58), warm="#FFE6BC" if DAY else "#8A90E0", bright=1.05 if DAY else 0.40, cool="#A8A8D8" if DAY else "#5A58A8", dim=0.66)
class Orange(Cat):
    def coat(self, p, n):
        c, e = super().coat(p, n)
        x, Y, z = self.body(*p.T)
        u, v, w = self.skull(x, Y, z)
        eye = (np.abs(v - 0.02) < 0.17) & (np.abs(np.abs(u) - 0.20) < 0.15) & (w > 0.25)
        lum = c @ V(0.2126, 0.7152, 0.0722)
        fur = (lum < 0.52) & ~eye
        k = np.clip(lum / 0.30, 0, 1) ** 0.7
        o = np.stack([np.interp(k, [0, 0.4, 1], [t[i] for t in (rgb("#A8481A"), rgb("#D87A2C"), rgb("#F8B868"))]) for i in range(3)], 1)
        return np.where(fur[:, None], o, c), e


def planks(x, z, a="#B87848", b="#8A5432", wide=0.42):
    """Floor boards that run towards us."""
    i = np.floor(x / wide)
    j = np.floor(z / 2.6 + chance(i))
    c = mix(rgb(a), rgb(b), chance(i, j)) * (0.82 + 0.30 * rough(x * 9, z * 1.1, i * 0.37, 3))[:, None]
    e = (np.abs(np.modf(np.abs(x / wide) + 50)[0] - 0.0) < 0.05) | (np.modf(np.abs(z / 2.6 + chance(i)) + 50)[0] < 0.010)
    return np.where(e[:, None], c * 0.55, c)



shot = Shot((0.5, 0.80), (0, 3.4, 13), 0, 44, 200, 92, wide=400)
WALL, FLOOR, SKIRT, BASKET, YARN, RUG, NEEDLE, WIN, POT, LEAF = range(10)
YC = ["#E8485A", "#F0B040", "#4AA8B8", "#8A6AD0", "#F08AB0", "#F8F0E0"]
BALLS = [(1.12, 0.92, -0.30, 0.33, 0), (1.62, 0.95, -0.42, 0.32, 1), (1.38, 0.90, 0.10, 0.31, 2), (1.88, 0.90, 0.02, 0.29, 3), (1.45, 1.24, -0.25, 0.30, 4), (-2.05, 0.27, 1.75, 0.27, 5)]


def cast(s):
    return [Orange(GRAY, (-0.75, 0.0, -0.15, 0.80), turn=s.get("turn", (16, 10, -4)), gaze=s.get("see", (0.02, -0.03)), closed=bool(s.get("shut")), swing=s.get("wag", 0), paw=s.get("paw"))]


def build(s):
    who = cast(s)

    def parts(x, y, z):
        yield who[0].dist(x, y, z), 80
        if s.get("alone"):
            return
        yield z + 2.1, WALL
        yield y, FLOOR
        yield np.maximum(z + 2.0, y - 0.38), SKIRT
        X, Z = x - 1.5, z + 0.15
        q, a = np.hypot(X, Z), np.arctan2(Z, X)
        i = np.floor(y / 0.105)
        w = 0.022 * np.sin(a * 30 + 3.14159 * (i % 2)) + 0.018 * np.cos((y / 0.105 - i - 0.5) * 6.28)
        r = np.interp(y, [0, 0.75], [0.66, 0.84]) + w
        yield np.maximum(np.maximum(q - r, -(q - r + 0.09)), np.abs(y - 0.39) - 0.39) * 0.6, BASKET
        yield np.maximum(q - 0.7, np.abs(y - 0.06) - 0.05), BASKET
        yield (np.hypot(q - 0.85, y - 0.79) - 0.062 - 0.016 * np.sin(a * 34)) * 0.7, BASKET
        h = np.maximum(np.hypot(np.hypot(X / 1.0, (y - 0.80) / 1.25) - 0.86, Z) - 0.045, 0.80 - y)
        yield h * 0.8, BASKET
        d = None
        for u, v, w_, r_, _ in BALLS:
            A, B, C_ = x - u, y - v, z - w_
            e = np.sqrt(A * A + B * B + C_ * C_) - r_
            d = e if d is None else np.minimum(d, e)
        yield d - 0.010 * np.sin(rough(x * 2.4, y * 2.4, z * 2.4, 1) * 60 + (x + 2 * y) * 60), YARN
        yield np.maximum(np.hypot(x / 1.35, z - 0.9) - 2.05, np.abs(y - 0.015) - 0.03), RUG
        yield np.min([stick(x, y, z, (1.25, 0.9, -0.1), (0.85, 1.95, 0.05), 0.026), ball(x - 0.85, y - 1.96, z - 0.05, 0.055), stick(x, y, z, (1.6, 0.9, 0.0), (2.0, 1.85, 0.15), 0.026), ball(x - 2.0, y - 1.86, z - 0.15, 0.055)], 0), NEEDLE

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#6A8A8A", "#B87848", "#F4EADA", "#D09A58", "#FFFFFF", "#E8D8C0", "#F8E8C8", "#FFFFFF", "#C86A48", "#4E9A48") + ("#808080",) * 72])[m].copy()
        emit = np.zeros_like(base)
        w = m == WALL
        st = np.modf(np.abs(x * 1.15 + 40))[0]
        bl = np.hypot(np.modf(np.abs(x * 1.15 + 40))[0] - 0.5, np.modf(np.abs(y * 1.15 + 0.5 * (np.floor(x * 1.15 + 40) % 2)))[0] - 0.5)
        c = np.where((bl < 0.10)[:, None], rgb("#A8C0B4"), np.where(((bl > 0.13) & (bl < 0.17))[:, None], rgb("#86A29C"), base))
        base = np.where(w[:, None], c * (V(1, 1, 1) if DAY else V(0.40, 0.36, 0.56)), base)
        base = np.where((m == FLOOR)[:, None], planks(x, z), base)
        b = m == BASKET
        base = np.where(b[:, None], base * (0.72 + 0.45 * rough(x * 13, y * 13, z * 13, 2))[:, None], base)
        k = m == YARN
        if k.any():
            q = np.argmin([np.hypot(np.hypot(x[k] - u, y[k] - v), z[k] - t) - r for u, v, t, r, _ in BALLS], 0)
            th = np.sin(rough(x[k] * 2.4, y[k] * 2.4, z[k] * 2.4, 1) * 60 + (x[k] + 2 * y[k]) * 60)
            base[k] = np.stack([rgb(YC[c]) for *_, c in BALLS])[q] * (0.80 + 0.26 * th)[:, None]
        r = m == RUG
        d = np.hypot(x / 1.35, z - 0.9)
        base = np.where(r[:, None], np.stack([rgb("#E8D8C0"), rgb("#C86A5A"), rgb("#E8D8C0"), rgb("#4A8A94")])[np.floor(d * 3.4).astype(int) % 4] * (0.82 + 0.22 * np.abs(np.sin(d * 42)))[:, None], base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, gloss=np.where(m == NEEDLE, 0.3, 0.03), thin=np.where(m == YARN, 0.2, (m >= 80) * 0.15))
    return Scene(parts, surface, [((-6, -0.02, -2.15), (6, 6.5, 4.9))], SKY_, **LIGHT, lamps=[] if DAY else [((-2.6, 3.4, 1.6), "#FFB868", 4.5)])


PAW = (0.42, 0.62, 1.05)
stage, sheet, layers, wall_ = home(shot, build, cast, up=128, down=14, wide=190, wall=(2, 30))
kit.OWN.update(sheet.ink.values())
layers += stage.act(sheet, 6, dict(shut=1), (0, 0), (0.60, 1), (0.635, 0), (1, 0))
layers += stage.act(sheet, 4, dict(wag=2.0), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
layers += stage.act(sheet, 4, dict(wag=-2.0), (0, 0), (0.75, 1), (1, 1))
layers += stage.act(sheet, 12, dict(paw=PAW), (0, 0), (0.045, 1), (0.13, 0), (1, 0), depth=0.5)
# the ball that will not stay: it rolls to the kitten and away again, and pulls its thread behind it
C = shot.cell
bs = Shot(shot.at, (0, 0, 30), 0, 100, 34, 34, wide=68)
def ballpic(x, y, z):
    yield np.sqrt(x * x + y * y + z * z) - 0.30 - 0.008 * np.sin(rough(x * 2.4 + 5, y * 2.4, z * 2.4, 1) * 60 + (x + 2 * y) * 60), 0
def ballcolor(p, n, m):
    x, y, z = p.T
    th = np.sin(rough(x * 2.4 + 5, y * 2.4, z * 2.4, 1) * 60 + (x + 2 * y) * 60)
    return dict(base=rgb("#E8485A") * (0.80 + 0.26 * th)[:, None])
B_ = Shot(shot.at, (0, 0, 30), 0, 50, 17, 17, wide=34)
b_, bc, _ = B_.take(Scene(ballpic, ballcolor, [((-0.34, -0.34, -0.34), (0.34, 0.34, 0.34))], SKY_, **{**LIGHT, "sun": (0, 0.3, 0.95), "bright": 1.0 if DAY else 0.75}), None, 4)
BS = Sheet([(b_, bc > 0.5)], 16)
kit.OWN.update([*BS.ink.values(), "#2A1810"])
x0, y0 = shot.spot(-0.30, 0.0, 2.3)
x1, y1 = shot.spot(1.35, 0.0, 2.9)
r = 0.30 * 50 * C
KX = [(0, x0), (0.10, x0), (0.40, x1), (0.62, x1), (0.92, x0), (1, x0)]
KY = [(0, y0), (0.10, y0), (0.40, y1), (0.62, y1), (0.92, y0), (1, y0)]
turn_ = (x1 - x0) / r * 57.3
kx, ky = [(t, round(v, 1)) for t, v in KX], [(t, round(v - r, 1)) for t, v in KY]
kit.OWN.add("#C83A4C")
for i in range(9):                                               # the thread lies behind it in small bends
    f = i / 9
    xx, yy = x1 + 40 + (x0 - 20 - x1 - 40) * 0, y1
    a, b = x1 + (x0 - x1) * (f + 0.03), y1 + (y0 - y1) * f + 4 * math.sin(i * 1.7)
layers.append(pixels(["..xxxxxxxxxxxxxxxxxx..", "xxxxxxxxxxxxxxxxxxxxxx", "..xxxxxxxxxxxxxxxxxx.."], {"x": "#2A1810"}, C, 0.58, shot.at, (3, 0), alpha=0.45, moves=[move("x", 12, *kx), move("y", 12, *[(t, round(v + r - 1, 1)) for t, v in ky])]))
layers.append(lone(BS.rows(b_, bc > 0.5), BS.ink, C, 0.6, shot.at, (0, 0), (0.5, 0.5), moves=[move("x", 12, *kx), move("y", 12, *ky), move("turn", 12, (0, 0), (0.10, 0), (0.40, round(turn_, 1)), (0.62, round(turn_, 1)), (0.92, 0), (1, 0))]))
low = lowest(layers)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=1)
