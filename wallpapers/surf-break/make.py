"""Writes live.json: One wave that never stops breaking: a surfer glides along its wall while the lip falls over and over. Run it after changing anything here, then tools/build.py."""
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
L = 24
SKY_ = fade([(0, "#8A5A98"), (1, "#141C50")]) if not DAY else fade([(0, "#FFE8C0"), (1, "#5AA0E0")])
LIGHT = dict(sun=(-0.42, 0.60, 0.68), warm="#A8B4F8" if not DAY else "#FFF0D8", bright=0.62 if not DAY else 1.12, cool="#4A58B0" if not DAY else "#80B0E0", dim=0.60)
def drift(seed=4, y=-300):
    clo, cm = puffs(300, 84, seed, "#FFFFFF", "#E8F2FA", "#B8D0E8", many=3)
    cs = Sheet([(clo, cm)], 14)
    kit.OWN.update(cs.ink.values())
    return [dict(q_, moves=[move("x", 24, -8, 8, -8)]) for q_ in cs.cut(cs.rows(clo, cm), 2.5, 0.08, shot.at, (0, y))]
def water(x, y, deep, light, near=24.0):
    """The color of the sea below the horizon, by the direction one looks."""
    t = np.clip(-y / near, 0, 1)
    c = mix(rgb(deep), rgb(light), t ** 0.7)
    w = rough(x * 0.35 / (0.2 + t), y * 2.6 / (0.1 + t), 0.0, 3)
    return np.where((w > 0.62)[:, None], c * 1.35 + 0.02, np.where((w < 0.36)[:, None], c * 0.80, c))

shot = Shot((0.5, 0.78), (0, 2.6, 13), 0, 42, 208, 98)
SEA, WAVE, FOAMM = range(3)
ZC = -4.0                                                        # where the wave stands


def top(x):
    """How high the wave is: on the left it is broken already, on the right it still grows."""
    return 0.9 + 3.0 * np.exp(-((x - 0.2) / 3.0) ** 2) - 0.35 * (x > 3) * (x - 3) * 0.2


def wall(x, y):
    """How far the front of the wave stands forward at each height: hollow in the middle, over at the top."""
    h = top(x)
    t = np.clip(y / h, 0, 1.2)
    curl = np.clip((1.6 - x) / 2.2, 0, 1)
    return ZC + 2.5 * (1 - t) ** 2.0 + 0.75 * curl * np.clip((t - 0.62) / 0.38, 0, 1.3) ** 1.8


def parts(x, y, z):
    s = 0.07 * np.sin(z * 2.2 + 0.8 * np.sin(x * 0.7)) + 0.10 * (rough(x * 0.7, z * 1.1, 0.0, 3) - 0.5)
    yield (y - s) * 0.7, SEA
    h = top(x)
    b = 0.05 * (rough(x * 0.9 + y * 0.9, y * 2.6, z, 3) - 0.5)
    yield np.maximum(np.maximum(z - wall(x, y) - b, ZC - 1.5 - z - 0.6 * (h - y)), y - h) * 0.42, WAVE
    # foam: the broken part on the left, and at its foot
    br = np.clip((-0.6 - x) / 1.6, 0, 1)
    lump = 0.55 * (rough(x * 1.6, y * 1.6, z * 1.6, 4) - 0.5)
    br = np.clip((0.4 - x) / 2.6, 0, 1)
    f1 = np.hypot((y - 0.25) / 1.0, (z - ZC - 2.4) / 1.4) - (-0.45 + 2.6 * br)
    lip_ = np.clip((2.4 - x) / 2.2, 0, 1)                       # the lip itself is foam, thicker where it falls
    f2 = np.hypot(y - h + 0.10 + 0.25 * lip_, z - wall(x, h) - 0.05) - 0.52 * lip_ + 0.10
    yield (np.minimum(f1, f2) + lump * (0.25 + 0.9 * np.clip(br + 0.5 * lip_, 0, 1))) * 0.50, FOAMM


