"""Writes live.json: Fresh ice: the black puck slides over blue and red lines into the goal, the net shakes and the red lamp turns. Run it after changing anything here, then tools/build.py."""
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

shot = Shot((0.5, 0.78), (0, 3.4, 13), 0, 42, 226, 98)
ICE, POSTS, CROWD, BOARDS, GLASS, STICKM, TAPE, ROOFM, LAMPR, LAMPM = range(10)
ST = Stand(-13.6, 2.0, 7.0, 4.4, board="#2A3A6A")
GZ, GW, GH = -6.4, 1.35, 1.35


def parts(x, y, z):
    yield y, ICE
    yield np.min([stick(x, y, z, (s * GW, 0, GZ), (s * GW, GH, GZ), 0.07) for s in (-1, 1)] + [stick(x, y, z, (-GW, GH, GZ), (GW, GH, GZ), 0.07), np.maximum(np.abs(np.hypot(x / 1.0, (z - GZ) * 1.35) - GW) - 0.06, np.maximum(z - GZ, np.abs(y - 0.05) - 0.05))], 0), POSTS
    yield np.maximum(np.abs(z + 11.5) - 0.12, np.abs(y - 0.55) - 0.55), BOARDS
    yield np.maximum(np.abs(z + 11.5) - 0.05, np.maximum(np.abs(y - 1.65) - 0.55, 0.05 - np.abs(np.modf(np.abs(x / 2.4 + 40))[0] - 0.5) * 2.4 if False else -9)), GLASS
    yield ST.dist(x, y, z), CROWD
    # a stick rests on the ice
    a, b = spin(x + 0.55, z - 3.1, 26)
    s = np.minimum(box(a - 1.0, y - 0.09, b, 1.55, 0.045, 0.065, 0.015), box(a + 0.80, y - 0.13, b - 0.10 * np.clip(-(a + 0.55), 0, 1) - 0.02, 0.44, 0.125, 0.035, 0.015))
    yield s, STICKM
    yield np.maximum(np.hypot(x, z + 11.5) - 0.16, np.abs(y - 2.42) - 0.18), LAMPR


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#E8F4FC", "#E03040", "#808080", "#F8FAFC", "#B8D8E8", "#E8C080", "#2A2A34", "#4A5068", "#FF3040", "#FFFFFF")])[m].copy()
    emit = np.zeros_like(base)
    g = m == ICE
    if g.any():
        X, Z = x[g], z[g]
        T = np.abs
        c = rgb("#E4F2FC") * (0.93 + 0.10 * rough(X * 1.2, Z * 1.2, 0.0, 3))[:, None]
        sc = np.zeros(len(X), bool)
        for k in range(16):
            r0, cx, cz = 2.5 + 6 * float(chance(k, 1.0)), -7 + 14 * float(chance(k, 2.0)), -9 + 14 * float(chance(k, 3.0))
            a = np.arctan2(Z - cz, X - cx)
            sc |= (T(np.hypot(X - cx, Z - cz) - r0) < 0.012) & (T(np.modf(np.abs(a / 6.28319 + 1 + k * 0.37))[0] - 0.5) < 0.16)
        c = np.where(sc[:, None], rgb("#FFFFFF"), c)
        cre = (np.hypot(X, (Z - GZ) * 1.0) < 1.95) & (Z > GZ)
        c = np.where(cre[:, None], rgb("#8AC8F0"), c)
        red = (T(Z - GZ) < 0.06) | cre & (np.hypot(X, Z - GZ) > 1.88)
        for u in (-3.6, 3.6):
            r = np.hypot(X - u, Z + 2.8)
            red |= (T(r - 2.1) < 0.06) | (r < 0.24) | (T(T(X - u) - 0.45) < 0.04) & (T(T(Z + 2.8) - 0.55) < 0.35) & (T(Z + 2.8) > 0.2)
        blue = T(Z - 1.6) < 0.17
        c = np.where(red[:, None], rgb("#E04A5A"), np.where(blue[:, None], rgb("#3A6AD0"), c))
        base[g] = c
    c = m == CROWD
    if c.any():
        base[c] = ST.color(x[c], y[c], z[c], seed=5.0)
    q = m == GLASS
    if q.any():
        base[q] = ST.color(x[q] * 1.08, 2.0 + (y[q] - 1.1) * 0.9, z[q], seed=5.0) * 0.8 + 0.06
        edge = (np.abs(np.modf(np.abs(x[q] / 2.4 + 40))[0] - 0.5) > 0.485) | (y[q] > 2.15)
        base[q] = np.where(edge[:, None], rgb("#F0F6FA"), base[q])
    b = m == BOARDS
    pan = np.floor(x / 2.4 + 40.0).astype(int) % 3
    base = np.where((b & (y > 0.24) & (y < 0.92))[:, None], np.stack([rgb("#F8FAFC"), rgb("#2A9A9A"), rgb("#F8C040")])[pan], base)
    base = np.where((b & (y < 0.18))[:, None], rgb("#F8C040"), np.where((b & (y > 1.02))[:, None], rgb("#3A6AD0"), base))
    s = m == STICKM
    a, bb = spin(x + 0.55, z - 3.1, 26)
    base = np.where((s & ((a < -0.62) | (a > 2.1)) & (np.modf(np.abs(a * 11 + 40))[0] < 0.8))[:, None], rgb("#2A2A34"), np.where((s & (np.abs(a - 1.0) < 0.35))[:, None], rgb("#3A7AD0"), base))
    emit = np.where((m == LAMPR)[:, None], rgb("#FF3040") * 0.25, emit)
    return dict(base=base, emit=emit, gloss=np.where(g, 0.40, np.where((m == POSTS) | q, 0.35, 0.04)))


