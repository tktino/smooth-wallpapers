"""Writes live.json: Tiny follows a goldfish round its bowl, Socks looks over the edge of the table and taps the glass. Run it after changing anything here, then tools/build.py."""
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
TABLE, WALL, GLASS, WATER, PEBBLE, WEED, CLOTH, FLOOR, SHADE, STAND, FRAME, CASTLE = range(12)
BX, BY, BZ, BR = 0.15, 0.80, 0.42, 0.80


def cast(s):
    x, y, c = s.get("eye", (0.030, -0.030, 0))
    tap = s.get("tap", 0)
    return [Cat(GRAY, (-1.62, 0, 0.05, 1.10), turn=s.get("tiny", (24, 11, 5)), gaze=(x, y, c), closed=s.get("shut", 0) == 1, swing=s.get("tail", 0)),
            Cat(BLACK, (1.78, 0.80, 0.62, 1.12), "peek", turn=s.get("socks", (-24, 6, -11)), gaze=s.get("look", (-0.030, 0.0)), closed=s.get("shut", 0) == 2, lid=0.12, paw=(-0.62 - 0.09 * tap, -0.06 + 0.10 * tap, 0.40) if s.get("arm") else None)]


def build(s):
    who = cast(s)

    def parts(x, y, z):
        for i, c in enumerate(who):
            d = c.dist(x, y, z)
            if i:                                                # it stands behind the table: we see what looks over the edge
                d = np.maximum(d, np.where(z < 1.42, 0.02 - y, -9))
            yield d, 80 + i
        if s.get("alone"):
            return
        yield np.minimum(box(x, y + 0.09, z - 0.30, 3.30, 0.09, 1.30, 0.04), box(x, y + 0.35, z - 0.25, 3.0, 0.18, 1.10, 0.02)), TABLE
        edge = 0.32 + 0.045 * np.abs(np.sin(x * 9))
        yield np.minimum(np.maximum(np.abs(y - 0.006) - 0.012, np.maximum(np.abs(x - 0.1) - 1.35, np.abs(z - 0.45) - 1.17)), np.maximum(np.maximum(np.abs(z - 1.62) - 0.014, np.abs(x - 0.1) - 1.35), np.maximum(y - 0.01, -edge - y))) * 0.7, CLOTH
        yield y + 1.70, FLOOR
        yield z + 1.70, WALL
        X, Y, Z = x - BX, y - BY, z - BZ
        r = np.sqrt(X * X + Y * Y + Z * Z)
        q = np.hypot(X, Z)
        yield np.minimum(np.hypot(q - 0.52, Y - 0.66) - 0.045, np.maximum(q - 0.46, np.abs(Y + 0.76) - 0.045)), GLASS
        yield np.maximum(np.maximum(r - BR, Y - 0.60), -0.74 - Y), WATER
        r = np.hypot(x + 0.62, z + 1.30)
        yield np.maximum(np.abs(np.hypot(x - 1.55, z + 1.15) - np.interp(y, [2.25, 2.95], [0.62, 0.36])) - 0.02, np.abs(y - 2.60) - 0.35) * 0.8, SHADE
        r = np.hypot(x - 1.55, z + 1.15)
        yield np.minimum(np.minimum(np.maximum(r - 0.035, np.abs(y - 1.2) - 1.2), turned(r, y, [(0, 0.30), (0.06, 0.32), (0.20, 0.12), (0.5, 0.17), (0.9, 0.07), (1.0, 0.05)])), 9), STAND
        yield np.minimum(box(x + 1.55, y - 3.15, z + 1.66, 0.62, 0.46, 0.05), box(x + 0.20, y - 3.30, z + 1.66, 0.40, 0.40, 0.05)), FRAME

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ["#9A5E36", "#3E6A7E", "#D8F0F4", "#4AA0C0", "#E8D8B0", "#4EAA5A", "#F6EEE0", "#7A4A30", "#FFE0A0", "#D8A048", "#C89A4A", "#B0A0B8"] + ["#808080"] * 80])[m].copy()
        emit = np.zeros_like(base)
        t = m == TABLE
        base = np.where(t[:, None], base * np.where((n[:, 1] > 0.6)[:, None], planks(z, x, 0.44, 4.0)[:, None] * 1.1, grain(p, 0.5)[:, None]), base)
        base = np.where((m == FLOOR)[:, None], base * planks(x, z, 0.5, 2.6)[:, None], base)
        w = m == WALL
        i, j = np.floor(x / 0.55 + 40), np.floor(y / 0.55 + 0.5 * (np.floor(x / 0.55 + 40) % 2) + 20)
        a, b = x / 0.55 + 40 - i - 0.5, y / 0.55 + 0.5 * (i % 2) + 20 - j - 0.5
        scale_ = np.abs(np.hypot(a, b + 0.25) - 0.52) < 0.028
        base = np.where(w[:, None], base * ((1.15 if NIGHT else 1.35) * np.where(scale_, 1.28, 1))[:, None], base)
        k = m == CLOTH
        X, Z = x - 0.1, np.where(z > 1.55, 1.62 - y, z)
        check = (np.modf(np.abs(X * 3.2 + 20))[0] < 0.5).astype(int) + (np.modf(np.abs(Z * 3.2 + 20))[0] < 0.5)
        c = np.stack([rgb(q) for q in ("#F8F0E0", "#E89A8A", "#D05A54")])[check] * (0.86 + 0.2 * chance(np.floor(x * 32), np.floor(z * 32), np.floor(y * 32)))[:, None]
        base = np.where(k[:, None], c, base)
        o = m == WATER                                           # what is in the bowl is painted on it, bent by the glass
        if o.any():
            u, v = (x[o] - BX) / BR, (y[o] - BY) / BR
            up = n[o][:, 1] > 0.9
            c = mix(rgb("#1E6A94" if NIGHT else "#5ABADC"), rgb("#6AC8DC" if NIGHT else "#C4F0F4"), np.clip(0.55 + 0.6 * v + 0.25 * u, 0, 1))
            c = c * (0.9 + 0.2 * rough(u * 3, v * 5))[:, None]
            for i in range(6):                                   # weeds
                a = -0.55 + 0.05 * i + 0.40 * (i > 2)
                line = np.abs(u - a - 0.05 * np.sin(v * 9 + i * 2)) < 0.035 + 0.025 * np.sin(v * 26 + i)
                c = np.where((line & (v < -0.05 + 0.42 * float(chance(i, 3.0))))[:, None], mix(rgb("#1E7A44"), rgb("#8AD85A"), np.clip(v + 0.8, 0, 1)), c)
            arch = (np.abs(u - 0.38) < 0.22) & (v < -0.12 + 0.08 * (np.modf(np.abs(u * 11 + 20))[0] < 0.5)) & ~((np.abs(u - 0.38) < 0.085) & (v < -0.36 + 0.10 * np.sqrt(np.clip(1 - ((u - 0.38) / 0.085) ** 2, 0, 1))))
            brick = np.where((np.modf(np.abs(v * 12 + 20))[0] < 0.14) | (np.modf(np.abs(u * 7 + 20 + 0.5 * (np.floor(np.abs(v * 12 + 20)) % 2)))[0] < 0.10), 0.72, 1)
            c = np.where(arch[:, None], rgb("#C8A8C0") * (brick * 0.8)[:, None], c)
            stone = v < -0.62 + 0.10 * rough(u * 4, 1.0) + 0.06 * u * u
            c = np.where(stone[:, None], np.stack([rgb(q) for q in ("#F0E0B8", "#E8A08A", "#8AC0D0", "#F8F4E8")])[(chance(np.floor(u * 15), np.floor(v * 15)) * 3.99).astype(int)] * 0.8, c)
            c = np.where(up[:, None], rgb("#B8ECF4") * (0.7 + 0.2 * np.sin(x[o] * 22))[:, None], c)
            e = np.hypot(u, v)
            c = np.where(((e > 0.93) & ~up)[:, None], c * 0.55 + rgb("#D8F4F8") * 0.35, c)
            shine = (np.abs(np.hypot(u + 0.02, v) - 0.80) < 0.035) & (np.abs(np.arctan2(v, u) - 2.45) < 0.32) | (np.hypot(u - 0.52, v - 0.42) < 0.045)
            c = np.where((shine & ~up)[:, None], rgb("#FFFFFF"), c)
            emit[o] = c * (0.85 if NIGHT else 1.0)
        f = m == FRAME
        for cx, cy, a_, b_, i in ((-1.55, 3.15, 0.62, 0.46, 0), (-0.20, 3.30, 0.40, 0.40, 1)):
            on = f & (np.abs(x - cx) < a_) & (np.abs(y - cy) < b_)
            inner = on & (np.abs(x - cx) < a_ - 0.075) & (np.abs(y - cy) < b_ - 0.075)
            u, v = x - cx, y - cy
            if i == 0:                                           # a boat on the sea
                c = np.where((v < -0.08 + 0.02 * np.sin(u * 30))[:, None], rgb("#3A7AA0"), rgb("#F6D8B0"))
                c = np.where(((v < 0.02) & (v > -0.12) & (np.abs(u) < 0.20 + 0.6 * v))[:, None], rgb("#B84A3A"), c)
                c = np.where(((v > 0.04) & (v < 0.32) & (u > 0.01) & (u < 0.20 - 0.6 * (v - 0.04)))[:, None], rgb("#FFFFFF"), c)
                c = np.where(((v > 0.04) & (v < 0.26) & (u < -0.01) & (u > -0.15 + 0.6 * (v - 0.04)))[:, None], rgb("#F8E8D8"), c)
            else:                                                # an anchor
                c = np.where(((np.abs(u) < 0.022) & (np.abs(v) < 0.20) | (np.abs(np.hypot(u, v - 0.22) - 0.045) < 0.018) | (np.abs(np.hypot(u, v + 0.02) - 0.17) < 0.024) & (v < -0.06) | (np.abs(v - 0.11) < 0.02) & (np.abs(u) < 0.10))[:, None], rgb("#2E4A6E"), rgb("#F4ECDC"))
            base = np.where(inner[:, None], c, base)
        s_ = m == SHADE
        emit = np.where(s_[:, None], rgb("#FFE0A0") * (0.95 + 0.25 * np.exp(-((y - 2.55) / 0.25) ** 2) - 0.12 * (np.modf(np.abs(np.arctan2(z + 1.15, x - 1.55) * 5))[0] < 0.12))[:, None], emit)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, thin=(m >= 80) * 0.15, gloss=((m == GLASS) | (m == STAND)) * 0.9 + t * 0.2 + (m == FRAME) * 0.3, metal=(m == STAND) * 0.5)
    return Scene(parts, surface, [((-8.2, -1.72, -1.75), (8.2, 7.2, 1.70)), ((-8.2, -1.72, 1.65), (8.2, -1.55, 6.5))], fade([(0, "#3A5A70"), (1, "#22344E")]), sun=(-0.40, 0.60, 0.68), warm="#A8BCF0", bright=0.58, cool="#4E70A8", dim=0.62, lamps=[((1.5, 2.5, -0.4), "#FFC070", 2.8), ((-0.4, 4.2, 3.2), "#FFC890", 3.4), ((BX, 0.9, 1.5), "#8AE0F0", 0.8)], airy=(SHADE, GLASS))


