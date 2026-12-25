"""Writes live.json: Badminton: a white shuttle drifts down on its feathers, the racket answers, and up it goes again. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.80), (0, 3.2, 13), 0, 44, 236, 92)
FLOOR, WALL, NETM, TAPE, POST, WINM, BEAM = range(7)
NZ = -4.2


def parts(x, y, z):
    yield y, FLOOR
    yield z + 11.0, WALL
    yield np.maximum(np.maximum(np.abs(z - NZ) - 0.02, np.abs(x) - 4.6), np.abs(y - 1.95) - 0.62), NETM
    yield np.maximum(np.maximum(np.abs(z - NZ) - 0.035, np.abs(x) - 4.6), np.abs(y - 2.60) - 0.07), TAPE
    yield np.maximum(np.hypot(np.abs(x) - 4.65, z - NZ) - 0.08, np.abs(y - 1.34) - 1.34), POST
    yield box(np.abs(np.abs(x) - 3.4) - 1.7, y - 6.0, z + 10.95, 1.35, 1.25, 0.06), WINM
    yield np.maximum(np.abs(np.abs(x) - 6.8) - 0.16, np.abs(z + 10.8) - 0.16), BEAM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#2E8A5A", "#E8DCC8", "#6A5A4A", "#FFFFFF", "#4A5068", "#A8D8F0", "#B87A4A")])[m].copy()
    emit = np.zeros_like(base)
    f = m == FLOOR
    if f.any():
        X, Z = x[f], z[f]
        T = np.abs
        c = np.where(((T(X) < 4.4) & (Z > -11))[:, None], rgb("#2E8A5A"), rgb("#C8854A") * planks(Z, X, 0.35, 3.4)[:, None]) * (0.92 + 0.12 * rough(X * 3, Z * 3))[:, None]
        ln = (T(T(X) - 4.3) < 0.06) & (Z > -10.5) | (T(T(X) - 3.75) < 0.055) | (T(Z + 1.7) < 0.075) & (T(X) < 4.3) | (T(X) < 0.05) & (Z > -1.7) | (T(Z + 6.6) < 0.09) & (T(X) < 4.3) | (T(Z + 10.4) < 0.1) & (T(X) < 4.3) | (T(Z - 3.6) < 0.06) & (T(X) < 4.3)
        base[f] = np.where(ln[:, None], rgb("#FFFFFF"), c)
    q = m == NETM
    hole = (np.abs(np.modf(np.abs(x * 5 + 60))[0] - 0.5) < 0.34) & (np.abs(np.modf(np.abs(y * 5 + 60))[0] - 0.5) < 0.34)
    see = np.where((y > 1.95)[:, None], rgb("#C8B8A0"), rgb("#B88A5A"))
    base = np.where((q & hole)[:, None], see, base)
    w = m == WALL
    base = np.where((w & (not DAY))[:, None], base * V(0.34, 0.32, 0.46), base)
    base = np.where((w & (y < 3.6))[:, None], rgb("#C89A6A") * planks(x, y, 0.6, 6.0)[:, None], base)
    g = m == WINM
    fr = (np.abs(np.modf(np.abs(x * 0.74 + 40.02))[0] - 0.5) > 0.45) | (np.abs(y - 6.0) < 0.05) | (np.abs(np.abs(y - 6.0) - 1.2) < 0.06)
    see = mix(rgb("#F0F8FC"), rgb("#8AC8F0"), np.clip((y - 4.8) / 2.4, 0, 1)) if DAY else mix(rgb("#4A4488"), rgb("#1A2060"), np.clip((y - 4.8) / 2.4, 0, 1))
    emit = np.where((g & ~fr)[:, None], see * 0.8, emit)
    base = np.where(g[:, None], np.where(fr[:, None], rgb("#FFFFFF"), 0), base)
    base = np.where((m == BEAM)[:, None], base * grain(p[:, [1, 0, 2]], 0.5)[:, None], base)
    return dict(base=base, emit=emit, gloss=np.where(f, 0.16, 0.03))


li = dict(LIGHT)
if not DAY:
    li.update(bright=0.42, lamps=[((-3, 6.4, -5.0), "#FFE8C0", 4.6), ((3, 6.4, -5.0), "#FFE8C0", 4.6), ((0, 5.6, 2.6), "#FFE0B0", 3.4)])
pic, cover, _ = shot.take(Scene(parts, surface, [((-8.5, -0.02, -11.1), (8.5, 8.4, 5.6))], SKY_, **li))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 4, 44)


def racket():
    def q(x, y, z):
        q_ = np.hypot(x / 0.62, y / 0.76)
        yield np.maximum(np.abs(q_ - 1) * 0.62 - 0.038, np.abs(z) - 0.035), 0
        yield np.maximum(q_ - 0.96, np.abs(z) - 0.006) * 0.7, 1
        yield np.minimum(stick(x, y, z, (0, -0.76, 0), (0, -2.0, 0), 0.032), stick(x, y, z, (-0.10, -0.74, 0), (0.10, -0.74, 0), 0.04)), 0
        yield stick(x, y, z, (0, -2.0, 0), (0, -2.85, 0), 0.072, 0.085), 2
    def f(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ("#E8485A", "#F4F8FF", "#2A3A6A")])[m].copy()
        hole = (np.abs(np.modf(np.abs(x * 9 + 40))[0] - 0.5) < 0.32) & (np.abs(np.modf(np.abs(y * 9 + 40))[0] - 0.5) < 0.32)
        base = np.where(((m == 0) & (np.modf(np.abs(np.arctan2(y, x) * 1.27 + 20))[0] < 0.35) & (y > -0.76))[:, None], rgb("#FFFFFF"), base)
        base = np.where(((m == 2) & (np.modf(np.abs(y * 7 + 40))[0] < 0.25))[:, None], rgb("#4A5A9A"), base)
        base = np.where(((m == 1) & hole)[:, None], rgb("#FF00FF"), base)
        return dict(base=base, gloss=np.where(m == 0, 0.4, 0.05))
    return Scene(q, f, [((-0.7, -3.0, -0.1), (0.7, 0.85, 0.1))], SKY_, sun=(0, 0.3, 1), warm="#FFFFFF", bright=1.0, cool="#A8B0D0", dim=0.8)


rs = Shot(shot.at, (0, 0, 14), 0, 56, 54, 176, wide=92)
mood, kit.MOOD = kit.MOOD, ""                                     # the gaps between the strings are found by their color
RP, rc, _ = rs.take(racket(), None, 4)
kit.MOOD = mood
gap = (RP[..., 0] > RP[..., 1] * 1.25) & (RP[..., 2] > RP[..., 1] * 1.25) & (RP[..., 0] > 0.42) & (np.abs(RP[..., 0] - RP[..., 2]) < 0.22)      # between the strings one sees through
rm = (rc > 0.5) & ~gap
if not DAY:
    RP = RP * np.array([0.80, 0.78, 0.92])


def shuttle():
    """Cork below, feathers above."""
    def q(x, y, z):
        r = np.hypot(x, z)
        a = np.arctan2(z, x)
        cone = np.maximum(np.abs(r - np.interp(y, [0.16, 0.30, 1.05], [0.13, 0.17, 0.44]) - 0.018 * np.cos(a * 16)) - 0.022, np.maximum(0.20 - y, y - 1.02 - 0.05 * np.cos(a * 16)))
        yield cone * 0.7, 0
        yield np.maximum(np.minimum(ball(x, y - 0.06, z, 0.165, 0.17, 0.165), np.maximum(r - 0.165, np.abs(y - 0.13) - 0.075)), -9), 1
    def f(p, n, m):
        x, y, z = p.T
        a = np.arctan2(z, x)
        base = np.stack([rgb("#FFFFFF"), rgb("#F8ECD4")])[m].copy()
        sl = (m == 0) & (np.abs(np.modf(np.abs(a * 16 / 6.28319 + 20.5))[0] - 0.5) > 0.40) & (y > 0.42)
        base = np.where(sl[:, None], rgb("#A8B4C8"), base)
        th = (m == 0) & (np.min([np.abs(y - v) for v in (0.42, 0.56)], 0) < 0.022)
        base = np.where(th[:, None], rgb("#E8485A"), base)
        base = np.where(((m == 1) & (np.abs(y - 0.17) < 0.03))[:, None], rgb("#2A8A5A"), base)
        return dict(base=base, gloss=np.full(len(x), 0.08))
    return Scene(q, f, [((-0.55, -0.15, -0.55), (0.55, 1.15, 0.55))], SKY_, **{**LIGHT, "bright": 1.0})


ss = Shot(shot.at, (0, 0.45, 14), 0.45, 40, 34, 34, wide=68)
SP, sc, _ = ss.take(shuttle(), None, 4)
sheet = Sheet([(pic, mask), (RP, rm), (SP, sc > 0.5), (SP, sc > 0.5)], 89, (wall_,))
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
E = 6
# up fast with a turn over at the top, down slowly from side to side
HITY, TOPY = -118, -316
def way(t):
    if t < 0.24:
        k = t / 0.24
        e = 1 - (1 - k) ** 2.2
        return 8 - 46 * k, HITY + (TOPY - HITY) * e
    k = (t - 0.24) / 0.76
    e = k ** 1.25
    return -38 + 46 * k + 26 * math.sin(6.28319 * 1.5 * k) * (1 - k) ** 0.4, TOPY + (HITY - TOPY) * e
P = [(i / 60, *way(i / 60)) for i in range(61)]
xs, ys = [(round(t, 4), round(a, 2)) for t, a, _ in P], [(round(t, 4), round(b, 2)) for t, _, b in P]
turn = [(0, 90), (0.04, 178), (0.14, 188), (0.26, 262), (0.33, 372), (0.40, 346), (0.50, 374), (0.62, 348), (0.76, 370), (0.9, 356), (0.965, 364), (1, 450)]
layers.append(lone(sheet.rows(RP, rm), sheet.ink, C, 0.45, shot.at, (6, -96), rs.hold, moves=[move("y", E, (0, -18), (0.05, -26), (0.16, 0), (0.5, 4), (0.88, 10), (0.97, 2), (1, -18)), move("turn", E, (0, -14), (0.06, -22), (0.2, -8), (0.6, -4), (0.9, 2), (1, -14)), move("x", E, 0, -4, 3, 0)]))
layers.append(lone(sheet.rows(SP, sc > 0.5), sheet.ink, C, 0.55, shot.at, (0, 0), ss.hold, moves=[move("x", E, *xs, ease="line"), move("y", E, *ys, ease="line"), move("turn", E, *turn)]))
kit.OWN.add("#FFF8E0")
layers.append(dict(pixels(["x..x..x", ".x...x.", "...x...", "xx...xx", "...x...", ".x...x.", "x..x..x"], {"x": "#FFF8E0"}, C, 0.6, shot.at, (8, HITY + 14), moves=[move("scale", E, (0, 0.8), (0.05, 2.0), (0.3, 0.8), (1, 0.8)), move("alpha", E, (0, 0.9), (0.05, 0), (0.985, 0), (1, 0.9))]), _glow="fire"))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=2.4)
