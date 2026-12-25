"""Writes live.json: Paper lanterns float on a lake between dark firs and rise one after another; the water holds their light. By day they drift in the morning mist. Run it after changing anything here, then tools/build.py."""
import math, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "tools"))
import kit
from kit import *
from paint import *
from tale import *
from people import *
from sport import *
from world import clouds as puffs

DAY = kit.MOOD == "day" or (kit.MOOD == "" and False)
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


AT = (0.5, 0.60)
SKY_ = fade([(0, "#F8D8C0"), (0.35, "#E0C8E0"), (1, "#98B0E4")]) if DAY else fade([(0, "#E07A56"), (0.14, "#8A4168"), (0.45, "#3A2560"), (1, "#15143A")])
shot = Shot(AT, (0, 2.6, 16), 0, 27, 108, 192, wide=480)
C = shot.cell
LAND, NEEDLE, TRUNK, PLANK, POSTM, REED, HEAD, STONEM, LAMPM = range(9)
r_ = np.random.RandomState(4)
SPOT = [(-10.8, -7.0, 1.55), (-8.8, -8.6, 1.35), (-7.0, -10.2, 1.2), (-12.8, -8.2, 1.6), (-14.8, -6.8, 1.6), (-5.3, -11.6, 1.0), (9.4, -7.4, 1.5), (11.4, -8.8, 1.6), (7.7, -9.4, 1.25), (6.2, -11.0, 1.05), (13.6, -7.0, 1.6), (15.6, -9.0, 1.6), (4.9, -12.2, 0.9)]
TREES = [Tree(x, z, s, i, "fir", "summer", ground=0.25) for i, (x, z, s) in enumerate(SPOT)]
JET = 1.75                                                         # the jetty


def shore(x, z):
    """Above zero on land: two tongues that reach into the lake."""
    a = 1 - np.sqrt(((x + 12.5) / 9.0) ** 2 + ((z + 9.6) / 5.0) ** 2)
    b = 1 - np.sqrt(((x - 12.8) / 9.4) ** 2 + ((z + 9.8) / 5.0) ** 2)
    return (np.maximum(a, b) + 0.10 * (rough(x * 0.8, z * 0.8, 0.0, 3) - 0.5)) * 3.0


REEDS = [(float(r_.uniform(-2.7, -1.15)), float(r_.uniform(7.0, 9.2)), float(r_.uniform(0.9, 1.7)), float(r_.uniform(-0.22, 0.22))) for _ in range(17)]
def parts(x, y, z):
    s = shore(x, z)
    yield (y - np.clip(s * 0.55, -0.6, 0.34) - 0.05 * rough(x * 1.2, z * 1.2, 0.0, 3)) * 0.7, LAND
    yield together_trees(TREES, "leaf", x, y, z), NEEDLE
    yield together_trees(TREES, "wood", x, y, z), TRUNK
    # a jetty of planks from the right, near us
    X = x - JET
    pl = np.maximum(box(X, y - 0.52, z - 8.6, 0.72, 0.035, 3.7, 0.01), 0.012 - np.abs((z * 3.6 - np.round(z * 3.6)) / 3.6) * 0 - 0.02)
    yield pl, PLANK
    po = np.min([np.maximum(np.hypot(np.abs(X) - 0.70, z - q) - 0.085, np.abs(y - 0.30) - h) for q, h in ((5.1, 0.78), (7.2, 0.45), (9.3, 0.45), (11.4, 0.45))], 0)
    yield po, POSTM
    yield np.min([stick(x, y, z, (a, -0.1, b), (a + l * h, h, b), 0.018, 0.008) for a, b, h, l in REEDS], 0) * 0.9, REED
    yield np.min([stick(x, y, z, (a + l * h * 0.80, h * 0.80, b), (a + l * h * 0.98, h * 0.98, b), 0.048, 0.042) for a, b, h, l in REEDS[::2]], 0) * 0.9, HEAD
    yield np.min([ball(x - u, y - 0.02, z - w, a, a * 0.6, a * 0.8) for u, w, a in ((-2.0, 9.0, 0.36), (-1.5, 9.4, 0.20), (-2.7, 8.4, 0.45), (-5.6, -5.6, 0.6), (5.8, -6.6, 0.5))], 0) + 0.06 * (rough(x * 5, y * 5, z * 5, 2) - 0.5), STONEM


def surface(p, n, m):
    x, y, z = p.T
    base = np.stack([rgb(c) for c in ("#5A8A50", "#2E6A58", "#5A4438", "#A87C54", "#7A5840", "#6A9850", "#7A4A2C", "#7A8094", "#FFC860")])[m].copy()
    t = m == LAND
    base[t] = (mix(rgb("#4A7A48"), rgb("#90B060"), rough(x * 2, y * 2, z * 2, 3)))[t]
    base[t & (y < 0.10)] = rgb("#8A7A68")
    t = m == NEEDLE
    base[t] = leaf_colors(TREES, p, n)[t]
    t = m == PLANK
    i = np.floor(z * 3.6)
    base[t] = (mix(rgb("#7A583C"), rgb("#C89C70"), rough(x * 3, z * 26, i, 3)) * (0.82 + 0.34 * chance(i))[:, None])[t]
    base[t & (np.modf(np.abs(z * 3.6))[0] < 0.10)] *= 0.30
    return dict(base=base, gloss=np.where(m == STONEM, 0.25, 0.03))


