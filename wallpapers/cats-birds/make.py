"""Writes live.json: Socks and Tiny from behind on a window sill, watching birds in a tree. Run it after changing anything here, then tools/build.py."""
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
SILL, WALL, FRAME, OUT, POT, LEAF, BLOOM, RADIATOR, FLOOR, CURTAIN = range(10)


def cast(s):
    t, u = s.get("t1", 0), s.get("t2", 0)
    a, b = s.get("heads", ((0, 0, 0), (0, 0, 0)))
    return [Cat(GRAY, (-0.92, 0.10, 0.10, 1.12), face=180, turn=a, way=[(0.0, 0.22, -0.52), (0.02, 0.02, -0.92), (0.03 + 0.06 * t, -0.48, -0.97), (0.05 + 0.30 * t, -0.98, -0.95), (0.10 + 0.62 * t, -1.30, -0.95)]),
            Cat(BLACK, (1.02, 0.10, 0.08, 1.12), face=180, turn=b, way=[(0.0, 0.22, -0.52), (-0.02, 0.02, -0.98), (-0.03 + 0.06 * u, -0.45, -1.05), (-0.06 + 0.26 * u, -0.90, -1.03), (-0.10 + 0.50 * u, -1.18, -1.0)])]


def build(s):
    who = cast(s)

    def parts(x, y, z):
        for i, c in enumerate(who):
            yield c.dist(x, y, z), 80 + i
        if s.get("alone"):
            return
        yield box(x, y - 0.02, z - 0.10, 3.0, 0.09, 0.92, 0.04), SILL
        win = np.maximum(np.abs(x) - 2.45, np.abs(y - 1.86) - 1.72)
        yield np.maximum(z + 0.55, -np.maximum(win, -1.05 - z)), WALL
        yield z + 1.0, OUT
        f = np.maximum(np.abs(win - 0.05) - 0.12, np.abs(z + 0.52) - 0.14)
        yield f, FRAME
        q = np.abs(x) - 2.78                                     # curtains, tied at the side
        yield np.maximum(np.maximum(np.abs(q) - 0.46 + 0.10 * np.sin(np.clip(y, -1, 4) * 1.1), np.abs(z + 0.22 - 0.07 * np.sin(np.abs(x) * 20)) - 0.05), np.maximum(y - 3.95, -1.5 - y)) * 0.5, CURTAIN
        rib = np.modf(np.abs(x / 0.40 + 20.5))[0] * 0.40 - 0.20    # the radiator, warm under the sill
        yield np.maximum(np.minimum(np.maximum(np.hypot(rib, z - 0.30) - 0.155, np.abs(y + 0.98) - 0.62), np.maximum(np.hypot(np.abs(y + 0.98) - 0.50, z - 0.30) - 0.09, -9)), np.abs(x) - 2.40) * 0.8, RADIATOR
        yield y + 1.78, FLOOR
        for a, b in ((-2.36, 0), (2.42, 1)):
            r = np.hypot(x - a, z - 0.22)
            yield turned(r, y - 0.11, [(0, 0.20), (0.34, 0.28), (0.36, 0.31), (0.44, 0.31)], False), POT
            d, w = None, None
            for i in range(9):
                g, k = i * 2.4 + b, 0.35 + 0.65 * float(chance(i, 5.0 + b))
                h = 0.95 + 0.50 * float(chance(i, 6.0 + b))
                X, Z = a + 0.34 * k * math.cos(g), 0.22 + 0.28 * k * math.sin(g)
                e = np.minimum(stick(x, y, z, (a, 0.5, 0.22), (X, h, Z), 0.022, 0.016), ball(x - (a + X) / 2 - 0.05 * math.cos(g), y - h * 0.80, z - Z, 0.13, 0.05, 0.10))
                d = e if d is None else np.minimum(d, e)
                e = ball(x - X, y - h, z - Z, 0.115, 0.095, 0.11)
                w = e if w is None else np.minimum(w, e)
            yield d * 0.8, LEAF
            yield w, BLOOM

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ["#F0E6D4", "#B87A6A", "#F6EEE0", "#FFFFFF", "#D88A5A", "#4E9A52", "#F2C24A", "#E8E0D4", "#8A5636", "#F0D8A8"] + ["#808080"] * 80])[m].copy()
        emit = np.zeros_like(base)
        w = m == WALL
        base = np.where(w[:, None], base * ((1.4 if NIGHT else 1.2) * (0.90 + 0.14 * (np.abs(np.modf(np.abs(x / 0.44 + 20))[0] - 0.5) < 0.06) + 0.12 * (rough(x * 6, y * 6) - 0.5)))[:, None], base)
        base = np.where((m == FLOOR)[:, None], base * planks(x, z, 0.5, 2.6)[:, None], base)
        k = m == CURTAIN
        dot = np.hypot(np.modf(np.abs(x * 4 + 20))[0] - 0.5, np.modf(np.abs(y * 4 + 20 + 0.5 * (np.floor(np.abs(x * 4 + 20)) % 2)))[0] - 0.5) < 0.19
        base = np.where((k & dot)[:, None], rgb("#D8705A"), base)
        o = m == OUT                                             # the garden behind the glass, painted: sky, hills, a tree
        if o.any():
            X, Y = x[o], y[o]
            h = (Y - 0.3) / 3.2
            if NIGHT:
                c = mix(rgb("#F0A878"), rgb("#4A4A98"), np.clip(h * 1.5 - 0.1, 0, 1))     # just after sunset
                c = mix(c, rgb("#F8C8A0"), np.clip(rough(X * 0.9, Y * 3.0) * 4 - 2.1, 0, 0.7))
                hills, leaf, bark = ("#5A5A90", "#3E4A78", "#2A3E54"), ("#1E3A48", "#4A7A5E"), "#2E2230"
            else:
                c = mix(rgb("#DDF2FA"), rgb("#58A8EA"), h)
                c = mix(c, rgb("#FFFFFF"), np.clip(rough(X * 1.0, Y * 2.4) * 5 - 2.4, 0, 0.92))
                hills, leaf, bark = ("#A0CCC8", "#7ABA84", "#56A052"), ("#2E7A3A", "#A8DC64"), "#6A4830"
            for i, q in enumerate(hills):
                top = 1.55 - 0.34 * i + 0.34 * rough(X * (0.8 + 0.5 * i) + 7 * i, float(i), 0.0, 2)
                c = np.where((Y < top)[:, None], rgb(q) * (0.84 + 0.30 * rough(X * 8, Y * 8, float(i)))[:, None], c)
            fence = (Y < 0.98) & (Y > 0.30) & ((np.abs(np.modf(np.abs(X * 3.2 + 20))[0] - 0.5) < 0.30) & (Y < 0.90 + 0.10 * (1 - 2 * np.abs(np.abs(np.modf(np.abs(X * 3.2 + 20))[0] - 0.5)))) | (np.abs(Y - 0.55) < 0.045) | (np.abs(Y - 0.80) < 0.045))
            c = np.where(fence[:, None], rgb("#8A86A8" if NIGHT else "#F6F2E6") * (0.85 + 0.2 * chance(np.floor(X * 20), np.floor(Y * 20)))[:, None], c)
            t = seg(X, Y, (2.05, 0.2), (1.78, 2.5), 0.19, 0.12) | seg(X, Y, (1.85, 2.05), (0.60, 2.36), 0.080, 0.055) | seg(X, Y, (0.62, 2.36), (-0.62, 2.30), 0.055, 0.022) | seg(X, Y, (0.10, 2.33), (-0.30, 2.62), 0.030, 0.014) | seg(X, Y, (1.80, 2.4), (2.4, 3.1), 0.08, 0.05) | seg(X, Y, (1.78, 2.4), (1.2, 3.2), 0.07, 0.04)
            c = np.where(t[:, None], rgb(bark) * (0.75 + 0.6 * rough(X * 14, Y * 4))[:, None], c)
            crown = np.minimum(np.hypot((X - 1.9) / 1.15, (Y - 3.15) / 0.62), np.hypot((X - 1.0) / 0.62, (Y - 3.25) / 0.40)) + 0.62 * (rough(X * 4.5, Y * 4.5) - 0.5)
            tuft = np.min([np.hypot((X - a) / 0.20, (Y - b) / 0.12) for a, b in ((-0.36, 2.68), (0.62, 2.56), (-0.66, 2.26), (1.25, 2.34))], 0) + 0.7 * (rough(X * 9, Y * 9) - 0.5)
            c = np.where(((crown < 1) | (tuft < 1))[:, None], mix(rgb(leaf[0]), rgb(leaf[1]), np.clip(rough(X * 9, Y * 9, 2.0) * 1.8 - 0.4 + 0.3 * (Y - 3.0), 0, 1)), c)
            emit[o] = c * (0.9 if NIGHT else 1.0)
        base = np.where((m == BLOOM)[:, None], np.where((chance(np.floor(x * 7), np.floor(y * 6)) < 0.5)[:, None], rgb("#F28AA0"), rgb("#F8CC58")), base)
        base = np.where((m == LEAF)[:, None], mix(rgb("#2E7A42"), rgb("#9AD86A"), rough(x * 8, y * 8, z * 8)), base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, thin=(m >= 80) * 0.30 + (m == LEAF) * 0.4 + k * 0.5, gloss=(m == RADIATOR) * 0.4 + (m == SILL) * 0.3 + (m == BLACK + 77) * 0.1)
    return Scene(parts, surface, [((-8.2, -1.80, -1.06), (8.2, 7.2, 1.35)), ((-8.2, -1.80, 1.3), (8.2, -1.60, 6.5))], fade([(0, "#7A6A80"), (1, "#4A4468")]), sun=(-0.40, 0.55, 0.72), warm="#D0C0E8", bright=0.80, cool="#7A78B8", dim=0.70, lamps=[((0, 2.6, -0.9), "#FFC8A0", 1.5), ((-2.4, 3.6, 3.4), "#FFC088", 3.0)], airy=(CURTAIN,))