stage, sheet, layers, PLAIN_ = home(shot, build, cast, keep=("#FFE0A0", "#F6C878"))
lx, ly = shot.spot(1.55, 2.5, -1.15)
layers += halo(shot.at, [(round(lx, 1), round(ly, 1), 92)], "#FFC870", 0.30, (0.85, 1, 0.85), 6, depth=0.41, levels=4)
# the fish goes round: to the right in front, back to the left behind the weeds. Eyes follow
cx, cy = shot.spot(BX, BY - 0.02, BZ + BR)
C = shot.cell * 1.1
INK = {"o": "#F2701E", "y": "#FFB43A", "w": "#FFF0D0", "k": "#181018", "d": "#C84A14"}
FISH = [["....dd.....", "...oooo....", "d.oyooooo..", "doyyyookoo.", "ddoyyyooow.", "d.wwyyyyw..", "...wwww....", "....dd....."],
        ["....dd.....", "...oooo....", "..oyooooo..", "ddyyyookoo.", ".doyyyooow.", "ddwwyyyyw..", "...wwww....", "...dd......"]]
back = [[r[::-1] for r in q] for q in FISH]
R = 27
x_, y_ = [move("x", 8, (0, -R), (0.5, R), (1, R)), move("x", 8, (0, R), (0.5, R), (1, -R))], [move("y", 8, (0, -7), (0.25, 7), (0.5, -7), (1, -7)), move("y", 8, (0, 7), (0.5, 7), (0.75, -6), (1, 7))]     # the two ways meet at the turns
layers += frames(FISH, INK, C, 0.4, 0.42, shot.at, (round(cx, 1), round(cy + 8, 1)), moves=[x_[0], y_[0], move("alpha", 8, (0, 0), (0.025, 1), (0.475, 0), (1, 0), ease="step")])
layers += frames(back, INK, C * 0.86, 0.4, 0.42, shot.at, (round(cx, 1), round(cy - 6, 1)), moves=[x_[1], y_[1], move("scale", 8, (0, 1.16), (0.5, 1.16), (0.75, 1), (1, 1.16)), move("alpha", 8, (0, 0), (0.525, 1), (0.975, 0), (1, 0), ease="step")])
FACE = ["..dd..", ".oooo.", "oyooyo", "kooook", "oowwoo", ".wwww.", "..ww..", "..dd.."]                  # head-on, while it turns
for side, seen in ((-R, ((0, 1), (0.025, 0), (0.975, 1), (1, 1))), (R, ((0, 0), (0.475, 1), (0.525, 0), (1, 0)))):
    layers.append(pixels(FACE, INK, C, 0.42, shot.at, (round(cx + side, 1), round(cy + 1, 1)), moves=[move("alpha", 8, *seen, ease="step")]))