def surface(p, n, m):
    x, y, z = p.T
    A = ("#1E6AA8", "#2A96B8", "#8AE0D0", "#F4FCFF") if DAY else ("#1A2A68", "#24488E", "#4A8AC0", "#C8D4FF")
    deep, mid, thin_, foam = [rgb(c) for c in A]
    base = np.zeros((len(x), 3), F)
    emit = np.zeros_like(base)
    s = m == SEA
    if s.any():
        X, Z = x[s], z[s]
        k = rough(X * 0.8, Z * 1.6, 0.0, 4)
        c = mix(deep, mid, np.clip(k * 1.8 - 0.4, 0, 1))
        v = np.abs(rough(X * 1.3 + 0.8 * np.sin(Z), Z * 2.0, 4.0, 3) - 0.5)      # a net of old foam
        near_ = np.clip((Z + 3.0) / 3.0, 0, 1) * np.clip((4.0 - Z) / 5.0, 0.25, 1)
        c = np.where((v < 0.028 * near_ * (1.4 + 0.5 * (X < 0)))[:, None], foam, c)
        base[s] = c
    w = m == WAVE
    if w.any():
        X, Y = x[w], y[w]
        h = top(X)
        t = np.clip(Y / h, 0, 1)
        q = X * 0.35 + t * 1.0
        k = rough(q * 7 - t * 3, t * 2.2 + X * 0.15, 1.0, 4)        # stripes that are pulled up the wall
        c = mix(mix(deep, mid, np.clip(t * 1.8, 0, 1)), thin_, np.clip((t - 0.45) * 1.6, 0, 1))
        c = c * (0.80 + 0.45 * k)[:, None]
        v = np.abs(rough(q * 6, t * 3 + X * 0.3, 7.0, 3) - 0.5)
        c = np.where((v < 0.022 + 0.018 * (t > 0.7))[:, None], foam, c)
        lip = t > 0.93 + 0.05 * rough(X * 5, Y * 5, 0.0, 2)
        c = np.where(lip[:, None], foam, c)
        base[w] = c
        emit[w] = c * (0.45 if DAY else 0.30) + thin_ * (np.clip((t - 0.35) * 1.2, 0, 1) * (0.26 if DAY else 0.20))[:, None]
    f = m == FOAMM
    base = np.where(f[:, None], foam * (0.80 + 0.28 * rough(x * 5, y * 5, z * 5, 3))[:, None], base)
    emit = np.where(f[:, None], foam * np.clip(1.35 + 1.1 * n[:, 1] - 0.4 * n[:, 0] + 1.1 * (rough(x * 3, y * 3, z * 3, 2) - 0.5), 0.75, 2.6)[:, None] * (1.0 if DAY else 0.42) * np.where((n[:, 1] < 0.0)[:, None], rgb("#A8D8F0"), 1.0), emit)
    return dict(base=base, emit=emit, gloss=np.where(f, 0.03, 0.40), thin=np.where(w, 0.3, 0.0))


def back(o, d):
    x, y, ok = far_away(d)
    c = water(x, y, "#2A78C0" if DAY else "#22306E", "#3AA0C8" if DAY else "#2E4E98")
    a, b = ("#6A94A8", "#9ABCC4") if DAY else ("#26305E", "#3A4680")
    t = 7 * np.exp(-((x - 17) / 10) ** 2) + 2 * (rough(x / 5, 2.0, 0.0, 3) - 0.5) - 0.6
    r = np.hypot(x + 9, y - (7.0 if DAY else 11))
    return layer([(far(rgb("#FFF4C0" if DAY else "#F4F0FF") * 2.6), ok & (r < (0 if DAY else 2.2))), (far(mix(rgb(a), rgb(b), rough(x * 0.6, y * 0.6, 0.0, 4))), ok & (y < t) & (y > -0.05)), (far(c), ok & (y <= 0))])


