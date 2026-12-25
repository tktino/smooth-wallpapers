"""Writes live.json: A raked garden: lines in the sand run around three mossy stones, an old wall with a roof of tiles, a maple; now and then a leaf falls. Run it after changing anything here, then tools/build.py."""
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
from world import Tree, together_trees
shot = Shot((0.5, 0.77), (0, 4.6, 13), 0, 42, 212, 102)
SAND, STONE, MOSS, WALLM, TILE, LEAFM, WOODM, FRAME = range(8)
GROUPS = [(-1.15, 1.1, 0.95, 1.35), (1.55, -1.7, 0.75, 0.85), (0.75, 3.6, 0.45, 0.42)]
TR = [Tree(-3.4, -7.4, 1.35, 4, "round", "autumn", spread=1.25), Tree(3.5, -8.0, 1.12, 9, "tall", "autumn", spread=1.2)]


def rock(x, y, z, a, b, w, h, s):
    X, Z = spin(x - a, z - b, 24 * s)
    d = ball(X, y - h * 0.18, Z, w, h * 0.92, w * 0.72)
    d = np.maximum(d, X * 0.75 + y * 0.66 - h * 0.86 - 0.1)
    return d + 0.16 * (rough(x * 2.0, y * 2.0, z * 2.0, 4) - 0.5)