pic, cover, _ = shot.take(Scene(parts, surface, [((-14, -0.02, -21), (14, 7.2, -11.0)), ((-10, -0.02, -11.2), (10, 1.6, 6.2))], fade([(0, "#5A6AA8"), (1, "#1A2050")]) if not DAY else fade([(0, "#B8C8DC"), (1, "#6A88B0")]), **LIGHT))
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
C = shot.cell
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.3)
def net(k):
    x0, y0 = shot.spot(-GW, GH, GZ)
    x1, y1 = shot.spot(GW, 0, GZ)
    w, h = round((x1 - x0) / C) + 6, round((y1 - y0) / C) + 10
    g = [["."] * w for _ in range(h)]
    def dot(u, v):
        bulge = k * 0.7 * math.exp(-((u - 0.45) ** 2 + (v - 0.35) ** 2) / 0.25)
        bz = GZ - (0.95 - 0.35 * v / GH) * math.sqrt(max(0, 1 - (u / GW) ** 2)) - bulge
        a, b = shot.spot(u, v, bz)
        i, j = round((a - x0) / C + 3), round((b - y0) / C + 3)
        if 0 <= i < w and 0 <= j < h:
            g[j][i] = "x"
    for i in range(17):
        for j in range(90):
            dot(-GW + 2 * GW * i / 16, GH * j / 89)
    for j in range(9):
        for i in range(240):
            dot(-GW + 2 * GW * i / 239, GH * j / 8)
    return ["".join(r) for r in g], (x0 + (w / 2 - 3) * C, y0 + (h / 2 - 3) * C)
E, T0, T1 = 6, 0.20, 0.44
kit.OWN.update(["#9AA8C0", "#16161E", "#3A3A48", "#5A5A6C", "#FF4050", "#A8C0D8"])
rows, off = net(0)
layers.append(pixels(rows, {"x": "#9AA8C0"}, C, 0.31, shot.at, (round(off[0], 1), round(off[1], 1)), moves=[move("alpha", E, (0, 1), (T1, 0), (T1 + 0.03, 1), (T1 + 0.06, 0), (T1 + 0.08, 1), (1, 1), ease="step")]))
rows, off = net(1)
layers.append(pixels(rows, {"x": "#9AA8C0"}, C, 0.31, shot.at, (round(off[0], 1), round(off[1], 1)), moves=[move("alpha", E, (0, 0), (T1, 1), (T1 + 0.03, 0), (T1 + 0.06, 1), (T1 + 0.08, 0), (1, 0), ease="step")]))
way = lambda t: (-1.7 + 2.15 * t, 0.10, 2.6 + (GZ - 0.55 - 2.6) * t)
PUCK = ["......aaaaaaaaaa......", "...aaaaaaaaaaaaaaaa...", ".aaaaaaaaaaaaaaaaaaaa.", "aaaaaaaaaaaaaaaaaaaaaa", "baaaaaaaaaaaaaaaaaaaab", "bbbaaaaaaaaaaaaaaaabbb", "cbbbbbbaaaaaaaabbbbbbc", "ccccbbbbbbbbbbbbbbcccc", ".ccccccccccccccccccc..", "...cccccccccccccccc...", "......cccccccccc......"]
go = fly(shot, E, way, 12, T0, T1)
vis = move("alpha", E, (0, 0), (0.02, 0), (0.08, 1), (0.92, 1), (0.98, 0), (1, 0))
layers.append(pixels(["...xxxxxxxxxxxxxxxx...", "xxxxxxxxxxxxxxxxxxxxxx", "...xxxxxxxxxxxxxxxx..."], {"x": "#A8C0D8"}, C, 0.4, shot.at, (0, 8), alpha=0.8, moves=[*go, vis]))
layers.append(pixels(PUCK, {"a": "#3A3A48", "b": "#5A5A6C", "c": "#16161E"}, C, 0.41, shot.at, (0, 0), moves=[*go, vis]))
a, b = shot.spot(0, 2.45, -11.4)
layers += [{**q, "moves": [*q["moves"], move("alpha", E, (0, 0), (T1, 0), (T1 + 0.02, 1), (T1 + 0.08, 0.35), (T1 + 0.14, 1), (T1 + 0.20, 0.35), (T1 + 0.26, 1), (T1 + 0.34, 0), (1, 0))]} for q in halo(shot.at, [(round(a, 1), round(b, 1), 70)], "#FF4050", 0.55, every=6, levels=4, alpha=(1, 1))]
layers += flashes(shot.at, C, [shot.spot(-8 + 16 * ((i * 0.618) % 1), 2.8 + 3.2 * ((i * 0.382) % 1), -16) for i in range(10)])
FL = [["x"], ["xx", "xx"]]
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:][mask[-4:]], 0))
kit.OWN.add(low)
HALL = ["#10183E", "#1A2456", "#2A3670", "#3A4884"] if not DAY else ["#4A6A98", "#5E80AC", "#7A9AC0", "#98B4D0"]
kit.OWN.update(HALL)
write(__file__, fit([*layers, shot.under(low)]), HALL, [0, 0.32, 0.50, 0.62], L, still=2.0)