def far_back(o, d):
    x, y, ok = far_away(d)
    out = []
    for k, (h, a, w) in enumerate(((5.0, 13.0, 24), (1.5, 7.5, 14))):
        e = h + a * (rough(x / w + 3.1 * k + 6, k * 5.0, 0.0, 5) - 0.25)
        t = rough(x * 0.5 + k, y * 0.9, k, 4)
        c = (("#A8A8D0", "#D0C4DC"), ("#889CB8", "#B0BCC4"))[k] if DAY else (("#4A3070", "#6A4080"), ("#30204E", "#442C62"))[k]
        c = mix(rgb(c[0]), rgb(c[1]), np.clip(t * 1.5 - 0.25, 0, 1))
        c = mix(c, rgb("#F8D8C8" if DAY else "#C0605A"), np.exp(-np.clip(y, 0, 99) / 2.2) * 0.45)       # mist over the water
        out.append((far(c), ok & (y < e) & (y > 0)))
    return layer(out)


LIGHT = dict(sun=(-0.40, 0.55, 0.60), warm="#FFE4C8" if DAY else "#F09890", bright=1.05 if DAY else 0.34, cool="#B0B8E4" if DAY else "#6048A0", dim=0.76 if DAY else 0.56)
pic, cover, wet = shot.take(Scene(parts, surface, [((-22, -0.7, -15), (22, 0.9, 12.4)), ((-17.5, 0.4, -13.4), (17.6, 6.6, -5.6)), ((-3.4, -0.2, 6.4), (-0.6, 2.0, 9.8))], SKY_, water=0.0, ripple=0.5, deep="#5A80A8" if DAY else "#1C1444", lamps=[] if DAY else [((1.6, 1.3, 5.6), "#FFA050", 1.3), ((-2.0, 1.4, 6.4), "#FF9048", 0.9)], **LIGHT), far_back)
mask = cover > 0.5
sheet = Sheet([(pic, mask)], 88)
kit.OWN.update(sheet.ink.values())
layers = [] if DAY else [*stars(90, 8, 0.50)]
layers += shot.cut(sheet, sheet.rows(pic, mask), 0.2)

# ---- a lantern of paper over a ring of bamboo, with a small flame inside
PAPER, RING, FLAME = range(3)
PROF = ([0.0, 0.10, 0.40, 0.80, 1.05, 1.22, 1.28], [0.30, 0.33, 0.43, 0.50, 0.46, 0.28, 0.02])
def lantern(x, y, z):
    r = np.hypot(x, z)
    a = np.arctan2(z, x)
    w = np.interp(y, *PROF) * (1 - 0.035 * np.abs(np.cos(a * 4)) ** 0.5)
    d = np.maximum(r - w, np.maximum(-y, y - 1.28)) * 0.75
    yield np.maximum(d, -np.maximum(r - 0.26, y - 0.05)), PAPER
    yield np.hypot(r - 0.31, y - 0.01) - 0.028, RING
def paper(hue_, lit):
    def f(p, n, m):
        x, y, z = p.T
        a = np.arctan2(z, x)
        f_ = np.clip(y / 1.28, 0, 1)
        rib = np.abs(np.sin(a * 4 + 0.7)) < 0.10
        fib = rough(a * 6, y * 9, 0.0, 3)
        c = np.broadcast_to(rgb(hue_), (len(p), 3)).copy() * (0.90 + 0.2 * fib)[:, None]
        c[rib] *= 0.80
        g = np.exp(-((y - 0.16) / 0.42) ** 2) * np.exp(-(x / 0.40) ** 2)
        e = mix(mix(rgb("#D8402C"), rgb("#FF8A3C"), np.clip(1.25 - f_ * 1.1, 0, 1)), rgb("#FFF0B0"), g) * (0.92 + 0.16 * fib)[:, None]
        e[rib] *= 0.74
        c[m == RING] = rgb("#8A5A34")
        e[m == RING] = rgb("#A85428") * 0.7
        if not lit:
            e = c * 0.95
        return dict(base=c * (1.0 if not lit else 0.25), emit=e, thin=np.full(len(p), 0.4), gloss=np.full(len(p), 0.02))
    return f
