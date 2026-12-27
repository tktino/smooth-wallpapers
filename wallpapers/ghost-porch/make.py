"""Writes live.json: a crooked old house at night. Three small ghosts sit on its porch: one knits a very long scarf, one reads, one swings. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from concurrent.futures import ProcessPoolExecutor

NIGHT, SHARP = kit.MOOD != "day", 1 if "--draft" in sys.argv else 3
far = lambda c: rgb(c) if NIGHT else np.maximum(rgb(c) - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)
L, N = 24, 4
shot = Shot((0.5, 0.80), (0, 2.5, 14), 0, 37, 215, 95)
GROUND, BOARD, TRIM, ROOF, DOOR, PORCH, GHOST, YARN, NEEDLE, BOOK, ROPE, LAMP, GOURD, STEM, TREE, FENCE, SEAT, CUP_ = range(18)


def least(ds):
    out = None
    for d in ds:
        out = d if out is None else np.minimum(out, d)
    return out


def sheet_(x, y, z, a, b, c, k=1.0, lean=0.0):
    """A ghost: a cloth over something round, with a wavy hem."""
    X, Y, Z = (x - a - lean * (y - b)) / k, (y - b) / k, (z - c) / k
    t = np.arctan2(Z, X)
    r = np.hypot(X, Z)
    d = turned(r - 0.035 * np.cos(t * 7) * np.clip(0.4 - Y, 0, 1) * 2, Y, [(0.0, 0.31), (0.25, 0.26), (0.55, 0.235), (0.74, 0.16), (0.81, 0.02)])
    return np.maximum(d, 0.035 * np.cos(t * 7) + 0.035 - Y) * k


def house(k):
    w = 2 * math.pi * k
    sw = 0.24 * math.sin(w)                                      # the swing
    kn = 0.05 * math.sin(2 * w)

    def parts(x, y, z):
        yield (y - 0.10 * (rough(x * 0.8, z * 0.8) - 0.5) - 0.03 * (rough(x * 6, z * 6) - 0.5) + 0.12) * 0.85, GROUND
        u = x + 0.10 - 0.05 * np.sin(y * 1.1)                    # nothing here is straight
        yield box(u, y - 1.75, z + 2.4, 2.15, 1.75, 1.1), BOARD
        yield box(u + 0.95, y - 3.7, z + 2.3, 0.72, 0.75, 0.9), BOARD
        g = np.maximum(np.abs(u - 0.75) * 0.80 + (y - 4.55) * 0.60, 3.45 - y)
        yield np.maximum(g, np.abs(z + 2.35) - 1.05), BOARD
        r1 = np.maximum(np.maximum(np.abs(np.abs(u - 0.75) * 0.80 + (y - 4.68) * 0.60) - 0.06, np.abs(z + 2.3) - 1.22), 3.28 - y)
        q = np.maximum(np.abs(u + 0.95), np.abs(z + 2.3) * 0.8)
        r2 = np.maximum(q * 0.90 + (y - 5.55) * 0.52, 4.42 - y) + 0.0
        porch = np.maximum(np.maximum(np.abs((y - 2.34) * 0.94 + (z + 0.75) * 0.34) - 0.05, np.abs(u) - 2.35), np.abs(z + 0.62) - 0.78)
        yield np.minimum(np.minimum(r1, porch), r2) * 0.85, ROOF
        yield np.minimum(box(u - 1.45, y - 4.35, z + 2.6, 0.17, 0.55, 0.17), box(u - 1.45, y - 4.90, z + 2.6, 0.22, 0.05, 0.22)), FENCE
        # the porch: floor, posts, rail, steps
        yield np.minimum(box(u, y - 0.26, z + 0.62, 2.28, 0.07, 0.75), least(box(u - 0.05, y - 0.13 * (1 - i) + 0.02, z - 0.28 - 0.22 * i, 0.55, 0.07, 0.15) for i in range(2))), PORCH
        yield least((np.maximum(np.hypot(np.abs(u) - 2.12, z + 0.02) - 0.055 - 0.02 * np.cos(y * 14), np.abs(y - 1.2) - 0.92), np.maximum(np.hypot(np.abs(u) - 0.72, z + 0.02) - 0.050 - 0.018 * np.cos(y * 14), np.abs(y - 1.2) - 0.92), box(u, y - 2.06, z + 0.02, 2.2, 0.045, 0.045), np.maximum(np.hypot(np.abs(np.abs(u) - 1.42) - 0.7 * 0, y - 0.0) * 0 + 9, 9))), TRIM
        yield np.maximum(np.abs(np.hypot(np.modf(np.abs(u) / 0.36 + 10)[0] * 0.36 - 0.18, y - 2.02) - 0.15) - 0.018, np.maximum(np.abs(z + 0.02) - 0.02, 1.86 - y)) + 9 * (y > 2.05) + 9 * (np.abs(u) > 2.15), TRIM
        yield box(u - 0.02, y - 1.05, z + 1.30, 0.36, 0.74, 0.05), DOOR
        # the swing hangs at the right
        X, Y = spin(z + 0.45, y - 2.2, 0)
        bz = -0.45 + sw
        yield least(stick(np.abs(x - 1.45), y, z, (0.42, 2.15, -0.45), (0.42, 0.72, bz), 0.018) for _ in (0,)), ROPE
        yield box(x - 1.45, y - 0.70, z - bz, 0.50, 0.03, 0.18, 0.01), SEAT
        gh = sheet_(x, y, z, 1.45, 0.66 + 0.04 * math.sin(w + 1), bz, 0.88)
        # one knits in a rocking chair, one reads on the steps, and a very small one looks out of the tower
        gh = np.minimum(gh, sheet_(x, y, z, -1.38, 0.62, -0.42, 0.98, 0.05 * math.sin(w)))
        gh = np.minimum(gh, sheet_(x, y, z, 0.50, 0.20, 0.30, 0.86))
        gh = np.minimum(gh, least((ball(np.abs(x + 1.38) - 0.17, y - 0.98 - kn * np.sign(x + 1.38), z + 0.16, 0.085, 0.075, 0.10), ball(np.abs(x - 0.50) - 0.19, y - 0.40, z - 0.56, 0.075, 0.07, 0.09), ball(np.abs(x - 1.45) - 0.36, y - 1.02, z - bz - 0.06, 0.09, 0.08, 0.08))))
        yield gh * 0.85, GHOST
        c = x + 1.38
        yield least((box(c, y - 0.60, z + 0.42, 0.34, 0.035, 0.30, 0.02), box(c, y - 1.05, z + 0.76, 0.34, 0.46, 0.035, 0.02), np.maximum(np.abs(np.hypot(y - 1.55, z + 0.42) - 1.20) - 0.03, np.maximum(np.abs(np.abs(c) - 0.30) - 0.03, y - 0.52)))), SEAT
        # the scarf runs from the needles over the porch and down the steps
        sx = [(-1.38, 0.94, -0.10), (-1.36, 0.60, 0.10), (-1.10, 0.37, 0.02), (-0.60, 0.36, -0.05), (-0.28, 0.35, 0.05), (-0.22, 0.20, 0.30), (-0.30, 0.03, 0.62), (-0.75, -0.04, 1.05), (-1.35, -0.04, 1.30), (-1.95, -0.03, 1.15), (-2.45, -0.02, 1.35)]
        sc = None
        for a, b in zip(sx, sx[1:]):
            d_ = np.subtract(b, a)
            t = np.clip(((x - a[0]) * d_[0] + (y - a[1]) * d_[1] + (z - a[2]) * d_[2]) / float(d_ @ d_), 0, 1)
            p, q2, s = x - a[0] - d_[0] * t, y - a[1] - d_[1] * t, z - a[2] - d_[2] * t
            e = np.sqrt((p * 0.62) ** 2 + (q2 * 1.8) ** 2 + (s * 0.62) ** 2) - 0.095
            sc = e if sc is None else np.minimum(sc, e)
        yield np.minimum(sc * 0.55, ball(x + 1.88, y - 0.42, z + 0.15, 0.13)), YARN
        yield least((stick(x, y, z, (-1.60, 1.16 + kn, -0.10), (-1.26, 0.94, -0.06), 0.014), stick(x, y, z, (-1.16, 1.16 - kn, -0.10), (-1.50, 0.94, -0.06), 0.014))), NEEDLE
        bx, by = np.abs(x - 0.50), y - 0.41
        yield np.maximum(np.maximum(np.abs(by - 0.30 * (z - 0.62) - 0.10 * np.sin(np.clip(bx * 9, 0, 3.1))) - 0.022, bx - 0.24), np.abs(z - 0.62) - 0.15) * 0.8, BOOK
        # lanterns and pumpkins
        lx, lz = np.abs(u) - 0.72, z - 0.14
        yield np.minimum(box(lx, y - 1.66, lz, 0.075, 0.105, 0.075, 0.02), 9), LAMP
        yield np.minimum(np.minimum(box(lx, y - 1.80, lz, 0.10, 0.03, 0.10), box(lx, y - 1.54, lz, 0.09, 0.02, 0.09)), box(lx, y - 1.95, lz + 0.05, 0.015, 0.14, 0.015)), ROPE
        pk = ((1.35, 0.95, 0.27), (1.85, 0.75, 0.20), (2.65, 0.6, 0.33), (-3.1, 0.5, 0.36), (4.3, 0.9, 0.36), (-4.6, 1.0, 0.30))
        yield least(ball(x - a, y - r * 0.55, z - c_, r, r * 0.78, r) + 0.02 * np.cos(np.arctan2(z - c_, x - a) * 10) for a, c_, r in pk) * 0.85, GOURD
        yield least(stick(x, y, z, (a, r * 1.2, c_), (a + 0.05, r * 1.65, c_), 0.03) for a, c_, r in pk), STEM
        # a bare tree, a fence with gaps
        tr = [((3.3, -0.2, -1.6), (3.5, 1.7, -1.6), 0.20, 0.13), ((3.5, 1.7, -1.6), (3.1, 2.9, -1.6), 0.12, 0.06), ((3.5, 1.7, -1.6), (4.3, 2.8, -1.6), 0.11, 0.05), ((3.1, 2.9, -1.6), (2.65, 3.45, -1.6), 0.06, 0.02), ((3.1, 2.9, -1.6), (3.35, 3.8, -1.6), 0.06, 0.02), ((4.3, 2.8, -1.6), (4.2, 3.7, -1.6), 0.05, 0.02), ((4.3, 2.8, -1.6), (5.1, 3.2, -1.6), 0.05, 0.02),
              ((-3.9, -0.2, -2.2), (-3.7, 2.1, -2.2), 0.20, 0.12), ((-3.7, 2.1, -2.2), (-4.5, 3.4, -2.2), 0.11, 0.04), ((-3.7, 2.1, -2.2), (-3.1, 3.5, -2.2), 0.10, 0.04), ((-3.1, 3.5, -2.2), (-3.35, 4.3, -2.2), 0.04, 0.02), ((-4.5, 3.4, -2.2), (-5.3, 3.9, -2.2), 0.04, 0.02)]
        yield least(stick(x, y, z, a, b, p, q3) for a, b, p, q3 in tr), TREE
        kf = np.round(x / 0.34)
        tall = 0.62 + 0.14 * chance(kf, 3.0)
        f = np.maximum(box(x - kf * 0.34 - 0.03 * np.sin(kf * 5) * y, y - tall / 2, z - 0.05, 0.055, tall / 2, 0.02), (np.abs(x - kf * 0.34) + y - tall - 0.02) * 0.7)
        f = np.minimum(f, box(x, y - 0.40, z - 0.02, 9, 0.03, 0.02))
        yield np.maximum(f, np.maximum(2.6 - np.abs(x + 0.2), -9)), FENCE
    return parts


GH = ((-1.38, 0.62, -0.42, 0.98), (0.50, 0.20, 0.30, 0.86), (1.45, 0.66, -0.45, 0.88))
WINS = ((-1.38, 1.36, 0.30, 0.40), (1.42, 1.36, 0.30, 0.40), (-1.30, 2.95, 0.22, 0.30), (0.62, 2.95, 0.22, 0.30), (-0.95, 3.95, 0.20, 0.27), (0.75, 3.85, 0.17, 0.17))


def surface(p, n, m):
    x, y, z = p.T
    cols = ["#5A7A4C", "#8A80B0", "#E4DCEC", "#54486E", "#C85A48", "#8C6A5A", "#F8F8FF", "#3E9C98", "#F0D8A0", "#A85070", "#3A3448", "#FFD890", "#F08A34", "#6A8A44", "#584858", "#B8AEC8", "#8A5C40", "#FFFFFF"]
    base = np.stack([rgb(c) for c in cols])[m].copy()
    emit = np.zeros_like(base)
    put = lambda on, c: np.where(on[:, None], rgb(c), base)
    g = m == GROUND
    c = mix(rgb("#3E6440"), rgb("#8AA458"), rough(x * 3, z * 3)) * (0.75 + 0.42 * chance(np.floor(x * 15), np.floor(z * 8)))[:, None]
    way = (np.abs(x + 0.05 + 0.12 * np.sin(z * 1.4)) < 0.50 + 0.09 * z + 0.2 * (rough(x * 3, z * 3) - 0.5)) & (z > 0.3)
    c = np.where(way[:, None], rgb("#A8988C") * (0.62 + 0.5 * chance(np.floor(x * 3.4 + 0.5 * (np.floor(z * 3) % 2)), np.floor(z * 3)))[:, None], c)
    lf = chance(np.floor(x * 9), np.floor(z * 6), 5.0)
    c = np.where((lf < 0.06)[:, None], np.stack([rgb(q) for q in ("#E8883A", "#C8502E", "#E8B83E")])[(lf * 990).astype(int) % 3], c)
    base = np.where(g[:, None], c, base)
    b = m == BOARD
    base = np.where(b[:, None], base * (0.80 + 0.28 * chance(np.floor(y / 0.14), np.floor(x * 0.7)))[:, None] * np.where(np.modf(np.abs(y / 0.14))[0] < 0.17, 0.66, 1)[:, None], base)
    r = m == ROOF
    j = np.floor(y / 0.13)
    base = np.where(r[:, None], base * (0.66 + 0.5 * chance(np.floor(x / 0.17 + 0.5 * (j % 2)), j))[:, None], base)
    w_ = (m == PORCH) | (m == SEAT) | (m == FENCE) | (m == TREE)
    base = np.where(w_[:, None], base * (0.70 + 0.5 * rough(x * 8, y * 8, z * 8))[:, None], base)
    u = x + 0.10 - 0.05 * np.sin(y * 1.1)
    front = b & (n[:, 2] > 0.6)
    lit = 1.05 if NIGHT else 0.0
    for i, (a, h, hw, hh) in enumerate(WINS):
        q = np.maximum(np.abs(u - a) - hw, np.abs(y - h) - hh)
        base = put(front & (q < 0.055), "#E4DCEC")
        gl = front & (q < 0)
        bar = gl & ((np.abs(u - a) < 0.018) | (np.abs(y - h - 0.08) < 0.018))
        base = put(gl & ~bar, "#7A98B8" if not NIGHT else "#6A4630")
        warm = 0.78 + 0.45 * np.exp(-((u - a) ** 2 + (y - h + 0.1) ** 2) * 9)
        glow = rgb("#FFC060")
        if i == 4:                                               # the smallest one looks out
            gy = y - h + 0.10
            boo = gl & (np.hypot(u - a, np.clip(gy, 0, 1)) < 0.125)
            hole = boo & ((np.hypot(np.abs(u - a) - 0.045, gy - 0.02) < 0.026))
            base = np.where(boo[:, None], np.where(hole[:, None], rgb("#2A2438"), rgb("#FFFFFF")), base)
            gl &= ~boo
            bar &= ~boo
        emit = np.where((gl & ~bar)[:, None], glow * (warm * lit * (1.0 if i != 2 else 0.0))[:, None], emit)
    d = m == DOOR
    pane = d & (np.hypot(u - 0.02, (y - 1.42) * 0.9) < 0.19)
    base = put(d & (np.hypot(u - 0.27, y - 1.0) < 0.035), "#FFD860")
    base = put(pane, "#7A98B8")
    emit = np.where((pane & (np.abs(u - 0.02) > 0.015))[:, None], glow * lit, emit)
    s = m == GHOST
    base = np.where(s[:, None], mix(rgb("#D8D4F0"), rgb("#FFFFFF"), np.clip((y - 0.2) * 1.0, 0, 1)), base)
    for i, (a, b0, c0, k) in enumerate(GH):                      # faces
        X, Y = (x - a) / k, (y - b0) / k
        on = s & (np.abs(X) < 0.30) & (Y > 0.38) & (Y < 0.85) & (n[:, 2] > 0.2) & (z > c0 - 0.3)
        if i == 1:                                               # it reads
            eye = on & (np.abs(Y - 0.545 + (np.abs(X) - 0.085) ** 2 * -9) < 0.022) & (np.abs(np.abs(X) - 0.085) < 0.045)
        elif i == 2:                                             # it is so happy that its eyes are shut
            eye = on & (np.abs(Y - 0.60 + (np.abs(X) - 0.085) ** 2 * 14) < 0.022) & (np.abs(np.abs(X) - 0.085) < 0.050)
        else:
            eye = on & (np.hypot(np.abs(X) - 0.085, (Y - 0.57) * 0.8) < 0.040)
        base = put(eye, "#2A2438")
        base = put(on & (np.hypot(np.abs(X) - 0.155, (Y - 0.50) * 1.3) < 0.036), "#F8A8B8")
        base = put(on & (np.hypot(X, Y - 0.485) < 0.026), "#2A2438")
    base = np.where((s & NIGHT)[:, None], base * 1.35, base)
    ya = m == YARN
    along = x * 5.2 + z * 3.2 + y * 4
    base = np.where((ya & (np.modf(np.abs(along + 30))[0] < 0.5))[:, None], rgb("#FFF2DC"), base)
    base = np.where(ya[:, None], base * (0.82 + 0.3 * (np.modf(np.abs(along * 6 + 30))[0] < 0.5))[:, None], base)
    bk = (m == BOOK) & (n[:, 1] > 0.3) & (np.abs(x - 0.50) < 0.215)
    base = put(bk, "#FFF6E0")
    base = put(bk & (np.modf(np.abs(z * 26))[0] < 0.4) & (np.abs(np.abs(x - 0.50) - 0.11) < 0.07), "#A89C94")
    o_ = m == GOURD
    base = np.where(o_[:, None], base * (0.85 + 0.25 * rough(x * 5, y * 5, z * 5))[:, None], base)
    emit = np.where((m == LAMP)[:, None], rgb("#FFD080") * (1.35 if NIGHT else 0.0), emit)
    if not NIGHT:
        base = base * 0.76
    return dict(base=base, emit=emit, thin=s * 0.5)


LAMPS_ = [((-0.72, 1.6, 0.45), "#FFB858", 1.35), ((0.72, 1.6, 0.45), "#FFB858", 1.35), ((-1.4, 1.5, -0.2), "#FFB858", 0.8), ((1.4, 1.5, -0.2), "#FFB858", 0.8)]
BOXES = [((-8.6, -0.3, -3.7), (8.6, 5.7, 1.6)), ((-8.6, -0.3, 1.5), (8.6, 0.3, 8.0))]


def back(o, d):
    x, y, ok = far_away(d)
    out = []
    for k, (t, c) in enumerate(((9, "#5E5494"), (5.0, "#463E78"), (1.5, "#322C5C"))):
        w = (26, 18, 11)[k]
        line = t + (6, 4, 3)[k] * (rough(x / w + k * 7 + 5, k * 3.0, 0.0, 3) - 0.5) * 2 + (1.8 * np.abs(np.modf(np.abs(x / (1.7 + 0.5 * k)) + k)[0] - 0.5) * -2 + 1.8 if k else 0)
        out.append((far(c) * (0.88 + 0.24 * rough(x * 0.35, y * 0.7 + k))[:, None], ok & (y < line)))
    return layer(out)


def one(k):
    scene = Scene(house(k / N), surface, BOXES, fade([(0, "#8A6AA8"), (0.3, "#4E4690"), (1, "#181C50")]), sun=(-0.50, 0.60, 0.62), warm="#C0C4FF", bright=0.72, cool="#6A68C4", dim=0.62, lamps=LAMPS_, airy=(LAMP, ROPE, NEEDLE))
    return shot.take(scene, back, SHARP)[:2]


def bats():                                                      # on their way to somewhere
    layers, C = [], shot.cell
    BAT = [["x.......x", "xx.x.x.xx", "xxxxxxxxx", ".x.xxx.x.", "....x...."], [".........", "...x.x...", ".xxxxxxx.", "xx.xxx.xx", "x...x...x"]]
    for i in range(3):
        for j in (0, 1):
            layers.append(pixels(BAT[j], {"x": "#1E1A3C" if NIGHT else "#5A4E78"}, C, 0.3, shot.at, (0, -214 + 13 * i), moves=[move("x", 24, 470, -470, phase=round(0.33 * i + 0.1, 2), ease="line"), move("y", 3, -5, 6, -5, phase=0.3 * i), move("alpha", 0.375, *(((0, 1), (0.5, 0), (1, 1)) if j == 0 else ((0, 0), (0.5, 1), (1, 0))), ease="step")]))
    return layers


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as pool:
        takes = list(pool.map(one, range(N)))
    pic, cover = takes[0]
    mask = cover > 0.5
    frames = [(p, (np.abs(p - pic).max(-1) > 0.045) & (a > 0.5)) for p, a in takes[1:]]
    sheet = Sheet([(pic, mask), *frames], 90)
    C = shot.cell
    STARS = len(stars(90, 12, 0.36)) if NIGHT else 0
    layers = [*(stars(90, 12, 0.36) if NIGHT else []), *shot.cut(sheet, sheet.rows(pic, mask), 0.4)]
    layers = layers[:STARS] + bats() + layers[STARS:]                # behind the house
    for k, (p, m) in enumerate(frames, 1):
        layers += shot.cut(sheet, sheet.rows(p, m), 0.42, moves=[move("alpha", 3, (0, 0), (k / N, 1), *([((k + 1) / N, 0)] if k + 1 < N else []), (1, 0 if k + 1 < N else 1), ease="step")])
    if NIGHT:
        layers += halo(shot.at, [(*shot.spot(-0.72 - 0.05, 1.66, 0.2), 70), (*shot.spot(0.72 - 0.05, 1.66, 0.2), 70)], "#FFB860", 0.26, every=6, levels=4)
    for i in range(9 if NIGHT else 0):
        a, b = -165 + 330 * float(chance(i, 1.0)), 34 - 70 * float(chance(i, 2.0))
        layers.append(pixels(["x"] if i % 3 else [".x.", "xxx", ".x."], {"x": "#C8FFB0"}, C, 0.6, shot.at, (round(a, 1), round(b, 1)), moves=[move("y", (8, 12)[i % 2], 6, -12, 6, phase=i * 0.618 % 1), move("x", 12, -10, 12, -10, phase=i * 0.37 % 1), move("alpha", (4, 6, 8)[i % 3], 0, 0.95, 0, phase=i * 0.29 % 1)], _glow="fire"))
    write(__file__, layers + [shot.under("#2E3E3C" if NIGHT else "#6A8A54")], ["#0E1240", "#26266A", "#4A4490", "#8A6AA8"], [0, 0.34, 0.58, 0.80], L, still=2)
