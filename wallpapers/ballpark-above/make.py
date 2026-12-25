"""Writes live.json: A ballpark from very high up in the evening light: a long fly ball rises toward us, turns, and falls behind the fence. Run it after changing anything here, then tools/build.py."""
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
LIGHT = dict(sun=(-0.52, 0.50, 0.62), warm="#FFF0D0" if DAY else "#A8B0F0", bright=1.10 if DAY else 0.62, cool="#90B0E0" if DAY else "#5058B0", dim=0.62)
SKY_ = fade([(0, "#A8C8E8"), (1, "#A8C8E8")])
L = 24

shot = Shot((0.5, 0.70), (0, 0, 60), 0, 13.5, 330, 145, wide=440)
HY = -5.6                                                        # home
FIELD, CROWD, WALLM, ROOFM, POLEM, LAMPM, MAN, CAP, TREE = range(9)
R_ = 11.2
MEN = [(0, HY + 4.1), (2.3, HY + 5.6), (-2.2, HY + 5.8), (4.1, HY + 4.7), (-4.0, HY + 4.6), (0.3, HY + 9.4), (5.4, HY + 8.2), (-5.3, HY + 8.0), (-0.45, HY + 0.1), (0.0, HY - 0.75), (0.1, HY - 1.35)]


def edge(x, y):
    """Below 0 on the field."""
    X, Y = x, y - HY
    r = np.hypot(X, Y)
    return np.maximum(r - R_, -(Y - np.abs(X)) * 0.7071 - 1.7) * 1.0


def parts(x, y, z):
    e = edge(x, y)
    yield z, FIELD
    yield np.maximum(np.abs(e - 0.08) - 0.08, z - 0.42) * 0.9, WALLM
    top = np.where(y > HY + 7.6, 2.6, 4.6)
    yield np.maximum(np.maximum(0.45 - e, e - top), (z - 0.40 - 0.42 * (e - 0.45)) * 0.9) * 0.9, CROWD
    yield np.maximum(np.maximum(3.7 - e, e - 5.1), np.maximum(np.abs(z - 2.9) - 0.06, y - HY - 7.0)) * 0.9, ROOFM
    p = l = None
    for a in (20, 62, 118, 160, 215, 325):
        t = math.radians(a)
        q = 12.6 if a < 200 else 6.4
        u, v = q * math.cos(t), HY + q * math.sin(t)
        d, b = stick(x, y, z, (u, v, 0), (u * 0.96, v, 3.4), 0.10, 0.08), box(x - u * 0.95, y - v, z - 3.5, 0.42, 0.18, 0.05)
        p, l = (d, b) if p is None else (np.minimum(p, d), np.minimum(l, b))
    yield p, POLEM
    yield l, LAMPM
    yield np.min([np.minimum(ball(x - a, y - b, z - 0.28, 0.17, 0.12, 0.26), stick(x, y, z, (a - 0.16, b, 0.36), (a + 0.16, b, 0.36), 0.05)) for a, b in MEN], 0), MAN
    yield np.min([ball(x - a, y - b, z - 0.60, 0.095) for a, b in MEN], 0), CAP
    c = np.floor(x / 1.5), np.floor(y / 1.5)
    u, v = x - (c[0] + 0.5 + 0.5 * (chance(*c) - 0.5)) * 1.5, y - (c[1] + 0.5 + 0.5 * (chance(c[0], c[1], 2.0) - 0.5)) * 1.5
    g = (chance(c[0], c[1], 3.0) < 0.62) & (e > 6.6)
    yield np.where(g, ball(u, v, z - 0.45, 0.60, 0.60, 0.55) + 0.12 * (rough(x * 4, y * 4, z * 4, 2) - 0.5), np.maximum(0.25, z - 1.0)) * 0.7, TREE


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#4E9A3E", "#4A5478", "#1E5A3A", "#E8ECF0", "#8A90A0", "#FFFFFF", "#F8F8F8", "#2A5AB0", "#3E7E3E")])[m].copy()
    emit = np.zeros_like(base)
    g = m == FIELD
    if g.any():
        X, Y = x[g], y[g] - HY
        e = edge(x[g], y[g])
        T = np.abs
        a = np.floor((X + Y) / 1.25 + 40) % 2
        b = np.floor((X - Y) / 1.25 + 40) % 2
        c = rgb("#4C9C40") * (0.88 + 0.16 * a + 0.12 * b)[:, None] * (0.88 + 0.2 * rough(X * 5, Y * 5, 0.0, 3))[:, None]
        D, E = (X + Y) * 0.7071, (Y - X) * 0.7071                 # along the lines to first and third
        dirt = rgb("#C07A48") * (0.86 + 0.24 * rough(X * 6, Y * 6, 0.0, 3))[:, None]
        inner = np.hypot(X, Y - 3.55) < 4.35
        inf = inner & (Y > T(X) - 0.55)
        green = (np.maximum(T(D - 1.95), T(E - 1.95)) < 1.52)
        c = np.where((inf & ~green)[:, None], dirt, c)
        c = np.where(((np.hypot(X, Y) < 0.95) | (np.hypot(X, Y - 2.75) < 0.42) | (e > -0.75))[:, None], dirt, c)
        ln = ((T(E) < 0.055) & (D > 0.3) | (T(D) < 0.055) & (E > 0.3)) & (np.hypot(X, Y) < R_)
        for u in (-0.34, 0.34):
            ln |= (T(T(X - u) - 0.17) < 0.03) & (T(Y) < 0.33) | (T(T(Y) - 0.33) < 0.03) & (T(X - u) < 0.19)
        bag = np.min([np.maximum(T(D - u), T(E - v)) for u, v in ((3.9, 0.08), (3.9, 3.9), (0.08, 3.9))], 0) < 0.13
        c = np.where((ln | bag | (np.maximum(T(X), T(Y)) < 0.09) | (T(X) < 0.14) & (T(Y - 2.75) < 0.04))[:, None], rgb("#FFFFFF"), c)
        out = e > 0
        lot = rgb("#7A8090") * (0.9 + 0.1 * rough(X * 3, Y * 3))[:, None]
        cx, cy = np.floor(X / 0.55), np.floor(Y / 0.95)
        cars = (T(np.modf(np.abs(X / 0.55 + 60))[0] - 0.5) < 0.32) & (T(np.modf(np.abs(Y / 0.95 + 60))[0] - 0.5) < 0.36) & (chance(cx, cy) < 0.7) & (cy % 3 != 0)
        lot = np.where(cars[:, None], np.stack([rgb(v) for v in SHIRTS])[(chance(cx, cy, 5.0) * 9.99).astype(int)], lot)
        c = np.where(out[:, None], np.where(((Y < 3) & (e < 6.4))[:, None], lot, rgb("#4A8A44") * (0.8 + 0.4 * rough(X * 2, Y * 2))[:, None]), c)
        base[g] = c
    s = m == CROWD
    if s.any():
        e = edge(x[s], y[s])
        a = np.arctan2(y[s] - HY, x[s])
        i, j = np.floor(np.where(y[s] - HY > np.abs(x[s]), a * 60, (x[s] + np.sign(x[s]) * (y[s] - HY)) * 4.2)), np.floor(e / 0.21)
        c = np.stack([rgb(v) for v in SHIRTS])[(chance(i, j, 2.0) * 9.99).astype(int)]
        c = np.where((chance(i, j) < 0.88)[:, None], c, rgb("#3A4468"))
        c = np.where((np.abs(i % 14) < 1)[:, None] | ((e > 2.4) & (e < 2.62))[:, None], rgb("#C8CCD8"), c)
        base[s] = np.where((n[s][:, 2] < 0.4)[:, None], rgb("#8A5A4A"), c)
    w = m == WALLM
    base = np.where((w & (z > 0.36))[:, None], rgb("#F8D040"), base)
    r = m == ROOFM
    base = np.where((r & (np.modf(np.abs((x + y) * 0.8 + 40))[0] < 0.5))[:, None], rgb("#C8D0DC"), base)
    k = m == MAN
    foe = k & (y < HY + 0.5) & (y > HY - 0.4)
    base = np.where(foe[:, None], rgb("#E0484A"), base)
    base = np.where(((m == CAP) & (y < HY + 0.5) & (y > HY - 0.4))[:, None], rgb("#E0484A"), base)
    t = m == TREE
    base = np.where(t[:, None], base * (0.66 + 0.62 * rough(x * 6, y * 6, z * 6, 2))[:, None], base)
    emit = np.where((m == LAMPM)[:, None], rgb("#FFFBE8") * (0.2 if DAY else 1.6), emit)
    return dict(base=base, emit=emit, gloss=np.where(m == LAMPM, 0.3, 0.03))


