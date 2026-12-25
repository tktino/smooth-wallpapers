"""Writes live.json: Socks in a laundry basket with a striped sock as a hat, Tiny guards the last pair, the machine turns. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *
NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.79), (0, 3.0, 13), 0, 40, 205, 100)
FLOOR, WALL, BASKET, CLOTH, MACHINE, RING, GLASS, KNOB, LINE, PEG, SHEET_, SOAP = range(12)
BX, BZ = -0.95, 0.35
SOCKS = [(-2.35, 0, 0.10, "#E8503C", "#FFF4E4", 24), (0.62, 0, 1.42, "#4A8AC8", "#FFD75A", -62), (2.52, 0, 1.45, "#5AA86A", "#FFF4E4", 58), (-2.55, 0, 1.40, "#E8A03C", "#7A3E6A", -80)]    # on the floor
HUNG = [(-2.55, "#E8708A", "#FFF4E4"), (-2.05, "#4AA0A8", "#F6D070"), (-1.45, "#7A5AB0", "#F2C24A"), (-0.95, "#E8803C", "#FFF4E4"), (-0.40, "#4E9A54", "#F6E4B8")]


def shape(u, v, w, flat=0.055):
    """A sock: the leg goes up, the toes point to +u."""
    leg = box(u, v - 0.26, w, 0.115, 0.27, flat, 0.05)
    return melt(leg, ball(u - 0.12, v - 0.02, w, 0.24, 0.125, flat + 0.02), 0.06)


def cast(s):
    return [Cat(GRAY, (1.52, 1.72, -0.62, 0.96), turn=s.get("tiny", (-22, 17, -7)), gaze=s.get("see", (-0.028, -0.028)), closed=s.get("shut", 0) == 1, swing=s.get("tail", 0), way=[(0.35, 0.12, -0.20), (0.72, 0.10, 0.20), (0.70, 0.04, 0.82), (0.66, -0.52, 0.92)]),
            Cat(BLACK, (BX, 1.66 + 0.03 * s.get("bob", 0), 0.52, 1.12), "peek", turn=s.get("socks", (8, 2, 8)), closed=s.get("shut", 0) == 2, gaze=s.get("look", (0, 0)), lid=s.get("lid", 0.30))]


def build(s):
    who = cast(s)
    sk = who[1]

    def on_head(x, y, z):                                        # the sock it wears
        u, v, w = sk.skull(*sk.body(x, y, z))
        u, v = spin(u + 0.02, v - 0.32, -14)
        cuff = np.maximum(np.abs(np.hypot(u, (w - 0.02) * 1.1) - 0.235 + 0.10 * np.clip(v, 0, 1)) - 0.045, np.abs(v - 0.05) - 0.10)
        t = np.maximum(np.hypot(u, (w - 0.02) * 1.1) - 0.225 + 0.10 * v, np.abs(v - 0.27) - 0.25)
        foot = stick(u, v, w, (0.0, 0.47, 0.02), (0.40, 0.40, 0.10), 0.17, 0.125)
        return np.minimum(cuff, melt(t, foot, 0.08)) * sk.k * sk.at[3] * 0.8

    def parts(x, y, z):
        for i, c in enumerate(who):
            d = c.dist(x, y, z)
            if i:
                d = np.maximum(d, np.where(y < 1.0, np.maximum(0.6 - y, np.where(z < BZ + 0.80, np.hypot((x - BX) / 1.12, z - BZ) - 0.92, -9)), -9) * 0.8)
            yield d, 80 + i
        yield on_head(x, y, z), 79
        if s.get("alone"):
            return
        yield y, FLOOR
        yield z + 1.75, WALL
        r = np.hypot((x - BX) / 1.22, z - BZ)                    # wicker
        a = np.arctan2(z - BZ, (x - BX) / 1.22)
        weave = 0.022 * np.sin(a * 32) * np.sign(np.sin(y * 31))
        rad = np.interp(y, [0, 1.05], [0.72, 0.98])
        wall_ = np.maximum(np.abs(r - rad - weave) - 0.045, np.abs(y - 0.53) - 0.53)
        rim = np.hypot(r - 1.0, y - 1.07 - 0.012 * np.sin(a * 40)) - 0.075
        yield np.minimum(wall_, rim) * 0.62, BASKET
        heap = ball((x - BX) / 1.22, y - 0.86, z - BZ, 0.86, 0.32, 0.80) + 0.16 * (rough(x * 3.2, y * 3.2, z * 3.2, 2) - 0.5)
        over = box(x - BX + 0.80, y - 0.86, z - BZ - 0.72, 0.22, 0.30, 0.30, 0.10) + 0.05 * np.sin(x * 16)
        yield np.minimum(heap, over) * 0.6, CLOTH
        for i, (sx, _, sz, *_c, turn) in enumerate(SOCKS):       # flat on the floor
            u, v = spin(x - sx, -(z - sz), turn)
            yield shape(u, v, y - 0.05) * 0.8, 30 + i
        X, Y, Z = x - 1.52, y - 0.86, z + 0.62                   # the machine
        yield np.maximum(box(X, Y, Z, 1.02, 0.86, 0.72, 0.05), 0.57 - np.maximum(np.hypot(X, Y + 0.16), 0.40 - Z)), MACHINE
        yield np.hypot(np.hypot(X, Y + 0.16) - 0.61, Z - 0.73) - 0.080, RING
        yield np.maximum(np.hypot(X, Y + 0.16) - 0.59, np.abs(Z - 0.52) - 0.03), GLASS
        yield np.minimum(np.maximum(np.hypot(X + 0.74, Y - 0.64) - 0.10, np.abs(Z - 0.75) - 0.06), np.maximum(np.maximum(np.hypot(np.abs(X - 0.62) - 0.14, Y - 0.64) - 0.055, np.abs(Z - 0.74) - 0.03), -9)), KNOB
        yield box(X + 0.80, Y - 1.13, Z + 0.25, 0.20, 0.27, 0.14, 0.03), SOAP
        sag = 3.42 + 0.05 * (x + 1.4) ** 2 * 0.35                 # the line
        yield np.maximum(np.hypot(y - sag, z + 1.20) - 0.018, x - 0.4) * 0.8, LINE
        for i, (hx, *_c) in enumerate(HUNG):
            h = 3.42 + 0.05 * (hx + 1.4) ** 2 * 0.35
            u, v = spin(x - hx, y - h, (3.5 if i % 2 else -3.5) * s.get("wind", 0))
            yield shape(u, v + 0.54, z + 1.20, 0.035) * 0.8, 40 + i
            yield box(u, v + 0.01, z + 1.20, 0.028, 0.085, 0.06, 0.01), PEG

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ["#D8D0C0", "#7AAAB4", "#C8925A", "#F0E8DC", "#ECE8E4", "#B8BCC4", "#2A3A5A", "#5A6A7A", "#F0E8D8", "#D8A868", "#FFFFFF", "#3A7AC8"] + ["#808080"] * 100])[m].copy()
        emit = np.zeros_like(base)
        i, j = np.floor(x / 0.55 + 40), np.floor(z / 0.55 + 40)
        a, b = np.abs(x / 0.55 + 40 - i - 0.5), np.abs(z / 0.55 + 40 - j - 0.5)
        c = np.where(((i + j) % 2 > 0)[:, None], rgb("#4E7A8A"), rgb("#E4DCCA")) * np.where(np.maximum(a, b) > 0.47, 0.6, 1)[:, None] * (0.86 + 0.2 * rough(x * 5, z * 5))[:, None]
        base = np.where((m == FLOOR)[:, None], c, base)
        w = m == WALL
        i, j = np.floor(x / 0.50 + 40), np.floor(y / 0.50 + 0.5 * (np.floor(x / 0.50 + 40) % 2) + 20)
        a, b = x / 0.50 + 40 - i - 0.5, y / 0.50 + 0.5 * (i % 2) + 20 - j - 0.5
        dot = np.hypot(a, b) < 0.085
        c = base * (1.0 if NIGHT else 1.12) * np.where(dot, 1.30, 1)[:, None]
        base = np.where(w[:, None], c, base)
        k = m == BASKET
        a = np.arctan2(z - BZ, (x - BX) / 1.22)
        base = np.where(k[:, None], base * (0.74 + 0.40 * (np.sin(a * 32) * np.sign(np.sin(y * 31)) > 0) + 0.2 * (rough(x * 9, y * 9, z * 9) - 0.5))[:, None], base)
        k = m == CLOTH
        fold = rough(x * 1.7, y * 1.3 + 5, z * 1.7, 1)
        c = np.where((fold < 0.42)[:, None], rgb("#F4ECE0"), np.where((fold < 0.56)[:, None], rgb("#8AB8D8"), rgb("#F0B8A8")))
        base = np.where(k[:, None], c * (0.9 + 0.2 * chance(np.floor(x * 30), np.floor(y * 30), np.floor(z * 30)))[:, None], base)
        for q, (sx, _, sz, c1, c2, turn) in enumerate(SOCKS):
            e = m == 30 + q
            u, v = spin(x - sx, -(z - sz), turn)
            c = np.where((np.modf(np.abs((v + 2) * 6.5))[0] < 0.42)[:, None], rgb(c2), rgb(c1))
            c = np.where(((v > 0.43) | (u > 0.23))[:, None], rgb(c2), c)
            base = np.where(e[:, None], c, base)
        for q, (hx, c1, c2) in enumerate(HUNG):
            e = m == 40 + q
            v = y - 3.42 + 0.54
            pat = (np.modf(np.abs((v + 2) * 6.5))[0] < 0.42) if q % 2 else (np.hypot(np.modf(np.abs((x - hx) * 8 + 20.5))[0] - 0.5, np.modf(np.abs(v * 8 + 20))[0] - 0.5) < 0.24)
            c = np.where((pat | (x - hx > 0.23) | (v > 0.43))[:, None], rgb(c2), rgb(c1))
            base = np.where(e[:, None], c * 0.9, base)
        e = m == 79                                              # red and white stripes, a white cuff and toe
        if e.any():
            u, v, w_ = sk.skull(*sk.body(x[e], y[e], z[e]))
            u, v = spin(u + 0.02, v - 0.32, -14)
            along_ = np.where(u > 0.12, 0.47 + u, v)
            c = np.where((np.modf(np.abs(along_ * 7.5 + 20))[0] < 0.5)[:, None], rgb("#FFF4E4"), rgb("#E0303E"))
            c = np.where((v < 0.15)[:, None], rgb("#FFF4E4") * (0.8 + 0.25 * (np.abs(np.modf(np.abs(u * 14 + 20))[0] - 0.5) < 0.3))[:, None], c)
            base[e] = np.where((u > 0.38)[:, None], rgb("#FFF4E4"), c)
        X, Y = x - 1.52, y - 0.86
        k = m == MACHINE
        panel = k & (np.abs(Y - 0.48) < 0.012) & (z > 0.0)
        drawer = k & (np.abs(X - 0.0) < 0.26) & (np.abs(Y - 0.65) < 0.095) & (z > 0.0)
        base = np.where(panel[:, None], rgb("#8A8E98"), np.where(drawer[:, None], rgb("#2A5A4A"), base))
        digits = drawer & (np.abs(X) < 0.16) & (np.abs(Y - 0.65) < 0.055) & (np.modf(np.abs(X * 12 + 20))[0] < 0.62)
        emit = np.where(digits[:, None], rgb("#8AF0B0"), emit)
        g = m == GLASS                                           # inside: water and what is being washed
        a, r = np.arctan2(Y + 0.16, X), np.hypot(X, Y + 0.16)
        t = a + s.get("spin", 0) * 6.28319 / 8 * 1.0 + 1.6 * r
        c = np.stack([rgb(q) for q in ("#E8503C", "#F0E8DC", "#3E8AC8", "#F2C24A")])[(np.floor((t / 6.28319 * 4) + 40).astype(int)) % 4]
        c = np.where((np.hypot(np.modf(np.abs(X * 6 + 20 + r))[0] - 0.5, np.modf(np.abs(Y * 6 + 20))[0] - 0.5) < 0.20)[:, None], rgb("#F4FBFF"), c)
        c = np.where((r < 0.12)[:, None], rgb("#8AA0B4"), c) * (0.55 if NIGHT else 0.8)
        c = np.where((np.abs((X + Y + 0.16) - 0.42) < 0.05)[:, None], c * 0.5 + rgb("#FFFFFF") * 0.5, c)
        emit = np.where(g[:, None], c, emit)
        k = m == SOAP
        base = np.where((k & (np.hypot(X + 0.80, Y - 1.13) < 0.13))[:, None], rgb("#FFF0A8"), base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, thin=(m >= 80) * 0.15 + ((m >= 40) & (m < 50)) * 0.3, gloss=((m == MACHINE) | (m == RING) | (m == KNOB)) * 0.6 + (m == FLOOR) * 0.25, metal=(m == RING) * 0.5)
    return Scene(parts, surface, [((-8.2, -0.02, -1.8), (8.2, 7.2, 1.95)), ((-8.2, -0.02, 1.9), (8.2, 0.12, 6.5))], fade([(0, "#6A7A90"), (1, "#3A4660")]), sun=(-0.45, 0.60, 0.66), warm="#B4C0F0", bright=0.60, cool="#6478B0", dim=0.62, lamps=[((-0.4, 4.4, 2.9), "#FFD0A0", 4.0), ((-3.6, 3.0, 2.0), "#FFB878", 1.8)], airy=(LINE,))


stage, sheet, layers, PLAIN_ = home(shot, build, cast)
for k in range(1, 4):                                            # the drum turns
    layers += stage.act(sheet, 1.5, dict(spin=k * 0.5), *(((0, 0), (k / 4, 1), ((k + 1) / 4, 0), (1, 0)) if k < 3 else ((0, 0), (0.75, 1), (1, 1))))
layers += stage.act(sheet, 12, dict(socks=(26, 6, 16), look=(0.03, -0.01), lid=0.1), (0, 0), (0.45, 1), (0.60, 0), (1, 0))
layers += stage.act(sheet, 12, dict(shut=2), (0, 0), (0.20, 1), (0.218, 0), (0.80, 1), (0.818, 0), (1, 0))
layers += stage.act(sheet, 12, dict(tiny=(4, 4, 5), see=(0, 0)), (0, 0), (0.42, 1), (0.68, 0), (1, 0))
layers += stage.act(sheet, 12, dict(shut=1), (0, 0), (0.10, 1), (0.12, 0), (0.90, 1), (0.92, 0), (1, 0))
layers += stage.act(sheet, 4, dict(tail=1), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
write(__file__, layers + [shot.under("#4A5A64" if NIGHT else "#A8B4B4")], [PLAIN_, PLAIN_], [0, 1], L, still=0.4)
