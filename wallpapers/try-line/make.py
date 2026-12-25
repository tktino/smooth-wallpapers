"""Writes live.json: Tall white posts on a green field; the oval ball turns over and over and sails between them. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.78), (0, 2.8, 13), 0, 42, 216, 98)
GRASS, POSTS, PAD, CROWD, POLE, LAMPM, FLAG, TEE = range(8)
ST = Stand(-15.0, 0.8, 6.0, 3.4, board="#8A2A4A")
W0 = -6.5


def parts(x, y, z):
    yield y - 0.03 * rough(x * 9, z * 9, 0.0, 2), GRASS
    yield np.min([stick(x, y, z, (s * 1.7, 0, W0), (s * 1.7, 5.75, W0), 0.085, 0.065) for s in (-1, 1)] + [stick(x, y, z, (-1.7, 1.75, W0), (1.7, 1.75, W0), 0.065)], 0), POSTS
    yield np.min([box(x - s * 1.7, y - 0.75, z - W0, 0.21, 0.75, 0.21, 0.07) for s in (-1, 1)], 0), PAD
    yield ST.dist(x, y, z), CROWD
    p = l = None
    for u, h in ((-6.4, 6.0), (6.2, 6.2)):
        a, c = mast(x, y, z, u, h, -14.5)
        p, l = (a, c) if p is None else (np.minimum(p, a), np.minimum(l, c))
    yield p, POLE
    yield l, LAMPM
    f = np.min([stick(x, y, z, (u, 0, v), (u, 0.95, v), 0.035) for u, v in ((-3.6, -1.0), (3.6, -1.0), (-5.4, W0), (5.4, W0))], 0)
    yield np.minimum(f, np.min([box(x - u - 0.22, y - 0.80 - 0.03 * np.sin((x - u) * 14), z - v, 0.22, 0.14, 0.012) for u, v in ((-3.6, -1.0), (3.6, -1.0), (-5.4, W0), (5.4, W0))], 0)), FLAG
    yield np.maximum(np.hypot(x - 0.35, z - 3.0) - 0.20 + 0.3 * y, np.abs(y - 0.08) - 0.08), TEE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#4E9A3E", "#FFFFFF", "#8A2A4A", "#808080", "#5A6078", "#FFFFFF", "#F8C030", "#F07A3A")])[m].copy()
    emit = np.zeros_like(base)
    g = m == GRASS
    if g.any():
        X, Z = x[g], z[g]
        c = lawn(X, Z, wide=2.2, along_="z")
        ln = (np.abs(Z - W0) < 0.12) | (np.abs(Z - 0.8) < 0.085) | (np.abs(Z + 1.9) < 0.08) & (np.modf(np.abs(X * 0.6 + 40))[0] < 0.5) | (np.abs(np.abs(X) - 7.0) < 0.07)
        mud = rough(X * 0.8 + 2, Z * 0.8, 4.0, 4) > 0.64
        c = np.where(mud[:, None], mix(c, np.broadcast_to(rgb("#8A7A4A"), c.shape), np.full(len(X), 0.55)), c)
        base[g] = np.where(ln[:, None], rgb("#FFFFFF") * (0.84 + 0.2 * rough(X * 9, Z * 9))[:, None], c)
    c = m == CROWD
    if c.any():
        base[c] = ST.color(x[c], y[c], z[c], seed=3.0)
    q = m == PAD
    base = np.where((q & (np.modf(np.abs(y * 1.0 + 0.1))[0] < 0.18))[:, None], rgb("#F8E8D8"), base)
    emit = np.where((m == LAMPM)[:, None], rgb("#FFFBE8") * (1.6 if not DAY else 0.3), emit)
    return dict(base=base, emit=emit, gloss=np.where(m == POSTS, 0.4, 0.03))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#6A9A7A", "#A8C89A") if DAY else ("#26305E", "#3A4A7E")
    t = 1.0 + 12 * (rough(x / 16 + 3, 2.0, 0.0, 4) - 0.36) * 2
    return layer([(far(mix(rgb(a), rgb(b), rough(x * 0.7, y * 0.7, 0.0, 4))), ok & (y < t))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-14, -0.02, -21.5), (14, 7.2, -6.0)), ((-10, -0.02, -6.2), (10, 1.2, 6.0))], SKY_, **LIGHT), back)
mask = cover > 0.5
def panels(a, g):
    k = np.floor(np.abs(g / 1.5708 + 40.5)) % 2
    c = np.where((k > 0)[:, None], rgb("#FFFFFF"), rgb("#F4F0E8"))
    band = (np.abs(np.abs(a) - 0.95) < 0.20)
    wave = np.abs(np.modf(np.abs(g * 1.2732 + a * 0.9 + 40))[0] - 0.5) < 0.16
    c = np.where((band)[:, None], np.where((k > 0)[:, None], rgb("#2A9A8A"), rgb("#F0703A")), c)
    c = np.where((wave & (np.abs(a) < 0.6))[:, None], rgb("#3A5AA8"), c)
    seam = np.abs(np.modf(np.abs(g / 1.5708 + 40.0))[0] - 0.5) > 0.485
    return np.where(seam[:, None], rgb("#8A94A4"), c)
BALLS = egg(15, panels, 8, True, (90, 0))
sheet = Sheet([(pic, mask), *BALLS], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = [*stars(50, 12, 0.34)] if not DAY else drift(6, -312)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
if not DAY:
    for i, (u, h) in enumerate(((-6.4, 6.0), (6.2, 6.2))):
        a, b = shot.spot(u, h, -14.3)
        layers += halo(shot.at, [(round(a, 1), round(b, 1), 80)], "#E8F0FF", 0.42, every=(8, 6)[i], levels=4, alpha=(0.85, 1, 0.85))
# it waits on the tee, flies, and comes to rest far behind
way = lambda t: (0.35 - 0.1 * t, 0.62 + 13.0 * t * (1 - t) * (1 - 0.25 * t) + 0.0 * t, 3.0 - 16.5 * t)
go = fly(shot, 8, way, 40, 0.25, 0.56)
a, b = BALLS[0]
x0, y0 = shot.spot(*way(0))
k0 = 13 / (13 - 3.0)
layers.append(pixels(["...xxxxxx...", ".xxxxxxxxxx.", "xxxxxxxxxxxx", ".xxxxxxxxxx.", "...xxxxxx..."], {"x": "#16301E"}, C, 0.4, shot.at, (0, 0), alpha=0.45, moves=[*fly(shot, 8, lambda t: (way(t)[0] + 0.5, 0.0, way(t)[2] - 0.1), 24, 0.25, 0.56), move("alpha", 8, (0, 0), (0.06, 1), (0.54, 1), (0.56, 0), (1, 0))]))
kit.OWN.add("#16301E")
still_ = lone(sheet.rows(a, b), sheet.ink, C * 0.78, 0.6, shot.at, (round(x0, 1), round(y0, 1)), (0.5, 0.5), moves=[move("scale", 8, k0, k0), move("alpha", 8, (0, 0), (0.06, 1), (0.2499, 1), (0.25, 0), (1, 0))])
layers.append(still_)
layers += turning(sheet, BALLS, C * 0.78, 0.6, shot.at, (0, 0), 1, [*go, move("alpha", 8, (0, 0), (0.25, 1), (0.56, 0), (1, 0), ease="step")])
layers += flashes(shot.at, C, [shot.spot(-9 + 18 * ((i * 0.618) % 1), 1.6 + 2.2 * ((i * 0.382) % 1), -17) for i in range(7)])
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=3.0)
