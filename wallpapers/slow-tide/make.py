"""Writes live.json: Seven waves of silk in soft colors pass through each other; a small boat rides on one of them and once in a while a whale shows its tail. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and True)
far = lambda c: c if kit.MOOD != "day" else np.maximum(c - V(0.05, 0.08, 0.10), 0) / V(3.4, 3.1, 2.3)     # picture() lights up by day what is far away
from rooms import *
from rooms import changed, showing
from world import Tree, together_trees, leaf_colors, smoke
L = 24
def takes_turns(every, n, q, phase=0.0):
    """Picture q of n shows in its part of the time."""
    k = [(0, 1), (1 / n, 0), (1, 0)] if q == 0 else [(0, 0), (1 - 1 / n, 1), (1, 1)] if q == n - 1 else [(0, 0), (q / n, 1), ((q + 1) / n, 0), (1, 0)]
    return move("alpha", every, *k, phase=phase, ease="step")


def played(every, order, q):
    """Picture q shows whenever it comes in the list `order`, which fills the whole time."""
    ks, last = [], None
    for i, w in enumerate(order):
        on = 1 if w == q else 0
        if on != last:
            ks.append((round(i / len(order), 4), on))
            last = on
    return move("alpha", every, *ks, (1, last), ease="step")


def common(rows):
    """What several pictures share, and what is left of each."""
    same = ["".join(c[0] if len(set(c)) == 1 else "." for c in zip(*r)) for r in zip(*rows)]
    return same, [["".join("." if s != "." else c for c, s in zip(a, b)) for a, b in zip(r, same)] for r in rows]


AT = (0.5, 0.40)
C, W = 5 / 3, 252
TW = round(W * C, 3)
SKY_ = fade([(0, "#FFE0C0"), (1, "#F8C8A8")]) if DAY else fade([(0, "#6A5098"), (1, "#141A4C")])
COLS = [("#FFD2AE", "#F6B08E", "#E09088"), ("#FBB4A6", "#EE9294", "#CC7088"), ("#E8A0B4", "#CE7C9C", "#A85C8C"), ("#C890C0", "#A468A2", "#804C8E"),
        ("#9C80C4", "#7456A0", "#573E88"), ("#7070BA", "#4A4488", "#383272"), ("#5058A0", "#2C3268", "#222654")]
if not DAY:
    COLS = [("#6C78C0", "#4A5298", "#383E80"), ("#5E70B8", "#404C90", "#303A78"), ("#4C68AC", "#344684", "#28346C"), ("#3E609E", "#2A4078", "#203060"),
            ("#345690", "#223868", "#1A2A54"), ("#2A4A80", "#1A2E58", "#142246"), ("#20406E", "#142448", "#0E1A38")]
# where each wave lies, how high it swings, how it is shifted, how long it takes for one width and which way
WAVES = [(18, 26, 0.0, 24, 1), (78, 24, 2.2, 24, -1), (140, 25, 4.0, 24, 1), (204, 23, 0.9, 24, -1), (268, 24, 3.1, 12, 1), (334, 22, 5.0, 24, -1), (396, 20, 1.6, 12, 1)]
BOB = [(24, 5), (12, 4), (24, 6), (12, 5), (24, 5), (12, 5), (24, 4)]


def crest(k, u):
    """The upper edge of wave k in units, at u of its width."""
    _, a, s, _, _ = WAVES[k]
    return a * np.sin(2 * np.pi * u + s) + 0.30 * a * np.sin(4 * np.pi * u + 2.1 * s + 1)


def silk(k, high=92, top=24):
    """One wave as a picture whose ends meet: folds that follow its edge, and a bright seam."""
    y, x = np.mgrid[0:high, 0:W].astype(F)
    u = (x + 0.5) / W
    s = y - top - crest(k, u) / C                                   # how far below the edge
    a = u * 2 * np.pi
    R = 2.2
    q = rough(np.cos(a) * R + k * 5, np.sin(a) * R, s * 0.030, 4)
    f = rough(np.cos(a) * R * 3 + k * 5, np.sin(a) * R * 3, s * 0.16, 3)
    t = s + 26 * (q - 0.5) + 3.0 * np.sin(a * 2 + k)
    fold = 0.5 + 0.5 * np.sin(t * 0.36 / (1 + s.clip(0, 99) * 0.010))
    fold = np.clip(fold, 0, 1) ** 1.6
    # the side of the wave that looks at the sun is brighter
    lean = np.cos(2 * np.pi * u + WAVES[k][2]) * 0.16
    v = 0.52 + 0.40 * (fold - 0.42) * np.clip(1.15 - s / 80, 0.35, 1) + lean + 0.22 * (f - 0.5) + 0.42 * np.exp(-np.clip(s, 0, 99) / 7) - 0.0040 * s
    hi, mi, lo = (rgb(c) for c in COLS[k])
    c = np.where((v > 0.5)[..., None], mix(mi, hi, (v - 0.5) * 2), mix(lo, mi, v * 2))
    c = c * np.where((s < 1.1)[..., None], 1.28, 1.0)
    glit = (chance(x, y, k + 3.0) > 0.985) & (fold > 0.80) & (s > 3)
    c = np.where(glit[..., None], np.minimum(c * 1.5 + 0.06, 1), c)
    return np.clip(c, 0, 1) ** (1 / 2.2), s >= 0


# ---- a little boat with two sails
HULL, SAIL, SAIL2, MAST, TRIM = range(5)
def boat(x, y, z):
    t = np.clip((x + 1.0) / 2.0, 0, 1)
    w = 0.34 * np.sin(np.pi * np.clip(t * 0.92 + 0.06, 0, 1)) ** 0.6
    d = np.maximum(np.maximum(np.sqrt((z / np.maximum(w, 0.02)) ** 2 + (np.minimum(y - 0.36 - 0.10 * x * x, 0) / 0.42) ** 2) - 1, 0) * 0.2 - 0.01, np.maximum(y - 0.36 - 0.10 * x * x, np.abs(x) - 1.02))
    yield d * 0.6, HULL
    yield np.maximum(np.abs(y - 0.36 - 0.10 * x * x) - 0.03, np.maximum(np.abs(np.abs(z) - w) - 0.03, np.abs(x) - 1.0)) * 0.6, TRIM
    yield stick(x, y, z, (0.10, 0.2, 0), (0.10, 2.65, 0), 0.028), MAST
    b = z - 0.16 * np.sin(np.clip((y - 0.5) / 2, 0, 1) * np.pi)
    m = np.maximum(np.maximum(-(x - 0.02), 0), 0)
    main = np.maximum(np.maximum(x - 0.03, 0.62 - y), (-x) * 0.88 + (y - 2.55) * 0.47)
    yield np.maximum(main, np.abs(b) - 0.018) * 0.7, SAIL
    jib = np.maximum(np.maximum(0.18 - x, 0.58 - y), x * 0.90 + (y - 2.35) * 0.45 - 0.16)
    yield np.maximum(jib, np.abs(b) - 0.018) * 0.7, SAIL2
def boatpaint(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#C85A50", "#FFF6E6", "#FFE0B8", "#8A5A40", "#FFF0DC")])[m].copy()
    t = m == HULL
    base[t & (y < 0.10)] = rgb("#5A3A5A")
    t = m == SAIL
    base[t & (np.abs(np.modf(np.abs((y + 0.1) * 2.6))[0] - 0.5) < 0.045)] = rgb("#E8C8A8")
    base[t & (y > 1.25) & (y < 1.52)] = rgb("#E8786A")
    emit = np.zeros_like(base)
    return dict(base=base, emit=emit, gloss=np.full(len(p), 0.08), thin=np.where((m == SAIL) | (m == SAIL2), 0.5, 0))
LIGHT = dict(sun=(-0.45, 0.55, 0.72), warm="#FFE8C8" if DAY else "#B0BCF8", bright=1.10 if DAY else 0.62, cool="#C8A8D8" if DAY else "#5868C0", dim=0.72)
bs = Shot(AT, (0, 1.4, 16), 0, 15, 44, 8, wide=44)
bp, bc, _ = bs.take(Scene(boat, boatpaint, [((-1.2, -0.3, -0.5), (1.2, 2.8, 0.5))], SKY_, lamps=[] if DAY else [((0.6, 1.0, 1.0), "#FFB860", 0.9)], **LIGHT), None, 4)
# ---- the tail of a whale
def fluke(x, y, z):
    s = np.abs(x)
    a = ball(s - 0.62, y - 1.36 - 0.42 * s + 0.20, z, 0.70, 0.20, 0.10)
    stem = np.maximum(np.hypot(x, z) - (0.13 + 0.16 * np.clip(1.25 - y, 0, 1.6) ** 1.4), np.maximum(y - 1.35, -y - 2.2))
    n_ = np.maximum(a, -(np.hypot(x, (y - 1.86)) - 0.26))
    yield melt(n_ * 0.7, stem * 0.7, 0.18), 0
fs = Shot(AT, (0, 1.0, 14), 0, 15, 34, 34, wide=48)
fp, fc, _ = fs.take(Scene(fluke, lambda p, n, m: dict(base=mix(rgb("#4A5A88"), rgb("#7A8AB8"), rough(p[:, 0] * 5, p[:, 1] * 5, 0.0, 3)), gloss=np.full(len(p), 0.4)), [((-1.5, -2.3, -0.6), (1.5, 2.2, 0.6))], SKY_, **LIGHT), None, 4)

toys = Sheet([(bp, bc > 0.5)], 26)
tail = Sheet([(fp, fc > 0.5)], 14)
kit.OWN.update([*toys.ink.values(), *tail.ink.values()])

# ---- the sun, or the moon, with rings of light in dots
def ring(r, colors, n_):
    y, x = np.mgrid[0:n_, 0:n_].astype(F)
    q = np.hypot(x - n_ / 2 + 0.5, y - n_ / 2 + 0.5)
    bay_ = np.tile(BAYER, (n_ // 4 + 1, n_ // 4 + 1))[:n_, :n_] + 0.5
    on = (q < r) | (bay_ < np.clip(1 - (q - r) / (n_ / 2 - r), 0, 1) ** 1.6 * 0.42)
    c = np.where((q < r)[..., None], mix(rgb(colors[0]), rgb(colors[1]), np.clip((y - n_ / 2 + r) / (2 * r), 0, 1)), rgb(colors[2]))
    if not DAY:
        c = np.where(((q < r) & (rough(x * 0.10, y * 0.10, 3.0, 3) > 0.56))[..., None], c * 0.84, c)
    return np.clip(c, 0, 1) ** (1 / 2.2), on
sp_, so = ring(27, ("#FFFBEA", "#FFE6B0", "#FFEBC8") if DAY else ("#FFFDF4", "#E0E4FF", "#7078B8"), 104)
suns = Sheet([(sp_, so)], 14)
kit.OWN.update(suns.ink.values())
layers = [] if DAY else [*stars(60, 8, 0.36)]
layers.append(lone(suns.rows(sp_, so), suns.ink, C, 0.03, AT, (22, -14), moves=[move("y", 24, 3, -3, 3)]))
if DAY:                                                            # three birds far away
    kit.OWN.add("#C07A78")
    for i in range(3):
        way = along(24, lambda t, i=i: (round(-60 + i * 21 + 46 * math.sin(2 * math.pi * t), 1), round(-36 + (i % 2) * 11 + 9 * math.sin(4 * math.pi * t + i), 1)), 24, turn=False)
        for q, r in enumerate((["x.....x", ".xx.xx.", "...x..."], ["..x.x..", ".x.x.x.", "x.....x"])):
            layers.append(pixels(r, {"x": "#C07A78"}, 1.4, 0.04, AT, moves=[*way, dict(takes_turns(1.0, 2, q), phase=i * 0.3)]))
for k, (y0, a, s, every, way) in enumerate(WAVES):
    p, on = silk(k)
    sh = Sheet([(p, on)], 26)
    kit.OWN.update(sh.ink.values())
    be, by = BOB[k]
    if k == 3:
        # the boat stands still while the wave runs below it: up and down, and leaning, just as the edge does there
        X = -52
        def ride(t, k=2):
            y0, a, s, every, way = WAVES[k]
            u = (X / TW - way * t * L / every) % 1
            e = 0.012
            h = crest(k, u) + BOB[k][1] * math.cos(2 * math.pi * t * L / BOB[k][0])
            return float(y0 + h), float(math.degrees(math.atan2(crest(k, u + e) - crest(k, u - e), 2 * e * TW)))
        N_ = 48
        layers.append(lone(toys.rows(bp, bc > 0.5), toys.ink, C, 0.10 + 0.08 * 3, AT, (X, 0), (0.5, 44 / 52),
                           moves=[move("y", L, *[round(ride(i % N_ / N_)[0] + 5, 1) for i in range(N_ + 1)]), move("turn", L, *[round(ride(i % N_ / N_)[1] * 0.8, 1) for i in range(N_ + 1)])]))
    if k == 5:                                                     # the tail comes up between the fifth and the sixth wave, waves once and goes down
        layers.append(lone(tail.rows(fp, fc > 0.5), tail.ink, C * 1.15, 0.10 + 0.08 * 4.6, AT, (86, 0), (0.5, 34 / 68),
                           moves=[move("y", L, (0, 420), (0.40, 420), (0.47, 306), (0.54, 298), (0.63, 420), (1, 420)), move("turn", L, (0, -16), (0.40, -16), (0.47, -6), (0.50, 5), (0.54, 2), (0.62, 20), (1, -16))]))
    layers += [dict(l) for l in sh.tile(sh.rows(p, on), C, round(0.10 + 0.08 * k, 2), AT, (0, y0), (0.5, 24 / 92), moves=[move("x", every, 0, way * TW, ease="line"), move("y", be, by, -by, by)])]
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(p[-6:].reshape(-1, 3), 0))
kit.OWN.add(low)
layers.append(path(rect(-2000, 0, 4000, 900), low, 0.6, AT, (0, 396 + 60 * C)))
GR = ["#FFE4C8", "#FFDDBC", "#FCD0B0"] if DAY else ["#10163C", "#1C2458", "#38407C"]
kit.OWN.update(GR)
write(__file__, fit(layers), GR, [0, 0.25, 0.48], L, still=11.6)