pic, cover, _ = shot.take(Scene(parts, surface, [((-9, -0.3, -9.5), (9, 4.6, 6.4))], SKY_, **LIGHT), back)
mask = cover > 0.5
# ---- the surfer: knees bent, arms out, on a yellow board; small fins under its tail
def surfer():
    S1 = "#C88A5E"
    J = [((-0.16, 0.98, 0), (0.06, 1.42, 0.02), 0.145, 0.165, 1),
         ((-0.20, 0.95, 0.05), (-0.42, 0.55, 0.14), 0.115, 0.085, 2), ((-0.42, 0.55, 0.14), (-0.46, 0.10, 0.04), 0.078, 0.055, 0),
         ((-0.12, 0.95, 0.05), (0.34, 0.68, 0.16), 0.115, 0.085, 2), ((0.34, 0.68, 0.16), (0.30, 0.10, 0.04), 0.078, 0.055, 0),
         ((-0.02, 1.42, 0.02), (-0.40, 1.52, 0.10), 0.062, 0.050, 0), ((-0.40, 1.52, 0.10), (-0.74, 1.62, 0.02), 0.048, 0.040, 0),
         ((0.14, 1.40, 0.04), (0.48, 1.24, 0.16), 0.062, 0.050, 0), ((0.48, 1.24, 0.16), (0.80, 1.34, 0.20), 0.048, 0.040, 0),
         ((-0.50, 0.07, 0.04), (-0.36, 0.07, 0.10), 0.05, 0.045, 0), ((0.26, 0.07, 0.04), (0.40, 0.07, 0.10), 0.05, 0.045, 0)]
    def q(x, y, z):
        d = {}
        for a, b, r0, r1, m in J:
            e = stick(x, y, z, a, b, r0, r1)
            d[m] = e if m not in d else melt(d[m], e, 0.04)
        d[0] = np.minimum(d[0], np.minimum(ball(x - 0.16, y - 1.72, z - 0.04, 0.115, 0.14, 0.115), stick(x, y, z, (0.08, 1.48, 0.02), (0.14, 1.64, 0.03), 0.06)))
        for m, e in d.items():
            yield e, m
        yield np.maximum(ball(x - 0.12, y - 1.77, z - 0.02, 0.145, 0.145, 0.14), -(0.55 * (0.20 - x) + (y - 1.72))), 3
        rock = 0.10 * np.clip((x - 0.3) / 0.9, 0, 1) ** 2
        yield np.maximum(np.abs(y - rock) - 0.035, (np.hypot(x / 1.22, z / 0.27) - 1) * 0.25) * 0.8, 4
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in (S1, "#F0584A", "#2A5AA8", "#3A2418", "#F8D040")])[m].copy()
        b = m == 4
        base = np.where((b & (np.abs(z) < 0.025))[:, None], rgb("#FFFFFF"), np.where((b & (np.abs(x - 0.72) < 0.06))[:, None], rgb("#F0584A"), base))
        s = (m == 1) & (np.abs(y - 1.18) < 0.05)
        base = np.where(s[:, None], rgb("#FFFFFF"), base)
        return dict(base=base, gloss=np.where(b, 0.35, 0.08))
    return Scene(q, f, [((-1.3, -0.12, -0.32), (1.3, 1.98, 0.36))], SKY_, **{**LIGHT, "bright": LIGHT["bright"] * 1.15})
ps = Shot(shot.at, (0.3, 1.8, 14), 0, 44, 94, 12, wide=126)
SP_, sc, _ = ps.take(surfer(), None, 4)
sheet = Sheet([(pic, mask)], 88)
toys = Sheet([(SP_, sc > 0.5)], 48)
kit.OWN.update([*sheet.ink.values(), *toys.ink.values()])
C = shot.cell
layers = [*stars(60, 12, 0.36)] if not DAY else drift(6, -300)
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.3)
fo, sh_ = ("#F4FCFF", "#B8E4EE") if DAY else ("#C8D4FF", "#7A8ED8")
kit.OWN.update([fo, sh_])
# water that is pulled up the wall: light stripes run from the foot to the lip, all the time
def on_wall(u, t):
    y = max(0.05, t * float(top(np.array([u], F))[0]))
    return shot.spot(u, y, float(wall(np.array([u], F), np.array([y], F))[0]) + 0.05)
for i in range(14):
    u0 = 0.0 + 4.4 * ((i * 0.618) % 1)
    P = [on_wall(u0 - 1.3 * t, 0.04 + 0.90 * t) for t in np.linspace(0, 1, 9)]
    a, b = P[0]
    layers.append(pixels(["..xxxx", ".xxxxx.", "xxxx..."], {"x": sh_}, C, 0.35, shot.at, (round(a, 1), round(b, 1)), alpha=0.9, moves=[move("x", 4, *[(k / 8, round(p[0] - a, 1)) for k, p in enumerate(P)], phase=i * 0.382 % 1, ease="line"), move("y", 4, *[(k / 8, round(p[1] - b, 1)) for k, p in enumerate(P)], phase=i * 0.382 % 1, ease="line"), move("alpha", 4, (0, 0), (0.2, 0.9), (0.8, 0.9), (1, 0), phase=i * 0.382 % 1)]))
