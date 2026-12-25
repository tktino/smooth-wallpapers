"""Writes live.json: a desk at an open window; folded paper birds bring the evening mail. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *

NIGHT = kit.MOOD != "day"
L = 24
shot = Shot((0.5, 0.80), (0, 3.2, 13), 0, 38, 205, 95)
TABLE, WALL, FRAME, SKY_, PAPER, WAXSEAL, INK, PLANT, POT, CLOTH, BRASS, WAX, CRANE = range(13)
MAIL = [(-1.35, 0.95, -14, 0), (-0.75, 1.55, 9, 1), (0.55, 1.35, -7, 2), (1.55, 1.05, 16, 0)]


def bird(x, y, z, s):
    """A folded crane that stands: body, neck, tail and two flat wings."""
    x, y, z = x / s, y / s, z / s
    q = np.abs(z)
    body = np.maximum(np.abs(x) * 0.55 + np.abs(y - 0.30) * 0.85 + q * 0.75 - 0.24, 0.02 - y)
    neck = np.maximum(np.abs((x - 0.28) * 0.88 - (y - 0.42) * 0.47) - 0.055 * (1.05 - y), np.maximum(np.maximum(0.2 - y, y - 0.98), q - 0.05 - 0.05 * (1 - y)))
    head = np.maximum(np.abs((x - 0.67) * 0.45 + (y - 0.90) * 0.9) - 0.045, np.maximum(np.abs(x - 0.67) - 0.14, q - 0.035))
    tail_ = np.maximum(np.abs((x + 0.42) * 0.80 + (y - 0.55) * 0.6) - 0.05 * (1.2 - y), np.maximum(np.maximum(0.2 - y, y - 0.92), q - 0.045))
    wing = np.maximum(np.abs(y - 0.42 - q * 0.62) - 0.022, np.maximum(q - 0.92, np.abs(x + 0.02 + q * 0.10) - 0.34 * (1 - q * 0.86)))
    return np.min([body, neck, head, tail_, wing * 0.7], 0) * s * 0.7


def parts(x, y, z):
    yield np.maximum(y, z - 6.4), TABLE
    wall_ = z + 1.6
    win = np.maximum(np.abs(x) - 1.95, np.abs(y - 1.95) - 1.55)
    yield np.maximum(wall_, -np.maximum(win, -0.4 - wall_)), WALL
    yield z + 1.98, SKY_
    f = np.maximum(np.abs(win - 0.05) - 0.10, np.abs(z + 1.55) - 0.12)
    f = np.minimum(f, box(x, y - 0.36, z + 1.32, 2.25, 0.05, 0.34, 0.02))
    for s in (-1, 1):                                            # the two sashes stand open to the room
        X, Z = spin(x - s * 1.95, z + 1.45, -s * 68)
        X = -s * X
        e = np.maximum(box(X - 0.95, y - 1.95, Z, 0.95, 1.50, 0.045), -np.maximum(np.maximum(np.abs(np.abs(X - 0.95) - 0.44) - 0.38, np.abs(np.abs(y - 1.95) - 0.72) - 0.64), -9))
        f = np.minimum(f, e)
    yield f, FRAME
    d, w = None, None
    for a, b, g, _ in MAIL:                                      # letters with seals
        X, Z = spin(x - a, z - b, g)
        e = box(X, y - 0.02, Z, 0.46, 0.02, 0.29)
        d = e if d is None else np.minimum(d, e)
        e = tube(np.hypot(X, Z - 0.03), y - 0.05, 0.085, 0.03, 0.02)
        w = e if w is None else np.minimum(w, e)
    X, Z = spin(x + 2.6, z - 0.9, 12)
    d = np.minimum(d, box(X, y - 0.16, Z, 0.44, 0.16, 0.30, 0.01))
    yield d, PAPER
    yield w, WAXSEAL
    yield np.minimum(box(np.abs(X) - 0.0, y - 0.16, Z, 0.045, 0.172, 0.31), box(X, y - 0.16, Z, 0.45, 0.172, 0.045)), WAXSEAL
    r = np.hypot(x - 2.45, z - 0.55)
    yield turned(r, y, [(0, 0.30), (0.32, 0.32), (0.44, 0.13), (0.56, 0.16)], False), INK
    t = np.clip((y - 0.45) / 1.35, 0, 1)
    yield np.maximum(np.maximum(np.abs(x - 2.45 - 0.45 * t - 0.12 * t * t) - 0.15 * np.sin(np.clip(t * 1.2 - 0.2, 0, 1) * 3.14) ** 0.6 - 0.012, np.abs(z - 0.55) - 0.02), np.maximum(0.4 - y, y - 1.8)) * 0.6, PAPER
    yield candle(x, y, z, (-2.05, 0.10, 0.25), 0.72, 0.12), WAX
    r = np.hypot(x + 2.05, z - 0.25)
    yield np.minimum(turned(r, y, [(0, 0.34), (0.05, 0.36), (0.09, 0.30), (0.11, 0.16)], False), stick(x, y, z, (-2.05, 0.8, 0.25), (-2.05, 0.91, 0.25), 0.012)), BRASS
    X, Z = spin(x - 0.05, z - 0.45, 24)
    yield bird(X, y - 0.0, Z, 1.05), CRANE
    X, Z = spin(x - 1.25, z + 1.30, 160)
    yield bird(X, y - 0.41, Z, 0.55), CRANE
    # ivy over the window, a pot on the sill
    r = np.hypot(x + 1.35, z + 1.25)
    yield turned(r, y - 0.41, [(0, 0.17), (0.30, 0.24), (0.36, 0.24)], False), POT
    b = ball(x + 1.35, y - 1.0, z + 1.25, 0.36, 0.34, 0.30) + 0.30 * (rough(x * 8, y * 8, z * 8, 3) - 0.5)
    v = np.abs(y - 3.72 + 0.22 * np.sin(x * 2.2) + 0.10 * np.sin(x * 5)) - 0.10
    v = np.minimum(v, np.maximum(np.abs(np.abs(x) - 2.35 - 0.10 * np.sin(y * 3)) - 0.10 * np.clip(y - 1.6, 0, 1), 1.6 - y))
    v = np.maximum(np.maximum(v, np.maximum(np.abs(z + 1.50) - 0.12, y - 3.95)), np.abs(x) - 2.8) + 0.26 * (rough(x * 7, y * 7, z * 7, 3) - 0.42)
    yield np.minimum(b, v) * 0.6, PLANT


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#8A5636", "#6A4E3E", "#F0E4D0", "#1A2460", "#F8EED8", "#C8303C", "#2A3050", "#4A9A52", "#C06A44", "#8A3450", "#D8A040", "#FFF2D8", "#FFFFFF")])[m].copy()
    emit = np.zeros_like(base)
    t = m == TABLE
    base = np.where(t[:, None], base * (planks(z, x, 0.62, 3.2) * (0.8 + 0.3 * rough(x * 2, z * 8)))[:, None], base)
    w = m == WALL
    base = np.where(w[:, None], base * (2.4 if NIGHT else 3.6) * (0.86 + 0.25 * rough(x * 2.4, y * 2.4, z * 2) + 0.06 * rough(x * 13, y * 13))[:, None], base)
    base = np.where((m == FRAME)[:, None], base * (0.86 + 0.2 * rough(x * 2, y * 9, z * 9))[:, None], base)
    s = m == SKY_
    if NIGHT:
        moon_ = np.hypot(x + 0.75, y - 2.55)
        c = mix(rgb("#7A5AA8"), rgb("#141C54"), (y - 0.6) / 2.2)
        c = c + rgb("#A8B0FF") * (0.5 * np.exp(-np.clip(moon_ - 0.42, 0, 9) * 2.4))[:, None]
        c = np.where((moon_ < 0.42)[:, None], rgb("#FFF6D8") * (0.86 + 0.2 * rough(x * 5, y * 5))[:, None], c)
        c = np.where(((moon_ > 0.5) & (chance(np.floor(x * 16), np.floor(y * 16)) < 0.02))[:, None], rgb("#FFFFFF"), c)
    else:
        c = mix(rgb("#D8EEF8"), rgb("#5AA8E8"), (y - 0.6) / 2.4)
        c = mix(c, rgb("#FFFFFF"), np.clip(rough(x * 1.2, y * 2.4, 0.0) * 5 - 2.5, 0, 0.9))
    for k, (h, col) in enumerate((("#4A4A90", 0) if False else ((1.30, "#4A4A92" if NIGHT else "#9CC8D0"), (1.02, "#34386E" if NIGHT else "#6EAE92"), (0.74, "#22284E" if NIGHT else "#4A8E5E")))):
        top = h + 0.16 * np.sin(x * (1.3 + k) + k * 2) + 0.05 * rough(x * 6, k * 1.0)
        c = np.where((y < top)[:, None], rgb(col), c)
    house = (y < 1.0) & (np.abs(np.modf(np.abs(x * 0.9 + 20.2))[0] - 0.5) < 0.10) & (np.abs(y - 0.88) < 0.06)
    c = np.where((house & NIGHT)[:, None], rgb("#FFC868"), c)
    emit = np.where(s[:, None], c, emit)
    for a, b, g, k in MAIL:                                      # flaps, addresses in a script nobody has to read
        X, Z = spin(x - a, z - b, g)
        o = (m == PAPER) & (np.abs(X) < 0.47) & (np.abs(Z) < 0.30) & (y < 0.06)
        base = np.where(o[:, None], rgb(("#F8EED8", "#F4D8D0", "#D8E8E4")[k]), base)
        flap = o & (np.abs(Z + 0.29 - 0.34 * (1 - np.abs(X) / 0.46)) < 0.018)
        base = np.where(flap[:, None], rgb("#A89070"), base)
    k = m == PAPER
    base = np.where((k & (z < 1.3) & (x < -2.0))[:, None], rgb("#C89A6A") * (0.85 + 0.25 * rough(x * 3, y * 12, z * 12))[:, None], base)
    v = m == PLANT
    kk = chance(np.floor(x * 12), np.floor(y * 12), np.floor(z * 12))
    c = mix(rgb("#2A6E42"), rgb("#8AC85E"), kk)
    c = np.where((kk < 0.10)[:, None], rgb("#FF9AC0"), c)
    base = np.where(v[:, None], c, base)
    q = m == CRANE
    fold = q & (np.abs(np.modf(np.abs(z * 6 + y * 3 + 20))[0] - 0.5) < 0.05)
    c = np.where((z > -0.5)[:, None], rgb("#F2555A"), rgb("#FFD75A"))
    dot_ = q & (np.hypot(np.modf(np.abs(x * 5 + 20))[0] - 0.5, np.modf(np.abs((y + z) * 5 + 20))[0] - 0.5) < 0.16)
    c = np.where(dot_[:, None], rgb("#FFE8C0"), c)
    base = np.where(q[:, None], np.where(fold[:, None], c * 0.75, c), base)
    wax = m == WAX
    emit = np.where(wax[:, None], rgb("#FFB45A") * (0.5 * np.exp(-np.clip(0.82 - y, 0, 2) * 3.2))[:, None], emit)
    return dict(base=base, emit=emit, gloss=t * 0.25 + (m == BRASS) * 0.8 + (m == WAXSEAL) * 0.3, thin=(v | wax | q) * 0.3)


scene = Scene(parts, surface, [((-8.2, -0.02, -2.0), (8.2, 6.9, 6.5))], fade([(0, "#2E2A58"), (1, "#1A1A40")]), sun=(0.30, 0.58, 0.76), warm="#B0B4F0", bright=0.62, cool="#6058A0", dim=0.60, lamps=[((-2.0, 1.3, 0.9), "#FFB04A", 2.8), ((3.6, 2.6, 2.0), "#FFB860", 1.6), ((0.0, 2.2, -1.0), "#A8B8FF", 1.0)])
pic, cover, _ = shot.take(scene)
mask = cover > 0.5
PLAIN_ = plain_wall(pic, mask, 4, 44)
sheet = Sheet([(pic, mask)], 90, (PLAIN_,))
layers = shot.cut(sheet, sheet.rows(pic, mask), 0.4)
fx, fy = shot.spot(-2.05, 0.91, 0.25)
layers += halo(shot.at, [(round(fx, 1), round(fy - 8, 1), 110)], "#FFB45A", 0.34)
layers += burning(shot.at, (round(fx, 1), round(fy + 3, 1)), shot.cell, 0.85, 0.2, 0.45)
UP = ["h..............t", ".hn...w......tt.", "...nn.ww....tt..", ".....nwwb..tt...", "......wwbbbt....", ".......wbbb.....", "........bb......"]
MID = ["h..............t", ".hn..........tt.", "...nn.......tt..", ".....nbbb..tt...", "..wwwwwwbbbt....", "...wwwwwwbb.....", "........bb......"]
LOW = ["h..............t", ".hn..........tt.", "...nn.......tt..", ".....nbbb..tt...", "......wwbbbt....", ".....wwwwbb.....", "....www..b......", "....w..........."]
SET = (("#F2555A", "#FF8A80", "#B8303C"), ("#4AA8E0", "#9AD8FF", "#2A6EA8"), ("#FFC23A", "#FFE79A", "#C88A1E"), ("#F4F0FF", "#FFFFFF", "#B8B0D8"), ("#5AC88A", "#A8F0C0", "#2E8A5A"))
for i, (b, w, t) in enumerate(SET):                              # they come in through the window, make a round and leave again
    y0, ry, rx, big, long = (-196, 15, 104, 1.9, 12) if i == 0 else (-160, 24, 120, 2.1, 24) if i == 1 else (-122, 18, 88, 1.8, 12) if i == 2 else (-182, 26, 78, 1.6, 24) if i == 3 else (-104, 13, 132, 2.3, 24)
    s = 1 if i % 2 else -1
    flip = [r[::-1] for r in UP], [r[::-1] for r in MID], [r[::-1] for r in LOW]
    h = [i * 0.23 % 1 + k / 32 for k in range(33)]
    xs, ys = [rx * math.cos(6.28319 * k) for k in h], [y0 + ry * math.sin(6.28319 * k) - 5 * math.sin(6.28319 * 3 * k) for k in h]
    for way, pics in ((1, flip), (-1, (UP, MID, LOW))):          # it looks where it flies
        on = [1.0 if (-math.sin(6.28319 * (h[k] + 1 / 64)) > 0) == (way > 0) else 0.0 for k in range(32)]
        keys = [(k / 32, v) for k, v in enumerate(on) if k == 0 or on[k - 1] != v]
        for j, f in enumerate((pics[0], pics[1], pics[2], pics[1])):
            beat = long / 24 / 2
            n_ = 24
            seq = []
            for q in range(long * 4):
                v = 1.0 if q % 4 == j and on[int(q / (long * 4) * 32)] else 0.0
                if not seq or seq[-1][1] != v:
                    seq.append((round(q / (long * 4), 4), v))
            if len(seq) > 1:
                layers.append(pixels(f, {"h": t, "n": b, "w": w, "b": b, "t": t}, big, 0.6, shot.at, (0, 0), moves=[move("x", long, *[round(v, 1) for v in xs], ease="line"), move("y", long, *[round(v, 1) for v in ys], ease="line"), move("alpha", long, *seq, (1, seq[-1][1]), ease="step")]))
write(__file__, layers + [shot.under("#2E2028" if NIGHT else "#7A5038")], [PLAIN_, PLAIN_], [0, 1], L, still=1)
