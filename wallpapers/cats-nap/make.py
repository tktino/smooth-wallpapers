"""Writes live.json: Socks and Tiny asleep against each other on a sofa, breathing. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from cats import *
NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.79), (0, 3.2, 13), 0, 41, 205, 100)
SOFA, WALL, LEG, RUG_, FLOOR, KNIT, PILLOW, PICTURE, SHADE, POLE, BUTTON = range(11)


def cast(s):
    a, b = s.get("breath", (0, 0))
    return [Cat(GRAY, (-0.98, 0.30, 0.22, 1.12), "curl", turn=(10, 8, 12), head=(-0.52, 0.52, 0.52), mirror=True, breath=a, closed=not s.get("peek"), lid=0.45, gaze=(0, 0), swing=s.get("tail", 0)),
            Cat(BLACK, (1.02, 0.30, 0.30, 1.16), "curl", turn=(-8, 14, 26), head=(-0.62, 0.62, 0.42), breath=b, closed=True, swing=0)]


def build(s):
    who = cast(s)

    def parts(x, y, z):
        for i, c in enumerate(who):
            yield c.dist(x, y, z), 80 + i
        if s.get("alone"):
            return
        q = np.abs(x)
        seat = np.minimum(box(q - 1.27, y - 0.02, z - 0.35, 1.26, 0.27, 1.28, 0.14), box(x, y + 0.42, z - 0.25, 2.62, 0.26, 1.25, 0.06))
        tuft = 0.075 * np.exp(-((np.modf(np.abs(x / 0.84 + 20.5))[0] - 0.5) ** 2 * 55 + (np.modf(np.abs((y - 1.02) / 0.72 + 20.5))[0] - 0.5) ** 2 * 50))
        top = 2.05 + 0.18 * np.cos(x * 0.62)
        back = box(x, y - top / 2, z + 0.85, 2.60, top / 2, 0.42, 0.24) + tuft * (z > -0.9)
        arm = np.minimum(np.maximum(np.hypot(q - 2.80, y - 0.92) - 0.34, np.abs(z - 0.25) - 1.30), box(q - 2.80, y - 0.20, z - 0.25, 0.27, 0.72, 1.27, 0.05))
        yield np.minimum(seat, np.minimum(back, arm)) * 0.8, SOFA
        yield np.maximum(np.maximum(np.hypot(np.modf(np.abs(x / 0.84 + 20.5))[0] * 0.84 - 0.42, np.modf(np.abs((y - 1.02) / 0.72 + 20.5))[0] * 0.72 - 0.36) - 0.055, np.abs(z + 0.45) - 0.06), np.maximum(np.maximum(1.0 - y, y - 1.9), q - 2.4)) * 0.8, BUTTON
        yield box(q - 2.45, y + 0.86, z - 1.1, 0.10, 0.24, 0.10, 0.02), LEG
        yield y + 1.08, FLOOR
        yield np.maximum(np.hypot(x / 1.5, z - 1.4) - 2.2, np.abs(y + 1.06) - 0.03) * 0.7, RUG_
        yield z + 1.75, WALL
        # the blanket: over the seat, and down in front of it
        f = 0.030 * np.sin(x * 9 + 0.8 * np.sin(z * 3))
        over = np.maximum(np.abs(y - 0.315 - f * 0.4) - 0.035, np.maximum(np.abs(x + 0.02) - 2.05, np.abs(z - 0.62) - 1.08))
        down = np.maximum(np.abs(z - 1.68 - f) - 0.035, np.maximum(np.abs(x + 0.02) - 2.05, np.maximum(y - 0.34, -0.52 - y - 0.05 * np.sin(x * 3))))
        fringe = np.maximum(np.maximum(np.abs(z - 1.68 - f) - 0.03, np.abs(np.modf(np.abs(x * 8 + 20))[0] - 0.5) / 8 - 0.030), np.maximum(np.abs(x + 0.02) - 2.05, np.maximum(y + 0.48, -0.72 - y)))
        yield np.minimum(np.minimum(over, down), fringe) * 0.7, KNIT
        u, v = spin(x + 2.02, y - 0.95, 20)
        yield box(u, v, z + 0.18 - 0.0 * x, 0.52, 0.52, 0.20, 0.19), PILLOW
        yield np.minimum(box(x + 1.05, y - 3.05, z + 1.72, 0.40, 0.34, 0.05), np.minimum(box(x - 0.10, y - 3.18, z + 1.72, 0.36, 0.46, 0.05), box(x - 1.15, y - 3.0, z + 1.72, 0.34, 0.32, 0.05))), PICTURE
        r = np.hypot(x - 3.25, z + 1.05)
        yield np.maximum(np.abs(r - np.interp(y, [2.55, 3.25], [0.55, 0.32])) - 0.02, np.abs(y - 2.90) - 0.35) * 0.8, SHADE
        yield np.minimum(np.maximum(r - 0.035, np.abs(y - 0.9) - 2.0), tube(r, y + 1.02, 0.32, 0.05)), POLE

    def surface(p, n, m):
        x, y, z = p.T
        base = np.stack([rgb(c) for c in ["#3E7A78", "#6A5A7E", "#6E4428", "#D8A070", "#7E4C30", "#F2E2C4", "#D88A4A", "#F0E4D0", "#FFD890", "#C89A4A", "#E8B85A"] + ["#808080"] * 80])[m].copy()
        emit = np.zeros_like(base)
        c = base * (0.86 + 0.22 * chance(np.floor(x * 32), np.floor(y * 32), np.floor(z * 32)) + 0.12 * (rough(x * 2, y * 2, z * 2) - 0.5))[:, None]
        base = np.where(((m == SOFA) | (m == PILLOW))[:, None], c, base)
        cross = (m == PILLOW) & ((np.abs(np.modf(np.abs((x + y) * 3.2 + 20))[0] - 0.5) < 0.08) | (np.abs(np.modf(np.abs((x - y) * 3.2 + 20))[0] - 0.5) < 0.08))
        base = np.where(cross[:, None], rgb("#F6E4B8"), base)
        k = m == KNIT                                            # knitted: small slanted stitches in rows, with bands of color
        run = np.where(z > 1.60, 2.0 - y, z)
        stitch = np.abs(np.modf(np.abs(x * 13 + 0.5 * np.abs(np.modf(np.abs(run * 13 + 40))[0] - 0.5) + 40))[0] - 0.5)
        band = np.floor(run / 0.21 + 40).astype(int) % 6
        c = np.stack([rgb(q) for q in ("#F2E2C4", "#F2E2C4", "#E88A6A", "#F2E2C4", "#7ABAB0", "#E8B85A")])[band]
        zig = np.abs(np.modf(np.abs(run / 0.21 + 40))[0] - 0.5 - 0.5 * (np.abs(np.modf(np.abs(x * 3 + 20))[0] - 0.5) - 0.25)) < 0.12
        c = np.where((zig & (band == 1))[:, None], rgb("#C85A5A"), c)
        base = np.where(k[:, None], c * (0.66 + 0.75 * stitch)[:, None], base)
        w = m == WALL
        i, j = np.floor(x / 0.6 + 40), np.floor(y / 0.6 + 0.5 * (np.floor(x / 0.6 + 40) % 2) + 20)
        a, b = x / 0.6 + 40 - i - 0.5, y / 0.6 + 0.5 * (i % 2) + 20 - j - 0.5
        leaf = (np.hypot(np.abs(a) - 0.10, b - 0.08 - np.abs(a) * 0.6) < 0.09) | (np.abs(a) < 0.02) & (np.abs(b) < 0.22)
        base = np.where(w[:, None], base * ((1.35 if NIGHT else 2.4) * np.where(leaf, 1.30, 1))[:, None], base)
        base = np.where((m == FLOOR)[:, None], base * planks(x, z, 0.45, 2.6)[:, None], base)
        r = np.hypot(x / 1.5, z - 1.4)
        base = np.where((m == RUG_)[:, None], np.where((np.modf(r * 2.2)[0] < 0.4)[:, None], rgb("#B85A4A"), rgb("#E8C898")) * (0.75 + 0.4 * chance(np.floor(x * 24), np.floor(z * 24)))[:, None], base)
        q = m == PICTURE
        for cx, cy, a_, b_, what in ((-1.05, 3.05, 0.40, 0.34, 0), (0.10, 3.18, 0.36, 0.46, 1), (1.15, 3.0, 0.34, 0.32, 2)):
            on = q & (np.abs(x - cx) < a_) & (np.abs(y - cy) < b_)
            rim = on & (np.maximum(np.abs(x - cx) - a_, np.abs(y - cy) - b_) > -0.055)
            u, v = (x - cx) / 0.24, (y - cy) / 0.24
            if what == 0:                                        # a paw
                mark = (np.hypot(u, (v + 0.35) * 1.1) < 0.42) | (np.hypot(np.abs(np.abs(u) - 0.33) - 0.21, v - 0.42 + 0.5 * np.abs(u) ** 1.6) < 0.17)
                paint = rgb("#C8705A")
            elif what == 1:                                      # a fish that stands on its tail
                mark = (np.hypot(u / 0.52, (v - 0.25) / 0.85) < 1) | (np.abs(u) < (-0.35 - v) * 0.8) & (v > -1.25)
                paint = rgb("#4A8AA8")
            else:                                                # a heart
                mark = (u * u + v * v - 0.42) ** 3 - u * u * v ** 3 * 1.4 < 0
                paint = rgb("#D8506A")
            base = np.where((on & mark)[:, None], paint, base)
            base = np.where(rim[:, None], rgb("#A8783C"), base)
        s_ = m == SHADE
        emit = np.where(s_[:, None], rgb("#FFD08A") * (0.80 + 0.25 * np.exp(-((y - 2.85) / 0.25) ** 2))[:, None], emit)
        dress(p, n, m, base, emit, who)
        return dict(base=base, emit=emit, thin=(m >= 80) * 0.15 + k * 0.2, gloss=((m == BUTTON) | (m == POLE)) * 0.6)
    return Scene(parts, surface, [((-8.2, -1.10, -1.8), (8.2, 7.2, 1.95)), ((-8.2, -1.10, 1.9), (8.2, -0.95, 6.5))], fade([(0, "#4A3A58"), (1, "#2A2040")]), sun=(-0.40, 0.66, 0.64), warm="#B8B8F0", bright=0.62, cool="#6A5CA0", dim=0.62, lamps=[((3.1, 2.9, 0.1), "#FFC070", 3.4), ((-2.6, 3.4, 3.4), "#FFB478", 2.4)], airy=(SHADE,))


stage, sheet, layers, PLAIN_ = home(shot, build, cast, keep=("#6E9A4E", "#A8C46E", "#D8C070"))
layers += stage.act(sheet, 4, dict(breath=(1, 0)), (0, 0), (0.30, 1), (0.70, 0), (1, 0), least=0.09)       # they breathe, not together
layers += stage.act(sheet, 6, dict(breath=(0, 1)), (0, 0), (0.45, 1), (0.85, 0), (1, 0), least=0.09)
layers += stage.act(sheet, 24, dict(peek=1), (0, 0), (0.42, 1), (0.50, 0), (0.505, 1), (0.56, 0), (1, 0))
layers += stage.act(sheet, 12, dict(tail=1), (0, 0), (0.15, 1), (0.22, 0), (0.26, 1), (0.32, 0), (1, 0))
zx, zy = shot.spot(0.75, 1.75, 0.8)
Z = ["xxxx", "...x", "..x.", ".x..", "xxxx"]
for i in range(3):                                               # snoring
    layers.append(pixels(Z, {"x": "#F4ECFF"}, 1.6 + 0.5 * i, 0.5, shot.at, (round(zx + 9 * i, 1), round(zy, 1)), moves=[move("y", 6, 0, -44, phase=i / 3, ease="line"), move("x", 6, 0, 5, 0, phase=i / 3), move("alpha", 6, (0, 0), (0.15, 0.85), (0.6, 0.7), (1, 0), phase=i / 3)]))
write(__file__, layers + [shot.under("#2E1C1A" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=0.4)
