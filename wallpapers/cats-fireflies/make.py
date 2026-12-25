"""Writes live.json: Socks and Tiny in a garden at dusk; Socks reaches for fireflies, one has landed on the nose of Tiny. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *
NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.79), (0, 2.6, 13), 0, 40, 250, 100)
GRASS, BLADE, STEM, PETAL, HEART, FENCE, BUSH, STONE, SHROOM, CAP, LAMP, LIGHT = range(12)
r_ = np.random.RandomState(4)
BLADES = [(float(a), float(b), 0.20 + 0.34 * float(c), 0.24 * float(d) - 0.12) for a, b, c, d in zip(r_.rand(90) * 11 - 5.5, r_.rand(90) * 3.6 - 0.9, r_.rand(90), r_.rand(90))]
BLADES = [b for b in BLADES if not (abs(b[0] + 1.05) < 0.75 and b[1] > -0.4 and b[1] < 1.2) and not (abs(b[0] - 1.2) < 0.85 and b[1] > -0.4 and b[1] < 1.2)]
FLOWERS = [(-2.45, 0.35, 0.95, 0), (-2.15, 0.85, 0.62, 1), (2.50, 0.75, 0.85, 1), (2.25, 1.25, 0.52, 2), (0.10, 1.35, 0.42, 0), (0.42, 0.05, 0.78, 2), (-0.28, -0.10, 1.02, 1), (-3.4, 0.4, 0.8, 2), (3.5, 0.5, 0.9, 0), (-1.75, 1.75, 0.40, 2), (4.4, 0.9, 0.7, 1), (-4.5, 0.8, 0.9, 0)]


def cast(s):
    up = s.get("bat", 0)
    return [Cat(GRAY, (-1.05, 0, 0.22, 1.12), turn=(0, 3, s.get("tilt", 5)), gaze=(0, -0.022, 0.036), closed=s.get("shut", 0) == 1, swing=s.get("tail", 0)),
            Cat(BLACK, (1.20, 0, 0.15, 1.14), turn=(-6, -14 - 8 * up, -9), gaze=(-0.012, 0.030), closed=s.get("shut", 0) == 2, paw=(-0.52 + 0.10 * up, 1.42 + 0.42 * up, 0.52), swing=s.get("tail2", 0))]


def build(s):
    who = cast(s)

    def parts(x, y, z):
        for i, c in enumerate(who):
            yield c.dist(x, y, z), 80 + i
        if s.get("alone"):
            return
        yield (y - 0.05 * np.sin(x * 1.3) * np.sin(z * 1.1 + 1) - 0.05 * (rough(x * 7, z * 7, 0.0, 2) - 0.5)) * 0.8, GRASS
        d = np.full(np.shape(x), 9.0, F)
        low = np.where(y < 0.75)
        if len(low[0]):
            X, Y, Z = x[low], y[low], z[low]
            e = np.full(len(X), 0.5, F)
            for a, b, h, l in BLADES:
                k = np.clip(Y / h, 0, 1)
                q = np.sqrt((X - a - l * k * k) ** 2 + (Z - b) ** 2 + np.maximum(Y - h, 0) ** 2) - 0.034 * (1 - k * 0.8)
                e = np.minimum(e, q)
            d[low] = e
        yield np.where(y < 0.75, d, np.maximum(y - 0.70, 0.05)) * 0.7, BLADE
        a_, b_, c_ = None, None, None
        for i, (a, b, h, _) in enumerate(FLOWERS):
            e = stick(x, y, z, (a, 0, b), (a + 0.06, h, b), 0.022, 0.018)
            for k in (0.35, 0.6):
                e = np.minimum(e, ball(x - a - 0.10 * (1 if k < 0.5 else -1), y - h * k, z - b, 0.12, 0.035, 0.06))
            X, Y, Z = x - a - 0.06, y - h, z - b - 0.03
            g = np.arctan2(Y, X)
            f = np.maximum(np.hypot(X, Y) - 0.13 - 0.045 * np.cos(g * 6), np.abs(Z) - 0.025) * 0.7
            c = ball(X, Y, Z - 0.03, 0.055, 0.055, 0.035)
            a_, b_, c_ = (e, f, c) if a_ is None else (np.minimum(a_, e), np.minimum(b_, f), np.minimum(c_, c))
        yield a_, STEM
        yield b_, PETAL
        yield c_, HEART
        i = np.floor(x / 0.52 + 40)                              # the fence
        u = (x / 0.52 + 40 - i - 0.5) * 0.52
        h = 1.55 + 0.10 * chance(i, 2.0)
        slat = np.maximum(np.maximum(np.abs(u) - 0.19, np.abs(z + 1.35) - 0.035), np.maximum(y - h - 0.16 + np.abs(u) * 0.9, -y))
        yield np.minimum(slat, np.minimum(box(x, y - 0.45, z + 1.42, 9, 0.06, 0.04), box(x, y - 1.20, z + 1.42, 9, 0.06, 0.04))) * 0.85, FENCE
        b = np.min([ball(x - a, y - k, z + 2.1, r, r * 0.9, 0.7) for a, k, r in ((-3.4, 1.4, 1.2), (-1.9, 1.5, 0.75), (2.0, 1.4, 0.8), (3.3, 1.7, 1.3), (0.2, 1.3, 0.6), (5.2, 1.5, 1.2), (-5.4, 1.6, 1.3))], 0)
        b = np.minimum(b, box(x, y - 0.35, z + 2.1, 9, 0.62, 0.35))
        yield (b + 0.40 * (rough(x * 4.5, y * 4.5, z * 4.5, 3) - 0.5)) * 0.55, BUSH
        for a, b, k in ((-0.02, 1.95, 1.0), (0.24, 2.10, 0.7), (-0.24, 2.12, 0.55)):    # mushrooms
            r = np.hypot(x - a, z - b)
            yield tube(r, y - 0.13 * k, 0.055 * k, 0.14 * k, 0.01), SHROOM
            yield np.maximum(ball(x - a, y - 0.25 * k, z - b, 0.19 * k, 0.15 * k, 0.19 * k), 0.24 * k - y), CAP

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ["#3E7A44", "#5AA050", "#4E8E48", "#F6A8C8", "#FFD75A", "#B89A86", "#2E6A4A", "#A8A0A8", "#F4ECDC", "#D8483C", "#303040", "#FFE08A"] + ["#808080"] * 80])[m].copy()
        emit = np.zeros_like(base)
        g = m == GRASS
        q = np.clip(0.6 * rough(x * 7, z * 9, 0.0, 3) + 0.45 * chance(np.floor(x * 24), np.floor(z * 16)), 0, 1)
        base = np.where(g[:, None], mix(rgb("#28603C"), rgb("#7AB858"), q), base)
        b = m == BLADE
        base = np.where(b[:, None], mix(rgb("#2E6E42"), rgb("#A0D468"), np.clip(y * 2.0, 0, 1)), base)
        i = np.floor(x / 0.52 + 40)
        base = np.where((m == FENCE)[:, None], base * ((0.75 + 0.3 * chance(i, 1.0)) * (0.7 + 0.55 * rough(x * 14 + i * 3, y * 1.6, i, 3)))[:, None], base)
        base = np.where((m == BUSH)[:, None], mix(rgb("#164432"), rgb("#4E9A5A"), np.clip(rough(x * 8, y * 8, z * 8, 3) * 1.7 - 0.35, 0, 1)), base)
        f = m == PETAL
        if f.any():
            near_ = np.argmin(np.stack([(x[f] - a - 0.06) ** 2 + (y[f] - h) ** 2 for a, b_, h, _ in FLOWERS]), 0)
            base[f] = np.stack([rgb(c) for c in ("#F6A0C4", "#FFF4E8", "#A890F0")])[np.array([q[3] for q in FLOWERS])[near_]]
        dots = (m == CAP) & (chance(np.floor(x * 13), np.floor(y * 13), np.floor(z * 13)) < 0.20)
        base = np.where(dots[:, None], rgb("#FFF8EC"), base)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, thin=(m >= 80) * 0.15 + (b | f | (m == STEM)) * 0.5 + (m == BUSH) * 0.2, gloss=(m == CAP) * 0.4)
    tn = who[0].out((0, -0.10, 0.60))
    lamps = [((tn[0], tn[1], tn[2] + 0.15), "#E8FF8A", 0.55), ((0.35, 2.3, 1.1), "#E8FF8A", 0.8), ((-3.0, 1.2, 1.6), "#E8FF8A", 0.7), ((2.9, 0.9, 1.9), "#E8FF8A", 0.7), ((0.2, 3.4, 4.2), "#FFC8A0", 2.6)] if NIGHT else [((0.2, 3.4, 4.2), "#FFE8C0", 2.0)]
    return Scene(parts, surface, [((-8.2, -0.12, -3.0), (8.2, 3.2, 2.4)), ((-8.2, -0.12, 2.3), (8.2, 0.12, 6.5))], fade([(0, "#F0A080"), (0.35, "#6A5AA0"), (1, "#2A2A68")]), sun=(-0.42, 0.55, 0.72), warm="#C8B4F0", bright=0.72, cool="#5A64B0", dim=0.62, lamps=lamps, airy=(BLADE, STEM))


def sky(o, d):
    """Dusk with the first stars; plain at the top, where the time is."""
    t = np.clip(d[:, 1] / 0.42, 0, 1)
    if NIGHT:
        c = np.stack([np.interp(t, [0, 0.16, 0.42, 0.62, 1], [rgb(q)[k] for q in ("#F2A070", "#C87890", "#5A4E98", "#2E2E70", "#2E2E70")]) for k in range(3)], 1)
        a, e = np.arctan2(d[:, 0], -d[:, 2]) * 330, np.arctan2(d[:, 1], -d[:, 2]) * 330
        star = (chance(np.floor(a), np.floor(e), 3.0) < 0.004) & (t > 0.22) & (t < 0.56)
        c = np.where(star[:, None], rgb("#FFF4DC"), c)
    else:
        c = np.stack([np.interp(t, [0, 0.35, 0.62, 1], [rgb(q)[k] for q in ("#D8EEF0", "#8CC4E4", "#5290BC", "#5290BC")]) for k in range(3)], 1)
        cloud = np.clip(rough(d[:, 0] * 9 + 3, d[:, 1] * 26) * 5 - 2.6, 0, 1) * np.clip((0.56 - t) * 6, 0, 1)
        c = mix(c, rgb("#FFFFFF") * 0.9, cloud * 0.8)
        c = np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)            # picture() lights up what is far away
    return c.astype(F), np.ones(len(d), F)


pic, cover, _ = shot.take(build({}), back=lambda o, d: sky(o, d))
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 34)
stage = Stage(shot, build, cast, 210, 14, 288, 0.95, room=pic, back=sky)
sheet = Sheet([(pic, mask)] + stage.pics(), 91, (PLAIN_, "#E8FF8A"))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4) + stage.layers(sheet)
layers += stage.act(sheet, 6, dict(bat=1), (0, 0), (0.30, 1), (0.38, 0), (0.46, 1), (0.54, 0), (1, 0), least=0.17)
layers += stage.act(sheet, 12, dict(shut=1), (0, 0), (0.25, 1), (0.27, 0), (0.82, 1), (0.84, 0), (1, 0))
layers += stage.act(sheet, 12, dict(shut=2), (0, 0), (0.60, 1), (0.62, 0), (1, 0))
layers += stage.act(sheet, 4, dict(tail=1), (0, 0), (0.25, 1), (0.5, 0), (1, 0))
layers += stage.act(sheet, 4, dict(tail2=1), (0, 0), (0.5, 1), (0.75, 0), (1, 0))
C = shot.cell
nose = shot.spot(*cast({})[0].out((0.0, -0.085, 0.50)))
if NIGHT:
    FLYING = dict(_glow="star")
    layers += halo(shot.at, [(round(nose[0], 1), round(nose[1], 1), 17)], "#E8FF8A", 0.55, (0.35, 1, 0.35), 4, depth=0.46, cell=2.0, levels=3)
    layers.append(pixels([".xx.", "xwwx", "xwwx", ".xx."], {"x": "#C8E84A", "w": "#FFFFD0"}, C, 0.47, shot.at, (round(nose[0], 1), round(nose[1] - 1, 1)), moves=[move("alpha", 4, 0.55, 1, 0.55)], **FLYING))
    for i in range(13):
        a, b, c = (float(chance(i, k)) for k in (11.0, 12.0, 13.0))
        x0, y0 = (-165 + 330 * ((i * 0.618) % 1), -205 - 95 * b) if i < 10 else ((-168, 2, 166)[i - 10], -48 - 30 * b)
        every = (12, 8, 24)[i % 3]
        way = [move("x", every, -10 - 12 * a, 12 + 8 * c, -10 - 12 * a, phase=a), move("y", (8, 12, 6)[i % 3], 7, -9, 7, phase=b)]
        lit = move("alpha", (4, 6, 3)[i % 3], (0, 0.1), (0.3, 1), (0.6, 0.35), (1, 0.1), phase=c)
        layers.append(pixels([".o.", "oxo", ".o."], {"x": "#FFFFC0", "o": "#B8DC4A"}, C * (0.8 + 0.5 * a), 0.5, shot.at, (round(x0, 1), round(y0, 1)), moves=way + [lit], **FLYING))
else:                                                            # by day a butterfly sits there, and others fly
    WINGS = [["oo.oo", "oxkxo", ".oko.", "oo.oo"], [".o.o.", ".xkx.", ".oko.", ".o.o."]]
    layers += frames(WINGS, {"o": "#F2922E", "x": "#FFD06A", "k": "#2A1C18"}, C, 1.5, 0.47, shot.at, (round(nose[0], 1), round(nose[1] - 2, 1)))
    for i, col in enumerate(("#FFFFFF", "#8AB8F0", "#FFD84A", "#F29AB8")):
        a = i * 0.27
        way = along(24, lambda t: (-120 + 80 * i + 34 * math.cos(6.28319 * (t + a)), -120 - 22 * i % 70 + 24 * math.sin(6.28319 * 2 * (t + a))), 32, turn=False)
        layers += frames([["o.o", "oko", "o.o"], [".o.", ".k.", ".o."]], {"o": col, "k": "#3A2A28"}, C, 0.4, 0.5, shot.at, (0, 0), moves=way)
write(__file__, layers + [shot.under("#1E3A30" if NIGHT else "#4E8A4A")], [PLAIN_, PLAIN_], [0, 1], L, still=1.0)