li = dict(LIGHT)
if DAY:
    li.update(sun=(-0.62, 0.42, 0.50), warm="#FFE4B4")
else:
    li["lamps"] = [((-5, HY + 9, 6.5), "#E8F0FF", 7.5), ((5, HY + 9, 6.5), "#E8F0FF", 7.5), ((0, HY + 1, 6.5), "#E8F0FF", 7.0)]
pic, cover, _ = shot.take(Scene(parts, surface, [((-20, -13, -0.05), (20, 26, 3.8))], SKY_, **li))
mask = cover > 0.5
wall_ = plain_wall(pic, mask, 118, 182, "#2C5A38" if DAY else "#121E3C")
BALLS = orb(6.5, baseball, 6, (1, 0.4, 0.3), sun=(-0.6, 0.5, 0.6), warm=li["warm"] if DAY else "#FFFFFF", bright=1.2)
sheet = Sheet([(pic, mask)], 86, (wall_,))
bs = Sheet(BALLS, 24)
kit.OWN.update(bs.ink.values())
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
E = 8
way = lambda t: (0.0 + 2.6 * t, HY + 0.1 + 12.6 * t, 0.4 + 4 * 34 * t * (1 - t))
go = fly(shot, E, way, 40, 0.12, 0.72)
vis = move("alpha", E, (0, 0), (0.12, 0), (0.135, 1), (0.70, 1), (0.72, 0), (1, 0))
kit.OWN.add("#143018")
layers.append(pixels([".xx.", "xxxx", "xxxx", ".xx."], {"x": "#143018"}, C, 0.4, shot.at, (0, 0), alpha=0.6, moves=[*fly(shot, E, lambda t: (way(t)[0] + 0.10 * way(t)[2] * 0.6, way(t)[1] - 0.06 * way(t)[2], 0.0), 40, 0.12, 0.72), vis]))
layers += turning(bs, BALLS, C * 0.64, 0.7, shot.at, (0, 0), 0.5, [*go, vis])
layers += flashes(shot.at, C, [shot.spot(12.4 * math.cos(a), HY + 12.4 * math.sin(a), 0.8) for a in (0.95, 1.15, 1.4, 1.62, 1.9, 2.15)], every=8)
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
write(__file__, fit([*layers, shot.under(low)]), [wall_, wall_], [0, 1], L, still=2.6)
