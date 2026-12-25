"""Writes live.json: Tennis on red clay, seen from behind the line: a rally that never ends; each bounce leaves a puff of dust. Run it after changing anything here, then tools/build.py."""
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
SKY_ = fade([(0, "#D8ECF8"), (1, "#5AA0E0")]) if DAY else fade([(0, "#8A6AA8"), (1, "#1A2058")])
LIGHT = dict(sun=(-0.48, 0.62, 0.40), warm="#FFF0D4" if DAY else "#D8DCFF", bright=1.12 if DAY else 0.80, cool="#90B0E0" if DAY else "#5A5AB0", dim=0.60)
L = 24
shot = Shot((0.5, 0.78), (0, 4.4, 13), 0, 40, 222, 100)
CLAY, NETM, TAPE, POST, HEDGE, STANDM, CHAIR, RACK, STR, TREE, TOWEL = range(11)
SD = Stand(-19.0, 0.9, 5.0, 2.8, board="#2A6A4A")
NZ = -4.6                                                        # where the net is


def parts(x, y, z):
    yield y - 0.012 * rough(x * 12, z * 12, 0.0, 2), CLAY
    sag = 1.02 - 0.10 * np.clip(1 - np.abs(x) / 5.0, 0, 1)
    yield np.maximum(np.maximum(np.abs(z - NZ) - 0.02, np.abs(x) - 5.2), np.abs(y - sag / 2) - sag / 2), NETM
    yield np.minimum(np.maximum(np.maximum(np.abs(z - NZ) - 0.035, np.abs(x) - 5.2), np.abs(y - sag) - 0.055), box(x, y - 0.5, z - NZ, 0.05, 0.47, 0.03)), TAPE
    yield np.maximum(np.hypot(np.abs(x) - 5.25, z - NZ) - 0.09, np.abs(y - 0.58) - 0.58), POST
    yield SD.dist(x, y, z), STANDM
    # the chair of the umpire beside the net
    X, Z = x + 6.1, z - NZ
    c = np.min([stick(x, y, z, (-6.1 + a * 0.55, 0, NZ + b * 0.5), (-6.1 + a * 0.32, 2.0, NZ + b * 0.3), 0.05) for a in (-1, 1) for b in (-1, 1)] + [box(X, y - 2.0, Z, 0.42, 0.05, 0.36, 0.01), box(X + 0.40, y - 2.4, Z, 0.04, 0.42, 0.36, 0.01)] + [box(X - 0.5 + 0.04 * i, y - 0.4 * i - 0.3, Z, 0.05, 0.03, 0.40) for i in range(4)], 0)
    yield c, CHAIR
    # a racket lies in front, two balls beside it
    a, b = spin(x + 0.75, z - 3.35, 34)
    q = np.hypot(a / 0.42, (b + 0.75) / 0.56)
    yield np.minimum(np.maximum(np.abs(q - 1) * 0.44 - 0.045, np.abs(y - 0.07) - 0.04), np.minimum(np.min([stick(a, y, b, (s * 0.20, 0.07, -0.26), (0, 0.07, 0.10), 0.035) for s in (-1, 1)], 0), stick(a, y, b, (0, 0.07, 0.05), (0, 0.07, 1.0), 0.05, 0.062))), RACK
    yield np.maximum(np.maximum(q - 0.95, np.abs(y - 0.07) - 0.008), 0.012 - np.minimum(np.abs(np.modf(np.abs(a * 11 + 40))[0] - 0.5), np.abs(np.modf(np.abs(b * 11 + 40))[0] - 0.5)) / 11 * -1 if False else -9), STR
    yield np.min([ball(x - 0.75, y - 0.13, z - 3.1, 0.13), ball(x - 1.15, y - 0.13, z - 3.55, 0.13)], 0), TREE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#D0683C", "#2A2E3A", "#FFFFFF", "#2A5A4A", "#3E7A44", "#808080", "#E8E0D0", "#3A6AD0", "#F4F0E0", "#D8EC3A", "#FFFFFF")])[m].copy()
    c = m == CLAY
    if c.any():
        X, Z = x[c], z[c]
        q = mix(rgb("#C85C34"), rgb("#DC7A48"), rough(X * 1.6, Z * 1.6, 0.0, 4)) * (0.88 + 0.2 * chance(np.floor(X * 34), np.floor(Z * 34)))[:, None]
        sl = (np.abs(np.modf(np.abs(X * 0.35 + Z * 0.05 + 40 + 0.4 * rough(X, Z * 0.4)))[0] - 0.5) < 0.02) & (np.abs(Z) < 3)
        q = np.where(sl[:, None], q * 0.90, q)
        T = lambda v, w: np.abs(v) < w
        ln = T(np.abs(X) - 4.1, 0.05) & (Z < 2.5) & (Z > -11.7) | T(np.abs(X) - 5.0, 0.05) & (Z < 2.5) & (Z > -11.7) | T(Z - 2.5, 0.075) & (np.abs(X) < 5.05) | T(Z + 11.7, 0.09) & (np.abs(X) < 5.05) | T(Z + 1.0, 0.05) & (np.abs(X) < 4.1) | T(Z + 8.2, 0.06) & (np.abs(X) < 4.1) | T(X, 0.05) & (Z < -1.0) & (Z > -8.2) | T(X, 0.05) & (Z > 2.2) & (Z < 2.5)
        base[c] = np.where(ln[:, None], rgb("#FFF8F0") * (0.86 + 0.18 * rough(X * 9, Z * 9))[:, None], q)
    t = m == NETM
    hole = (np.abs(np.modf(np.abs(x * 6 + 60))[0] - 0.5) < 0.36) & (np.abs(np.modf(np.abs(y * 6 + 60))[0] - 0.5) < 0.36)
    base = np.where((t & hole)[:, None], rgb("#A85A3A") if DAY else rgb("#8A5050"), base)
    s = m == STANDM
    if s.any():
        base[s] = SD.color(x[s], y[s], z[s])
    k = m == STR
    a, b = spin(x + 0.75, z - 3.35, 34)
    hole = (np.abs(np.modf(np.abs(a * 9 + 40))[0] - 0.5) < 0.34) & (np.abs(np.modf(np.abs(b * 9 + 40))[0] - 0.5) < 0.34)
    base = np.where((k & hole)[:, None], rgb("#B85634"), base)
    r = m == RACK
    base = np.where((r & (b > 0.35))[:, None], np.where((np.modf(np.abs(b * 7 + 40))[0] < 0.25)[:, None], rgb("#8A5A3A"), rgb("#F0E0C8")), np.where((r & (np.modf(np.abs(np.arctan2(a, b + 0.75) * 1.6 + 40))[0] < 0.5))[:, None], rgb("#F0F4FF"), base))
    return dict(base=base, gloss=np.where(r | (m == POST), 0.4, 0.03))


