"""Writes live.json: a small green dragon asleep on an open book; it breathes, and lets go of a small cloud now and then. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 3.4, 13), 0, 40, 205, 95)
TABLE, SKIN, BELLY, HORN, WING, PAGE, BOOK, WAX, BRASS, WALL, CUP, TEA, INK = range(13)
CURL = [(1.15, -0.10, 0.30), (0.95, 0.45, 0.20), (0.30, 0.90, 0.16), (-0.12, 1.10, 0.10), (-0.42, 1.22, 0.05)]   # tail: x, z, how thick


def build(b):
    """b: how deep it breathes in, 0 to 1."""
    k = 1 + 0.055 * b

    def parts(x, y, z):
        yield np.maximum(y, z - 6.4), TABLE
        yield z + 2.0, WALL
        # an open book: two soft pages
        q = np.abs(x)
        lift = 0.30 + 0.16 * np.sqrt(np.clip(1 - ((q - 0.75) / 1.15) ** 2, 0, 1)) - 0.10 * np.exp(-q * 7)
        yield np.maximum(np.maximum(np.abs(y - lift / 2 - 0.03) - lift / 2, q - 2.0), np.abs(z - 0.25) - 1.25) * 0.7, PAGE
        yield box(x, y - 0.05, z - 0.25, 2.12, 0.05, 1.36, 0.02), BOOK
        g = y - 0.42
        d = ball(x - 0.35, g - 0.46 * k, z + 0.10, 0.92 * k, 0.56 * k, 0.70 * k)
        d = melt(d, ball(x - 0.98, g - 0.36, z - 0.22, 0.46, 0.42, 0.50), 0.12)       # hip
        pts = [(1.15, 0.30, -0.35)] + [(a, 0.10 + 0.9 * t, c) for a, c, t in CURL]
        e = None
        for (a, c, t), (a2, c2, t2) in zip(CURL, CURL[1:]):
            s = stick(x, g, z, (a, t * 0.95, c + 0.12), (a2, t2 * 0.95, c2 + 0.12), t, t2)
            e = s if e is None else np.minimum(e, s)
        d = melt(d, e, 0.10)
        d = np.minimum(d, ball(x - 0.62, g - 0.10, z - 0.78, 0.30, 0.13, 0.17))          # a foot
        neck = stick(x, g, z, (-0.35, 0.55 * k, 0.05), (-0.92, 0.36, 0.42), 0.36, 0.28)
        d = melt(d, neck, 0.16)
        h = ball(x + 1.02, g - 0.42, z - 0.50, 0.46, 0.38, 0.40)
        h = melt(h, ball(x + 1.12, g - 0.27, z - 0.90, 0.29, 0.21, 0.30), 0.14)
        h = melt(h, ball(np.abs(x + 1.14) - 0.13, g - 0.40, z - 1.10, 0.07, 0.06, 0.06), 0.05)
        d = np.minimum(d, h)
        d = melt(d, ball(x + 0.42, g - 0.12, z - 0.72, 0.28, 0.13, 0.17), 0.04)
        yield (d + 0.010 * np.sin(x * 30) * np.sin(y * 30 + x * 9) * np.sin(z * 30)) * 0.8, SKIN
        c = None                                                 # horns, ears and the ridge of its back
        for s in (-1, 1):
            t = stick(x, g, z, (-1.02 + s * 0.22, 0.74, 0.42), (-0.98 + s * 0.36, 1.06, 0.18), 0.075, 0.015)
            c = t if c is None else np.minimum(c, t)
        for i in range(7):
            a = -0.62 + i * 0.29
            top = 0.46 * k + 0.56 * k * math.sqrt(max(0, 1 - ((a - 0.35) / (0.92 * k)) ** 2))
            c = np.minimum(c, stick(x, g, z, (a, top - 0.06, -0.10), (a + 0.09, top + 0.17 - 0.012 * abs(i - 3) * 3, -0.12), 0.085, 0.012))
        a, b_, _ = CURL[-1]
        c = np.minimum(c, np.maximum(np.abs(x + 0.52) * 0.7 + np.abs(z - 1.36) * 0.9 - 0.15, np.abs(g - 0.07) - 0.04))
        yield c * 0.8, HORN
        # the wing, folded over its side
        u, v = spin(x - 0.42, g - 0.62 * k, -14)
        rib = 0.05 * np.abs(np.sin(u * 8.5))
        low = -0.42 + 0.14 * np.abs(np.sin((u + 0.05) * 5.2))
        yield np.maximum(np.maximum(np.abs(z - 0.62 * k + 0.35 * (v + 0.1) ** 2 + 0.12 * u * u) - 0.045 - rib * 0.5, np.maximum(low - v, v - 0.34 + 0.45 * (u + 0.2) ** 2)), np.abs(u) - 0.72) * 0.6, WING
        yield np.minimum(candle(x, y, z, (-2.45, 0.10, -0.35), 1.15, 0.13), 9), WAX
        r = np.hypot(x + 2.45, z + 0.35)
        yield np.minimum(turned(r, y, [(0, 0.36), (0.05, 0.38), (0.09, 0.32), (0.11, 0.17)], False), stick(x, y, z, (-2.45, 1.2, -0.35), (-2.45, 1.34, -0.35), 0.013)), BRASS
        r = np.hypot(x - 2.42, z - 0.55)
        mug = np.maximum(tube(r, y - 0.34, 0.34, 0.34, 0.05), -tube(r, y - 0.44, 0.28, 0.32))
        mug = np.minimum(mug, np.maximum(np.hypot(np.hypot(x - 2.80, y - 0.34) - 0.17, z - 0.55) - 0.05, 2.72 - x))
        yield mug, CUP
        yield tube(r, y - 0.52, 0.285, 0.03), TEA
        r = np.hypot(x - 2.15, z + 0.95)                         # ink and feather
        yield turned(r, y, [(0, 0.26), (0.30, 0.28), (0.40, 0.12), (0.52, 0.14)], False), INK
        t = np.clip((y - 0.45) / 1.35, 0, 1)
        yield np.maximum(np.maximum(np.abs(x - 2.15 - 0.55 * t - 0.12 * t * t) - 0.15 * np.sin(np.clip(t * 1.2 - 0.2, 0, 1) * 3.14) ** 0.6 - 0.012, np.abs(z + 0.95) - 0.02), np.maximum(0.4 - y, y - 1.8)) * 0.6, PAGE

    def surface(p, n, m):
        x, y, z = p.T
        g = y - 0.42
        base = np.stack([rgb(c) for c in ("#8A5636", "#4FB286", "#F2E2A0", "#F4E2B8", "#F0A04A", "#F6EAC8", "#7A2E44", "#FFF2D8", "#D8A040", "#3A5A86", "#E8705A", "#8A4A22", "#2A3050")])[m].copy()
        emit = np.zeros_like(base)
        t = m == TABLE
        base = np.where(t[:, None], base * (planks(z, x, 0.62, 3.2) * (0.8 + 0.3 * rough(x * 2, z * 8)))[:, None], base)
        base = np.where((m == WALL)[:, None], base * (2.0 if NIGHT else 3.2) * blocks(p, n, 0.9, 0.45)[:, None], base)
        s = m == SKIN
        scale = np.modf(np.abs(x * 7 + 0.5 * (np.floor(y * 8 + z * 3) % 2)) + 20)[0] - 0.5
        sc = np.hypot(scale, np.modf(np.abs(y * 8 + z * 3 + 20))[0] - 0.5)
        c = mix(rgb("#2E8A72"), rgb("#7CD69A"), np.clip(0.55 + 0.8 * (n[:, 1] - 0.2), 0, 1)) * (1.08 - 0.35 * np.clip(sc * 1.6 - 0.3, 0, 1))[:, None]
        spot_ = (rough(x * 3 + 5, y * 3, z * 3, 2) > 0.62) & (n[:, 1] > 0.2)
        c = np.where(spot_[:, None], rgb("#2A7A7E"), c)
        u, v = np.abs(x + 1.06 + 0.10 * (z - 0.6)) - 0.235, g - 0.50
        face = (z > 0.62) & (x < -0.55)
        lid = face & (x > -1.06) & (np.abs(v + 0.05 - 1.5 * u * u * -1) < 0.028) & (np.abs(u) < 0.13) & (v > -0.12)
        lash = face & (x > -1.06) & (np.abs(u - 0.13) < 0.03) & (np.abs(v + 0.055) < 0.045)
        c = np.where((lid | lash)[:, None], rgb("#123C38"), c)
        cheek = face & (z > 0.7) & (np.hypot(np.abs(x + 1.08) - 0.36, g - 0.33) < 0.085)
        c = np.where(cheek[:, None], rgb("#F29A8A"), c)
        nos = (z > 1.05) & (np.hypot(np.abs(x + 1.14) - 0.12, g - 0.40) < 0.032)
        mouth = (z > 0.9) & (np.abs(g - 0.215 - 0.30 * (np.abs(x + 1.12) - 0.05) ** 2 * 4) < 0.016) & (np.abs(x + 1.12) < 0.24)
        c = np.where((nos | mouth)[:, None], rgb("#175048"), c)
        base = np.where(s[:, None], c, base)
        w = m == WING
        uu, _ = spin(x - 0.42, g - 0.62, -14)
        base = np.where(w[:, None], mix(rgb("#E8783A"), rgb("#FFC468"), np.abs(np.sin(uu * 8.5))), base)
        base = np.where((m == HORN)[:, None], mix(rgb("#F4E2B8"), rgb("#F0A04A"), (x > -0.7) * 1.0), base)
        pg = (m == PAGE) & (np.abs(x) < 2.0) & (n[:, 1] > 0.3)
        lines = pg & (np.abs(np.modf(np.abs(z * 5.4 + 20))[0] - 0.5) < 0.13) & (np.abs(np.abs(x) - 1.05) < 0.72) & (chance(np.floor(x * 5), np.floor(z * 5.4)) > 0.16)
        base = np.where(lines[:, None], rgb("#A8927A"), base)
        side = (m == PAGE) & (np.abs(x) < 2.0) & (n[:, 1] <= 0.3)
        base = np.where(side[:, None], base * (0.76 + 0.3 * (np.modf(np.abs(y * 34))[0] < 0.6))[:, None], base)
        dots = (m == CUP) & (np.hypot(np.modf(np.abs(np.arctan2(z - 0.55, x - 2.42) * 2.2 + 20))[0] - 0.5, np.modf(np.abs(y * 4.4 + 0.2))[0] - 0.5) < 0.24)
        base = np.where(dots[:, None], rgb("#FFF2E0"), base)
        wax = m == WAX
        emit = np.where(wax[:, None], rgb("#FFB45A") * (0.5 * np.exp(-np.clip(1.25 - y, 0, 2) * 3.0))[:, None], emit)
        return dict(base=base, emit=emit, gloss=t * 0.25 + (m == BRASS) * 0.8 + s * 0.25, thin=(w | wax) * 0.4)
    return Scene(parts, surface, [((-8.2, -0.02, -2.02), (8.2, 6.6, 6.5))], fade([(0, "#1E2A48"), (1, "#141E38")]), sun=(0.45, 0.60, 0.66), warm="#A8C0F0", bright=0.62, cool="#4A64A8", dim=0.55, lamps=[((-2.3, 1.75, 0.35), "#FFB04A", 3.0)])


N = 5
pic, cover, _ = shot.take(build(0))
mask = cover > 0.5
raw = pic.copy()
PLAIN_ = plain_wall(pic, mask, 6, 90)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
for i in range(1, N):                                            # breathing in and out: five pictures, there and back
    q, _, _ = shot.take(build(0.5 - 0.5 * math.cos(math.pi * i / (N - 1))))
    on = np.abs(q - raw).sum(-1) > 0.045
    on[:70], on[210:] = False, False
    on[:, :165], on[:, 325:] = False, False
    a, b = i / (2 * N - 2), 1 - i / (2 * N - 2)
    w = 1 / (2 * N - 2)
    keys = [(0, 0), (a, 1), (a + w, 0), (b, 1), (b + w, 0), (1, 0)] if i < N - 1 else [(0, 0), (a, 1), (a + w, 0), (1, 0)]
    layers += shot.cut(sheet, sheet.rows(q, on), 0.4, moves=[move("alpha", 4, *[(min(1, round(t, 4)), v) for t, v in keys if t < 1] + [(1, 0)], ease="step")])
fx, fy = shot.spot(-2.45, 1.34, -0.35)
layers += halo(shot.at, [(round(fx, 1), round(fy - 8, 1), 128)], "#FFB45A", 0.34)
layers += burning(shot.at, (round(fx, 1), round(fy + 3, 1)), shot.cell, 0.95, 0.2, 0.45)
nx, ny = shot.spot(-1.14, 0.86, 1.15)
puff = ["..xxx..", ".xxxxx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xx..."]
heart = [".xx.xx.", "xxxxxxx", "xxxxxxx", ".xxxxx.", "..xxx..", "...x..."]
for i in range(4):
    layers.append(pixels(heart if i == 3 else puff, {"x": "#F4C8D0" if i == 3 else "#D8E4F0"}, shot.cell, 0.6, shot.at, (round(nx, 1), round(ny, 1)), moves=[move("y", 8, (0, 0), (0.75, -88), (1, -88), phase=i * 0.055), move("x", 8, (0, 0), (0.4, -13), (0.75, -20 + 6 * i), (1, -20 + 6 * i), phase=i * 0.055), move("scale", 8, (0, 0.4), (0.75, 1.6 if i < 3 else 1.9), (1, 1.6 if i < 3 else 1.9), phase=i * 0.055), move("alpha", 8, (0, 0), (0.05, 0.75), (0.45, 0.5), (0.75, 0), (1, 0), phase=i * 0.055)]))
cx, cy = shot.spot(2.42, 0.62, 0.55)
layers += [pixels(puff, {"x": "#E8E4F0"}, shot.cell, 0.5, shot.at, (round(cx, 1), round(cy, 1)), moves=[move("y", 6, 0, -58, phase=q / 3, ease="line"), move("x", 6, 0, 5, -5, 3, phase=q / 3), move("scale", 6, 0.5, 1.4, phase=q / 3, ease="line"), move("alpha", 6, (0, 0), (0.15, 0.4), (0.6, 0.2), (1, 0), phase=q / 3)]) for q in range(3)]
write(__file__, layers + [shot.under("#2E2028" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=1)