layers += rise(shot.at, (round(cx - 24, 1), round(cy + 34, 1)), C * 0.85, 4, 14, 62, ["#E8FBFF"], 4, 0.43, 5, shape=(".x.", "x.x", ".x."), size=(0.7, 1.0), most=0.8)
layers += stage.act(sheet, 8, dict(eye=(0.036, -0.022, 0), look=(0.0, -0.012)), (0, 0), (0.30, 1), (0.70, 0), (1, 0), least=0.10)
layers += stage.act(sheet, 24, dict(arm=1), (0, 0), (0.20, 1), (0.40, 0), (1, 0), least=0.10)
layers += stage.act(sheet, 24, dict(arm=1, tap=1), (0, 0), (0.235, 1), (0.255, 0), (0.275, 1), (0.295, 0), (0.34, 1), (0.36, 0), (1, 0), over=dict(arm=1))
layers += stage.act(sheet, 12, dict(shut=1), (0, 0), (0.10, 1), (0.12, 0), (0.72, 1), (0.74, 0), (1, 0))
layers += stage.act(sheet, 12, dict(shut=2), (0, 0), (0.05, 1), (0.07, 0), (0.90, 1), (0.92, 0), (1, 0))
layers += stage.act(sheet, 4, dict(tail=1), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
write(__file__, layers + [shot.under("#2E1C18" if NIGHT else "#7A4E34")], [PLAIN_, PLAIN_], [0, 1], L, still=1.0)