# the lip falls: lumps of foam that drop from the edge in a bow, on the left close together
LUMP = [["..xxxx..", ".xxxxxxx", "xxxxxxxx", "xxxxxxx.", ".ssxxss.", "..ssss.."], [".xxx.", "xxxxx", "xxxxs", ".sss."], ["xx", "xs"]]
for i in range(20):
    u = 1.2 - 4.2 * ((i * 0.618) % 1)
    h = float(top(np.array([u], F))[0])
    z = float(wall(np.array([u], F), np.array([h], F))[0])
    ks = np.linspace(0, 1, 9)
    P = [shot.spot(u - 0.35 * k, h * (1 - k * k) + 0.25, z + 0.2 + 1.0 * k) for k in ks]
    a, b = P[0]
    e = (2, 3)[i % 2]
    layers.append(pixels(LUMP[i % 3], {"x": fo, "s": sh_}, C * (1.0 + 0.25 * (i % 2)), 0.40, shot.at, (round(a, 1), round(b, 1)), moves=[move("x", e, *[(k, round(p[0] - a, 1)) for k, p in zip(ks, P)], phase=i * 0.382 % 1, ease="line"), move("y", e, *[(k, round(p[1] - b, 1)) for k, p in zip(ks, P)], phase=i * 0.382 % 1, ease="line"), move("alpha", e, (0, 0), (0.10, 1), (0.85, 1), (1, 0), phase=i * 0.382 % 1), move("scale", e, 0.8, 1.5, phase=i * 0.382 % 1)]))
# spray over the crest
for i in range(8):
    u = -2.4 + 4.0 * ((i * i * 0.382 + 0.1) % 1)
    a, b = shot.spot(u, float(top(np.array([u], F))[0]) + 0.05, ZC + 0.8)
    layers.append(pixels(["x"] if i % 2 else ["x.", "xx"], {"x": fo}, C, 0.41, shot.at, (round(a, 1), round(b, 1)), moves=[move("x", 3, 0, 18, phase=i * 0.382 % 1), move("y", 3, 0, -26, 4, phase=i * 0.382 % 1), move("alpha", 3, (0, 0), (0.1, 1), (0.6, 0.8), (1, 0), phase=i * 0.382 % 1)]))
# the surfer rides up and down the wall a little, never gets away
a, b = on_wall(1.15, 0.36)
ride = [move("x", 12, 0, 20, 6, -16, 0), move("y", 6, 0, -13, 0, 9, 0)]
rows = toys.rows(SP_, sc > 0.5)
hold = ps.hold
kc = round(C * 0.80, 3)
layers.append(pixels(["x.x..xx.xxxx.xxxxxxxxxxxxxxx", ".xx.xxxxxxxxxxxxxxxxxxxxxxx.", "xx.xxxxxssxxxxssxxxxxxxx...."], {"x": fo, "s": sh_}, C, 0.44, shot.at, (round(a - 40, 1), round(b + 8, 1)), alpha=0.95, moves=[*ride, move("scale", 3, 1, 1.12, 1), move("turn", 3, -10, -6, -10)]))
layers.append(lone(rows, toys.ink, kc, 0.45, shot.at, (round(a, 1), round(b, 1)), hold, moves=[*ride, move("turn", 6, -8, -14, -8, -3, -8)]))
for i in range(6):
    layers.append(pixels(["xx", "x."] if i % 2 else ["x"], {"x": fo}, C, 0.46, shot.at, (round(a - 58, 1), round(b + 4, 1)), moves=[move("x", 2, 0, -34 - 7 * i, phase=i / 6), move("y", 2, 0, -24 - 5 * (i % 3), 10, phase=i / 6), move("alpha", 2, (0, 0), (0.1, 1), (0.7, 1), (1, 0), phase=i / 6)]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), ["#0E1440", "#1E2A68", "#4A4488", "#8A5A90"] if not DAY else ["#3A86D0", "#6AACE4", "#A8D2F0", "#D8ECF8"], [0, 0.32, 0.50, 0.62], L, still=5.0)