def parts(x, y, z):
    r = np.min([np.hypot((x - a) / 1.15, (z - b) * 1.0) - w * 0.95 for a, b, w, _ in GROUPS], 0)
    near_ = r < 1.25
    q = np.where(near_, r * 4.0, z * 3.2)
    yield (y - 0.030 * np.sin(q * 6.28319 / 1.0) * (z > -4.6)) * 0.6, SAND
    yield np.min([rock(x, y, z, a, b, w, h, i + 1) for i, (a, b, w, h) in enumerate(GROUPS)], 0) * 0.75, STONE
    m = np.min([np.maximum(np.hypot((x - a) / 1.15, z - b) - w * 1.18 - 0.12 * np.sin(np.arctan2(z - b, x - a) * 5 + i), np.abs(y) - 0.10 - 0.06 * rough(x * 4, z * 4, 0.0, 2)) for i, (a, b, w, _) in enumerate(GROUPS)], 0)
    yield np.minimum(m, np.maximum(np.abs(z + 5.0) - 0.42, y - 0.16 - 0.10 * rough(x * 3, z * 3, 0.0, 2))) * 0.7, MOSS
    yield np.maximum(np.abs(z + 5.75) - 0.20, y - 1.75), WALLM
    k = np.abs(np.modf(np.abs(x / 0.34 + 60.5))[0] - 0.5) * 0.34
    s = np.abs(z + 5.75)
    yield np.minimum(np.maximum(np.abs(y - 2.10 + s * 0.55) - 0.05 - 0.05 * np.sqrt(np.clip(1 - (k / 0.10) ** 2, 0, 1)), s - 0.62), np.hypot(y - 2.17, z + 5.75) - 0.12) * 0.8, TILE
    yield together_trees(TR, "leaf", x, y, z), LEAFM
    yield together_trees(TR, "wood", x, y, z), WOODM
    yield box(x, y - 0.05, z - 5.6, 9, 0.12, 0.5, 0.03), FRAME


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#E8E0D0", "#7A7E88", "#5E8A3A", "#D8B888", "#5A6270", "#D8502A", "#5A4234", "#A8703E")])[m].copy()
    s = m == SAND
    base = np.where(s[:, None], base * (0.90 + 0.16 * chance(np.floor(x * 34), np.floor(z * 24)))[:, None], base)
    k = m == STONE
    v = rough(x * 5, y * 5, z * 5, 4)
    base = np.where(k[:, None], mix(rgb("#5E6470"), rgb("#A8AAB0"), np.clip(v * 1.6 - 0.3, 0, 1)), base)
    mo = k & (n[:, 1] > 0.35) & (rough(x * 2.4, y * 2.4, z * 2.4, 3) > 0.50) | (m == MOSS)
    base = np.where(mo[:, None], mix(rgb("#4A7A30"), rgb("#92BC4E"), rough(x * 9, y * 9, z * 9, 3)) * (0.82 + 0.3 * chance(np.floor(x * 26), np.floor(y * 26), np.floor(z * 26)))[:, None], base)
    w = m == WALLM
    c = rgb("#D8B888") * (0.82 + 0.26 * rough(x * 0.9, y * 1.6, 0.0, 5))[:, None]
    c = np.where(((y < 0.55 + 0.25 * rough(x * 1.4, 3.0, 0.0, 3)) & (rough(x * 2, y * 3, 1.0, 3) > 0.42))[:, None], c * 0.82, c)
    base = np.where(w[:, None], c, base)
    t = m == TILE
    base = np.where(t[:, None], base * (0.8 + 0.4 * chance(np.floor(x / 0.34 + 60.5), np.sign(z + 5.75)))[:, None], base)
    l = m == LEAFM
    if l.any():
        q = rough(x[l] * 6, y[l] * 6, z[l] * 6, 2)
        base[l] = np.where((x[l] < 0)[:, None], mix(rgb("#B8281E"), rgb("#F07A34"), np.clip(q * 1.8 - 0.4, 0, 1)), mix(rgb("#C87A1E"), rgb("#F8CC50"), np.clip(q * 1.8 - 0.4, 0, 1))) * (0.82 + 0.3 * chance(np.floor(x[l] * 13), np.floor(y[l] * 13), np.floor(z[l] * 13)))[:, None]
    f = m == FRAME
    base = np.where(f[:, None], base * grain(p, 0.4)[:, None], base)
    fall_ = ((m == SAND) | (m == MOSS)) & (chance(np.floor(x * 6), np.floor(z * 5), 4.0) < 0.05 * np.clip((-z - 2.5) / 2, 0, 1)) & (np.hypot(np.modf(np.abs(x * 6 + 60))[0] - 0.5, np.modf(np.abs(z * 5 + 60))[0] - 0.5) < 0.42) & (n[:, 1] > 0.75)
    base = np.where(fall_[:, None], rgb("#D8482A"), base)
    return dict(base=base, gloss=np.where(t, 0.15, 0.03), thin=np.where(l, 0.4, 0))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#7A9AA8", "#A8C4C8") if DAY else ("#26305E", "#3A4A7E")
    t = 0.5 + 6.5 * (rough(x / 15 + 3, 2.0, 0.0, 4) - 0.36) * 2
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.5, y * 0.5, 0.0, 4))), ok & (y < t))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-9, -0.2, -11), (9, 7.2, 6.2))], SKY_, **LIGHT), back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(5, -290)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
LEAF = ["...a...", ".a.a.a.", ".aabaa.", "aabbbaa", ".aabaa.", "..aba..", "...b..."]
for i, (x0, t0, c) in enumerate(((-120, 0.0, 0), (-64, 0.36, 0), (118, 0.62, 1), (-92, 0.80, 0), (62, 0.18, 1))):
    ink = (("#D8402A", "#8A2418"), ("#F0B030", "#A8701E"))[c]
    if not DAY:
        ink = (("#8A3A48", "#5A2438"), ("#A88A58", "#6A5444"))[c]
    kit.OWN.update(ink)
    layers.append(pixels(LEAF, dict(zip("ab", ink)), C * 0.9, 0.6, shot.at, (x0, -170), moves=[move("x", 12, 0, 26, 2, 30, 8, 34, phase=t0), move("y", 12, 0, 60, 105, 170, 212, 268, phase=t0), move("turn", 12, 0, 80, -30, 110, 20, 130, phase=t0), move("alpha", 12, (0, 0), (0.06, 1), (0.92, 1), (1, 0), phase=t0)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=5.0)
