"""Writes live.json: A long pass in a full stadium in the evening: the brown ball spins over the lines toward us; yellow posts stand behind. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#D8ECF8"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.66, 0.60), warm="#EEF0FF" if not DAY else "#FFF4DC", bright=1.0 if not DAY else 1.12, cool="#6A6AB8" if not DAY else "#90B0E0", dim=0.60)
L = 24
def drift(seed=4, y=-300):
    clo, cm = puffs(300, 84, seed, "#FFFFFF", "#E8F2FA", "#B8D0E8", many=3)
    cs = Sheet([(clo, cm)], 14)
    kit.OWN.update(cs.ink.values())
    return [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), 2.5, 0.08, shot.at, (0, y))]
def egg(r, colors, n, tumble, tilt, laces=True):
    """A ball with two pointed ends in n pictures: it spins around its long side, or turns over (tumble)."""
    s_ = Shot(shot.at, (0, 0, 40), 0, r, 2 * r + 2, 2 * r + 2, wide=4 * r + 4)
    out = []
    for k in range(n):
        t = 360 * k / n
        def to(x, y, z):
            if tumble:
                y, z = spin(y, z, t)
            x, z = spin(x, z, tilt[0])
            x, y = spin(x, y, tilt[1])
            if not tumble:
                y, z = spin(y, z, t)
            return x, y, z
        def q(x, y, z):
            a, b, c = to(x, y, z)
            f = np.hypot(b, c) - 0.98 * np.sqrt(np.clip(1 - (np.abs(a) / 1.72) ** 1.7, 0, 1))
            yield np.maximum(f * 0.6, np.abs(a) - 1.70), 0
        def f(p, n_, m):
            a, b, c = to(*p.T)
            g = np.arctan2(c, b)
            col = colors(a, g)
            return dict(base=col, gloss=np.full(len(a), 0.25))
        pic_, cov, _ = s_.take(Scene(q, f, [((-1.8, -1.8, -1.8), (1.8, 1.8, 1.8))], SKY_, **{**LIGHT, "bright": 1.15}))
        out.append((pic_, cov > 0.5))
    return out

shot = Shot((0.5, 0.78), (0, 3.0, 13), 0, 42, 216, 98)
GRASS, POSTS, PAD, CROWD, POLE, LAMPM, PYLON, BENCH = range(8)
ST = Stand(-17.0, 0.8, 8.0, 4.6, board="#2A4A8A")


def parts(x, y, z):
    yield y - 0.02 * rough(x * 9, z * 9, 0.0, 2), GRASS
    w = -13.0
    yield np.min([stick(x, y, z, (0, 0, w), (0, 1.55, w), 0.13), stick(x, y, z, (-1.55, 1.6, w), (1.55, 1.6, w), 0.085), stick(x, y, z, (-1.55, 1.6, w), (-1.55, 5.6, w), 0.07), stick(x, y, z, (1.55, 1.6, w), (1.55, 5.6, w), 0.07)], 0), POSTS
    yield np.maximum(np.hypot(x, z - w) - 0.26, np.abs(y - 0.6) - 0.6), PAD
    yield ST.dist(x, y, z), CROWD
    p = l = None
    for u, h in ((-5.0, 7.0), (4.9, 7.2)):
        a, c = mast(x, y, z, u, h, -16.8)
        p, l = (a, c) if p is None else (np.minimum(p, a), np.minimum(l, c))
    yield p, POLE
    yield l, LAMPM
    yield np.min([box(x - u, y - 0.24, z - v, 0.09, 0.24, 0.09, 0.02) for u, v in ((-2.5, 2.9), (2.5, 2.9), (-4.4, -12.5), (4.4, -12.5))], 0), PYLON


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#4E9A3E", "#F8D030", "#2A4A8A", "#808080", "#5A6078", "#FFFFFF", "#F0703A", "#FFFFFF")])[m].copy()
    emit = np.zeros_like(base)
    g = m == GRASS
    if g.any():
        X, Z = x[g], z[g]
        c = lawn(X, Z, wide=2.0, along_="z")
        k = np.abs(np.modf(np.abs(Z / 2.0 + 40.5))[0] - 0.5) * 2.0
        inside = (np.abs(X) < 6.4) & (Z > -12.9)
        ln = inside & (k < 0.055 + 0.0 * X)
        k2 = np.abs(np.modf(np.abs(Z / 0.4 + 40.5))[0] - 0.5) * 0.4
        ln |= inside & (k2 < 0.030) & ((np.abs(np.abs(X) - 1.1) < 0.16) | (np.abs(np.abs(X) - 6.0) < 0.16))
        ln |= (np.abs(np.abs(X) - 6.5) < 0.10)
        base[g] = np.where(ln[:, None], rgb("#FFFFFF") * (0.86 + 0.18 * rough(X * 9, Z * 9))[:, None], c)
        end = (Z < -10.9) & (np.abs(X) < 6.4) & ~ln
        base[g] = np.where(end[:, None], np.where((np.modf(np.abs((X + Z) * 0.8 + 40))[0] < 0.5)[:, None], rgb("#2A5AA0"), rgb("#3A6AB4")) * (0.85 + 0.25 * rough(X * 5, Z * 5))[:, None], base[g])
    c = m == CROWD
    if c.any():
        base[c] = ST.color(x[c], y[c], z[c])
    l = m == LAMPM
    emit = np.where(l[:, None], rgb("#FFFBE8") * (1.6 if not DAY else 0.3), emit)
    return dict(base=base, emit=emit, gloss=np.where(m == POSTS, 0.4, 0.03))


pic, cover, _ = shot.take(Scene(parts, surface, [((-15, -0.02, -25.5), (15, 8.2, -12.5)), ((-12, -0.02, -12.6), (12, 0.6, 6.0))], SKY_, **LIGHT))
mask = cover > 0.5
def brown(a, g):
    c = rgb("#9A4E24") * (0.86 + 0.24 * chance(np.floor(a * 18), np.floor(g * 9)))[:, None]
    seam = np.abs(np.modf(np.abs(g / 1.5708 + 40.5))[0] - 0.5) < 0.018
    c = np.where(seam[:, None], rgb("#4A2010"), c)
    lace = (np.abs(g) < 0.05) & (np.abs(a) < 0.55) | (np.abs(g) < 0.20) & (np.abs(a) < 0.58) & (np.abs(np.modf(np.abs(a * 6 + 40.5))[0] - 0.5) < 0.17)
    return np.where((lace | (np.abs(np.abs(a) - 1.12) < 0.07))[:, None], rgb("#FFF8EA"), c)
BALLS = egg(17, brown, 6, False, (-50, 22))
sheet = Sheet([(pic, mask), *BALLS], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(40, 12, 0.32)] if not DAY else drift(5)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if not DAY:
    for i, (u, h) in enumerate(((-5.0, 7.0), (4.9, 7.2))):
        a, b = shot.spot(u, h, -16.6)
        layers += halo(shot.at, [(round(a, 1), round(b, 1), 80)], "#E8F0FF", 0.42, every=(8, 6)[i], levels=4, alpha=(0.85, 1, 0.85))
way = lambda t: (2.4 - 5.4 * t, 1.2 + 9.6 * t * (1 - t) + 1.4 * t, -11.0 + 18.6 * t)
go = fly(shot, 8, way, 40, 0.10, 0.62)
# its shadow runs along below it
layers.append(pixels(["...xxxxxx...", ".xxxxxxxxxx.", "xxxxxxxxxxxx", ".xxxxxxxxxx.", "...xxxxxx..."], {"x": "#16301E"}, C, 0.4, shot.at, (0, 0), alpha=0.45, moves=[*fly(shot, 8, lambda t: (way(t)[0] + 0.6, 0.0, way(t)[2] - 0.2), 24, 0.10, 0.62), shown(8, 0.10, 0.62)]))
kit.OWN.add("#16301E")
layers += turning(sheet, BALLS, C * 0.72, 0.6, shot.at, (0, 0), 0.5, [*go, shown(8, 0.10, 0.62)])
layers += flashes(shot.at, C, [shot.spot(-9 + 18 * ((i * 0.618) % 1), 1.8 + 3.0 * ((i * 0.382) % 1), -20) for i in range(9)])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=3.4)