# a robin hops along the branch, a blue tit flies past: behind the cats
C = shot.cell
INK = {"b": "#6A4A38", "r": "#F0703A", "w": "#FFF4E4", "k": "#1A1418", "y": "#F2B83A", "d": "#4A3228"}
ROBIN = [["..bbb..", ".bkbrb.", "ybbrrr.", ".brrrrb", ".bwrrbbd", "..wwwbbdd", "...k.k..."], ["..bbb..", ".bkbrb.", ".brrrr.", "ybrrrrb", ".bwrrbbdd", "..wwwbbd", "...k.k..."]]
bx, by = shot.spot(-0.24, 2.37, -1.0)
hop = [move("x", 12, (0, 0), (0.10, 0), (0.125, 13), (0.17, 13), (0.195, 26), (0.40, 26), (0.425, 13), (0.47, 13), (0.50, 0), (1, 0)), move("y", 12, (0, 0), (0.10, 0), (0.112, -7), (0.125, -3), (0.17, -3), (0.182, -10), (0.195, -7), (0.40, -7), (0.412, -10), (0.425, -3), (0.47, -3), (0.485, -6), (0.50, 0), (1, 0))]
birds = frames([[r.ljust(9, ".") for r in q] for q in ROBIN], INK, C, 1.5, 0.3, shot.at, (round(bx, 1), round(by, 1)), (0.5, 1), moves=hop)
TIT = {"b": "#3E7AC8", "y": "#F8DC5A", "w": "#FFFFFF", "k": "#1A2030"}
FLY = [["..bb.....", "...bbb...", "wkbbbbbbb", ".wyyyyy..", "..yyy...."], [".........", "wkbbbbbbb", ".wybbyy..", "..ybbb...", "....bb..."]]
x0, y0 = shot.spot(2.35, 2.85, -1.0)
x1, y1 = shot.spot(-2.35, 2.95, -1.0)
birds += frames(FLY, TIT, C, 0.25, 0.3, shot.at, (0, 0), moves=[move("x", 12, (0, round(x0, 1)), (0.50, round(x0, 1)), (0.80, round(x1, 1)), (1, round(x1, 1))), move("y", 12, (0, round(y0, 1)), (0.50, round(y0, 1)), (0.58, round(y0 - 22, 1)), (0.65, round(y1 + 8, 1)), (0.72, round(y1 - 12, 1)), (0.80, round(y1, 1)), (1, round(y0, 1))), move("alpha", 12, (0, 0), (0.505, 1), (0.795, 0), (1, 0), ease="step")])
stage, sheet, layers, PLAIN_ = home(shot, build, cast, between=birds)
RIGHT, LEFT = ((-24, 0, 6), (-26, 4, 4)), ((26, 4, -8), (22, 2, -6))      # both heads follow the birds
layers += stage.act(sheet, 12, dict(heads=RIGHT), (0, 0), (0.17, 1), (0.42, 0), (1, 0), least=0.10)
layers += stage.act(sheet, 12, dict(heads=LEFT), (0, 0), (0.55, 1), (0.88, 0), (1, 0), least=0.10)
for k, every in (("t1", 4), ("t2", 3)):
    layers += stage.act(sheet, every, {k: 1}, (0, 0), (0.25, 1), (0.5, 0), (1, 0), least=0.10)
    layers += stage.act(sheet, every, {k: -1}, (0, 0), (0.75, 1), (1, 1), least=0.10)
write(__file__, layers + [shot.under("#3A241C" if NIGHT else "#8A5A3C")], [PLAIN_, PLAIN_], [0, 1], L, still=1.0)