HUES = ["#F08A5A", "#F8D070", "#F0A0A8", "#A8C8E0"] if DAY else ["#F08A5A"]
def made(scale, hue_):
    h = int(scale * 1.45) + 2
    s = Shot(AT, (0, 0.2, 16), 0, scale, h, 4, wide=int(scale * 1.15) // 2 * 2 + 4)
    a, b, _ = s.take(Scene(lantern, paper(hue_, not DAY), [((-0.55, -0.05, -0.55), (0.55, 1.32, 0.55))], SKY_, **LIGHT), None, 4)
    return a, b > 0.5
SC = [34, 22, 13]
ALL = [[made(s, h) for h in HUES] for s in SC]
toys = Sheet([q for s in ALL for q in s], 40)
kit.OWN.update(toys.ink.values())
gold = "#FFE0B0" if DAY else "#FF9A4B"
kit.OWN.update([gold, "#FFD890", "#FFFFFF"])


def dim(v, k):
    """The same sprite upside down, for the water: every other row, so it breaks into stripes."""
    return ["".join(r) if i % 3 != 2 else "." * len(r) for i, r in enumerate(v[::-1])]


# They wait on the water (or come over it), rise and are gone before they reach the clock.
FLY = [(0, 0, -96, 74, -250, 24, 0.02), (0, 1, 26, 118, -232, 24, 0.55), (1, 2, -14, 40, -262, 24, 0.30), (1, 3, -34, 28, -246, 24, 0.78), (1, 0, 122, 34, -255, 24, 0.12), (1, 1, -138, 24, -240, 24, 0.45), (2, 2, 52, 8, -235, 24, 0.66), (2, 0, -72, 7, -250, 24, 0.90), (2, 3, -8, 6, -238, 24, 0.10), (2, 1, 92, 7, -246, 24, 0.36)]
for k, (s, h, x0, y0, y1, T_, ph) in enumerate(sorted(FLY, key=lambda q: -q[0])):
    y1 = max(y1, -188 + 14 * s)
    a, b = ALL[s][h % len(HUES)]
    v = toys.rows(a, b)
    side = 10 + 6 * (k % 3)
    up = lambda q: y0 + (y1 - y0) * (0 if q < 0.10 else (q - 0.10) / 0.90) ** 1.25
    ks = [0, 0.10, 0.25, 0.4, 0.55, 0.7, 0.85, 1]
    al = move("alpha", T_, (0, 0), (0.07, 1), (0.80, 1), (0.97, 0), (1, 0), phase=ph)
    mv = [move("y", T_, *[(q, round(up(q), 1)) for q in ks], phase=ph, ease="line"), move("x", 12, -side, side, -side, phase=k * 0.23 % 1), al]
    size = (62, 40, 24)[s]
    # its light on the water, longer the nearer it is
    wy = [round(y0 + (y0 - up(q)) * 0.55, 1) for q in ks]
    if not (x0 > 100 and s == 1):
        layers.append(lone(dim(v, 0), toys.ink, C, 0.22, AT, (x0, 6), (0.5, 0), alpha=0.34 if not DAY else 0.26, moves=[move("y", T_, *[(q, w) for q, w in zip(ks, wy)], phase=ph, ease="line"), move("x", 12, -side, side, -side, phase=k * 0.23 % 1),
                       move("alpha", T_, (0, 0), (0.07, 1), (0.35, 0.75), (0.62, 0), (1, 0), phase=ph)]))
    if not DAY and s < 2:
        layers += [path(oval(0, 0, size * q), gold, 0.30 + 0.05 * (2 - s), AT, (x0, -size * 0.45), alpha=0.075, moves=mv) for q in (1.0, 0.68)]
    layers.append(lone(v, toys.ink, C, round(0.34 + 0.12 * (2 - s), 2), AT, (x0, 0), (0.5, 0.96), moves=[*mv, move("turn", 6, -3, 3, -3, phase=k * 0.31 % 1)]))
# far ones are only sparks over the hills
layers += rise(AT, (0, -20), C, 14, 340, 160, ("#FFC27A", "#FF9A5A") if not DAY else ("#FFF0D8", "#F8D0B0"), every=24, seed=6, size=(1.0, 1.5), most=0.9)
# light on the ripples
r = np.random.RandomState(5)
gc = "#FFFFFF" if DAY else "#FFC890"
kit.OWN.update([gc])
for i in range(9):
    layers.append(pixels(["x" * int(r.randint(3, 10))], {"x": gc}, C, 0.32, AT, (round(r.uniform(-130, 130), 1), round(20 + 170 * r.rand(), 1)), moves=[move("alpha", 6, 0, 0.7, 0, phase=round(r.rand(), 2)), move("x", 12, -4, 4, -4, phase=round(r.rand(), 2))]))
low = "#%02X%02X%02X" % tuple(int(255 * v) for v in np.median(pic[-4:].reshape(-1, 3), 0))
kit.OWN.add(low)
GR = ["#98B0E4", "#C0BCE4", "#E8CCD8", "#F8D8C0"] if DAY else ["#15143A", "#3A2560", "#8A4168", "#E07A56"]
kit.OWN.update(GR)
write(__file__, fit([*layers, shot.under(low)]), GR, [0, 0.30, 0.48, 0.60], L, still=5.0)