def back(o, d):
    x, y, ok = far_away(d)
    a, b = ("#3E7A44", "#8AB85A") if DAY else ("#1E3050", "#34507A")
    t = 1.5 + 8 * (rough(x / 9 + 3, 2.0, 0.0, 4) - 0.36) * 2
    return layer([(far(mix(rgb(a), rgb(b), np.clip(rough(x * 0.9, y * 0.9, 0.0, 4) * 1.8 - 0.4, 0, 1))), ok & (y < t))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-15, -0.02, -24.5), (15, 4.2, 6.4))], SKY_, **LIGHT), back)
mask = cover > 0.5
BALLS = orb(9, tennis, 6, (1, 0.3, 0.2), warm=LIGHT["warm"], bright=1.2)
sheet = Sheet([(pic, mask), *BALLS], 89)
kit.OWN.update(sheet.ink.values())
C = shot.cell
if DAY:
    clo, cm = puffs(300, 84, 7, "#FFFFFF", "#E8F2FA", "#B8D0E8", many=3)
    cs = Sheet([(clo, cm)], 14)
    kit.OWN.update(cs.ink.values())
    layers = [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), C * 1.5, 0.08, shot.at, (0, -298))]
else:
    layers = [*stars(60, 12, 0.36)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
# one exchange takes 4 seconds: to us, back; the rally goes to and fro over the width in 12
E = 4
def leg(a, b, up, cut):
    """From a to b with one bounce at `cut` of the way."""
    def f(t):
        x, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t
        if t < cut:
            k = t / cut
            return x, a[1] * (1 - k) + 0.12 * k + up * 4 * k * (1 - k), z
        k = (t - cut) / (1 - cut)
        return x, 0.12 * (1 - k) + b[1] * k + up * 0.55 * 4 * k * (1 - k), z
    return f
SH = [((-1.8, 1.0, 3.0), (2.6, 1.0, -12.5)), ((2.6, 1.0, -12.5), (1.9, 1.0, 3.0)), ((1.9, 1.0, 3.0), (-2.4, 1.0, -12.5)), ((-2.4, 1.0, -12.5), (0.3, 1.0, 3.0)), ((0.3, 1.0, 3.0), (-0.6, 1.0, -12.5)), ((-0.6, 1.0, -12.5), (-1.8, 1.0, 3.0))]
legs = [leg(a, b, 1.75, 0.80 if b[2] < 0 else 0.84) for a, b in SH]
def rally(t):
    k = min(5, int(t * 6))
    return legs[k](t * 6 - k)
go = fly(shot, 12, rally, 144)
layers += [dict(pixels(["..xxxxxx..", "xxxxxxxxxx", "..xxxxxx.."], {"x": "#7A3420" if DAY else "#3A2444"}, C, 0.45, shot.at, (0, 0), alpha=0.55, moves=[*fly(shot, 12, lambda t: (rally(t)[0] + 0.15, 0.0, rally(t)[2]), 72)]))]
layers += turning(sheet, BALLS, C * 0.78, 0.5, shot.at, (0, 0), 0.5, go)
kit.OWN.update(["#7A3420", "#3A2444", "#F0A070", "#B07890"])
for i in range(6):                                               # dust where it comes down
    cut = 0.80 if SH[i][1][2] < 0 else 0.84
    t = (i + cut) / 6
    a, b = shot.spot(*[v if j != 1 else 0.05 for j, v in enumerate(legs[i](cut))])
    k = 13 / (13 - legs[i](cut)[2])
    layers.append(pixels(["..xx..xx..", ".xxxxxxxx.", "xxxxxxxxxx"], {"x": "#F0A070" if DAY else "#B07890"}, round(C * 0.8, 3), 0.44, shot.at, (round(a, 1), round(b, 1)), moves=[move("scale", 12, (0, 0.3 * k), (t, 0.3 * k), (min(t + 0.05, 0.998), 1.5 * k), (1, 1.5 * k)), move("alpha", 12, (0, 0), (t - 0.001, 0), (t + 0.004, 0.8), (min(t + 0.05, 0.998), 0), (1, 0))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"] if DAY else ["#121A50", "#28306E", "#54488E", "#8A6AA8"], [0, 0.32, 0.50, 0.62], L, still=1.3)
