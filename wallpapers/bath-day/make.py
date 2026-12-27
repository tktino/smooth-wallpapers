"""Writes live.json: the terror of the seas takes a bath. It wears a shower cap, scrubs its back, and the ship that everybody is looking for is its toy. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from concurrent.futures import ProcessPoolExecutor

NIGHT, SHARP = kit.MOOD == "night", 1 if "--draft" in sys.argv else 3
L, N = 24, 3
shot = Shot((0.5, 0.70), (0, 3.0, 14), 0, 37, 190, 130)
SKIN, CAP_, FRILL, EYE_, FOAM, HULL, SAIL, WOOD, BRUSH, BRISTLE, ROCK, SOAP, PALM, FLAG_, WAX, FLAME = range(16)


CANDLES = ((-2.0, 0.08, 1.9), (0.45, 0.08, 2.3), (1.85, 0.08, 1.5))


def least(ds):
    out = None
    for d in ds:
        out = d if out is None else np.minimum(out, d)
    return out


def arm(x, y, z, pts, a, b):
    """A long soft arm through these points, a thick at the start and b at the end."""
    q = np.array([pts[0], *pts, pts[-1]], float)
    way = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = q[i:i + 4]
        for t in np.linspace(0, 1, 5)[(i > 0):]:
            way.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    n = len(way) - 1
    return least(stick(x, y, z, way[i], way[i + 1], a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n))


def giant(k):
    """k: which moment of its bath, 0 to 1."""
    w = 2 * math.pi * k
    up = 0.07 * math.sin(w)
    rock = 9 * math.sin(w)
    sx, sy = 1.72, 1.42 + 0.10 * math.sin(w + 0.8)                # the ship

    def parts(x, y, z):
        Y = y - up
        head = melt(ball(x + 0.35, Y - 1.30, z + 1.2, 1.18, 1.30, 1.05), ball(x + 0.35, Y - 0.35, z + 1.0, 1.40, 0.75, 1.15), 0.35)
        lid = np.minimum(ball(np.abs(x + 0.35) - 0.48, Y - 1.22, z + 0.30, 0.34, 0.33, 0.28), 9)
        body = melt(head, lid, 0.08)
        body = np.minimum(body, arm(x, y, z, [(0.7, -0.3, -0.7), (1.75, 0.05, -0.2), (2.35, 0.55, 0.0), (2.05, 1.05 + sy - 1.42, 0.05), (1.45, 1.12 + sy - 1.42, 0.22)], 0.34, 0.13))
        b = 0.16 * math.sin(w * 2)
        body = np.minimum(body, arm(x, y, z, [(-1.35, -0.3, -0.9), (-2.35, 0.35, -0.7), (-2.55, 1.45, -0.7), (-1.95, 2.05 + b * 0.5, -0.65), (-1.45, 1.85 + b, -0.50)], 0.36, 0.13))
        for i, (a, c, h, s) in enumerate(((-3.55, -0.9, 0.85, 1), (3.55, -1.3, 0.95, -1), (-0.75, 1.0, 0.42, -1))):   # tips that look out of the water and curl
            v = 0.08 * math.sin(w + i * 1.7)
            body = np.minimum(body, arm(x, y, z, [(a, -0.3, c), (a - 0.10 * s, h * 0.55, c), (a + 0.06 * s + v, h, c), (a + 0.34 * s + v, h * 0.98, c + 0.04), (a + 0.36 * s + v, h * 0.74, c + 0.06)], 0.21, 0.07))
        yield body * 0.85, SKIN
        t = np.arctan2(z + 1.2, x + 0.35)
        cap = np.maximum(ball(x + 0.35, Y - 1.85, z + 1.2, 1.20 + 0.03 * np.cos(t * 16), 1.05, 1.12), 1.88 + 0.10 * (z + 1.2) - Y)
        yield cap * 0.85, CAP_
        yield np.hypot(np.hypot(x + 0.35, (z + 1.2) * 1.05) - 1.17 - 0.04 * np.cos(t * 26), Y - 1.88 - 0.10 * (z + 1.2) - 0.04 * np.cos(t * 26)) * 0.8 - 0.085, FRILL
        yield ball(np.abs(x + 0.35) - 0.48, Y - 1.22, z + 0.155, 0.235, 0.235, 0.17), EYE_
        # foam wherever it scrubbed
        fm = [(-1.55, 0.05, 0.2, 0.34), (-1.95, 0.05, 0.05, 0.26), (-1.15, 0.03, 0.45, 0.25), (1.05, 0.02, 0.45, 0.30), (0.65, 0.02, 0.62, 0.22), (1.42, 0.02, 0.30, 0.22), (-0.35, 0.0, 0.55, 0.24), (-1.42, 1.72 + up, -0.62, 0.26), (-1.22, 1.50 + up, -0.45, 0.20), (-2.6, 0.02, 0.6, 0.24), (2.75, 0.02, 0.5, 0.28), (2.45, 0.02, 0.75, 0.2)]
        yield (least(ball(x - a, y - b_, z - c, r, r * 0.8, r) for a, b_, c, r in fm) + 0.05 * (rough(x * 7, y * 7, z * 7, 2) - 0.5)) * 0.85, FOAM
        # the brush
        X, Y2 = spin(x + 1.40, y - 1.78 - b, -35)
        yield box(X, Y2 - 0.05, z + 0.36, 0.34, 0.055, 0.13, 0.04), BRUSH
        yield box(X, Y2 + 0.06, z + 0.36, 0.30, 0.07, 0.10), BRISTLE
        # the ship: small, fine and very surprised
        X, Y3 = spin(x - sx + 0.02, y - sy, rock)
        Z = z - 0.30
        lift = 0.16 * X * X
        hull = np.maximum(np.maximum(np.sqrt((X / 0.62) ** 2 + (Z / 0.24) ** 2 + ((Y3 - 0.10 - lift) / 0.34) ** 2) - 1, (Y3 - 0.12 - lift) * 3) * 0.24, -0.3 - Y3)
        yield np.minimum(hull, box(X + 0.42, Y3 - 0.24, Z, 0.17, 0.12, 0.17, 0.01)), HULL
        yield least((np.maximum(np.hypot(X - 0.02, Z) - 0.022, np.abs(Y3 - 0.62) - 0.52), np.maximum(np.hypot(X - 0.36, Z) - 0.018, np.abs(Y3 - 0.48) - 0.34), stick(X, Y3, Z, (0.52, 0.18, 0), (0.88, 0.38, 0), 0.018))), WOOD
        for a, b_, s1, h in ((0.02, 0.50, 0.27, 0.17), (0.02, 0.88, 0.20, 0.13), (0.36, 0.55, 0.19, 0.15)):
            v = Y3 - b_
            yield np.maximum(np.maximum(np.abs(Z - 0.05 - 0.09 * (1 - (v / h) ** 2)) - 0.016, np.abs(X - a) - s1 + 0.12 * v), np.abs(v) - h) * 0.7, SAIL
        yield np.maximum(np.maximum(np.abs(Z) - 0.014, np.abs(X + 0.09) - 0.10), np.abs(Y3 - 1.10) - 0.05), FLAG_
        # rocks around the lagoon, one with a cake of soap
        r_ = least(ball(x - a, y + 0.1, z - c, r, h, r) for a, c, r, h in ((-3.9, -2.6, 1.1, 1.3), (-5.2, -2.0, 1.2, 1.9), (3.9, -3.0, 1.1, 1.0), (5.3, -2.2, 1.3, 1.8), (2.5, 2.1, 0.50, 0.35), (-7.0, -2.5, 1.4, 1.4), (7.0, -2.6, 1.3, 1.3)))
        yield (r_ + 0.22 * (rough(x * 2.2, y * 2.2, z * 2.2, 3) - 0.5)) * 0.7, ROCK
        yield box(x - 2.45, y - 0.32, z - 2.1, 0.22, 0.085, 0.13, 0.07), SOAP
        if NIGHT:                                                # floating lights, because it is that kind of bath
            yield least(np.maximum(np.hypot(x - a, z - c) - 0.24, np.abs(y - h + 0.06) - 0.05) for a, h, c in CANDLES), WAX
            yield least(ball(x - a, y - h - 0.13, z - c, 0.17, 0.17, 0.17) for a, h, c in CANDLES), FLAME
    return parts


def surface(p, n, m):
    x, y, z = p.T
    cols = ["#E8746A", "#F8D45C", "#FFF4E8", "#FFF8EC", "#F4FCFF", "#8A5232", "#FFF2DC", "#7A5236", "#C8864A", "#F4E8CC", "#8C8494", "#9ADCC0", "#4E9A4E", "#3E6AA8", "#8A5A3C", "#FFD890"]
    base = np.stack([rgb(c) for c in cols])[m].copy()
    put = lambda on, c: np.where(on[:, None], rgb(c), base)
    s = m == SKIN
    spots = rough(x * 2.4, y * 2.4, z * 2.4, 2)
    base = np.where(s[:, None], mix(rgb("#D85A66"), rgb("#F59A7E"), np.clip(spots * 1.5 - 0.25, 0, 1)), base)
    base = np.where((s & (spots > 0.66))[:, None], rgb("#FFC4A0"), base)
    u = x + 0.35
    up_ = 0.0
    front = s & (z > -0.7) & (np.abs(u) < 1.2)
    base = put(front & (np.abs(np.abs(u) - 0.86) < 0.15) & (np.abs(y - 0.80) < 0.09), "#FF9AA0")
    smile = front & (np.abs(y - 0.70 - 0.9 * u * u) < 0.032) & (np.abs(u) < 0.27)
    base = put(smile, "#7A2A3E")
    under = s & (n[:, 1] < -0.25) & (y > 0.1) & (np.abs(u) > 1.2)  # suckers
    base = np.where(under[:, None], np.where((np.hypot(np.modf(np.abs(x * 5 + 20))[0] - 0.5, np.modf(np.abs(z * 5 + 20))[0] - 0.5) < 0.33)[:, None], rgb("#FFE4D4"), rgb("#F8B09C")), base)
    c = m == CAP_
    t = np.arctan2(z + 1.2, u)
    dot = c & (np.hypot((np.modf(np.abs(t * 2.6 + 20 + 0.5 * (np.floor(y / 0.30) % 2)))[0] - 0.5) * 0.42, (np.modf(np.abs(y / 0.30))[0] - 0.5) * 0.30) < 0.075)
    base = put(dot, "#FFFFFF")
    e = m == EYE_
    ex = np.abs(u) - 0.48
    look = np.where(u > 0, u - 0.48 - 0.055, u + 0.48 - 0.055)    # it looks at its ship
    base = put(e & (np.hypot(look, y - 1.22) < 0.135), "#3E8A8C")
    base = put(e & (np.hypot(look, y - 1.22) < 0.095), "#1C1420")
    base = put(e & (np.hypot(look + 0.05, y - 1.285) < 0.042), "#FFFFFF")
    h = m == HULL
    base = np.where(h[:, None], base * np.where(np.modf(np.abs(y / 0.075))[0] < 0.3, 0.72, 1.05)[:, None], base)
    base = put(h & (np.hypot(np.modf(np.abs((x - 1.25) / 0.17))[0] * 0.17 - 0.085, y - 1.42) < 0.032), "#F8D45C")
    sl = (m == SAIL) & (np.modf(np.abs((x - 1.72) / 0.17 + 20.2))[0] < 0.42)
    base = put(sl, "#5AA0C8")
    r = m == ROCK
    base = np.where(r[:, None], base * (0.66 + 0.6 * rough(x * 4, y * 4, z * 4))[:, None], base)
    base = put(r & (n[:, 1] > 0.72) & (y > 0.55), "#6AA854")
    base = np.where((r & (y < 0.10))[:, None], base * 0.6, base)
    return dict(base=base, emit=np.where((m == FLAME)[:, None], rgb("#FFD080") * 1.5, 0 * base), gloss=s * 0.45 + c * 0.5 + e * 1.0 + (m == SOAP) * 0.6, thin=(m == FOAM) * 0.7 + (m == SAIL) * 0.5)


LIGHT = dict(sun=(-0.50, 0.62, 0.60), warm="#FFF0D4", bright=1.22, cool="#A4C4F0", dim=0.76)
BOXES = [((-8.5, -0.25, -4.5), (8.5, 3.1, 2.7))]


def back(o, d):                                                  # small islands far out, and nobody dares to come near
    x, y, ok = far_away(d)
    out = []
    for k, (c, h, a, w) in enumerate((("#A8D0E4", 4.2, -13, 11), ("#8CC4C8", 3.0, 15, 9), ("#B4DCEC", 2.4, 2, 16))):
        line = h * np.clip(1 - ((x - a) / w) ** 2, 0, 1) ** 0.7 * (0.75 + 0.5 * rough(x * 0.35, k * 3.0, 0.0, 3)) - 0.02
        out.append((rgb(c) * (0.40 if kit.MOOD else 1) * (0.9 + 0.2 * rough(x * 0.6, y * 0.8))[:, None], ok & (d[:, 1] > 0) & (y < line)))
    return layer(out)


def one(k):
    scene = Scene(giant(k / N), surface, BOXES, fade([(0, "#E4F4F4"), (0.3, "#A4DCF0"), (1, "#4AA0DC")]), water=0.0, deep="#1A7A8C", ripple=2.4, airy=(WOOD,), lamps=[((a, h + 0.7, c - 0.3), "#FFB868", 1.7) for a, h, c in CANDLES] if NIGHT else [], **LIGHT)
    return shot.take(scene, back, SHARP)


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        takes = list(pool.map(one, range(N)))
    pic, cover, wet = takes[0]
    mask = cover > 0.5
    frames = [(p, (np.abs(p - pic).max(-1) > (0.12 if NIGHT else 0.07)) & (a > 0.5) & (np.abs(np.arange(486) - 243) < 175)[None]) for p, a, _ in takes[1:]]
    sheet = Sheet([(pic, mask), *frames], 72 if NIGHT else 84)
    C = shot.cell
    layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
    for k, (p, m) in enumerate(frames, 1):
        layers += shot.cut(sheet, sheet.rows(p, m), 0.42, moves=[move("alpha", 4, (0, 0), (k / N, 1), *([((k + 1) / N, 0)] if k + 1 < N else []), (1, 0 if k + 1 < N else 1), ease="step")])
    if NIGHT:
        layers += halo(shot.at, [(*shot.spot(a, h + 0.2, c), 52) for a, h, c in CANDLES], "#FFB860", 0.26, every=6, levels=4)
    BUB = [["..www..", ".w...b.", "w.w...b", "w.....b", "w.....b", ".b...b.", "..bbb.."], [".ww.", "w.wb", "w..b", ".bb."], [".w.", "w.b", ".b."]]
    for i in range(11):                                          # soap bubbles, all below the clock
        a, b = shot.spot((-1.5, 1.0, -1.3, 2.6, -2.5, 0.6)[i % 6] + 0.3 * float(chance(i, 2.0)), 0.2 if i % 3 else 1.7, 0.4)
        layers.append(pixels(BUB[i % 3], {"w": "#FFFFFF", "b": "#B8E8F4" if i % 2 else "#F8C8E4"}, C, 0.6, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", (8, 12)[i % 2], 0, -86 if i % 3 else -40, phase=round(i * 0.618 % 1, 3), ease="line"), move("x", (4, 6)[i % 2], -6, 7, -6, phase=round(i * 0.37 % 1, 3)), move("alpha", (8, 12)[i % 2], (0, 0), (0.08, 0.95), (0.9, 0.95), (0.93, 0), (1, 0), phase=round(i * 0.618 % 1, 3))]))
    for i in range(12):                                          # glitter on the water
        a, b = shot.spot(-4.4 + 8.8 * float(chance(i, 4.0)), 0, 1.4 + 4.6 * float(chance(i, 9.0)))
        layers.append(pixels(["xxxx", ".xxx"] if i % 2 else ["xx"], {"x": "#FFFFFF" if not NIGHT else "#B8D0FF"}, C, 0.45, shot.at, (round(a, 1), round(b, 1)), moves=[move("alpha", (3, 4, 6)[i % 3], (0, 0), (0.4, 0), (0.55, 0.85), (0.75, 0), (1, 0), phase=round(i * 0.29 % 1, 3)), move("x", 6, -3, 3, -3, phase=round(i * 0.4 % 1, 3))]))
    write(__file__, layers + [shot.under("#2A8A9A" if not NIGHT else "#0E2A48")], ["#3A92D8", "#7CC4EE", "#B8E4F4", "#E8F6F4"], [0, 0.28, 0.50, 0.66], L, still=2)
